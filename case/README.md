# case

OpenSCAD case for the Pi Reader. Source is `pi_reader_case.scad`. Renders are in `png/`. Run `clash_test.sh` to repeat the clash check.

Print STLs for the current case live in `stl/print/` (print pose, z=0 on the bed). Assembly-pose copies of the same parts are in `stl/`. Rebuild both with `export_stl.sh`. Renders for the current case are in `png/`: `01_tray_parts_top.png`, `02_fit_coupons.png` and `03_hat_coupon.png`. The `stl` GitHub Actions workflow runs that export when files under `case/` change, and uploads a fresh build as the `pi-reader-stl` artifact. The workflow does not commit the files back. Versions are tracked by git history, commit messages and release tags, not by folders (decision 56).

Design notes: [`docs/hardware-design.md`](../docs/hardware-design.md), [`docs/print-guide.md`](../docs/print-guide.md), [`docs/bom.md`](../docs/bom.md), [`docs/decisions.md`](../docs/decisions.md).
