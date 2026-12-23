"""WC (my own, focus 3): where the BROWSER draws the wheel's walkers against where the SERVER holds them, with the
browser's real code in Node (the real hub HUB.Hollow, the real DeviceVisuals and Standins - so the kind definitions the
hub really gives the stand-ins, not a null or a hand-made one) and real device records: every dynamo of v1 blueprints
(hive_gen) and of generator v2's plans (hive_gen2), three sizes, two doctrines, four turns, made by Devices.make.
Each device's tile is sent twice: as the server sends it today (Devices.tile through chunk.hdev_tile: no lk, no g) and as
it will be sent once the hand-off lands (Devices.state: with g).  The stand-in figures' world places are read from the
crowd, and DeviceVisuals.seatOf's.  Then a woman out of the world in every other v1 holding kind, for comparison.
Run from a worktree root; writes nothing in it.  Prints per variant: how many slots off by more than 2 cm, the worst."""
import json, math, os, shutil, subprocess, sys, tempfile
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.world import blocks as B
from sentient.world import chunk as CH
from sentient.hollow import devices as D, stamp as ST, hive_gen as G1, hive_gen2 as G2, kindspec as KS

RUN = r"""
const fs = await import('node:fs');
const ROOTDIR = process.argv[2];
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
class Node_ {}
globalThis.Node = Node_;
class El extends Node_ { constructor(tag) { super(); this.tagName = tag; this.childNodes = []; this.style = {}; this.className = ''; }
  appendChild(c) { this.childNodes.push(c); return c; } removeChild(c) { return c; } replaceChildren() {} remove() {} setAttribute() {} addEventListener() {}
  set innerHTML(v) {} get textContent() { return ''; } set textContent(v) {} }
globalThis.document = { createElement: (t) => new El(t), createTextNode: (t) => new El('t'), getElementById: () => new El('div'), querySelectorAll: () => [], addEventListener() {} };
globalThis.window = { innerWidth: 800, innerHeight: 600, addEventListener() {} };
const THREE = await import(ROOTDIR + '/three_plain.mjs');
const HUB = await import(ROOTDIR + '/js/hollow/index.js');
const DATA = JSON.parse(fs.readFileSync(new URL(ROOTDIR + '/data.json'), 'utf8'));
const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
const idOf = (n) => DATA.blocks.findIndex((b) => b && b.name === n);
function world() {
  const chunks = new Map();
  const w = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b),
    ensure(x, z) { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, light: new Uint8Array(256 * H).fill(0x3a) }); return chunks.get(k); },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta() { return 0; }, getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt: () => [3, 10],
    put(x, y, z, id, tile) { const c = w.ensure(x, z), i = idx(x, y, z); c.ids[i] = id; if (tile) c.tiles[String(i)] = tile; return c; } };
  return w;
}
const out = { rows: [], errs: [] };
const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), so = new THREE.Vector3();
for (const c of DATA.cases) for (const wire of ['today', 'v2']) {
  const w = world(), h = {};
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world: w, reg: { blocks: DATA.blocks }, entities: { map: new Map(), apps: new Map() },
    admin: { cut: Infinity, cutAt() { return Infinity; }, active: false }, ui: { find: () => null }, player: { pos: [c.pos[0], c.pos[1], c.pos[2]], dead: false }, link: { send() {} }, audio: null,
    env: { daylight: 1 }, settings: { gameplay: {}, video: {} }, on(ev, fn) { (h[ev] = h[ev] || []).push(fn); return () => {}; } };
  const hub = new HUB.Hollow(game);
  game.hollow = hub;
  const ch = w.put(c.pos[0], c.pos[1], c.pos[2], idOf('hdev_' + c.kind), c[wire]);
  for (const fn of h.chunk || []) fn(ch);
  if (hub.devices && hub.devices.onChunk) hub.devices.onChunk(ch);
  hub.onDeviceState({ t: 'hdev_state', pos: c.pos, tile: JSON.parse(JSON.stringify(c[wire])) });
  const cam = game.camera, d0 = [c.pos[0] + 0.5, c.pos[1] - 1, c.pos[2] + 0.5];
  cam.position.set(d0[0] + 7, d0[1] + 3, d0[2] + 7); cam.lookAt(d0[0], d0[1], d0[2]);
  const key = c.pos.join(',');
  for (let i = 0; i < 30; i++) { NOW += 1 / 60; cam.updateMatrixWorld(); hub.update(1 / 60, cam); }
  const dev = hub.devices.devAt(c.pos[0], c.pos[1], c.pos[2]);
  for (let s = 0; s < c.body.length; s++) {
    const F = hub.standins.figureAt(key, s), r = { tag: c.tag, kind: c.kind, f: c.f, s, wire, want: c.body[s], built: !!(dev && dev.vis), src: hub.standins.drawn.get(key + ':' + s) || null };
    if (F) { F.world.decompose(p, q, sc); r.fig = [p.x, p.y, p.z, 2 * Math.atan2(q.y, q.w)]; }
    if (dev) { const y = hub.devices.seatOf(dev, s, so); r.seat = y === null ? null : [so.x, so.y, so.z, y]; }
    out.rows.push(r);
  }
  for (const e of hub._errs) if (out.errs.length < 8) out.errs.push(String(e).slice(0, 200));
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
"""


def wire_today(dev_tile):
    return CH.hdev_tile(dev_tile)


def main():
    cases = []

    def add(tag, H, hive, spec, to_world, rot):
        dev = H.devices.make(hive, spec, to_world, rot)
        dev["occ"] = ["nobody_%d" % i for i in range(int(dev["slots"]))]
        hive["devices"][dev["id"]] = dev
        # where the server holds a live woman in each place (Kind.body_at with her) - and the record's frames
        n = type("N", (), {"phen": {"height": 1.67}, "id": "x"})()
        body = []
        for i in range(int(dev["slots"])):
            q, yaw = D.KINDS[dev["kind"]].body_at(dev, i, n)
            body.append([q[0], q[1], q[2], yaw])
        cases.append({"tag": tag, "kind": dev["kind"], "pos": dev["a"], "f": dev["f"], "body": body,
                      "today": wire_today(H.devices.tile(hive, dev)), "v2": H.devices.state(hive, dev)})
    for gen in (1, 2):
        for size in ("small", "medium", "large"):
            for doctrine in ("harvest", "labor"):
                plan = G1.build_hive(4242, doctrine, size) if gen == 1 else G2.build_hive2(7, doctrine, size, blocks=False)
                for rot in range(4):
                    H = HS.stand_h()
                    hive = HS._base_record("h%d" % gen, 7, doctrine, size, (1000, 100, 1000))
                    hive["rot"] = rot
                    if gen == 2:
                        hive["gen"] = 2
                    H.hives[hive["id"]] = hive
                    to_world, r_ = ST.transform(hive, plan)
                    seen = set()
                    for spec in plan["devices"]:
                        k = spec["kind"]
                        kc = D.KINDS.get(k)
                        if kc is None or not kc.holds or (k != "dynamo" and (k in seen or gen == 2)):
                            continue
                        seen.add(k)
                        add("v%d %s %s rot%d" % (gen, size, doctrine, rot), H, hive, spec, to_world, r_)
    tmp = tempfile.mkdtemp(prefix="wc_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js")
        target = "file://" + os.path.join(tmp, "three_plain.mjs")
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            for name in os.listdir(os.path.join(ROOT, "web", "js", sub)):
                if name.endswith(".js"):
                    with open(os.path.join(ROOT, "web", "js", sub, name), encoding="utf-8") as f:
                        txt = f.read().replace("from 'three'", "from '%s'" % target)
                    if name == "devices.js" and os.environ.get("WC_SEATS"):      # (the proposed seats, in the copy only)
                        old = "seats: [[-0.9, -3, 0, 0], [0, -3, 0, 0], [0.9, -3, 0, 0]]"
                        assert txt.count(old) == 1
                        txt = txt.replace(old, "seats: [[1, -3, 0, 0], [0, -3, 0, 0], [-1, -3, 0, 0]]")
                    with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                        f.write(txt)
        with open(os.path.join(tmp, "three_plain.mjs"), "w") as f:
            f.write("export * from '%s';\n" % three)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "data.json"), "w") as f:
            json.dump({"blocks": B.client_registry(), "cases": cases}, f)
        with open(os.path.join(tmp, "run.mjs"), "w") as f:
            f.write(RUN)
        r = subprocess.run(["node", os.path.join(tmp, "run.mjs"), "file://" + tmp, os.path.join(tmp, "out.json")], capture_output=True, text=True, timeout=900, cwd=tmp)
        if r.returncode:
            print("NODE FAILED", r.stderr[-3000:], r.stdout[-1000:])
            return 1
        if r.stderr.strip():
            print("node stderr:", r.stderr.strip()[:1500])
        res = json.load(open(os.path.join(tmp, "out.json")))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("cases %d (dynamos %d), rows %d, hub errors %s" % (len(cases), sum(1 for c in cases if c["kind"] == "dynamo"), len(res["rows"]), res["errs"][:3]))
    for what in ("fig", "seat"):
        for wire in ("today", "v2"):
            for group in ("dynamo", "other"):
                rows = [x for x in res["rows"] if x["wire"] == wire and (x["kind"] == "dynamo") == (group == "dynamo")]
                have = [x for x in rows if x.get(what)]
                off = []
                for x in have:
                    d = math.dist(x[what][:3], x["want"][:3])
                    dy = abs(math.atan2(math.sin(x[what][3] - x["want"][3]), math.cos(x[what][3] - x["want"][3])))
                    if d > 0.02 or dy > 0.02:
                        off.append((round(d, 3), round(dy, 3), x["tag"], x["kind"], "f%d" % x["f"], "s%d" % x["s"], [round(v, 2) for v in x[what]], [round(v, 2) for v in x["want"]]))
                by = {}
                for o in off:
                    by.setdefault((o[3], o[5]), []).append(o[0])
                print("%-4s wire=%-5s %-6s: %d of %d read; off by > 2 cm: %d; worst %s; by (kind, slot): %s" % (
                    what, wire, group, len(have), len(rows), len(off), max(off)[:8] if off else None,
                    {k: (len(v), min(v), max(v)) for k, v in sorted(by.items())}))
    src = {}
    for x in res["rows"]:
        src[(x["wire"], x["src"], x["built"])] = src.get((x["wire"], x["src"], x["built"]), 0) + 1
    print("drawn as", src)
    return 0


if __name__ == "__main__":
    sys.exit(main())
