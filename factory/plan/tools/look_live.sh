#!/bin/bash
# look_live.sh <kind...> - pictures of machines in their REAL places of a large hive (out/coord/live, made by dump_hive/dump_people/dump_spots from the trial tree .claude/worktrees/look)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/runs/halls/a/tools; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/look; L=$F/out/coord/live
for k in "$@"; do
  o=$L/pics/$k; mkdir -p $o
  read -r at f hall < <(python3 -c "
import json; d=json.load(open('$L/spots_large.json'))['$k'][0]; print('%s,%s,%s %s %s'%(d[0],d[1],d[2],d[3],d[4]))")
  WEB=$W/web $F/plan/bin/hrun coord light 300 node --max-old-space-size=1100 --import $T/gl/three_hook.mjs $F/plan/tools/look/device_live.mjs --place $L/large/world.bin --data $L/large/data.json --people $L/people.json \
    --kind $k --hall $hall --at $at --f $f --out $o --size 800x600 --hour 13 --views "front;side;back;close;walk;her" > $o/log.txt 2>&1
  python3 -B - "$o" "$k" <<'PY'
import sys,os
from PIL import Image, ImageDraw
o,k=sys.argv[1:3]; n=["front","side","back","close","walk","her"]
ims=[(m,os.path.join(o,"%s_%s.png"%(k,m))) for m in n]; ims=[(m,Image.open(p).convert("RGB")) for m,p in ims if os.path.exists(p)]
if ims:
    w,h=ims[0][1].size; s=Image.new("RGB",(w*3,h*2))
    for i,(m,im) in enumerate(ims):
        s.paste(im,((i%3)*w,(i//3)*h)); ImageDraw.Draw(s).text(((i%3)*w+8,(i//3)*h+8),k+" "+m,fill=(255,255,120))
    s.save(os.path.join(o,"sheet.jpg"),quality=86); print(k,"ok",len(ims))
else: print(k,"NO PICTURES")
PY
done
