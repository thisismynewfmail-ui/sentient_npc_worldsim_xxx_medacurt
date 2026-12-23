# sheet.py <out.jpg> <cols> <width of one> <files...> : a contact sheet with names
import sys
from PIL import Image, ImageDraw
out, cols, w, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
ims = []
for f in files:
    im = Image.open(f).convert('RGB'); h = round(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), f.split('/')[-2] + '/' + f.split('/')[-1].rsplit('.', 1)[0], fill=(255, 255, 160)); ims.append(im)
H = max(i.height for i in ims); rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * H))
for k, im in enumerate(ims): S.paste(im, ((k % cols) * w, (k // cols) * H))
S.save(out, quality=90)
