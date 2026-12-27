#!/bin/bash
# Rebuilds the walkable island: placement, light, packing. usage: near.sh <scratch>
set -e; S=$1; cd "$(dirname "$0")/../.."; export LD_LIBRARY_PATH=$S/bl/em/root/usr/lib/aarch64-linux-gnu; B="$S/tools/bake $S/near/soup.bin $S/near/env.bin"
[ "$2" = shape ] && python3 -I tools/dream/isle.py $S
python3 -I tools/dream/place.py $S public/assets | grep -E "rocks |near tris|soup|trees|ground"
$B $S/near/q_rocks.bin $S/near/l_rocks.bin 96 24; $B $S/near/q_trees.bin $S/near/l_trees.bin 64 16; $B $S/near/q_float.bin $S/near/l_float.bin 128 32; $B $S/near/q_ground.bin $S/near/l_ground.bin ${RAYS:-72} 16
python3 -I tools/dream/pack.py $S public/dream/a; node tools/dream/tex.mjs $S/ph $S/near public/dream/a $S/ktxdl/KTX-Software-4.4.2-Linux-arm64 light
