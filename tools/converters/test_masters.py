#!/usr/bin/env python3
"""Units for masters.py (platform #563): per master, a recipe that keeps its rules passes and each
rule broken fails; an input a master does not take fails; each master's carriers hold on a real
article of it and each one taken away (or, for one it must not have, added) fails.

    uv run tools/converters/test_masters.py        exit 0 = PASS
"""
import sys
from fnmatch import fnmatch
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "validators")]
import MaterialX as mx  # noqa: E402
import masters as M  # noqa: E402
import validate_material as VM  # noqa: E402

fails = []


def check(cond, what):
    print(("  [PASS] " if cond else "  [FAIL] ") + what)
    if not cond:
        fails.append(what)


# A recipe of each master that keeps its rules: its authored fields, as an author writes them.
GOOD = {
    "Opaque": {"base_color_map": True},
    "TwoLayer": {"maskset_tex": "m.png", "layer2_roughness": 0.6, "lcd_ports": ["maskset_blend"]},
    "Masked": {"opacity_tex": "o.png", "opacity_cutoff": 0.5},
    "Hair": {"cutout_map": True, "thin_walled": True, "subsurface_weight": 0.5, "base_color_map": True},
    "HairStrand": {"base_color_const": "0.2, 0.1, 0.05", "lcd_ports": ["base_color_tint", "roughness_bias"]},
    "Emissive": {"emission_color": "1, 0.5, 0.2", "emission_luminance": 50.0,
                 "lcd_ports": ["emission_color", "emission_luminance"]},
    "TranslucentThin": {"transmission": 1.0, "thin_walled": True, "transmission_color": "0.9, 0.9, 0.9",
                        "lcd_ports": ["transmission_color"]},
    "TranslucentThick": {"transmission": 1.0, "thin_walled": False, "transmission_depth": 0.05},
    "Subsurface": {"subsurface_weight": 1.0, "makeup": True, "normal_map_tex": "n.png", "coat_weight": 0.3},
    "Skin": {"subsurface_weight": 1.0, "subsurface_radius": 0.004, "shine_maps": True, "base_color_map": True},
    "system": {},
}
WRONG = {"present": None, "absent": "x", ">0": 0.0, "true": False, "false": True}

check(set(GOOD) == set(M.MASTERS), "every master has a recipe here")
for master, good in GOOD.items():
    check(M.errors(master, good) == [], f"{master}: a recipe keeping its rules passes {M.errors(master, good)}")
    for field, word in M.MASTERS[master].rules:
        bad = {k: v for k, v in good.items() if not fnmatch(k, field)}
        if WRONG[word] is not None:
            bad[field] = WRONG[word]
        errs = M.errors(master, bad)
        check(any(field in e for e in errs), f"{master}: {field} {M.WORDS[word]}, broken, fails: {errs}")
    for port in M.MASTERS[master].ports:
        bad = dict(good, lcd_ports=[p for p in good["lcd_ports"] if p != port])
        check(any(port in e for e in M.errors(master, bad)), f"{master}: without the {port} port, fails")

check(any("makeup is an input of the masters ['Skin', 'Subsurface']" in e
          for e in M.errors("Opaque", {"makeup": True})), "Opaque takes no makeup")
check(any("cutout_map is an input" in e for e in M.errors("Subsurface", {"subsurface_weight": 1.0, "cutout_map": True})),
      "Subsurface takes no cut-out")
check(any("transmission_color is an input" in e for e in M.errors("Opaque", {"lcd_ports": ["transmission_color"]})),
      "a SET port off its master fails")
check(M.errors("Opaque", {"transmission_color": "1, 1, 1"}) == [],
      "a SET port's field alone (no port) is no input")
check(any("unknown master" in e for e in M.errors("Velvet", {})), "an unknown master fails")
check(M.DRAWN == [m for m in M.MASTERS if m != "system"], "every master but system is drawn")
check([m for m in M.MASTERS if M.scatters(m)] == ["Subsurface", "Skin"], "Subsurface and Skin scatter")

# The carriers, on a real article of each master.
library = sorted((HERE.parents[1] / "MatterLibrary" / "materials").rglob("*.mtlx"))


def load(path):
    doc = mx.createDocument()
    mx.readFromXmlFile(doc, str(path))
    return doc


articles, wanted = {}, {m for m, spec in M.MASTERS.items() if spec.carriers}
for path in library:
    articles.setdefault(VM._master_token(load(path)), path)
    if wanted <= set(articles):
        break


def shader(doc):
    return next(n for n in doc.getNodes() if n.getCategory() == "open_pbr_surface")


def break_carrier(doc, where, name, word):
    """Take the carrier away, or for one the article must not have, add it."""
    graph = doc.getNodeGraphs()[0]
    if word == "absent":
        if where == "shader":
            shader(doc).addInput(name, "float").setValueString("1")
        elif where == "iface":
            graph.addInput(name, "float")
        else:
            graph.addNode("image", "a_picture", "color3")
    elif where == "shader":
        shader(doc).removeInput(name)
    elif where == "iface":
        for ng in doc.getNodeGraphs():
            ng.removeInput(name)
    else:
        for ng in doc.getNodeGraphs():
            for n in ng.getNodes():
                if fnmatch(n.getName(), name):
                    ng.removeNode(n.getName())


for master, spec in M.MASTERS.items():
    if not spec.carriers:
        continue
    path = articles[master]
    check(VM.check_master_conformance(load(path)) == [], f"{master}: {path.name} has its carriers")
    for where, name, word, why in spec.carriers:
        doc = load(path)
        break_carrier(doc, where, name, word)
        errs = VM.check_master_conformance(doc)
        check(any(f"{where} {name} " in e for e in errs), f"{master}: {where} {name} {M.WORDS[word]}, broken, fails")

print("RESULT: " + ("ALL PASS" if not fails else f"{len(fails)} FAIL"))
sys.exit(1 if fails else 0)
