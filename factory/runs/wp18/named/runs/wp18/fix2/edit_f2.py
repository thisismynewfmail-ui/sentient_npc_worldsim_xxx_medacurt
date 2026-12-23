"""Finding 2: the test's half - the layouts from real blueprints' devices, the hub's crowd against them."""
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:120])
    s = s.replace(old, new)

# ---- the docstring
rep("""  + N-5b: every holding v1 kind at every facing with the tile g the server makes (sc from its body_at, ax by integration
    3.8's rule) drawn where it is without it, its seats the server's body frames; the KIND v2 contract on the synthetic
    kinds - variant (geometry, batch and warm-up per kind:variant), atOf, sig (the hub signals), hx, sound.fn;
""", """  + N-5b: every holding v1 kind at every facing with the tile g the server makes for it on real blueprints (both
    generators' devices through Devices.make: the dynamo's walkers on the blueprint's own cells) drawn where it is without
    it, its seats the server's body frames; and through the hub, as the game makes it, the crowd's stand-in of every slot
    drawn there, with the tile the server sends today (no g) and with its g; the KIND v2 contract on the synthetic kinds -
    variant (geometry, batch and warm-up per kind:variant), atOf, sig (the hub signals), hx, sound.fn;
""")

# ---- the browser's half: the crowd at the devices
rep("""// ---------------------------------------------------------------------------------------------- the KIND v2 contract
// variant (the static body""", """// ---------------------------------------------------------------------------------------------- the crowd at the devices
// the hub as the game makes it (index.js: this manager driving standins.js's crowd), nobody near enough to have a model:
// the stand-in of every slot of every holding v1 kind at every facing, drawn where the server holds her on real blueprints
// (DATA.geo: g.sc) - from the tile the server sends today (no g: the kind's own seats place her) and from one with its g
if (MODE === 'all') {
  const { Hollow } = await import(JS + '/hollow/index.js');
  out.crowd = G(() => {
    const KS = Object.keys(DATA.geo), res = { n: 0, slots: 0, off: [], worst: 0, worstYaw: 0, errs: [] };
    const make = (withG) => {
      const g = makeGame();
      g.env = { daylight: 1 }; g.settings = { gameplay: { show_names: false } }; g.entities.apps = new Map();
      const hub = g.hollow = new Hollow(g), at = {};
      KS.forEach((k, i) => { for (let f = 0; f < 4; f++) at[k + ':' + f] = place(g, k, 8 + i * 7, 8 + f * 8, { empty: true,
        tile: Object.assign({ f, occ: kindMeta(k).seats.map((_, s) => 'n_' + k + f + s) }, withG ? { g: DATA.geo[k][String(f)] } : {}) }); });
      for (const c of g.world.chunks.values()) { hub._chunkTiles(c); hub.devices.onChunk(c); }
      const cam = g.camera;
      cam.position.set(8 + KS.length * 3.5, 62, 21); cam.lookAt(8 + KS.length * 3.5, 42, 20); cam.updateMatrixWorld();
      return { g, hub, at, run: (n) => { for (let i = 0; i < n; i++) { advance(1 / 60); hub.update(1 / 60, cam); } } };
    };
    const P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
    for (const withG of [false, true]) {
      const W = make(withG);
      W.run(60);
      for (const k of KS) for (let f = 0; f < 4; f++) {
        const p = W.at[k + ':' + f], sc = DATA.geo[k][String(f)].sc;
        res.n++;
        for (let s = 0; s < sc.length; s++) {
          const F = W.hub.standins.figureAt(p.join(','), s);
          res.slots++;
          if (!F) { res.off.push(k + ' f' + f + ' s' + s + (withG ? ' with g' : '') + ' not drawn'); continue; }
          F.world.decompose(P, Q, S);
          const d = Math.hypot(P.x - p[0] - 0.5 - sc[s][0], P.y - p[1] - sc[s][1], P.z - p[2] - 0.5 - sc[s][2]);
          const a = 2 * Math.atan2(Q.y, Q.w) - sc[s][3], dy = Math.abs(Math.atan2(Math.sin(a), Math.cos(a)));
          res.worst = Math.max(res.worst, d); res.worstYaw = Math.max(res.worstYaw, dy);
          if (d > 0.01 || dy > 0.01) res.off.push(k + ' f' + f + ' s' + s + (withG ? ' with g ' : ' ') + d.toFixed(3) + ' m ' + dy.toFixed(3) + ' rad');
        }
      }
      res.errs.push(...W.hub.devices._errs.keys(), ...W.hub._errs);
      W.hub.dispose();
    }
    return res;
  });
}

// ---------------------------------------------------------------------------------------------- the KIND v2 contract
// variant (the static body""")

rep("""// every holding v1 kind at every facing, once with the tile g the server makes for it (sc: its body frames; ax by 3.8's
// rule - the dynamo's the centroid of its three walkers, 3 m under the axle) and once without:""",
    """// every holding v1 kind at every facing, once with the tile g the server makes for it on real blueprints (sc: its body frames;
// ax by 3.8's rule - the dynamo's the centroid of its three walkers, 3 m under the axle) and once without:""")

# ---- the server's half
i0 = s.index("def server_geometry(specs):")
i1 = s.index("# the Hush Cradle's numbers (devices.js gives the canopy's")
s = s[:i0] + '''# a kind and facing whose devices on real blueprints do not all have the same layout (judge: none)
ODD_LAYOUTS = []


def blueprint_layouts(blueprints):
    """{kind: {facing: [g, ...]}}: every different static g (integration 3.8, Devices.geometry) among the devices of these
    blueprints [(generator, size, blueprint)] - each device made as a hive's is, by the server's own Devices.make (where it
    holds each slot's body: a dynamo's walkers on the blueprint's `walk` cells, a kind's body_at for the rest), the hive
    turned each of its four ways; and how many devices that is."""
    import hollowstand as HS
    from sentient.hollow import stamp as ST
    H, out, n = HS.stand_h(), {}, 0
    for i, (gen, size, bp) in enumerate(blueprints):
        for rot in range(4):
            hive = HS._base_record("bp%d" % i, 4242, "labor", size, (1000, 60, 1000))
            hive.update({"rot": rot}, **({"gen": 2} if gen == 2 else {}))
            to_world, turn = ST.transform(hive, bp)
            for spec in bp["devices"]:
                dev = H.devices.make(hive, spec, to_world, turn)
                gs = out.setdefault(spec["kind"], {}).setdefault(str(dev["f"]), [])
                n += 1
                if dev["g"] not in gs:
                    gs.append(dev["g"])
    return out, n


def server_geometry(specs):
    """The tile's static g of every holding v1 kind at each facing f, as the server makes it for the devices of real
    blueprints (N-5b; integration 3.8; v1's generator in its three sizes): sc - where it holds each slot's body less the
    anchor cell's floor centre, [dx, dy, dz, yaw], world axes; ax - the centroid of sc for a kind of many places (no v1 kind
    has a hub, gut, spire or wheel centre). One g a kind and facing whatever the hive (ODD_LAYOUTS); main() holds generator
    v2's own hive against it."""
    from sentient.hollow import devices as HD
    HD.load_kinds()
    out = {}
    for k, sp in specs.items():
        K = HD.KINDS.get(k)
        if not sp["live"] or not sp["slots"] or K is None:
            continue
        per = {}
        for f, gs in sorted(v1_layouts().get(k, {}).items()):
            per[f] = gs[0]
            ODD_LAYOUTS.extend("%s f%s %s" % (k, f, g) for g in gs[1:])
        out[k] = per
    return out


def v1_layouts():
    """blueprint_layouts of v1's generator, its three sizes (made once)"""
    if not hasattr(v1_layouts, "got"):
        from sentient.hollow.hive_gen import build_hive
        v1_layouts.got, v1_layouts.n = blueprint_layouts([(1, size, build_hive(4242, "labor", size)) for size in ("small", "medium", "large")])
    return v1_layouts.got


def v2_layouts(geo):
    """generator v2's small hive held against the layouts the browser is shown (geo): how many devices, the odd ones"""
    from sentient.hollow.hive_gen2 import build_hive2
    got, n = blueprint_layouts([(2, "small", build_hive2(7, "harvest", "small", blocks=False))])
    ODD_LAYOUTS.extend("%s f%s %s (generator v2)" % (k, f, g) for k in geo for f in "0123" for g in got.get(k, {}).get(f, ["none"]) if g != geo[k].get(f))
    return n


''' + s[i1:]

rep("""                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=tmp) for mode in ("all", "heap", "people")}
        outs = {}
""", """                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=tmp) for mode in ("all", "heap", "people")}
        nv2 = v2_layouts(data["geo"])            # (this process idle otherwise: generator v2's hive built beside the runs)
        outs = {}
""")
rep("""        res["heap"] = outs["heap"].get("steady")
""", """        res["layouts"] = {"v1": v1_layouts.n, "v2": nv2}
        res["heap"] = outs["heap"].get("steady")
""")

# ---- the checks
rep("""        check(not O["seats"], "... its own seats where the server holds her (the kind's seats against g.sc, the I-6 agreement: worst %.4f m, %.4f rad; %s)"
              % (O["worstSeat"], O["worstYaw"], O["seats"][:4]))
""", """        check(not ODD_LAYOUTS and min(res["layouts"].values()) > 100, "... that g one a kind and facing on every device of real blueprints (Devices.make: "
              "%(v1)d of v1's hives in three sizes, %(v2)d of generator v2's small one, turned four ways)" % res["layouts"] + " (%s)" % ODD_LAYOUTS[:3])
        check(not O["seats"], "... its own seats where the server holds her there (the kind's seats against g.sc, the I-6 agreement: worst %.4f m, %.4f rad; %s)"
              % (O["worstSeat"], O["worstYaw"], O["seats"][:4]))
""")
rep("""    Cn = res.get("contract")
""", """    Cd = res.get("crowd")
    if not bad("the crowd at the devices", Cd):
        check(Cd["n"] == 80 and Cd["slots"] == 96 and not Cd["off"] and not Cd["errs"], "the hub's crowd: the stand-in of every slot drawn where the server "
              "holds her, with the tile it sends today (no g) and with its g (%d slots; worst %.4f m, %.4f rad; %s; %s)"
              % (Cd["slots"], Cd["worst"], Cd["worstYaw"], Cd["off"][:4], Cd["errs"][:3]))
    Cn = res.get("contract")
""")
open(p, "w", encoding="utf-8").write(s)
