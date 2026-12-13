# Change a stored book: delete, rename, new cover. The web pages and the books command both use this.

import os

import gateway.books as books
import gateway.jobs as jobs
import gateway.store as store


def _remove(path):
    try:
        os.remove(path)
    except OSError:
        pass


def _extras(data_dir, title):
    """The stored cover and the kept original of a title."""
    found = []
    for kind in ("jpg", "png"):
        found.append(os.path.join(jobs.covers_dir(data_dir), "%s.%s" % (title, kind)))
    for ext in jobs.BOOK_MAGIC:
        found.append(os.path.join(jobs.sources_dir(data_dir), "%s.%s" % (title, ext)))
    return found


def delete(data_dir, books_dir, name):
    """Remove one book file. The last size of a title also removes its cover and original."""
    parts = books.split_name(name)
    if parts is None:
        raise ValueError("That is not a book file name.")
    path = os.path.join(books_dir, name)
    if not os.path.isfile(path):
        raise ValueError("No such book.")
    os.remove(path)
    if not books.title_files(books_dir, parts[0]):
        for old in _extras(data_dir, parts[0]):
            _remove(old)


def rename(data_dir, books_dir, old, new):
    """Give every size of a title a new title. The book id does not change."""
    new = jobs.clean_title(new)
    if new is None:
        raise ValueError("The new title has no usable letters or digits.")
    files = books.title_files(books_dir, old)
    if not files:
        raise ValueError("No such title.")
    if new == old:
        return new
    if books.title_files(books_dir, new):
        raise ValueError("%s already exists" % new)
    for stale in _extras(data_dir, new):
        _remove(stale)
    for size, name in files:
        os.rename(os.path.join(books_dir, name), os.path.join(books_dir, books.book_filename(new, size)))
    for before, after in zip(_extras(data_dir, old), _extras(data_dir, new)):
        if os.path.isfile(before):
            os.replace(before, after)
    return new


def set_cover(data_dir, books_dir, title, data):
    """Put a new cover into every size of a title and keep the picture for the web page."""
    kind = jobs.cover_ext(data)
    if kind is None:
        raise ValueError("The cover must be a png or jpg of 2 MB or less.")
    files = books.title_files(books_dir, title)
    if not files:
        raise ValueError("No such title.")
    folder = jobs.covers_dir(data_dir)
    os.makedirs(folder, exist_ok=True)
    fresh = os.path.join(folder, "%s.new.%s" % (title, kind))
    store._write(fresh, data)
    try:
        block = books.make_cover(fresh)
        for _size, name in files:
            books.put_cover(os.path.join(books_dir, name), block)
    except BaseException:
        _remove(fresh)
        raise
    for other in ("jpg", "png"):
        _remove(os.path.join(folder, "%s.%s" % (title, other)))
    os.replace(fresh, os.path.join(folder, "%s.%s" % (title, kind)))
