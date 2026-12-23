"""sheet.py out.jpg cols cellw img1 [img2 ...] | --pair dirA dirB name1,name2,...: contact sheets with labels."""
import sys, os
from PIL import Image, ImageDraw
def cell(p, w):
    im = Image.open(p).convert("RGB"); h = round(im.height * w / im.width); return im.resize((w, h), Image.LANCZOS)
def sheet(out, cols, w, items, q=88):
    ims = [(n, cell(p, w)) for n, p in items if os.path.exists(p)]
    if not ims: print("nothing"); return
    h = max(i.height for _, i in ims) + 14; rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (cols * (w + 4), rows * h), (24, 24, 24)); d = ImageDraw.Draw(S)
    for k, (n, i) in enumerate(ims):
        x, y = (k % cols) * (w + 4), (k // cols) * h; S.paste(i, (x, y + 13)); d.text((x + 3, y + 1), n, fill=(230, 230, 230))
    S.save(out, quality=q); print(out, S.size)
a = sys.argv[1:]
if a[0] == "--pair":
    A, B, names, out, w = a[1], a[2], a[3].split(","), a[4], int(a[5]) if len(a) > 5 else 760
    it = []
    for n in names: it += [("BEFORE " + n, os.path.join(A, n + ".png")), ("AFTER " + n, os.path.join(B, n + ".png"))]
    sheet(out, 2, w, it)
else:
    sheet(a[0], int(a[1]), int(a[2]), [(os.path.basename(p)[:-4], p) for p in a[3:]])
