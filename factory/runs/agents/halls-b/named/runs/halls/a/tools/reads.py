"""reads.py <dir with> <dir without> [name,...]: how well something reads that is drawn in the first folder's pictures and not in the second's (racks, belts, lifts: the same views drawn twice).
For every picture: the share of the picture it takes; its own mean luma and that of what is behind it; the mean difference to the eye (CIE Lab, delta E: under 5 hardly seen, 10 seen, 20 seen at first sight);
the share of its pixels over 10; and its edge against what stands beside it (the mean delta E between its rim and the background a few pixels off)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter
a, b = sys.argv[1:3]; names = sys.argv[3].split(",") if len(sys.argv) > 3 else sorted(n[:-4] for n in os.listdir(a) if n.endswith(".png") and os.path.exists(os.path.join(b, n)))
def load(p): return np.asarray(Image.open(p).convert("RGB"), dtype=np.float64) / 255
def lab(c):
    l = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = (l @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])) / np.array([0.9505, 1.0, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def grow(m, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))) > 127
rows = []
print("view            area %  luma own  behind   dE  over 10   rim dE")
for n in names:
    A, B = load(f"{a}/{n}.png"), load(f"{b}/{n}.png"); m = np.abs(A - B).max(-1) > 3.5 / 255
    if m.mean() < 1e-4: print(f"{n:14s}  nothing"); continue
    la, lb = lab(A), lab(B); w = np.array([0.2126, 0.7152, 0.0722]); d = np.sqrt(((la - lb) ** 2).sum(-1))
    # the rim: pixels of it that touch the background, against the mean of the background within 6 pixels
    ring = grow(m, 6) & ~grow(m, 1); inner = m & grow(~m, 1); k = 13
    def box(v, r=6):
        c = np.cumsum(np.cumsum(np.pad(v, ((r + 1, r), (r + 1, r))), 0), 1); q = 2 * r + 1
        return (c[q:, q:] - c[:-q, q:] - c[q:, :-q] + c[:-q, :-q]) / (q * q)
    rw = box(ring.astype(np.float64)) + 1e-9; bg = np.stack([box(la[..., c] * ring) / rw for c in range(3)], -1); ok = inner & (rw > 0.02)
    rim = np.sqrt(((la - bg) ** 2).sum(-1))[ok].mean() if ok.any() else float("nan")
    r = [100 * m.mean(), (A @ w)[m].mean(), (B @ w)[m].mean(), d[m].mean(), 100 * (d[m] > 10).mean(), rim]; rows.append(r)
    print(f"{n:14s}  {r[0]:5.1f}   {r[1]:.3f}    {r[2]:.3f}  {r[3]:5.1f}  {r[4]:5.0f} %   {r[5]:5.1f}")
if rows: r = np.array(rows).mean(0); print(f"{'mean':14s}  {r[0]:5.1f}   {r[1]:.3f}    {r[2]:.3f}  {r[3]:5.1f}  {r[4]:5.0f} %   {r[5]:5.1f}")
