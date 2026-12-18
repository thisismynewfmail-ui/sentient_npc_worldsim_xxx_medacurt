"""pixdiff - compare two devices-gallery output folders cell by cell (WP-07's acceptance: the coordinator's pixel diff
until WP-27's --compare exists).

    PYTHONDONTWRITEBYTECODE=1 python3 -B pixdiff.py <dir A> <dir B> [--tol 2] [--json out.json]

Every PNG present in both folders is cut into its cells (a kind's sheet: 512 x 384 cells, 3 columns, as
tools/hollow_devices_gallery.mjs lays them out; belts.png: 2 columns; panel_*.png: one cell, the whole page) and each
cell is compared channel by channel (R, G, B, A). A cell passes when no channel of any pixel differs by more than
--tol. Prints one line a cell that fails (and a summary per sheet); exit 0 when every cell passes, 1 otherwise.
Reads only; writes only the --json file if asked (outside the repository).
"""
import json
import os
import sys

import numpy as np
from PIL import Image

W, H = 512, 384


def cells_of(name, img):
    h, w = img.shape[:2]
    if name.startswith("panel_"):
        return [("page", img)]
    out = []
    for r in range(h // H):
        for c in range(w // W):
            out.append(("r%dc%d" % (r, c), img[r * H:(r + 1) * H, c * W:(c + 1) * W]))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    tol = 2
    js = None
    for i, a in enumerate(sys.argv):
        if a == "--tol":
            tol = int(sys.argv[i + 1])
        if a == "--json":
            js = sys.argv[i + 1]
    a_dir, b_dir = args[0], args[1]
    names = sorted(set(f for f in os.listdir(a_dir) if f.endswith(".png")) & set(f for f in os.listdir(b_dir) if f.endswith(".png")))
    only_a = sorted(set(f for f in os.listdir(a_dir) if f.endswith(".png")) - set(names))
    only_b = sorted(set(f for f in os.listdir(b_dir) if f.endswith(".png")) - set(names))
    report = {"tol": tol, "sheets": {}, "only_a": only_a, "only_b": only_b}
    bad_total = 0
    cells_total = 0
    for n in names:
        a = np.asarray(Image.open(os.path.join(a_dir, n)).convert("RGBA")).astype(np.int16)
        b = np.asarray(Image.open(os.path.join(b_dir, n)).convert("RGBA")).astype(np.int16)
        sheet = {"size_a": list(a.shape), "size_b": list(b.shape), "cells": {}}
        if a.shape != b.shape:
            sheet["error"] = "sizes differ"
            print("FAIL %-18s sizes differ %s %s" % (n, a.shape, b.shape))
            bad_total += 1
            report["sheets"][n] = sheet
            continue
        bad = 0
        worst = 0
        for (key, ca), (_, cb) in zip(cells_of(n, a), cells_of(n, b)):
            d = np.abs(ca - cb)
            mx = int(d.max())
            over = int((d.max(axis=2) > tol).sum())
            cell = {"max": mx, "px_over_tol": over, "px": int(d.shape[0] * d.shape[1]), "mean": round(float(d.mean()), 5)}
            sheet["cells"][key] = cell
            cells_total += 1
            worst = max(worst, mx)
            if mx > tol:
                bad += 1
                print("FAIL %-18s %-6s max %3d  pixels over %d: %6d of %d  mean %.4f" % (n, key, mx, tol, over, cell["px"], cell["mean"]))
        bad_total += bad
        sheet["bad_cells"] = bad
        sheet["worst"] = worst
        print("%s %-18s %2d cells, %2d over tol, worst channel difference %d" % ("ok  " if not bad else "FAIL", n, len(sheet["cells"]), bad, worst))
        report["sheets"][n] = sheet
    report["cells"] = cells_total
    report["bad_cells"] = bad_total
    if only_a or only_b:
        print("only in A: %s; only in B: %s" % (only_a, only_b))
    print("%s: %d sheets, %d cells, %d over tolerance %d" % ("CLEAN" if not bad_total else "DIFFERENT", len(names), cells_total, bad_total, tol))
    if js:
        with open(js, "w") as f:
            json.dump(report, f, indent=1)
    return 0 if not bad_total else 1


if __name__ == "__main__":
    sys.exit(main())
