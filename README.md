<p align="center">
  <img src="docs/media/banner.jpg" alt="The hidden waterfall, rendered from the live Three.js world" width="100%">
</p>

<h1 align="center">LOTUSWILD — THE HIDDEN WATERS</h1>

<p align="center">
  <i>A forest you can walk through in the browser. Every tree, petal, waterfall and bird call is made by code.</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Three.js-0.188-2b2b2b?style=flat-square" alt="Three.js 0.188">
  <img src="https://img.shields.io/badge/Blender-5.2.3_%2B_Python-c4657f?style=flat-square" alt="Blender 5.2.3 and Python">
  <img src="https://img.shields.io/badge/TypeScript_%2B_GLSL-Vite-2f5d50?style=flat-square" alt="TypeScript, GLSL and Vite">
  <img src="https://img.shields.io/badge/film-82_s_%C2%B7_1080p60-2b2b2b?style=flat-square" alt="82 second film, 1080p60">
  <img src="https://img.shields.io/badge/stock_assets-0-2f5d50?style=flat-square" alt="No stock assets">
  <img src="https://img.shields.io/badge/metered_API_cost-%240-c4657f?style=flat-square" alt="No metered API cost">
</p>

<p align="center">
  <a href="film/lotuswild_cinematic_1080p60.mp4"><b>▶ Watch the film</b></a> &nbsp;·&nbsp;
  <a href="film/lotuswild_timelapse_1080p.mp4"><b>▶ Watch the timelapse</b></a> &nbsp;·&nbsp;
  <a href="film/lotuswild_code_blender_final.mp4"><b>▶ Code, Blender, final</b></a> &nbsp;·&nbsp;
  <a href="#run-it">Run it</a> &nbsp;·&nbsp;
  <a href="docs/ASSET_CREDITS.md">Credits</a>
</p>

<br>

## What it is

A hidden valley with a lotus pond, a winding stream and a waterfall breaking over a cliff, under tall trees with
sunlight coming through the mist. You can watch an 82-second camera journey through it, or walk around it yourself.

Nothing was downloaded: no stock models, textures, footage or sounds. Python scripts build the models in Blender, GLSL
shaders draw the water and light, and even the birdsong and music are calculated from maths.

<p align="center">
  <img src="docs/media/code_blender_final.gif" alt="The waterfall as code, as a Blender model and in the final film" width="760"><br>
  <sub>The waterfall, three ways: its shader code · the Blender model · the final film</sub>
</p>

| | |
|:---:|:---:|
| <img src="docs/media/final_1_forest.jpg" width="430"><br><sub>Forest path</sub> | <img src="docs/media/final_2_pond.jpg" width="430"><br><sub>The pond</sub> |
| <img src="docs/media/final_3_lotus.jpg" width="430"><br><sub>Lotus flowers</sub> | <img src="docs/media/final_6_valley.jpg" width="430"><br><sub>The valley</sub> |

## Code → Blender → final

<p align="center">
  <img src="docs/media/lotus_code_blender_final.jpg" alt="Lotus: code, Blender model, final render" width="100%">
</p>
<p align="center">
  <img src="docs/media/waterfall_code_blender_final.jpg" alt="Waterfall: code, Blender model, final render" width="100%">
</p>

<details>
<summary><b>More from Blender</b></summary>
<br>

| | |
|:---:|:---:|
| <img src="docs/media/blender_1_lotus.jpg" width="430"><br><sub>Lotus</sub> | <img src="docs/media/blender_2_tree.jpg" width="430"><br><sub>Tree with roots</sub> |
| <img src="docs/media/blender_3_waterfall.jpg" width="430"><br><sub>Waterfall</sub> | <img src="docs/media/blender_4_wireframe.jpg" width="430"><br><sub>Wireframe</sub> |
| <img src="docs/media/blender_5_valley.jpg" width="430"><br><sub>Valley</sub> | <img src="docs/media/blender_6_ecosystem.jpg" width="430"><br><sub>Geometry Nodes ecosystem</sub> |

</details>

## The videos

| Video | Length | What it shows |
|---|---:|---|
| [Film](film/lotuswild_cinematic_1080p60.mp4) | 1:22 | Eight shots, 4,920 frames, rendered one by one from the same world you can walk in, with the original score. |
| [Timelapse](film/lotuswild_timelapse_1080p.mp4) | 4:37 | The build in 18 stages, cut from real recordings of the coding session, Blender and the browser. |
| [Code, Blender, final](film/lotuswild_code_blender_final.mp4) | 0:50 | The three sides playing together: valley, trees, lotus, waterfall, forest. |

The timelapse uses only genuine footage, and each pane shows when it was recorded. Some Blender footage is a tour of the
finished models filmed later the same morning, and the water-shader stage shows an earlier version of the falls. In the
three-side video the typing is an animation of the project's real code, not a screen recording.

## How it was made

```mermaid
flowchart LR
  PY["Python<br/>generators"]
  BL["Blender<br/>models · scatter · camera"]
  GL["GLB models<br/>PNG textures"]
  TS["Three.js world<br/>TypeScript · GLSL"]
  SY["Python synth<br/>5 sound layers"]
  WEB["🌿 Walkable forest"]
  FR["Puppeteer<br/>4,920 frames"]
  FF["FFmpeg"]
  FILM["🎬 Film<br/>82 s"]
  PY --> BL --> GL --> TS --> WEB
  SY --> TS
  TS --> FR --> FF --> FILM
  SY --> FF
  classDef make fill:#f7e3ea,stroke:#c4657f,color:#2b2b2b
  classDef out fill:#e2efe9,stroke:#2f5d50,color:#2b2b2b
  class PY,BL,GL,SY make
  class WEB,FILM out
```

| Part | How it works |
|---|---|
| Land | [`generate_terrain.py`](blender/generate_terrain.py) shapes the valley from layered noise, then carves the pond, streams and cliff ledges into it. |
| Trees | [`generate_forest.py`](blender/generate_forest.py) grows trunks, branches and roots. Leaves are modelled as real geometry first, then baked to textures. |
| Lotus | [`generate_lotus.py`](blender/generate_lotus.py) builds curved, veined petals in rings, from closed bud to open flower, plus lily pads, reeds and grasses. |
| Ecosystem | [`build_scatter.py`](blender/build_scatter.py) creates a Geometry Nodes group that plants everything by slope, distance to water and paths. |
| Waterfall | [`generate_waterfall.py`](blender/generate_waterfall.py) simulates the drop against the cliff so sheets break on ledges. [`Waterfalls.ts`](src/environment/Waterfalls.ts) tears them into falling strands and froth. |
| Pond and stream | [`water.glsl`](src/shaders/water.glsl) mixes mirror reflections, refraction, depth colour and ripples; [`caustics.glsl`](src/shaders/caustics.glsl) paints the moving light on the pond bed. |
| Light and mist | [`SceneManager.ts`](src/core/SceneManager.ts) handles sun shadows, light shafts, ambient occlusion, depth of field, bloom and colour. |
| Wildlife | Birds, butterflies, fish, insects and frogs, in [`src/wildlife`](src/wildlife). |
| Film | [`ShotManager.ts`](src/cinematic/ShotManager.ts) holds the eight shots. Every frame blends three moments in time for natural motion blur. |

## Sound

[`tools/audio/synth.py`](tools/audio/synth.py) makes five layers from maths, with no recordings or samples: **forest,
pond, stream, waterfall and music**.

- Birds sing in five styles: thrush, tit, warbler, dove and wren.
- The score has warm string-like pads, a soft piano and harp melody, and a breathy flute.
- While you walk, each body of water gets louder as you get closer.

## Tech stack

| Where | Tools |
|---|---|
| 3D world | Three.js 0.188, WebGL, TypeScript, Vite |
| Shaders | GLSL |
| Models and textures | Blender 5.2.3, Python, numpy, Draco-compressed GLB |
| Sound and music | Python, numpy, Web Audio |
| Film and timelapse | Puppeteer with Chrome, FFmpeg |
| AI model | Claude Opus 5.6 (`claude-opus-5-6`) in Claude Code |
| Computer | One Windows laptop with an RTX 3050 (6 GB) |

The models add up to 198 meshes and about 924,000 triangles in roughly 6 MB of GLB files, including the simpler versions
used at a distance.

## Total spend

| | |
|---|---:|
| Metered API charges | **$0** (used on a Claude Team plan) |
| Stock assets and paid generators | **$0** |
| Tokens for the forest and the film | **46.1 M** |
| — input | 45.7 M, of which 97% were cached re-reads |
| — output | 0.39 M |
| Tokens including the extra video, images and this repository | about 57 M |

Token counts come from the session's own usage records. The labels in the videos show 46.1M, the count when they were made.

## Run it

Requires Node 22+ and a browser with WebGL 2. A dedicated graphics card is recommended.

```bash
npm install
npm run dev        # open http://127.0.0.1:5847
npm run build      # type-check and write a production build to dist/
```

Choose **Watch the film** or **Walk the forest**.

| Control | Action |
|---|---|
| W A S D or arrows | Move |
| Drag | Look around |
| Q and E | Lower or raise yourself |
| Shift | Move faster |
| H | Hide or show the controls |

**Open the Blender scene:** [`blender/lotuswild.blend`](blender/lotuswild.blend), in Blender 5.2 or newer. Keep it inside
the repository so it finds its textures.

**Rebuild a model:** in Blender's Python console, with your own path:

```python
import sys; sys.path.insert(0, r"path/to/repo/blender")
import generate_lotus; generate_lotus.run()    # rewrites public/models/lotus.glb
```

**Render the film (Windows):** needs Chrome and FFmpeg. The capture scripts were written for the original computer, so check
the program paths inside them first.

## Repository layout

```
src/                 the walkable world: core, environment, shaders, wildlife, cinematic, audio
public/              what the browser loads: models, textures, terrain data, sound, Draco decoder
blender/             lotuswild.blend and the Python scripts that generate every model and texture
film/                the finished film, timelapse and three-side video
tools/audio/         synthesiser for the soundscape and music
tools/film/          frame-by-frame film renderer and encoder
tools/timelapse/     timelapse editor and token counter
tools/capture/       window recorders and the live Blender link used during development
tools/social/        code pictures and the three-side video
tools/dev/           small test and comparison helpers
docs/                credits and README media
```

Raw recordings (1.4 GB), rendered frames and full-quality masters stay local and are not committed.

## Credits and licence

- Creative direction: [@sn3hhaa](https://github.com/sn3hhaa) (X [@sn3hhaa](https://x.com/sn3hhaa)). Code written with Claude Code.
- Third-party software and its licences: [docs/ASSET_CREDITS.md](docs/ASSET_CREDITS.md).
- No open-source licence has been chosen; all rights in the original work are reserved by the author.
