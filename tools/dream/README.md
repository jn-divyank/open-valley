# How Loud Springs is made

Everything far away is rendered once, offline, from the real shape of the Lauterbrunnen valley and then shown as pictures with depth. Only the island is drawn live.

`S` is a scratch folder outside the repository (about 5 GB). It needs Blender with Cycles, numpy, scipy, Pillow and tifffile under `S/bl`, and KTX-Software 4.4 for the textures. The first valley's `public/assets` supplies some leaves and trees.

## The far valley (`valley/`)

1. `dl.py S/geo`, `asm.py S`, `chm.py S`: swisstopo ground, surface and aerial photo; every tree found from the difference between surface and ground.
2. `warp.py S 2636120 1158800 870 0.92 2.15 0.28`, `smooth.py S`: flood to 870 m, stretch the far peaks, clean the steps in the scan.
3. `gcc -O3 -ffast-math -march=native -fopenmp -o mesh mesh.c -lm`, then `mesh S 3560 3600 8 870 6144 1130 -2 64` (land) and `mesh S isl 185 410 112 52 1  201 760 236 72 2  166 660 250 36 3  215 480 74 21 4  176 1200 470 66 5  229 400 128 17 6  193 1000 392 38 7  157 880 400 28 8` (floating islands: compass angle, distance, height, size, seed).
4. `getm.py`, `tex.py`, `fartree.py`, `hdr2npy.py`: Poly Haven rock, trees and sky.
5. `render.sh S`: renders the valley in ten pieces, mends flaws in the photo (`mend.py`) and smooths the light (`post.py`). `join.py` shows a seam.

## The island

- `isle.py`, `rocks.mjs`, `blossom.py`, `firs.py`: shape, scanned rocks, blossom tree, firs.
- `near.sh S`: places everything, bakes the light (`bake.cpp`, Embree), packs the files.
- `far.py`: turns the render into two picture layers with depth, sky, moons, floating islands, reflections and waterfall paths.
- `tex.mjs`: compresses textures. `build.mjs`: builds `public/dream/app.js` (`DEV=1` skips minifying).

## Checks

- `walk.mjs`: walks every path, the stairs and the islet; pushes against water, rocks, trees and edges.
- `vr.mjs OUT 1..5`: emulated Quest 2 with the real controls. Look at the pictures too: an earlier bug passed every number and only showed there.
- `page.mjs OUT desktop|phone`, `look.mjs`: pictures.
