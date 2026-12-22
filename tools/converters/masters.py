"""The master set's rules, as data (MasterSet.md, LCDSchema.md).

Per master: the parts Blender switches on over the Opaque core, whether it draws both sides of a
face, the inputs it takes, what a recipe of it must and must not author, and the carriers its
generated article must have. ``errors`` checks a recipe against them; the recipe gate, the
assembler, ``validate_material`` (the carriers, on the ``.mtlx``), Blender's masters, the asset
library check and the Unreal driver read the table. No dependencies: Blender's Python and the USD
toolchain's import it.

The rules' words: ``present`` (authored), ``absent`` (not authored), ``>0``, ``true``, ``false``; a
field named with ``*`` is present when any field it matches is.
A carrier is (where, name, word, why): where is ``shader`` (an input of the article's
open_pbr_surface; ``>0`` reads the article's start value, the interface's when the graph drives
it), ``iface`` (a nodegraph interface input), ``graph`` (a node of its graphs, by name, ``*``
matching any run of characters) or ``picture`` (a node that reads an image); ``driven`` says a
shader input is fed by the graph.
"""

from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatch

SHINE_MAPS = ("roughness_map", "normal_map", "cavity_map", "scatter_map")   # the mesh's (Phase22)
# An input a master may take -> the recipe fields that declare it
INPUTS = {
    "cutout_map": ("cutout_map",),
    "base_color_map": ("base_color_map",),
    "shine_maps": ("shine_maps",) + tuple(f"{m}_tex" for m in SHINE_MAPS),
    "makeup": ("makeup",),
}
# The Creator ports that SET an OpenPBR input an author otherwise fixes on the shader (Phase12,
# LCDSchema §Creator-adjustable subset): inputs too, declared in lcd_ports; each starts at the
# recipe field of its own name, the article's value.
SET_PORTS = ("transmission_color", "emission_color", "emission_luminance")


@dataclass(frozen=True)
class Master:
    why: str = ""                       # what the master is, said with each rule it fails
    parts: frozenset = frozenset()      # Blender's parts over the Opaque core
    two_sided: bool = False             # MasterSet §Material-settings intent, the Two-sided column
    takes: frozenset = frozenset()      # INPUTS it takes
    rules: tuple = ()                   # (recipe field, word)
    ports: tuple = ()                   # lcd ports a recipe of it must expose
    carriers: tuple = ()                # (where, name, word, why) on its generated .mtlx


_SKIN_TAKES = frozenset({"base_color_map", "shine_maps", "makeup"})
_SCATTER = ((("shader", "subsurface_weight", "present", "nothing scatters at weight 0"),
             ("shader", "subsurface_color", "present", "the SSS colour"),
             ("shader", "subsurface_radius", "present", "the scattering length scale"),
             ("shader", "subsurface_radius_scale", "present", "the per-channel mean-free-path multiplier")))
_SEE_THROUGH = (("shader", "specular_ior", "present", "IOR is what refracts"),
                ("shader", "transmission_weight", "present", "nothing transmits at weight 0"),
                ("shader", "transmission_color", "present", "the absorption/tint colour"))
_STRAND_HAS_NO = ("base_color_tex", "roughness_tex", "normal_tex", "metalness_tex", "opacity_tex", "cutout_map",
                  "base_color_map", "opacity_cutoff", "overlays", "maskset_tex", "transmission",
                  "subsurface_weight", "coat_weight", "fuzz_weight", "emission_color", "thin_walled")

MASTERS = {
    "Opaque": Master(
        "base PBR (RD-H)", takes=frozenset({"base_color_map"})),
    "TwoLayer": Master(
        "two real layers, layer 2 where the maskset's R says (MasterSet.md)",
        parts=frozenset({"layer2"}),
        rules=(("maskset_tex", "present"), ("layer2_*", "present")), ports=("maskset_blend",),
        carriers=(("iface", "layer_blend_balance", "present", "the blend shaping controls"),
                  ("iface", "layer_blend_contrast", "present", "the blend shaping controls"),
                  ("graph", "maskset_tex", "present", "maskset.R IS the layer-2 coverage"),
                  ("graph", "layer2_*", "present", "two REAL layers is the whole master; a clearcoat cannot render rust"),
                  ("iface", "maskset_blend", ">0", "t = k * maskset_blend, so at 0 layer 2 is invisible"))),
    "Masked": Master(
        "a hard cut-out: its opacity source thresholded at opacity_cutoff",
        parts=frozenset({"opacity"}), two_sided=True, takes=frozenset({"cutout_map", "base_color_map"}),
        rules=(("opacity_cutoff", "present"),),
        carriers=(("iface", "opacity_cutoff", "present", "the cutoff IS this master's defining property"),
                  ("shader", "geometry_opacity", "driven", "a cutoff with nothing to threshold makes no holes"))),
    "Hair": Master(
        "the mesh's cut-out as soft coverage, light through the card (thin-walled subsurface whose colour is "
        "the tinted base colour)",
        parts=frozenset({"hair"}), two_sided=True, takes=frozenset({"cutout_map", "base_color_map"}),
        rules=(("cutout_map", "true"), ("opacity_cutoff", "absent"), ("thin_walled", "true"),
               ("subsurface_weight", ">0"), ("subsurface_color", "absent")),
        carriers=(("iface", "cutout_map", "present", "the strands are the mesh's cut-out, supplied at binding"),
                  ("iface", "opacity_cutoff", "absent", "that is Masked's hard cut-out; Hair's coverage is soft"),
                  ("shader", "geometry_opacity", "driven", "the cut-out map"),
                  ("shader", "geometry_thin_walled", "true", "light passes through the card"),
                  ("shader", "subsurface_weight", ">0", "no light passes through at 0"),
                  ("shader", "subsurface_color", "driven", "it follows the tinted base colour, or the tint never "
                                                           "reaches the light through the strands"))),
    "HairStrand": Master(
        "a colour, a roughness and a specular weight on each hair, drawn as strands",
        rules=tuple((f, "absent") for f in _STRAND_HAS_NO),
        ports=("base_color_tint", "roughness_bias"),
        carriers=(("shader", "geometry_opacity", "absent", "a strand is the hair's own shape"),
                  ("shader", "geometry_thin_walled", "absent", "a strand is the hair's own shape"),
                  ("iface", "base_color_tint", "present", "a Creator's hair colour"),
                  ("iface", "roughness_bias", "present", "a Creator's hair gloss"),
                  ("picture", "*", "absent", "a strand has no atlas"),
                  ("shader", "base_color", "driven", "the tint reaches the hair through it"))),
    "Emissive": Master(
        "it glows: its emission colour, above 0",
        parts=frozenset({"emission"}), takes=frozenset({"emission_color", "emission_luminance"}),
        rules=(("emission_color", "present"), ("emission_luminance", ">0")),
        carriers=(("shader", "emission_color", "present", "emission colour IS this master's defining property"),
                  ("shader", "emission_luminance", ">0", "it would not glow"))),
    "TranslucentThin": Master(
        "seen through a thin wall",
        parts=frozenset({"transmission"}), two_sided=True, takes=frozenset({"transmission_color"}),
        rules=(("transmission", ">0"), ("thin_walled", "true")),
        carriers=_SEE_THROUGH + (("shader", "geometry_thin_walled", "true", "THE OpenPBR thin-vs-thick discriminator"),)),
    "TranslucentThick": Master(
        "seen through a solid that absorbs with depth (Beer-Lambert)",
        parts=frozenset({"transmission", "thick"}), two_sided=True, takes=frozenset({"transmission_color"}),
        rules=(("transmission", ">0"), ("thin_walled", "false"), ("transmission_depth", "present")),
        carriers=_SEE_THROUGH + (("shader", "geometry_thin_walled", "false", "THE OpenPBR thin-vs-thick discriminator"),
                                 ("shader", "transmission_depth", "present", "absorption depth IS Thick's defining "
                                                                            "property; without it Thick is just Thin"))),
    "Subsurface": Master(
        "light scatters under its surface",
        parts=frozenset({"subsurface"}), takes=_SKIN_TAKES,
        rules=(("subsurface_weight", ">0"),),
        carriers=_SCATTER),
    "Skin": Master(
        "skin on one slab with a Subsurface Profile: it scatters by a weight and draws no coat (RD-P35-2)",
        parts=frozenset({"subsurface"}), takes=_SKIN_TAKES,
        rules=(("coat_weight", "absent"), ("subsurface_weight", ">0"), ("subsurface_radius", "present")),
        carriers=(("shader", "coat_weight", "absent", "the Skin master draws no coat; a coated article is Subsurface"),)
                 + _SCATTER),
    "system": Master("a system material, not drawn by a master"),
}

DRAWN = [m for m in MASTERS if m != "system"]   # the masters Blender and Unreal build
WORDS = {"present": "must be authored", "absent": "must not be authored", ">0": "must be > 0",
         "true": "must be true", "false": "must be false", "driven": "must be fed by the graph"}


def takers(input_name: str) -> list[str]:
    """The masters that take an input, sorted."""
    return sorted(m for m, spec in MASTERS.items() if input_name in spec.takes)


def scatters(master: str) -> bool:
    """True for a master whose light scatters under the surface (its Blender part is subsurface)."""
    return "subsurface" in MASTERS[master].parts


def holds(word: str, authored: bool, value) -> bool:
    """Whether a value says ``word`` (``authored``: whether it is there at all, or for ``driven``,
    whether the graph feeds it). A value may be the .mtlx's string."""
    if word in ("present", "driven"):
        return authored
    if word == "absent":
        return not authored
    if word == ">0":
        return authored and value not in (None, "") and float(value) > 0
    return authored and str(value).lower() == word


def errors(master: str, authored: dict) -> list[str]:
    """What a recipe of ``master`` breaks: an input its master does not take, a rule it fails, a port
    it does not expose, a SET port with no start value. ``authored``: the recipe's fields that are
    set, field -> value."""
    if master not in MASTERS:
        return [f"unknown master token: {master!r} (the masters are {sorted(MASTERS)})"]
    spec, ports = MASTERS[master], set(authored.get("lcd_ports") or ())
    errs = []
    declared = [n for n, fields in INPUTS.items() if any(f in authored for f in fields)]
    for name in declared + [p for p in SET_PORTS if p in ports]:
        if name not in spec.takes:
            errs.append(f"{name} is an input of the masters {takers(name)} (MasterSet.md); this article is {master}")
    errs += [f"{master}: {f} {WORDS[word]} ({spec.why})" for f, word in spec.rules
             if not holds(word, any(fnmatch(k, f) for k in authored), authored.get(f))]
    errs += [f"{master}: lcd_ports needs {p} ({spec.why})" for p in spec.ports if p not in ports]
    errs += [f"{p} is in lcd_ports but the recipe authors no {p} (the port has no start value)"
             for p in SET_PORTS if p in ports and p not in authored]
    return errs
