import sys,os,math; sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import hive_gen2 as G2
ends={"vessels":[(3.45,-3.35),(-3.4,-3.35),(-3.4,3.35),(3.4,3.35)]}
st=[]
for k in range(8):
    a=math.pi/4+(k>>1)*math.pi/2; s=1 if k%2 else -1; R=4.75+.15*s; st.append((math.sin(a+s*.07)*R,math.cos(a+s*.07)*R))
br=[(.26,5.3),(1.7,5.1),(-1.3,5.1)]
for doc in ("choir","harvest"):
  for size in ("small","medium","large"):
    try: p=G2.build_hive2(1234,doc,size)
    except Exception as e: print(doc,size,repr(e)[:80]); continue
    d=[x for x in p["devices"] if x["kind"]=="inmost"][0]; g=p["grid"]; hx,hy,hz=d["hub"]; f=d["f"]&3
    dx,dz=((0,-1),(1,0),(0,1),(-1,0))[f]
    # model: +z -> landing = -(dx,dz) ; +x = visitor's right
    ax,az=hx+(dx-dz>0),hz+(dx+dz>0)
    fz=(-dx,-dz)
    fx=(fz[1],-fz[0])
    def cell(x,z,y): return g.get((math.floor(ax+fx[0]*x+fz[0]*z)),hy+y,math.floor(az+fx[1]*x+fz[1]*z))
    print(doc,size,d["hub"],d["f"],d["a"],"up@12",[cell(x,z,12) for x,z in ends["vessels"]],"@11",[cell(x,z,11) for x,z in ends["vessels"]],"stays@1",[cell(x,z,1) for x,z in st],"@0",[cell(x,z,0) for x,z in st],"bracket@1",[cell(x,z,1) for x,z in br],"@0",[cell(x,z,0) for x,z in br])
