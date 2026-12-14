# Matter Library — Core Mechanisms

**Status:** Active. Empty until a phase solves a problem a later phase will meet — **correct while empty.**

**⛔ Read this WHOLE before designing anything that is shown, moved, edited or written** — every verb,
every run, up front. **Every row is a problem this project has already solved.**

- **A phase that meets a row RIDES it:** the phase doc's `## Rides on` table names the row, and the
  executor opens the reference code and follows it. **Building a second way is a knowing divergence
  that needs the lead's ruling** — never a plan pick.
- **Each row points at the doc that owns the rule and restates nothing beyond one line.** Detail lives
  with its owner (`Methodology/AgenticEngineering_DocumentationMap.md` §No-Duplication Rule).
- **A line number is a starting point — grep the symbol.** Code moves; the symbol is the address.
- **Rows are added when a phase solves a problem a later phase will meet — the close adds the row**
  (`execute_close.md` row A).

| # | The problem | Owning rule | Copy this |
|---|---|---|---|
| 1 | **Making a body map larger than 2048 inside the machine's memory** (an 8K map's per-texel fields and temporaries need ~45 GB made whole) | `docs/specs/Authoring/SkinMaps.md` §One subject's set at 8K (RD-P24-7) | `gen_synth_skin.compose_banded` / `band_pre` / `band_view` / `parts_banded` (bands of rows; what needs the whole atlas taken once); `gen_skin_shine.relief`'s `CHUNK`; `gen_skin_maps.bleed`'s ring-only path above 2048 |

| 2 | **Laying a mark or a bit of makeup on the body's atlas** (a shape made in 3D, or a stamp placed by a point, a size and a turn), merged with others into one picture a master reads | `docs/specs/Authoring/MakeupPieces.md` §The merge (RD-P26-5, RD-P26-6) | `merge_makeup.merge` / `stamp_coverage` / `tangent_frame` (placement); `gen_makeup_pieces.eyeshadow` (a fitted shape from landmarks); `_fill` (values pushed past an edge) |

| 3 | **Making a skin from an image model's picture** (the picture carried onto hm08 through a camera, then turned into the maker's melanin and blood so tone and marks stay changeable), served with its source | `docs/specs/Authoring/SkinMaps.md` §How to make one, *An AI-assisted map* (Phase25) | `project_face.cmd_field` (the front projection and coordinate field) · `gen_synth_skin.Lut.inverse` + `project_face.cmd_pigments` (colour → pigment) · `gen_skin_maps.subject(pigments_dir=…)` (served, the ear by `gen_synth_skin.ear_paint`) |

| 4 | **Making the body's skin from an image model's picture** (no one camera sees hm08's body island: the back is split down the spine), joined to the head as one structure | `docs/specs/Authoring/SkinMaps.md` §How to make one, *The body* (Phase27) | `project_body.cmd_fit` (each view fitted to hm08's outline) · `cmd_put` (each texel from the view facing it most squarely; `--delight --keep-colour --level-lum --light-blur`) · `cmd_close_put` (skin finer than 2 mm from close cameras, a ratio) · `cmd_pigments` (into the head's field; the leftover a factor; `--correct-from`) |

| 5 | **Drawing a whole object part-present in Unreal** (a fade in or out, or two versions of one character cross-fading), as a dissolve that never turns see-through, and at full presence exactly as before | `docs/specs/Ontology/MasterSet.md` §Object fade (RD-P29-1 … 3) | `build_masters.py` `fade_terms` / `fade_threshold` + `fade_noise_texture` (29.3: the blue-noise threshold, moving per frame on a view that averages) / `fade_mask` / `build_fading` (the test per master; the masked instance) · `MatterRuntimeGameMode::ApplySetting` + `LoadFading` (slot 0 per mesh; the swap) · `Config/DefaultEngine.ini` `r.EarlyZPassOnlyMaterialMasking=0` (Learnings Unreal U19) · `tools/parity/fade.py`, `look.py --crossfade` (pictures at one sample per pixel; `--frames N`: a still view under TSR, Learnings Unreal U21) |

| 6 | **Building an Unreal master that fits Substrate's default 80 bytes a pixel** (a coat kept a real layer, metal and dielectric mixed linearly, nothing parameter-blended) and proving it does | `docs/Learnings/Unreal/Unreal.md` U2–U3 (revised 2026-11-13) · Phase30 D-P30-1 | `build_masters.py` `one_coat_front` (the slabs, one coat, F90 left unwired where it is 1, the coverage Weight) · `Config/DefaultEngine.ini` `r.Substrate.BytesPerPixel=80` and `r.Substrate.RoughDiffuse=0` (one roughness a slab, so Lumen traces it: Learnings Unreal U24, 2026-11-14) · the check: Learnings Unreal T1 (a cold-cache dump at 80, the operator calls read) |

| 7 | **Judging strand hair in Unreal** (hairs handed to the engine at run time, on a head named by path, in the look view's light) | Phase32 · Learnings Unreal U25–U27 | `tools/parity/strands.py` · `drivers/unreal.write_strands` · `MatterRuntimeGameMode` (the strands loader; editor mode only) · `build_masters.build_strand` |

| 8 | **Judging a licensed or private picture in Studio without publishing it** (a test article served beside the library's, which no publisher can see) | `docs/ToolingConventions.md` §Entry points · Phase33 D1 | `MatterLibrary/local/` laid out as the library · `serve_to_stage.local_entries` / `farm_textures(local=…)` · `test_serve_compressed.py` §local test articles |

| 9 | **Drawing skin in Unreal that keeps its pores while it scatters** (a Subsurface Profile named by a slab of our own, the reach still the article's, per pixel), and giving one renderer its own graph by a new master token | `docs/specs/Ontology/MasterSet.md` (the `Skin` row) · Phase35 RD-P35-1 … 4 · Learnings Unreal U29 | `build_masters.py` `profile_front` / `skin_profile` · `assemble_mtlx.py`'s `<input>_const` nodes and `blender/masters/article.py` (the number read by name) · the places a token is taught: Phase35's Risk lane |

*Row 1 added at Phase24's close (2026-11-01); row 2 at Phase26's (2026-11-02); row 3 at Phase25's (2026-11-02); row 4 at Phase27's (2026-11-03); row 5 at Phase29's (2026-11-09); row 6 at Phase30's (2026-11-13); rows 7 and 8 at Phase32's and Phase33's (2026-12-11); row 9 at Phase35's (2026-12-14).*
