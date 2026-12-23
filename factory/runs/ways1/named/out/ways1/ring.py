import sys, pickle, math
sys.path.insert(0,'.')
from sentient.world import blocks as B
VE=B.HOLLOW_VEIN
p=pickle.load(open(sys.argv[1],'rb')); g=p['grid']
for F in (-25,-36):
  hs={}
  for x in range(-2,62):
    for z in range(-2,62):
      if g.get(x,F,z)!=0 and g.get(x,F+1,z)!=0: continue
      y=F
      while g.get(x,y+1,z) in (0,VE): y+=1
      # distance range of the cell to axis
      dx0=max(0,x-30,30-(x+1)); dz0=max(0,z-30,30-(z+1)); dx1=max(abs(x-30),abs(x+1-30)); dz1=max(abs(z-30),abs(z+1-30))
      hs[(x,z)]=(y-F+1, math.hypot(dx0,dz0), math.hypot(dx1,dz1))
  solid=[]
  for r10 in range(265,300,1):
    r=r10/10
    lo,hi=r-.55,r+.55
    m=99;n=0;ns=0
    for x in range(-2,62):
      for z in range(-2,62):
        dx0=max(0,x-30,30-(x+1)); dz0=max(0,z-30,30-(z+1)); dx1=max(abs(x-30),abs(x+1-30)); dz1=max(abs(z-30),abs(z+1-30))
        a,b=math.hypot(dx0,dz0),math.hypot(dx1,dz1)
        if b<=lo or a>=hi: continue
        h=hs.get((x,z)); h=h[0] if h else 0
        if h<m: m=h;n=0
        if h==m: n+=1
        if h<6: ns+=1
    print(F,r,'min ceiling',m,'cells',n,'under6',ns)
