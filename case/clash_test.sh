#!/bin/bash
# Runs every pair (components vs printed parts, printed vs printed, components vs components, joint clearance).
# Prints only pairs that have contact; VOL is the overlap volume in mm3 (0 = face contact only, anything else is a real clash).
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
COMPS="comp_cmags comp_glass comp_ribbon comp_hat comp_cell comp_amigo comp_max comp_pico comp_sd comp_reed comp_mags comp_harness comp_plugs"
PRINTED="back front bezel cover backer screen_pad battery_insert caps"
for c in $COMPS; do for p in $PRINTED; do run $c $p & done; wait; done
for p in $PRINTED; do run comp_tact $p & done; wait
for c in comp_tact; do for d in comp_harness; do run $c $d & done; done; wait
for x in $PRINTED; do for y in $PRINTED; do [[ "$x" < "$y" ]] && run $x $y & done; wait; done
for x in $COMPS; do for y in $COMPS; do [[ "$x" < "$y" ]] && run $x $y & done; wait; done
run tongue_grown back; run tongue_grown bezel; run tongue back
run tongue comp_glass; run tongue comp_sd; run tongue comp_pico; run tongue comp_amigo; run tongue comp_max; run tongue comp_ribbon
echo "done, probes tongue_grown x back and tongue_grown x bezel must not appear above (tongue x back is a plain contact check with the groove, expect none)"
rm -rf $OUT
