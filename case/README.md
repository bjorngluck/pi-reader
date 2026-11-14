# case

OpenSCAD case for the Pi Reader. Source is `pi_reader_case.scad`. Renders are in `png/`. Run `clash_test.sh` to repeat the clash check.

Print STLs for the current case live in `stl/v04e/print/` (print pose, z=0 on the bed). Assembly-pose copies of the same parts are in `stl/v04e/`. Rebuild both with `export_stl.sh`. The `stl` GitHub Actions workflow runs that export when files under `case/` change, and uploads a fresh build as the `pi-reader-stl` artifact. The workflow does not commit the files back. Older STLs in `stl/` and `stl/print/` are earlier drafts.

Design notes: [`docs/hardware-design.md`](../docs/hardware-design.md), [`docs/print-guide.md`](../docs/print-guide.md), [`docs/bom.md`](../docs/bom.md), [`docs/decisions.md`](../docs/decisions.md).
