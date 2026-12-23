# WP-10b scratch: a labelled grid of pictures. usage: python3 -B montage.py <out.png> <cols> <label|path> ...
import sys
from PIL import Image, ImageDraw
out, cols = sys.argv[1], int(sys.argv[2])
items = [a.split('|', 1) for a in sys.argv[3:]]
ims = [(lab, Image.open(p).convert('RGB')) for lab, p in items]
w = max(im.width for _, im in ims); h = max(im.height for _, im in ims)
rows = (len(ims) + cols - 1) // cols
M = Image.new('RGB', (cols * w + (cols - 1) * 4, rows * h + (rows - 1) * 4), (24, 24, 24))
d = ImageDraw.Draw(M)
for i, (lab, im) in enumerate(ims):
    x, y = (i % cols) * (w + 4), (i // cols) * (h + 4)
    M.paste(im, (x, y))
    tw = 7 * len(lab) + 10
    d.rectangle((x, y + h - 20, x + tw, y + h), fill=(0, 0, 0))
    d.text((x + 5, y + h - 16), lab, fill=(255, 220, 120))
M.save(out)
print(out, M.size)
