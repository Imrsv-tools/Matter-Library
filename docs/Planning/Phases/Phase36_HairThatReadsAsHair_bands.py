"""SPIKE, Phase36. Measure warmed Studio stills at the long-hair spike's strips.

Run with a view from WINDOWS, then label=png ... in comparison order.
Use unscaled desktop screenshots with the viewport in the right half for
the reframed and matched views. See the phase record for label meanings.
Use label+N=png for a vertical camera shift of N image rows downward.
Output uses encoded RGB levels. Interpret against repeats and inspect the
whole hairstyle. A small drop alone could also mean unlit or missing hair.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

# x, width, half-open search windows with their historical peak rows.
WINDOWS = {
    "single": [(703, 31, [(260, 356, 307), (400, 480, 451), (520, 610, 568), (670, 760, 716)])],
    "wrapped": [(703, 31, [(260, 356, 334), (400, 480, 452), (520, 610, 598), (670, 760, 750)])],
    "bob": [(677, 68, [(610, 686, 647)]), (1160, 68, [(610, 686, 646)])],
    # A new edge below the original cheek window can masquerade as an improvement.
    "bob-wide": [(677, 68, [(540, 780, 647)]), (1160, 68, [(540, 780, 646)])],
    # Reframed desktop views. Each reference row is the first default Natural peak.
    "tie-profile": [(1254, 31, [(415, 712, 583)])],
    "tie-rear": [(1460, 36, [(370, 795, 540)])],
    "wrap-profile": [(1254, 31, [(415, 712, 568)])],
    "wrap-rear": [(1460, 36, [(370, 795, 696)])],
    "bob-front": [(1206, 40, [(550, 746, 734)]), (1610, 40, [(550, 746, 715)])],
    "short-turn": [(1450, 45, [(300, 460, 320)])],
}

# Centre half of a named still in the right-hand 960 × 1080 desktop viewport.
# Horizontal shift only. Use separate groups because the render paths differ.
for style in ("single", "wrapped", "bob-wide"):
    WINDOWS[f"matched-{style}"] = [
        (x + 480, width, windows) for x, width, windows in WINDOWS[style]
    ]


def read(arg):
    label, path = arg.split("=", 1)
    name, _, shift = label.partition("+")
    with Image.open(Path(path)) as im:
        if im.size != (1920, 1080) or im.mode not in ("RGB", "RGBA"):
            raise ValueError((name, im.size, im.mode))
        return name, int(shift or 0), np.asarray(im)[:, :, :3]


def drops(strip):
    """Eight rows above minus eight rows below y, for every interior y."""
    trace = strip.mean(axis=(1, 2))
    sums = np.r_[0, trace.cumsum()]
    return (2 * sums[8:-8] - sums[:-16] - sums[16:]) / 8


def compare(style, frames):
    print(style, "shift  strip-x  mean-absolute-RGB-change-from-first  old-row:drop/peak-row:drop")
    for x, width, windows in WINDOWS[style]:
        top, bottom = windows[0][0] - 8, windows[-1][1] + 8
        reference = None
        for label, shift, img in frames:
            if top + shift < 0 or bottom + shift > len(img):
                raise ValueError("Window outside image")
            strip = img[top + shift:bottom + shift, x:x + width].astype(float)
            if reference is None:
                reference = strip
            delta = np.abs(strip - reference).mean()
            values = drops(strip)
            cells = []
            for lo, hi, old in windows:
                offset = top + 8
                peak = lo + int(values[lo - offset:hi - offset].argmax())
                cells.append(f"{old+shift}:{values[old-offset]:.2f}/{peak+shift}:{values[peak-offset]:.2f}")
            print(f"{label:14s} {shift:3d} {x:4d} {delta:6.2f}", *cells)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("style", choices=WINDOWS)
    parser.add_argument("frames", nargs="+", type=read)
    args = parser.parse_args()
    compare(args.style, args.frames)
