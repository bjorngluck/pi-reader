# Bench results

Official bench: `mpremote run bench/pico/01_panel.py` through `04_gauge.py` on the Pico 2 W reader. The procedure is [bench/TEST_PLAN.md](../bench/TEST_PLAN.md). `bench/bench_refresh.py` is the legacy panel script. Bench results live in this file.

Recorded 2026-11-27 on a Pico 2 W. Partial refresh worked (`PARTIAL_OK yes`).

| Test | Result |
| --- | --- |
| Partial avg (s) | 0.381 (01, 40 partials, each 380 to 382 ms). 02 page turn 0.441. 06 at K=5, 0.440 to 0.442. |
| Full avg (s) | 2.589 (01 busy). 02 full 2.588. 06 full about 2.588. |
| Ghosting, best K | 5. 01 stayed clean through 40 partials. 06 at K=5 was fine, so K stays 5. |
| Idle current (mA) | B: 11 mA at 5.09 V, USB tester, panel asleep, CPU on. C: dormant, uA, pending. |
| Peak current per turn (mA) | not measured |
| mAh per 20 partial turns | not measured |
| mAh per 20 full refreshes | not measured |

## 2026-11-27 Pico 2 W

1. `01_panel.py`. Full BUSY 2589 ms. 40 partials, 380 to 382 ms. `PARTIAL_OK yes`. Ghosting still acceptable at 40 partials.
2. `02_sd_stream.py`, book gatsby2, page 5. `sd baud` 20 MHz. Read about 61 ms, decode about 17 ms, full 2588 ms, partial 441 ms. White page after the polarity fix.
3. `03_buttons_sleep.py` press mode. One line each for prev, next, menu, and back. Pass.
4. `04_gauge.py`. I2C address 0x36, version 0x0012. VCELL 4.050 V. SOC 83.03%. VSYS 4.65 to 4.70 V with USB attached.
5. `06_refresh.py`, K=5. Full about 2588 ms. Partial 440 to 442 ms. Ghosting fine. Keep K=5. Script 01 already showed 40 partials were clean.
6. SD init after a soft reset. Pass, no power cycle.
7. Reed GP7. Closed prints 0, open prints 1. With USB attached, the timed sleep returns at once and the 50 ms poll reports the real edge. Pass.
8. Sleep current. Point B about 11 mA at 5.09 V on a USB tester, panel asleep, CPU still running. Point C, dormant, meter on the uA range, not recorded yet.
