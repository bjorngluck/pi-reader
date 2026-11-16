#!/bin/bash
# Exports the v0.4n STLs (one current design set, versions live in git): assembly pose into stl/, print pose (z=0 on the bed) into stl/print/,
# fit coupons into stl/print/coupons/.
cd "$(dirname "$0")"
mkdir -p stl/print/coupons
ex(){ openscad -D "part=\"$1\"" -D 'echo_tables=false' -o "$2" pi_reader_case.scad > /tmp/export_$1.log 2>&1 || echo "FAILED $1"; grep -i "warn" /tmp/export_$1.log | head -2; }
for p in back front bezel cover backer screen_pad battery_insert caps coupon_back_corner coupon_corner coupon_bezel_corner coupon_button_front coupon_pad coupon_cover_corner; do ex $p stl/$p.stl & done; wait
for p in back front bezel cover backer screen_pad battery_insert caps_black caps_white btnstrip_black btnstrip_white coupon_btnstrip_black coupon_btnstrip_white coupon_back_corner coupon_corner coupon_bezel_corner coupon_button_front coupon_pad coupon_cover_corner coupon_cap_black coupon_cap_white; do
  ex print_$p stl/print/$p.stl & done; wait
for c in amigo gauge hat_full switch bridge_hook; do ex cp_$c stl/print/coupons/coupon_fit_$c.stl & done; wait
# v0.4n: the SD fit coupon is the signed off standalone sd_coupon.scad (not a tray cut)
openscad -o stl/print/coupons/coupon_fit_sd.stl sd_coupon.scad > export_cp_sd.log 2>&1 || echo "FAILED cp_sd"
grep -i "warn" export_cp_sd.log | head -2
rm -f export_cp_sd.log
ls -la stl stl/print stl/print/coupons
