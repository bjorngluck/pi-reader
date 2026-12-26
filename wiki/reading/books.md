# Books and shelf

Books live in `/books/`. A file is `<title>.s<px>.epbk`. A name without the size suffix, and a file that does not start with `EPBK`, is skipped.

## Shelf

Books opens a shelf of small boxes, two columns and two rows. Next and previous move one title. The other books in that group of four stay on the screen. Holding next for 600 ms jumps to the first book of the next group of four.

A book with a cover block shows that 184x276 picture, with the title under the box. A book without one shows the title.

One text size opens the book. Several sizes are a row of boxes, and menu on a size opens that file.

## Sync

House, Settings, Sync books downloads every missing book from the gateway, including each text size of one title. A file already on the card is skipped unless the gateway size or cover id differs. Home cancels the sync.

See [Upload and convert](../books/upload.md).
