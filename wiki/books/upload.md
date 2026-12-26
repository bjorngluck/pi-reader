# Upload and convert

On the gateway, `/ui/upload` takes an EPUB, a PDF with text, or a TXT file, up to 32 MB. It also takes a title, a size from 12 to 30, and an optional PNG or JPG cover.

`/ui/jobs` shows queued, running, done, and failed.

`/ui/book/TITLE` can delete one text size, rename, set a new cover, or add a text size. Rename and cover keep the book id, so reading places stay.

From a checkout:

```
python3 -m gateway books add FILE --size 17
```

The books folder must be writable by uid 10001. After the book is on the gateway, House, Settings, Sync books downloads it to the reader.
