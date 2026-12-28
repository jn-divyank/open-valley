# Open Valley

## ▶ [Enter Loud Springs](https://jn-divyank.github.io/open-valley/dream/)

## ▶ [Enter Open Valley](https://jn-divyank.github.io/open-valley/)

On a Quest, open one of these in the headset's browser and press **Enter in VR**. No login needed.

---

An alpine lake valley at the end of spring that you can walk through in a Meta Quest headset, or on a computer or phone. You start on the porch of a timber lodge. Everything you can see from there (meadow, pier, island, fir forest, hamlet, waterfall, hilltop oak) is a place you can walk to. There are three times of day: evening, morning and night.

**Second valley, a test:** Loud Springs. The cliffs of Lauterbrunnen flooded to a fjord, with floating islands, waterfalls and a huge moon. The far scenery is rendered once, offline, from the real terrain; only the island you walk on is drawn live. How it is made: [tools/dream/README.md](tools/dream/README.md).

It is a plain static website (WebGL and WebXR, built with three.js). It needs HTTPS for VR, and no server.

## Controls

| | Headset | Computer |
|---|---|---|
| Walk | left stick (click to run) | W A S D (Shift to run) |
| Turn / look | right stick | mouse |
| Teleport | right stick forward, trigger, or hand pinch | |
| Float up | hold right grip | Space |
| Time of day | A | 1, 2, 3 |
| Back to the lodge | B | H |
| Music | X | M |
| Comfort edges | Y | |
| Frame rate display | right stick click | `?stats` in the address |

On a phone: left thumb walks, right thumb looks.

## Address options

`?time=0..2` start time, `?stats` frame rate, `?q=0.1..1` fixed detail level (otherwise it adapts), `?scale=0.8` lower headset resolution.

## Working on it

    npm install
    node tools/build.mjs            # bundles src/ into public/app.js
    npx http-server public          # any static server works
    ./deploy.sh                     # publishes committed public/ to GitHub Pages

`public/` is the whole site. `node tools/walk.mjs` walks every path and checks walls; `node tools/vr.mjs out 1` runs an emulated Quest 2 session; `node tools/shot.mjs` takes pictures.

The models, textures and baked light in `public/assets` come from the scripts in `tools/`, which read the original downloads (`tools/fetch.mjs`). You only need them to change the models themselves.

## How it stays light enough for a Quest 2

- Light inside the lodge and on buildings is precomputed. Sun shadows are drawn once per time of day, not every frame.
- Nearby trees are real meshes; distant ones are photographs of the same trees from eight sides.
- Mountains are a simple mesh with a detailed baked normal, shadow and snow map.
- Grass, flowers and ferns exist only where you are looking.
- Detail drops automatically if the frame rate falls below the headset's.

## Credits

Models, textures and skies are from [Poly Haven](https://polyhaven.com) (CC0). Loud Springs uses terrain and aerial photos: Source: Federal Office of Topography swisstopo; its moon is from NASA's CGI Moon Kit. Sound is generated in the browser. Built with [three.js](https://threejs.org) (MIT). Textures are unpacked by the [Basis Universal](https://github.com/BinomialLLC/basis_universal) transcoder (Apache 2.0).
