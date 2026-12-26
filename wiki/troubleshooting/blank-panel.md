# Blank panel

If the panel stays blank, remove both the battery and USB for about ten seconds, then connect USB, then the battery.

A failed boot init is tried once more. If that also fails, the error is printed, the rail stays off, and the book loop keeps running. The next paint tries power-on again.

Host tests cannot see the glass. A successful `./flash.sh` only means the files were copied.

If the SD card does not mount, the panel shows `no sd card`.
