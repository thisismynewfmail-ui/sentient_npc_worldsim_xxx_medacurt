"""sheet.py <dir> <out.jpg> <cols> name,name,... [cell width]: the pictures side by side with their names."""
import os, sys
from PIL import Image, ImageDraw
d, out, cols, names = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(",")
cw = int(sys.argv[5]) if len(sys.argv) > 5 else 960
ims = []
for n in names:
    p = n if os.path.exists(n) else os.path.join(d, n + ".png")
    if os.path.exists(p):
        ims.append((os.path.basename(n), Image.open(p).convert("RGB")))
W, H = ims[0][1].size
ch = round(H * cw / W)
rows = (len(ims) + cols - 1) // cols
s = Image.new("RGB", (cw * cols, ch * rows))
dr = ImageDraw.Draw(s)
for i, (n, im) in enumerate(ims):
    s.paste(im.resize((cw, ch), Image.LANCZOS) if im.size != (cw, ch) else im, ((i % cols) * cw, (i // cols) * ch))
    dr.text(((i % cols) * cw + 6, (i // cols) * ch + 4), n, fill=(230, 240, 230))
s.save(out, quality=90)
print(out, s.size)
