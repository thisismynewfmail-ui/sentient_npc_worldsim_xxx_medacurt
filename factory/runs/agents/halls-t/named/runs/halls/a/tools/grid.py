# grid.py <out.jpg> <columns> <width of one> file.png ...   a contact sheet with names
import sys, os
from PIL import Image, ImageDraw
out, n, w, fs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = []
for f in fs:
    i = Image.open(f).convert('RGB'); i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), os.path.splitext(f)[0], fill=(255, 255, 255)); ims.append(i)
rows = [ims[k:k + n] for k in range(0, len(ims), n)]
s = Image.new('RGB', (n * w + (n - 1) * 6, sum(max(i.height for i in r) + 6 for r in rows)), (40, 40, 40)); y = 0
for r in rows:
    for k, i in enumerate(r): s.paste(i, (k * (w + 6), y))
    y += max(i.height for i in r) + 6
s.save(out, quality=88); print(out, s.size)
