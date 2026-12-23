# halls-c: its last steps

- DID   Bash: Look at the preview's wrapper | F=/tmp/claude-0/s/700943689241/scratchpad/factory; cat $F/runs/halls/c/peek.sh
- GOT   #!/bin/bash / # peek.sh <shots> <halls> [more peek.mjs args]: a quick look (2-4 s of one core), on a fresh mix; pictures in out/halls-c/peek (OUTD=) / F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-c/web_peek; s=$1; h=$2; shift 2 / OUT=$O $F/runs/halls/c/mix.sh; mkdir -p $F/tmp/halls-c;
- DID   Bash: Show the whole answer | F=/tmp/claude-0/s/700943689241/scratchpad/factory; sed -i 's/cut -c1-400 | tail -14/cut -c1-${CUT:-400} | tail -${TAIL:-14}/' $F/runs/halls/c/peek.sh; CUT=1500 TAIL=60 $F/runs/halls/c/peek.sh col1_ring column_core --mains --names --size 400x225
- GOT   ready 3.1 / net h1 built true err null step false true: | true:cart/,flesh/,chitin/,core/,shaft/,/hollow-matte-knot,/,/,/,/,/ | true:cart/,flesh/,chitin/,core/,glassB/,glassF/,shaft/,fluid/,fluid/,fluid/,/hollow-matte-knot,/,/,/,/,/ | true:cart/,flesh/,chitin/,core/,glassB/,glassF/,shaft/,shaft/,fluid
- DID   Bash: Preview the column with its mains and read the newest shared notes | F=/tmp/claude-0/s/700943689241/scratchpad/factory; $F/runs/halls/c/peek.sh col1_ring,col1_side,vest_view,col1_door column_core,landing_d1,landing_d2,vestibule --mains --size 800x450; python3 -B $F/runs/halls/c/sheet.py $F/out/halls-c/peek $F/out/halls-c/peek/s.jpg 2 col1_ring,col1_side,vest_view,col1_door 800; tail -c 5200 $F/runs/halls/shared.md; ls -la $F/runs/ways1; date -u
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   ready 2.8 / col1_ring blocks 10.4 all 21.2 faces 18925 tris 72724 luma 0.200 / col1_side blocks 24.4 all 28.2 faces 13685 tris 72724 luma 0.237 / vest_view blocks 30.4 all 33.1 faces 21213 tris 72724 luma 0.213 / col1_door blocks 35.6 all 38.0 faces 22225 tris 72724 luma 0.182 / cpu s 5.9 / /tmp/claude-0/s/7009
- GOT   
- SAID  The strands end 25 cm short because they aim at the mean of a run that bends at its top. I fix that, and ask what the pale plate at the trachea's elbow is.
- DID   Bash: Fix the strands' ends and ask what the plate at the elbow is | python3 -B - <<'EOF'
q="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/peek.mjs"
t=open(q).read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:80]); t=t.replace(a,b)
sub("const col = new Float32Array(W * H * 3), dep = new Float32Array(W * H),","const TAGS = ['block'], who = new Int32Array(W * H); let tag = 0, triNo = 0; const whoTri = new Int32Array(W * H);\nconst col = new Float32Array(W * H * 3), dep = new Float32Array(W * H),")
sub("if (mode === 0) { dep[i] = iz;","if (mode === 0) { dep[i] = iz; who[i] = tag; whoTri[i] = triNo;")
sub("  // the blocks\n","  tag = 0;\n  // the blocks\n")
sub("      for (let i = 0; i < id.length; i += 3) tri(Z[id[i]], Z[id[i + 1]], Z[id[i + 2]], 0);\n    }\n  });\n  // the mains","      TAGS.push(m.name + (c > 1 ? '#' + k : '')); tag = TAGS.length - 1;\n      for (let i = 0; i < id.length; i += 3) { triNo = i / 3; 
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- DID   Bash: Read the rails' fixture and its interface | F=/tmp/claude-0/s/700943689241/scratchpad/factory; cat $F/runs/ways1/READY.md $F/runs/ways1/interface.md; python3 -B - <<'EOF'
import json
J=json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_medium.json"))
print(J.keys())
for k,v in J.items():
    if k!="local_ways" and k!="ways": print(k, str(v)[:300])
for w in J["local_ways"]: print({k:v for k,v in w.items() if k not in("pts","rock","hatch","wheels")}, len(w["pts"]), "rock",str(w.get("rock"))[:80],"hatch",len(w.get("hatch",[])),"wheels",str(w.get("wheels"))[:120])
EOF
- GOT   ready 3.7 / pick vest_view 520,60 MAIN deck1   tri 31 at 39.19 -10.33 31.80 far 2.72 / pick vest_view 560,80 MAIN deck1 chitin  tri 23491 at 39.19 -9.99 30.40 far 3.59 / pick vest_view 640,60 block tri 0 at 39.87 -8.95 28.00 far 4.56 / pick vest_view 600,100 MAIN deck1 chitin  tri 36062 at 39.54 -10.21 29.6
- GOT   
- GOT   **Builder: read /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/from_coordinator.md first (Dec 23 11:57 UTC, binding): the ring's rails are r 28.55 / 27.45 at feet + 5.5, clearance 0.50 m each side, return wheels r 0.55. Bring the fixture to these numbers, or show by measurement here why 
- DID   Bash: Look at the elbow from below and re-read the trunk's code | python3 -B - <<'EOF'
import json
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/shots.json"
S=json.load(open(p))
S["elbow"]={"p":[40.6,-12.38,32.6],"t":[38.9,-9.4,29.4],"fov":60}
S["elbow2"]={"p":[36.4,-12.38,30.6],"t":[38.7,-9.2,29.4],"fov":80}
json.dump(S,open(p,"w"),indent=0)
EOF
F=/tmp/claude-0/s/700943689241/scratchpad/factory; $F/runs/halls/c/peek.sh elbow,elbow2 vestibule --mains --size 800x450; python3 -B $F/runs/halls/c/sheet.py $F/out/halls-c/peek $F/out/halls-c/peek/s.jpg 1 elbow,elbow2 1000; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/conduits.js; sed -n 230,312p $W; sed -n "$(grep -n '^  \*_trunk' $W | cut -d: -f1),+30p" $W; sed -n 470,520p $W
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   ready 3.9 / elbow blocks 10.7 all 22.4 faces 5865 tris 1828 luma 0.144 / elbow2 blocks 27.4 all 30.5 faces 6733 tris 1828 luma 0.162 / cpu s 4.8 / /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg (1000, 1124) / const RING = 0.46, OPEN = 0.78, SCUTE = 0.69;        // (metres; radians from
- GOT   
- SAID  The trunk itself is sound (ringed cartilage over dark scutes; the grey plates are WP-25's direction signs). Now what shines through the grate at the pier's foot:
- DID   Bash: Look through the grate at the pier's foot | python3 -B - <<'EOF'
import json
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/shots.json"
S=json.load(open(p))
S["chips"]={"p":[39.4,-12.38,30.0],"t":[34.2,-14.0,32.0],"fov":26}
json.dump(S,open(p,"w"),indent=0)
q="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/peek.mjs"
t=open(q).read()
a="if (open(id) && !bars && nm !== 'hollow_grate') continue;"
assert t.count(a)==1
t=t.replace(a,"if (open(id) && !bars && (nm !== 'hollow_grate' || flag('nograte'))) continue;")
open(q,"w").write(t)
EOF
F=/tmp/claude-0/s/700943689241/scratchpad/factory; $F/runs/halls/c/peek.sh chips column_core,landing_d1,landing_d2,landing_d3 --mains --nograte --size 1000x560 --pick "500,330;460,300;520,360;600,300;560,340;640,360;420,330"; cp $F/out/halls-c/peek/chips.png $F/out/halls-c/peek/chips_n.png; $F/runs/halls/c/peek.sh chips column_core,landing_d1,landing_d2,landing_d3 --mains
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/crop.png
- GOT   ready 4.3 / pick chips 500,330 block tri 0 at 25.00 -17.57 35.53 far 16.26 / pick chips 460,300 MAIN deck1 shaft  tri 21 at 33.10 -14.49 32.67 far 7.16 / pick chips 520,360 landing_d2:lit tri 6872 at 28.27 -16.69 34.05 far 12.58 / pick chips 600,300 landing_d1:lit:pier~0#0 tri 374 at 34.85 -13.84 31.31 far 
- GOT   
- GOT   
- DID   Bash: Ask why the collar is missing on the slanted sides | python3 -B - <<'EOF'
q="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/peek.mjs"
t=open(q).read()
a="const cam = game.camera, step"
assert t.count(a)==1
t=t.replace(a,"if (flag('log')) part.log = true;\n"+a)
a="if (part.errors && part.errors.length)"
assert t.count(a)==1
t=t.replace(a,"if (flag('log')) for (const H of part.list) for (const h of H.halls) if (h.log && h.log.length) { const m = {}; for (const s of h.log) { const k = s.replace(/@.*/, ''); (m[k] = m[k] || []).push(s.split('@')[1] || ''); } for (const k in m) console.log((h.id || h.recs[0].id), k, m[k].length, m[k].slice(0, 6).join(' ; ')); }\n"+a)
open(q,"w").write(t)
p="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s=open(p).read()
a="    for (const [u0, u1] of runs(B, (u, q) => S.at(u, f + q[1], q[0]), L, [[[0.1, 0.1], 0.18], [[-0.45, -0.4], 0.3], [[0.1, -
- GOT   ready 3.3 / DBG -14 34.5,-14.0,31.5 4.2 000 100 100 000 100 000 100 100 000 / DBG -14 31.5,-14.0,34.5 3.0 000 000 000 000 000 000 000 000 000 / DBG -14 28.5,-14.0,34.5 4.2 000 100 100 000 100 000 100 100 000 / DBG -14 25.5,-14.0,31.5 3.0 000 000 000 000 000 000 000 000 000 / DBG -14 25.5,-14.0,28.5 4.2 000 10
- DID   Bash: New collar on the slanted sides, new catwalk edge; preview | cat > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/edge17.py <<'EOF'
p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
# ---- the debugging line out
i = s.index("    if (globalThis.DBG) {"); j = s.index("\n", i) + 1; s = s[:i] + s[j:]
# ---- the landing's collar: on the slanted sides the walked cells come up to the rail's line, the blocks' corners stick out into the well
i = s.index("    // the collar round the slab's edge: a deep dark beam"); j = s.index("    // the balustrade: a slim hand rail over the bars", i)
s = s[:i] + r'''    // the collar round the slab's edge: a deep dark beam ribbed like the arches, dark treads under the bars, a roll of vertebrae along the
    // v
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   ready 3.7 / shelf_a blocks 16.1 all 27.1 faces 11201 tris 25152 luma 0.204 / shelf_cat blocks 34.5 all 40.5 faces 11511 tris 25152 luma 0.218 / col1_side blocks 44.3 all 48.9 faces 13685 tris 73954 luma 0.239 / col1_door blocks 52.8 all 56.0 faces 22225 tris 73954 luma 0.182 / column_core chitin:1 5  ;  ;  ; 
- GOT   
- DID   Bash: Keep the ribs' feet on the slab's face; preview again | python3 -B - <<'EOF'
p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
sub("U.loft('glow', rail([[W + 0.07, -0.035, q], [W + 0.07, -0.035, e]], UP), S4, 0.016, { col, gi: 0.8 }); sheet(U, 'glowSoft', [W + 0.1, -0.06, (q + e) / 2], Tz, UP, 2.6, 0.32, col, 0.34);",
    "U.loft('glow', rail([[W + 0.17, 0.045, q], [W + 0.17, 0.045, e]], UP), S4, 0.014, { col, gi: 0.8 }); sheet(U, 'glowSoft', [W + 0.19, 0.03, (q + e) / 2], Tz, UP, 2.6, 0.3, col, 0.2);")
sub("rib(b, 'bone', [[W + 0.05, -0.03, t], [W + 0.17, 0.22, t], [W + 0.21, 0.62, t], [W + 0.21, 0.98, t], [W + 0.38, 1.34, t]", "rib(b, 'bone', [[W + 0.08, 0.05, t], [W + 0.17, 0.24, t], [W + 0.21, 0.62, t], [W + 0.21, 0.98, t], [W + 0.38, 1.34, t
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   ready 3.0 / shelf_a blocks 15.7 all 18.6 faces 11201 tris 30848 luma 0.222 / shelf_cat blocks 30.4 all 34.3 faces 11511 tris 30848 luma 0.227 / shelf_n hood/bone:7 4 -1.0,-11.0,14.5 ; -1.0,-11.0,14.5 ; 10.0,-11.0,14.5 ; 10.0,-11.0,14.5 / shelf_n pillar/metal:7 4 -1.0,0.0,13.5 ; 10.0,0.0,13.5 ; -1.0,0.0,15.5
- GOT   
- SAID  The wards have their ribcage now - it had been designed all along, but its feet stood one centimetre in the aisle's headroom and the mask threw it out. Now the landing's edge from several sides:
- DID   Bash: Preview the landing's edge from below, from above and along it | python3 -B - <<'EOF'
import json
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/shots.json"
S=json.load(open(p))
S["rim_up"]={"p":[35.7,-23.38,34.6],"t":[28.2,-12.6,27.4],"fov":80}
S["rim_over"]={"p":[34.9,-12.2,33.6],"t":[28.6,-17.5,28.4],"fov":90}
json.dump(S,open(p,"w"),indent=0)
EOF
F=/tmp/claude-0/s/700943689241/scratchpad/factory; TAIL=8 $F/runs/halls/c/peek.sh rim_up,rim_over,col1_ring,col1_door landing_d1,landing_d2,landing_d3,column_core --mains --nograte --size 800x450; python3 -B $F/runs/halls/c/sheet.py $F/out/halls-c/peek $F/out/halls-c/peek/s.jpg 2 rim_up,rim_over,col1_ring,col1_door 800; cat /tmp/claude-0/-home-user-sentient-npc-worldsim-xxx-medacurt/eba8d5bd-8fd0-59b8-a1fc-407a4e7c172f/tasks/bkxcn1xmq.output | head -c 300; date -u
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   ready 4.6 / rim_up blocks 20.1 all 37.3 faces 15512 tris 70930 luma 0.213 / rim_over blocks 43.5 all 49.5 faces 19459 tris 97062 luma 0.230 / col1_ring blocks 57.6 all 62.8 faces 18851 tris 73954 luma 0.199 / col1_door blocks 71.3 all 77.3 faces 22075 tris 73954 luma 0.184 / cpu s 9.9 / /tmp/claude-0/s/70094368
- GOT   
- DID   Bash: Look at the ring round the real rails: wheels, gap, hatches | F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3; git -C $W diff HEAD -- web/js/hollow/halls_great.js > $F/runs/halls/c/patch.diff; git -C $W diff HEAD -- web/js/hollow/conduits.js > $F/runs/halls/c/conduits_trunk.diff; wc -l $F/runs/halls/c/patch.diff $F/runs/halls/c/conduits_trunk.diff
python3 -B - <<'EOF'
q="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/peek.mjs"
t=open(q).read()
a="const names = String(arg('shots'"
assert t.count(a)==1
t=t.replace(a,"if (flag('fixture')) { const sz = path.basename(arg('data', 'medium')); D.meta.plan = JSON.parse(fs.readFileSync(F + '/runs/ways1/fixture_' + sz + '.json', 'utf8')); }\n"+a)
# racks along the plan's own ways where it has them
a="    for (const f of [-25, -36]) for (const [r, ph] of [[28.55, 0], [27.45, 0.37]]) for (let i = 0; i < 84; i++) {\n      c
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   774 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/patch.diff /   208 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/conduits_trunk.diff /   982 total / d2.ring [[12.2, -19.5, 56.8, 28.6], [-2.2, -19.5, 30.8, 28.6], [10.9, -19.5, 4.1, 28.6], [26.5, -19.5, 1.6, 0.9], [26.5, -19.
- GOT   
- DID   Bash: Move the fixture's rails into the test hive and look again | python3 -B - <<'EOF'
q="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/peek.mjs"
t=open(q).read()
i=t.index("if (flag('fixture')) { const sz"); j=t.index("\n",i)
t=t[:i]+"if (flag('fixture')) { const sz = path.basename(arg('data', 'medium')), J = JSON.parse(fs.readFileSync(F + '/runs/ways1/fixture_' + sz + '.json', 'utf8')), P0 = D.meta.plan, d = [P0.ext[0] - J.ext[0], P0.surf - J.surf, P0.ext[1] - J.ext[1]], mv = (p) => [p[0] + d[0], p[1] + d[1], p[2] + d[2], ...p.slice(3)]; P0.local_ways = J.local_ways; P0.ways = J.ways.map((w) => Object.assign({}, w, { pts: w.pts.map(mv), wheels: (w.wheels || []).map(mv), hatch: (w.hatch || []).map((h) => Object.assign({}, h, { p: mv(h.p) })) })); console.log('shift', d.join(' '), 'rot', P0.rot, J.rot); }"+t[j:]
open(q,"w").write(t)
EOF
F=/tmp/claude-0/s/700943689241/scratchpad/factory; TAIL=30 $F/runs/halls/c/peek.sh wheel2,wheel3,gap3,
- DID   Read:  | /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-c/peek/s.jpg
- GOT   shift 2098 -8 1105 rot 0 0 / ready 4.1 / wheel2 blocks 15.1 all 27.4 faces 13712 tris 19166 luma 0.138 / wheel3 blocks 32.5 all 39.0 faces 21496 tris 20606 luma 0.133 / gap3 blocks 47.4 all 55.8 faces 17728 tris 20606 luma 0.196 / hatch3 blocks 58.7 all 64.8 faces 19839 tris 20606 luma 0.200 / throat_d2 haunch/
- GOT   
- SAID  I pick up where I stopped. First the state of things after the break: my worktree, the new base, the shared notes, the queues.
- DID   Bash: Check the clock, my worktree and the new base | date -u; F=/tmp/claude-0/s/700943689241/scratchpad/factory; REPO=/home/user/sentient_npc_worldsim_xxx_medacurt; W=$REPO/.claude/worktrees/art-h3; git -C $W status --short | head; git -C $W log --oneline -3; git -C $REPO log --oneline -5 90af7d5a; git -C $REPO branch --contains 90af7d5a | head; git -C $REPO worktree list | head -40; git -C $REPO config --get commit.gpgsign; git -C $REPO config --get user.name; git -C $REPO config --get gpg.format; git -C $REPO log -3 --format='%h %G? %an %s' 90af7d5a; ls -la $F/runs/halls | head -40; uptime
- DID   Bash: See what is new in the shared notes and folders | F=/tmp/claude-0/s/700943689241/scratchpad/factory; wc -l $F/runs/halls/shared.md; grep -n "^\*\*\|^## \|^# " $F/runs/halls/shared.md | cut -c1-200 | tail -60; ls -la $F/plan | head -40; ls -la $F/runs/ways1 $F/runs/halls/c | tail -80
- GOT   Wed Dec 23 12:56:39 UTC 2026 /  M web/js/hollow/conduits.js /  A web/js/hollow/halls_great.js / f43b66c8 Preview: merge fp/wp27 at a13da2c into factory-next / 524d795b Preview: merge fp/v1img at c2aa647 into factory-next / 05427247 Preview: merge fp/wp26 at 98707d5 into factory-next / 90af7d5a Hollow: the crowd
- GOT   240 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/shared.md / 1:# halls: what B (halls.js) and C (halls_great.js) share  -  v0, written by B, Dec 23 09:50 / 10:## The frame: everything is built in the hive's LOCAL frame (layout.md's coordinates) / 15:## The dress table / 21:## Cells - the voxel
- DID   Bash: Read the newest shared notes in full | F=/tmp/claude-0/s/700943689241/scratchpad/factory; sed -n 180,240p $F/runs/halls/shared.md
- DID   Bash: Read the tool note, the rails' news and the director's round | F=/tmp/claude-0/s/700943689241/scratchpad/factory; cat $F/runs/halls/TOOL_READY; echo; echo ------; cat $F/runs/ways1/READY.md $F/runs/ways1/from_z6_and_coordinator.md; echo -----; cat $F/plan/halls_direct.js
- DID   Bash: See what changed in the client between my base and the new one | REPO=/home/user/sentient_npc_worldsim_xxx_medacurt; git -C $REPO diff --stat f43b66c8 90af7d5a -- web/ | tail -40; ls $REPO/.claude/worktrees | tr '\n' ' '; git -C $REPO log --oneline -8 fp/ways0; git -C $REPO branch -a | grep -i "halls\|ways\|art" | head -20
- GOT   **COORDINATOR -> A, B, C, T, ways1 (12:15): CORRECTED after T's measurement (thank you): the ring's rails are now r 28.55 (out) and r 27.45 (back), rail at feet + 5.5** (one loop a deck with a return wheel at each end of a gap of 4-6 m where the capsules' branch crosses: / deck 2 local x 29.5, z 57-59
- GOT   1ad9856 on fp/halls. From your own worktree's root: /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun halls-<x> light 600 (or browser, when a slot of it is free) node /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls/tools/hollow_halls_gallery.mjs --native /tmp/cla
- GOT   web/js/hollow/pose_bellows.js     |  12 + /  web/js/hollow/pose_bloom.js       |  11 + /  web/js/hollow/pose_carousel.js    |  11 + /  web/js/hollow/pose_consoler.js    |  11 + /  web/js/hollow/pose_drover.js      |  13 + /  web/js/hollow/pose_galley.js      |  11 + /  web/js/hollow/pose_galvanic.js    |  11 + / 
