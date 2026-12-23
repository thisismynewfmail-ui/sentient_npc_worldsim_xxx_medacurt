from PIL import Image,ImageDraw
import glob,sys,os
d='/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp27/tour4/shots/'
ps=[p for g in sys.argv[2:] for p in sorted(glob.glob(d+g))]
w,h,c=480,300,4
W=Image.new('RGB',(w*c,h*((len(ps)+c-1)//c)));q=ImageDraw.Draw(W)
for n,p in enumerate(ps):
    i=Image.open(p).convert('RGB');i.thumbnail((w,h));W.paste(i,(n%c*w,n//c*h));q.text((n%c*w+4,n//c*h+h-12),os.path.basename(p),fill='yellow')
W.save(sys.argv[1]);print(len(ps))
