#!/usr/bin/env python3
"""PC-side pre-render prototype for the 7.5in 800x480 1-bit e-reader.

Default layout is portrait 480x800, rotated 90 degrees into the native
800x480 panel buffer. `--orientation landscape` lays out 800x480 directly.
`--rotate 180` (the default) turns that native page before packing.

Subcommands:
  preview  render the first N pages in several modes to PNG + raw 1bpp buffers
  build    paginate a whole book into an EPBK v0 book file (see ../docs/FORMAT.md)

Modes:
  a  TTF serif, anti-aliased, then hard threshold to 1 bit
  b  TTF serif, anti-aliased, then Floyd-Steinberg dither to 1 bit (comparison only)
  c  Terminus bitmap font (BDF), no anti-aliasing
  d  TTF serif rendered by FreeType in mono (hinted, no AA) mode
"""
import argparse
import hashlib
import io
import json
import os
import posixpath
import re
import sys
import time
import unicodedata
import zipfile
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup, NavigableString, Comment, Tag
from PIL import Image, ImageDraw, ImageFont, ImageOps, features
from PIL import BdfFontFile
import PIL

import bookfmt

RENDERER_VERSION = "render-proto 0.2.0"
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
NATIVE_W, NATIVE_H = 800, 480

TTF_FACES = {
    "literata": ("Literata-VariableFont_opsz,wght.ttf", None),
    "dejavu": ("DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf"),
}

# Characters outside Latin-1 that the Terminus BDF->PIL path cannot draw.
ASCII_FALLBACK = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2014": "--", "\u2013": "-", "\u2026": "...", "\u2022": "*",
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2212": "-",
    "\u2122": "(TM)", "\u00a0": " ", "\u202f": " ", "\u2009": " ", "\u200a": " ",
}


# ======================================================================= fonts

class Face:
    def __init__(self, font, crisp, line_h, bitmap=False, prepare=None):
        self.font = font
        self.crisp = crisp          # draw with FreeType mono rendering (no AA)
        self.line_h = line_h
        self.bitmap = bitmap
        self.prepare = prepare or (lambda s: s)
        self._cache = {}

    def width(self, s):
        s = self.prepare(s)
        w = self._cache.get(s)
        if w is None:
            w = self.font.getlength(s)
            self._cache[s] = w
        return w

    def draw(self, d, xy, s):
        s = self.prepare(s)
        if self.bitmap:
            d.fontmode = "1"
            d.text(xy, s, font=self.font, fill=0)
        elif self.crisp:
            # FreeType mono rendering. Pillow shifts a whole run by 1 px when one
            # glyph's mono bitmap is shorter than its AA one (seen with Literata),
            # so draw glyph by glyph on integer pen positions (kerning kept via
            # prefix widths). This also snaps every glyph to the pixel grid.
            d.fontmode = "1"
            x0, y = xy
            for i, ch in enumerate(s):
                if ch != " ":
                    d.text((x0 + round(self.width(s[:i])), y), ch, font=self.font, fill=0)
        else:
            d.fontmode = "L"
            d.text(xy, s, font=self.font, fill=0)


def load_ttf(name, size, bold):
    regular, boldfile = TTF_FACES[name]
    path = os.path.join(FONTS, boldfile if (bold and boldfile) else regular)
    f = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.BASIC)
    if name == "literata":
        f.set_variation_by_axes([max(7, min(72, size)), 700 if bold else 400])
    return f


def load_bdf(name):
    src = os.path.join(FONTS, name + ".bdf")
    cache = os.path.join(FONTS, "pil-cache")
    os.makedirs(cache, exist_ok=True)
    dst = os.path.join(cache, name + ".pil")
    if not os.path.exists(dst):
        with open(src, "rb") as fp:
            BdfFontFile.BdfFontFile(fp).save(dst)
    return ImageFont.load(dst)


class FontSet:
    def __init__(self, mode, ttf="literata", size=19, line_spacing=1.4, bdf_size=20):
        self.mode = mode
        if mode == "c":
            body = load_bdf(f"ter-u{bdf_size}n")
            head = load_bdf(f"ter-u{min(bdf_size + 4, 24)}b" if bdf_size < 24 else "ter-u24b")
            foot = load_bdf("ter-u14n")
            self.ascii_only = True
            prep = self.clean
            self.body = Face(body, True, bdf_size + 4, bitmap=True, prepare=prep)
            self.head = Face(head, True, min(bdf_size + 4, 24) + 6, bitmap=True, prepare=prep)
            self.foot = Face(foot, True, 14, bitmap=True, prepare=prep)
            self.desc = f"terminus ter-u{bdf_size}n"
        else:
            crisp = mode == "d"
            hs = round(size * 1.3)
            self.body = Face(load_ttf(ttf, size, False), crisp, round(size * line_spacing))
            self.head = Face(load_ttf(ttf, hs, True), crisp, round(hs * line_spacing))
            self.foot = Face(load_ttf(ttf, 13, False), crisp, 16)
            self.desc = f"{ttf} {size}px"
            self.ascii_only = False

    def clean(self, s):
        if self.ascii_only:
            s = "".join(ASCII_FALLBACK.get(ch, ch) for ch in s)
            s = "".join(ch if ord(ch) < 256 else "?" for ch in s)
        return s


# ======================================================================= input

BLOCK_TAGS = {"p", "div", "li", "blockquote", "pre", "table", "tr", "td", "th", "section",
              "article", "body", "ul", "ol", "dl", "dt", "dd", "figure", "figcaption",
              "hr", "center", "header", "footer", "aside", "nav", "html"}
HEAD_TAGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
SKIP_TAGS = {"script", "style", "head", "title", "svg:title"}


class BlockSink:
    """Collects inline text and emits blocks:
       ('break',)                   chapter break (new page)
       ('h', text) / ('p', text) / ('caption', text)
       ('img', key, alt)
    """
    def __init__(self):
        self.blocks = []
        self.buf = []
        self.kind = ["p"]

    def text(self, s):
        self.buf.append(s)

    def flush(self):
        s = "".join(self.buf)
        self.buf = []
        s = s.replace("\u00ad", "")
        s = re.sub(r"[ \t\r\f\v\u00a0\u2002\u2003\u2009\u200a\u202f]*\n[ \t\r\f\v\n\u00a0]*", "\n",
                   re.sub(r"[ \t\r\f\v]+", " ", s.replace("\r", "")))
        s = re.sub(r"[ \u00a0]{2,}", " ", s).strip(" \n\u00a0")
        if s:
            self.blocks.append((self.kind[-1], s))


def parse_epub(path):
    z = zipfile.ZipFile(path)
    cont = ET.fromstring(z.read("META-INF/container.xml"))
    opf_path = cont.find(".//{*}rootfile").get("full-path")
    opf = ET.fromstring(z.read(opf_path))
    base = posixpath.dirname(opf_path)
    manifest = {it.get("id"): (posixpath.normpath(posixpath.join(base, it.get("href"))),
                               it.get("media-type")) for it in opf.findall(".//{*}manifest/{*}item")}
    spine = [manifest[i.get("idref")] for i in opf.findall(".//{*}spine/{*}itemref")
             if i.get("idref") in manifest]
    sink = BlockSink()
    images = {}

    def walk(node, docdir):
        for ch in node.children:
            if isinstance(ch, Comment):
                continue
            if isinstance(ch, NavigableString):
                sink.text(str(ch).replace("\n", " "))
                continue
            if not isinstance(ch, Tag):
                continue
            name = ch.name.lower().split(":")[-1]
            cls = ch.get("class") or []
            if name in SKIP_TAGS or "x-ebookmaker-pageno" in cls or "pagenum" in cls:
                continue
            if name in ("img", "image"):
                src = ch.get("src") or ch.get("xlink:href") or ch.get("href")
                if src:
                    sink.flush()
                    key = posixpath.normpath(posixpath.join(docdir, src.split("#")[0]))
                    if key in z.namelist():
                        images[key] = z.read(key)
                        sink.blocks.append(("img", key, ch.get("alt") or ""))
                continue
            if name == "br":
                sink.text("\n")
                continue
            if name in HEAD_TAGS:
                sink.flush()
                if HEAD_TAGS[name] <= 2:
                    sink.blocks.append(("break",))
                sink.kind.append("h")
                walk(ch, docdir)
                sink.flush()
                sink.kind.pop()
                continue
            if "caption" in cls:
                sink.flush()
                sink.kind.append("caption")
                walk(ch, docdir)
                sink.flush()
                sink.kind.pop()
                continue
            if name in BLOCK_TAGS:
                sink.flush()
                walk(ch, docdir)
                sink.flush()
                continue
            walk(ch, docdir)

    for href, mt in spine:
        if "html" not in (mt or ""):
            continue
        soup = BeautifulSoup(z.read(href), "html.parser")
        body = soup.find("body") or soup
        walk(body, posixpath.dirname(href))
        sink.flush()
    return sink.blocks, images


def blocks_from_text(text):
    """Paragraphs, chapter headings, and illustration captions."""
    blocks = []
    for para in re.split(r"\n\s*\n", text):
        p = " ".join(line.strip() for line in para.strip().split("\n")).strip()
        p = re.sub(r"(?<!\w)_([^_]+?)_(?!\w)", r"\1", p)  # _italic_ markers
        if not p:
            continue
        if re.match(r"^(CHAPTER|Chapter)\s+[IVXLCDM\d]+\.?\s*$", p) or (
                len(p) < 60 and re.match(r"^(CHAPTER|Chapter)\s+[IVXLCDM\d]+\b", p)):
            blocks.append(("break",))
            blocks.append(("h", p))
        elif p.startswith("[Illustration"):
            blocks.append(("caption", p))
        else:
            blocks.append(("p", p))
    return blocks


def parse_txt(path):
    text = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n")
    m = re.search(r"^\*\*\* ?START OF.*$", text, re.M)
    if m:
        text = text[m.end():]
    m = re.search(r"^\*\*\* ?END OF.*$", text, re.M)
    if m:
        text = text[:m.start()]
    return blocks_from_text(text), {}


def parse_pdf(path):
    """Text from a PDF. A scan with no text layer cannot be converted."""
    try:
        from pypdf import PdfReader
    except ImportError:
        raise SystemExit("pypdf")
    reader = PdfReader(path)
    parts = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        extracted = extracted.strip()
        if extracted:
            parts.append(extracted)
    blocks = blocks_from_text("\n\n".join(parts))
    if not blocks:
        raise SystemExit("pdf has no text")
    return blocks, {}


def load_input(path):
    lower = path.lower()
    if lower.endswith(".epub"):
        return parse_epub(path)
    if lower.endswith(".pdf"):
        return parse_pdf(path)
    return parse_txt(path)


def normalized_source(blocks):
    """Heading, paragraph, and caption text, each followed by one line feed.

    The string does not depend on font or font size. Character offsets in the
    page table and the profile file are indexes into this string.
    """
    parts = []
    for blk in blocks:
        if blk[0] in ("h", "p", "caption"):
            parts.append(blk[1])
    return "".join(part + "\n" for part in parts)


# ======================================================================= layout

class Layout:
    def __init__(self, fonts, page_w, page_h, margins=(36, 40, 28, 40), para_space=0.5,
                 justify=True, images="dither"):
        self.f = fonts
        self.pw, self.ph = page_w, page_h
        mt, mr, mb, ml = margins
        self.left, self.top = ml, mt
        self.right = page_w - mr
        self.footer_h = fonts.foot.line_h + 6
        self.bottom = page_h - mb - self.footer_h
        self.cw = self.right - self.left
        self.ch = self.bottom - self.top
        self.para_space = round(fonts.body.line_h * para_space)
        self.justify = justify
        self.images = images
        self._imgcache = {}

    # -- word wrap; returns list of (words, last_line_of_paragraph, char_offset)
    def wrap(self, text, face, base_off):
        lines = []
        space = face.width(" ")
        off = base_off
        for hard in text.split("\n"):
            words = [w for w in hard.split(" ") if w]
            cur, cur_w, cur_off = [], 0.0, off
            pos = off
            for w in words:
                ww = face.width(w)
                if not cur:
                    while ww > self.cw and len(w) > 1:   # break overlong word
                        k = len(w)
                        while k > 1 and face.width(w[:k]) > self.cw:
                            k -= 1
                        lines.append(([w[:k]], False, pos))
                        pos += k
                        w = w[k:]
                        ww = face.width(w)
                    cur, cur_w, cur_off = [w], ww, pos
                elif cur_w + space + ww <= self.cw:
                    cur.append(w)
                    cur_w += space + ww
                else:
                    lines.append((cur, False, cur_off))
                    cur, cur_w, cur_off = [w], ww, pos
                pos += len(w) + 1
            if cur:
                lines.append((cur, True, cur_off))
            off += len(hard) + 1
        return lines

    def image_1bit(self, data, w, h):
        key = (hashlib.sha256(data).hexdigest(), w, h)
        if key not in self._imgcache:
            im = Image.open(io.BytesIO(data))
            im.load()
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA")
                bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
                im = Image.alpha_composite(bg, im)
            im = im.convert("L").resize((w, h), Image.Resampling.LANCZOS)
            self._imgcache[key] = im.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
        return self._imgcache[key]

    def paginate(self, blocks, images):
        pages = []
        toc = []
        state = {"ops": [], "y": self.top, "anchor": None}
        chapter = [""]
        pend_break = [False]
        char_off = 0

        def new_page():
            start = 0 if state["anchor"] is None else state["anchor"]
            pages.append({"ops": state["ops"], "anchor": start, "start_char": start,
                          "chapter": chapter[0]})
            state["ops"], state["y"], state["anchor"] = [], self.top, None

        def empty():
            return not state["ops"]

        def mark(off):
            if state["anchor"] is None:
                state["anchor"] = off

        def place_lines(lines, face, align, space_before):
            for idx, (words, last, off) in enumerate(lines):
                sb = space_before if idx == 0 and not empty() else 0
                if state["y"] + sb + face.line_h > self.bottom:
                    new_page()
                    sb = 0
                state["y"] += sb
                mark(off)
                state["ops"].append(("line", state["y"], words, last, align, face, off))
                state["y"] += face.line_h

        for blk in blocks:
            kind = blk[0]
            if kind == "break":
                pend_break[0] = True
                continue
            if pend_break[0]:
                if not empty():
                    new_page()
                pend_break[0] = False
                toc.append([len(pages), None])
            if kind == "img":
                _, key, alt = blk
                if toc and toc[-1][1] is None and alt.strip():
                    toc[-1][1] = " ".join(alt.split())
                    chapter[0] = toc[-1][1]
                self.place_image(images.get(key), alt, state, new_page, empty, mark, char_off)
                continue
            text = blk[1]
            if kind == "h":
                face, align = self.f.head, "center"
                title = " ".join(text.split())
                if toc and toc[-1][1] is None:
                    toc[-1][1] = title
                    chapter[0] = title
                lines = self.wrap(text, face, char_off)
                need = len(lines) * face.line_h + 2 * self.f.body.line_h
                if not empty() and state["y"] + need > self.bottom:
                    new_page()
                place_lines(lines, face, align, self.para_space * 2)
                state["y"] += self.para_space
            elif kind == "caption":
                lines = self.wrap(text, self.f.body, char_off)
                place_lines(lines, self.f.body, "center", self.para_space)
            else:
                lines = self.wrap(text, self.f.body, char_off)
                place_lines(lines, self.f.body, "justify" if self.justify else "left",
                            self.para_space)
            char_off += len(text) + 1
        if state["ops"]:
            new_page()
        for t in toc:
            if t[1] is None:
                t[1] = f"Section at page {t[0] + 1}"
        toc = [(p, t) for p, t in toc if p < len(pages)]
        return pages, toc

    def place_image(self, data, alt, state, new_page, empty, mark, char_off):
        if self.images == "skip" or (data is None and self.images != "placeholder"):
            return
        if self.images == "placeholder" or data is None:
            w, h = self.cw // 2, min(120, self.ch)
            img = None
        else:
            with Image.open(io.BytesIO(data)) as probe:
                iw, ih = probe.size
            s = min(self.cw / iw, self.ch / ih, 1.0)
            w, h = max(1, round(iw * s)), max(1, round(ih * s))
            room = self.bottom - state["y"] - (0 if empty() else self.para_space)
            if h > room:
                if room >= max(0.6 * h, 120):
                    s2 = room / h
                    w, h = max(1, round(w * s2)), max(1, round(h * s2))
                else:
                    new_page()
            img = self.image_1bit(data, w, h)
        if not empty():
            state["y"] += self.para_space
        if state["y"] + h > self.bottom:
            new_page()
        mark(char_off)
        x = self.left + (self.cw - w) // 2
        state["ops"].append(("img", x, state["y"], w, h, img, alt))
        state["y"] += h

    # -- draw one page to an 'L' canvas, then reduce to 1 bit per mode
    def render(self, page, n, total, mode):
        canvas = Image.new("L", (self.pw, self.ph), 255)
        d = ImageDraw.Draw(canvas)
        for op in page["ops"]:
            if op[0] == "line":
                _, y, words, last, align, face = op[:6]
                self.draw_line(d, y, words, last, align, face)
            else:
                _, x, y, w, h, img, alt = op
                if img is not None:
                    canvas.paste(img.convert("L"), (x, y))
                else:
                    d.rectangle([x, y, x + w - 1, y + h - 1], outline=0, width=2)
                    label = self.f.clean(alt or "[image]")[:60]
                    lw = self.f.foot.width(label)
                    self.f.foot.draw(d, (x + (w - lw) / 2, y + h / 2 - 8), label)
        # footer
        fy = self.ph - (self.ph - self.bottom) + (self.footer_h - self.f.foot.line_h)
        fy = self.bottom + 6 + (self.ph - self.bottom - 6 - self.f.foot.line_h) // 2
        right = f"{n} / {total}"
        rw = self.f.foot.width(right)
        self.f.foot.draw(d, (self.right - rw, fy), right)
        title = self.f.clean(page["chapter"])
        maxw = self.cw - rw - 30
        while title and self.f.foot.width(title) > maxw:
            title = title[:-2] + "\u2026" if not self.f.ascii_only else title[:-4] + "..."
        if title:
            self.f.foot.draw(d, (self.left, fy), title)
        if mode == "b":
            return canvas.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
        return canvas.point(lambda v: 255 if v >= 128 else 0).convert("1", dither=Image.Dither.NONE)

    def draw_line(self, d, y, words, last, align, face):
        widths = [face.width(w) for w in words]
        space = face.width(" ")
        natural = sum(widths) + space * (len(words) - 1)
        if align == "center":
            x = self.left + (self.cw - natural) / 2
            face.draw(d, (round(x), y), " ".join(words))
            return
        if align == "justify" and not last and len(words) > 1:
            gap = (self.cw - sum(widths)) / (len(words) - 1)
            if gap <= space * 3:
                x = float(self.left)
                for w, ww in zip(words, widths):
                    face.draw(d, (round(x), y), w)
                    x += ww + gap
                return
        face.draw(d, (self.left, y), " ".join(words))


# ======================================================================= output

def page_to_raw(img1, polarity):
    """PIL mode '1' packs rows MSB first with 1=white. Return native buffer."""
    assert img1.size == (NATIVE_W, NATIVE_H) and img1.mode == "1"
    raw = img1.tobytes()
    if polarity == bookfmt.POLARITY_BLACK_IS_1:
        raw = raw.translate(bytes(255 - i for i in range(256)))
    assert len(raw) == bookfmt.PAGE_BYTES
    return raw


def is_portrait(args):
    """True for a 480x800 layout that is rotated into the 800x480 buffer.

    `--orientation` wins. Callers that still pass `portrait=True/False` and
    no orientation keep the old flag (missing flag means landscape).
    """
    orient = getattr(args, "orientation", None)
    if orient is not None:
        if orient not in ("portrait", "landscape"):
            raise SystemExit("orientation must be portrait or landscape")
        return orient == "portrait"
    return bool(getattr(args, "portrait", False))


def to_native(img1, portrait):
    if portrait:
        return img1.transpose(Image.Transpose.ROTATE_90)
    return img1


def page_rotate(img, rotate=180):
    """Rotate the native 800x480 page. Default 180 is upright on the panel."""
    if rotate == 0:
        return img
    if rotate == 180:
        return img.transpose(Image.Transpose.ROTATE_180)
    raise SystemExit("rotate must be 0 or 180")


def rotate_of(args):
    value = getattr(args, "rotate", 180)
    if value not in (0, 180):
        raise SystemExit("rotate must be 0 or 180")
    return value


def make_layout(args, mode):
    fonts = FontSet(mode, ttf=args.font, size=args.size, line_spacing=args.line_spacing,
                    bdf_size=args.bdf_size)
    pw, ph = (NATIVE_H, NATIVE_W) if is_portrait(args) else (NATIVE_W, NATIVE_H)
    margins = tuple(int(v) for v in args.margins.split(","))
    return Layout(fonts, pw, ph, margins=margins, justify=not args.ragged, images=args.images), fonts


def cmd_preview(args):
    blocks, images = load_input(args.input)
    os.makedirs(args.out, exist_ok=True)
    report = {}
    for mode in args.modes.split(","):
        lay, fonts = make_layout(args, mode)
        pages, toc = lay.paginate(blocks, images)
        start = args.start
        if args.chapter:
            start = toc[args.chapter - 1][0]
        for i in range(start, min(start + args.pages, len(pages))):
            img = page_rotate(
                to_native(lay.render(pages[i], i + 1, len(pages), mode), is_portrait(args)),
                rotate_of(args))
            base = os.path.join(args.out, f"mode-{mode}_p{i + 1:03d}")
            img.save(base + ".png", optimize=False)
            img.resize((NATIVE_W * 2, NATIVE_H * 2), Image.Resampling.NEAREST).save(base + "_2x.png")
            raw = page_to_raw(img, args.polarity)
            with open(base + ".bin", "wb") as f:
                f.write(raw)
            assert os.path.getsize(base + ".bin") == 48000
        report[mode] = {"font": fonts.desc, "pages": len(pages)}
    print(json.dumps(report, indent=2))


def cover_bits(path):
    """Shelf cover: crop to 184x204, Floyd-Steinberg to 1 bit. Upright, rows MSB first, 1 = white."""
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    im = ImageOps.fit(im.convert("L"), (bookfmt.COVER_W, bookfmt.COVER_H), Image.Resampling.LANCZOS)
    return im.convert("1", dither=Image.Dither.FLOYDSTEINBERG).tobytes()


def cmd_cover(args):
    block = bookfmt.COVER_HEAD.pack(bookfmt.COVER_MAGIC, bookfmt.COVER_W, bookfmt.COVER_H) + cover_bits(args.input)
    with open(args.output, "wb") as handle:
        handle.write(block)


def build(args):
    t0 = time.perf_counter()
    blocks, images = load_input(args.input)
    t_parse = time.perf_counter() - t0
    lay, fonts = make_layout(args, args.mode)
    t0 = time.perf_counter()
    pages, toc = lay.paginate(blocks, images)
    t_layout = time.perf_counter() - t0
    raws, times = [], []
    for i, pg in enumerate(pages):
        t0 = time.perf_counter()
        img = page_rotate(
            to_native(lay.render(pg, i + 1, len(pages), args.mode), is_portrait(args)),
            rotate_of(args))
        raws.append((page_to_raw(img, args.polarity), pg["anchor"], pg["start_char"]))
        times.append(time.perf_counter() - t0)
    src_hash = hashlib.sha256(open(args.input, "rb").read()).hexdigest()
    norm = normalized_source(blocks)
    book_id = hashlib.sha256(norm.encode("utf-8")).digest()[:bookfmt.BOOK_ID_LEN]
    params = {
        "renderer": RENDERER_VERSION,
        "mode": args.mode,
        "font": fonts.desc,
        "font_size": args.size if args.mode != "c" else args.bdf_size,
        "line_spacing": args.line_spacing,
        "margins_trbl": args.margins,
        "justify": int(not args.ragged),
        "images": args.images,
        "orientation": "portrait" if is_portrait(args) else "landscape",
        "rotate": rotate_of(args),
        "pillow": PIL.__version__,
        "freetype": features.version("freetype2"),
        "source_sha256": src_hash,
        "source_name": os.path.basename(args.input),
    }
    codec = bookfmt.CODEC_NAMES[args.codec]
    cover = cover_bits(args.cover) if getattr(args, "cover", "") else None
    stats, size = bookfmt.write_book(args.output, raws, toc, params, codec, args.polarity,
                                     book_id, args.hs_window, args.hs_lookahead, cover=cover)
    return {"pages": len(pages), "toc": toc, "page_sizes": stats, "file_size": size,
            "render_times": times, "t_parse": t_parse, "t_layout": t_layout,
            "raws": raws, "params": params}


def cmd_build(args):
    r = build(args)
    s = sorted(r["page_sizes"])
    print(json.dumps({"output": args.output, "pages": r["pages"], "chapters": len(r["toc"]),
                      "file_size": r["file_size"], "page_min": s[0], "page_median": s[len(s) // 2],
                      "page_max": s[-1],
                      "render_ms_per_page": round(1000 * sum(r["render_times"]) / len(s), 2)},
                     indent=2))


def add_common(p):
    p.add_argument("input")
    p.add_argument("--font", default="literata", choices=sorted(TTF_FACES))
    p.add_argument("--size", type=int, default=19, help="TTF body size in px")
    p.add_argument("--bdf-size", type=int, default=20, choices=[16, 20, 24])
    p.add_argument("--line-spacing", type=float, default=1.4)
    p.add_argument("--margins", default="36,40,28,40", help="top,right,bottom,left px")
    p.add_argument("--ragged", action="store_true", help="ragged right instead of justified")
    p.add_argument("--images", default="dither", choices=["dither", "placeholder", "skip"])
    p.add_argument("--orientation", choices=("portrait", "landscape"), default="portrait",
                   help="portrait (default) lays out 480x800 and rotates into native 800x480; landscape lays out 800x480")
    p.add_argument("--rotate", type=int, choices=(0, 180), default=180,
                   help="rotate the native 800x480 page before packing. 180 is upright on the panel")
    p.add_argument("--polarity", type=int, default=bookfmt.POLARITY_BLACK_IS_1,
                   help="1 = bit set means black (controller native for 0x13), 0 = bit set means white")


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preview")
    add_common(p)
    p.add_argument("--modes", default="a,b,c,d")
    p.add_argument("--pages", type=int, default=3)
    p.add_argument("--start", type=int, default=0, help="0-based first page to render")
    p.add_argument("--chapter", type=int, default=0, help="1-based TOC entry to start at (overrides --start)")
    p.add_argument("--out", default="out/preview")
    p.set_defaults(func=cmd_preview)
    p = sub.add_parser("build")
    add_common(p)
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--mode", default="d", choices=["a", "c", "d"],
                   help="text mode for the book file (no dithered text)")
    p.add_argument("--codec", default="packbits", choices=sorted(bookfmt.CODEC_NAMES))
    p.set_defaults(font="dejavu", size=17)  # hinted TrueType: cleanest mono output
    p.add_argument("--hs-window", type=int, default=8)
    p.add_argument("--hs-lookahead", type=int, default=4)
    p.add_argument("--cover", default="", help="png or jpg for the reader shelf")
    p.set_defaults(func=cmd_build)
    p = sub.add_parser("cover")
    p.add_argument("input")
    p.add_argument("-o", "--output", required=True)
    p.set_defaults(func=cmd_cover)
    return ap


def parse_args(argv=None):
    return build_parser().parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
