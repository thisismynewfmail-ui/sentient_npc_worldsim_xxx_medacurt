import sys,time,shutil; sys.path[:0]=["/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-drover/tests","/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-drover"]
import test_hollow_people as T
def R(a,b):
    assert T.FIT_JS.count(a)>=1,a; T.FIT_JS=T.FIT_JS.replace(a,b,1)
# a carried woman stands where the client puts her (carriedFrame), after the boom has moved; the points about her are taken there too
R("const y = D.seatOf(dev, e.s, W0), raw =","let y = D.seatOf(dev, e.s, W0); if (M.carried) { const q = { p: W0, yaw: 0 }; K.slotFrame(D, dev, e.s, q); y = q.yaw; } const raw =")
R("const inRoom = (x, y, z) => ","const inRoom = (x, y, z) => { if (M.carried) { if (still) { const r = Math.hypot(x, z); return y < 2.3 && r > 2.9 && r < 5.7; } for (const e of game.entities.map.values()) { V9.copy(e.obj.position); D._toLocal(dev, V9, V9); if (Math.abs(x - V9.x) < 0.95 && Math.abs(z - V9.z) < 0.95 && y < 2.3) return true; } return false; } return ")
R("(CFG.lying ? 1.5 : 1.05) && y < 2.3;","(CFG.lying ? 1.5 : 1.05) && y < 2.3; }; const V9 = new THREE.Vector3();")
R("function lay(G, root, wantStatic, tag) {","let still = false; function lay(G, root, wantStatic, tag) { still = wantStatic;")
R("i % CFG.every) return;","i % CFG.every) return; if (M.carried) for (const e of game.entities.map.values()) { const q = { p: W0, yaw: 0 }; K.slotFrame(D, dev, e.s, q); e.obj.position.copy(W0); e.obj.rotation.y = q.yaw; }")
R("const where = [h, look, mode],","const where = [h, look, mode + ' st' + (st === demo.st ? 1 : 2) + ' i' + i + ' bar ' + dev.vis.bar[slot].toFixed(2) + ' sit ' + dev.vis.sit[slot].toFixed(2)],")
T.FIT_JS=T.FIT_JS.replace("M.carried","K.carried")
t=time.time()
_r=T.subprocess.run
T.subprocess.run=lambda *a,**k:_r(*a,**dict(k,timeout=580))
r=T.fit_run(shutil.which("node"),["drover"])["drover"]
print(r.get("err"),r.get("errors"))
for s,seat in enumerate(r["seats"]):
    print("seat",s,"points",seat["points"],"moments",seat["moments"])
    for x in T.fit_faults(seat,r["h"]): print(s,x)
print(round(time.time()-t),"s")
