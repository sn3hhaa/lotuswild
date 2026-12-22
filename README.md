<p align="center">
  <img src="docs/media/banner.jpg" alt="Pink lotus flowers on a dark forest pond, a frame from the film" width="100%">
</p>

<h1 align="center">LOTUSWILD — THE HIDDEN WATERS</h1>

<p align="center">
  <i>A short film made entirely with code. Every tree, petal, waterfall, bird call and camera move.</i>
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
  <a href="#how-it-was-made">How it was made</a> &nbsp;·&nbsp;
  <a href="docs/ASSET_CREDITS.md">Credits</a>
</p>

<br>

## What it is

LOTUSWILD is an 82-second cinematic film of a hidden valley: a misty forest, a lotus pond, a winding stream and a
waterfall breaking over a cliff. **No camera, no stock footage and no video-generation AI were used. It is all code.**

Python scripts build the models in Blender, shaders draw the water and light, and the camera follows a scripted route.
Even the birdsong and music are calculated from maths. The film was then rendered one frame at a time, 4,920 in total.

| | |
|:---:|:---:|
| <img src="docs/media/final_pond.jpg" width="430"><br><sub>The pond</sub> | <img src="docs/media/final_waterfall.jpg" width="430"><br><sub>The waterfall</sub> |
| <img src="docs/media/final_forest.jpg" width="430"><br><sub>The forest path</sub> | <img src="docs/media/final_lotus.jpg" width="430"><br><sub>Lotus flowers</sub> |

## Code → Blender → final

<p align="center">
  <img src="docs/media/lotus_code_blender_final.jpg" alt="Lotus: code, Blender model, final film" width="100%">
</p>
<p align="center">
  <img src="docs/media/tree_code_blender_final.jpg" alt="Tree: code, Blender model, final film" width="100%">
</p>
<p align="center">
  <img src="docs/media/waterfall_code_blender_final.jpg" alt="Waterfall: code, Blender model, final film" width="100%">
</p>

<p align="center"><a href="film/lotuswild_code_blender_final.mp4"><b>▶ Watch all three sides playing together</b></a></p>

## In Blender

| | | |
|:---:|:---:|:---:|
| <img src="docs/media/blender_lotus.jpg" width="280"><br><sub>Lotus</sub> | <img src="docs/media/blender_tree.jpg" width="280"><br><sub>Tree with roots</sub> | <img src="docs/media/blender_valley.jpg" width="280"><br><sub>The valley</sub> |

## The code

| | | |
|:---:|:---:|:---:|
| <img src="docs/media/code_lotus.jpg" width="280"><br><sub>Lotus petals (Python)</sub> | <img src="docs/media/code_tree.jpg" width="280"><br><sub>Tree growth (Python)</sub> | <img src="docs/media/code_waterfall.jpg" width="280"><br><sub>Waterfall shader (GLSL)</sub> |

## The videos

| Video | Length | What it shows |
|---|---:|---|
| [Film](film/lotuswild_cinematic_1080p60.mp4) | 1:22 | The finished film: eight shots, 4,920 frames rendered one by one, with an original score. |
| [Timelapse](film/lotuswild_timelapse_1080p.mp4) | 4:37 | The build in 18 stages, cut from real recordings of the coding session, Blender and the live 3D scene. |
| [Code, Blender, final](film/lotuswild_code_blender_final.mp4) | 0:50 | The three sides playing together: valley, trees, lotus, waterfall, forest. |

**Full quality:** the copies above are compressed to fit GitHub's file limit. The full-quality versions are in the
[v1.0 release](https://github.com/sn3hhaa/lotuswild/releases/tag/v1.0).

The timelapse uses only genuine footage, and each pane shows when it was recorded. Some Blender footage is a tour of the
finished models filmed later the same morning, and the water-shader stage shows an earlier version of the falls. In the
three-side video the typing is an animation of the project's real code, not a screen recording, and the
Blender side is rendered from the project's own Blender file.

## How it was made

```mermaid
flowchart LR
  PY["Python<br/>generators"]
  BL["Blender<br/>models · scatter · camera"]
  GL["GLB models<br/>PNG textures"]
  TS["Three.js scene<br/>TypeScript · GLSL"]
  SY["Python synth<br/>5 sound layers"]
  FR["Puppeteer<br/>4,920 frames"]
  FF["FFmpeg"]
  FILM["🎬 Film<br/>82 s"]
  PY --> BL --> GL --> TS --> FR --> FF --> FILM
  SY --> FF
  classDef make fill:#f7e3ea,stroke:#c4657f,color:#2b2b2b
  classDef out fill:#e2efe9,stroke:#2f5d50,color:#2b2b2b
  class PY,BL,GL,SY make
  class FILM out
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
- Each body of water gets louder as the camera moves closer to it.

## Tech stack

| Where | Tools |
|---|---|
| Scene and rendering | Three.js 0.188, TypeScript, Vite |
| Shaders | GLSL |
| Models and textures | Blender 5.2.3, Python, numpy, Draco-compressed GLB |
| Sound and music | Python, numpy |
| Film frames and editing | Puppeteer, FFmpeg |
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

## Rebuild it

The finished videos are in [`film/`](film), so nothing needs installing to watch them. To work on the scene yourself, you
need Node 22+ and a dedicated graphics card:

```bash
npm install
npm run dev        # opens the live scene the film is rendered from
npm run build      # type-check and build
```

**Open the Blender scene:** [`blender/lotuswild.blend`](blender/lotuswild.blend), in Blender 5.2 or newer. Keep it inside
the repository so it finds its textures.

**Rebuild a model:** in Blender's Python console, with your own path:

```python
import sys; sys.path.insert(0, r"path/to/repo/blender")
import generate_lotus; generate_lotus.run()    # rewrites public/models/lotus.glb
```

**Render the film:** with Chrome and FFmpeg installed and `npm run dev` running, open the scene in a Chrome window started with
`--remote-debugging-port=9477` and its own `--user-data-dir`, at `http://127.0.0.1:5847/?fps=4`, then run `npm run render`. It saves the film frame by frame.

## Repository layout

```
src/                 the film's 3D scene: core, environment, shaders, wildlife, cinematic, audio
public/              what the scene loads: models, textures, terrain data, sound, Draco decoder
blender/             lotuswild.blend and the Python scripts that generate every model and texture
film/                the finished film, timelapse and three-side video
tools/audio/         synthesiser for the soundscape and music
tools/film/          frame-by-frame film renderer, encoder and labels
tools/timelapse/     timelapse editor and token counter
tools/social/        code pictures and the three-side video
docs/                credits and README media
```

Raw recordings and individual rendered frames are not included.

## Credits and licence

- Creative direction: [@sn3hhaa](https://github.com/sn3hhaa) (X [@sn3hhaa](https://x.com/sn3hhaa)). Code written with Claude Code.
- Third-party software and its licences: [docs/ASSET_CREDITS.md](docs/ASSET_CREDITS.md).
- No open-source licence has been chosen; all rights in the original work are reserved by the author.
