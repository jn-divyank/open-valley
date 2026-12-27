#!/bin/bash
# Renders the valley in ten pieces, front first; finished pieces are kept, so it can be stopped and started again. About 1.5 hours on two slow cores. usage: render.sh <scratch> [samples multiplier]
S=$1; M=${2:-1}; cd "$(dirname "$0")"; export SKYK=.42 SUNK=4.8 SKYROT=-70.6 ADAPT=.07
i=0; for c in "0.375 0.50 14" "0.50 0.625 10" "0.625 0.7125 7" "0.7125 0.80 7" "0.2875 0.375 7" "0.20 0.2875 7" "0.80 0.90 6" "0.10 0.20 6" "0.90 1 6" "0 0.10 6"; do i=$((i+1)); set -- $c; [ -f $S/far/G$i/Normal.npy ] && continue; nice -n 12 $S/bl/blender.sh -b --factory-startup --python scene.py -- $S $S/far/G$i 8192 $(($3*M)) $1 $2 0 1 bg > $S/far/G$i.log 2>&1; done
for i in 1 2 3 4 5 6 7 8 9 10; do python3 -I mend.py $S $S/far/G$i && python3 -I post.py $S $S/far/G$i "" 1.5; done
