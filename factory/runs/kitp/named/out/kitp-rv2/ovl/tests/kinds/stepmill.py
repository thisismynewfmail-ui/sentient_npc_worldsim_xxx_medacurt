"""Endless Stair (WP-D1.4): torque by who climbs and how, a spent woman's stall, the jam with six women aboard (the trap rule,
audit F6), the crown on every way out, the rail, the restart that waits for a kindness."""
import math
import os

from sentient.hollow import economy as ECO
from sentient.hollow.dev_stepmill import NIP, RISE_MS, STEP_M
from sentient.hollow.devices import DIRS
from sentient.items import items as I

TORQUE, HEAT = 0.15, 0.04


def _pulse(bed, her, t):
    her.pin(resist=1.0)


def _collapse(bed, her, t):
    her.set(energy=0.07 if t < 5 else 0.5)


def _still(bed, her, t):
    if int(t) == 3:
        bed.act("stopstall", slot=her.slot)
    elif int(t) == 8:
        bed.k.place(bed.dev, her.slot)["still"] = None


def _beside(bed, her, t):
    if int(t) == 0 and not bed.dev["occ"][her.slot ^ 1]:
        bed.put("rested", slot=her.slot ^ 1)
    her.pin(resist=0.0)
    her.set(energy=0.9, fear=0.0, outgoing=1.0, kind=1.0)


REACH = {"pulse": _pulse, "resist": _pulse, "collapse": _collapse, "slump": _collapse, "stilled": _still, "moved": _still,
         "instep": _beside, "whisper": _beside,
         "stumble": lambda bed, her, t: her.set(energy=0.2, strain=0.5),
         "count": lambda bed, her, t: her.set(fear=0.0, disciplined=1.0, intellectual=1.0),
         "despair": lambda bed, her, t: her.set(hope=0.0, sadness=1.0, fear=0.2)}


def _units(bed, women):
    return sum((0.7 + 0.3 * min(1.0, h.med.get("tone", 0.8))) for h in women)


def _run(bed, secs):
    """secs of the hive, her energy and her legs kept fresh (a whole shift at full pace is under six game hours)."""
    for _ in range(int(secs // 50) + 1):
        for _, nid in bed.D.occupants(bed.dev):
            n = bed.H.s.npcs.active[nid]
            n.body.energy = 0.9
            n.d["med"]["strain"] = min(0.1, n.d["med"].get("strain", 0.0))
        bed.run(min(50, secs))
        secs -= 50
        if secs <= 0:
            break


def checks(ctx):
    k = ctx.k
    # ---- the torque: 0.15 a climber x her muscle x the crown's hold x how hard she climbs
    bed = ctx.bed(mind=False)
    six = bed.fill("rested")
    for h in six:
        h.pin(resist=0.0)
    _run(bed, 200)
    ctx.near("torque of six willing climbers", bed.line("torque"), TORQUE * _units(bed, six), rel=0.02)
    ctx.near("the drum turns at the hive's speed", bed.dev["st"]["w"], 0.9, rel=0.02)
    six[0].med["tone"], six[1].med["tone"] = 0.0, 1.0
    _run(bed, 150)
    ctx.near("a wasted leg gives 0.7 of a climber, a hard one 1.0", bed.line("torque"), TORQUE * _units(bed, six), rel=0.02)
    bed = ctx.bed(mind=False)
    six = bed.fill("rested")
    for h in six:
        h.pin(resist=1.0)
    _run(bed, 200)
    ctx.near("six who drag their heels give 0.4 of it", bed.line("torque"), TORQUE * 0.4 * _units(bed, six), rel=0.03)
    # ---- a stopped stall: hers stands, the others climb on
    for h in six:
        h.pin(resist=0.0)
    for h in six:
        h.pin(resist=0.0)
    bed.run(10)
    got = bed.act("stopstall", slot=2)
    s0, e0 = six[2].med.get("strain", 0.0), k.place(bed.dev, 2)["steps"]
    ctx.check(got.ok and bed.dev["st"]["stall"] == 4 and bed.snap(six[2])["sp"] == 0.0 and bed.snap(six[1])["sp"] > 0.17,
              "stopping her stall stops hers alone (bits %s, her pace %s, her neighbour's %s)" % (bed.dev["st"]["stall"], bed.snap(six[2]).get("sp"), bed.snap(six[1]).get("sp")))
    bed.run(20)
    ctx.check(six[2].med.get("strain", 0.0) == s0 and k.place(bed.dev, 2)["steps"] == e0, "a stopped stall takes nothing of her")
    ctx.check("restart" not in bed.open_chores() and not bed.do("restart"), "the hive does not undo it at once")
    bed.run(30)
    ctx.check("restart" in bed.open_chores() and bed.do("restart") and bed.dev["st"]["stall"] in (0, 4) and not k.look(bed.dev, 2)["still"],
              "half a game hour later a Wright lets her stall go again")
    # ---- each hand-stopped stall by its own clock: one that has stood long enough does not take a fresh one with it
    bed = ctx.bed(mind=False)
    bed.fill("rested")
    bed.run(5)
    bed.act("stopstall", slot=0)
    bed.run(26)
    bed.act("stopstall", slot=3)
    did = bed.do("restart")
    a, b = k.look(bed.dev, 0)["still"], k.look(bed.dev, 3)["still"]
    ctx.check(did and a is None and b == "hand" and "restart" not in bed.open_chores(), "a restart lets go the stall that has stood, not the one stopped a moment ago (%s, %s)" % (a, b))
    bed.run(26)
    ctx.check(bed.do("restart") and not k.look(bed.dev, 3)["still"], "and that one half a game hour after its own stop")
    # ---- six women, six paces: hers is hers, on the tile and in her gait
    bed = ctx.bed(mind=False)
    six = bed.fill("rested")
    for i, h in enumerate(six):
        h.pin(resist=1.0 if i == 1 else 0.0)
    bed.run(20)
    c, sp = bed.dev["st"]["c"], [bed.snap(h)["sp"] for h in six[:3]]
    ctx.check(c // 10 % 10 == 4 and c % 10 == 9 and c // 100 % 10 == 9 and sp[1] < 0.5 * sp[0] and abs(sp[0] - sp[2]) < 0.011, "she who drags her heels goes slower than her neighbours (st.c %06d, %s m/s)" % (c, sp))
    # ---- salve helps at every strain, in the world and out of it (the cap is no reason to refuse it)
    for out in (False, True):
        for s in (0.3, 0.54, 0.58, 0.6):
            bed = ctx.bed(mind=False).equip()
            her = bed.put("rested", out=out)
            if out:
                bed.far(1)
                her.sm.setdefault("med", {})["strain"] = s
            else:
                bed.run(1)
                her.set(strain=s)
            got = bed.act("salve", slot=her.slot)
            ctx.check(got.ok and her.med["strain"] < s - 0.02, "salve at strain %.2f%s: %.3f (%s)" % (s, " out of the world" if out else "", her.med["strain"], got.code))
    # ---- the trap rule: the jam with six women aboard
    bed = ctx.bed(mind=False)
    six = bed.fill("rested")
    for h in six:
        h.pin(resist=0.0)
    end = [h.ah.get("end_t") for h in six]
    _run(bed, 50)
    bed.H.s.player.inv.add(I.make("iron_knife", 1))
    got = bed.act("jam")
    ctx.check(got.ok and bed.dev["st"]["jam"] == 1 and bed.fx("hollow_jam"), "the drum is wedged with six women on it (%s)" % (got.code,))
    # the sparks come off the nip of the wheels, whichever way the drum is turned: beside place 6, on the drum's side of the axle
    f0, spots = bed.dev.get("f", 0), []
    for f in range(4):
        bed.dev["f"] = f
        n = len(bed.fx("hollow_jam"))
        bed.k.do_jam(bed.H, bed.hive, bed.dev, None, None, None, None)
        at, last = bed.fx("hollow_jam")[n]["pos"], bed.k.body_at(dict(bed.dev, sc=None), 5)[0]
        right = (-DIRS[f][1], DIRS[f][0])
        spots.append((round(math.hypot(at[0] - last[0], at[2] - last[2]), 2), round((at[0] - last[0]) * right[0] + (at[2] - last[2]) * right[1], 2)))
    bed.dev["f"] = f0
    ctx.check(len(set(spots)) == 1 and abs(spots[0][0] - math.hypot(2.14, 0.82)) < 0.02 and abs(spots[0][1] + 2.14) < 0.02,
              "the wedge's sparks fly where ring and idler meet, at every facing (%s: m from place 6, m toward the drum)" % spots)
    bed.run(6)
    ctx.check(bed.dev["st"]["w"] < 0.01 and all(bed.snap(h)["sp"] == 0.0 for h in six), "a wedged drum is at rest within 6 s (%.4f)" % bed.dev["st"]["w"])
    ctx.check([h.ah.get("end_t") for h in six] == end, "the wedge lengthens nobody's session")
    offers = {v for v, _ in bed.offers(0)}
    ctx.check("crown" in offers and "free" not in offers, "on a wedged drum the crown can be prised off at once (%s)" % sorted(offers))
    ctx.check(bed.act("crown", slot=0).ok and bed.act("free", slot=0).ok and not six[0].held, "crown, then down: she is out of a wedged stair")
    ctx.check(bed.release(six[1]) and not six[1].held, "the whole release sequence works on a wedged drum")
    _run(bed, 60)
    ctx.check(bed.line("torque") < 0.3, "the belts stop: torque %.2f < 0.30" % bed.line("torque"))
    ctx.check(not k.unjam(bed.H, bed.hive, bed.dev, by="p"), "the player's hand cannot start it")
    ctx.check(bed.do("unjam") and not bed.dev["st"]["jam"], "a Wright draws the wedge")
    _run(bed, 80)
    ctx.check(bed.line("torque") > 0.3 and bed.dev["st"]["w"] > 0.5, "and the four who are left turn it again (torque %.2f)" % bed.line("torque"))
    # ---- a woman without her crown is never driven
    bed.act("stopstall", slot=3)
    bed.act("crown", slot=3)
    _run(bed, 60)
    ctx.check("restart" not in bed.open_chores() and k.look(bed.dev, 3)["still"] == "hand", "no hand starts a stall under a bare head")
    # ... nor if it came off on a wedged drum while nobody saw her, and the wedge is drawn afterwards
    bed = ctx.bed(mind=False).equip()
    her = bed.put("rested")
    bed.run(3)
    bed.leave(her)
    bed.act("jam")
    bed.far(3)
    ok = bed.act("crown", slot=her.slot).ok and bed.do("unjam")
    n0, s0 = k.look(bed.dev, her.slot)["steps"], her.med.get("strain", 0.0)
    bed.far(50, 5)
    bed.come(her)
    bed.run(10)
    ctx.check(ok and k.look(bed.dev, her.slot)["steps"] == n0 and her.med.get("strain", 0.0) == s0 and bed.snap(her)["sp"] == 0.0,
              "crown off on a wedged drum out of the world: no step and no strain once it turns again")
    # ---- what the panel says is why: wedged, broken, at rest, sparing her
    said = {}
    for why in ("jam", "broken", "off", "ease", "run"):
        bed = ctx.bed(mind=False).equip()
        her = bed.put("rested")
        her.pin(resist=0.0)
        bed.run(3)
        if why == "jam":
            bed.act("jam")
        elif why == "broken":
            bed.dev["broken"] = True
        elif why == "off":
            bed.dev["st"]["on"] = False
        elif why == "ease":
            her.ah["ease"] = "blood"
        v = k.vals(bed.H, bed.hive, bed.dev, her.slot, her.n, None)
        said[why] = v["word"]
        ctx.check(v["jam"] == (why == "jam") and (v["climb"] > 0) == (why == "run"), "%s: jam %s, climb %.1f" % (why, v["jam"], v["climb"]))
    ctx.check(len(set(said.values())) == 5 and "wedged" in said["jam"] and "sparing" in said["ease"] and "wedged" not in said["off"] + said["broken"],
              "five causes, five sentences %s" % said)
    # ---- what a save has spoilt heals
    for junk in (None, "x", 5, {}, [None], ["a", 3], [{}], [{"still": 3, "e": "x", "steps": "q", "still_t": None}] * 2):
        bed = ctx.bed(mind=False)
        a, b = bed.put("rested"), bed.put("rested", slot=1, out=True)
        bed.run(2)
        bed.dev["proc"].update(s=junk, fit="x", idle_n=None, cover_t="x", restart_t="x")
        try:
            v = k.vals(bed.H, bed.hive, bed.dev, 0, a.n, None)
            bed.run(5)
            bed.far(20)
            why = "" if isinstance(v["steps"], str) and bed.dev["st"]["w"] > 0.1 and len(bed.dev["proc"]["s"]) >= 2 else "st %s" % bed.dev["st"]
        except Exception as e:
            why = "%s: %s" % (type(e).__name__, e)
        ctx.check(not why, "a stall record of %.40r heals %s" % (junk, why))
    # ---- the gear box shows what was done to it: the lid up, the wheel out of mesh, the lamp dark; and it passes
    bed = ctx.bed(mind=False).equip()
    bed.fill("rested")
    bed.run(3)
    seen = [bed.dev["st"]["box"]]
    for v in ("cover", "slip", "cell"):
        bed.wait(5)
        got = bed.act(v)
        ctx.check(got.ok, "%s is done (%s %s)" % (v, got.code, got.text))
        bed.run(4)
        seen.append(bed.dev["st"]["box"])
    ctx.check(seen == [0, 1, 3, 7] and not bed.act("cell").ok, "the gear box shows it: %s, and an empty lamp gives no second cell" % seen)
    _run(bed, 340)
    ctx.check(bed.dev["st"]["box"] == 0, "hours later the shaft is in mesh, the lid down, the lamp lit (%s)" % bed.dev["st"]["box"])
    # ---- the rail's words count the shoulders there are
    words = []
    for n in (0, 1, 6):
        bed = ctx.bed(mind=False)
        if n:
            bed.fill("rested", n=n)
        words.append(bed.act("guide").text)
    ctx.check("shoulders" not in words[0] and "Her shoulders" in words[1] and "Six pairs" in words[2], "the rail set true, over nobody, one and six: %s" % words)
    # ---- spent: her stall stops at 0.08; driven up again at 0.35
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    her.set(energy=0.081)
    bed.run(12)
    ctx.check(k.look(bed.dev, her.slot)["still"] == "slump" and her.body.energy > 0.05, "spent at %.3f, her step has stopped under her" % her.body.energy)
    ctx.check("restart" not in bed.open_chores(), "nobody restarts a spent woman's stall")
    her.set(energy=0.4)
    bed.run(3)
    ctx.check(not k.look(bed.dev, her.slot)["still"], "rested to 0.40, the crown drives her up again")
    # ---- her heels are heard
    her.pin(resist=1.0)
    n0 = len([e for e in bed.events if e[2] == "pulse"])
    bed.run(60)
    n = len([e for e in bed.events if e[2] == "pulse"]) - n0
    ctx.check(3 <= n <= 8, "a minute of dragging her heels is punished %d times (one in 8 s at most)" % n)
    # ---- the rail set true spares her
    a, b = ctx.beds(2, mind=False)
    for x in (a, b):
        x.put("rested").pin(resist=0.0)
    b.dev["proc"]["fit"] = 1.0
    a.run(100), b.run(100)
    sa, sb = (x.D.occupants(x.dev)[0][1] for x in (a, b))
    ga, gb = (x.H.s.npcs.active[i].d["med"]["strain"] for x, i in ((a, sa), (b, sb)))
    ctx.near("a true rail spares 15 % of the strain", gb / ga, 0.85, rel=0.02)
    # ---- the crown comes off on every way out, a dead or broken drum included (Devices._crown_off), and nothing drove her
    for way in ctx.WAYS:
        if way == "transfer":
            continue
        bed = ctx.bed(mind=False, others=ctx.CARE)
        her = bed.put("rested")
        bed.run(2)
        had = bool(her.n.d.get("crown"))
        out = bed.let_out(her, way)
        d = her.n.d if her.n is not None else (her.rec or {})
        ctx.check(had and out and not d.get("crown") and k.look(bed.dev, 0)["steps"] == 0.0, "let out by %s: she is off the stair, no crown on her" % way)
    # ---- set down without the layout's cells it holds them where the layout would (hive2/deck3.py `mill`, to scale)
    off = 0.0
    for f, turn in ((3, lambda x, z: (x, z)), (0, lambda x, z: (-z, x)), (1, lambda x, z: (-x, -z)), (2, lambda x, z: (z, -x))):
        dev = {"a": [0, 0, 0], "f": f}
        for i in range(6):
            x, z = turn(i - 6, -1)                              # (the layout's: the axle's block at 45, 17, facing west; she at 39 + i, 16)
            laid = dict(dev, sc=[[x, 0, z, (f + 3) % 4]] * 6)
            (p, yaw), (q, yaw2) = k.body_at(dev, i), k.body_at(laid, i)
            off = max(off, abs(yaw - yaw2), *(abs(u - v) for u, v in zip(p, q)))
    ctx.check(off < 1e-9, "without the layout's cells she stands where the layout would put her (off by %.3f)" % off)
    # ---- the pawl, the shaft
    bed = ctx.bed(mind=False)
    bed.fill("rested")
    _run(bed, 100)
    bed.effect("slip")
    _run(bed, 100)
    ctx.check(bed.line("torque") < 0.05 and ECO.running(bed.dev), "with the shaft unshipped they climb for nothing (torque %.2f)" % bed.line("torque"))
    # ---- a hidden player's deeds raise nothing, nor later, when the hive finds and mends them (F-6); a seen player's do
    for shown in (True, False):
        bed = ctx.bed(mind=False).equip()
        bed.fill("rested")
        bed.H.s.player.gamemode = "survival" if shown else "creative"
        bed.hive["alarm"], heard, most, did = 0.0, [], 0.0, []
        bed.H.s.npcs.hear_noise = lambda *a, **kw: heard.append(a)
        did += bed.sequence("unship", wait=90.0)
        for v, slot in (("stopstall", 4), ("crown", 4), ("free", 4), ("cams", None), ("bolts", None), ("cell", None), ("jam", None)):
            got = bed.act(v, slot=slot)
            did += [v] if got.ok else ["(%s: %s)" % (v, got.code)]
            most = max(most, bed.hive["alarm"])
        sab = sorted(bed.dev.get("sab") or ())
        bed.hive["alarm"] = 0.0
        mended = bed.do("unjam")
        for _ in range(10):                                # (what the hive finds, it finds now)
            bed.run(30)
            most = max(most, bed.hive["alarm"])
        text = "%s: alarm %.2f, %d noises, on record %s" % (", ".join(did), most, len(heard), sab)
        ctx.check(mended and {"cover", "slip", "stopstall", "crown", "free", "cams", "bolts", "cell", "jam"} <= set(did), "all of them done by %s player (%s)" % (
            "a seen" if shown else "a hidden", text))
        if shown:
            ctx.check(most > 0.0 and heard and "jam" in sab, "the hive notices a seen player's (%s)" % text)
        else:
            ctx.check(most == 0.0 and not heard and not sab, "and nothing of a hidden player's, then or later (%s)" % text)
    # ---- its body in the browser: the wheels mesh for ever, every segment at its own pace, the works show what was done to them
    r = ctx.node(CLIENT, {"three": "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "web", "lib", "three.module.min.js"))})
    if r is not None:
        ctx.check(r["moved"] > 1 and max(r["mesh"]) < 0.02, "ring, idler and shaft: a tooth always over a gap, after 0 to 1000 m of climb (off by %s of a tooth)" % r["mesh"])
        ctx.check(r["wrap"] < 1e-6, "nothing jumps where the count of teeth begins again (%.7f rad)" % r["wrap"])
        ctx.check(abs(r["paces"][1] / r["paces"][0] - 4 / 9) < 0.02 and r["paces"][2] < 1e-6 and r["sp"][1] < 0.5 * r["sp"][0], "her segment and her gait at her own pace, a stopped one at none (%s, %s m/s)" % (r["paces"], r["sp"]))
        ctx.check(r["wedge"] == [0, 1] and r["wedgeAt"] < 0.75 and r["stood"] < 1e-4, "the wedge is there when it is jammed, at the nip, and the drum stands (%s, %.2f m, %.5f)" % (r["wedge"], r["wedgeAt"], r["stood"]))
        ctx.check(r["lid"][0] < 0.01 and r["lid"][1] > 1.5 and r["out"][0] < 0.001 and r["out"][1] > 0.14, "the cover stands up and the shaft's wheel is drawn out of mesh (%s rad, %s m)" % (r["lid"], r["out"]))
        ctx.check(r["lamp"][0] > 0.5 and r["lamp"][1] < 0.05, "the gear lamp goes dark when its cell is taken (%s)" % r["lamp"])
        ctx.check(r["dark"] < 1e-4, "without power it stands (%.5f)" % r["dark"])
        ctx.check(math.hypot(r["nip"][0] - NIP[0], r["nip"][1] - NIP[1], r["nip"][2] + NIP[2]) < 0.02, "the server's sparks fly where the wheels meet (%s)" % r["nip"])
        ctx.check(abs(r["pitch"] - STEP_M) < 0.001 and abs(r["pace"] - RISE_MS) < 1e-9, "the panel counts the steps that are drawn (%.4f m apart, %.2f m/s)" % (r["pitch"], r["pace"]))
    return ctx.results


# the kind's own build() and frame() on plain meshes: no renderer, no page
CLIENT = """
const THREE = await import(DATA.three), mod = await import('./js/hollow/kind_stepmill.js'), K = mod.default, W = mod.WHEELS, { DRUM } = await import('./js/hollow/pose_stepmill.js'), TAU = Math.PI * 2;
const mat = new Proxy({}, { get: (t, k) => (k === 'mv' ? () => mat : mat) });
const mesh = (g, m, dv, to) => { const o = new THREE.Mesh(g); o.userData.dv = dv; to.add(o); return o; };
const D = { S: { g: {}, m: mat }, _m: new THREE.Matrix4(), _col: new THREE.Color(), _raise() {}, _model() {}, _nearGroup: (v, to) => { const g = new THREE.Group(); to.add(g); return g; }, _mesh: mesh, _farGeo() {},
  _inst(g, m, dv, n, to, col) { const o = new THREE.InstancedMesh(g, undefined, n); if (col) o.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); to.add(o); return o; } };
const make = (st, pw = 1) => { const dev = { st: Object.assign({}, K.demo.st, st), occ: [1, 2, 3, 4, 5, 6], cfg: {}, u: { uLL: {}, uGlowC: {} }, seed: 7, pw, glowK: 1, oy: 0 }, v = { grp: new THREE.Group(), gdv: { uI: 0 } }; K.build(D, dev, v); return [dev, v]; };
let t = 0;
const run = (dev, v, s) => { for (let k = 0; k < s * 20; k++) { t += 0.05; K.frame(D, dev, v, { t, dt: 0.05, full: true, occ: [] }); } };
const turn = (M) => Math.atan2(M.elements[6], M.elements[5]), part = (x) => Math.abs(x - Math.round(x));
// the place in a tooth of each wheel where two of them touch (0: a tooth, half: a gap): together they make a half
const off = (v) => { const r = turn(v.bones[0]), i = turn(v.bones[1]), s = turn(v.bones[2]);
  return Math.max(part((W.cA - W.ARC0 + r) * W.RT / TAU + (W.cA + Math.PI - W.A_IDL + i) * W.IT / TAU - 0.5), part((W.cB - W.A_IDL + i) * W.IT / TAU + (W.cB + Math.PI - W.A_SH + s) * W.ST / TAU - 0.5)); };
const out = {}, [dev, v] = make({});
run(dev, v, 6); const g0 = v.g[0]; run(dev, v, 20); out.moved = v.g[0] - g0;
out.mesh = [0, 1, 16, 64, 333, 1000].map((m) => { v.g[0] = m / (TAU * DRUM.r) * W.RT % W.ROUND; run(dev, v, 0.15); return +off(v).toFixed(4); });
v.g[0] = 0; v.s[0] = 0; const still = { ...dev, st: { ...dev.st, w: 0 } }; run(still, v, 0.05); const a = [turn(v.bones[0]) , turn(v.bones[1]), turn(v.bones[2])]; v.g[0] = W.ROUND - 1e-9; v.s[0] = 0; run(still, v, 0.05);
out.wrap = Math.max(...a.map((x, i) => i === 0 ? part((x - turn(v.bones[0])) * W.RT / TAU) : Math.abs(Math.sin(x - turn(v.bones[i])))));
{ const [d, u] = make({ c: 999049, stall: 4, w: 0.8 }); run(d, u, 25); out.paces = [u.w[0], u.w[1], u.w[2]].map((x) => +x.toFixed(4)); out.sp = [0, 1].map((s) => { const o = {}; K.hx(D, d, u, s, o); return +o.sp.toFixed(3); }); }
{ const [d, u] = make({}); run(d, u, 4); const has = () => (Math.abs(u.bones[3].elements[0]) > 0.5 ? 1 : 0), w0 = has(), lid = [turn(u.bonesC[0])], sx = [Math.abs(u.bones[2].elements[12] - u.bones[1].elements[12])], lamp = [u.lampU.uI];
  d.st = { ...d.st, jam: 1, w: 0 }; K.onFx(D, d, u, { kind: 'hollow_jam' }); run(d, u, 8); out.wedge = [w0, has()]; out.stood = u.s[0];
  const e = u.bones[3].elements; out.nip = [1 + (W.AZ + Math.cos(W.cA) * W.RING), W.AY + Math.sin(W.cA) * W.RING, -1 - W.x]; out.wedgeAt = Math.hypot(e[13] - out.nip[1], e[14] - (out.nip[0] - 1));
  // (and it is drawn there: every vertex of the claw hangs on the wedge's own bone)
  const k = u.works.geometry.attributes.aK.array; if (!k.includes(3) || !k.includes(4)) out.wedge = [w0, -1];
  d.st = { ...d.st, jam: 0, box: 7 }; run(d, u, 8); lid.push(turn(u.bonesC[0])); sx.push(Math.abs(u.bones[2].elements[12] - u.bones[1].elements[12])); lamp.push(u.lampU.uI); Object.assign(out, { lid, out: sx, lamp }); }
{ const [d, u] = make({}, 0); run(d, u, 10); out.dark = u.s[0]; }
out.pitch = TAU * DRUM.r / DRUM.pads; out.pace = mod.PACE;
console.log(JSON.stringify(out));
"""
