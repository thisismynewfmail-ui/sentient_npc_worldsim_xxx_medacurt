"""The Hollow (sentient/hollow/, docs/hollow.md), checked end to end on the server:

  * the world option: "off" grows no hive; "always" grows hives near towns, each with its crew of aliens and 20-40% of
    its capacity already held - adult women only, every one of them without a single item (her clothes on her);
  * a hive is stamped into the chunks: every device's anchor block and its hdev tile, in chunks generated afresh and in
    chunks loaded when it was founded; the chunk payloads a browser fetches carry those tiles as the devices push them;
  * near the hive its people come into the world: aliens in their true form (designation, caste) and captives held
    exactly where their devices hold them, running nothing but the held action; the snapshots carry hold/al/cst;
  * the hard rules: nobody under eighteen and no man is ever put into a device, sent a ship or taken; taking strips
    items and money and never clothing;
  * the device panel: opened beside a device, it shows who is in it; "free" lets her out (no longer held, her record
    says so); the panel closes when the player walks away;
  * the NPC menu of a held woman offers "free" and "device" with the device's own words;
  * the hive's power failing opens the stasis pods;
  * a death in a device frees the device;
  * the Sorting Maw, end to end (audit A2, D5, F-13; decisions.md): a captive walked through it has her pockets emptied
    and a removable band closed round her left wrist (med.band, taken.band) - never a mark, nothing that hurts; the
    snapshot carries band: 1 while she is the hive's, and it comes off with her release; a glyph from an older save glows
    (mark: 1) while she is theirs, and once she is released it shows at most three game days and never as a scar; an old
    record's "scar", built here, reads as faded - in the snapshot and in the F6 inspector;
  * adults only, everywhere a hive touches (decisions.md; audit C1): the town watch's candidates for someone of 17.9 -
    a rescue at a device, a search or a fight inside the hive's reach - are never offered, while sheltering is, and a
    grown-up's are; a kin of 17.9 still searches in town;
  * walking inside marks the hive visited; travel lists every hive and refuses one never walked into;
  * everything survives a save and reload: the hives, their devices, who is held where;
  * the Tow Tether in the player's hand works as the NPC Collar does;
  * F6 "Hive here" (the message web/js/admin.js sends, with "here"): a hive founded beside the player grows exactly at
    the middle of the view, and at once its blocks - every device's anchor, the gate's seal-doors - stand in the chunks
    that were loaded (cloned, stamped and swapped in), their versions moved on, their cached payloads dropped and the
    browsers told (chunks_refresh); its people come into the world, and nothing goes wrong; over ground somebody has
    changed (a block set down there: a chunk edited is never stamped) it is refused with a word why, and nothing of it
    is kept;
  * nothing in the faction's own words is sexual (a scan of every string in sentient/hollow/).

    python tests/test_hollow.py [seed]
"""
import ast
import math
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []
FORBIDDEN = ("sex", "sexual", "naked", "nude", "nudity", "breast", "nipple", "genital", "erotic", "aroused", "arousal",
             "orgasm", "lust", "seduc", "undress", "strip her", "lewd", "fondl", "grope", "rape", "molest", "intercourse",
             "breed", "pregnan", "womb", "ovar", "fertil", "lingerie", "panties", "thong")
# (words that are fine: "strip" alone is the Hollow taking items; "pregnant" never appears in the faction's text)
ALLOW = ("sex ==", "sex !=", "sex\"", "target_sex", "sex)", "sex,", "\"sex\"", "sex=", "sex_chr", ".sex", "sex or")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class FakeWS:
    """A browser that keeps what it is sent - broadcasts too (ents, fx, hdev_state come as text)."""
    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)

    def send_text(self, t):
        import json
        try:
            self.sent.append(json.loads(t))
        except ValueError:
            pass
        if len(self.sent) > 3000:
            del self.sent[:1500]


def join(app, around=4):
    s = app.session
    s.stop()
    ws = FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join", "mature": True})
    w = s.world
    p = s.player
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.wait_chunk(cx + dx, cz + dz, 30)
    return s, conn, ws


def ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def strings_of(path):
    """Every string literal in a Python file (docstrings and comments are not lines anyone says, but strings are)."""
    with open(path, "r", encoding="utf-8") as f:
        tree = ast.parse(f.read())
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(getattr(first, "value", None), ast.Constant):
                docs.add(id(first.value))          # (docstrings state the rules; they are not said by anyone)
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            out.append(node.value)
    return out


def scan_words():
    bad = []
    d = os.path.join(ROOT, "sentient", "hollow")
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".py"):
            continue
        for s_ in strings_of(os.path.join(d, fn)):
            low = s_.lower()
            if len(low) < 4 or low.isidentifier():
                continue                  # (a key or a name in the code - "pregnant", "sex" - is not a line anyone says)
            for w in FORBIDDEN:
                if re.search(r"\b" + re.escape(w), low):
                    if w == "sex" and (len(low) < 12 or "sexual" not in low and " sex " not in " %s " % low):
                        continue
                    bad.append((fn, w, s_[:80]))
    return bad


def snap_of(s, nid):
    sn = [e for e in s.npcs.snapshots(s.player.pos) if e.get("id") == nid]
    return sn[0] if sn else None


def maw_bands(s, H, h, mgr, rng):
    """The Sorting Maw end to end: her pockets emptied, a band round her wrist - never a mark, no pain; the band comes off
    with her release; an older save's glyph fades within three game days of it; an old record's "scar" reads as faded.
    The player is put back where they stood (the later sections expect them there)."""
    p = s.player
    at = list(p.pos)
    try:
        _maw_bands(s, H, h, mgr, rng)
    finally:
        p.pos = at


def _maw_bands(s, H, h, mgr, rng):
    from sentient.hollow import dev_maw as MW
    from sentient.hollow import hooks as HK
    from sentient.items import items as I
    from sentient.life.memory import GAME_DAY
    from sentient.life.npc import make_npc
    p = s.player
    maw = next((d_ for d_ in h["devices"].values() if d_["kind"] == "maw"), None)
    check(maw is not None, "the hive has its Sorting Maw")      # (check() returns nothing here: the test is on maw itself)
    if maw is None:
        return
    a = maw["stand"]
    p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 2.5]
    ticks(s, 120)
    keepers = H.units_of(h, "keeper")
    by = keepers[0] if keepers else (h.get("cantor") or h["units"][0])
    order = ("frame", "cocoon", "cradle", "berth")          # (a stasis pod's last: the power section below wants them)
    held = sorted((mgr.active[x] for x in h["captives"] if x in mgr.active and (mgr.active[x].d.get("ahold") or {}).get("kind")
                   in order), key=lambda o: order.index(o.d["ahold"]["kind"]))
    check(bool(held), "a captive in the world to walk through the Maw (%d)" % len(held))
    if not held:
        return
    n = held[0]
    H.devices.release(n, "transfer", by)
    n.inv.add(I.make("bread", 2))
    n.d.setdefault("med", {})["mark"] = True                # (an older save's glyph on her hand: the band takes its place)
    hand0 = n.body.parts["l_hand"]["pain"]
    why = MW.intake(H, h, maw, n, by)
    for i in range(200):
        s._tick(0.05)
        if (n.d.get("ahold") or {}).get("kind") != "maw" and i > 130:
            break
    med, tk = n.d.get("med") or {}, n.d.get("taken") or {}
    band = MW.band_of(h, n.id)
    check(why is None and med.get("band") == band and tk.get("band") == band and not med.get("mark")
          and not n.inv.count("bread") and n.body.parts["l_hand"]["pain"] <= hand0 + 1e-9,
          "the Maw: her pockets emptied, a band round her left wrist (%s) - never a mark, nothing that hurts (hand pain %.2f -> %.2f)"
          % (med.get("band"), hand0, n.body.parts["l_hand"]["pain"]))
    e = snap_of(s, n.id) or {}
    check(e.get("band") == 1 and "mark" not in e, "the snapshot: band 1 while she is the hive's, no mark (%s)"
          % {k: e.get(k) for k in ("band", "mark")})
    # a glyph an older save left on her (or a Keeper's hand where no Maw was free): glowing while she is theirs ...
    med["mark"] = True
    e = snap_of(s, n.id) or {}
    check(e.get("mark") == 1, "an older save's glyph glows while she is theirs (mark 1)")
    # ... she gets away: the band comes off with her release, and no scar is ever shown on her hand
    H.escaped(n.id, h)
    t0 = s.clock.t
    e = snap_of(s, n.id) or {}
    check(not n.d.get("taken") and not MW.band_on(n.d) and "band" not in e and e.get("mark") in (None, 1),
          "released: the band is off her wrist, and no scar on her hand (%s)" % {k: e.get(k) for k in ("band", "mark")})
    # the glyph after her release, as her record may hold it - a glyph (True) or what an older build wrote at the escape
    # ("scar"): a glyph glows on for at most three game days, a "scar" reads as faded at once - never mark 2
    seen = {}
    for mk in (True, "scar"):
        n.d["med"]["mark"] = mk
        for days in (0.5, 2.9, 3.1, 30.0):
            e2 = {}
            mgr.now = lambda t=t0 + days * GAME_DAY: t
            try:
                HK.snapshot(mgr, n, e2)
                seen[(mk, days)] = e2.get("mark")
            finally:
                del mgr.now
    want = {(True, 0.5): 1, (True, 2.9): 1, (True, 3.1): None, (True, 30.0): None,
            ("scar", 0.5): None, ("scar", 2.9): None, ("scar", 3.1): None, ("scar", 30.0): None}
    check(seen == want, "after her release a glyph glows at most three game days and a 'scar' reads as faded - never a scar "
          "shown (mark at 0.5, 2.9, 3.1, 30 days: %s)" % sorted((str(k[0]), k[1], v) for k, v in seen.items()))
    # an old record's "scar" (written by an older save), built here: faded - nothing in the snapshot or the inspector
    oid = mgr.new_id()
    d = make_npc(rng, oid, None, s.hist, sex="f", age=34.0)
    d["pos"] = [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.5]
    d["med"] = {"mark": "scar", "plasma": 0.0}
    d["was_taken"] = {"hive": h["id"], "t": s.clock.t - 30 * GAME_DAY, "back": s.clock.t - 20 * GAME_DAY, "why": "escaped"}
    mgr._register(d)
    mgr._write(d)
    o = mgr.activate(oid, at=list(d["pos"]))
    e = snap_of(s, oid) or {}
    out = {}
    HK.detail(mgr, oid, o, out)
    check(o is not None and "mark" not in e and "mark" not in ((out.get("hollow") or {}).get("med") or {}),
          "an old record's 'scar' reads as faded: no mark in the snapshot (%s) nor in the F6 inspector" % e.get("mark"))


def minors_kept_out(s, H, h, mgr, rng):
    """Adults only, everywhere a hive touches: the town watch's candidates for someone of 17.9 never take them into a hive -
    no rescue at a device, no search or errand inside its reach or the margin past it - while sheltering and hurrying home
    are offered wherever they lead; a grown-up's all are."""
    from sentient.ai import actions as A
    from sentient.hollow import hooks as HK
    from sentient.hollow import town_watch as TW
    from sentient.life.npc import make_npc
    p = s.player
    held = next((mgr.active[x] for x in h["captives"] if x in mgr.active and mgr.active[x].d.get("ahold")), None)
    town = min(s.towns, key=lambda t: math.hypot(t["x"] - h["x"], t["z"] - h["z"]))
    inside = [h["x"] + 0.5, h["y"] + 1.0, h["z"] + 0.5]
    margin = [h["x"] + 0.5 + HK._reach(H, h) + HK.MINOR_PAD / 2.0, h["y"] + 1.0, h["z"] + 0.5]   # (past its reach, in the pad)
    in_town = [town["x"] + 0.5, 64.0, town["z"] + 0.5]
    people = {}
    for tag, age in (("minor", 17.9), ("adult", 18.0)):
        nid = mgr.new_id()
        d = make_npc(rng, nid, None, s.hist, sex="m", age=age)
        d["pos"] = [p.pos[0] + 2.0, p.pos[1], p.pos[2] + 2.0]
        mgr._register(d)
        mgr._write(d)
        people[tag] = mgr.activate(nid, at=list(d["pos"]))
    ready = all(people.values()) and held is not None
    check(ready, "a youth of 17.9, a grown-up of 18 and a held woman")
    if not ready:
        return
    watch = H.watch
    real = watch.candidates

    def offers(add_, ctx_=None):
        add_(1.0, TW.HollowFree, "I have to get her out of that thing", target=held.id)
        add_(1.0, TW.HollowSearch, "I have to find her", intent={"kind": "hollow_search", "w": 0.8, "data": {"pos": inside, "name": "Ada"}})
        add_(1.0, TW.HollowSearch, "I have to find her", intent={"kind": "hollow_search", "w": 0.8, "data": {"pos": in_town, "name": "Ada"}})
        add_(1.0, A.Investigate, "Where did that thing go?", pos=list(inside))
        add_(1.0, A.Investigate, "Where did that thing go?", pos=list(margin))
        add_(1.0, TW.HollowCurfew, "Curfew - I have to get home", pos=list(margin))
        add_(1.0, A.Shelter, "That thing is out there - I have to get inside", threat=None)
    got = {}
    try:
        watch.candidates = lambda br, ctx, n, out, add, sch: offers(add)
        for tag, o in people.items():
            out = []
            HK.human(None, mgr, o, out, lambda sc, cls, why, **kw: out.append((cls.name, kw.get("intent", {}).get("data", {}).get("pos")
                                                                               if kw.get("intent") else None)), {})
            got[tag] = out
    finally:
        watch.candidates = real
    names = {tag: [c[0] for c in v] for tag, v in got.items()}
    check(names["minor"] == ["hollow_search", "hollow_curfew", "shelter"] and got["minor"][0][1] == in_town,
          "someone of 17.9: no rescue at a device, no search or errand inside the hive or its margin - a search in town, home "
          "before the curfew and shelter (%s)" % names["minor"])
    check(names["adult"] == ["hollow_free", "hollow_search", "hollow_search", "investigate", "investigate", "hollow_curfew", "shelter"],
          "a grown-up of 18: every one of them (%s)" % names["adult"])
    check(HK.hive_near(H, inside) is h and HK.hive_near(H, margin) is h and HK.hive_near(H, in_town) is None,
          "the hive's reach and its margin: inside and the margin yes, the town no")


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 4242
    from sentient.app import App
    from sentient.ai import nav
    from sentient.ai import routes as R
    from sentient.core import errors
    from sentient.world import blocks as B
    from sentient.items import items as I
    from sentient.life.npc import NPC, make_npc
    from sentient.persist import writer
    from sentient import hollow as HL
    from sentient.hollow import devices as D
    t0 = time.time()

    # -- the words first (cheap) --------------------------------------------------------------------------------------
    bad = scan_words()
    check(not bad, "nothing sexual in any string of sentient/hollow/ (%s)" % bad[:4])
    check(set(D.KINDS) >= {"berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "echo", "vine",
                           "skinvat", "rest", "nexus"}, "every device kind is registered (%s)" % sorted(D.KINDS))
    check(HL.target_ok("f", 18.0) and not HL.target_ok("f", 17.9) and not HL.target_ok("m", 30) and not HL.target_ok("f", 30, False),
          "target_ok: adult women only (and only the living)")

    data = tempfile.mkdtemp(prefix="hollow_")
    try:
        # -- the option "off": no hive ---------------------------------------------------------------------------------
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "HollowOff", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = join(app, around=2)
        ticks(s, 200)
        check(s.hollow.rolled and not s.hollow.hives, "the option 'off': rolled, and no hive grew")
        app.unload()

        # -- "always": hives grow ----------------------------------------------------------------------------------
        app.new_world({"name": "Hollow", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = join(app, around=2)
        H = s.hollow
        mgr = s.npcs
        for i in range(800):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and i > 60:
                break
        check(len(H.hives) >= 1, "the option 'always': %d hive(s) grew" % len(H.hives))
        if not H.hives:
            raise RuntimeError("no hive")
        for h in H.hives.values():
            units = [mgr.index[x] for x in h["units"] if x in mgr.index]
            castes = {}
            for u in units:
                castes[u.get("hcaste")] = castes.get(u.get("hcaste"), 0) + 1
            want = HL.CREW[h["size"]]
            check(castes == {k: v for k, v in want.items() if v}, "%s (%s, %s): its crew %s" % (h["id"], h["size"], h["doctrine"], castes))
            pens = [p_ for p_ in h["pens"] if p_.get("cells")]
            cap = H.devices.capacity(h) + 3 * len(pens)             # (three a pen: docs/hollow.md, the blueprint's SLOTS)
            caps = H.captives_of(h)
            check(0.15 * cap <= len(caps) <= 0.45 * cap + 1, "%s: %d held of a capacity of %d (20-40%%)" % (h["id"], len(caps), cap))
            from sentient.hollow import cantor as CANTOR, hive_gen as HG, alien_actions as AA
            kept = [x for x in caps if ((mgr.index.get(x) or {}).get("taken") or {}).get("stage") != "gallery"]
            check(HL.PEN_ROOM == HG.SLOTS["pen"] == AA.PEN_ROOM == 3 and all(HL.pen_room(p_) == 3 for p_ in pens)
                  and H.capacity_of(h) == cap and CANTOR._capacity_left(H, h) == cap - len(kept),
                  "%s: one pen capacity everywhere - the blueprint, the prefill, the Cantor's takings, the Keepers (%d pens of 3; "
                  "%d left)" % (h["id"], len(pens), CANTOR._capacity_left(H, h)))
            ok_people = True
            no_items = True
            for nid in caps:
                rec = mgr.load_record(nid)
                if not HL.target_ok(rec.get("sex"), rec.get("age")):
                    ok_people = False
                inv = (rec.get("inv") or {}).get("slots") or []
                if any(it and not str(it.get("k", "")).startswith("cloth:") for it in inv) or (rec.get("wallet") or 0) > 0:
                    no_items = False
            check(ok_people, "%s: every captive is an adult woman" % h["id"])
            check(no_items, "%s: no captive carries an item or a coin" % h["id"])
            held = sum(1 for dev in h["devices"].values() for o in dev["occ"] if o)
            kinds = {dev["kind"] for dev in h["devices"].values() if any(dev["occ"])}
            check(held >= len(caps) * 0.6, "%s: most of them are held in devices (%d)" % (h["id"], held))
            check(len(kinds) >= 5, "%s: held in many kinds of device (%s)" % (h["id"], sorted(kinds)))

        h = H.hives[sorted(H.hives)[0]]
        p = s.player
        p.body.immortal = True
        # -- to the hive ------------------------------------------------------------------------------------------------
        p.pos = [h["x"] + 0.5, h["y"] + 1.0, h["z"] + 0.5]
        cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                s.world.request(cx + dx, cz + dz)
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                s.world.wait_chunk(cx + dx, cz + dz, 60)
        ticks(s, 300)
        shown = 0
        blocks = 0
        for dev in h["devices"].values():
            a = dev["a"]
            if s.world.get(*a) == B.HOLLOW_DEVICE.get(dev["kind"]):
                blocks += 1
            t = s.world.get_tile(*a)
            if t and t.get("type") == "hdev" and t.get("dev") == dev["id"] and t.get("occ") == dev["occ"]:
                shown += 1
        check(blocks == len(h["devices"]), "every device's anchor block is in the world (%d of %d)" % (blocks, len(h["devices"])))
        check(shown == len(h["devices"]), "every device's hdev tile shows who is in it (%d of %d)" % (shown, len(h["devices"])))
        # the chunk payloads a browser fetches carry those tiles (chunk.client_tile), field for field as the devices push them
        import json
        import struct
        from sentient.world.chunk import CS as _CS, H as _CH
        paid = 0
        for dev in h["devices"].values():
            a = dev["a"]
            pay = s.world.client_payload(a[0] >> 4, a[2] >> 4, wait=1.0)
            if not pay:
                continue
            tl = struct.unpack_from("<4siiII", pay, 0)[4]
            off = struct.calcsize("<4siiII") + _CS * _CS * _CH * 3
            t = json.loads(pay[off:off + tl].decode("utf-8")).get(str((((a[0] & 15) << 4) | (a[2] & 15)) * _CH + a[1]))
            if t and t.get("type") == "hdev" and t == json.loads(json.dumps(s.world.get_tile(*a))) and t.get("dev") == dev["id"]:
                paid += 1
        check(paid == len(h["devices"]), "the chunk payloads carry every device's tile as the devices push it (%d of %d)"
              % (paid, len(h["devices"])))
        check(h.get("visited"), "walking inside the hive marks it visited")
        act_units = [mgr.active[x] for x in h["units"] if x in mgr.active]
        act_held = [mgr.active[x] for x in h["captives"] if x in mgr.active and mgr.active[x].d.get("ahold")]
        check(len(act_units) >= len(h["units"]) * 0.7, "its people come into the world (%d of %d aliens)" % (len(act_units), len(h["units"])))
        check(len(act_held) >= 5, "and the women it holds (%d)" % len(act_held))
        pinned_ok = all(math.dist(n.pos, n.d["ahold"]["at"]) < 0.05 for n in act_held)
        check(pinned_ok, "every held woman is exactly where her device holds her")
        acts = {(mgr.brains[n.id].current.name if mgr.brains.get(n.id) and mgr.brains[n.id].current else None) for n in act_held}
        check(acts == {"hollow_held"}, "and does nothing but the held action (%s)" % acts)
        ents = [m for m in ws.sent if m.get("t") == "ents"]
        last = ents[-1]["list"] if ents else []
        snap_held = [e for e in last if e.get("hold")]
        snap_al = [e for e in last if e.get("al")]
        okh = bool(snap_held) and all(set(("k", "m", "sg", "sa", "ey", "at", "f", "s")) <= set(e["hold"]) and e.get("pose") == "hold"
                                      for e in snap_held)
        check(okh, "the snapshot carries hold {k m sg sa ey at f s} for the held (%d)" % len(snap_held))
        check(bool(snap_al) and all(e.get("cst") and e.get("name") for e in snap_al), "and al/cst/designation for aliens (%d)" % len(snap_al))
        app_true = [n.appearance() for n in act_units if (n.d.get("hollow") or {}).get("form") == "true"]
        check(bool(app_true) and all(a.get("alien", {}).get("caste") and a.get("glow") for a in app_true),
              "a true form's appearance carries 'alien' and 'glow'")

        # -- the hard rules ----------------------------------------------------------------------------------------
        frame = next((d for d in h["devices"].values() if d["kind"] == "frame" and not all(d["occ"])), None) or \
            next(d for d in h["devices"].values() if d["kind"] == "berth" and not all(d["occ"]))
        rng = __import__("random").Random(5)
        sp = frame["stand"]
        man = mgr.new_id()
        d = make_npc(rng, man, None, s.hist, sex="m", age=30.0)
        d["pos"] = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5]
        mgr._register(d)
        mgr._write(d)
        girl = mgr.new_id()
        d2 = make_npc(rng, girl, None, s.hist, sex="f", age=16.0)
        d2["pos"] = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5]
        mgr._register(d2)
        mgr._write(d2)
        nm = mgr.activate(man, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
        ng = mgr.activate(girl, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
        check(nm is not None and ng is not None, "a man and a girl of sixteen stand beside a device")
        if nm is not None and ng is not None:
            r1 = H.devices.put(nm, frame["id"])
            r2 = H.devices.put(ng, frame["id"])
            check(r1 and r2 and not nm.d.get("ahold") and not ng.d.get("ahold"), "neither can be put into it (%s / %s)" % (r1, r2))
            check(H.devices.put_record(girl, frame["id"]) is not None or ng.d.get("ahold") is None,
                  "nor out of the world")
            check(not H.ufo_check(man)["ok"] and not H.ufo_check(girl)["ok"], "no ship is sent for either (%s / %s)" %
                  (H.ufo_check(man)["why"], H.ufo_check(girl)["why"]))
            check(H.take(nm) is None and H.take(ng) is None and not nm.d.get("taken") and not ng.d.get("taken"),
                  "neither can be taken")
        # a woman with things in her pockets: stripped, clothes kept
        woman = mgr.new_id()
        d3 = make_npc(rng, woman, None, s.hist, sex="f", age=31.0)
        mgr._register(d3)
        mgr._write(d3)
        nw = mgr.activate(woman, at=[sp[0] + 0.5, sp[1] + 0.01, sp[2] + 0.5])
        if nw is not None:
            nw.inv.add(I.make("bread", 2))
            nw.inv.add(I.make("knife", 1)) if I.get("knife") else None
            nw.wallet = 37.5
            outfit = dict(nw.outfit)
            k = H.strip(nw, None)
            left = [it for it in nw.inv.slots if it and not str(it.get("k", "")).startswith("cloth:")]
            check(k >= 1 and not left and nw.wallet == 0 and nw.outfit == outfit, "the strip takes every item and the purse, "
                                                                                      "and never her clothes")
            r = H.devices.put(nw, frame["id"])
            check(r is None and nw.d.get("ahold") and nw.d["ahold"]["dev"] == frame["id"], "an adult woman can be put in (%s)" % r)
            ticks(s, 60)
            check(math.dist(nw.pos, nw.d["ahold"]["at"]) < 0.05 and mgr.brains[woman].current.name == "hollow_held",
                  "pinned in the device, held")
            # the NPC menu: free and device, in the device's words
            p.pos = [sp[0] + 0.5, sp[1] + 0.01, sp[2] + 1.5]
            ws.sent.clear()
            s._handle(conn, {"t": "npc_interact", "id": woman})
            mm = [m for m in ws.sent if m.get("t") == "npc_menu"]
            check(bool(mm) and "free" in mm[-1]["menu"] and "device" in mm[-1]["menu"] and (mm[-1].get("labels") or {}).get("free"),
                  "her menu offers 'free' and 'device' (%s)" % ((mm[-1].get("labels") if mm else None),))
            # the device panel
            ws.sent.clear()
            s._handle(conn, {"t": "hdev_open", "pos": frame["a"]})
            op = [m for m in ws.sent if m.get("t") == "hdev_open"]
            okp = bool(op) and op[-1]["kind"] == frame["kind"] and any((o or {}).get("id") == woman for o in op[-1]["occ"]) and \
                any(a["a"] == "free" for a in op[-1]["actions"])
            check(okp, "the device panel shows her and offers to free her")
            slot = next(i for i, o in enumerate(frame["occ"]) if o == woman)
            s._handle(conn, {"t": "hdev_act", "pos": frame["a"], "a": "free", "slot": slot})
            check(not nw.d.get("ahold") and frame["occ"][slot] is None and (nw.d.get("taken") or {}).get("stage") != "held",
                  "freed: out of the device, which is empty again, and her record knows it")
            p.pos = [sp[0] + 40.5, sp[1] + 6.0, sp[2] + 0.5]
            ws.sent.clear()
            ticks(s, 40)
            check(any(m.get("t") == "hdev_close" for m in ws.sent), "walking away closes the panel")
            # death in a device frees the device
            r = H.devices.put(nw, frame["id"])
            if r is None:
                slot = nw.d["ahold"]["slot"]
                mgr._death(nw, "test")
                check(frame["occ"][slot] is None and not nw.d.get("ahold"), "a death in a device frees it")

        # -- the Sorting Maw: a band, never a mark; old glyphs fade; an old scar reads as faded -------------------------
        maw_bands(s, H, h, mgr, rng)
        # -- adults only: the town watch never sends anyone under eighteen into a hive --------------------------------
        minors_kept_out(s, H, h, mgr, rng)

        # -- power failure opens the stasis pods ------------------------------------------------------------------
        berths = [d_ for d_ in h["devices"].values() if d_["kind"] == "berth" and any(d_["occ"])]
        held_b = [o for d_ in berths for o in d_["occ"] if o]
        if held_b:
            h["power"] = 0.04
            H.devices.power_fail(h)
            check(all(not o for d_ in berths for o in d_["occ"]), "the power fails: every stasis pod opens (%d women)" % len(held_b))
            h["power"] = 1.0

        # -- travel and the map --------------------------------------------------------------------------------------
        pl = s.travel.places()
        hp = [x for x in pl if x.get("kind") == "hive"]
        check(len(hp) == len(H.hives) and all("visited" in x for x in hp), "travel lists every hive (%d)" % len(hp))
        others = [hid for hid in H.hives if not H.hives[hid].get("visited")]
        if others:
            plan = s.travel.plan("hive:" + others[0])
            check(not plan.get("ok") and "never set foot" in (plan.get("reason") or ""), "a hive never walked into is refused (%s)" %
                  plan.get("reason"))
        code, body, kind = s.http_get("hollow/ufos", {})
        check(code == 200 and isinstance(body.get("list"), list), "GET /api/hollow/ufos answers")

        # -- the Tow Tether works as the NPC Collar does ----------------------------------------------------------
        p.inv.slots[8] = I.make("hollow_tether")
        p.hotbar = 8
        town_w = [o for o in mgr.active.values() if o.alive and not HL.is_hollow(o) and not o.d.get("ahold") and not o.d.get("taken")
                  and o.age >= 18 and o.id != woman]
        if town_w:
            o = town_w[0]
            p.pos = [o.pos[0] + 1.0, o.pos[1], o.pos[2]]
            s._handle(conn, {"t": "collar", "id": o.id})
            check(bool(o.d.get("collar")) and o.d["collar"].get("k") == "hollow_tether" and p.leash == o.id,
                  "the player's Tow Tether goes on like the NPC Collar (and is remembered as the tether)")
            s._handle(conn, {"t": "collar", "id": o.id})
            check(not o.d.get("collar"), "and comes off again")
        al = next((n for n in act_units if (n.d.get("hollow") or {}).get("form") == "true"), None)
        if al is not None:
            p.pos = [al.pos[0] + 1.0, al.pos[1], al.pos[2]]
            s._handle(conn, {"t": "collar", "id": al.id})
            check(not al.d.get("collar"), "it won't close on one of the Hollow")

        # -- save and reload ----------------------------------------------------------------------------------------
        before = {nid: (H.devices.get(rec_dev)[1] or {}).get("id") for nid, rec_dev in
                  ((nid, (mgr.load_record(nid) or {}).get("ahold", {}).get("dev")) for nid in h["captives"]) if rec_dev}
        name = s.meta["name"]
        nh = len(H.hives)
        app.unload()
        app.load_world(name)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.1)
        s, conn, ws = join(app, around=3)
        H = s.hollow
        mgr = s.npcs
        h = H.hives.get(h["id"])
        check(h is not None and len(H.hives) == nh, "after a reload: every hive is back")
        after = {nid: (mgr.load_record(nid) or {}).get("ahold", {}).get("dev") for nid in before}
        same = sum(1 for nid in before if before[nid] == after.get(nid))
        check(same == len(before), "everyone held is held in the same device (%d of %d)" % (same, len(before)))
        occ_ok = all(dev["occ"][(mgr.load_record(nid) or {}).get("ahold", {}).get("slot", 0)] == nid for nid in before
                     for dev in [H.devices.get(before[nid])[1]] if dev is not None)
        check(occ_ok, "and every device names who is in it")
        ticks(s, 200)

        # -- F6 "Hive here" (web/js/admin.js): a hive founded at the middle of the view beside the player - the same
        # message the button sends - is stamped at once into the chunks already loaded there (stamp.stamp_loaded) ------
        p = s.player
        p.body.immortal = True
        w = s.world
        lm = R.landmap(s.wm)
        spot = None
        for far_t, far_h in ((160, 300), (100, 200), (60, 140)):       # quiet land, away from the towns and the hives
            for gx in range(160, s.wm.size - 160, 64):
                for gz in range(160, s.wm.size - 160, 64):
                    if any(lm.column(gx + dx, gz + dz)[1] is not None for dx in (-40, 0, 40) for dz in (-40, 0, 40)):
                        continue
                    if min([math.hypot(t["x"] - gx, t["z"] - gz) - t.get("r", 40) for t in s.towns] or [1e9]) < far_t or \
                            min([math.hypot(h_["x"] - gx, h_["z"] - gz) for h_ in H.hives.values()] or [1e9]) < far_h:
                        continue
                    d_ = math.hypot(gx - p.pos[0], gz - p.pos[2])
                    if spot is None or d_ < spot[0]:
                        spot = (d_, gx, gz)
            if spot is not None:
                break
        check(spot is not None, "F6: a quiet stretch of land for a hive (%s)" % (spot,))
        if spot is not None:
            hx, hz = spot[1], spot[2]
            p.pos = [hx - 44.5, float(lm.height(hx - 44, hz)) + 1.0, hz + 0.5]           # the player, beside it
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    w.request((hx >> 4) + dx, (hz >> 4) + dz)
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    w.wait_chunk((hx >> 4) + dx, (hz >> 4) + dz, 60)
            ticks(s, 20)
            loaded = {k: c for k, c in w.chunks.items() if not c.touched and abs(k[0] - (hx >> 4)) <= 4 and abs(k[1] - (hz >> 4)) <= 4}
            vers = {k: c.version for k, c in loaded.items()}
            for k in loaded:
                w.client_payload(k[0], k[1], wait=0)           # (a browser has fetched them: their payloads are cached)
            nerr = len(errors._seen)
            known = set(H.hives)
            i0 = len(ws.sent)
            s._handle(conn, {"t": "hollow_admin", "op": "hive_found", "pos": [hx, 64, hz], "here": True})
            notes = [m.get("text") for m in ws.sent[i0:] if m.get("t") == "notify"]
            hv = next((H.hives[k] for k in H.hives if k not in known), None)
            check(hv is not None and any("grew near" in str(t) for t in notes) and math.hypot(hv["x"] - hx, hv["z"] - hz) < 1.0,
                  "F6 'Hive here': a hive grows at the middle of the view, beside the player (%s; at %s)"
                  % (notes, hv and (hv["x"], hv["z"])))
            if hv is not None:
                keys = {tuple(k) for k in hv.get("chunks") or ()}
                old = keys & set(loaded)
                anchors = [d_ for d_ in hv["devices"].values() if (d_["a"][0] >> 4, d_["a"][2] >> 4) in old]
                ok_a = [d_ for d_ in anchors if w.get(*d_["a"]) == B.HOLLOW_DEVICE.get(d_["kind"])]
                doors = [c for c in hv["a"].get("gate_doors") or () if c and (c[0] >> 4, c[2] >> 4) in old]
                ok_d = [c for c in doors if w.get(*c) == B.bid("hollow_door")]
                check(len(old) >= 0.8 * len(keys) and bool(anchors) and len(ok_a) == len(anchors) and bool(doors) and len(ok_d) == len(doors),
                      "at once its blocks stand in the chunks that were loaded: every device's anchor and the gate's seal-doors "
                      "(%d of %d anchors, %d of %d doors, in %d of its %d chunks)" % (len(ok_a), len(anchors), len(ok_d), len(doors),
                                                                                       len(old), len(keys)))
                moved = [k for k in old if w.chunks.get(k) is not None and w.chunks[k].version > vers[k]]
                stale = [k for k in old if (w.payload_cache.get(k) or (None,))[0] == vers[k]]
                told = {tuple(c) for m in ws.sent[i0:] if m.get("t") == "chunks_refresh" for c in m.get("list") or ()}
                check(bool(old) and len(moved) == len(old) and not stale and old <= told,
                      "their versions moved on, their cached payloads were dropped and the browsers told to fetch them again "
                      "(%d of %d moved, %d stale, %d told)" % (len(moved), len(old), len(stale), len(told & old)))
                ticks(s, 200)
                act = [x for x in hv["units"] if x in mgr.active]
                check(bool(hv["units"]) and len(act) >= 0.7 * len(hv["units"]),
                      "its people come into the world (%d of %d aliens)" % (len(act), len(hv["units"])))
            check(len(errors._seen) == nerr, "and nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
            # -- ... and over ground somebody has changed (a town's, or here a block the player set down at the middle of
            # the view): a chunk edited - or saved - is never stamped, so a hive there would grow with holes in it.  It is
            # refused with a word why, and nothing of it is kept: no record, plan, stamp, id or people ----------------------
            tx, tz = (hx + 170 if hx < s.wm.size // 2 else hx - 170), hz
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    w.request((tx >> 4) + dx, (tz >> 4) + dz)
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    w.wait_chunk((tx >> 4) + dx, (tz >> 4) + dz, 60)
            ty = w.surface_y(tx, tz)
            cob = B.bid("cobblestone")
            placed = ty is not None and w.set(tx, ty + 1, tz, cob, 0, ("player", p.id))
            ch = w.chunks.get((tx >> 4, tz >> 4))
            kept0 = (set(H.hives), set(H.plans), set(H.stamper.hives), dict(H.next_id), len(mgr.index))
            nerr = len(errors._seen)
            i0 = len(ws.sent)
            s._handle(conn, {"t": "hollow_admin", "op": "hive_found", "pos": [tx, ty or 64, tz], "here": True})
            notes = [m.get("text") for m in ws.sent[i0:] if m.get("t") == "notify"]
            kept1 = (set(H.hives), set(H.plans), set(H.stamper.hives), dict(H.next_id), len(mgr.index))
            check(placed and ch is not None and ch.touched and kept1 == kept0 and w.get(tx, ty + 1, tz) == cob
                  and any("ground has been changed" in str(t) for t in notes),
                  "F6 'Hive here' over ground somebody has changed (a block set down at the middle of the view): refused, "
                  "with a word why - no hive, plan, stamp, id or people kept, the block as it was (%s; hives %d -> %d)"
                  % (notes, len(kept0[0]), len(kept1[0])))
            check(len(errors._seen) == nerr, "and nothing went wrong (%s)" % list(errors._seen)[nerr:][:2])
    except Exception as e:
        import traceback
        traceback.print_exc()
        check(False, "no exception (%s)" % e)
    finally:
        try:
            app.unload()
        except Exception:
            pass
        writer.flush()
        log = os.path.join(data, "errors.log")
        errs = open(log).read() if os.path.exists(log) else ""
        hollow_errs = [b for b in errs.split("\n[") if "hollow" in b.lower() or "Hollow" in b]
        check(not hollow_errs, "no Hollow errors in the log (%d)%s" % (len(hollow_errs), ("\n" + hollow_errs[0][:1500]) if hollow_errs else ""))
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
