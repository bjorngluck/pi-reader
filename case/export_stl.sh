#!/bin/bash
# Exports the v0.4e STLs. Assembly pose into stl/v04e/, print pose (z=0 on the bed) into stl/v04e/print/.
cd "$(dirname "$0")"
mkdir -p stl/v04e/print
ex(){ openscad -D "part=\"$1\"" -o "$2" pi_reader_case.scad > /tmp/export_$1.log 2>&1 || echo "FAILED $1"; grep -i "warn" /tmp/export_$1.log | head -2; }
for p in back front bezel cover backer screen_pad battery_insert caps coupon_back_corner coupon_corner coupon_bezel_corner coupon_button_front coupon_pad coupon_cover_corner; do ex $p stl/v04e/$p.stl & done; wait
for p in back front bezel cover backer screen_pad battery_insert caps_black caps_white coupon_back_corner coupon_corner coupon_bezel_corner coupon_button_front coupon_pad coupon_cover_corner coupon_cap_black coupon_cap_white; do
  q=print_$p; case $p in caps_black|caps_white|coupon_cap_black|coupon_cap_white) q=print_$p;; esac
  ex $q stl/v04e/print/$p.stl & done; wait
ls -la stl/v04e stl/v04e/print
