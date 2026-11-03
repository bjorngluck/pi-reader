#!/bin/bash
# v0.4e preview: targeted clash set (reed post / reed / harness rerouting / cover). VOL>0 is a real clash.
cd "$(dirname "$0")"
OUT=$(mktemp -d)
vol(){ python3 - "$1" <<'PY'
import re,sys
t=open(sys.argv[1]).read()
v=[tuple(map(float,m)) for m in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)',t)]
s=0.0
for i in range(0,len(v),3):
    a,b,c=v[i:i+3]
    s+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
print(round(abs(s),3))
PY
}
run(){ openscad -D "a=\"$1\"" -D "b=\"$2\"" -o $OUT/$1__$2.stl clash_test.scad >/dev/null 2>&1; [ -f $OUT/$1__$2.stl ] && echo "CONTACT $1 x $2 VOL=$(vol $OUT/$1__$2.stl)"; }
for p in back front bezel backer screen_pad battery_insert caps; do run comp_reed $p & done; wait
for p in back front bezel backer screen_pad battery_insert caps; do run comp_harness $p & done; wait
for p in back front bezel backer screen_pad battery_insert caps; do run comp_cmags $p & done; wait
for p in back front bezel backer screen_pad battery_insert caps; do run cover $p & done; wait
for p in comp_mags comp_harness comp_reed comp_cell comp_glass comp_pico comp_amigo comp_max comp_ribbon comp_hat comp_sd comp_plugs comp_cmags; do run cover $p & done; wait
for p in comp_mags comp_harness comp_cell comp_glass comp_pico comp_amigo comp_max comp_ribbon comp_hat comp_sd comp_plugs; do run comp_reed $p & done; wait
for p in comp_mags comp_harness comp_cell comp_glass comp_reed; do run comp_cmags $p & done; wait
for p in comp_cell comp_amigo comp_max comp_pico comp_sd comp_plugs comp_ribbon comp_hat comp_glass; do run comp_harness $p & done; wait
run back battery_insert; run back bezel; run back front; run bezel front; run battery_insert bezel
echo CLASHDONE
rm -rf $OUT
