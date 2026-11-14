#!/bin/bash
# usage: [RENDER=1] render.sh out.png part camera(7 values) [w h] [extra -D]; needs xvfb-run. RENDER=1 uses full CGAL render (keeps part colours in sections)
# Writes case/png/<out.png> (this script cds into case/).
cd "$(dirname "$0")"
MODE=${RENDER:+--render}; MODE=${MODE:---preview}
xvfb-run -a openscad $MODE --projection=o --colorscheme=Tomorrow -D "part=\"$2\"" --camera="$3" --imgsize=${4:-1200},${5:-1500} $6 -o png/$1 pi_reader_case.scad 2>&1 | grep -i "error"
