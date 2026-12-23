p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/kind_look.js'
s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("// kind_look.js"); j=s.index("import * as THREE")
s=s[:i]+"""// kind_look.js - the COMPOSITION demo of handbook section 06: "the Brooding Press". Verb: it PRESSES - two plates rise and fall
// under her palms, and a great black back crouched behind her breathes with them. One organism in the nine moves of 6.2:
// one mass (a beetle's back on two rooted feet), one spine along its ridge (the pale contour that reads at 30 m), seven ribs
// that grip it, two forelimbs that carry the plates, a tail that carries her seat and rises to a spoon at her shoulder blades,
// one seam of light. Her pose is pose_demo.js (PLATE: the plates' top surface). Registered nowhere: draw it with sketch.py.
"""+s[j:]
# the webs: skin between the ribs, slanted hems drawn up in their middle
rep("""    // the middle value: gristle between the ribs under the hump (pale against the armour, dark against the bone)
    const W = RIBS.map(rib), low = (p) => p.slice(3);
    for (const [i, k] of [[1, 2], [4, 6]]) cart.push(webbing(low(W[i]), low(W[k]), { nu: far ? 5 : 12, nv: far ? 2 : 5, sag: 0.05, sagDir: [0, 0, 1], ties: far ? 0 : 3, q: 1, flip: i === 4 }));
""","""    // the middle value: skin between two pairs of ribs, its hem slanted and drawn up in the middle (never a straight board)
    const W = RIBS.map(rib);
    for (const [i, k] of [[1, 2], [6, 4]]) { const w = webbing(W[i].slice(2, 7), W[k].slice(2, 8), { nu: far ? 4 : 10, nv: far ? 2 : 5, sag: 0.13, sagDir: [0, 0.9, 0.45], ties: far ? 0 : 2, q: 1, flip: i === 6 }); membF.push(w); membB.push(w.clone()); }
""")
rep("const far = q < 0.7, bone = [], chitin = [], sinew = far ? chitin : [], cart = [], glow = [];","const far = q < 0.7, bone = [], chitin = [], sinew = far ? chitin : [], cart = far ? bone : [], membF = [], membB = [], glow = [];")
# the seat: the tail forks behind her into a spoon at her shoulder blades
rep("""    // her soles rest on three ribs""","""    // the same tail rises behind her, outside a long skirt (z >= 0.42 below y 0.84), to a spoon at her shoulder blades: her back
    // and nothing else (x +-0.17, y 0.39 .. 0.6 over the seat, its face at z 0.17)
    const neck = [[0, 0.08, 0.7], [0.03, 0.42, 0.56], [0, 0.78, 0.47], [0, 0.97, 0.34], [0, 0.985, 0.215]];
    if (far) bone.push(sweep(neck, 0.05, { radial: 5, segs: 5, q: 1 }));
    else bone.push(spineColumn(neck, { q: 0.35, pitch: 0.2, scale: (t) => 1.05 - 0.4 * t, vert: { r: 0.062, h: 0.08, proc: 0.06, trans: 0.07 }, back: [0, 0.4, 1], discs: 0, seed: 12 }).bone);
    chitin.push(plateX(0.33, 0.2, { q: far ? 0.4 : 0.8, th: 0.028, dome: -0.012, seams: [2, 1] }).plate.applyMatrix4(new THREE.Matrix4().makeRotationY(Math.PI)).applyMatrix4(new THREE.Matrix4().makeRotationX(-0.06)).translate(0, 0.98, 0.198));
    if (!far) for (const [y, w] of [[0.06, 0.15], [0, 0.175], [-0.06, 0.14]]) bone.push(ribBand([[-w, 0.98 + y, 0.196], [-w * 0.6, 0.98 + y * 1.05, 0.232], [0, 0.975 + y * 0.9, 0.25], [w * 0.6, 0.98 + y * 1.05, 0.232], [w, 0.98 + y, 0.196]], 0.018, { q: 0.6, up: [0, 1, 0], tip: 0.7, head: 1.0 }));
    // her soles rest on three ribs""")
rep("// her soles rest on three ribs grown out of the tail's root (top 0.235 under the seat)","// her soles rest on three ribs grown out of the tail's root (top 0.245 under the seat)")
rep("[[-w, SEAT_Y - 0.262, z + 0.02], [0, SEAT_Y - 0.25, z], [w, SEAT_Y - 0.262, z + 0.02]]","[[-w, SEAT_Y - 0.275, z + 0.02], [0, SEAT_Y - 0.263, z], [w, SEAT_Y - 0.275, z + 0.02]]")
rep("[s * 0.15, SEAT_Y - 0.285, -0.34], [s * 0.13, SEAT_Y - 0.29, -0.43]","[s * 0.15, SEAT_Y - 0.3, -0.34], [s * 0.13, SEAT_Y - 0.305, -0.43]")
# one part for both plates: they move together (2 draws instead of 4)
a=s.index("    if (far) { for (const s of [-1, 1]) { const p = plate(s);"); b=s.index("  },\n\n  build(D, dev, v) {")
s=s[:a]+"""    const L = plate(-1), Rr = plate(1), plates = { chitin: [...L.chitin, ...Rr.chitin], bone: [...L.bone, ...Rr.bone] };
    if (far) { chitin.push(...plates.chitin); bone.push(...plates.bone); return { base: { bone, chitin, membF, membB, glow } }; }      // (far they rest: no draw of their own)
    return { base: { bone, chitin, sinew, cart, membF, membB, glow }, plates };
"""+s[b:]
rep("""    v.pl = [new THREE.Group(), new THREE.Group()];
    v.grp.add(v.pl[0], v.pl[1]);
    D._static(dev, v, 'plateL', v.pl[0]); D._static(dev, v, 'plateR', v.pl[1]);
""","""    v.pl = new THREE.Group(); v.grp.add(v.pl); D._static(dev, v, 'plates', v.pl);                    // (one group: they rise together)
""")
rep("    v.pl[0].position.y = v.pl[1].position.y = PLATE.rise * s.up;","    v.pl.position.y = PLATE.rise * s.up;")
rep("v.s = { load: 0.4, up: 0.01, run: 0.01, };","v.s = { load: 0.4, up: 0.01, run: 0.01 };")
# cheaper joints
rep("{ q: far ? 0.4 : 0.75, h: 0.3, spread: 2.3,","{ q: far ? 0.4 : 0.55, h: 0.3, spread: 2.3,")
rep("{ q: 0.5, pitch: 0.31, scale: (t) => 0.75 + 0.8","{ q: 0.45, pitch: 0.33, scale: (t) => 0.75 + 0.85")
rep("collarEvery: far ? 9 : s < 0 ? 0.62 : 0.5,","collarEvery: far ? 9 : s < 0 ? 0.8 : 0.6,")
rep("{ q: 0.35, pitch: 0.19, scale: (t) => 1.15 - 0.4 * t,","{ q: 0.35, pitch: 0.24, scale: (t) => 1.15 - 0.4 * t,")
open(p,'w').write(s)
# check_fit: a hand holds things (listed), hair gives way; the forearm behind the hand is judged
p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/check_fit.mjs'
s=open(p).read()
rep("names[G.who[k]] + ' | ' + bx.part + (","names[G.who[k]] + ' | ' + (bx.part === 'forearm+hand' ? (w.y < -bx.b.s[1] / 2 + 3.4 ? 'hand (holds on)' : 'forearm') : bx.part) + (")
open(p,'w').write(s)
p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/check_fit.py'
s=open(p).read()
i=s.index("SAT = 0.055"); j=s.index("bad = [(k, v) for k, v in r[\"hits\"]")
s=s[:i]+'''# allowed: her thighs sink about 4 cm into a pad whose top is the seat's height (poses.js seat()); one foot rail serves soles 0.20-0.27 m
# under the seat; hair gives way to a rest; a hand (a box 0.16-0.2 m thick) closes round a bar
LIMIT = {"hand (holds on)": 0.1, "hair": 0.055}
limit = lambda k: LIMIT.get(k.split(" | ")[-1], 0.055 if k.endswith(" on)") else a.allow)
'''+s[j:]
open(p,'w').write(s)
