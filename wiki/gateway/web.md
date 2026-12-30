# Gateway web pages

A GET or HEAD for `https://gateway.example.com:10443/` returns 302 to `/ui`. `/ui` is served on the gateway port. It answers only from a private or loopback address, and it stays off until a password is set.

From `gateway/deploy`:

```
docker compose run --rm gateway web-passwd
```

The password must be 8 or more characters.

The pages are Books, Profiles, Upload, Jobs, Devices, Firmware, and Settings. Light, Dark, and Auto set the theme. On a phone the page title and a menu button replace the bar.

| Path | What it does |
|------|----------------|
| `/ui` | Books, as cover tiles |
| `/ui/book/TITLE` | Cover, facts, who is reading, rename, cover, sizes, delete |
| `/ui/profiles` | Profile names and pictures |
| `/ui/profile/NAME` | Books in progress and finished, move, remove, edit |
| `/ui/upload` | Upload EPUB, PDF, or TXT |
| `/ui/jobs` | Conversion jobs |
| `/ui/devices` | One tile per reader |
| `/ui/device/ID` | Reader details, rename, Forget |
| `/ui/firmware` | Published firmware |
| `/ui/settings` | Display timezone |

## Books

Open a title to see the cover, text sizes, file size, page count, and book id. Reading and Finished list the profiles that have that book. Tap a profile to open it. If nobody has opened the book, the page says so.

Rename, Change cover, Add text size, and Delete open from buttons. Delete asks for confirmation. Rename and a new cover keep the book id, so reading places stay.

## Profiles

A profile page shows books still being read and books finished. Tap a cover to Move the book to another profile or Remove it from this profile. Both ask for confirmation. Remove drops that profile's place. The book file stays in the library. Opening the book again on the reader starts at page 1.

The same page can change the profile name, replace the picture, or remove the picture.

## Devices

Each reader that posts progress gets a tile: name, last sync, firmware version, free space, and how many books are on its card. Firmware that does not send a reader id shows as Older reader.

Open a tile to see the books on that card. You can rename the reader, or Forget this reader. Forget asks for confirmation. The reader comes back the next time it syncs. After every reader has the firmware that sends an id, Forget the Older reader tile.

## Settings

Save a display timezone. The default is UTC. Page times use that zone, with the short zone name after the time. Times sent to readers stay unchanged.

`GET /library` with `X-Code` lists name, byte size, and cover id for the reader.
