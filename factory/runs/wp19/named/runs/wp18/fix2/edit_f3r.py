"""the suite: the ring never touches the loom's own bones (at rest, coming down, round her head, rising)"""
import sys
p=(sys.argv[1] if len(sys.argv)>1 else '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2')+'/tests/test_hollow_factory_client.py'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100])
    s=s.replace(a,b)
rep("""    const measure = (phase, who) => {
      for (const c of cases) {
        const e = E.map.get(c[who]), r = c.M[phase] || (c.M[phase] = { n: 0, deep: -9, what: '', frames: 0 });
        if (c.built && e && e.model && e.model.group.visible) { r.frames++; intoHead(D, e, c.dev, c.meshes, r); }
      }
    };
""","""    const measure = (phase, who) => {
      for (const c of cases) {
        const e = E.map.get(c[who]), r = c.M[phase] || (c.M[phase] = { n: 0, deep: -9, what: '', frames: 0 });
        if (c.built && e && e.model && e.model.group.visible) { r.frames++; intoHead(D, e, c.dev, c.meshes, r); }
      }
    };
    // the halo against the loom's own bones (the device's frame): the room, in metres, between its tube and their nearest vertex
    const bonesOf = (c) => {
      const v = c.dev.vis, L = [];
      for (const o of c.meshes) if (o !== v.halo && o !== v.lens && o !== v.arms.mesh) for (let k = 0, p = o.geometry.attributes.position; k < p.count; k++) L.push(new THREE.Vector3().fromBufferAttribute(p, k));
      return L;
    };
    const room = () => {
      for (const c of cases) {
        const v = c.dev.vis, n = new THREE.Vector3(0, 1, 0).applyQuaternion(v.haloQ);
        for (const b of c.bones) {
          const a = VV.copy(b).sub(v.haloP).dot(n), d = Math.hypot(Math.sqrt(Math.max(0, VV.lengthSq() - a * a)) - v.haloR, a) - 0.08 * v.haloR;
          if (d < c.room) c.room = d;
        }
      }
    };
""")
rep("""c.meshes = c.built ? solidsOf(D, c.dev) : []; }
    // put in (frame 72""","""c.meshes = c.built ? solidsOf(D, c.dev) : []; c.bones = c.built ? bonesOf(c) : []; c.room = 9; }
    // put in (frame 72""")
rep("""    run(54, () => measure('in', 'a'));
""","""    run(54, () => { measure('in', 'a'); room(); });
""")
rep("""    run(78, () => { measure('out', 'a'); measure('next', 'b'); });
    for (const c of cases) c.on2 = worn(c);
""","""    run(78, () => { measure('out', 'a'); measure('next', 'b'); room(); });
    for (const c of cases) c.on2 = worn(c);
""")
rep("""on: c.on, on2: c.on2,
      M: Object""","""on: c.on, on2: c.on2, room: c.bones.length ? +c.room.toFixed(3) : null,
      M: Object""")
rep("""              "the nearest %s)" % (len(ins), len(all_), ins[:4], max(all_) if all_ else None))
""","""              "the nearest %s)" % (len(ins), len(all_), ins[:4], max(all_) if all_ else None))
        room = sorted((c["room"] if c["room"] is not None else -1, c["h"], c["h2"], c["mode"]) for c in cs)
        check(room and room[0][0] > 0.005, "... and the halo touches none of the loom's own bones, resting, coming down onto her, round her head and rising again "
              "(metres of room, and whose: the least %s)" % (room[:2],))
""")
open(p,'w',encoding='utf-8').write(s)
