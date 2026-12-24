import sys
from PIL import Image
im=Image.open(sys.argv[1]); cw,ch=int(sys.argv[2]),int(sys.argv[3]); cells=[tuple(map(int,a.split(','))) for a in sys.argv[4:]]
o=Image.new('RGB',(2*cw,((len(cells)+1)//2)*ch))
for i,(c,r) in enumerate(cells): o.paste(im.crop((c*cw,r*ch,c*cw+cw,r*ch+ch)),(i%2*cw,i//2*ch))
o.save('/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-arbour/crop.png')
