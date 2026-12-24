"""The Consoler (WP-D5.2): what is its alone - the comfort's rates and floor, her refusal, whose voice it is, the song, the
ends that only ever fall, the reed, the hive putting it back."""
from sentient.hollow import dev_consoler as DC
from sentient.hollow import panel as P
from sentient.hollow import panel_math as PM

GH = 50.0


def _kin_voice(bed, her, name="Anna", kin="sister", nid=None):
    """Somebody she loves, held in this hive, her voice kept by the Echo Cistern, and a reed of it in the bank."""
    a = bed.woman("rested")
    sm = bed.H.s.npcs.index[a.nid]
    sm["first"] = name
    sm["taken"] = {"hive": bed.hive["id"], "stage": "held", "voice": True, "dev": bed.dev["id"], "slot": 0}
    her.n.mind.rel[a.nid] = {"like": 0.9, "kin": kin}
    if bed.stock("voices") < 3:
        bed.stock("voices", 3.0)
    s = (bed.dev.get("proc") or {}).get("s")
    if s:
        s["asked"] = False
    return a


def _tune(bed, off=0.0):
    """The three stops of the reeds, read off the machine as a careful player would (off: how far wrong)."""
    H, dev = bed.H, bed.dev
    want = P.clue_st(H, bed.hive, dev)["reeds"]
    return [min(1.0, max(0.0, t + (off if t < 0.5 else -off))) for t in want]


def _tick(bed, her, dtc, turn=0.0):
    """One second of the machine alone upon her, dtc clock seconds of it: (fear, stress, hush) it took or gave."""
    med = her.med
    her.ah["turn"] = turn
    a = (her.feel("fear"), her.n.mind.stress, med.get("hush", 0.0))
    bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, dtc, bed.now)
    return a[0] - her.feel("fear"), a[1] - her.n.mind.stress, med["hush"] - a[2]


def _voice(bed, her, t):
    if t < 1:
        _kin_voice(bed, her)


def _once(verb, **kw):
    def go(bed, her, t):
        if 8 <= t < 9 or verb == "speak" and 8 <= t < 20:
            bed.act(verb, 0 if verb == "speak" else None, **kw)
    return go


def _feel(**kw):
    return lambda bed, her, t: her.set(**kw)


REACH = {
    "voice": _voice, "hand": lambda bed, her, t: None, "lifted": lambda bed, her, t: her.set(turn=1.0 if t > 12 else 0.0),
    "still": _once("silence"), "song": lambda bed, her, t: bed.act("song", None, _tune(bed)) if 8 <= t < 9 else None,
    "phrase": _once("speak", arg="help"),
    "rigid": _feel(fear=0.75, sadness=0.0, anger=0.1), "turn": _feel(anger=1.0, fear=0.15, sadness=0.0),
    "lean": _feel(fear=0.95, anger=0.0, sadness=0.0), "weep": _feel(sadness=1.0, grief=1.0, hope=0.0, fear=0.3, anger=0.0),
    "listen": _feel(curiosity=1.0, fear=0.2, sadness=0.0, anger=0.0), "ask": _feel(fear=0.05, sadness=0.0, anger=0.0),
    "verb:reed": lambda bed, her, t: bed.tray("voices", 1.0) if t < 1 else None,
    "verb:song": lambda bed, her, t: bed.act("song", None, _tune(bed)) if 3 <= t < 4 else None,
}


# The real device round real women, in Node: every corner of every bone of its near arm, hand and cuff against every limb of
# her body, at five heights and two builds, with its hand down, up and on the way between them.  DATA.steps: what happens to her
# one after the other, [her mode, how hard she pulls, st.hand, frames of 0.05 s, how many of the first are each looked at,
# a noise that makes her start at its beginning]: startled she may come nearer than a centimetre, never into it
CLEAR = r"""
class G2 { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return this.createImageData(w, h); }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = this.height = 1; } getContext() { return this.g || (this.g = new Proxy(new G2(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const T3 = (await import('./js/hollow/biomech.js')).V3([0, 0, 0]).constructor, P = await import('./js/person.js');
(await import('./js/reg.js')).setReg({ clothes: {} });
const { DeviceVisuals, kindMeta } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const THREE = await import(DATA.three), H = 192, Y = 40, X = 8, idx = ((X << 4) | X) * H, M = kindMeta('consoler');
const chunk = { cx: 0, cz: 0, H, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} };
for (let i = 0; i < 256; i++) chunk.ids[i * H + Y - 1] = 1;
const tile = { type: 'hdev', kind: 'consoler', dev: 'h1:consoler:1', v: 1, f: 0, occ: ['w0'], pw: 0.9, st: M.demo.st, cfg: {} };
chunk.ids[idx + Y] = 2; chunk.tiles[String(idx + Y)] = tile;
const inCh = (x, z) => (x >> 4) === 0 && (z >> 4) === 0, i3 = (x, y, z) => (((x & 15) << 4) | (z & 15)) * H + y, map = new Map();
const world = { chunks: new Map([['0,0', chunk]]), listeners: [], chunk: (a, b) => (a || b ? undefined : chunk), get: (x, y, z) => (inCh(x, z) ? chunk.ids[i3(x, y, z)] : -1), getMeta: () => 0,
  getTile: (x, y, z) => (inCh(x, z) ? chunk.tiles[String(i3(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg: { blocks: ['air', 'hollow_deck', 'hdev_consoler'].map((name, id) => ({ id, name, solid: id === 1, shape: 'carpet' })) }, entities: { map },
  admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
D.onChunk(chunk);
const dev = D.devAt(X, Y, X), W0 = new T3(), V = new T3(), Q = new T3(), I = new THREE.Matrix4(), out = [];
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
let n = 0;
for (const h of DATA.heights) for (const x of [{ form: 'slim', fat: 0.2 }, { form: 'classic', fat: 0.6, face: { hips: 1.8, bust: 1.5 } }]) {
  const old = map.get('w0'); if (old) { old.obj.clear(); game.scene.remove(old.obj); old.model.dispose(); }
  const e = { id: 'w0', model: new P.HumanModel(Object.assign({ sex: 'f', age: 28, h, w: 60, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed: 909 }, x)), obj: new THREE.Group(), pos: [0, 0, 0], em: ['fear', 0.8], last: { name: 'Mara', hold: null } };
  e.obj.add(e.model.group); game.scene.add(e.obj); map.set('w0', e);
  for (const [mode, sg, hand, frames, dense, kick] of DATA.steps) {
    dev.st = Object.assign({}, M.demo.st, { hand });
    for (let i = 0; i < frames; i++) {
      const y = D.seatOf(dev, 0, W0), raw = { k: 'consoler', m: mode, sg, sa: 0, at: [X, Y, X], s: 0, f: 0 };
      e.obj.position.copy(W0); e.obj.rotation.y = y || 0; e.last.hold = raw;
      const hold = Object.assign({}, dev.hx ? dev.hx[0] : null, raw, { kick: kick && i < 24 ? kick : null, ka: kick && i < 24 ? i * 0.05 : -1 });
      e.model.holdPlace(hold, 0.05); e.model.update(0.05, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: e.em, hold }, { worldPos: e.obj.position, dist: 4 });
      D.update(0.05, cam);
      if (i >= dense && i % 8) continue;
      game.scene.updateMatrixWorld(true);
      const p = D.S.g.conBones.attributes.position, a = D.S.g.conBones.attributes.aK, pts = [];
      for (let k = 0; k < p.count; k++) { const b = Math.floor(a.getX(k) + 0.5); if (b >= 1 && b <= 20) { V.fromBufferAttribute(p, k).applyMatrix4(dev.vis.bones[b]); pts.push([b, D._toWorld(dev, new T3().copy(V))]); } }
      for (const [name, j] of Object.entries(e.model.j)) for (const o of j.children) {                  // (each limb's own box, its sleeve on it)
        if (!o.isMesh || name === 'head' || name === 'neck' || e.model.skirts.some((k) => k.mesh === o)) continue;
        if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
        const b = o.geometry.boundingBox; I.copy(o.matrixWorld).invert();
        for (const [w, q] of pts) { Q.copy(q).applyMatrix4(I); const d = Math.min(Q.x - b.min.x, b.max.x - Q.x, Q.y - b.min.y, b.max.y - Q.y, Q.z - b.min.z, b.max.z - Q.z) * e.model.s; n++; if (d > (kick ? 0 : -0.01)) out.push([+d.toFixed(4), w, name, h, x.form, mode, hand, i]); }
      }
    }
  }
}
out.sort((a, b) => b[0] - a[0]);
console.log(JSON.stringify({ n, worst: out.slice(0, 3), errors: [...D._errs.keys()], h: dev.vis.s.h }));
"""


def checks(ctx):
    k = ctx.k
    # ---- the rates (the machine's own second upon her: what she forgets by herself is not counted)
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    her.n.mind.stress = 0.8
    f, st, hu = _tick(bed, her, GH)
    ctx.near("an hour of it takes 0.15 off her fear", f, 0.15)
    ctx.near("... and 0.10 off her stress", st, 0.10)
    ctx.near("... and leaves 0.02 of hush in her", hu, 0.02)
    ctx.near("... and 0.02 of the ward call", her.med["calls"]["ward"], 0.02)
    ctx.near("the panel's constant is the row's", PM.CONSOLER_HUSH, ctx.field("med")["hush"]["in"])
    f, st, hu = _tick(bed, her, GH, turn=1.0)
    ctx.near("turned away, half of its comfort reaches her", f, 0.075)
    ctx.near("... and three tenths of its hush", hu, 0.006)
    her.set(fear=0.21)
    _tick(bed, her, GH)
    ctx.near("its comfort stops at a fear of 0.2", her.feel("fear"), 0.2)
    her.set(fear=0.1)
    ctx.near("... and never adds to one under it", _tick(bed, her, GH)[0], 0.0, tol=1e-9)

    # ---- she turns away: the hand lifts and waits
    a, b = ctx.beds(2, mind=False)
    x, y = a.put("rested", fear=0.9), b.put("rested", fear=0.9)
    x.pin(turn=0.0)
    y.pin(turn=1.0)
    a.run(20)
    b.run(20)
    ctx.check(a.dev["st"]["hand"] == 1 and b.dev["st"]["hand"] == 0, "its hand rests on hers, and never on hers who pulls away")
    y.pin(turn=0.0)
    b.run(12)
    ctx.check(b.dev["st"]["hand"] == 1, "... it waits ten seconds and offers it again")

    # ---- whose voice: one she loves, kept here; else its own
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    bed.run(20)
    ctx.check(bed.dev["st"]["vc"] == 0 and "none she loves" in k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["voice_of"],
              "with nobody of hers kept, it hums in its own voice")
    an = _kin_voice(bed, her)
    bed.run(20)
    v = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
    ctx.check(bed.dev["st"]["vc"] == 1 and "sister Anna" in v["voice_of"] and "held here" in v["is_at"],
              "with her sister's voice kept it hums in it, and the panel says whose, and where she is (%s; %s)" % (v["voice_of"], v["is_at"]))
    ctx.check("voice" in her.events, "she knows the voice")
    rum = [r for r in (bed.hive.get("social") or {}).get("rum", {}).values() if r.get("k") == "kin"]
    ctx.check(any(an.nid in (r.get("who") or ()) for r in rum), "... and that is news: a rumour that her sister is held here")
    ctx.near("the reed was drawn from the bank into its throat", bed.dev["tray"].get("voices", 0.0), 1.0)
    got = bed.act("reed")
    ctx.check(got.ok and bed.dev["st"]["vc"] == 0 and bed.dev["tray"].get("voices", 0) < 1, "the voice-reed can be taken: it falls back on its own hum (%s)" % got.text)
    bed.run(GH)
    ctx.check(bed.dev["st"]["vc"] == 0 and not bed.act("reed").ok, "... and no other is grown at once")

    # ---- eased, she is never kept longer: her end falls to the finish the hive would have had
    for verb, arg in (("silence", None), ("lift", None), ("plain", None)):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", fear=0.45)
        bed.run(5)
        due = k.exit_t(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
        got = bed.act(verb, 0 if verb == "lift" else None, arg)
        ctx.check(got.ok and her.ah["end_t"] <= due + 1.0, "%s: her end falls to the finish she had (%.0f s, %.0f)" % (verb, her.ah["end_t"], due))
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    bed.run(5)
    ctx.check(bed.act("silence").ok, "the hum can be silenced")
    f, st, hu = _tick(bed, her, GH)
    ctx.near("silent, it still comforts her", f, 0.15 * (1.0 - DC.SILENT_K))
    ctx.near("... and leaves no hush in her", hu, 0.0, tol=1e-9)

    # ---- the song
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    bed.run(5)
    ctx.check(not bed.act("song", None, _tune(bed, 0.09)).ok, "seven reeds set badly are no song")
    ctx.check(bed.act("song", None, _tune(bed)).ok, "seven reeds set true are a song from her town")
    bed.run(3)
    ctx.check("song" in her.events, "... and she knows it")
    f, st, hu = _tick(bed, her, GH)
    ctx.near("... and she is comforted more than the hive can", f, 0.15 * 1.25)
    ctx.near("... with no hush under a song of hers", hu, 0.0, tol=1e-9)

    # ---- the hive puts everything back once she has gone
    ctx.check(not k.attune(bed.H, bed.hive, bed.dev, bed.unit("wright")), "nobody of the hive changes it while she sits there")
    ctx.check(k.is_eased(bed.dev) and "attune" not in bed.open_chores(), "... and no Wright is called to do it in vain (%s)" % (bed.open_chores(),))
    bed.let_out(her, "freed")
    bed.run(5)
    ctx.check("attune" in bed.open_chores(), "she has gone: a Wright's job is open (%s)" % (bed.open_chores(),))
    ctx.check(not k.attune(bed.H, bed.hive, bed.dev, "p"), "... which a stranger's hand cannot do")
    ctx.check(k.attune(bed.H, bed.hive, bed.dev, bed.unit("wright")) and not k.is_eased(bed.dev), "... and a Wright's does: its own hum again")

    # ---- a packed throat
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    bed.run(10)
    bed.effect("jam")
    m0 = her.med["hush"]
    bed.run(30)
    ctx.check(bed.dev["st"]["hand"] == 0 and bed.dev["st"]["hum"] < 0.05 and her.med["hush"] == m0, "its throat packed, it hums nothing and touches nobody")
    ctx.check(bed.dev["st"]["jam"] is True, "... and its tile says so: the arm hangs still in the air")
    ctx.check(k.restart(bed.H, bed.hive, bed.dev, bed.unit("wright")) and "on" not in bed.dev["st"], "a Wright clears it")
    ctx.check(not bed.dev["st"]["jam"], "... and the tile lets it live again")
    bed.run(30)
    ctx.check(bed.dev["st"]["hand"] == 1 and bed.dev["st"]["hum"] > 0.4, "... and it holds its hand out again")

    # ---- the same comfort out of the world, hers the moment she is back
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    her.n.mind.stress = 0.8
    bed.leave(her)
    bed.far(2 * GH)
    n = bed.H.s.npcs.active.get(her.nid)
    ctx.check(n is None and abs(bed.dev["proc"]["s"]["cf"] - 2 * 0.9) < 1e-6, "two hours beside it unseen: two hours of comfort are due to her")
    bed.come(her)
    her.set(fear=0.9)
    her.n.mind.stress = 0.8
    k.catch_up(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 2 * GH, bed.now)
    ctx.near("back in the world she has the hours' calm (0.9 of 0.30: she turns from it a little)", 0.9 - her.feel("fear"), 0.27)
    ctx.near("... and their ease of mind", 0.8 - her.n.mind.stress, 0.18)
    k.catch_up(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 2 * GH, bed.now)
    ctx.near("... once", 0.9 - her.feel("fear"), 0.27)
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    bed.leave(her)
    bed.far(0.3 * GH)
    bed.come(her)
    her.set(fear=0.9)
    ctx.near("an absence too short to catch up is made good in her first second", _tick(bed, her, 0.0)[0], 0.15 * 0.9 * 0.3)

    # ... and hers too when she is let out or moved on out there, which is how an unwatched session ends
    for way in ("record", "bound", "transfer", "dark", "freed"):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", fear=0.9)
        her.n.mind.stress = 0.8
        bed.leave(her)
        bed.far(GH)
        t0, went = bed.now, bed.let_out(her, way)
        ctx.check(went and her.n is None and her.rec["mind"]["emotions"]["fear"] >= 0.89, "%s: she is out of it, her record untouched" % way)
        ctx.check(list(bed.dev["proc"].get("owed") or {}) == [her.nid], "... what that hour took off her fear is kept under her name (%s)" % (bed.dev["proc"].get("owed"),))
        bed.come(her)
        f0 = her.feel("fear")
        k.work(bed.H, bed.hive, bed.dev, 1.0, t0)
        ctx.near("... and hers when she is back, wherever she is", f0 - her.feel("fear"), 0.15 * 0.9)
        ctx.near("... her ease of mind too", 0.8 - her.n.mind.stress, 0.10 * 0.9)
        k.work(bed.H, bed.hive, bed.dev, 1.0, t0)
        ctx.check(abs(f0 - her.feel("fear") - 0.15 * 0.9) < 1e-6 and "owed" not in bed.dev["proc"], "... once")
    pr = {}
    for i in range(DC.OWED_MAX + 5):
        k._owe(pr, "w%d" % i, 1.0, 0.0)
    ctx.check(len(pr["owed"]) == DC.OWED_MAX and "w0" not in pr["owed"], "it remembers the last %d so" % DC.OWED_MAX)
    ctx.near("time wears it off again", DC.owed_left([1.0, 0.0], 2 * GH), 1.0 - 2 * DC.DUE_WEAR)
    k._settle(bed.H, pr, 100 * GH)
    ctx.check("owed" not in pr, "... all of it, and it is forgotten")

    # ---- what it makes and where it goes: the calm on its tile is the ledger's own; the reed on its tile is the one in its tray
    bed = ctx.bed(mind=False)
    k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
    ctx.check(bed.dev["st"]["calm"] == 0 and bed.dev["st"]["reed"] == 0, "nobody there: no calm goes down its trunk, no reed stands in its throat")
    her = bed.put("rested", fear=0.9)
    _kin_voice(bed, her)
    bed.run(10)
    ctx.near("she sits there: the calm the hive's ledger counts goes down it", bed.dev["st"]["calm"] * ctx.field("makes")["calm"],
             DC.ECO.made(bed.H, bed.hive, bed.dev, "calm", 1.0))
    ctx.check(bed.dev["st"]["calm"] > 0.5 and bed.dev["st"]["reed"] == 1, "... and the kept reed stands in its throat")
    bed.act("reed")
    ctx.check(bed.dev["st"]["reed"] == 0, "... until it is taken")
    her.pin(blood_loss=0.375)
    bed.run(3)
    ctx.check(bed.dev["st"]["calm"] == 0, "her body failing, nothing more goes down it")

    # ---- her body failing: it draws back, and every reading says so
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    _kin_voice(bed, her)
    bed.run(20)
    ctx.check(bed.dev["st"]["hand"] == 1 and bed.dev["st"]["vc"] == 1, "it hums to her in a voice she knows, its hand over hers")
    her.pin(blood_loss=0.375)
    bed.run(3)
    ctx.check(bool(her.ah.get("ease")), "she is failing: the vital floor eases her (%s)" % her.ah.get("ease"))
    m0 = her.med["hush"]
    bed.run(10)
    v, st = k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm), bed.dev["st"]
    ctx.check(her.med["hush"] == m0 and (st["hand"], st["hum"], st["vc"]) == (0, 0.0, 0), "... its hand is back, it is silent, nothing is taught her")
    ctx.check(not any(v[q] for q in ("down", "takes", "hush_rate")) and v["way"]["e"]["deck"] == 0 and v["quiet"] and v["handword"] == "lifted"
              and v["humword"] == "silent" and "failing" in v["word"] and v["left"] == "it is waiting", "... and the panel says so (%s)" % v["word"])
    ctx.check(k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm) == {"hush": 0.0}, "... and so does what is still to come")
    end = her.ah["end_t"]
    ctx.check(bed.act("lift").ok and her.ah["end_t"] <= end, "eased by the player too, she is still never kept longer")
    her.unpin()
    her.set(blood_loss=0.0)
    bed.dev["proc"].pop("lifted")
    bed.run(12)
    ctx.check(not her.ah.get("ease") and bed.dev["st"]["hand"] == 1 and bed.dev["st"]["hum"] > 0.4, "well again: it offers its hand again")
    her.ah["end_t"] = bed.now - 1.0
    ctx.check("time" in k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)["word"], "her time over, the panel says that")

    # ---- a care leaves the hive nothing to find
    bed = ctx.bed(mind=False)
    her = bed.put("rested", fear=0.9)
    bed.run(5)
    ctx.check(bed.act("song", None, _tune(bed)).ok and not any((x or {}).get("lv") for x in (bed.dev.get("sab") or {}).values()),
              "a song of hers is no sabotage: nothing for the hive to find (%s)" % (bed.dev.get("sab"),))

    # ---- a broken save heals
    for bad in (None, [], "x", {"s": {"nid": "w0"}, "vo": "q", "song": float("nan")}):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", fear=0.9)
        bed.dev["proc"] = bad
        k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
        k.bg(bed.H, bed.hive, bed.dev, 0, her.nid, her.sm, 1.0, bed.now)
        bed.run(8)
        ctx.check(bed.dev["st"]["hand"] == 1 and bed.dev["proc"]["s"]["nid"] == her.nid, "a record of %.24r heals: she sits beside it as before" % (bad,))

    good = {"asked": True, "knew": False, "lean": 0.0, "turn": 0.0, "cf": 0.0, "sil": False, "song": 0.0}
    for bad in ({"song": "q"}, {"lean": "x", "turn": None}, {"cf": 1e9}, {"cf": float("nan"), "sil": 3}, {"nid": 7}):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", fear=0.9)
        her.n.mind.stress = 0.8
        bed.dev["proc"] = {"s": dict(good, nid=her.nid, **{q: v for q, v in bad.items() if q != "nid"})}
        bed.dev["proc"]["s"].update(bad)
        bed.dev["proc"]["owed"] = {"w9": "x", "w8": [float("inf"), None]}
        _tick(bed, her, 1.0)
        k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
        s = bed.dev["proc"]["s"]
        ctx.check(s["nid"] == her.nid and all(isinstance(s[q], float) for q in ("lean", "turn", "cf", "song")),
                  "a sitting with %s in it heals at the next beat" % (bad,))
        ctx.check(0.9 - her.feel("fear") <= DC.FEAR_H * DC.DUE_MAX + 0.01, "... and never pays more than a sitting can leave (fear %.2f)" % her.feel("fear"))

    # ---- one reed, one voice
    for bank in (3.0, 0.0):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", fear=0.9)
        a = _kin_voice(bed, her)
        bed.run(5)
        ctx.check(bed.dev["proc"]["reed_of"] == a.nid, "the reed in its throat is Anna's")
        bed.let_out(her, "freed")
        bed.run(3)
        two = bed.put("rested", fear=0.9)
        b = _kin_voice(bed, two, name="Bertha")
        bed.free("voices") if hasattr(bed, "free") else None
        bed.hive["eco"]["stock"]["voices"] = bank
        bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now)
        v = k.vals(bed.H, bed.hive, bed.dev, 0, two.n, two.sm)
        if bank:
            ctx.check(bed.dev["st"]["vc"] == 1 and bed.dev["proc"]["reed_of"] == b.nid and "Bertha" in v["voice_of"],
                      "for another woman the reed is changed for one of her sister's (%s)" % v["voice_of"])
            ctx.near("... Anna's went back to the bank as Bertha's left it", bed.hive["eco"]["stock"]["voices"], bank)
        else:
            ctx.check(bed.dev["st"]["vc"] == 0 and bed.dev["proc"]["reed_of"] == a.nid and "not in its throat" in v["voice_of"],
                      "with no reed to change it for, it hums plainly: never one woman's sister to another (%s)" % v["voice_of"])
        ctx.near("... and there is one reed in its throat", bed.dev["tray"]["voices"], 1.0)

    # ---- nothing grips her
    import os
    from tests.kinds import ROOT
    away = [["endure", 0, 1, 90, 0], ["resist", 1, 0, 90, 40]]        # (she pulls away with its hand over hers, again and again)
    steps = [["endure", 0, 1, 160, 0], ["endure", 0, 0, 160, 0], ["resist", 1, 0, 160, 0], ["calm", 0, 1, 160, 40], ["despair", 0, 1, 160, 0]] + away * 4 + [
        ["resist", 1, 1, 90, 40], ["resist", 1, 0, 90, 40], ["endure", 0, 1, 90, 40], ["struggle", 1, 0, 90, 40], ["listen", 0, 1, 12, 12], ["struggle", 1, 0, 60, 40]]
    for noise in ("scream", "jolt"):                                  # (... and starts at a noise, its hand over hers or just leaving it)
        steps += [[m, 0, hand, n, 40, noise] for m, hand, n in (("calm", 1, 90), ("endure", 0, 60), ("endure", 1, 90), ("talk", 0, 60), ("endure", 1, 90), ("resist", 0, 60))]
    r = ctx.node(CLEAR, {"heights": [1.5, 1.58, 1.67, 1.8, 1.92], "steps": steps, "three": "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js")}, timeout=240)
    if r is not None:
        ctx.check(r["n"] > 1e6 and not r["errors"], "its arm is held against her body in Node (%s corners, errors %s)" % (r["n"], r["errors"]))
        ctx.check(not r["worst"], "no bone of its arm or hand comes within a centimetre of her clothes: down, up, on the way, when she pulls away and when she starts at a noise (%s)" % r["worst"])
    t = ctx.field("body")["touches"]
    ctx.check(t == (("r_forearm", "pressure", 0.1),), "nothing but the loose cuff over her sleeve touches her %s" % (t,))
    ctx.check(DC.where_is(bed.H, bed.hive, "nobody") == "not held here", "a voice whose owner is gone is said to be gone")
    return ctx.results
