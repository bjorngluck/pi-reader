# Profiles

`/profiles/<name>.json` remembers each book by `book_id`: `offset`, `size_px`, and `last_read`. `/sd/state.json` stores the active profile name.

One profile opens the last book on the saved page. Two or more boot on profile boxes.

Sync books posts the profiles. For each book the newer `last_read` wins. A tie keeps the copy the gateway already stored. The reply sets the clock.

Sync books also downloads each profile picture as a 184x276 bitmap. The daily post does not. The reader removes a picture only when the gateway has none.

The gateway profile page can change a name, replace a picture, or remove a picture. A rename keeps reading places. Sync books moves the local files, including a change of letter case. The daily post does not apply a rename.

The profile page lists books still being read and books finished. Tap a cover to Move the book to another profile or Remove it from this profile. Both ask for confirmation. Remove drops that profile's place. The book file stays on the gateway.

A deleted profile is removed on Sync books.
