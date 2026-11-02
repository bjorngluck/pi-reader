#!/bin/bash
# usage: render.sh out.png part camera(7 values) [w h] [extra -D]; needs xvfb-run
cd "$(dirname "$0")"
xvfb-run -a openscad --preview --projection=o --colorscheme=Tomorrow -D "part=\"$2\"" --camera="$3" --imgsize=${4:-1200},${5:-1500} $6 -o png/v04/$1 pi_reader_case.scad 2>&1 | grep -i "error"
