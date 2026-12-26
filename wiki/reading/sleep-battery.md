# Cover sleep and battery

Reed GP7 is the cover. Level 0 is closed.

Closing the cover puts the panel to sleep, drives GP1 low, and calls timed `machine.lightsleep`. On battery each sleep slice is `sleep_poll_s` seconds, default 5. USB present polls instead of lightsleep.

Opening the cover or a button wakes the Pico. That first paint is a full refresh of the current screen. Opening the cover does not write `state.json`.

Five minutes with no button also cuts the rail. The rail stays on while reading.

## Charge and radio marks

Every paint stamps the MAX17048 charge at the portrait top right. If the gauge is missing, that corner shows VSYS volts. An open page also stamps the title at the top left.

A joined station adds a small arc just left of the charge. While the setup access point is up, that spot is a ring. The book loop itself has no radio.

## Daily post

Once a day, after the cover has stayed closed, the reader posts the reading place and the card, then sleeps. A failed post tries again the next time the cover closes. Book downloads stay on Sync books.
