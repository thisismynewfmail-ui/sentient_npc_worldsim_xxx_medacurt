#!/bin/bash
# four.sh <dir> <out.jpg> <png names without .png...>: pictures in two columns of 960
F=/tmp/claude-0/s/700943689241/scratchpad/factory; d=$F/out/halls-b/$1; o=$d/$2; shift 2
python3 -B - "$d" "$o" "$@" <<'P'
import sys
from PIL import Image, ImageDraw
d,o,*n=sys.argv[1:]; w,h=960,540
S=Image.new('RGB',(2*w,h*((len(n)+1)//2)))
for i,k in enumerate(n):
    try: im=Image.open(f'{d}/{k}.png').convert('RGB').resize((w,h),Image.LANCZOS)
    except Exception as e: print('no',k); continue
    ImageDraw.Draw(im).text((10,8),k,fill=(255,255,255)); S.paste(im,((i%2)*w,(i//2)*h))
S.save(o,quality=86); print(o)
P
