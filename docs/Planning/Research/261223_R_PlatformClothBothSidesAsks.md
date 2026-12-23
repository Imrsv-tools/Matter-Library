# Research — Loose cloth seen from its inside

**23 December 2026 · CBS · Pass 1 from a consuming application (IMRSV Studio).** A request for discussion. It makes no release, format or roadmap decision. The library's pass is owed.

## Pass 1 — What a Creator sees

**What happened.** In IMRSV Studio a Creator can now let a character's clothes settle around a pose. On 23 December 2026 the lead did it with a seated character in a knee-length skirt and saw through the skirt's far side: with the character seated, the inside of the cloth faces the camera, and the inside is not drawn. His words: *"it seems the skirt is single sided... so we can see throug the other side when the character is sitting... this will be more about setting correct rules for the clothing materails"*.

**CBS-F1 — It follows the contract.** The skirt wears `Denim_Indigo_Clean_Base_s001_v01` and the tunic over it `Cotton_Jersey_Clean_Base_s001_v01`. Both articles name the Opaque master, and [MasterSet](../../specs/Ontology/MasterSet.md) §Material-settings intent draws an Opaque article from the front only. A mesh's `doubleSided` does not change that ([Creator Asset Profile](../../specs/Contract/CreatorAssetProfile.md)). Read at `7a4aa5a`.

**CBS-F2 — Where it shows.** Any cloth made as one sheet whose inside can face the camera: a skirt or a dress on a seated or striding character, a wide sleeve, an open jacket, a curtain, a flag. IMRSV's asset tooling met the same question on 11 October and counted twelve articles made for sheets on a one-sided master: ten cloths and leathers, paper and cardboard. That count was not repeated here.

**CBS-F3 — Modelling the inside is the costly route for loose clothes.** The profile's answer for a cuff is a real inner facing, and that stays right for a cuff. For a whole skirt it is a second layer of cloth a millimetre or two behind the first. A cloth solver then has twice the cloth to settle and two layers nearer to each other than it keeps cloth apart. *Reasoned from one cloth solver; not measured with a lining.*

### The ask

| # | Ask | What it would let a maker do |
|---|---|---|
| **A1** | **Say how cloth made as one sheet is drawn from both sides**, and give the sheet articles that form: a two-sided form of the Opaque master (MasterSet's drift note of 9 November 2026 says an instance asset can carry the override), a master of its own, or whatever the library finds right. | Put denim on a skirt and have its inside drawn |
| **A2** | **Say what the inside looks like.** The same maps lit from behind may be enough; denim's inside is paler than its face. | Know whether the reverse is shown or only filled |

**CBS-Q1 — Which articles?** All those made for sheets, or a choice the maker makes for each garment? A tailored jacket with a real lining does not need it, and drawing both sides has a cost the library can measure.

**What waits on this.** Nothing is blocked. The clothes settle and are kept correctly; only their inside is missing.

## Status

Pass 1 written 23 December 2026 from the consumer's side. **The library's pass is owed.** Suggested ledger row, under the library's own next id: *Cloth made as one sheet is drawn from both sides.*
