#!/bin/bash
# draws and triangles of both lays in the real hall's geometry
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-lung/repair; cd $R
for k in S L; do python3 - $k <<'P'
import json,sys
k=sys.argv[1]; g=json.load(open("shA.json" if k=="S" else "shA_L.json"))["tile"]
json.dump(dict(tile=g,cols=3,shots=[dict(label=k+" running",eye=[2,1.7,10.5 if k=="S" else 14],at=[0,5,0],fov=60,light=0,count=1,n=60),
 dict(label=k+" night",eye=[2,1.7,10.5 if k=="S" else 14],at=[0,5,0],fov=60,light=1,n=300),
 dict(label=k+" night lungs",eye=[3,4.5,6.5],at=[0,6.8,0],fov=60,light=1,n=30)]),open("tot_%s.json"%k,"w"))
P
bash shoot.sh tot_$k.json tot_$k | cut -c1-60; done
