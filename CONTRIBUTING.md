# Contributing to the Matter Library

Thank you for helping build the Matter Library, a community material library that anyone can use. This page covers **what you agree to when you contribute**, **what we can and cannot accept**, and **how a material gets in**.

> **Status (2026-09-23):** the project is still being built, not in production. The contribution path works: the validation gate is one command (see §Checks), which a maintainer also runs on your pull request. Expect a maintainer to help you through your first contribution.

## 1. What you agree to

**Materials, textures and their data are dedicated to the public domain under [CC0-1.0](LICENSE-CONTENT.md).** Code is licensed under [Apache-2.0](LICENSE). When you open a pull request, you agree that:

- **Content** you contribute (`.mtlx` articles, textures, recipes, release and provenance data; the full list is in [`LICENSE-CONTENT.md`](LICENSE-CONTENT.md)) is dedicated under **CC0-1.0**. You keep **no rights** in it, and neither does the project.
- **Code** you contribute (tools, the Blender add-on, docs) is licensed under **Apache-2.0**, the same terms as the rest of the code.
- **You have the right to make that dedication.** It is your own work, or it is derived only from sources that are themselves CC0-dedicable (§2).

Put this line in your pull request description; it is your affirmation:

> I dedicate the content in this pull request to the public domain under CC0-1.0 and license the code under Apache-2.0. I have the right to do so, and every third-party input I used is CC0-dedicable.

**Credit is given, not traded.** We list contributors in [`CREDITS.md`](CREDITS.md), and we ask users of the library to credit it. Neither is a condition of the licence: CC0 means no one is *required* to credit anyone.

## 2. What we can accept — the shipped-pixel rule

**No pixel ships in a release unless its source is recorded and it is CC0-dedicable, with evidence.** ([AuthoringGoldenPath](docs/specs/Authoring/AuthoringGoldenPath.md))

| Source | Accepted? |
|---|---|
| **Your own photographs or scans**, processed by you | ✅ Yes |
| **Procedural textures** from a committed generator script (the script is the evidence) | ✅ Yes |
| **CC0 libraries** such as [ambientCG](https://ambientcg.com), recorded with the source URL and a hash of what you shipped | ✅ Yes |
| **CC-BY, CC-BY-SA, "royalty-free", "free for commercial use" or other non-CC0 licences** | ❌ No: they carry conditions CC0 cannot pass on |
| **Textures from a generative-AI tool** | ⚠️ Only if the tool's terms let you dedicate its output under CC0, and the provenance is recorded. Maintainers judge this case by case; when in doubt, don't. |
| **Anything you are not sure you have the rights to** | ❌ No |

## 3. How a material gets in

Every article follows the same contract. **Read these first:**
- [`docs/specs/Ontology/Identity.md`](docs/specs/Ontology/Identity.md): how to name it.
- [`docs/specs/Ontology/Taxonomy.md`](docs/specs/Ontology/Taxonomy.md): where it goes.
- [`docs/specs/Ontology/MasterSet.md`](docs/specs/Ontology/MasterSet.md): which master it is.
- [`docs/specs/Contract/MaterialXTemplate.md`](docs/specs/Contract/MaterialXTemplate.md): what the `.mtlx` must contain.

1. **Name it.** Use `Material_Variant_Condition_Detail_sNN_vNN`: ≤63 characters of `[A-Za-z0-9_]`, with a real-world scale tag. A new article starts at `v01`.
2. **Place it.** A Matter material goes under `MatterLibrary/materials/<domain>/<class>/` (a Character material is different: see §3.1); its textures go under `MatterLibrary/textures/base/<domain>/<class>/…`, or `shared/` for overlays and masks. **Textures are tracked with Git LFS**, so install `git lfs` before you commit them.
3. **Write a recipe, not a `.mtlx`.** Articles are *generated*: add `tools/converters/recipes/<Stem>.json` (copy the closest existing recipe), then run `python tools/converters/build_proof_subset.py tools/converters/recipes/<Stem>.json` to assemble the article deterministically. Don't hand-edit the generated `.mtlx`. The recipe's keys, their types and the gates G1–G9 it must pass are in `tools/converters/recipe.py`; `uv run tools/converters/recipe.py tools/converters/recipes/<Stem>.json` checks one.
   *Or ask an agent:* in Claude Code at the repo root, `/matter-generate <what you want>` follows these same steps and leaves an uncommitted draft for you to keep or discard.
4. **Record provenance** for every new texture: source, licence (`CC0-1.0`), and evidence (a URL and a hash, or the generator script). Before a release pins it, a texture set's record lives at `library/provenance/sources/<texture-id>.yaml`. See `library/provenance/`.
5. **Run the checks** (§Checks) and include the output in your pull request.
6. **Open a pull request.** Include the affirmation line from §1, a render or screenshot of the material, and the check output.

### 3.1 A Character material: a picture painted for a part mesh

A Character material is a set of teeth, an eye or a skin painted for **one part mesh** of the character: its picture is drawn on that mesh's own UVs, not tiled. Your name stays on it: the material shows its contributor wherever it is shown.

1. **Get the kit for the part.** Each part mesh is named for its UV layout, `<Family>_<Mesh>_vNN` (for example `MakeHuman_Teeth_v01`), and listed in `tools/converters/groups.py` (`PART_MESHES`). Its **kit** is attached to each dev snapshot's release page as `kit__<mesh>.zip`, or you can make it yourself with `uv run tools/converters/fit/make_kits.py <mesh>` (it writes `library/kits/<mesh>/`). The kit holds the mesh with its UVs (`.usda` and `.obj`), the layout picture to paint over, the islands picture, and a README.
2. **Paint the picture.** It must be a square RGB PNG at the mesh's map size (the README says which), and it must cover **every UV island**: an island left bare is refused. Put it under `MatterLibrary/textures/fit/<family>/<part>/`, and record its provenance as in step 4 above. The shipped-pixel rule (§2) holds, and **a skin is never a photograph of a person**.
3. **Write the recipe** as in step 3, in the `character` group, with its `species` and `part`, and three keys more:
   - `"fits": "<mesh>"`, the part mesh it is painted for;
   - `"base_color_map": true` and `"base_color_map_tex": "<the picture's path, relative to the article>"`: the picture is the material's own;
   - `"contributor": "<your handle>"`. Your handle stays in the file, not in the material's name.

   Its scale tag is `sUKN` when it tiles nothing. The fitted teeth, `tools/converters/recipes/Teeth_Natural_Clean_Base_sUKN_v01.json`, is the example to copy.
4. **Run the checks.** The recipe lane's **G8** checks the picture against its mesh: a known `fits`, the size and format, and every island covered.

**Changing an existing material?** Once a material version has shipped in a release it is **frozen**. Make a new version (`vNN+1`); never edit the old file in place ([Manifest](docs/specs/Contract/Manifest.md) §Immutability).

## 4. Checks

```bash
uv run tools/validators/run_all.py
```

This is the structural gate: name, schema, the OpenPBR template, the parameter contract, determinism, and release records. On the first run, [uv](https://docs.astral.sh/uv/) builds the pinned environment (Python 3.12, MaterialX 1.39.5) from `pyproject.toml` and `uv.lock`. You need `git-lfs` installed so the textures are real images; without it the `release_verify` lane fails.

Every lane reports **PASS**, **FAIL** or **SKIP**. Locally, the `compression` and `staging` lanes **SKIP** unless you install the pinned texture encoder (AMD `compressonatorcli` V4.5.52) and point `COMPRESSONATORCLI` at it. AMD releases it for Linux and Windows; on an Apple Silicon Mac, build it from our fork ([`docs/ToolingConventions.md`](docs/ToolingConventions.md) §Tool locations says how). That's fine: a maintainer runs the full gate, with the encoder, before merging.

## 5. From contribution to release

A merged pull request adds your article to the **source collection**. It gets a status (`draft` → `candidate` → `approved`) when a **maintainer** adds it to a release manifest in `library/releases/`, and it reaches users only when a curated **library release** that includes it is approved, after review, parity checks and curation. Merging is not a promise of inclusion; releases are curated ([ReleaseModel](docs/specs/Distribution/ReleaseModel.md)).

## 6. Code and docs

- Tools live in `tools/`, the Blender add-on in `blender/addons/`, and the specs in `docs/specs/`.
- Vocabulary is fixed in [`docs/Glossary.md`](docs/Glossary.md): use the established term, or propose a change there first.
- Naming rules are in [`docs/NamingConventions.md`](docs/NamingConventions.md).
- The project records design ahead of what is built: **never delete a specified capability because it isn't built yet.** Mark it `(planned)` or `Drift` with a date instead.

## 7. Where to talk

Open an issue on [GitHub](https://github.com/Imrsv-tools/Matter-Library/issues) for questions, proposals or problems.
