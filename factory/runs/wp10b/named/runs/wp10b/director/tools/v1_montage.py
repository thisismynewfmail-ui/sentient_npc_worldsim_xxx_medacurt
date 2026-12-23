# WP-10b scratch: a before/after montage of the v1 kinds' gallery sheets (3 x 3 cells of 512 x 384 each)
# usage: python3 -B v1_montage.py <before_dir> <after_dir> <out.png> <cell index list e.g. 1,7> [kinds...]
import sys
from PIL import Image, ImageDraw
bd, ad, out, cells = sys.argv[1], sys.argv[2], sys.argv[3], [int(c) for c in sys.argv[4].split(',')]
kinds = sys.argv[5:]
CW, CH, SC = 512, 384, 0.5
w, h = int(CW * SC), int(CH * SC)
rows = []
for k in kinds:
    row = []
    for d in (bd, ad):
        im = Image.open('%s/%s.png' % (d, k)).convert('RGB')
        for c in cells:
            x, y = (c % 3) * CW, (c // 3) * CH
            row.append(im.crop((x, y, x + CW, y + CH)).resize((w, h), Image.LANCZOS))
    rows.append((k, row))
ncol = len(cells) * 2
M = Image.new('RGB', (ncol * w + (ncol - 1) * 2 + 2, len(rows) * (h + 2)), (20, 20, 20))
dr = ImageDraw.Draw(M)
for r, (k, row) in enumerate(rows):
    for c, im in enumerate(row):
        x = c * (w + 2) + (2 if c >= len(cells) else 0)
        M.paste(im, (x, r * (h + 2)))
    dr.rectangle((0, r * (h + 2) + h - 14, 130, r * (h + 2) + h), fill=(0, 0, 0))
    dr.text((3, r * (h + 2) + h - 13), '%s  WP-10 | WP-10b' % k, fill=(160, 255, 200))
M.save(out)
print(out, M.size)
