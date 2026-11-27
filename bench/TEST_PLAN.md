# Pico bench test plan

The Zero 2 W rig is dropped. The official bench is `mpremote run` of `bench/pico/01_panel.py`, `02_sd_stream.py`, `03_buttons_sleep.py`, and `04_gauge.py` on the real reader. Flash MicroPython, copy `epd75.py` and `sdcard.py`, then run the scripts in that order. What each script prints is in `pico/README.md`. Record partial and full times and ghosting in [docs/bench.md](../docs/bench.md). The sleep-current measurement is not part of this bench.

`bench_refresh.py` is legacy. The steps below are the old Zero procedure, kept so the script's flags stay documented. They are not the bench gate.

## Legacy: Zero 2 W and bench_refresh.py

Goal: measure partial vs full refresh time, judge ghosting, and measure current per page turn.

## 0. Prep

- Panel sold after 2023-10-24 (needed for partial refresh).
- HAT on the Zero, SPI enabled, Waveshare library on the python path (see `README.md`).
- A book file from the renderer with at least 30 pages.
- Phone on a stand for photos, same light and distance every time.

## 1. Partial vs full refresh timing

1. Run `bench_refresh.py --pages 30 --full-every 0 --out partial.csv`. Page 1 is full, the rest partial.
2. Run `bench_refresh.py --pages 30 --full-every 1 --out full.csv`. Every page is full.
3. Compare the averages printed at the end. Expected from the datasheet: full about 5 s, partial about 0.3 s.
4. Record both averages and the worst single page in the results table below.

## 2. Ghosting cycle

1. Run `bench_refresh.py --pages 30 --full-every 10 --out k10.csv`. Photograph the panel after pages 1, 5, 9 (just before the full refresh), 10 (just after), and 20.
2. Judge by photo: is the previous page still visible in the white areas, and does it clear after the full refresh?
3. Repeat with `--full-every 5` and `--full-every 20`.
4. Pick the largest K where ghosting is still acceptable. That is the default for the firmware.

## 3. Current per page turn

1. Put a USB power tester inline on the Zero supply. Use a fixed supply, not the battery.
2. Let the Zero idle with the panel asleep for a minute, note the idle current.
3. Reset the tester's peak and mAh counters.
4. Run 20 partial page turns (`--pages 21 --full-every 0`).
5. Read the peak current and the mAh used. Subtract idle current times run time to get the page turn cost.
6. Divide by 20 for mAh per turn. Repeat with 20 full refreshes (`--pages 20 --full-every 1`).

Note: the Zero does not deep sleep, so idle dominates. This number is for the panel only and will be compared with the Pico later.

## Results

Bench results live in [docs/bench.md](../docs/bench.md). Record both averages
and the worst single page there.
