#!/usr/bin/env python3
"""A recipe: the one thing an author (human or agent) writes for an article.

`tools/converters/recipes/<name>.json`; the assembler (assemble_mtlx.py) makes the .mtlx from it.
This module holds what a recipe is and what it must pass, so nothing else copies either:

  * `Recipe`, every field a recipe may hold, each with its type, its rule (an enum taken from its
    source, a pattern, a length, a range) and its default; the required ones are marked;
  * `load(path)`, which reads one with strict keys, and `path(name)`, a library recipe's file;
  * `verdict(d)`, the gates a recipe dict must pass (the `recipe` lane of run_all.py):

  G1  strict keys      an unknown or misspelled key is an error, never silently dropped
  G2  types and rules  each field's type, enum, pattern and length; the required fields
  G3  taxonomy         the domain/class pair is a class in Taxonomy.md; a Character article's
                       species and part
  G5  path agreement   `path` is <domain>/<class>/<name>.mtlx (and the file is <name>.json)
  G6  plausibility     each field's physical range (albedo, roughness, IOR ...)
  G7  layer assignment every texture exists; what the master takes, requires and forbids
                       (masters.py); overlays, masks and layers that hang together
                       (`Recipe.errors`, which the assembler checks too)
  G8  fitted picture   a Character article's own picture and maps fit the part mesh they name
  G9  scale fit        meters_per_tile is exactly its scale tag's length (sUKN: 0.0)

What a gate cannot judge (whether a layer is RELEVANT to the matter, whether a master FITS it)
is the author's stated rationale plus the maintainer's review.

No MaterialX: Blender's Python and the asset-library check read recipes through this too.

    recipe.py [<recipe.json> ...]     # default: every tools/converters/recipes/*.json
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import MISSING, dataclass, field, fields
from pathlib import Path

import groups as G
import masters as M
from lcd_ports import COLOR_PORTS, LCD_PORTS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RECIPES = HERE / "recipes"
MATERIALS = ROOT / "MatterLibrary" / "materials"
ISLANDS = ROOT / "library" / "meshes"          # each part mesh's UV islands (fit/make_kits.py)


def path(name: str) -> Path:
    """A library recipe's file."""
    return RECIPES / f"{name}.json"


def load(p: Path) -> Recipe:
    """One recipe, any path, with strict keys (G1) but without the rest of the verdict."""
    return Recipe.from_dict(json.loads(Path(p).read_text(encoding="utf-8")))


def find(name: str) -> Recipe | None:
    """A library recipe by name; None when the article has none."""
    return load(path(name)) if path(name).is_file() else None


# --- the closed sets a field takes its values from --------------------------------------
# G3: mirrors docs/specs/Ontology/Taxonomy.md (as LCD_PORTS mirrors LCDSchema.md). `atmospheric`
# is listed there but struck through: out of scope for prop-applied matter (Taxonomy.md
# §Coverage), so no article may use it.
TAXONOMY = {
    "natural": {"stone", "wood", "soil", "mineral"},
    "engineered": {"metal", "glass", "ceramic", "cementitious", "composite"},
    "synthetic": {"plastic", "polymer", "textile", "coating"},
    "environmental": {"sand", "vegetation", "liquid"},
    "utility": {"emissive", "virtual", "energy"},
    "biological": {"tissue", "keratin", "bone"},
}
# Scale tag -> metres per UV tile (Identity.md §Scale tags). `sUKN` (unsized) is left out on
# purpose: a SHARED layer (overlay or maskset) is sampled at its own size, so an unsized layer is
# refused; an article may still be sUKN.
SCALE_TAG_METRES = {
    "s0001": 0.001, "s001": 0.01, "s01": 0.1, "s1": 1.0, "s10": 10.0, "s100": 100.0,
}
STATUSES = ("draft", "candidate", "approved", "deprecated", "retired")
ORIGINS = ("scan", "procedural", "measured", "agent-drafted")
SOURCE_KINDS = ("physicallybased", "judgement", "ambientcg", "procedural")
MAX_OVERLAYS = 3   # MasterSet.md: <=3 overlay layers, <=1 maskset (raised from 2, 2026-09-25)
# a colour is "r, g, b" in linear sRGB (lin_rec709)
RGB = r"^\s*-?[0-9.]+(e-?[0-9]+)?\s*,\s*-?[0-9.]+(e-?[0-9]+)?\s*,\s*-?[0-9.]+(e-?[0-9]+)?\s*$"


def rgb(s: str) -> list[float]:
    """A colour's three channels."""
    return [float(c) for c in s.split(",")]
_LAYER_TAG = re.compile(r"_(s\d+|sUKN)\.png$")


def layer_size_m(p: str) -> float | None:
    """A shared layer's real-world size, read off its filename's scale tag (None: unsized)."""
    m = _LAYER_TAG.search(p)
    return SCALE_TAG_METRES.get(m[1]) if m else None


def _f(default=MISSING, **rule):
    """A field and its rule: key (its JSON name), required, enum, pattern, length, range, items."""
    if isinstance(default, (list, dict)):
        return field(default_factory=type(default), metadata=rule)
    return field(default=default, metadata=rule)


UNIT, SIGNED, IOR, POSITIVE = (0.0, 1.0), (-1.0, 1.0), (1.0, 3.0), (0.0, None)


@dataclass
class Overlay:
    """A tiling packed-data overlay (dust, scratches), gated by an adjustable density port.

    Perturbs normal + roughness. A DEPOSIT overlay (one with a ``color_port``) also covers the
    surface with that port's colour, weighted by its effect; its packed channels never become
    colour (MasterSet.md §Overlay semantic).
    """
    texture: str = _f(required=True)        # relative path to the packed overlay data texture (RGBA)
    density_port: str = _f(required=True, enum=[p for p in LCD_PORTS if p.endswith("_density")])
    color_port: str | None = _f(None, enum=[p for p in LCD_PORTS if p.startswith("overlay") and p.endswith("_color")])


@dataclass
class Recipe:
    """Everything a recipe holds: what the assembler emits, and the words and records around it."""
    name: str = _f(required=True, pattern=r"^[A-Za-z0-9_]{1,63}$")   # the stem (Identity.md)
    master: str = _f(required=True, enum=list(M.MASTERS))
    domain: str = _f(required=True, enum=list(TAXONOMY))
    klass: str = _f(required=True, key="class")        # a class of the domain (G3)
    scale_tag: str = _f("s01", required=True, enum=[*SCALE_TAG_METRES, "sUKN"])
    meters_per_tile: float = _f(0.1, required=True, range=POSITIVE)

    # --- never in the .mtlx: the recipe's own records and the words a person reads -------
    # <domain>/<class>/<name>.mtlx under MatterLibrary/materials/; a Character article's is
    # character/<species>/<part>/<name>.mtlx
    path: str | None = _f(None, required=True, pattern=r"^[a-z]+/[a-z]+(/[a-z]+)?/[A-Za-z0-9_]+\.mtlx$")
    comment: str | None = _f(None, key="_comment")     # why this master, what the article is for
    # where the grounded values came from: a Physically Based record (lookup_physically_based.py)
    # or {kind: judgement, why}
    sources: list[dict] = _f([])            # each a {kind: SOURCE_KINDS, ...}
    # the lifecycle state before a release (missing = draft): candidate = passed USDLiveView and
    # Blender in the parity rig; approved = Unreal agrees too. A release's own lives in its lockfile.
    status: str | None = _f(None, enum=STATUSES)
    # the site's words (SiteFile.md), confirmed by the maintainer with the picture: a name where the
    # tokens read badly, one plain public line, lowercase search words with synonyms, where it came from
    label: str | None = _f(None, length=(1, 60))
    summary: str | None = _f(None, length=(10, 160))
    search_words: list[str] = _f([], length=(1, None), items={"pattern": r"^[a-z0-9%][a-z0-9% .-]*$"})
    origin: list[str] = _f([], length=(1, None), items={"enum": ORIGINS})

    # texture maps (relative paths; omit -> use the constant fallback value below)
    base_color_tex: str | None = _f(None)
    roughness_tex: str | None = _f(None)
    normal_tex: str | None = _f(None)
    metalness_tex: str | None = _f(None)
    # constant fallbacks (used when the matching *_tex is absent)
    base_color_const: str = _f("0.8, 0.8, 0.8", range=UNIT, pattern=RGB)
    roughness_const: float = _f(0.5, range=UNIT)
    metalness_const: float = _f(0.0, range=UNIT)
    specular_ior: float = _f(1.5, range=IOR)
    transmission: float = _f(0.0, range=UNIT)          # >0 for TranslucentThin/Thick
    emission_color: str | None = _f(None, pattern=RGB)             # set -> emissive contribution (not bounded)
    emission_luminance: float = _f(0.0, range=POSITIVE)

    # --- Author tier, Lane A: real OpenPBR inputs, authored on the shader node ---
    opacity_tex: str | None = _f(None)                  # -> geometry_opacity (what Masked thresholds)
    transmission_color: str | None = _f(None, range=UNIT, pattern=RGB)   # absorption colour (Beer-Lambert)
    transmission_depth: float | None = _f(None, range=POSITIVE)  # absorption depth; Thick's own
    thin_walled: bool | None = _f(None)                 # THE OpenPBR thin-vs-thick discriminator
    subsurface_weight: float = _f(0.0, range=UNIT)      # >0 -> authored
    subsurface_color: str | None = _f(None, range=UNIT, pattern=RGB)
    subsurface_radius: float | None = _f(None, range=POSITIVE)     # the length scale
    subsurface_radius_scale: str | None = _f(None, pattern=RGB)    # per-channel MFP multiplier
    # > 0 scatters forward (skin ~0.8); Blender honours 0..1 only (random-walk methods)
    subsurface_scatter_anisotropy: float | None = _f(None, range=SIGNED)
    # coat and fuzz: OpenPBR layers any master may carry (MasterSet: sheen and clearcoat are Opaque
    # params). Each is authored only when set, so an article that sets none of them assembles
    # byte-identically to before (the determinism lane).
    coat_weight: float | None = _f(None, range=UNIT)
    coat_color: str | None = _f(None, range=UNIT, pattern=RGB)     # the coat's tint of what lies under it
    coat_roughness: float | None = _f(None, range=UNIT)
    coat_ior: float | None = _f(None, range=IOR)
    fuzz_weight: float | None = _f(None, range=UNIT)    # a fine grazing-angle sheen; Blender's Sheen
    fuzz_color: str | None = _f(None, range=UNIT, pattern=RGB)
    fuzz_roughness: float | None = _f(None, range=UNIT)
    # the highlight stretched along the mesh's UV tangent (U); hair strands run along V
    specular_roughness_anisotropy: float | None = _f(None, range=UNIT)
    # the specular lobe's weight, authored only when set. Card hair is MATTE: a highlight across a
    # card reads as a flat sheet, so Hair_Natural sets 0.
    specular_weight: float | None = _f(None, range=UNIT)

    # --- Author tier, Lane B: no OpenPBR input exists -> named interface inputs ---
    opacity_cutoff: float | None = _f(None, range=UNIT)  # Masked; thresholds the opacity source
    # Masked and Hair: declares the mesh-supplied cut-out (LCDSchema §Cut-out map); excludes opacity_tex
    cutout_map: bool = _f(False)
    # declares the mesh's own picture (LCDSchema §Base colour map), multiplied into the base colour
    base_color_map: bool = _f(False)
    # a fitted Character article's OWN picture for base_color_map, drawn for the part mesh it `fits`
    # (relative path). A binding may still supply its own (the Carrier rule).
    base_color_map_tex: str | None = _f(None)
    # a fitted article's own shine maps (relative paths), drawn for `fits`; each declares its input
    # with that value (LCDSchema §Shine maps)
    roughness_map_tex: str | None = _f(None)
    normal_map_tex: str | None = _f(None)
    cavity_map_tex: str | None = _f(None)
    scatter_map_tex: str | None = _f(None)
    # declares all four shine inputs; one with no file of its own is empty, and the binding
    # supplies it, as base_color_map is (an empty one is its neutral value)
    shine_maps: bool = _f(False)
    # declares the makeup inputs (makeup_color_map, makeup_finish_map, makeup_amount), empty in the
    # article; the binding supplies the reference merge's pictures (LCDSchema §Makeup layer)
    makeup: bool = _f(False)
    layer_blend_balance: float | None = _f(None, range=UNIT)    # TwoLayer
    layer_blend_contrast: float | None = _f(None, range=UNIT)   # TwoLayer
    layer2_base_color_tex: str | None = _f(None)
    layer2_roughness_tex: str | None = _f(None)
    layer2_metalness_tex: str | None = _f(None)
    layer2_normal_tex: str | None = _f(None)
    layer2_base_color: str | None = _f(None, range=UNIT, pattern=RGB)     # used when no layer2_base_color_tex
    layer2_roughness: float | None = _f(None, range=UNIT)      # used when no layer2_roughness_tex
    layer2_metalness: float | None = _f(None, range=UNIT)      # used when no layer2_metalness_tex

    # layering: overlay 1 first (overlay 1 = the damage layer), <= MAX_OVERLAYS
    overlays: list[Overlay] = _f([])
    maskset_tex: str | None = _f(None)                  # <=1 maskset (R = layer-2 coverage, G/B = overlay gates)
    # which Creator ports to expose as interface inputs (LCD_PORTS keys, in order)
    lcd_ports: list[str] = _f([], required=True, items={"enum": list(LCD_PORTS)})
    # per-article starting values for exposed Creator ports (else the vocabulary's default)
    lcd_defaults: dict = _f({})            # Creator port -> its start value
    include_metadata: bool = _f(True)
    # the article's group and, for Character, its own taxonomy (groups.py). Written into
    # imrsv_metadata only when declared: no group means Matter, never read off the domain.
    group: str | None = _f(None, enum=[G.MATTER, G.CHARACTER])
    species: str | None = _f(None, enum=list(G.CHARACTER_TAXONOMY))
    part: str | None = _f(None, enum=[p for parts in G.CHARACTER_TAXONOMY.values() for p, _ in parts])
    # who brought the article into the library, as a handle; the library's own say "MatterBot".
    # A courtesy and for tracking, never a licence condition (the licence is CC0-1.0 library-wide).
    contributor: str | None = _f(None, required=True, length=(1, 64))
    # the part mesh a fitted article's picture is drawn for (groups.PART_MESHES)
    fits: str | None = _f(None, enum=list(G.PART_MESHES))

    @staticmethod
    def from_dict(d: dict) -> Recipe:
        """A recipe from its JSON; an unknown key is an error (G1), never silently dropped."""
        names = {_key(f): f.name for f in fields(Recipe)}
        unknown = sorted(set(d) - set(names))
        if unknown:
            raise ValueError(f"unknown recipe key(s) {unknown} (tools/converters/recipe.py)")
        kwargs = {names[k]: v for k, v in d.items()}
        kwargs["overlays"] = [Overlay(**o) for o in d.get("overlays", [])]
        return Recipe(**kwargs)

    def authored(self) -> dict:
        """The fields this recipe sets (field -> value): every one that differs from its default."""
        return {f.name: getattr(self, f.name) for f in fields(self)
                if getattr(self, f.name) != (f.default if f.default_factory is MISSING else f.default_factory())}

    def has_layer2(self) -> bool:
        """True when the recipe authors a second layer (any channel, texture or const)."""
        return any(getattr(self, f.name) is not None for f in fields(self) if f.name.startswith("layer2_"))

    def layers(self) -> list[str]:
        """The shared layers it samples: its overlays' textures, then its maskset."""
        return [o.texture for o in self.overlays] + ([self.maskset_tex] if self.maskset_tex else [])

    def errors(self) -> list[str]:
        """What does not hang together (G7; the assembler refuses the same): what the master takes,
        requires and forbids, and the overlays, masks, maps and layers."""
        errs = M.errors(self.master, self.authored())
        ports = self.lcd_ports
        errs += [f"unknown Creator port (not in the frozen vocabulary): {p!r}" for p in ports if p not in LCD_PORTS]
        if len(self.overlays) > MAX_OVERLAYS:
            errs.append(f"{len(self.overlays)} overlays; the cap is {MAX_OVERLAYS} (MAX_OVERLAYS, MasterSet.md)")
        for i, ov in enumerate(self.overlays, start=1):
            if ov.density_port != f"overlay{i}_density":
                errs.append(f"overlay {i} is driven by {ov.density_port!r}; expected overlay{i}_density")
            if ov.density_port not in ports:
                errs.append(f"overlay {i}: {ov.density_port} is not in lcd_ports (no control, no effect)")
            # a deposit's colour is its own slot's Creator port (MasterSet §Overlay semantic)
            if ov.color_port is not None and ov.color_port != f"overlay{i}_color":
                errs.append(f"overlay {i}'s deposit colour is {ov.color_port!r}; expected overlay{i}_color")
            if ov.color_port is not None and ov.color_port not in ports:
                errs.append(f"overlay {i}: {ov.color_port} is not in lcd_ports (the Creator could not change it)")
        deposits = {ov.color_port for ov in self.overlays}
        errs += [f"{p} is in lcd_ports but no overlay is a deposit with it (a dead control)"
                 for p in ports if p.startswith("overlay") and p.endswith("_color") and p not in deposits]
        errs += [f"{p!r} starts at the article's own {p}; do not repeat it in lcd_defaults (one place "
                 "holds the value)" for p in ports if p in M.SET_PORTS and p in self.lcd_defaults]
        if self.has_layer2() and not self.maskset_tex:
            errs.append("a layer-2 set requires a maskset: maskset.R IS the layer-2 coverage (MasterSet.md); "
                        "without it nothing says WHERE layer 2 sits")
        if self.maskset_tex and not (self.overlays or self.has_layer2()):
            errs.append("a mask with no overlays and no second layer gates nothing (a dead control)")
        if self.maskset_tex and "maskset_blend" not in ports:
            errs.append("a maskset needs the maskset_blend port: the master strength of its whole effect "
                        "(MasterSet.md); without it the maskset is inert")
        if (self.domain, self.klass) == ("utility", "virtual") and (self.overlays or self.maskset_tex):
            errs.append("a utility/virtual reference carries no wear layers (it stays pure)")
        if self.opacity_cutoff is not None and not (self.opacity_tex or self.cutout_map):
            errs.append("opacity_cutoff needs an opacity source to threshold: a cutoff with nothing to "
                        "threshold makes no holes")
        if self.cutout_map and self.opacity_tex:
            errs.append("an article has ONE opacity source: its own opacity_tex (a pattern of the "
                        "substance, like lace) or the mesh's cutout_map, not both")
        if self.base_color_map_tex and not self.base_color_map:
            errs.append("base_color_map_tex is the article's own picture for its base_color_map input: "
                        "declare base_color_map too")
        if bool(self.base_color_map_tex) != bool(self.fits):
            errs.append("a fitted picture and fits come together: the picture is drawn for the part "
                        "mesh fits names")
        if any(getattr(self, f"{m}_tex") for m in M.SHINE_MAPS) and not self.fits:
            errs.append("a shine map is drawn for a part mesh: declare fits")
        # the makeup mixes over the skin's base, and the scatter colour follows that mixed base; so
        # the article's scatter must follow its base (connected, not its own)
        if self.makeup and not (self.base_color_map and self.subsurface_weight > 0 and self.subsurface_color is None):
            errs.append("makeup goes on a skin whose scatter follows its base: base_color_map, "
                        "subsurface_weight > 0 and no subsurface_color of its own")
        # each layer is sampled at its own size RELATIVE to the article's tile
        if self.layers() and not self.meters_per_tile > 0:
            errs.append("an article carrying layers needs meters_per_tile > 0")
        errs += [f"shared layer {p!r} has no sized scale tag: a layer is sampled at its own size, so its "
                 f"tag is one of {sorted(SCALE_TAG_METRES)} (not sUKN)"
                 for p in self.layers() if layer_size_m(p) is None]
        return errs


def _key(f) -> str:
    return f.metadata.get("key", f.name)


# --- G1 / G2: the keys, their types and their rules -------------------------------------
_IS = {"str": lambda v: isinstance(v, str),
       "float": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
       "bool": lambda v: isinstance(v, bool),
       "dict": lambda v: isinstance(v, dict)}


def _shape_errors(cls, d, where: str) -> list:
    """G1 and G2 for one object (a recipe, an overlay)."""
    if not isinstance(d, dict):
        return [f"G2 {where}: expected an object, got {type(d).__name__}"]
    by_key = {_key(f): f for f in fields(cls)}
    errs = [f"G1 {where}: unknown key {k!r}" for k in d if k not in by_key]
    for k, f in by_key.items():
        if k in d:
            errs += _value_errors(d[k], f.type.split(" |")[0], f.metadata, f"{where}.{k}")
        elif f.metadata.get("required"):
            errs.append(f"G2 {where}: missing required key {k!r}")
    return errs


def _value_errors(v, kind: str, rule: dict, where: str) -> list:
    if kind.startswith("list["):
        if not isinstance(v, list):
            return [f"G2 {where}: expected a list, got {type(v).__name__}"]
        item = kind[5:-1]
        errs = _length_errors(len(v), rule, where)
        for i, x in enumerate(v):
            errs += (_shape_errors(Overlay, x, f"{where}[{i}]") if item == "Overlay"
                     else _value_errors(x, item, rule.get("items", {}), f"{where}[{i}]"))
        return errs
    if not _IS[kind](v):
        return [f"G2 {where}: expected {kind}, got {v!r}"]
    errs = []
    if "enum" in rule and v not in rule["enum"]:
        errs.append(f"G2 {where}: {v!r} is not one of {list(rule['enum'])}")
    if "pattern" in rule and not re.search(rule["pattern"], v):
        errs.append(f"G2 {where}: {v!r} does not match {rule['pattern']}")
    if isinstance(v, str):
        errs += _length_errors(len(v), rule, where)
    return errs


def _record_errors(d: dict) -> list:
    """G1 and G2 inside the two open objects: each source's kind, each start value's port."""
    errs = [f"G2 recipe.sources[{i}].kind: {s.get('kind')!r} is not one of {list(SOURCE_KINDS)}"
            for i, s in enumerate(d.get("sources", [])) if s.get("kind") not in SOURCE_KINDS]
    for k, v in d.get("lcd_defaults", {}).items():
        errs += ([f"G1 recipe.lcd_defaults: unknown key {k!r}"] if k not in LCD_PORTS else
                 _value_errors(v, "str", {"pattern": RGB} if k in COLOR_PORTS else {}, f"recipe.lcd_defaults.{k}"))
    return errs


def _length_errors(n: int, rule: dict, where: str) -> list:
    lo, hi = rule.get("length", (None, None))
    if (lo is not None and n < lo) or (hi is not None and n > hi):
        return [f"G2 {where}: length {n} is outside [{lo}, {hi}]"]
    return []


# --- G6: each field's physical range ------------------------------------------------------
# Colours are linear reflectances/transmittances; an IOR outside [1, 3] is no common solid or
# liquid (diamond is 2.42).
def range_errors(d: dict) -> list:
    # waived where unphysical is the point: the system fallback (magenta) and the utility/virtual
    # references (the UV grid)
    if d["master"] == "system" or (d["domain"], d["class"]) == ("utility", "virtual"):
        return []
    errs = []
    for f in fields(Recipe):
        lo, hi = f.metadata.get("range", (None, None))
        v = d.get(_key(f))
        if v is None or (lo is None and hi is None):
            continue
        values = rgb(v) if isinstance(v, str) else [v]
        if any((lo is not None and x < lo) or (hi is not None and x > hi) for x in values):
            errs.append(f"G6 {f.name} = {v!r}: outside [{lo}, {hi}]"
                        + (" in some channel (a surface cannot reflect or transmit more light than arrives)"
                           if isinstance(v, str) else ""))
    return errs


# --- G8: a fitted picture against its part mesh's layout ---------------------------------
# The share of any ONE island a picture may leave at its own background colour (the colour outside
# every island) before the island counts as unpainted. Measured 2026-10-15: MakeHuman's eye
# pictures paint their background a grey that is also 0.3 % of each eyeball; a bare island is 100 %.
# FALSE RED: 2026-10-15 — the first G8 counted bare pixels over the whole layout (limit 0.2 %) and
# refused every CC0 eye picture for that grey; it now counts per island.
BARE_ISLAND = 0.5


def size_ok(size: tuple, n: int) -> bool:
    """A part mesh's picture is square, at its ``map_size`` or a power-of-two multiple of it: the same
    UV layout at a finer size is the same mesh version. A smaller picture is still refused."""
    w, h = size
    k = w // n if w % n == 0 else 0
    return w == h and k >= 1 and k & (k - 1) == 0


def picture_errors(picture: Path, mesh_id: str) -> list:
    """What is wrong with a picture drawn for a part mesh ([] when it fits): its format, its size,
    and whether it covers every UV island (``library/meshes/<mesh>_islands.png``)."""
    import numpy as np  # noqa: PLC0415 (only a fitted article needs them)
    from PIL import Image  # noqa: PLC0415
    n = G.PART_MESHES[mesh_id]["map_size"]
    with Image.open(picture) as im:
        if im.format != "PNG" or im.mode != "RGB":
            return [f"G8 {picture.name} is {im.format} {im.mode}: a fitted picture is an RGB PNG "
                    "(read as sRGB; no alpha)"]
        if not size_ok(im.size, n):
            return [f"G8 {picture.name} is {im.size[0]} x {im.size[1]}: {mesh_id}'s pictures are {n} x {n} "
                    "(or a power-of-two multiple of it)"]
        f = im.size[0] // n
        px = np.asarray(im)[::f, ::f]          # the islands are drawn at n: one texel per island texel
    ids = np.asarray(Image.open(ISLANDS / f"{mesh_id}_islands.png")).astype(np.int64)  # 16-bit numbers
    outside = ids == 0
    if not outside.any():
        return []
    colours, counts = np.unique(px[outside].reshape(-1, 3), axis=0, return_counts=True)
    bg = colours[counts.argmax()]
    bare = (px == bg).all(axis=2)
    size = np.bincount(ids.ravel())
    share = np.bincount(ids.ravel(), weights=bare.ravel(), minlength=len(size))[1:] / np.maximum(size[1:], 1)
    empty = [k + 1 for k in np.flatnonzero((share > BARE_ISLAND) & (size[1:] > 0))]
    if empty:
        return [f"G8 {picture.name} leaves {len(empty)} of {int((size[1:] > 0).sum())} UV islands of {mesh_id} "
                f"unpainted (over half at its background colour {tuple(int(c) for c in bg)}): paint every "
                "island of the layout (its kit's _islands.png)"]
    return []


# A fitted article's own data maps: LINEAR DATA, so not the picture's rule: greyscale ("L") for an
# offset map, at the mesh's map size. No coverage test: the map's neutral value (no change) is
# right on any island and is its background too, so an island left neutral is not an unpainted one.
DATA_MAPS = {"roughness_map_tex": "L",
             "normal_map_tex": "RGB",     # a tangent-space normal, +Y up, flat = (128, 128, 255)
             "cavity_map_tex": "L",       # x specular_weight, open skin = 255
             "scatter_map_tex": "L"}      # radius x (1 + 4 map), thick skin = 0


def fitted_errors(d: dict) -> list:
    """G8 for one recipe: its own picture and data maps against the part mesh `fits` names (that
    the picture and `fits` come together is Recipe.errors')."""
    from PIL import Image  # noqa: PLC0415 (only a fitted article needs it)
    fits = d.get("fits")
    if not fits:
        return []
    errs = [] if d.get("group") == G.CHARACTER else ["G8 a fitted picture belongs to a Character article (group character)"]
    mesh, folder = G.PART_MESHES[fits], (MATERIALS / d["path"]).parent
    if d.get("species") != mesh["species"] or d.get("part") not in mesh["parts"]:
        errs.append(f"G8 {fits} is drawn for {mesh['species']} {mesh['parts']}; this article is "
                    f"{d.get('species')} {d.get('part')}")
    for key in ["base_color_map_tex", *DATA_MAPS]:
        f = (folder / d.get(key, "")).resolve()
        if not d.get(key) or not f.is_file():
            continue                     # a missing file is G7's
        if key == "base_color_map_tex":
            errs += picture_errors(f, fits)
        else:
            with Image.open(f) as im:
                n, mode = mesh["map_size"], DATA_MAPS[key]
                if im.format != "PNG" or im.mode != mode:
                    kind = "an RGB PNG" if mode == "RGB" else "a greyscale PNG"
                    errs.append(f"G8 {f.name} is {im.format} {im.mode}: {key} is {kind} (linear data; no alpha)")
                elif not size_ok(im.size, n):
                    errs.append(f"G8 {f.name} is {im.size[0]} x {im.size[1]}: {fits}'s maps are {n} x {n} "
                                "(or a power-of-two multiple of it)")
    return errs


# --- G9 ---------------------------------------------------------------------------------
# The lead: "We will want to be as firm as we can be that scale fits exactly into our scale
# options ... we should STRONGLY avoid fractions of that... worth noting for any of our generation
# toolsets." An article's tile is exactly its tag's length; an sUKN article tiles nothing and
# authors 0.0. Never stretch a source to fit: re-make it at a scale option's size.
# The articles already off their tag when the rule was made (2026-10-15), each with its recorded
# size. Each is a redo row in library/wishlist.yaml; a redo that lands on its tag must leave this
# list, and nothing joins it.
OFF_SCALE_KNOWN = {
    "Marble_Veined_Polished_Base_s01_v01": 0.5,
    "Lace_Floral_Clean_Base_s01_v01": 0.25,
}


def off_tag(d: dict) -> bool:
    """Whether a recipe's tile is not its scale tag's length (G9's test; sUKN and a missing size are not judged here)."""
    tag, mpt = d.get("scale_tag"), d.get("meters_per_tile")
    return tag in SCALE_TAG_METRES and mpt is not None and abs(mpt - SCALE_TAG_METRES[tag]) > 1e-9 * SCALE_TAG_METRES[tag]


def scale_fit_errors(d: dict) -> list:
    """G9 for one recipe: its meters_per_tile is exactly its scale tag's length."""
    tag, mpt, name = d["scale_tag"], d["meters_per_tile"], d["name"]
    if tag == "sUKN":
        return [] if not mpt else [f"G9 an sUKN article tiles nothing: meters_per_tile must be 0.0, not {mpt}"]
    want, off, known = SCALE_TAG_METRES[tag], off_tag(d), OFF_SCALE_KNOWN.get(name)
    if known is not None and not off:
        return [f"G9 {name} is on its tag now: remove it from OFF_SCALE_KNOWN"]
    if known is not None and mpt != known:
        return [f"G9 {name} is a known off-scale article at {known} m, now {mpt} m: "
                f"a redo lands on its tag ({want} m), never on another fraction"]
    if known is None and off:
        return [f"G9 meters_per_tile {mpt} is not its tag's length: {tag} is exactly {want} m. "
                "Re-make the source at a scale option's size; never stretch it to fit"]
    return []


# --- the verdict ----------------------------------------------------------------------------
# Every file the article names, relative to its own folder.
TEXTURES = [f.name for f in fields(Recipe) if f.name.endswith("_tex")]


def verdict(d: dict, file_stem: str | None = None) -> list:
    """Every gate's errors for one recipe dict, each prefixed with its gate id."""
    errs = _shape_errors(Recipe, d, "recipe") or _record_errors(d)
    if errs:
        return errs          # the later gates assume well-typed keys

    dom, cls, name = d["domain"], d["class"], d["name"]
    if cls not in TAXONOMY[dom]:
        errs.append(f"G3 class {dom}/{cls} is not in Taxonomy.md (the {dom} classes are {sorted(TAXONOMY[dom])})")
    # Character's own taxonomy: a group, and for Character a species and one of its parts. No group
    # means Matter; the group is never read off the domain.
    grp, species, part = d.get("group"), d.get("species"), d.get("part")
    errs += [f"G3 {e}" for e in G.character_errors(grp, species, part)]

    # the folder says what the file declares (a Character article sits under
    # character/<species>/<part>/, a Matter one under <domain>/<class>/)
    want = f"{G.folder_of(grp, species, part, dom, cls)}/{name}.mtlx"
    if d["path"] != want:
        errs.append(f"G5 path {d['path']!r} disagrees with its group/taxonomy and name: expected {want!r}")
    if file_stem is not None and file_stem != name:
        errs.append(f"G5 recipe file is {file_stem}.json but its name is {name!r}")

    errs += range_errors(d)

    folder = (MATERIALS / d["path"]).parent
    errs += [f"G7 {k} {d[k]!r} does not exist (resolved from the article's folder)"
             for k in TEXTURES if k in d and not (folder / d[k]).resolve().is_file()]
    errs += [f"G7 overlay {i} texture {ov['texture']!r} does not exist"
             for i, ov in enumerate(d.get("overlays", []), start=1) if not (folder / ov["texture"]).resolve().is_file()]
    errs += [f"G7 {e}" for e in Recipe.from_dict(d).errors()]
    errs += fitted_errors(d)
    errs += scale_fit_errors(d)
    return errs


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    ok = True
    for p in [Path(a) for a in argv] or sorted(RECIPES.glob("*.json")):
        errs = verdict(json.loads(p.read_text(encoding="utf-8")), p.stem)
        print(f"  [{'FAIL' if errs else 'PASS'}] {p.name}" + "".join(f"\n      {e}" for e in errs))
        ok = ok and not errs
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
