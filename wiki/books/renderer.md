# PC renderer

`renderer/` turns a DRM-free EPUB, a text file, or a PDF with a text layer into EPBK pages. A scanned PDF with no text is refused.

```
cd renderer
python3 -m venv .venv
.venv/bin/pip install pillow beautifulsoup4 heatshrink2 pypdf
.venv/bin/python render.py build input/book.epub -o out/books/book.s17.epbk --codec packbits
```

Default body size in the sample builds is 17 px. The gateway can convert the same inputs. See [renderer/README.md](https://github.com/bjorngluck/pi-reader/blob/main/renderer/README.md).
