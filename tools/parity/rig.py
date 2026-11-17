#!/usr/bin/env python3
"""The parity rig: one material, side by side in USDLiveView's renderer, Blender and Unreal.

    uv run tools/parity/rig.py <article> [--sweep] [--width 512] [--samples 128]

``<article>`` is an article stem (``GreyCard_Neutral18_Clean_Base_s01_v01``) or a path to
its ``.mtlx``. The rig writes a render job (``job.py``), runs
the Storm, Blender and Unreal drivers on it, all at once (``--serial``: one after another), and
writes, into
``library/parity/<article>/`` (git-ignored):

* ``sheet.png`` — one row per slider setting: Storm | Blender | Unreal (Phase06:
  ``drivers/unreal.py``, when this machine has a runtime; otherwise the sheet says why) |
  where they differ (black = same, yellow = at the flag, red = 3x the flag);
* ``scorecard.md`` (and ``scorecard.json``) — per setting, how far it moved each tool and
  THE VERDICT, the Moved agreement (``moved_verdict``; Phase06 D9), beside ΔE2000 between the
  tools per subject, a diagnostic flagged over ``BAR``.

It prints both paths. ``--sweep`` renders every slider the article declares through its
range (Phase05 step 5.2); without it, only the article's own settings.

Tools: Storm via ``$USD_TOOLS_ROOT`` (as make_preview.py), Blender as ``$MATTER_BLENDER``
or ``blender`` on PATH (5.2 LTS), Unreal as ``drivers/unreal.py`` finds it. Blender renders on
the first device that can (``$MATTER_BLENDER_DEVICE`` = ``cpu`` or ``gpu`` forces it).
``--no-blender`` is for a machine whose Blender cannot render parity (Phase06: the UE machine's
Fedora build has no working Cycles GPU kernels and a colour config its OCIO cannot load): Storm
is then compared with Unreal, on Unreal's own mask.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "drivers"))
import compare  # noqa: E402
import job as jobmod  # noqa: E402
import storm  # noqa: E402
import unreal as unreal_driver  # noqa: E402  (drivers/unreal.py, Phase06)

OUT_ROOT = jobmod.REPO / "library" / "parity"
BLENDER_DRIVER = HERE / "drivers" / "blender_render.py"
TOOLS = ("storm", "blender", "unreal")        # the sheet's columns, in order; Storm is always rendered

# THE VERDICT is the "Moved" agreement (_Architecture.md §LCD; Phase06 D9): does each slider move
# every tool the same way, by about the same amount? Picture ΔE2000 between the tools is a
# DIAGNOSTIC that flags real bugs (wrong units, a lost texture), not a bar that caps the better
# renderer. BAR is where the diagnostic flags a difference; GRADED names the masters whose ΔE is
# expected under it (the others are judged "recognisable" by eye, their flag advisory).
BAR = 2.0
MOVED_FLOOR = 0.5        # below this (dE2000) a slider moved nothing in that tool
MOVED_ONE_SIDED = 0.25   # a tool moving under this fraction of the most-moved one: ONE-SIDED
MOVED_UNEVEN = 0.5       # ... under this fraction: UNEVEN (both moved, by clearly different amounts)
GRADED = {"Opaque", "Masked", "Hair", "Emissive", "TwoLayer"}
# Views whose numbers are advisory for a graded master (set from the first numbers, 5.4):
# on the whole set a cut-out's holes are smaller than a pixel, and a real-time renderer
# (Storm, Unreal) filters the opacity texture BEFORE the cut-out test while a path tracer
# cuts per sample, so the two draw different coverage there by construction. The close-up,
# where the holes are resolved, is graded.
ADVISORY_VIEWS = {"Masked": {"wide"}, "Hair": {"wide"}}   # Hair: a cut-out too (Phase08 8.1)


VIEW_LABELS = {"wide": "whole set", "close": "close-up", "dim": "whole set, -4 stops",
               "side": "cube from the side"}
VIEW_NOTES = {
    "side": "The cube's flat front face, 50 degrees off its normal, the grid wall behind it and "
            "the sphere hidden. A thin-walled article must leave the wall's lines running straight "
            "through the cube; a solid must move them (MasterSet, Material-settings intent). Storm "
            "cannot bend at all, so its column is straight for both; judge this view by eye, on "
            "Blender and Unreal.",
    "close": "The cube's front face and the floor in front: wear layers are big enough to "
             "see here (a 1 cm grain is ~15 px).",
    "dim": "The whole set at exposure -4 (1/16): emission is judged here, unclipped (at "
           "exposure 0 a bright emitter is display white in both tools).",
}


def graded(master: str, view: str) -> bool:
    return master in GRADED and view not in ADVISORY_VIEWS.get(master, set())


def verdict(master: str, view: str, de: float, md: bool = True) -> str:
    """The ΔE diagnostic's flag: 'under' / 'OVER' BAR, marked advisory where this master's view
    is not graded. Not the verdict (``moved_verdict``)."""
    word = "under" if de < BAR else ("**OVER**" if md else "OVER")
    return word if graded(master, view) else f"{word} (advisory)"


def moved_verdict(mv: dict | None, md: bool = True) -> tuple[str, bool]:
    """THE verdict of a slider row: how its move compares across the tools (``compare.moved``, each
    tool's own picture against its own defaults). Returns (the word, passed). A row with no move to
    compare (the defaults) has no verdict of its own: its ΔE is the diagnostic."""
    if not mv:
        return "—", True
    hi, lo = max(mv.values()), min(mv.values())
    b = (lambda w: f"**{w}**") if md else (lambda w: w)
    if hi < MOVED_FLOOR:
        return "no change in any tool", True
    if lo < MOVED_ONE_SIDED * hi:
        return b("ONE-SIDED"), False
    if lo < MOVED_UNEVEN * hi:
        return b("UNEVEN"), False
    return "moved alike", True


# The sweep (Phase05 Brief, first human test click 2): each slider the article declares,
# moved on its own from the article's start values.
SWEEP = [
    ("base_color_tint", [("tint blue", (0.5, 0.75, 1.0))]),
    ("roughness_bias", [("roughness -0.5", -0.5), ("roughness +0.5", 0.5)]),
    ("overlay1_density", [("wear 1 at 0", 0.0), ("wear 1 at 0.5", 0.5), ("wear 1 at 1", 1.0)]),
    ("overlay2_density", [("wear 2 at 0", 0.0), ("wear 2 at 0.5", 0.5), ("wear 2 at 1", 1.0)]),
    ("overlay3_density", [("wear 3 at 0", 0.0), ("wear 3 at 0.5", 0.5), ("wear 3 at 1", 1.0)]),
    # the mask only GATES wear, so its rows turn every declared wear layer up to 1 (on an
    # article whose wear starts at 0, a bare mask row moves nothing: Oak, 5.2)
    ("maskset_blend", [("mask blend 0, wear at 1", 0.0), ("mask blend 1, wear at 1", 1.0)]),
    # a deposit's colour (Phase10): its row sets that slot's wear to 1 as well, or a colour on
    # dust at its start (0 on Oak) would move nothing
    ("overlay1_color", [("wear 1 at 1, soot", (0.04, 0.035, 0.03))]),
    ("overlay2_color", [("wear 2 at 1, soot", (0.04, 0.035, 0.03))]),
    ("overlay3_color", [("wear 3 at 1, soot", (0.04, 0.035, 0.03))]),
    # the colour seen through see-through matter (Phase12): Glass_Green's own, a bottle green
    # ... and a pale one on SOLID matter only (a third element names the masters a row is for):
    # a solid absorbs with depth, and the rig's 0.30 m cube is 15 of Diamond's 2 cm depths
    # across, where a bottle green leaves no light at all (Blender draws it black, correctly;
    # Phase12 12.3). The pale green leaves about (0.21, 0.74, 0.21) through the cube.
    ("transmission_color", [("see-through green", (0.35, 0.70, 0.30)),
                            ("see-through pale green", (0.90, 0.98, 0.90), {"TranslucentThick"})]),
    # a light's colour and brightness (Phase12 12.4), judged on the dim view. The warm colour is
    # LED_WarmWhite's own (a 3000 K blackbody); the library's lights all author a brightness of
    # 12. The dim view (-4 stops) shows 16 as display white, so the brighter row is 15, a
    # quarter up: at double (24) every tool clips to the same white and the row measures only
    # how far each tool's default was from white (seen at 12.4: 5.4 / 5.6 / 12.0, "uneven")
    ("emission_color", [("emission warm", (1.0, 0.456, 0.147))]),
    ("emission_luminance", [("brightness half", 6.0), ("brightness up a quarter", 15.0)]),
    ("uv_scale", [("UV scale 0.5", (0.5, 0.5)), ("UV scale 2", (2.0, 2.0))]),
    ("uv_rotation", [("UV rotation 90", 90.0)]),
]


def settings_for(art: jobmod.Article, sweep: bool) -> list[dict]:
    s = [{"id": "defaults", "label": "defaults", "set": {}}]
    if not sweep:
        return s
    for port, rows in SWEEP:
        if port not in art.ports:
            continue
        for label, value, *only in rows:
            if only and art.master not in only[0]:
                continue
            # a minus sign before a number reads "m" ("roughness -0.5" -> roughness_m05); a hyphen
            # inside a word is dropped ("see-through" was "seemthrough" until Phase12's close)
            sid = (re.sub(r"-(?=\d)", "m", label).replace("-", "").replace(",", "")
                   .replace(" ", "_").replace("+", "p").replace(".", ""))
            setting = {port: list(value) if isinstance(value, tuple) else value}
            if port.startswith("overlay") and port.endswith("_color"):
                setting[port.replace("_color", "_density")] = 1.0
            if port == "maskset_blend":
                setting.update({p: 1.0 for p in art.ports
                                if p.startswith("overlay") and p.endswith("_density")})
            s.append({"id": sid, "label": label, "port": port, "set": setting})
    return s


def run_blender(job_path: Path) -> None:
    exe = os.environ.get("MATTER_BLENDER") or shutil.which("blender")
    if not exe:
        raise SystemExit("Blender not found (set MATTER_BLENDER or put blender on PATH)")
    log = job_path.parent / "blender.log"
    with log.open("w", encoding="utf-8") as fh:
        rc = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1",
                             "--python", str(BLENDER_DRIVER), "--", str(job_path)],
                            stdout=fh, stderr=subprocess.STDOUT).returncode
    if rc != 0:
        raise SystemExit(f"Blender driver failed (exit {rc}); see {log}")


def run_unreal(job_path: Path) -> str | None:
    """Render the Unreal column (Phase06). Returns why it was skipped, or None when it ran.

    Skipped, with the reason on the sheet, when this machine has no Unreal runtime or the
    article needs a master part Unreal does not carry yet; a runtime that fails is an error.
    """
    if unreal_driver.find_runtime() is None:
        return "no Unreal runtime on this machine"
    try:
        unreal_driver.run(job_path)
    except unreal_driver.Unsupported as e:
        return str(e)
    return None


def keep_awake() -> None:
    """Hold off idle sleep until this process exits (macOS ``caffeinate``; elsewhere nothing).

    A Mac on battery idle-sleeps with the rig mid-job and renders only in its short maintenance
    wakes: a sweep of about two minutes took 26 (Cardboard_Kraft, 2026-10-09, Blender's pictures
    in bursts at each wake in the power log)."""
    if sys.platform == "darwin" and shutil.which("caffeinate"):
        subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])


def render_all(renders: dict, serial: bool, took: dict) -> dict:
    """Run each tool's render; all at once unless ``serial``. Returns each one's result and
    records each one's seconds (and ``all``, the wall clock) in ``took``.

    The tools do not read each other's pictures: each reads the job and writes its own folder
    (Blender the rig's mask as well), and scoring waits for all of them. Storm and Unreal draw on the GPU while
    Blender, here, renders on the CPU, so at once costs about the slowest tool alone."""
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415

    def timed(tool):
        t = time.time()
        try:
            return renders[tool]()
        finally:
            took[tool] = time.time() - t

    t0 = time.time()
    with ThreadPoolExecutor(1 if serial else len(renders)) as pool:     # one: in this order
        futures = {tool: pool.submit(timed, tool) for tool in renders}
    results = {tool: f.result() for tool, f in futures.items()}   # re-raises a tool's failure
    took["all"] = time.time() - t0
    return results


def _font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _wrap(text: str, width: int) -> str:
    import textwrap
    return "\n".join(textwrap.wrap(text, width))


def _placeholder(d, x: int, y: int, cell: int, text: str, font) -> None:
    d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(40, 40, 40))
    d.multiline_text((x + 20, y + cell // 2 - 30), text, fill=(150, 150, 150), font=font)


def build_sheet(job: dict, scores: dict, heat: dict, cell: int, unreal_skip: str | None = None,
                ref: str = "blender") -> Path:
    out = Path(job["out_dir"])
    cols = ["USDLiveView (Storm)", "Blender (Cycles)", "Unreal", "Where they differ"]
    label_w, head_h, line_h, row_gap = 190, 72, 30, 30
    rows, views = job["settings"], list(job["views"])
    block = len(views) * (cell + line_h) + row_gap          # one setting: every view, stacked
    W = label_w + cell * len(cols)
    H = head_h + len(rows) * block
    sheet = Image.new("RGB", (W, H), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    f, fs = _font(18), _font(15)
    d.text((10, 10), f"{job['article']['name']}   ·   master {job['article']['master']}   ·   "
           f"verdict: each slider moves every tool alike   ·   dE2000 between tools is a diagnostic "
           f"(flag {BAR:g})", fill=(235, 235, 235), font=f)
    for i, c in enumerate(cols):
        d.text((label_w + i * cell + 10, 42), c, fill=(200, 200, 200), font=f)
    for r, s in enumerate(rows):
        y0 = head_h + r * block
        d.text((10, y0 + 10), s["label"], fill=(235, 235, 235), font=f)
        for k, v in enumerate(views):
            y = y0 + k * (cell + line_h)
            sfx = job["views"][v]["suffix"]
            d.text((10, y + 40), f"({job['views'][v].get('label') or VIEW_LABELS.get(v, v)})",
                   fill=(150, 150, 150), font=fs)
            for i, tool in enumerate(("storm", "blender", "unreal")):
                png = out / tool / f"{s['id']}{sfx}.png"
                if png.is_file() and not (tool == "unreal" and unreal_skip):
                    sheet.paste(Image.open(png).convert("RGB").resize((cell, cell)), (label_w + i * cell, y))
                elif tool == "unreal":
                    _placeholder(d, label_w + i * cell, y, cell,
                                 "Unreal: no picture\n" + _wrap(unreal_skip or "not rendered", 38), fs)
                else:
                    _placeholder(d, label_w + i * cell, y, cell, f"{tool.title()}: not run here", fs)
            sheet.paste(heat[s["id"]][v].resize((cell, cell)), (label_w + 3 * cell, y))
            sc = scores[s["id"]]["views"][v]
            m = sc["subjects"]
            said = verdict(job["article"]["master"], v, m["dE_mean"], md=False)
            mv = sc.get("moved")
            # the colour is the verdict: the Moved agreement on a slider row; on the defaults
            # (nothing moved) the diagnostic, dimmer, since it is not a verdict
            word, ok = moved_verdict(mv, md=False)
            moved = ("   ·   moved " + ", ".join(f"{t.title()} {x:.1f}" for t, x in mv.items())
                     + f": {word.upper()}" if mv else "")
            ue = sc.get("unreal_vs_blender")
            ue = f"   ·   Unreal vs Blender: mean {ue['dE_mean']:.2f}, p95 {ue['dE_p95']:.2f}" if ue else ""
            if not mv:
                ok = m["dE_mean"] < BAR or not graded(job["article"]["master"], v)
            colour = ((120, 230, 120) if ok else (255, 140, 120)) if mv else \
                     ((150, 200, 150) if ok else (230, 170, 140))
            d.text((label_w + 10, y + cell + 6),
                   f"dE2000 Storm vs {ref.title()} (diagnostic): mean {m['dE_mean']:.2f}, "
                   f"p95 {m['dE_p95']:.2f}, flag {BAR:g}: {said}{ue}{moved}", fill=colour, font=fs)
    p = out / "sheet.png"
    sheet.save(p)
    return p


SCALE_TOLERANCE = 0.03     # found size within 3 % of the expected one


def scale_checks(art: jobmod.Article, job: dict, tools=("storm", "blender")) -> list[dict]:
    """The ruler check: does the base texture render at its recorded size, in each tool?

    Run on the defaults and on each UV-scale row, where the expected size is the slider's
    value (uv_scale divides the coordinate, so 2 renders the texture twice as large). A
    rotated row is skipped (the check correlates the unrotated texture).
    """
    tex = art.textures.get("base_color_tex")
    if tex is None:
        return []
    out = Path(job["out_dir"])
    rows = []
    for s in job["settings"]:
        port = s.get("port")
        if s["id"] == "defaults":
            want = float(art.ports.get("uv_scale", ("", "1, 1"))[1].split(",")[0])
        elif port == "uv_scale":
            want = float(s["set"]["uv_scale"][0])
        else:
            continue
        row = {"setting": s["label"], "expected": want}
        for tool in tools:
            r = compare.texture_scale(out / tool / f"{s['id']}.png", tex, art.meters_per_tile)
            row[tool] = r
        row["ok"] = all(abs(row[t]["size"] / want - 1) <= SCALE_TOLERANCE for t in tools)
        rows.append(row)
    return rows


TOOL_NAMES = {"storm": "USDLiveView's renderer (Storm)", "blender": "Blender (Cycles)", "unreal": "Unreal"}


def write_scorecard(job: dict, scores: dict, checks: dict, tools=("storm", "blender")) -> Path:
    out = Path(job["out_dir"])
    master = job["article"]["master"]
    is_graded = master in GRADED
    ref = tools[1]
    moved_h = " | ".join(f"Moved: {t.title()}" for t in tools)
    lines = [f"# Parity scorecard — {job['article']['name']}", "",
             f"Master **{master}** · **verdict: the Moved agreement** (each slider moves every tool "
             f"the same way, by about the same amount) · ΔE2000 between the tools is a **diagnostic**, "
             f"flagged over {BAR:g} "
             f"({'graded' + (', except the ' + ' and '.join(sorted(ADVISORY_VIEWS[master])) + ' view (advisory)' if master in ADVISORY_VIEWS else '') if is_graded else 'advisory: judged recognisable by eye'}) · "
             f"{job['width']} px · Cycles {job['samples']} samples · "
             f"written {time.strftime('%Y-%m-%d %H:%M')}", "",
             f"ΔE2000 between {TOOL_NAMES['storm']} and {TOOL_NAMES[ref]}, over the "
             "subjects' pixels (sphere, cube, floor)."
             + ("" if "blender" in tools else " *Blender was not run on this machine.*"), "",
             "**Moved** is how far the slider changed each tool's own picture from its defaults "
             f"(mean dE2000 on the subjects). **Verdict:** *moved alike*; **ONE-SIDED** (a tool moved "
             f"under {MOVED_ONE_SIDED:g} of the most-moved one); **UNEVEN** (under {MOVED_UNEVEN:g}); "
             f"*no change in any tool* (all under {MOVED_FLOOR:g}). The defaults row moves nothing: "
             "its ΔE is the diagnostic only.", "",
             f"| Setting | Between tools: mean | p95 | Sphere | Cube | Floor | SSIM | ΔE diagnostic | {moved_h} | Verdict (Moved) |",
             "|---|---|---|---|---|---|---|---|" + "---|" * len(tools) + "---|"]
    none = " | ".join("—" for _ in tools)
    for s in job["settings"]:
        sc = scores[s["id"]]
        m = sc["subjects"]
        mv = sc.get("moved")
        ms = " | ".join(f"{mv[t]:.2f}" for t in tools) if mv else none
        lines.append(f"| {s['label']} | {m['dE_mean']:.2f} | {m['dE_p95']:.2f} | "
                     f"{sc['sphere']['dE_mean']:.2f} | {sc['cube']['dE_mean']:.2f} | "
                     f"{sc['floor']['dE_mean']:.2f} | {m['ssim']:.3f} | {verdict(master, 'wide', m['dE_mean'])} | "
                     f"{ms} | {moved_verdict(mv)[0]} |")
    for view in [v for v in job["views"] if v != "wide"]:
        lines += ["", f"## The {VIEW_LABELS.get(view, view)} view", "", VIEW_NOTES.get(view, ""), "",
                  f"| Setting | Between tools: mean | p95 | SSIM | ΔE diagnostic | {moved_h} | Verdict (Moved) |",
                  "|---|---|---|---|---|" + "---|" * len(tools) + "---|"]
        for s in job["settings"]:
            sc = scores[s["id"]]["views"][view]
            m = sc["subjects"]
            mv = sc.get("moved")
            ms = " | ".join(f"{mv[t]:.2f}" for t in tools) if mv else none
            lines.append(f"| {s['label']} | {m['dE_mean']:.2f} | {m['dE_p95']:.2f} | "
                         f"{m['ssim']:.3f} | {verdict(master, view, m['dE_mean'])} | {ms} | {moved_verdict(mv)[0]} |")
    worst = {}
    for s in job["settings"]:
        if s.get("port"):
            for view, sc in scores[s["id"]]["views"].items():
                d = sc["subjects"]["dE_mean"]
                if d > worst.get(s["port"], (0, "", ""))[0]:
                    worst[s["port"]] = (d, s["label"], view)
    if worst:
        lines += ["", "**Per slider, the worst difference between the tools (either view; the diagnostic):**", ""]
        lines += [f"- `{p}`: {d:.2f} at *{lab}*, {view} view "
                  f"({'under' if d < BAR else 'OVER'} the flag)"
                  for p, (d, lab, view) in worst.items()]
    mpt = job["article"]["meters_per_tile"]
    lines += ["", f"## Scale (the ruler check) — recorded size {mpt:g} m per tile", ""]
    if checks["scale"]:
        lines += ["The floor is sampled straight down and matched against the article's base "
                  "texture laid at k x its recorded size. **Size found** is the best k "
                  "(1.00 = exactly the recorded size); *match* is the correlation there.", "",
                  "| Setting | Expected | " + " | ".join(f"{t.title()}: size found (match)" for t in tools) + " | |",
                  "|---|---|" + "---|" * len(tools) + "---|"]
        for r in checks["scale"]:
            lines.append(f"| {r['setting']} | {r['expected']:.2f} | "
                         + " | ".join(f"{r[t]['size']:.2f} ({r[t]['ncc']:.2f})" for t in tools)
                         + f" | {'ok' if r['ok'] else '**OFF**'} |")
    else:
        lines.append("No base texture: nothing to measure.")
    lines += ["", "## Seams (Phase04's measure, on each texture the article uses)", "",
              "| Texture node | Across the wrap edge | Between interior neighbours | |", "|---|---|---|---|"]
    for n, s in checks["seams"].items():
        lines.append(f"| `{n}` | {s['wrap']:.1f} | {s['interior']:.1f} | "
                     f"{'seamless' if s['seamless'] else '**SEAM**'} |")
    if not checks["seams"]:
        lines.append("| (no textures) | | | |")
    p = out / "scorecard.md"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "scorecard.json").write_text(json.dumps({"settings": scores, "checks": checks},
                                                   indent=2, default=str) + "\n", encoding="utf-8")
    return p


CHARACTER_SKIN = "Skin_FitzpatrickIII_Clean_Base_s001_v01"
# The character's cast: one article per part (Phase07 7.5). "Body" is the skin, the positional
# argument; every other part is fixed here.
CHARACTER_CAST = {
    "Lips": "Lips_Natural_Clean_Base_s001_v01",
    "Nails": "Nail_Natural_Clean_Base_s001_v01",
    # Phase09 9.2 (RD-P09-3, RD-P09-4): one eye article on all three parts, each supplying the
    # eye's picture from the fit set; the cornea is unbound and hidden, as in Studio
    # (Cornea_Clear, Iris_Brown, Sclera_Natural and Pupil_Dark are kept)
    "Pupil": "Eye_Natural_Clean_Base_s001_v01",
    "Iris": "Eye_Natural_Clean_Base_s001_v01",
    "Sclera": "Eye_Natural_Clean_Base_s001_v01",
    "Teeth": "Enamel_Natural_Clean_Base_s001_v01",
    "Gums": "Gum_Natural_Clean_Base_s001_v01",
    "Tongue": "Tongue_Natural_Clean_Base_s001_v01",
    "Shirt": "Cotton_Jersey_Clean_Base_s001_v01",
    # Phase08 8.3: the light fabrics a Creator tints (RD-P08-5), and a rubber sole of its own
    # (Denim_Indigo and Leather_Brown are kept)
    "Trousers": "Denim_LightWash_Clean_Base_s001_v01",
    "Shoes": "Leather_Natural_Clean_Base_s001_v01",
    "Soles": "Rubber_Natural_Clean_Base_s001_v01",
    # one article on all three; each part supplies its own cut-out map (7.6, L2)
    # (Phase08 8.1: the untinted Hair_Natural on the Hair master; Hair_DarkBrown is kept)
    "Hair": "Hair_Natural_Clean_Base_s001_v01",
    "Brows": "Hair_Natural_Clean_Base_s001_v01",
    "Lashes": "Hair_Natural_Clean_Base_s001_v01",
}


def cast_for(skin: str) -> dict:
    """The character's cast for a skin: its tone's lips and nails where they exist.

    Phase08 8.2 (RD-P08-3): a skin, its lips and its nails pair by the shared Variant token
    (``Skin_FitzpatrickIV`` <-> ``Lips_FitzpatrickIV`` <-> ``Nail_FitzpatrickIV``). A skin with
    no such pair keeps the Natural articles.

    Phase24 (RD-P24-3): a FITTED skin with no ``Lips_<Variant>`` wears its lips itself, as the
    scanned bar does and as the platform's character puts the lips in the body: the lip colour is
    the skin's map and the lip gloss its roughness map. (Every skin before Phase24 has its lips.)
    """
    cast = dict(CHARACTER_CAST)
    variant = skin.split("_")[1] if skin.count("_") >= 5 else None
    for part, family in (("Lips", "Lips"), ("Nails", "Nail")):
        stem = f"{family}_{variant}_Clean_Base_s001_v01"
        if variant and any(jobmod.MATERIALS.rglob(f"{stem}.mtlx")):
            cast[part] = stem
        elif part == "Lips" and variant:
            found = next(jobmod.MATERIALS.rglob(f"{skin}.mtlx"), None)
            if found is not None and jobmod.Article.read(found).fits:
                cast[part] = skin
    return cast


def character_cast(art: jobmod.Article) -> dict:
    """The character's cast (part -> article) for the article ``rig.py --character`` is given."""
    if art.fits and art.part == "skin":
        # Phase21 (RD-P21-1): a fitted SKIN is cast as a skin is, with its tone's lips and
        # nails (cast_for), not on every part of the body mesh (the lips and nails are their own)
        return {"Body": art} | {p: jobmod.Article.read(jobmod.find_article(a))
                                for p, a in cast_for(art.name).items()}
    if art.fits:
        # Phase18 (RD-P18-2): a fitted article goes on its part mesh's parts (the cornea is
        # hidden in every view); the skin and the rest of the cast are the rig's own
        skin = jobmod.Article.read(jobmod.find_article(CHARACTER_SKIN))
        cast = {"Body": skin} | {p: jobmod.Article.read(jobmod.find_article(a))
                                 for p, a in cast_for(skin.name).items()}
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "converters"))
        import groups  # noqa: PLC0415
        parts = [p for p in groups.PART_MESHES[art.fits]["rig_parts"]
                 if f"/World/Character/{p}" not in jobmod.CHARACTER_HIDE_ALWAYS]
        return cast | {p: art for p in parts}
    return {"Body": art} | {p: jobmod.Article.read(jobmod.find_article(a))
                            for p, a in cast_for(art.name).items()}


def scale_view_cast(cast: dict) -> tuple[dict, dict, list[str]]:
    """Phase19 19.3 (D-7): each part's article swapped for the scale grid nearest its size.

    The rule is D-4's (LCDSchema §Scale view), read from the add-on's pure module, the one copy
    the Blender scale view uses too. Binding the grid is all the swap needs here: the setting
    scene divides a part's st by the BOUND article's tile (the grid's), so no ``uv_scale``
    correction is written, and an atlas part keeps its source st (``build_character.atlas_parts``),
    so its grid draws one tile per atlas unit and an ``sUKN`` article the hatch (F-P19-5).
    Returns (part -> grid article, part -> the article it stands for, the off-option articles).
    """
    sys.path.insert(0, str(jobmod.REPO / "blender" / "addons" / "imrsv_lcd_export"))
    import scale_view_rules as R  # noqa: PLC0415 (pure: no bpy)
    grids, stands_for, off = {}, {}, []
    for part, art in cast.items():
        tag = R.tag_of(art.name)
        # Article.read draws a 0.0 as 1.0 (F-P19-3); the tag says when there is no size
        g = R.grid_for(art.meters_per_tile, tag)
        grids[part] = jobmod.Article.read(jobmod.find_article(R.grid_article(g)))
        stands_for[part] = art.name
        if R.off_scale(art.meters_per_tile, tag) and art.name not in off:
            off.append(art.name)
    return grids, stands_for, off


def region_colours(job: dict) -> dict | None:
    """A character job's regions: part name -> mask colour (None for the test scene)."""
    mc = job.get("mask_colours")
    return {p.rsplit("/", 1)[1]: c for p, c in mc.items()} if mc else None


def write_character_scorecard(job: dict, scores: dict, ref: str = "blender") -> Path:
    out = Path(job["out_dir"])
    sc = scores["defaults"]["views"]
    parts = {b["subject"].rsplit("/", 1)[1]: b["article"] for b in job["bindings"]}
    sv = job.get("scale_view")
    title = "the character in scale view" if sv else \
        f"the character ({', '.join(f'{p}: {a['name']}' for p, a in parts.items())})"
    lines = [f"# Parity scorecard — {title}", ""]
    if sv:
        lines += ["Each part wears the scale grid nearest its own article's size (Phase19 D-4, "
                  "LCDSchema §Scale view). A part on its mesh's atlas draws one grid tile per "
                  "atlas unit; an article with no size draws the hatch.", "",
                  "| Part | Its article | The grid it wears |", "|---|---|---|"]
        lines += [f"| {p} | {sv['stands_for'][p]} | {a['name']} |" for p, a in parts.items()]
        if sv["off_scale"]:
            lines += ["", "Off their scale option (RD-P19-2), swapped at their real size: "
                      + ", ".join(sv["off_scale"]) + "."]
        lines.append("")
    lines += [f"{job['width']} px · Cycles {job['samples']} samples · "
             f"written {time.strftime('%Y-%m-%d %H:%M')}", "",
             f"ΔE2000 between {TOOL_NAMES['storm']} and {TOOL_NAMES[ref]}, per bound part, "
             "per view: a diagnostic (the character renders the defaults only, so there is no slider "
             "to hold to the Moved verdict; sliders are swept on the test scene). Unbound parts are "
             "the scene's grey and are not scored.", "",
             "| Part | Article (master) | " + " | ".join(
                 job["views"][v].get("label", v) for v in job["views"]) + " |",
             "|---|---|" + "---|" * len(job["views"])]
    for p, a in parts.items():
        cells = []
        for v in job["views"]:
            r = sc[v].get(p)
            cells.append(f"{r['dE_mean']:.2f} (p95 {r['dE_p95']:.2f})" if r else "not in view")
        lines.append(f"| {p} | {a['name']} ({a['master']}) | " + " | ".join(cells) + " |")
    card = out / "scorecard.md"
    card.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "scorecard.json").write_text(json.dumps({"settings": scores}, indent=2, default=str) + "\n",
                                        encoding="utf-8")
    return card


def makeup_cast(cast: dict, composition: str | None, lips_skin: bool, out: Path) -> dict:
    """Phase26 26.1: ``--lips-skin`` casts the skin on the lips (the platform's new base character
    has its lips in the body, R-PSM-3; F-PSM-5); ``--makeup`` merges a composition with the reference
    merge (``tools/converters/fit/merge_makeup.py``) into ``<out>/makeup/`` and binds its two pictures
    on every part whose article declares the makeup inputs (``job.MAKEUP``)."""
    if lips_skin:
        cast = cast | {"Lips": cast["Body"]}
    if composition:
        if not any("makeup_color_map" in a.ports for a in cast.values()):
            raise SystemExit("--makeup: no article in the cast declares the makeup inputs (a finished skin does)")
        sys.path.insert(0, str(jobmod.REPO / "tools" / "converters" / "fit"))
        import merge_makeup  # noqa: PLC0415 (heavy: rasterises the body)
        pc, pf = merge_makeup.run(Path(composition), out / "makeup")
        jobmod.MAKEUP.update({"makeup_color_map": pc, "makeup_finish_map": pf})
        jobmod.MAKEUP_LIST = Path(composition)
        print(f"makeup    {composition} -> {pc.parent}")
    return cast


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render one material side by side in Storm and Blender.")
    ap.add_argument("article", nargs="?",
                    help=f"the article (with --character: the skin; default {CHARACTER_SKIN})")
    ap.add_argument("--character", action="store_true",
                    help="the MakeHuman body instead of the test scene: whole body, face, hand")
    ap.add_argument("--scale-view", action="store_true",
                    help="with --character: each part wears the scale grid nearest its article's "
                         "size (Phase19 D-7), into <out>__scale_view")
    ap.add_argument("--makeup", metavar="COMPOSITION",
                    help="with --character (Phase26): a makeup composition (a piece list, JSON), merged by the "
                         "reference merge and worn on the skin, e.g. tools/parity/makeup/red_lips_hand_tattoo.json")
    ap.add_argument("--lips-skin", action="store_true",
                    help="with --character (Phase26): the lips wear the skin, as the platform's base character's do")
    ap.add_argument("--sweep", action="store_true", help="every declared slider through its range")
    ap.add_argument("--width", type=int, default=512)
    ap.add_argument("--samples", type=int, default=128)
    ap.add_argument("--cell", type=int, default=400, help="picture size on the sheet")
    ap.add_argument("--out", default=None, help=f"default: {OUT_ROOT}/<article>")
    ap.add_argument("--score-only", action="store_true",
                    help="re-score the pictures already rendered (no Storm, no Blender)")
    ap.add_argument("--serial", action="store_true",
                    help="render the tools one after another (default: all at once)")
    ap.add_argument("--tools", default=",".join(TOOLS),
                    help="the columns to render, Storm always among them (default: all three). "
                         "Without Blender, Storm is compared with Unreal, on Unreal's own mask")
    ap.add_argument("--no-blender", action="store_true",
                    help="the same as leaving blender out of --tools (a machine whose Blender cannot "
                         "render parity)")
    args = ap.parse_args(argv)
    want = [t.strip() for t in args.tools.split(",") if t.strip() and not (args.no_blender and t.strip() == "blender")]
    if set(want) - set(TOOLS) or "storm" not in want:
        ap.error(f"--tools takes storm plus any of blender, unreal (got {args.tools!r})")

    if args.character:
        if args.sweep:
            raise SystemExit("--sweep runs on the test scene; the character renders the defaults")
        art = jobmod.Article.read(jobmod.find_article(args.article or CHARACTER_SKIN))
        out = Path(args.out) if args.out else OUT_ROOT / f"Character__{art.name}"
        cast = character_cast(art)
        if args.makeup or args.lips_skin:
            if not args.out:
                out = out.with_name(out.name + "__makeup" * bool(args.makeup) + "__lipsskin" * args.lips_skin)
            cast = makeup_cast(cast, args.makeup, args.lips_skin, out.resolve())
        scale_view = None
        if args.scale_view:
            cast, stands_for, off = scale_view_cast(cast)
            scale_view = {"stands_for": stands_for, "off_scale": off}
            if not args.out:
                out = out.with_name(out.name + "__scale_view")
        job_path = jobmod.write_character_job(cast, out, args.width, args.samples, scale_view)
    else:
        if args.scale_view:
            ap.error("--scale-view goes with --character (the test scene is right by construction)")
        if not args.article:
            ap.error("an article is required (or --character)")
        art = jobmod.Article.read(jobmod.find_article(args.article))
        out = Path(args.out) if args.out else OUT_ROOT / art.name
        job_path = jobmod.write_job(art, settings_for(art, args.sweep), out, args.width, args.samples)
    job = json.loads(job_path.read_text(encoding="utf-8"))
    colours = region_colours(job)

    took = {}
    if not args.score_only:
        keep_awake()
        renders = {"storm": lambda: storm.run(job_path),
                   "blender": lambda: run_blender(job_path),
                   "unreal": lambda: run_unreal(job_path)}
        results = render_all({t: renders[t] for t in want}, args.serial, took)
    if "unreal" not in want:
        unreal_skip = "not asked for (--tools)"
    elif not args.score_only:
        unreal_skip = results["unreal"]
        if unreal_skip:
            print(f"unreal: skipped — {unreal_skip}")
    else:
        unreal_skip = None if (out / "unreal" / "defaults.png").is_file() else "not rendered"
    blender_on = "blender" in want and (out / "blender" / "defaults.png").is_file()
    tools = ("storm",) + (("blender",) if blender_on else ()) + (("unreal",) if unreal_skip is None else ())
    if len(tools) < 2:
        raise SystemExit(f"nothing to compare Storm with (Blender skipped; Unreal: {unreal_skip})")
    ref = tools[1]       # Storm is compared with Blender, or with Unreal where Blender is not run

    scores, heat = {}, {}
    views = job["views"]
    for s in job["settings"]:
        per_view, heat[s["id"]] = {}, {}
        for v, spec in views.items():
            sfx = spec["suffix"]
            mask = out / f"mask{sfx}.png"          # Blender's; else Unreal's own (drivers/unreal.py)
            if not mask.is_file():
                mask = out / "unreal" / f"mask{sfx}.png"
            sc, dE = compare.compare(out / "storm" / f"{s['id']}{sfx}.png",
                                     out / ref / f"{s['id']}{sfx}.png", mask, colours)
            if s["id"] != "defaults":
                sc["moved"] = {t: compare.moved(out / t / f"{s['id']}{sfx}.png",
                                                out / t / f"defaults{sfx}.png", mask, colours)
                               for t in tools}
            if "unreal" in tools and "blender" in tools:
                sc["unreal_vs_blender"] = compare.compare(out / "unreal" / f"{s['id']}{sfx}.png",
                                                          out / "blender" / f"{s['id']}{sfx}.png",
                                                          mask, colours)[0]["subjects"]
            per_view[v] = sc
            heat[s["id"]][v] = compare.heatmap(dE, BAR, compare.masks(mask, colours)["subjects"])
        scores[s["id"]] = per_view["wide"] | {"views": per_view}
    sheet = build_sheet(job, scores, heat, args.cell, unreal_skip, ref)
    if args.character:
        card = write_character_scorecard(job, scores, ref)
    else:
        checks = {"scale": scale_checks(art, job, tools),
                  "seams": {n: compare.seam(p) for n, p in art.textures.items()}}
        card = write_scorecard(job, scores, checks, tools)
    if took:
        print(" · ".join(f"{t} {took[t]:.1f}s" for t in TOOLS if t in took)
              + f" · all {took['all']:.1f}s ({'one after another' if args.serial else 'at once'})")
    print(f"sheet     {sheet}")
    print(f"scorecard {card}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
