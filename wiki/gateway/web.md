# Gateway web pages

`/ui` is served on the gateway port. From `gateway/deploy`:

```
docker compose run --rm gateway web-passwd
```

The password must be 8 or more characters.

| Path | What it does |
|------|----------------|
| `/ui` | Books, card, published firmware |
| `/ui/upload` | Upload EPUB, PDF, or TXT |
| `/ui/jobs` | Conversion jobs |
| `/ui/book/TITLE` | Rename, cover, sizes |
| Profiles pages | Name and picture |

`GET /library` with `X-Code` lists name, byte size, and cover id for the reader.
