# Upload jobs. One worker thread takes jobs from a queue. State is kept in /data/jobs.json.

import os
import queue
import threading
import time
import uuid

import gateway.books as books
import gateway.store as store

KEEP = 200
SIZES = tuple(range(12, 31))
TITLE_MAX = 80
COVER_MAX = 2 * 1024 * 1024
BOOK_MAGIC = {"epub": b"PK\x03\x04", "pdf": b"%PDF", "txt": b""}
COVER_MAGIC = ((b"\x89PNG\r\n\x1a\n", "png"), (b"\xff\xd8\xff", "jpg"))
ACTIVE = ("queued", "running")


def uploads_dir(data_dir):
    return os.path.join(data_dir, "uploads")


def covers_dir(data_dir):
    return os.path.join(data_dir, "covers")


def sources_dir(data_dir):
    return os.path.join(data_dir, "sources")


def source_path(data_dir, title):
    """The kept original of a title, or None."""
    for ext in BOOK_MAGIC:
        path = os.path.join(sources_dir(data_dir), "%s.%s" % (title, ext))
        if os.path.isfile(path):
            return path
    return None


def clean_title(text, fallback=""):
    """The title as it will sit in the file name, or None when nothing is left."""
    text = (text or "").strip()[:TITLE_MAX] or str(fallback)[:TITLE_MAX]
    try:
        return books.safe_title(text)
    except SystemExit:
        return None


def book_ext(filename, data):
    """epub, pdf or txt from the name, checked against the first bytes. None otherwise."""
    name = str(filename or "").lower()
    ext = name.rsplit(".", 1)[-1] if "." in name else ""
    if ext not in BOOK_MAGIC or not data:
        return None
    if not data.startswith(BOOK_MAGIC[ext]):
        return None
    if ext == "txt" and b"\x00" in data[:4096]:
        return None
    return ext


def cover_ext(data):
    if not data or len(data) > COVER_MAX:
        return None
    for magic, ext in COVER_MAGIC:
        if data.startswith(magic):
            return ext
    return None


def cover_path(data_dir, title):
    """The stored cover for an exact clean title, or None."""
    if clean_title(title) != title:
        return None
    for ext in ("jpg", "png"):
        path = os.path.join(covers_dir(data_dir), "%s.%s" % (title, ext))
        if os.path.isfile(path):
            return path
    return None


def _why(exc):
    if isinstance(exc, SystemExit):
        code = str(exc.code)
        return {"title": "bad title", "input": "upload missing", "render": "render made no file"}.get(
            code, code)[:200]
    text = str(exc).strip() or type(exc).__name__
    return text[:200]


class Jobs:
    def __init__(self, data_dir, books_dir, render=None, now=None):
        self.data_dir = data_dir
        self.books_dir = books_dir
        self._render = render or books.render_capture
        self._now = now or time.time
        self._lock = threading.Lock()
        self._queue = queue.Queue()
        self._jobs = store.load_jobs(data_dir).get("jobs")
        if not isinstance(self._jobs, list):
            self._jobs = []
        self._recover()
        threading.Thread(target=self._work, daemon=True).start()

    def _recover(self):
        for job in self._jobs:
            if job.get("state") == "running":
                job["state"] = "failed"
                job["error"] = "restarted"
                job["finished"] = int(self._now())
            elif job.get("state") == "queued":
                if os.path.isfile(self._src(job)):
                    self._queue.put(job["id"])
                else:
                    job["state"] = "failed"
                    job["error"] = "upload missing"
                    job["finished"] = int(self._now())
        self._save()

    def _keep_cover(self, job):
        """A cover moves into /data/covers only when its book was made."""
        pending = self._src(job) + ".cover"
        if not os.path.isfile(pending):
            return
        folder = covers_dir(self.data_dir)
        os.makedirs(folder, exist_ok=True)
        for other in ("jpg", "png"):
            try:
                os.remove(os.path.join(folder, "%s.%s" % (job["title"], other)))
            except OSError:
                pass
        os.replace(pending, os.path.join(folder, "%s.%s" % (job["title"], job["cover"])))

    def _keep_source(self, job):
        """The original stays so the book can be rendered at another text size."""
        folder = sources_dir(self.data_dir)
        os.makedirs(folder, exist_ok=True)
        for ext in BOOK_MAGIC:
            try:
                os.remove(os.path.join(folder, "%s.%s" % (job["title"], ext)))
            except OSError:
                pass
        os.replace(self._src(job), os.path.join(folder, "%s.%s" % (job["title"], job["ext"])))

    def busy(self, title):
        with self._lock:
            return any(
                job.get("title") == title and job.get("state") in ACTIVE for job in self._jobs)

    def resize(self, title, size):
        """Queue the kept original of a title at another text size. Returns (job, "") or (None, reason)."""
        found = source_path(self.data_dir, title)
        if found is None:
            return None, "The original file was not kept for this title."
        with open(found, "rb") as handle:
            data = handle.read()
        cover = None
        kind = None
        stored = cover_path(self.data_dir, title)
        if stored:
            with open(stored, "rb") as handle:
                cover = handle.read()
            kind = stored.rsplit(".", 1)[-1]
        return self.submit(title, size, found.rsplit(".", 1)[-1], data, cover=cover, cover_kind=kind)

    def _src(self, job):
        return os.path.join(uploads_dir(self.data_dir), "%s.%s" % (job["id"], job["ext"]))

    def _save(self):
        del self._jobs[:-KEEP]
        store.save_jobs(self.data_dir, {"jobs": self._jobs})

    def list(self):
        with self._lock:
            return [dict(job) for job in reversed(self._jobs)]

    def active(self):
        return any(job.get("state") in ACTIVE for job in self.list())

    def _update(self, jid, **fields):
        with self._lock:
            for job in self._jobs:
                if job["id"] == jid:
                    job.update(fields)
            self._save()

    def exists(self, name):
        if os.path.isfile(os.path.join(self.books_dir, name)):
            return True
        with self._lock:
            return any(
                job.get("name") == name and job.get("state") in ACTIVE for job in self._jobs)

    def submit(self, title, size, ext, data, cover=None, cover_kind=None):
        """Store the upload and queue it. Returns (job, "") or (None, reason)."""
        name = books.book_filename(title, size)
        if self.exists(name):
            return None, "%s already exists" % name
        jid = uuid.uuid4().hex[:8]
        job = {
            "id": jid, "title": title, "size": int(size), "ext": ext, "name": name,
            "state": "queued", "error": "", "created": int(self._now()),
            "started": 0, "finished": 0, "cover": cover_kind if cover else "",
        }
        folder = uploads_dir(self.data_dir)
        os.makedirs(folder, exist_ok=True)
        store._write(self._src(job), data)
        if cover:
            store._write(self._src(job) + ".cover", cover)
        with self._lock:
            self._jobs.append(job)
            self._save()
        self._queue.put(jid)
        return dict(job), ""

    def _work(self):
        while True:
            jid = self._queue.get()
            try:
                self._run(jid)
            except Exception:
                pass

    def _run(self, jid):
        with self._lock:
            job = next((j for j in self._jobs if j["id"] == jid), None)
            job = dict(job) if job and job.get("state") == "queued" else None
        if job is None:
            return
        self._update(jid, state="running", started=int(self._now()))
        pending = self._src(job) + ".cover"
        try:
            books.add_book(
                self._src(job), self.books_dir, job["size"], title=job["title"],
                render=self._render, cover=pending if os.path.isfile(pending) else None)
            try:
                self._keep_cover(job)
            except OSError:
                pass
            try:
                self._keep_source(job)
            except OSError:
                pass
            self._update(jid, state="done", error="", finished=int(self._now()))
        except (Exception, SystemExit) as exc:
            self._update(jid, state="failed", error=_why(exc), finished=int(self._now()))
        for leftover in (self._src(job), self._src(job) + ".cover"):
            try:
                os.remove(leftover)
            except OSError:
                pass
