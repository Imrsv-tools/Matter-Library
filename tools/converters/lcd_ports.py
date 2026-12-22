"""The frozen Creator port vocabulary (LCDSchema.md §Creator-adjustable subset), as plain data.

It lives apart from the assembler so that a tool with no MaterialX module can read it: the
carrier check runs under the USD toolchain's Python, which has `pxr` and no `MaterialX`, and for
as long as it imported this from `assemble_mtlx` it could not start there (Matter-Library#2).
`assemble_mtlx` imports it from here and is still where the vocabulary is USED; this file imports
nothing.
"""

DUST_COLOR = "0.413, 0.386, 0.308"   # linear; see overlayN_color below

# Frozen LCD interface-input vocabulary (LCDSchema.md, Phase 53 D3):
#   port name -> (type, default value string, uiname, extra-attrs dict)
LCD_PORTS = {
    "base_color_tint": ("color3", "1.0, 1.0, 1.0", "Base Color Tint", {}),
    "uv_scale": ("vector2", "1.0, 1.0", "UV Scale", {}),
    "uv_offset": ("vector2", "0.0, 0.0", "UV Offset", {}),
    "uv_rotation": ("float", "0.0", "UV Rotation (deg)",
                    {"unittype": "angle", "unit": "degree"}),
    "overlay1_density": ("float", "0.0", "Overlay 1 Density", {}),
    "overlay2_density": ("float", "0.0", "Overlay 2 Density", {}),
    "overlay3_density": ("float", "0.0", "Overlay 3 Density", {}),   # added 2026-09-25 (cap 2 -> 3)
    "maskset_blend": ("float", "0.0", "Maskset Blend", {}),
    "roughness_bias": ("float", "0.0", "Roughness Bias", {}),
    # Phase10 (RD-P10-1): a DEPOSIT overlay's colour (dust), which the Creator may change. The
    # start value is Physically Based's Sand (CC0; 0.44, 0.386, 0.231) desaturated halfway to its
    # own luminance, since household dust is greyer than sand. MasterSet §Overlay semantic.
    "overlay1_color": ("color3", DUST_COLOR, "Overlay 1 Color", {}),
    "overlay2_color": ("color3", DUST_COLOR, "Overlay 2 Color", {}),
    "overlay3_color": ("color3", DUST_COLOR, "Overlay 3 Color", {}),
    # Phase12 (RD-GLC-2): the colour seen THROUGH see-through matter, which the Creator may set.
    # OpenPBR's own name, type and range; the default here is OpenPBR's, and an article's start
    # value is its own authored `transmission_color` (masters.SET_PORTS).
    "transmission_color": ("color3", "1.0, 1.0, 1.0", "Transmission Color", {}),
    # Phase12 12.4: the colour a light emits and how bright it glows, which the Creator may set.
    # OpenPBR's own names, types and defaults; `emission_luminance` is radiance, as OpenPBR's
    # input is (Learnings MaterialX M3), from 0 with no maximum. An article starts at its own.
    "emission_color": ("color3", "1.0, 1.0, 1.0", "Emission Color", {}),
    "emission_luminance": ("float", "0.0", "Emission Luminance", {}),
}

# Each port's range, per channel for a colour or a vector: (min, max), None where the range is open.
# A copy of LCDSchema.md §Creator-adjustable subset's frozen "Range / default" column, as data, for a
# reader that must state it (the site file, Phase13 13.1). `uv_scale` is "greater than 0": its min
# is exclusive (LCD_MIN_EXCLUSIVE). The spec is the authority; this table follows it.
LCD_RANGES = {
    "base_color_tint": (0.0, 1.0),
    "uv_scale": (0.0, None),
    "uv_offset": (None, None),
    "uv_rotation": (0.0, 360.0),
    "overlay1_density": (0.0, 1.0),
    "overlay2_density": (0.0, 1.0),
    "overlay3_density": (0.0, 1.0),
    "maskset_blend": (0.0, 1.0),
    "roughness_bias": (-0.5, 0.5),
    "overlay1_color": (0.0, 1.0),
    "overlay2_color": (0.0, 1.0),
    "overlay3_color": (0.0, 1.0),
    "transmission_color": (0.0, 1.0),
    "emission_color": (0.0, 1.0),
    "emission_luminance": (0.0, None),
}
LCD_MIN_EXCLUSIVE = {"uv_scale"}

# The ports that travel Blender -> USD as material inputs: every port but the UV placement, which
# travels as geometry and is Studio-side (S3). The Blender loader exposes them, the exporter carries
# their edits and checks their ranges, the asset-library check asks for them.
TRAVEL_PORTS = tuple(p for p in LCD_PORTS if not p.startswith("uv_"))
COLOR_PORTS = frozenset(p for p, (kind, *_) in LCD_PORTS.items() if kind == "color3")
