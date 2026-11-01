# Firmware notes

Pico 2 W, MicroPython. Pins match `bench/pico/`.

## Reed

The cover reed is GP7, the other lead to GND, internal pull-up. A change on
that pin wakes the Pico, same as the four buttons (prev GP14, next GP15,
menu GP20, back GP21).

## App update from sync

A sync writes the new application into `/next` on the SD card and leaves the
current application in place. On the next boot the firmware checks `/next`.
If the check passes, `/next` becomes the running application. If a later boot
fails that check, the firmware rolls back to the previous application.

## Offline update

Copy an update onto the card at `/update` and boot. The same boot check and
rollback apply. No network is required.

## MicroPython core

The MicroPython runtime is not updated from the SD card. Flash a new UF2
over USB with the case open (hold BOOTSEL), or use the SWD header. The
application update paths above do not replace the core.
