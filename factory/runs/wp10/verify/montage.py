"""Verifier helper: before (WP-07's split, the materials of v1) | after (fp/wp10, materials v2), per kind, scaled down;
plus the mean absolute difference per kind. Output outside the repository."""
import sys, os
from PIL import Image, ImageChops, ImageStat, ImageDraw
BEFORE = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp07/gallery_after_seeded1"
AFTER = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10-v/gallery_v2"
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10-v/compare"
os.makedirs(OUT, exist_ok=True)
kinds = sys.argv[1].split(",")
rows = []
for k in kinds:
    a, b = Image.open(os.path.join(BEFORE, k + ".png")).convert("RGB"), Image.open(os.path.join(AFTER, k + ".png")).convert("RGB")
    d = ImageStat.Stat(ImageChops.difference(a, b)).mean
    print(k, "mean |diff| per channel", [round(x, 1) for x in d])
    w = 600; h = int(a.size[1] * w / a.size[0])
    row = Image.new("RGB", (2 * w + 6, h), (40, 0, 0))
    row.paste(a.resize((w, h)), (0, 0)); row.paste(b.resize((w, h)), (w + 6, 0))
    ImageDraw.Draw(row).text((w + 12, h - 14), k + " after (materials v2)", fill=(255, 255, 0))
    ImageDraw.Draw(row).text((6, h - 14), k + " before", fill=(255, 255, 0))
    rows.append(row)
H = sum(r.size[1] for r in rows)
m = Image.new("RGB", (rows[0].size[0], H))
y = 0
for r in rows:
    m.paste(r, (0, y)); y += r.size[1]
name = os.path.join(OUT, "cmp_" + "_".join(kinds) + ".png")
m.save(name); print(name)
