# Upload and convert

On the gateway, `/ui/upload` takes an EPUB, a PDF with text, or a TXT file, up to 32 MB. It also takes a title, a size from 12 to 30, and an optional PNG or JPG cover.

`/ui/jobs` shows queued, running, done, and failed.

`/ui/book/TITLE` shows the cover, the facts, and who is reading or has finished the book. Rename, Change cover, Add text size, and Delete open from buttons. Delete asks for confirmation. Rename and cover keep the book id, so reading places stay.

From a checkout:

```
python3 -m gateway books add FILE --size 17
```

The books folder must be writable by uid 10001. After the book is on the gateway, House, Settings, Sync books downloads it to the reader.
