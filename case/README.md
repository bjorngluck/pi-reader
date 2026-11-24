# case

OpenSCAD case for the Pi Reader, v0.4t (final design; v0.4t turned the Pico 180 deg so its USB points to the top edge, see decision 65). Source is `pi_reader_case.scad`, with `gauge_mount.scad` (the Pico Panel gauge mount, used unchanged), `sd_coupon.scad` and `pwr_coupon.scad` (the signed off fit coupons). Run `clash_test.sh` to repeat the clash check, and `../tools/wirecheck.py` and `../tools/bridgecheck.py` for the wires and bridges.

Print STLs for the current case live in `stl/print/` (print pose, z=0 on the bed), fit coupons in `stl/print/coupons/`. Assembly-pose copies of the same parts are in `stl/`. Rebuild all of them with `export_stl.sh`. The `stl` GitHub Actions workflow runs that export when files under `case/` change, and uploads a fresh build as the `pi-reader-stl` artifact. The workflow does not commit the files back. Versions are tracked by git history, commit messages and release tags, not by folders (decision 56).

Renders in `png/`:

- `10_exploded_iso.png`: exploded assembly, every layer labelled
- `11_exploded_side.png`: exploded side view
- `12_tray_assembled_top.png`: back tray with all boards and the harness, top view
- `13_gauge_amigo_gap.png`: gauge (plugs up, bottom aligned with the Amigo) and the cable gap to the Amigo
- `20_print_back.png` to `29_print_amigo_pwr_plunger.png`: one picture per printed part, in print pose
- `02_fit_coupons.png`: all fit coupons in print pose
- `03_hat_coupon.png`, `03_sd_coupon*.png`, `04_pwr_coupon.png`, `05_sd_in_tray.png`: the signed off HAT, microSD and PWR coupons

Design notes: [`docs/hardware-design.md`](../docs/hardware-design.md), [`docs/print-guide.md`](../docs/print-guide.md), [`docs/bom.md`](../docs/bom.md), [`docs/decisions.md`](../docs/decisions.md).
