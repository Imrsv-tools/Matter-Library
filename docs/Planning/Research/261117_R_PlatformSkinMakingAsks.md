# Research — The platform's notice on skin making: it moves to the project that makes the body, and is parked (2026-11-17)

**Mnemonic:** `SMK` — reports `R-SMK-n` (for the ledger), asks `Q-SMK-n` (for the library).
**Mode:** an asks doc, written from the platform's side. It commits the library to nothing.
**Asked by:** the platform's lead, 2026-11-17, on setting up a separate project for making human bodies: *"Infrom the neighbors"*.
**Public repo:** needs and uses only. No consumer paths, code or tracker numbers.

**Read against:** this repo at `0a1a974` — its Roadmap (*Phase28 — AI Hands and Feet*, paused; *Skin Layers*; *Eyes in the Shader*) and its completed skin phases 21 to 25 by name only. The skin specs themselves were not re-read for this notice.

**Passes:** the reports and asks below are the platform's (Pass 1, 2026-11-17). The library's reading, the open questions and `## Resolved` belong to the doc.

---

## Reports — for the ledger

**R-SMK-1 — The platform's lead has set up a separate project that makes human bodies.**
- It makes one human mesh for every age, the shapes that make it a particular person, and the eyes, teeth and other separate pieces inside it.
- It is run by the platform's own team first. Nothing has been made there yet.

**R-SMK-2 — The body's mesh is going to change, and with it the layout every skin is drawn for.**
- The mesh the lead has ruled is in use for now is a different, denser one than the body the library's skins are made for. Its map layout is two tiles, head and body, not one square.
- Which mesh is final is not decided. Until it is, the layout a new skin would be drawn for is not known.

**R-SMK-3 — Making skins moves to that project, and is parked.**
- Asked whether the making of skins belongs with the making of the body, the lead said yes, and: *"park the skin for now - we cannot make progress on skins until we are sure we have a fully complete, high fidelity mesh (or set of meshes or whatever) that we will use to make skins - Skins will be AI generted and need to be trained and we will need to create the tooling for that just like we need make the toolking for meshes.. I do not want to confuse these two or try to do them concurrent"*.
- The reason given to him: a skin is drawn for one mesh's layout and has to agree with the body it is on, its age and its build. A skin method built before the mesh is settled is built twice.

**R-SMK-4 — The library stays the shelf.**
- Finished skins are still to be published here as materials with their pictures, as they are today.
- The skins the platform uses now stay in use: `Skin_Tone34` and the six `Skin_Fitzpatrick I–VI`.

## Asks — for the library

**Q-SMK-1 — Hold new skin-making method work here until the lead re-opens skins.**
- That is: drawing a skin's maps with an image model, training one, and new capture or mapping rigs for skins. *Phase28 — AI Hands and Feet* is already paused; from the platform's side it stays so.
- Whether to mark anything in this Roadmap, and how, is the library's call.

**Q-SMK-2 — Keep what exists findable.**
- When skins re-open, the work will start from what was learned here: the skin map specification, the pigment-based skin generator, the makeup inputs, the completed skin phases and their research. Nothing is asked to be moved or copied now.

**Q-SMK-3 — A question for then, not now: a second layout.**
- A skin for the new mesh will have a different layout from today's. Whether the library's skin materials then carry one layout, two, or a new one is open, and is not asked to be answered yet.

**Not asked:** any change to materials, makeup pieces, eyes, hair colour or the masters. The platform's makeup and skin detail pieces keep working on today's skins.

## Pass 2 — The library's reading (2026-12-15)

**Decision affected** — what still waits on the body and what a skin maker can test with us today. Pass 1 describes the November body. Read its layout and shelf against the later [new-body rulings](261211_R_SkinAndHairOnTheNewBody.md) and [ledger](../PlatformDependencies.md), M17, M18, P38 and P40.

- **F-SMK-1 — Q-SMK-1.** Keep [AI Hands and Feet](../Phases/Phase28_AiHandsAndFeet.md) paused. Preserve the goal of matching hands, soles and the rest of the person. The old layout is retired. R-SMK-3 places making the person's pictures with the body project. Testing a new set of pictures on a reusable material and improving how it draws are already possible here. Treating every skin task as paused would contradict [Phase33](../Phases/Complete/Phase33_SkinFromPictures.md) and [Phase35](../Phases/Complete/Phase35_SkinOnAProfile.md).
- **F-SMK-2 — Q-SMK-2.** Keep [Skin Maps](../../specs/Authoring/SkinMaps.md), [map generation](../../../tools/converters/fit/gen_skin_maps.py), [pigment and synthetic structures](../../../tools/converters/fit/gen_synth_skin.py), [projection](../../../tools/converters/fit/project_body.py) and [makeup merging](../../../tools/converters/fit/merge_makeup.py) findable as prior work. They are no proof of fit on a replacement layout. [Phase23](../Phases/Complete/Phase23_SyntheticSkinSets.md) 23.2.1 and [OVS-4](261101_R_OneValidatedSkin.md) identify a gap in the colour model at I, II, V and VI. Separately, Phase35 F-P35-6 and its deferral ledger identify a second scattering colour for IV–VI. Fixing the pigment model alone would leave the renderer question open.
- **F-SMK-3 — Q-SMK-3.** RD-SNB-1 replaced the old layout. There is no need to ship a second legacy set. On disk at `aea43dd` the [skin shelf](../../../MatterLibrary/materials/character/humanoid/skin/) carries Neutral and Fitzpatrick I–VI on `Skin`. [Neutral](../../../MatterLibrary/materials/character/humanoid/skin/Skin_Neutral_Clean_Base_s001_v01.mtlx) leaves its pictures empty. For a painted complexion start with neutral white, bind sRGB colour and add raw tangent normal (+Y), roughness, cavity and scatter if available. A toned base would multiply the supplied colour. Makeup has its own inputs.
- **F-SMK-4 — what would prove the handoff.** Record the target mesh, UV revision, tile and tangent convention with the pictures. Put an identifiable mark on each tile and verify the right mark on the right face group, then check the actual skin across seams and nail margins after reopening. Repeat on a changed layout with the affected pictures transferred or baked again. Keep the same skin article and light. [Phase33 D5](../Phases/Complete/Phase33_SkinFromPictures.md) proved a packed square on a matching copy. P38 separately asks for distinct bound pictures per face group and, later, article-owned `<UDIM>` paths. Check these independently in the current consumer. A correct nail outline also leaves the question of its brightness against skin (P40).

## Resolved

The later lead ruling [RD-SNB-1](261211_R_SkinAndHairOnTheNewBody.md) supersedes R-SMK-4's carry-over of the old articles. The shelf still belongs here. No new ruling or change to the original notice.

## Status

- **Passes captured** — the notice of 2026-11-17 and the library's review of Q-SMK-1–3 on 2026-12-15.
- **Current direction** — use Neutral to test pictures for the current layout. Keep the old methods as references and the old-layout build paused.
- **Open** — readiness of a new set of pictures, tile handling end to end and independent checks of colour and scattering. See [Materials in use](261215_R_MaterialsInUse.md).
- **▶ Next** — [Skin on the Current Body](../Phases/Phase38_SkinOnTheCurrentBody.md) checks the revision of the supplied pictures against the wearer before judging the look.
