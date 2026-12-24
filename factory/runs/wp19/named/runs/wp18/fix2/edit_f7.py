"""Finding 7: pickDevice takes the player's own ray ({origin, dir}); the pick checks (the suite)."""
import sys
W = sys.argv[1]
def edit(path, reps):
    s = open(path, encoding="utf-8").read()
    for old, new in reps:
        assert s.count(old) == 1, (s.count(old), old[:140])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)

edit(W + "/web/js/hollow/devices.js", [("""  // the anchor of the nearest built device whose pick boxes the ray meets within `max` metres (big, high or hanging
  // devices: the player clicks the body, the panel opens for the anchor; the server's distance check runs from the anchor)
  pickDevice(ray, max = 7) {
    if (!ray || !ray.origin || !ray.direction) return null;
    const o = ray.origin, d = ray.direction, L = this._list;
""", """  // the anchor of the nearest built device whose pick boxes the ray meets within `max` metres (big, high or hanging
  // devices: the player clicks the body, the panel opens for the anchor; the server's distance check runs from the anchor).
  // The ray: { origin, direction } (three's) or player.js's own { origin, dir }, its direction a unit vector. Blocks and
  // people do not stop it: `dist` is metres along it, for the caller to hold against what its own block ray and its own
  // person pick met first
  pickDevice(ray, max = 7) {
    if (!ray || !ray.origin || !(ray.direction || ray.dir)) return null;
    const o = ray.origin, d = ray.direction || ray.dir, L = this._list;
""")])

edit(W + "/tests/test_hollow_factory_client.py", [
("""    rule); the nearest three sounding devices and up to two landmarks; walking away stops and lets go of every node;
""" if False else """     rule); the nearest three sounding devices and up to two landmarks; walking away stops and lets go of every node;
""", """     rule); the nearest three sounding devices and up to two landmarks; walking away stops and lets go of every node;
  + picking (CLIENT 3.12): the dynamo 3 m up on its axle found by the player's own ray (player.js's _target) at every facing,
    the distance along it to its pick box; nothing past the reach, beside it or for no ray;
"""),
("""// ---------------------------------------------------------------------------------------------- N-5b: seats and origins
""", """// ---------------------------------------------------------------------------------------------- picking (CLIENT 3.12)
// a big body clicked, not its anchor block (the dynamo's 3 m up): by the player's own ray, as player.js's _target makes it
// ({origin, dir}), and by one as three names it ({origin, direction}) - the anchor, and the distance along the ray to its pick
// box, at every facing; the same with a wall between (the caller holds it against its block hit's); nothing past `max`,
// beside the body, or for no ray
if (MODE === 'all') {
  const { Player } = await import(JS + '/player.js');
  out.pick = G(() => {
    const g = makeGame(), cam = g.camera, D = new DeviceVisuals(g, null), res = { found: [], onBox: [], errs: [] };
    const at = [0, 1, 2, 3].map((f) => place(g, 'dynamo', 8 + f * 16, 8, { empty: true, tile: { f } })), P = new THREE.Vector3();
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const me = { game: { admin: { active: false }, world: { raycast: () => null }, entities: { pick: () => null } }, camera: cam, outline: { visible: true } };
    const aim = (x, y, z, p) => { cam.position.set(x, y, z); cam.lookAt(p); cam.updateMatrixWorld(); Player.prototype._target.call(me, true); return me.ray; };
    const hit = (ray, max) => { const h = D.pickDevice(ray, max); return h ? [h.kind, h.pos.join(), +h.dist.toFixed(4)] : null; };
    aim(32, 60, 40, P.set(32, 50, 8)); frames(D, cam, 40);
    for (const p of at) {
      const d = D.devAt(p[0], p[1], p[2]), ray = aim(d.mid.x + 4, d.mid.y + 1, d.mid.z + 3.5, d.mid);
      const h = D.pickDevice(ray, 7), k = hit(ray, 7), t = hit({ origin: ray.origin, direction: ray.dir }, 7);
      res.found.push(!!h && h.kind === 'dynamo' && h.pos.join() === p.join() && JSON.stringify(k) === JSON.stringify(t));
      if (!h) { res.onBox.push(null); continue; }
      // (the point it names: on the surface of one of the kind's pick boxes, in the model's frame)
      const q = d.vis.grp.worldToLocal(P.copy(ray.dir).multiplyScalar(h.dist).add(ray.origin)).toArray();
      res.onBox.push(+Math.min(...d.K.pick.map((b) => Math.abs(Math.max(...[0, 1, 2].map((i) => Math.max(b[i] - q[i], q[i] - b[i + 3])))))).toFixed(5));
    }
    const d = D.devAt(at[0][0], at[0][1], at[0][2]), ray = aim(d.mid.x, d.mid.y, d.mid.z + 6, d.mid), free = hit(ray, 7);
    for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) g.world.put(at[0][0] + a, at[0][1] + b, at[0][2] + 4, idOf('hollow_deck'));
    res.wall = [free, hit(ray, 7)];
    res.none = { far: hit(aim(d.mid.x, d.mid.y, d.mid.z + 12, d.mid), 7), beside: hit(aim(d.mid.x, d.mid.y, d.mid.z + 6, P.set(d.mid.x + 12, d.mid.y, d.mid.z)), 7),
      noRay: hit(null, 7), noDir: hit({ origin: cam.position }, 7), noOrigin: hit({ dir: ray.dir }, 7) };
    res.errs = [...D._errs.keys()];
    D.dispose();
    return res;
  });
}

// ---------------------------------------------------------------------------------------------- N-5b: seats and origins
"""),
("""    O = res.get("origins")
""", """    Pk = res.get("pick")
    if not bad("picking", Pk):
        check(Pk["found"] == [True] * 4 and all(x is not None and x < 1e-3 for x in Pk["onBox"]) and not Pk["errs"], "picking (CLIENT 3.12): the player's own ray "
              "(player.js's _target: origin, dir) finds the dynamo's body and gives its anchor, as {origin, direction} does, at every facing - its distance to the "
              "surface of the pick box (%s; %s m off it; %s)" % (Pk["found"], Pk["onBox"], Pk["errs"][:3]))
        check(Pk["wall"][0] is not None and Pk["wall"][0] == Pk["wall"][1] and all(x is None for x in Pk["none"].values()), "... the same with a wall between (%s: the "
              "caller holds the distance against its block hit's); nothing past the reach, beside the body or for no ray (%s)" % (Pk["wall"][1], Pk["none"]))
    O = res.get("origins")
"""),
])
