# pairs.py <out.jpg> <width of one> <dir before> <dir after> name,name,...   before | after rows
import sys, os
from PIL import Image, ImageDraw
out, w, a, b, names = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5].split(',')
rows = []
for n in names:
    r = []
    for d in (a, b):
        p = os.path.join(d, n + '.png')
        i = Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (960, 540), (30, 30, 30))
        i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), n, fill=(255, 255, 255)); r.append(i)
    rows.append(r)
s = Image.new('RGB', (w * 2 + 8, sum(max(i.height for i in r) + 6 for r in rows)), (40, 40, 40)); y = 0
for r in rows:
    s.paste(r[0], (0, y)); s.paste(r[1], (w + 8, y)); y += max(i.height for i in r) + 6
s.save(out, quality=88); print(out, s.size)
