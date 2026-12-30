# Changelog

## v0.2.0 (2026-12-30)

### Gateway

- A profile page can remove a book from that profile. The book file stays in the library.
- The LAN pages work on a phone, with a menu button, cover grids, and form panels.
- Light, Dark, and Auto themes follow a theme cookie.
- A profile book opens a modal. Move and Remove each ask for confirmation.
- Devices shows one tile per reader, with a details page, a rename, and Forget this reader.
- A reader that does not send an id shows as Older reader. A later sync from a reader that does send an id does not invent a second Older reader tile.
- Settings saves a display timezone. Page times use that zone. The default is UTC.
- The book page shows the cover, the facts, and the profiles that are reading or have finished the book.
- Opening the gateway root redirects to the LAN pages.

### Firmware

- A progress post may include the reader id and the installed firmware version. The field is optional, and a failure to read it does not fail the post.

### Docs

- The firmware contract, the gateway notes, and the wiki describe the new pages, the reader records, the timezone, and the root redirect.

### Upgrade notes

- Rebuild the gateway, then publish the firmware so each reader reports its id.
- Forget the Older reader tile once all readers have updated.
