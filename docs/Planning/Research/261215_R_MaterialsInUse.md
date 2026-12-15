# Research — Materials in use on a character

**MUI · 2026-12-15 · Intake audit and numbered priorities.** The lead's opening request, in full

> We are starting to get more reqeusts from OMF - can you see if any came in? I ahve also been keeping an eye on materails as they are starting to get used... I noticed an issue with head hair on a run... there seemed to be a pattern to the material that we repeating... It was only on the passes Groom has been doing on this system when testing long hairstyles. In generaal this is a good time to take tock and see if we need to refine our upcoming pahses and roadmap to support groom (hair) or Outfitting (Wardrobe) or Apperence (Skin) etc as we bring more materials online... also thinking ahead for Matter library to understand a bit more about the matter than just the look....

## Current picture

- **Yes, refine the upcoming work. No new direct OMF request found in this sweep.** The new incoming request is [Wardrobe's blue Oxford shirting](261215_R_PlatformOxfordShirtingAsks.md). A reply to a question we sent, a need on someone else's roadmap and a request for Matter to deliver something are three different events.
- **The lead adopted the order and asked for numbers** (RD-MUI-1). [The Roadmap](../Roadmap.md) lists the sequence. [Phase36](../Phases/Phase36_HairThatReadsAsHair.md) took up the hair comparison.
- **Start with the visible hair fault.** Use the [long-hair comparison](261215_R_Spike_LongHairBands.md) to identify what needs fixing before changing the material or the cut. In parallel a maker can try a button finish and work toward a swatch. Skin pictures can already be tested on a matching wearer.
- **Let a maker ask what this particular fabric is made of, how it was tested and what remains unknown.** The Oxford and the cuff make that useful immediately. A general simulation format can wait for evidence that one set of results travels.

## Pass 1 — What actually arrived? Audit, 2026-12-15

**Decision affected** — what to answer now, what to watch, and whether a consumer is waiting on a new material.

**F-MUI-1.** At intake the Matter checkout had one local commit `aea43dd` over fetched `184033a`, none incoming. The local commit **was the ask**. Checked research footers, [the ledger](../PlatformDependencies.md), Matter issues, pull requests and comments, the neighbouring projects' open requests, active work, rulings and local commits, and the foundation's issue discussions mentioning Matter Library. Used fetched tips where checkouts trailed and local records for unpushed work. Scope is what was visible there on this date. Private working records and correspondence stay out of this public tree. A concurrent local [Blender hair study](261215_R_BlenderHair.md) landed at `2b2ee4f` during the review. The searches of project files ran in-session. Web checks for cloth and hair ran in parallel. Unused leads stayed in the transcript.

| Date | What reaches Matter | Disposition |
|---|---|---|
| 15 Dec | Wardrobe asks for “a plain sleeve, its reinforced cuff and a small contrasting shirt button”. | [OXS Pass 2](261215_R_PlatformOxfordShirtingAsks.md) answers all three questions. It is an example for the 25 Oct [fabric request](261025_R_PlatformFabricPhysicsAsks.md), now answered in Pass 2. No Oxford article yet. |
| 14 Dec | The [profile request](261214_R_PlatformSkinOnAProfileAsks.md) and follow-up on how the character wears the materials. | M18 delivered. Recheck a changed nail layout separately from shading, as in [SMK Pass 2](261117_R_PlatformSkinMakingAsks.md). |
| 11 Dec | OMF's [neutral skin request](https://github.com/Imrsv-tools/Matter-Library/issues/9) and the [strand request](261211_R_PlatformStrandHairAsks.md). | The issue was answered and closed. [Phase33](../Phases/Complete/Phase33_SkinFromPictures.md) and [Phase32](../Phases/Complete/Phase32_StrandHair.md) give the proof and its limits. A working material on one wearer does not certify every layout or haircut. |
| 17 Nov | [Notice about making skins](261117_R_PlatformSkinMakingAsks.md). | The library reply is now in that doc. The reply distinguishes producing a skin from rendering it. |
| 7 Dec and earlier | The website's body-plan wording and the other tooling replies in [Where we stand](261214_R_WhereWeStand.md), F-WWS-4 and F-WWS-7. | A written request from the website team is still pending. Keep `humanoid` and avoid inferring a field rename. Brick, house, retirement, historical room and emissive grain replies remain separate. |

**F-MUI-2.** The open Matter issues at the sweep were [article successors](https://github.com/Imrsv-tools/Matter-Library/issues/7), [tear film and normals](https://github.com/Imrsv-tools/Matter-Library/issues/10), [dotted brows](https://github.com/Imrsv-tools/Matter-Library/issues/11) and [a reusable look at a character part](https://github.com/Imrsv-tools/Matter-Library/issues/12). Use the last as a way to repeat a comparison. Keep the brow and eye issues independently verifiable. The earlier order and outstanding non-character work are in [the Roadmap](../Roadmap.md) and the dated [previous audit](261214_R_WhereWeStand.md).

## Pass 2 — What is repeating on the head? (2026-12-15)

The [long-hair spike](261215_R_Spike_LongHairBands.md) owns the measurements, limits and next test that distinguish a material change from a drawing or geometry fault.

## Pass 3 — Which work should move? (2026-12-15)

**Decision affected** — where to narrow an existing entry and where a new outcome would justify its own phase. The [Roadmap](../Roadmap.md) had no active phase when this pass proposed the sequence. [RD-MUI-1](#resolved) records the later direction to adopt it and assign numbers.

**F-MUI-3 — What we know how to make.** Matter authors an article from a recipe and maps or constants, assembles MaterialX, then checks the result in the receiving tool. In [Phase32](../Phases/Complete/Phase32_StrandHair.md) the lead judged the strand look, seven colours and three tints, and noted thinness at some angles. [Phase33 D5](../Phases/Complete/Phase33_SkinFromPictures.md) put pictures on a wearer. [Phase35](../Phases/Complete/Phase35_SkinOnAProfile.md) records the lead's cheek, face and ear comparison. [OXS F-OXS-1](261215_R_PlatformOxfordShirtingAsks.md) identifies a generated woven article and its batch review. These establish working routes to visible materials. Matching a real cuff's bend in another tool remains unproved.

**Original proposal, adopted and numbered in RD-MUI-1**

- **Hair That Reads as Hair** — narrow the existing entry first to a long and a short cut retaining natural highlights through a change of view, without the transverse bands.
- **Oxford Shirting at Scale** — a maker can turn a cuff, see its inside and button, and recognise the same weave at the same scale on reopening.
- **Skin on the Current Body** — a maker can reopen a painted skin on the intended layout, including the nail margins, and tell a misplaced map from a shading fault.
- **Measured Fabric Behaviour** — a maker can identify a tested cloth, reproduce a directional strip check and see the error when a solver predicts a second bend.

**How to cut that list.** If the hair finding belongs entirely to rendering or imported curves, keep the case for comparison and route the fix to its owner. Do not open a second strand-master phase on that evidence. The Oxford article can start in the standing material batch. Only a separate cross-tool proof would justify a phase. It can start before measurements. The skin comparison can proceed as soon as matching pictures and a wearer are available. Confirm what the consumer can already reopen under P38 first. The last outcome needs an identified sample and a repeatable physical observation. The [fabric reply](261025_R_PlatformFabricPhysicsAsks.md) keeps conversion and exchange distinct from observing the cloth.

**F-MUI-4 — Existing intentions to retain.** Interpret [RD-CMT-1 to 4](261027_R_CharacterMaterials.md) with the later [skin notice](261117_R_PlatformSkinMakingAsks.md) and [RD-SNB-1](261211_R_SkinAndHairOnTheNewBody.md). This is my reading for testing ownership. It makes no new assignment between projects.

| Who needs the result | What to keep fixed for the test | What that changes in future work |
|---|---|---|
| Groom | Same curves, widths and colour. Judge the character in Studio. Track Blender's presentation and shader separately in [BHA](261215_R_BlenderHair.md). | Strands already exist. Keep regional pigment, brows, lashes, stubble and body hair in *Hair Colour by Region*. Card coverage, curve shape and colour can fail independently. |
| Outfitting | Same cloth and grain. Compare one ply with an identified assembly. | Pair the reference with *UVs in Metres*. A correctly scaled sample can use today's profile. Fit, attachment, seams and the wearer belong to garment work. |
| Appearance | Same fitted pictures and lighting through a change of skin response. Then hold the material fixed through a change of layout. | Keep Phase28 paused and retain its goal. Check *Skin Layers* against the current layout. Keep *Eyes in the Shader*, the separate darker-skin profile question and the guide after use. |

## Pass 4 — What should Matter know beyond the look? (2026-12-15)

**Decision affected** — whether to start by broadening every material or by answering a question a maker already has.

**F-MUI-5.** Try this question on a single article first. **If I change only the colour, which observations can I still rely on?** A dyed appearance may share a measured substrate. A washed specimen needs evidence of equivalence. Adding a second ply changes the garment while leaving the article on its outside alone. [FPC Pass 2](261025_R_PlatformFabricPhysicsAsks.md) owns the proposed record, uncertainty and delivery checks.

For other families carry the distinction forward, without requiring identical fields. On hair distinguish an observed fibre diameter from the width chosen to draw a strand and the number of strands the groom represents. On skin distinguish evidence about pigment from the reach a renderer uses and the layout a picture fits. For any family let a person trace a value to the sample, units, conditions, source and permission, or see that it is unknown. A control chosen by eye or a solver fit should remain recognisable as such. Only generalise once another reader needs the same information.

## Resolved

[RD-WWS-1](261214_R_WhereWeStand.md) established the known-good comparison first.

**RD-MUI-1 — Adopt the proposed order and number all four phases.** The lead, 2026-12-15, answering “Adopt this proposed order in the roadmap?” after the four outcomes were presented in order, said *“yes and number”*.

**My reading.** The lead approved the sequence and numbering. The [Roadmap](../Roadmap.md) numbering rule supplies the next unused numbers after Phase35, in that order. The earlier order is at `1920405`. The first entry carries forward the existing hair work.

- [Phase36 — Hair That Reads as Hair](../Phases/Phase36_HairThatReadsAsHair.md)
- [Phase37 — Oxford Shirting at Scale](../Phases/Phase37_OxfordShirtingAtScale.md)
- [Phase38 — Skin on the Current Body](../Phases/Phase38_SkinOnTheCurrentBody.md)
- [Phase39 — Measured Fabric Behaviour](../Phases/Phase39_MeasuredFabricBehaviour.md)

The decision leaves the cause of the bands, the choice of swatch, how to store measurements and the division of implementation work open. Discovery is a separate decision.

## Open questions

- **Q-MUI-1** — which change moves the hair bands? [Q-LHB-1](261215_R_Spike_LongHairBands.md) is the smallest discriminating test.
- **Q-MUI-2 — answered by RD-MUI-1.** All four outcomes have a place on the Roadmap. The Oxford phase includes the comparison across tools.
- **Q-MUI-3** — can we pair a shareable swatch with measurements of its actual cuff construction? Until then the evidence is limited to the [Oxford reply](261215_R_PlatformOxfordShirtingAsks.md).

## Status

- **Passes captured** — intake, hair comparison by reference, candidate order and material evidence, 2026-12-15.
- **Ruled** — RD-MUI-1 in [Resolved](#resolved), 2026-12-15.
- **Current direction** — isolate the visible defect first. One small independent follow-up is to log the fabric request with Oxford as its example. At this read M18 is taken and M19 is provisional. The ledger is a planning document. The only tool references found were documentation in `check_fixture_sync.py` and `run_all.py` about another row. I found no program reading or generating incoming rows.
- **Open** — Q-MUI-1 and Q-MUI-3. This research produced no new asset, render, physical measurement, external reply or issue.
- **▶ Next** — [Hair That Reads as Hair](../Phases/Phase36_HairThatReadsAsHair.md) has a brief (`c9b47f9`, 2026-12-15). Step 36.1 starts with repeated Studio captures at fixed exposure. The archived pair in [Long hair bands](261215_R_Spike_LongHairBands.md) changed exposure between draws.
