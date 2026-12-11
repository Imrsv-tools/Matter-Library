# The parity rig's render job — the contract a renderer driver implements

*Written at the Phase05 close (2026-09-27) as the hand-off to Phase06 (the Unreal test runtime).*
*The code is the authority where this page and it disagree: `tools/parity/job.py` writes a job,
`drivers/storm.py` and `drivers/blender_render.py` are the two reference drivers, and
`drivers/unreal.py` (Phase06) is the third: §The Unreal driver below.*

A **render job** asks a renderer for pictures of **one material**, under **a list of slider
settings**, in **one test scene**, from **a few fixed views**. The rig (`rig.py`) writes the job,
runs every driver on it, then compares the pictures. A new renderer (Unreal) joins by adding a
driver that reads the same job and writes its pictures under its own folder, `<out_dir>/unreal/`.
The sheet already has an Unreal column; it fills once those files exist.

```
uv run tools/parity/rig.py <article> [--sweep]      # writes the job, runs the drivers, scores
<driver> <out_dir>/job.json                          # what each driver is given
```

## `job.json`

```json
{
  "format": 1,
  "article": {"name": "<stem>", "path": "<abs path to the .mtlx>",
              "master": "Opaque | TwoLayer | Masked | Hair | HairStrand | Emissive | TranslucentThin | TranslucentThick | Subsurface",
              "meters_per_tile": 0.1},
  "scene": "<abs path to tools/parity/scene/test_scene.usda>",
  "camera": "/World/Cam",
  "views": {
    "wide":  {"camera": "/World/Cam",      "suffix": ""},
    "close": {"camera": "/World/CamClose", "suffix": "__close"},
    "dim":   {"camera": "/World/Cam",      "suffix": "__dim", "exposure": -4.0},
    "side":  {"camera": "/World/CamSide",  "suffix": "__side", "hide": ["/World/Subjects/Sphere"]}
  },
  "subjects": ["/World/Subjects/Sphere", "/World/Subjects/Cube", "/World/Subjects/Floor"],
  "width": 512,
  "samples": 128,
  "storm_supersample": 4,
  "settings": [
    {"id": "defaults", "label": "defaults", "set": {}, "scene": "<abs>/scenes/defaults.usda"},
    {"id": "roughness_m05", "label": "roughness -0.5", "port": "roughness_bias",
     "set": {"roughness_bias": -0.5}, "scene": "<abs>/scenes/roughness_m05.usda"}
  ],
  "out_dir": "<abs path>"
}
```

| Field | Meaning for a driver |
|---|---|
| `article.path` | The article to render. A driver that cannot evaluate MaterialX directly (Blender, Unreal) builds the material on its own master for `article.master`, from the `.mtlx` (Blender: `blender/masters/load_article.py`). |
| `article.meters_per_tile` | Already applied: each setting's scene rescales the subjects' `st` by it. A driver does nothing with it. |
| `views` | Render **every setting from every view**. The `dim` view exists only for an **Emissive** article: the same camera at `exposure` stops (a multiply by 2^exposure in linear light, before the display encode). The `side` view *(added 2026-10-05)* exists only for a **see-through** article (TranslucentThin, TranslucentThick): the cube's flat front face from the side, the wall behind it, with the prims in its `hide` left out of the picture and of its mask, as a character view's are. It is the view that shows whether what is seen through the article is moved: a thin wall must leave the wall's lines straight, a solid must move them ([MasterSet](../../docs/specs/Ontology/MasterSet.md) §Material-settings intent). |
| `subjects` | The three meshes the article is bound to. Everything else (the ruler, the UV-grid wall) is scene furniture with UsdPreviewSurface materials. |
| `width` | Square output, `width` × `width`. |
| `samples` | A path tracer's samples per pixel (Blender: Cycles, denoised). The Blender driver renders on the first device that can actually render, OptiX, CUDA, Metal, then the CPU, and names it in `blender.log`; a listed graphics device that cannot render is passed over *(2026-10-05; before it, the job failed)*. `MATTER_BLENDER_DEVICE=cpu` or `=gpu` forces the choice. The CPU's pictures differ from the card's by noise only (measured on Glass_Clear: under half an 8-bit code on average; Metal against the CPU on StainlessSteel_Polished's sweep, mean dE2000 0.02 over the subjects, 0.11 on the worst picture). |
| `storm_supersample` | Storm only: it renders at `width × n` and is box-filtered down, because `usdrecord` has no anti-aliasing. A real-time renderer with its own anti-aliasing can ignore it; one without should do the same. |
| `settings[].set` | The Creator sliders to move from the article's own values, by frozen port name (LCDSchema §Creator subset): floats, `[x, y]` for `uv_scale`/`uv_offset`, `[r, g, b]` for `base_color_tint`. |
| `settings[].scene` | A USD file per setting that sublayers the test scene and adds the article (referenced at `/World/Library`, bound to the subjects), the subjects' rescaled `st`, and each moved slider **by the carrier rule** (a value on the bound Material's `inputs:<port>`, connected from `NG_<stem>`). A driver that imports USD can load this file; one that cannot reads `set` instead. |

## The character job *(added 2026-09-27, Phase07 step 7.4)*

`rig.py --character [<skin>]` renders the **MakeHuman body** (`scene/character_scene.usda`, built by `scene/build_character.py` from pinned CC0 sources) with **one article per part**. The job carries three more fields, and a driver that reads them handles both kinds of job:

```json
{
  "mode": "character",
  "bindings": [{"subject": "/World/Character/Body", "article": {"name": "…", "path": "…", "master": "Subsurface", "meters_per_tile": 0.01}}],
  "subjects": ["/World/Character/Body"],
  "mask_colours": {"/World/Character/Body": [1, 0, 0]},
  "views": {"wide": {"camera": "/World/Cam", "suffix": "", "label": "whole body"},
            "face": {"camera": "/World/CamFace", "suffix": "__face", "label": "face"},
            "mouth": {"camera": "/World/CamMouth", "suffix": "__mouth", "label": "mouth, face hidden",
                      "hide": ["/World/Character/Body", "/World/Character/Lips"]},
            "…": "hand, waist, feet"}
}
```

| Field | Meaning for a driver |
|---|---|
| `bindings` | Build each distinct article on its master once, and assign it to its `subject`. A test-scene job has no `bindings`: `article` goes on every subject. `article` is still present (the first binding), for a driver that reads only it. |
| `mask_colours` | The mask's flat colour per subject (the test scene's default is sphere red, cube green, floor blue). The rig scores each colour as its own region. |
| `settings` | The defaults only. Sliders are swept on the test scene. |
| `bindings[].cutout_map` | *(Phase07 7.6)* The mesh's cut-out map (a one-channel PNG, white = strand), on a cut-out part (`Hair`, `Brows`, `Lashes`) bound to an article that declares `cutout_map` ([LCDSchema §Cut-out map](../../docs/specs/Contract/LCDSchema.md#cut-out-map-the-meshs-supplied-at-binding)). Build one material per (article, map): the setting scene does the same, one `Library_<i>` Material instance per map carrying `asset inputs:cutout_map` connected into the article. Sample it on the mesh's `st` **directly** (not through the article's placement), feed the master's opacity: **Masked** thresholds it at the article's `opacity_cutoff`; **Hair** *(Phase08 8.1)* takes it as soft coverage, unthresholded. Absent: no map, so the card is solid. *(Phase09: the map comes from the library's fit set, `MatterLibrary/textures/fit/makehuman/`.)* |
| `bindings[].base_color_map` | *(Phase09 9.1)* The mesh's picture (an sRGB PNG from the fit set), on a fit part bound to an article that declares `base_color_map` ([LCDSchema §Base colour map](../../docs/specs/Contract/LCDSchema.md#base-colour-map-the-meshs-picture-supplied-at-binding)). One material per (article, maps), as for `cutout_map`; sample it on the mesh's `st` directly and **multiply** it into the article's base colour ahead of the tint. Absent: the article's own colour. |
| `bindings[].makeup_color_map`, `bindings[].makeup_finish_map` | *(Phase26 26.1)* The character's makeup layer, the reference merge's two pictures (`rig.py --makeup <composition>`), on a part bound to an article that declares the makeup inputs ([LCDSchema §Makeup layer](../../docs/specs/Contract/LCDSchema.md#makeup-layer-the-characters-supplied-at-binding)). Sample both on the mesh's `st` directly. The colour picture is RGBA: RGB sRGB-encoded, A straight coverage read linear; the finish picture is linear (R a target roughness, G its coverage). Mix them as the section says. Absent: the bare skin. *(2026-11-17, #431: Storm and Blender read them; the Unreal driver draws `makeup` instead.)* |
| `makeup` | *(2026-11-17, #431)* The makeup list itself (the `--makeup` file), on a job that wears makeup. The Unreal master draws its pieces per pixel, from the list (`drivers/unreal.py` `makeup_inputs`), not from the two pictures. |
| `views[].hide` | Prims to hide for that view only *(Phase07 7.5)*. The `mouth` view hides the body and lips, because MakeHuman's mouth is closed. Storm: `token visibility = "invisible"` in the view's wrapper layer. Blender: `hide_render`. The mask for that view leaves them out too. |

- **The parts** (one per substance, Phase07 ruling L1): `Body`, `Lips`, `Nails`, `Cornea`, `Pupil`, `Iris`, `Sclera`, `Teeth`, `Gums`, `Tongue`, `Shirt`, `Trousers`, `Shoes`, *(Phase08 8.3)* `Soles` (the shoe's underside island plus the four edge loops above it, a `grow` rule: the sole slab up to the upper's seam), and (7.6) the cut-out cards `Hair`, `Brows`, `Lashes` (MakeHuman's CC0 `bob02`, `eyebrow001` and `eyelashes01`, two-sided). `build_character.py` splits MakeHuman's meshes into them by a per-face rule (MPFB2's CC0 region masks for lips and nails; the eye's and the teeth's own textures; a UV rectangle for the jeans), and drops the body faces a garment's `.mhclo` marks as covered, as MakeHuman does. An **unbound** part keeps the scene's grey `UsdPreviewSurface` (`/World/Looks/Unbound`).
- **The cast** (`rig.py` `CHARACTER_CAST`, `cast_for`): the skin is the positional argument, and *(Phase08 8.2)* its tone's lips and nails come with it by the shared Variant token (`Skin_FitzpatrickIV` → `Lips_FitzpatrickIV`, `Nail_FitzpatrickIV`); a skin with no such pair keeps `Lips_Natural` and `Nail_Natural`.
- **The views:** whole body, face, hand, mouth (face hidden), waist, feet.
- **Scoring:** each part is its mask colour, **and a pixel counts only when its eight neighbours are the same colour**, so an anti-aliased edge between two parts (whose blend can equal a third part's colour) is in no region. Parts behind the cornea (iris, pupil, sclera) are scored as the cornea: the eye as seen.
- **UVs:** the scene's `st` is in **metres per part**, like the test scene's subjects. MakeHuman's own UVs are one 0–1 atlas over the whole body (1 UV unit ≈ 1.69 m on the body), so the build scales each part's UVs by its measured median density; the setting scene then divides the bound parts' `st` by the article's `meters_per_tile`. The atlas's islands are not all at the median (body p5–p95: 0.8–2.6 m per UV unit), so detail still varies in size across the body. **An Unreal driver must import the setting scene's `st`, not the mesh's own UVs.** The exception is a cut-out part (7.6): its `st` stays the source atlas its map is drawn on, and it is not rescaled.
- **Scale view** *(Phase19 19.3)*: `rig.py --character [<article>] --scale-view` binds each part to the scale grid nearest its article's size ([LCDSchema §Scale view](../../docs/specs/Contract/LCDSchema.md#scale-view-the-swap-rule-a-scale-grid-tests)), into `<out>__scale_view`. The bindings are ordinary grid articles, so a driver needs nothing new: the setting scene divides each part's `st` by the grid's tile, and a cut-out part keeps its atlas, drawing one grid tile per atlas unit. The job adds `scale_view` (`stands_for`: part → the article it replaces; `off_scale`), which only the scorecard reads.
- **No floor and no wall:** the dome is the background. The lighting rules below (matched lighting, colour, units) are unchanged.

## What a driver writes

- `<out_dir>/<tool>/<setting id><view suffix>.png` — 8-bit sRGB, `width` × `width`, one per setting per view.
- The masks are written once, by the Blender driver: `<out_dir>/mask<view suffix>.png`, one flat colour per subject (sphere red, cube green, floor blue) on black. Another driver does not need to write them. *(Phase06: the Unreal driver also writes its own, `<out_dir>/unreal/mask<view suffix>.png`, which the rig scores on when Blender is not run, `--no-blender`.)*

## The scene, and why each number is what it is

`tools/parity/scene/test_scene.usda`, generated by `scene/build_scene.py`: Y up, metres. Keep a driver's scene **identical**; each item below was measured in Phase05.

- **Units: metres, in every file a driver loads** *(added 2026-09-27, Phase07 step 7.1)*. USD reads `metersPerUnit` and `upAxis` from the **root layer only**. Each setting's scene sublayers the test scene, so it must author both itself, and since Phase07 7.1 it does. Before then it authored neither, so Blender took USD's default of centimetres and imported every scene at **1/100 scale**. That was invisible on opaque matter, but every distance a material states (subsurface radius, absorption depth) acted 100x too long. **An Unreal driver that imports a setting scene must honour its `metersPerUnit`**, or it repeats the bug.

- **Subjects:** a 0.18 m sphere, a 0.30 m rounded cube, and a 1 m × 1 m floor that is a **2 cm slab**. A plane won't do: volumes and subsurface need a closed solid. The UVs are in metres.
- **Furniture:** a 10 cm ruler of 1 cm black and white cells on the floor, and a UV-grid wall behind the objects so see-through materials have something to show.
- **Lights:**
  - a dome whose texture is a constant 0.503 (sRGB code 188), at intensity 1;
  - a sun at `normalize = true`, intensity 1.5 (irradiance), angle 0.53°, rotated (−40°, 35°, 0).
  - Storm needs both details. It ignores an untextured dome, and an un-normalized distant light's intensity is the sun disk's radiance (×~6.7e-5).
  - The levels keep a white surface in full sun under display white.
- **Matched lighting:** each point is lit by the unoccluded dome and the sun, with **no shadows, no bounce light and no reflections of other objects**, because Storm can do none of the three. Blender holds itself to the same by making every mesh invisible to shadow, diffuse and glossy rays, and keeping transmission rays so glass still shows the wall. **An Unreal driver must match this, or its column measures the lighting, not the material.** For Unreal that means no shadows, no Lumen/GI bounce, and reflections of the dome only.
- **Colour:** no tone curve. A plain sRGB encode: Storm's `sRGB` colour correction, Blender's `Standard` view transform. In Unreal, turn off the filmic tonemapper and auto-exposure.
- **Cameras:** 50 mm focal length, 36 mm square aperture.
  - `/World/Cam` at (0, 0.48, 1.95), pitched −11°.
  - `/World/CamClose` at (0.10, 0.34, 0.58), pitched −20.2° and yawed −12.5° (rotateXYZ: X, then Y).
  - `/World/CamSide` *(2026-10-05)* at (0.96, 0.29, 0.74), pitched −8° and yawed 50°: 0.95 m from the cube's front face, 50° off that face's normal at its centre (43° to 55° across it). Every ray through the face meets the wall undeflected, inside the wall's width. Through 0.30 m of solid glass at this angle the wall should move about 12 cm sideways; through a thin wall, not at all. The other two views see this face too nearly head-on to show it (the close-up is 24° off).

## The test set (11 articles)

`GreyCard_Neutral18` (calibration) · `ABS_Glossy` · `Copper_Verdigris_Aged` (sweep) · `Oak_Natural` (sweep) · `Rust_OnSteel_Flaking` (TwoLayer) · `Lace_Floral` (Masked) · `Neon_Signage` (Emissive) · `Glass_Clear` and `Glass_Green` (TranslucentThin) · `Diamond_Brilliant` (TranslucentThick) · `Marble_Veined_Polished` (Subsurface).

**Start Unreal on the grey card:** it proves the lighting, colour and camera before any material is judged. At the Phase05 close Storm and Blender agreed on it at 0.35 ΔE2000, with linear radiance within 1–2 % everywhere.

## The Unreal driver *(Phase06, 2026-09-30)*

`drivers/unreal.py` renders a job in the library's own Unreal app (`unreal/MatterRuntime`, Unreal 5.8, Substrate on). What it does with each field, and the choices a reader of its column needs:

- **The runtime, first found wins:** `$MATTER_UNREAL_RUNTIME` (a packaged build's `MatterRuntime.sh`, or `MatterRuntime.exe` on Windows); `$MATTER_UNREAL_EDITOR` (an `UnrealEditor`, editor mode on the project: the development loop); else the build **`unreal/RUNTIME.json`** pins, a GitHub pre-release of this repo (`unreal-runtime-vN`), downloaded once into the git-ignored `unreal/package/` and checked by sha256, run only on the platform its `"platform"` names (`Linux` when absent; `Win64` since 2026-11-13). None: the rig skips the column and says why. No Unreal install is needed to render the column. **To ask without fetching** *(2026-10-11)*: `find_runtime(fetch=False)` answers from the machine as it is, and a pinned build that is not unpacked here is no runtime; nothing is downloaded.
- **The scene is not imported from USD.** Epic's USD importer is editor-only, so a packaged runtime cannot use it, and each setting rescales `st`. The driver converts the rig's meshes and cameras from the same generators that write the USD (`scene/build_scene.py`, `scene/build_character.py`) into an **Unreal job** (`<out_dir>/unreal/job/unreal_job.json`, job format 2: float mesh buffers with a tangent sign per vertex). Metres → centimetres, Y up → Z up, right- → left-handed by `(x, y, z) → 100 (−z, x, y)`, whose determinant −1 keeps USD's front faces as Unreal's; §Units is honoured by construction. A character part's faceVarying `st` becomes one vertex per (point, uv) pair.
- **The material:** the article is read by the one shared reader (`blender/masters/article.py`), and set on its master (`unreal/MatterRuntime/Scripts/build_masters.py`) under the article's own names. A master or input Unreal does not carry is refused by name, and the sheet shows *"not yet"* instead of a wrong picture. A binding's `cutout_map` is sampled on the mesh's own `st`. A binding's `base_color_map` is the master's own `base_color_map_tex` (Opaque, Masked, Hair, Subsurface; Phase09 9.3), sampled on the mesh's own `st` on a part whose `st` is its atlas; on Subsurface it also scales the subsurface colour, which is exact for an article whose subsurface colour is connected to an untinted, untextured base (F-P09-5) and refused otherwise. *(Through 9.1–9.2 it rode the v1 masters' `base_color_tex`, F-P09-14; job format 3 makes an older runtime refuse the job rather than drop the picture.)*
- **Colour and light:** the app writes linear scene colour (exposure fixed, no tonemapper); the driver applies the view's `exposure`, box-filters the **4× supersampling** (Unreal renders with no anti-aliasing here) and does the plain sRGB encode. No shadows, no GI, no Lumen or screen-space reflections: §Matched lighting. The dome is an unlit sphere of constant radiance that a sky light captures. **The calibration** (`unreal.py --calibrate [--ref storm|blender] <grey card job.json>`): `EXPOSURE_K` from a view of the dome, **`DOME_K` from a white mirror** (which reflects exactly the dome, so no material model is in it), then **`SUN_K` on the grey card with the dome fixed**. The constants in the file were fitted against Storm on the UE machine; Blender is the path-traced reference, so re-fit with `--ref blender` where Blender renders parity.
- **Each launch opens with a throwaway `__warmup` setting** (a copy of the first). The launch's first material assignment can draw a master as Unreal's default material while the runtime reports ready (seen on the character, every launch); the warm-up absorbs it. Its pictures are written and never read.

## The Unreal job, and what a second project may call *(2026-10-11)*

A second project now calls the driver from outside the rig, to picture its own assets in the library's Unreal app (research `261011_R_AssetToolingAsks.md`, ask A4). **What is named in this section stays put:** a name, its arguments and what it returns change only with a dated line here, and a change to the job file comes with a new `format` number, which an older app refuses. **What the pictures look like is not promised:** the masters change as the library improves them (§Which masters a runtime carries, below).

### The file the app reads

`unreal_job.json`, format 3 (or 4, with a `look`: §The look view, below), handed to the app as `-MatterJob=<path>`. The reader is `unreal/MatterRuntime/Source/MatterRuntime/MatterRuntimeGameMode.cpp`; where this table and it disagree, it is the authority. Lengths are **centimetres**, Z up, left-handed (the driver converts from the rig's metres by `(x, y, z) → 100 (−z, x, y)`).

| Field | Meaning |
|---|---|
| `format` | 3, or 4 for a job with a `look` *(2026-10-27, Phase22)*, or **5 for a job whose materials carry the makeup layer** *(2026-11-02, Phase26; a format-5 job may also carry a `look`)*, or **6 for a job whose settings fade a mesh** *(2026-11-09, Phase29; it may also carry a `look` and the makeup layer)*, or **7 for a job with `temporal_frames`** *(2026-11-09, Phase29 29.3)*, or **8 for a job whose materials carry the makeup** *(2026-11-17, #431: texture arrays and float32 textures, below; a format-8 job may carry anything a format-7 one may)* **or a `probe`**, or **9 for a job with strand hair** *(2026-12-11, Phase32: a `meshes[]` entry with `curves`; it may carry anything a format-8 one may)*. A runtime built at Phase32 or later reads 3 to 9; one built with #431 or later reads 3 to 8; one built at Phase29 29.3 or later reads 3 to 7; one built at Phase29 29.1 or later reads 3 to 6; one built at Phase26 26.1 or later reads 3 to 5; one built at Phase22 22.1 or later reads 3 and 4 (`unreal-runtime-v7`); one built before it (`unreal-runtime-v6` and older) reads 3 only. Any other is refused by name, never misread, so an older runtime refuses a makeup job rather than drawing a bare skin as matched; a `look` in a format-3 job is refused too. |
| `width` | Each capture is `width` × `width`. The driver sends the picture's width × `SUPERSAMPLE` and box-filters down, because the app renders with no anti-aliasing. |
| `out_dir` | Where the app writes `<setting id><view suffix>.pfm`, one per setting per view (linear scene colour, float RGB, before any tone curve), and its own record, `matter_runtime.log`. |
| `settle_frames` | Optional. Frames drawn before a setting is captured (the driver sends `SETTLE_FRAMES`, 120). |
| `sun` | `direction` (the way the light travels), `intensity`, `angle` (degrees). |
| `sky` | `intensity`, and optionally `radiance` `[r, g, b]`: the dome is an unlit sphere of that radiance, which a sky light captures. |
| `meshes[]` | `name` · `file` · `verts` (N) · `indices` (M) · `material` (the slot a setting's `materials` is keyed by). `file` is little-endian: float32 positions (3N), normals (3N), tangents (3N), `st` (2N), tangent signs (N), then int32 triangle indices (M). A sign below 0 flips the binormal. `write_mesh()` writes it. |
| `meshes[]` with `curves` | *(2026-12-11, Phase32)* Format 9: **strand hair**, drawn by Unreal's own hair renderer. `name` · `file` · `curves` (C) · `verts` (N) · `material`. `file` is little-endian: int32 points a hair (C), then float32 positions (3N, each hair root to tip) and diameters (N), centimetres. `write_strands()` writes it. Its material must be on `HairStrand`; any other is refused. **Editor mode only**: a packaged runtime refuses the job by name. The app draws each strand master once and throws the pictures away, because the first capture that uses one shows no hair. |
| `settings[]` | `id` · `materials` · optionally `sun_scale` and `sky_scale`, and (format 6) `fade`. |
| `settings[].fade` | *(2026-11-09, Phase29)* Format 6: mesh name → `object_fade` for that setting, −1 to 1 ([MasterSet](../../docs/specs/Ontology/MasterSet.md) §Object fade). The app writes it into the mesh's Custom Primitive Data slot 0, and draws a part on a solid master (Opaque, TwoLayer, Emissive, Subsurface) with the master's masked instance `MI_Matter_<token>_Fading` while it is not 0. A mesh it does not name is fully there (0). A name that is no mesh, or a value outside −1 to 1, is refused. **Read the pictures at one sample per pixel** (`linear(…, supersample=1)` on a job sent at `width` × 1): the rig's supersampling averages the dissolve into a see-through fade. `tools/parity/fade.py` draws the rig's 11 articles this way in one launch. |
| `settings[].materials` | One entry per `material` slot a mesh names: `master` · `scalars` · `vectors` · `textures`. |
| `…master` | A master token: the app loads `/Game/Masters/M_Matter_<token>`. The eight masters, `HairStrand` on strand hair *(2026-12-11, Phase32)*, and **`Sky`**: unlit and two-sided, drawing its `radiance` vector as a flat colour. The driver's mask uses it, and a caller may use it to draw a mesh in a flat colour seen from both sides. |
| `…scalars`, `…vectors` | Parameter name → a number, or `[r, g, b]`. **A name the master has no parameter for is ignored, and nothing says so.** `article_material()` refuses what it knows the masters do not carry; a hand-written name is not checked by anyone. |
| `…textures` | Parameter name → `{"file": <abs path>, "srgb": true or false}`, or `{"constant": [r, g, b, a]}` for a flat value. Every texture reaches its master as linear float; `srgb` says whether the file's pixels are decoded first. *(Format 8, #431)* `{"files": [<abs path>, …], "srgb": …}`: a texture array, one slice per file, all one size, clamped at the edges; `{"float32": <abs path>, "width": W, "height": H}`: raw little-endian float32 RGBA, top row first, one mip, bilinear, clamped (the makeup's table and the body at rest). Either kind in a job below format 8 is refused, and so is a binding of `makeup_color_map_tex` or `makeup_finish_map_tex` (an older job's merged makeup pictures, which the masters no longer take). |
| `probe` | *(2026-11-17, #431)* Format 8: `material` (one `settings[].materials` entry) and `outputs` (names). No world and no light: the app draws the material flat into a `width` × `width` float target once per output, its scalar `probe_output` set to the output's index, and writes `<out_dir>/<output>.pfm`. The job needs no `sun`, `sky`, `meshes`, `settings` or `views`. `makeup_texels.py` draws `M_Matter_MakeupProbe` with it. |
| `temporal_frames` | *(2026-11-09, Phase29 29.3)* Optional, format 7: N ≥ 1. **A desktop's TSR, on a still view.** The capture view runs TSR with a persistent state (the app sets `r.AntiAliasingMethod` 4 for the run), so every capture is a new frame: a new frame index and a new sub-pixel jitter, and the masters shift the fade's threshold each frame ([MasterSet](../../docs/specs/Ontology/MasterSet.md) §Object fade). Each view is a camera cut and then N frames, and the app writes TSR's own output on the last. It captures post-processed colour (`SCS_FinalColorHDR`): Unreal turns post-processing, and with it every anti-aliasing method, off for a raw scene-colour capture, so a raw capture can never be a TSR view. **So its pixels are not comparable with a one-sample picture's**, only with another temporal one. Without it every view is one fixed, unjittered frame of raw scene colour. |
| `look` | Optional, format 4 only: the look view instead of the matched light (§The look view). |
| `fill_scale`, `rim_scale` | Format 4: a multiplier on that setting's look fill and rim; each follows `sun_scale` when absent. |
| `rim_shadows` | Format 4 (Phase22 22.3): `true` makes the look rim cast shadows for that setting, which Unreal needs to draw light through thin parts (it reads the thickness from the light's shadow depth). Off when absent. `look.py`'s backlit ear sets it. |
| `fill_shadows` | *(2026-12-11, Phase32)* Format 4: `true` makes the look fill cast shadows for that setting. Off when absent. **Strand hair needs it and `rim_shadows`:** Unreal works out how deep a light reaches into hair only for a light that casts shadows. `strands.py` sets both. |
| `sun_scale`, `sky_scale` | A multiplier on that setting's sun and sky, 1 when absent. 0 turns the light off for that setting (the calibration reads the sun and the dome apart with them; a caller can read emission alone the same way). |
| `views[]` | `suffix` · `location` · `forward` · `up` · `fov` (degrees) · `near` · `hide` (mesh names left out of that view). `camera_view()` writes one. |

**The first setting of a launch may be drawn wrong.** The launch's first material assignment can draw a master as Unreal's default material while the app reports ready, so a job opens with a throwaway setting, as `warmup()` makes, and its pictures are never read.

### What a second project may call in `drivers/unreal.py`

| Name | What it gives |
|---|---|
| `find_runtime(fetch=True)` | The command that starts the app, or `None`. `fetch=False` only asks and never downloads. |
| `run_runtime(cmd, ujob, log)` | Runs the app on a job file; raises `SystemExit` when it fails. |
| `write_mesh(folder, name, pts, nrm, uvs, faces, material)` | One mesh buffer and its `meshes[]` entry. Points and normals in the rig's space (metres, Y up, right-handed); faces keep their winding, so a face wound counter-clockwise seen from outside is a front face in Unreal. |
| `write_strands(folder, name, points, widths, counts, material)` | *(2026-12-11, Phase32)* One strand-hair buffer and its `meshes[]` entry (format 9, `STRANDS_JOB_FORMAT`). Points and diameters in metres, in the rig's space, each hair root to tip. |
| `camera_view(pos, rot, suffix, hide=())` | A `views[]` entry, from a position and a pitch and yaw in the rig's space. |
| `lights(sun_k, dome_k)` | The rig's `sun` and `sky`, calibrated. |
| `article_material(path, sliders=None, cutout_map=None, base_color_map=None)` | An article as a `materials` entry, its values under its own names; raises `Unsupported` for a master or an input Unreal's masters do not carry. |
| `warmup(settings)` | The throwaway first setting. |
| `read_pfm(path)` · `linear(path, exposure=0.0)` · `srgb8(lin)` | A capture as an array; as the rig's linear picture, supersampling filtered; and the plain sRGB encode. |
| `JOB_FORMAT` · `SUPERSAMPLE` · `SETTLE_FRAMES` · `FLAT_NORMAL` · `Unsupported` | The job's format number, the supersampling factor, the settle count, the flat normal's exact texel, and the refusal's type. |
| `LOOK_JOB_FORMAT` | *(2026-10-27)* The format of a job carrying a `look` (4). `JOB_FORMAT` stays 3, the format of every matched job. |
| `FADE_JOB_FORMAT` | *(2026-11-09, Phase29)* The format of a job whose settings carry `fade` (6). `linear(path, exposure=0.0, supersample=SUPERSAMPLE)` takes the job's own supersampling. |
| `TEMPORAL_JOB_FORMAT` | *(2026-11-09, Phase29 29.3)* The format of a job carrying `temporal_frames` (7). `fade.py --frames N` and `look.py --crossfade … --frames N` write one. |
| `MAKEUP_JOB_FORMAT` | *(2026-11-02, Phase26)* The format of a job whose materials carry the makeup layer, with or without a `look`: 8 since 2026-11-17 (#431; it was 5). The Subsurface master's makeup inputs are `makeup_fitted_tex`, `makeup_stamps_tex`, `makeup_params_tex`, `makeup_rest_position_tex`, `makeup_rest_normal_tex`, `makeup_count` and `makeup_amount` ([LCDSchema §Makeup layer](../../docs/specs/Contract/LCDSchema.md#makeup-layer-the-characters-supplied-at-binding)); it no longer has `makeup_color_map_tex` or `makeup_finish_map_tex`. |
| `master_makeup(inputs, P, N, folder)` · `makeup_inputs(list, folder)` | *(2026-11-17, #431)* `merge_makeup.master_inputs`'s result as the master's textures and `makeup_count` (the files written into `folder`); and the same from a makeup list, on the pieces' own pictures. |

Everything else in the module is the rig's own and may change with it: `unreal_job()`, `character_scene()`, `calibrate()`, the calibration constants, anything with a leading underscore. **A tool built on these calls is defined and tested by the project that builds it.**

### Which masters a runtime carries

A packaged runtime carries the masters as `build_masters.py` built them at the commit `unreal/RUNTIME.json` names as `source`. A change to the builder reaches a caller of the pinned build only when a new build is published and pinned. To see what a pinned build does not have:

```
git log <the "source" in unreal/RUNTIME.json>..HEAD -- unreal/MatterRuntime/Scripts/build_masters.py
```

- **`unreal-runtime-v4` (source `47954ea`, published and pinned 2026-10-11) carries two changes that alter pictures and that v3 (source `e1fc83e`, 1 October) did not:** the coat darkens the base as OpenPBR does (10 October: every article with a coat), and a light's brightness no longer depends on its colour (11 October: every Emissive article but Neon). A machine holding v3 fetches v4 the next time the driver looks for the pinned build. *(Was, earlier the same day: "A build with both is made on the machine with Unreal and is not yet published".)*
- **`unreal-runtime-v8` (source: the Phase29 close, published and pinned 2026-11-09) reads job format 6** (`settings[].fade`): every master dissolves by `object_fade`, the four `MI_Matter_<token>_Fading` instances ship beside the masters, and its config sets `r.EarlyZPassOnlyMaterialMasking=0` (Learnings Unreal U19). At full presence it draws the rig's articles as v7's sources did (Phase29: 10 of 11 bit for bit, Marble within its own launch noise). Checked before the publish: the packaged build's fade sheet and cross-fade match the editor-mode pictures.
- **Phase29 29.3 (`11c8eec`, closed 2026-11-10)** changed the fade's threshold (blue noise, moving per frame under TSR) and added job format 7 (`temporal_frames`). At full presence the masters draw as before (10 of 11 bit for bit, Marble its launch noise), so no runtime is owed (the 2026-10-05 ruling); `unreal-runtime-v8` still dissolves on the 4 × 4 grid and refuses format 7. **`unreal-runtime-v9` (source `28fa7f3`, the second Phase29 close, published and pinned 2026-11-10 on the lead's word) carries it and reads job format 7**; checked before publishing: the packaged build's 50 % sheet matches editor mode (20 of 22 captures bit for bit, the other two Marble's launch noise) and its TSR picture reads the same evenness (the grey card at 50 %: mean 0.53, spread 0.14). The cross-fade was not re-checked on the package: the character's source meshes are cached on a drive that was unmounted.
- **A builder change that alters nothing at its defaults needs no new build** (the lead, 2026-10-05). One that does alter them needs one before the rig's Unreal column, or a second caller's pictures, show it.

## The look view *(2026-10-27, Phase22 RD-P22-11)*

**Matched light cannot show whether a surface reads as plastic**: it has no shadows. The look view is a second lighting a job may ask for, in the same runtime, masters and Substrate; the matched light, the rig and every verdict made on it are unchanged. `tools/parity/look.py <skin> [--today <rev>]` is the caller: it renders the rig's character, cast as `rig.py --character` casts it, from four cameras (the face front and at three quarters, the back of the left hand, the left ear lit from behind), and writes a look sheet, today's articles beside the working tree's.

```json
"look": {"key":  {"direction": [x, y, z], "intensity": 1.7, "angle": 0.53, "contact_shadow": 0.02},
         "fill": {"direction": [x, y, z], "intensity": 0.34, "angle": 5.0},
         "rim":  {"direction": [x, y, z], "intensity": 1.5, "angle": 1.0},
         "sky_intensity": 0.3, "ambient_occlusion": 0.5, "virtual_shadows": true}
```

- **`key`** re-aims the sun (directions are the way the light travels, in Unreal's space) and is the **one light that casts shadows**; `contact_shadow` is Unreal's contact-shadow length, a fraction of the screen. **`fill`** and **`rim`** are added directional lights with no shadows. **`sky_intensity`** replaces the dome's (the dome's radiance is unchanged). Every mesh casts shadows; dynamic and contact shadows are on; `ambient_occlusion` > 0 turns on screen-space AO at that intensity; `virtual_shadows` turns on virtual shadow maps.
- **What it is not:** Studio also runs Lumen and ray tracing. This runtime cannot: its meshes are built at run time with no distance fields, and each capture starts with no view state. The dome and the fill stand in for bounce light. Read a look sheet for the surface (where the shine is and how it breaks), not for an exact match to Studio.
- **The pictures** are linear captures at 2× the sheet's width, box-filtered and plain-sRGB encoded at the matched view's exposure (`EXPOSURE_K`), so the look's brightness is fixed by its lights, never by auto-exposure.

## Open questions Unreal's column should settle

These are recorded in the Phase05 doc as F12 and F16.

- **F12:** Blender renders the wear layers' bump tilt more strongly than Storm (Oak close-up, dust at 1: 1.41 against 0.82). The cause is not established; the suspect is each renderer's tangent frame for normal maps.
- **F16:** Marble's colour. OpenPBR's graph mixes the base colour towards `subsurface_color` by `subsurface_weight`, and Blender follows that; Storm shows more of the base colour's veins. **Update (2026-09-27, Phase07 7.1): mostly the 1/100-scale bug above, not the colour mix.** At the right scale Marble measures **2.60** (was 3.95), so what is left is small. Unreal's column still settles the remainder. *(Phase06, 2026-09-30: Unreal against Storm reads 2.43, and 6.4 measured the difference as a uniform ×1.11 brightness; the three-way reading waits for Blender's column on the other machine.)* Diamond (absorption depth) was measured at the wrong scale too, and is re-measured in Phase07 7.3.
