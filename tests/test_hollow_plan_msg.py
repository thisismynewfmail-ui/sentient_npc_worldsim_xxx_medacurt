"""Generator v2's completion on the server (WP-14; layout.md 13.3 and 20.6, integration P-1/3.3, N-4, N-17, G-14, G-15,
G-19, PD-1), no browser:

  * a founded v2 hive's plan message: every field, in world coordinates (decks, wells, portals, halls with their names,
    runs, stations with `s`, tanks, buds) - its size printed; sent to a browser on its join and when the player first
    comes within 220 m of a hive the browsers have not had; never for a v1 hive (none on join, none near it, plan_msg
    None, the API 404); a growth queued in the economy shows its progress in the buds; the levels message follows the
    plan once the hive has its ledger;
  * every v2 hive founded builds every one of the 33 new kinds (PD-1: the coordinator's decision);
  * the consoles map: "x,y,z" (world) -> device id, for the consoles of the devices in the record;
  * growth's blocks: H.grow_device into a free growth slot of a v1 kind makes its record, its blocks and its tile - in a
    loaded chunk at once; in a saved chunk not loaded, queued in hive["edits"] and made by _on_chunk when it loads; in a
    chunk never saved, from its stamp (published with the grown device, the same writes a plan rebuilt with
    hive["grown"] compiles to) - and is refused for a slot grown already, a kind the slot does not take, a kind with no
    device, a v1 hive; place_blocks to a loaded chunk (tracked, the cause ("npc", a Wright)) and to an unloaded one (then
    _on_chunk); a queued write whose chunk is gone again when its hook runs stays queued for the next load; a loaded
    chunk still waiting for its stamp (the Stamper's queue) is stamped before the hive's write (a block the stamp does
    not lay there), and then holds every published cell read last-wins - a write of what the stamp laid is nothing to do;
  * bud: send_bud on 0.05 steps from a fake growth (one message a step crossed, the first included); nothing for a v1 hive;
  * the tools API: GET /api/hollow/plan and /api/hollow/activate answer the admin (the session's key, kept in the
    world's folder) and refuse others (403) - through the real HTTP server too; hollow_admin hive_found {size, doctrine}
    from a joined browser founds that hive, and from a socket that never joined is refused;
  * the Maw's band (WP-08's residue in manager.py): escaped takes the band off and never writes a scar, an older glyph
    fades within three game days; the out-of-world intake and the founding's seeded captives are banded, never marked;
  * the map marker (audit 2 #10's server part, sim/travel.py): one sent with a deck's height inside a v2 hive keeps it,
    every other gets the land's height (far off, above the land, without a height, in a v1 hive); a journey to the deck
    marker aims at the land above it and ends there.

    python tests/test_hollow_plan_msg.py [seed] [--keep]

The world data goes in a fresh temporary folder (TMPDIR decides where).
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class FakeWS:
    """A browser that keeps what it is sent (broadcasts come as text)."""

    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)

    def send_text(self, t):
        if t.startswith(('{"t":"ents"', '{"t":"hud"')):
            return
        try:
            self.sent.append(json.loads(t))
        except ValueError:
            pass
        if len(self.sent) > 6000:
            del self.sent[:3000]

    def of(self, kind, hive=None):
        return [m for m in self.sent if isinstance(m, dict) and m.get("t") == "hollow" and m.get("kind") == kind
                and (hive is None or m.get("hive") == hive)]


def ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def until(s, n, cond, every=2):
    for i in range(n):
        s._tick(0.05)
        if i % every == 0 and cond():
            return i
    return None


def load_round(s, x, z, r=2, wait=60):
    w = s.world
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, wait)


def found_v2(s, H, doctrine, size, seed):
    """A v2 hive beside the start town or the next nearest that has room for it (a founding job run to its end)."""
    p = s.player
    towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
    for i, t in enumerate(towns[:12]):
        h = H.found_hive(t, random.Random(seed + i), doctrine, size)
        if h is not None:
            return h
    return None


def unload(w, key):
    """A chunk dropped from memory as unload_far drops it (a touched one saved first)."""
    from sentient.persist import writer
    c = w.chunks.get(key)
    if c is None:
        return
    if c.touched and c.dirty:
        writer.write_bytes(w._chunk_path(*key), c.to_save())
        c.dirty = False
    with w.lock:
        w.chunks.pop(key, None)
        w.payload_cache.pop(key, None)
    w.nav_cache.pop(key, None)


def saved(w, key):
    from sentient.persist import writer
    path = w._chunk_path(*key)
    return os.path.exists(path) or writer.pending(path) is not None


# ====================================================================== sections
def sec_plan_msg(X):
    from sentient.hollow import stamp as ST
    from sentient.hollow.hive2 import ROOM_TITLES, table as T
    s, H, h, h1 = X.s, X.H, X.h2, X.h1
    hid = h["id"]
    plan = H.plans.get(hid)
    m = H.plan_msg(h)
    if not check(m is not None and plan is not None, "%s (%s %s): a plan message from the plan meta" % (hid, h["size"], h["doctrine"])):
        return
    keys = ("t", "kind", "hive", "gen", "rot", "ext", "surf", "decks", "wells", "portals", "halls", "runs", "stations", "tanks", "buds")
    check(all(k in m for k in keys) and m["t"] == "hollow" and m["kind"] == "plan" and m["hive"] == hid and m["gen"] == 2
          and m["rot"] == int(h["rot"]) & 3, "every field of layout.md 20.6 and integration 3.3 (%s)" % [k for k in keys if k not in m])
    n = len(json.dumps(m, separators=(",", ":")))
    print("     the plan message of %s: %d bytes (%d halls, %d portals, %d wells, %d runs, %d stations, %d tanks, %d buds)"
          % (hid, n, len(m["halls"]), len(m["portals"]), len(m["wells"]), len(m["runs"]), len(m["stations"]), len(m["tanks"]),
             len(m["buds"])))
    check(5000 < n < 120000, "its size: %d bytes (a few tens of KB a hive: layout.md 20.6)" % n)
    oy = int(h["y"])
    check(m["surf"] == oy and [(d["id"], d["y0"], d["y1"]) for d in m["decks"]] ==
          [(1, oy - 14, oy - 4), (2, oy - 25, oy - 16), (3, oy - 36, oy - 27)],
          "decks 1-3 in world heights: feet and the deck's highest ceiling (%s)" % m["decks"])
    ext = m["ext"]
    check(ext == list(h["extent"]), "ext is the hive's extent in the world (%s)" % ext)

    def inside_ext(b, pad=1):
        return ext[0] - pad <= b[0] and b[3] <= ext[2] + pad and ext[1] - pad <= b[2] and b[5] <= ext[3] + pad
    wells = {w_["id"]: w_ for w_ in m["wells"]}
    check(set(wells) == {"column", "light", "bell", "spire"} and wells["column"]["decks"] == [1, 2, 3] and
          wells["bell"]["decks"] == [1] and wells["spire"]["decks"] == [0, 1] and wells["light"]["decks"] == [1] and
          all(inside_ext(w_["box"]) for w_ in m["wells"]), "wells: the Vital Column, the light-shaft, the Bell-Well, the Spark "
          "spire, in the extent (P-1 (a): %s)" % sorted(wells))
    col = wells["column"]["box"]
    cx, cz = (col[0] + col[3] + 1) / 2.0, (col[2] + col[5] + 1) / 2.0
    check(math.hypot(cx - (h["x"] + 0.5 * ((plan["w"] + 1) % 2)), cz - (h["z"] + 0.5 * ((plan["d"] + 1) % 2))) < 1.5 and
          col[1] <= oy - 36 and col[4] >= oy - 5, "the column stands on the hive's centre, from deck 3 to under the surface "
          "(%s; the hive at %d, %d)" % (col, h["x"], h["z"]))
    rooms = plan["rooms"]
    check(len(m["halls"]) == len(rooms) and all(x["name"] and x["deck"] == rooms[x["id"]]["deck"] for x in m["halls"]) and
          all(inside_ext(x["box"]) for x in m["halls"]), "halls: every room with its deck and a name (%d)" % len(m["halls"]))
    names = {x["id"]: x["name"] for x in m["halls"]}
    check(names.get("sanguine") == ROOM_TITLES["sanguine"] and names.get("landing_d1") == "The Breath Hall" and
          names.get("spoke1_n") == "The North Spoke" and names.get("d1_alcove1", "D1 Alcove1") == "D1 Alcove1",
          "halls[].name from hive2.ROOM_TITLES, the rest the key title-cased (%s, %s, %s)" %
          (names.get("sanguine"), names.get("landing_d1"), names.get("spoke1_n")))
    # the names are player-facing: the words suite's rules over every one (the table's and the title-cased keys alike)
    import test_hollow_words as WS
    rules = [rx for _, rx in WS.RULE_LISTS] + [WS.STRIP, WS.CAUL_WOMB, WS.WET]
    bad = [nm for nm in list(names.values()) + list(ROOM_TITLES.values()) if any(rx.search(nm) for rx in rules)]
    check(not bad, "every hall's name passes the words suite's rules (%d names; %s)" % (len(names) + len(ROOM_TITLES), bad[:3]))
    # world coordinates, checked against the records Devices.make placed (another path): one stands before every device in
    # its room's box, and its anchor is in or at the box, a machine that fills a bay of the wall (Arbour, Murmur Shell,
    # Consoler) up to three blocks behind the wall's face
    hb = {x["id"]: x["box"] for x in m["halls"]}

    def outside(b, p):
        """blocks p lies outside the box: across, and up or down"""
        return max(b[0] - p[0], p[0] - b[3], b[2] - p[2], p[2] - b[5]), max(b[1] - p[1], p[1] - b[4])
    off = [d["id"] for d in h["devices"].values() if d.get("room") in hb and not
           (max(outside(hb[d["room"]], d["stand"])) <= 1 and outside(hb[d["room"]], d["a"])[0] <= 3 and outside(hb[d["room"]], d["a"])[1] <= 1)]
    n_room = sum(1 for d in h["devices"].values() if d.get("room") in hb)
    check(n_room > 20 and not off, "world coordinates: every device stands in its hall's box or in a bay of its wall, its stand in the hall (%d devices; off: %s)" % (n_room, off[:3]))
    st_ = {x["id"]: x for x in plan["stairs"]}
    check(m["portals"] and all(pp["id"] in st_ and pp["a"] == st_[pp["id"]]["from"] and pp["b"] == st_[pp["id"]]["to"] and
                               inside_ext(pp["box"], 2) for pp in m["portals"]) and
          {(pp["a"], pp["b"]) for pp in m["portals"]} >= {(0, 1), (1, 2), (2, 3)},
          "portals: the stair runs with the decks they join (%s)" % sorted({(pp["a"], pp["b"]) for pp in m["portals"]}))
    types = {r["type"] for r in m["runs"]}
    check(len(m["runs"]) == len(plan["tubes"]) and types <= {"trachea", "nerve", "shaft", "sap", "water", "heat", "power", "speak",
                                                            "optic", "haem", "ichor", "plasma"} and
          all(r["deck"] in (0, 1, 2, 3) and len(r["pts"]) >= 2 and all(ext[0] - 2 <= q[0] <= ext[2] + 3 and ext[1] - 2 <= q[2] <= ext[3] + 3
                                                                       for q in r["pts"]) for r in m["runs"]),
          "runs: every vein and main, its type, deck and points in the world (%d; %s)" % (len(m["runs"]), sorted(types)))
    # stations: the point s metres along the run (the message's world points) is the run's nearest to the dock the record
    # has (world) - another path than the message's own sum over the plan's local points
    runs = {r["id"]: r["pts"] for r in m["runs"]}
    docks = {st["dev"]: st["dock"] for st in h["a"].get("stations") or ()}
    bad = []
    gaps = []
    for st in m["stations"]:
        pts = runs.get(st["run"])
        dock = docks.get(st["dev"])
        if not pts or dock is None:
            bad.append((st["dev"], "no run or dock"))
            continue
        c = (dock[0] + 0.5, dock[1] + 0.5, dock[2] + 0.5)
        left, q, best = float(st["s"]), None, None
        for a, b in zip(pts, pts[1:]):
            ln = math.dist(a, b)
            ab = [b[k] - a[k] for k in range(3)]
            t = 0.0 if ln <= 0 else max(0.0, min(1.0, sum((c[k] - a[k]) * ab[k] for k in range(3)) / (ln * ln)))
            dd = math.dist([a[k] + ab[k] * t for k in range(3)], c)
            best = dd if best is None else min(best, dd)
            if q is None and left <= ln + 0.05:
                tt = min(1.0, left / ln) if ln > 0 else 0.0
                q = [a[k] + ab[k] * tt for k in range(3)]
            left -= ln
        dq = math.dist(q, c) if q is not None else None
        gaps.append(round(best, 2) if best is not None else None)
        if q is None or best is None or dq > best + 0.1 or best > 8.0:
            bad.append((st["dev"], st["s"], q, dock, best))
    check(m["stations"] and len(m["stations"]) == len(plan["stations"]) and not bad,
          "stations: s metres along the run is the run's nearest point to each Throatway's dock (%d stations; the run passes "
          "%s m from the docks - a ceiling vein over the dock; %s)" % (len(m["stations"]), gaps, bad[:2]))
    check(len(m["tanks"]) == 6 and {t["kind"] for t in m["tanks"]} == {"cistern", "sap", "haem", "gel", "serum", "resin"} and
          all(inside_ext(t["box"]) for t in m["tanks"]), "tanks: the six reserved volumes in the world (%s)" %
          sorted(t["kind"] for t in m["tanks"]))
    to_world, rot = ST.transform(h, plan)
    al0 = {a["id"]: a for a in plan["alcoves"]}
    check(len(m["buds"]) == len(plan["alcoves"]) and all(b["id"] in al0 and b["a"] == list(to_world(*al0[b["id"]]["a"])) and
                                                       b["f"] == (al0[b["id"]]["f"] + rot) & 3 and b["gr"] == 0.0 and b["kinds"]
                                                       for b in m["buds"]),
          "buds: every growth slot not grown, its anchor in the world, facing turned with the hive, no growth (%d)" % len(m["buds"]))
    # PD-1: every one of the 33 new kinds in this hive's plan
    miss = [k for k in T.NEW_KINDS if plan["counts"].get(k, 0) < 1]
    check(not miss, "PD-1: %s (%s %s) builds every one of the 33 new kinds (missing: %s)" % (hid, h["size"], h["doctrine"], miss))
    # never for a v1 hive
    check(H.plan_msg(h1) is None, "no plan message for a v1 hive (%s)" % h1["id"])


def sec_sends(X):
    s, H, h, h1, app = X.s, X.H, X.h2, X.h1, X.app
    hid = h["id"]
    ws2 = FakeWS()
    conn2 = app.connect(ws2)
    s._handle(conn2, {"t": "join", "mature": True})
    got = ws2.of("plan")
    check(len(got) == 1 and got[0]["hive"] == hid and not ws2.of("plan", h1["id"]),
          "a browser joining gets the v2 hive's plan, once, and none for the v1 hive (%s)" % [g["hive"] for g in got])
    X.conn2, X.ws2 = conn2, ws2
    # within 220 m: a hive the browsers have not had gets its plan when the player first comes near
    p = s.player
    H._plans_out.discard(hid)
    away = [h["x"] + 400.0, p.pos[1], h["z"]]
    p.pos = list(away)
    X.ws.sent.clear()
    ticks(s, 30)
    far = len(X.ws.of("plan", hid))
    p.pos = [h["x"] + 150.0, p.pos[1], h["z"]]
    ticks(s, 30)
    near = len(X.ws.of("plan", hid))
    ticks(s, 30)
    again = len(X.ws.of("plan", hid))
    check(far == 0 and near == 1 and again == 1, "within 220 m of it the plan goes out, once (beyond: %d, within: %d, a second "
          "later: %d)" % (far, near, again))
    # near the v1 hive: never
    H._plans_out.discard(h1["id"])
    p.pos = [h1["x"] + 20.0, p.pos[1], h1["z"]]
    X.ws.sent.clear()
    ticks(s, 30)
    check(not X.ws.of("plan", h1["id"]), "never for the v1 hive, however near")


def sec_consoles(X):
    from sentient.hollow import stamp as ST
    H, h = X.H, X.h2
    plan = H.plans[h["id"]]
    cons = h.get("consoles")
    built = {d["id"] for d in h["devices"].values()}
    want = {}
    to_world, rot = ST.transform(h, plan)
    for c in plan["consoles"]:
        did = "%s:%s" % (h["id"], c["dev"])
        if did in built:
            want["%d,%d,%d" % tuple(to_world(*c["cell"]))] = did
    check(isinstance(cons, dict) and cons == want, "hive['consoles'] lists the consoles of the devices in the record (%d; of %d "
          "planned - the rest belong to kinds not live yet)" % (len(cons or {}), len(plan["consoles"])))
    # every planned console, once its device is in the record: keys "x,y,z" (world cells), values the device ids
    fake = dict(h, devices={"%s:%s" % (h["id"], c["dev"]): {} for c in plan["consoles"]})
    allc = H._consoles_of(fake, plan)
    ok = len(allc) == len({tuple(c["cell"]) for c in plan["consoles"]}) and all(
        allc.get("%d,%d,%d" % tuple(to_world(*c["cell"]))) == "%s:%s" % (h["id"], c["dev"]) for c in plan["consoles"])
    sample = sorted(allc.items())[:2]
    check(ok and all(k.count(",") == 2 and all(p_.lstrip("-").isdigit() for p_ in k.split(",")) for k in allc),
          "the consoles map: every planned console as 'x,y,z' of its world cell -> its device's id (%d; e.g. %s)" % (len(allc), sample))


def sec_grow(X):
    from sentient.world import blocks as B
    from sentient.hollow import stamp as ST, hive_gen2 as G2
    s, H, h, h1, w = X.s, X.H, X.h2, X.h1, X.s.world
    hid = h["id"]
    plan = H.plans[hid]
    to_world, rot = ST.transform(h, plan)
    from sentient.hollow import kindspec as KS
    from sentient.hollow.devices import KINDS
    # (the kinds a hive builds already: a stub of a later wave is in KINDS too, and nothing of it is ever grown)
    v1_slots = [a for a in plan["alcoves"] if a.get("spec") and a["spec"]["kind"] in KINDS and KS.live(a["spec"]["kind"])]
    if not check(len(v1_slots) >= 3, "%s has three free growth slots of kinds a hive builds (%s)" % (hid, [a["id"] for a in v1_slots])):
        return
    shells = [a for a in plan["alcoves"] if a.get("spec") is None]
    # (refusals first: nothing changes)
    g0 = list(h.get("grown") or ())
    r1 = H.grow_device(h1, "grow:frame:1")
    r2 = H.grow_device(h, "grow:nonesuch:1")
    r3 = H.grow_device(h, v1_slots[0]["id"], kind="vigil")
    r4 = H.grow_device(h, shells[0]["id"], kind="frame") if shells else None
    from hollowstand import lives
    with lives():                                        # (the first kinds alone are live here: the Vigil is a shell again)
        r5 = H.grow_device(h, shells[0]["id"], kind="vigil") if shells else None
    check(r1 is None and r2 is None and r3 is None and r4 is None and r5 is None and list(h.get("grown") or ()) == g0,
          "grow_device refuses a v1 hive, no such slot, a kind the slot does not take, a kind with no device (the Vigil's "
          "shell) - and changes nothing")

    def world_of(al):
        return list(to_world(*al["a"]))
    # pick by chunk: one loaded (and stamped), one saved and unloaded, one never saved and unloaded
    p = s.player
    a_load, a_saved, a_fresh = v1_slots[0], v1_slots[1], v1_slots[2]
    keys = {al["id"]: (world_of(al)[0] >> 4, world_of(al)[2] >> 4) for al in (a_load, a_saved, a_fresh)}
    if len(set(keys.values())) < 3:
        # (two slots in one chunk: look for slots in three different chunks)
        seen, pick = set(), []
        for al in v1_slots:
            k = (world_of(al)[0] >> 4, world_of(al)[2] >> 4)
            if k not in seen:
                seen.add(k)
                pick.append(al)
        if not check(len(pick) >= 3, "three free v1 growth slots in three chunks (%d)" % len(pick)):
            return
        a_load, a_saved, a_fresh = pick[:3]
        keys = {al["id"]: (world_of(al)[0] >> 4, world_of(al)[2] >> 4) for al in (a_load, a_saved, a_fresh)}
    # -- 1. a loaded chunk -----------------------------------------------------------------------------------------------
    al = a_load
    wa = world_of(al)
    p.pos = [wa[0] + 0.5, wa[1] + 0.01, wa[2] + 0.5]
    load_round(s, wa[0], wa[2], r=1)
    until(s, 400, lambda: not H.stamper.queue)
    ticks(s, 5)
    X.ws.sent.clear()
    n0 = len(h["devices"])
    dev = H.grow_device(h, al["id"])
    kind = al["spec"]["kind"]
    bid = B.HOLLOW_DEVICE.get(kind)
    t = w.get_tile(*dev["a"]) if dev else None
    states = [x for x in X.ws.sent if x.get("t") == "hdev_state" and dev and x.get("pos") == dev["a"]]
    check(dev is not None and dev["id"] == "%s:%s" % (hid, al["id"]) and dev["kind"] == kind and h["devices"].get(dev["id"]) is dev
          and len(h["devices"]) == n0 + 1 and {"slot": al["id"], "kind": kind} == {k: v for k, v in (h["grown"][-1]).items() if k != "t"},
          "grow_device %s (%s, a loaded chunk): its record, in hive['grown'] (%s)" % (al["id"], kind, h.get("grown")))
    check(dev is not None and dev["a"] == wa and w.get(*wa) == bid and w.get_meta(*wa) == ST.world_meta(bid, al["spec"]["f"], rot)
          and t and t.get("type") == "hdev" and t.get("dev") == dev["id"] and t.get("kind") == kind and
          t.get("occ") == [None] * int(al["spec"]["slots"]) and H.devices.at(wa) == (h, dev),
          "... its blocks and its tile in the world at once, Devices.at finds it (block %s, tile %s)" % (w.get(*wa), t))
    check(states, "... and its tile pushed to the browsers (hdev_state x%d)" % len(states))
    m = H.plan_msg(h)
    check(al["id"] not in {b["id"] for b in m["buds"]} and all(a_["id"] != al["id"] for a_ in plan["alcoves"]) and
          any(d_["id"] == al["id"] and d_.get("grown") for d_ in plan["devices"]),
          "the plan meta follows: the slot is a device now, no longer a bud")
    check(H.grow_device(h, al["id"]) is None, "the same slot does not grow twice")
    # -- 2. a saved chunk, not loaded: queued, made when it loads (before the tile push) -----------------------------------
    al = a_saved
    wa = world_of(al)
    key = keys[al["id"]]
    load_round(s, wa[0], wa[2], r=0)
    until(s, 400, lambda: not H.stamper.queue)
    c = w.chunks.get(key)
    if c is not None:
        c.touched = True                         # (a chunk the player changed once: saved, never stamped again)
        c.dirty = True
    unload(w, key)
    check(key not in w.chunks and saved(w, key), "the second slot's chunk %s is saved and not loaded" % (key,))
    dev2 = H.grow_device(h, al["id"])
    q = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == key]
    bid2 = B.HOLLOW_DEVICE.get(al["spec"]["kind"])
    check(dev2 is not None and q and any(e["cell"] == wa and e["bid"] == bid2 and (e.get("tile") or {}).get("dev") == dev2["id"]
                                         for e in q),
          "grow_device %s (a saved chunk not loaded): its record, its writes queued in hive['edits'] (%d)" % (al["id"], len(q)))
    load_round(s, wa[0], wa[2], r=0)
    ticks(s, 3)
    t2 = w.get_tile(*wa)
    left = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == key]
    check(w.get(*wa) == bid2 and t2 and t2.get("dev") == (dev2 or {}).get("id") and not left,
          "... made by _on_chunk when the chunk loads: block %s, tile %s; the queue empty for it (%d left)" %
          (w.get(*wa), (t2 or {}).get("dev"), len(left)))
    # -- 3. a chunk never saved, not loaded: its stamp has it ---------------------------------------------------------------
    al = a_fresh
    wa = world_of(al)
    key = keys[al["id"]]
    if key in w.chunks and not saved(w, key):
        with w.lock:                             # (dropped unsaved: its edits were the tiles' pushes only - a chunk never
            w.chunks.pop(key, None)              # saved, as an unseen hive's chunks are, generated afresh when it loads)
            w.payload_cache.pop(key, None)
        w.nav_cache.pop(key, None)
    if key in w.chunks or saved(w, key):
        check(False, "the third slot's chunk %s neither loaded nor saved (loaded %s, saved %s)" % (key, key in w.chunks, saved(w, key)))
        return
    dev3 = H.grow_device(h, al["id"])
    q3 = [e for e in h.get("edits") or () if (e["cell"][0] >> 4, e["cell"][2] >> 4) == key]
    load_round(s, wa[0], wa[2], r=0)
    ticks(s, 3)
    bid3 = B.HOLLOW_DEVICE.get(al["spec"]["kind"])
    t3 = w.get_tile(*wa)
    check(dev3 is not None and not q3 and w.get(*wa) == bid3 and t3 and t3.get("dev") == dev3["id"],
          "grow_device %s (a chunk never saved): nothing queued; generated afresh, its stamp has the device (block %s, tile %s)"
          % (al["id"], w.get(*wa), (t3 or {}).get("dev")))
    # the published stamp is what a plan rebuilt from the seed with hive["grown"] compiles to (the restore at the next load)
    rebuilt = G2.build_hive2(int(h["seed"]), h["doctrine"], h["size"], grown=h["grown"])
    full = ST.compile_hive2(h, rebuilt)
    pub = H.stamper.hives[hid]

    def norm(e):
        return (sorted(e.cells), sorted((i, json.dumps(t_, sort_keys=True)) for i, t_ in e.tiles),
                [(i, bytes(a.tobytes() if hasattr(a, "tobytes") else bytes(a)), bytes(mm)) for i, a, mm in e.runs])
    diff = [k for k in set(full) | set(pub) if k not in full or k not in pub or norm(full[k]) != norm(pub[k])]
    check(not diff, "the stamp published with the grown devices equals a plan rebuilt with hive['grown'], compiled (%d chunks "
          "differ: %s)" % (len(diff), sorted(diff)[:3]))
    X.grown = [dev, dev2, dev3]


def sec_place(X):
    from sentient.world import blocks as B
    s, H, h, w = X.s, X.H, X.h2, X.s.world
    go = h["a"]["gate_out"]
    seen = []

    def lis(x, y, z, bid, meta, cause):
        seen.append(((x, y, z), bid, cause))
    from sentient.hollow import route as RT
    from sentient.ai import nav
    spot = RT.gate_spot(H, h)                            # (outside the walls, clear of the hive: no walk of it is barred)
    load_round(s, spot[0], spot[2], r=1)
    c0 = nav.nearest_standable(w, int(math.floor(spot[0])) + 3, int(math.floor(spot[1])), int(math.floor(spot[2])), 4)
    cell = tuple(c0) if c0 else None
    if not check(cell is not None, "a free cell outside the gate to mend a wall in"):
        return
    bone = B.bid("hollow_bone")
    w.listeners.append(lis)
    try:
        r = H.place_blocks(h, [{"cell": list(cell), "bid": bone, "meta": 0, "tile": None}])
    finally:
        w.listeners.remove(lis)
    key = (cell[0] >> 4, cell[2] >> 4)
    wr = H._wright_of(h)
    hits = [x for x in seen if x[0] == cell]
    check(r["now"] == 1 and w.get(*cell) == bone and hits and hits[-1][2] == ("npc", wr) and w.chunks[key].touched,
          "place_blocks to a loaded chunk: written now, tracked, the cause ('npc', %s - a Wright of the hive) (%s)" %
          (wr, hits[-1][2] if hits else None))
    # an unloaded, saved chunk: queued, then made by _on_chunk
    unload(w, key)
    cell2 = (cell[0], cell[1] + 1, cell[2])
    r2 = H.place_blocks(h, [{"cell": list(cell2), "bid": bone, "meta": 0, "tile": None}], by="wright-x")
    q = [e for e in h["edits"] if tuple(e["cell"]) == cell2]
    check(r2["queued"] == 1 and q and q[0]["by"] == "wright-x", "place_blocks to a saved chunk not loaded: queued (%s)" % r2)
    seen.clear()
    w.listeners.append(lis)
    try:
        load_round(s, cell[0], cell[2], r=0)
        ticks(s, 3)
    finally:
        w.listeners.remove(lis)
    hits = [x for x in seen if x[0] == cell2]
    check(w.get(*cell2) == bone and hits and hits[-1][2] == ("npc", "wright-x") and
          not [e for e in h["edits"] if tuple(e["cell"]) == cell2], "... made when it loads, by _on_chunk, with its cause")
    # the chunk hook for a chunk dropped again before the hook ran: its queued writes wait for its next load (never lost)
    unload(w, key)
    cell4 = (cell[0], cell[1] + 2, cell[2])
    r4 = H.place_blocks(h, [{"cell": list(cell4), "bid": bone, "meta": 0, "tile": None}], by="wright-y")

    class _Gone:
        cx, cz = key
    H._on_chunk(_Gone())
    kept = [e for e in h["edits"] if tuple(e["cell"]) == cell4]
    load_round(s, cell[0], cell[2], r=0)
    ticks(s, 3)
    check(r4["queued"] == 1 and kept and w.get(*cell4) == bone and not [e for e in h["edits"] if tuple(e["cell"]) == cell4],
          "a queued write whose chunk is gone again when its hook runs stays queued (%d kept), and is made at the next load "
          "(block %s)" % (len(kept), w.get(*cell4)))
    # a loaded chunk still waiting for its stamp (a hive founded beside the player, one restored from the worker - the
    # Stamper's queue): the hive's write stamps it first - a tracked write marks a chunk touched, and the stamp passes a
    # touched chunk by for good
    from sentient.world.chunk import H as CH
    hid = h["id"]
    pub = H.stamper.hives.get(hid) or {}
    pk = (int(math.floor(s.player.pos[0])) >> 4, int(math.floor(s.player.pos[2])) >> 4)
    cand = [k for k in sorted(pub) if k not in w.chunks and not saved(w, k) and k != pk and
            len([c_ for c_ in pub[k].cells if c_[1]]) >= 2 and len(H.stamper.by_chunk.get(k) or ()) == 1]
    if not check(cand, "a chunk of %s's stamp neither loaded nor saved, with blocks of the hive in it (%d)" % (hid, len(cand))):
        return
    k5 = cand[0]                                    # (the first in order: no choice made by how far the loading had got)
    held = [f for f in w.prepare if f == H.stamper._prepare]
    for f in held:
        w.prepare.remove(f)
    try:
        w.request(*k5)
        w.wait_chunk(k5[0], k5[1], 60)
    finally:
        for f in held:
            w.prepare.insert(0, f)
    c5 = w.chunks.get(k5)
    H.stamper.queue_loaded([k5])
    waiting = c5 is not None and ("hive:" + hid) not in (c5.structures or ()) and not c5.touched and k5 in H.stamper.queue

    def world_of(idx):
        col, y_ = divmod(idx, CH)
        return (k5[0] * 16 + (col >> 4), y_, k5[1] * 16 + (col & 15))
    fin, fmeta = {}, {}
    for (i_, b_, m_) in pub[k5].cells:              # (the stamp's cells come last, the last one for a cell wins)
        fin[i_], fmeta[i_] = b_, m_ & 255
    solid = [i_ for i_ in sorted(fin) if fin[i_]]

    def doorish(b_):
        return "door" in B.block_name(b_)            # (a door's meta is its state: the hive opens and shuts them)
    i_a = next((i_ for i_ in solid if w.get(*world_of(i_)) != fin[i_] and not doorish(fin[i_])),
               next((i_ for i_ in solid if w.get(*world_of(i_)) != fin[i_]), solid[0]))     # (a cell the stamp changes)
    a5, ba5 = world_of(i_a), fin[i_a]
    # the written cell: another of the stamp's cells, and a block it does not put there - the stamp comes first, so a write
    # of the very block it lays would rightly find it already there (now 0: _write_block's "the world holds it")
    i_b = next((i_ for i_ in reversed(solid) if i_ != i_a and fin[i_] != bone), None)
    if i_b is None:
        i_b = next(i_ for i_ in reversed(solid) if i_ != i_a)
    wb = bone if fin[i_b] != bone else B.bid("hollow_resin")
    b5 = world_of(i_b)
    before = w.get(*a5)
    r5 = H.place_blocks(h, [{"cell": list(b5), "bid": wb, "meta": 0, "tile": None}], by="wright-z")
    ticks(s, 3)
    c5b = w.chunks.get(k5)
    check(waiting and before != ba5 and r5["now"] == 1 and c5b is not None and ("hive:" + hid) in (c5b.structures or ()) and
          w.get(*a5) == ba5 and w.get(*b5) == wb and k5 not in H.stamper.queue,
          "place_blocks into a loaded chunk still waiting for its stamp (%s, queued %s): stamped first - the hive's block at "
          "%s is there (%s; before: %s) - then the write (%s, over the stamp's %s: %s)" % (
              k5, waiting, list(a5), w.get(*a5), before, wb, fin[i_b], w.get(*b5)))
    # the stamp lays a chunk's cells as its published list reads, the last one for a cell winning (what growth's writes
    # build on): every cell of it but the one just written holds the published block and its meta; and a write of the
    # block (and meta) the stamp already laid is nothing to do
    off = [(list(world_of(i_)), (b_, fmeta[i_]), (w.get(*world_of(i_)), w.get_meta(*world_of(i_))))
           for i_, b_ in sorted(fin.items())
           if i_ != i_b and (w.get(*world_of(i_)) != b_ or (not doorish(b_) and w.get_meta(*world_of(i_)) != fmeta[i_]))]
    r6 = H.place_blocks(h, [{"cell": list(a5), "bid": ba5, "meta": fmeta[i_a], "tile": None}], by="wright-z")
    check(not off and r6 == {"now": 0, "queued": 0, "stamp": 0},
          "... the stamped chunk holds its published cells and their metas, the last one for a cell winning (%d of %d "
          "differ: %s); a write of the block and meta the stamp laid finds them there (%s)" % (
              len(off), len(fin) - 1, off[:3], r6))


def sec_bud(X):
    s, H, h, h1 = X.s, X.H, X.h2, X.h1
    plan = H.plans[h["id"]]
    aid = plan["alcoves"][0]["id"]
    X.ws.sent.clear()
    for i in range(101):
        H.send_bud(h, aid, i / 100.0)
    got = [x["gr"] for x in X.ws.of("bud", h["id"]) if x.get("id") == aid]
    want = [round(k * 0.05, 2) for k in range(21)]
    check(got == want, "bud: a fake growth 0 -> 1 in 0.01s sends one message a 0.05 step crossed (%d: %s ... %s)" %
          (len(got), got[:3], got[-2:]))
    X.ws.sent.clear()
    check(not H.send_bud(h1, "grow:frame:1", 0.5) and not X.ws.of("bud"), "nothing for a v1 hive")
    # a growth queued in the economy shows in the plan message's buds; the levels message follows the plan
    from sentient.hollow import economy as ECO
    ECO.init_eco(h, plan, s.clock.t)
    aid2 = plan["alcoves"][1]["id"]
    h["eco"]["growth"]["queue"] = [{"slot": aid2, "kind": plan["alcoves"][1].get("kinds", [None])[0], "gr": 0.37}]
    b = {x["id"]: x["gr"] for x in H.plan_msg(h)["buds"]}
    check(b.get(aid2) == 0.35 and b.get(aid) == 0.0, "a queued growth's progress in the buds, by 0.05 steps (%s)" % b.get(aid2))
    h["eco"]["growth"]["queue"] = []
    ws3 = FakeWS()
    conn3 = X.app.connect(ws3)
    X.s._handle(conn3, {"t": "join", "mature": True})
    seq = [x.get("kind") for x in ws3.sent if isinstance(x, dict) and x.get("t") == "hollow" and x.get("hive") == h["id"]]
    check(seq[:2] == ["plan", "levels"], "with its ledger, the levels message follows the plan on a join (%s)" % seq[:3])
    X.app.disconnect(conn3)


def sec_api(X):
    import urllib.request
    import urllib.error
    from sentient.persist import writer
    s, H, h, h1, app = X.s, X.H, X.h2, X.h1, X.app
    key = H.admin_key
    writer.flush()
    kf = os.path.join(s.dir, "hollow_admin.key")
    check(os.path.exists(kf) and open(kf).read().strip() == key and len(key) >= 16,
          "the tools API's key is kept in the world's own folder (%s)" % os.path.basename(kf))
    c0, b0, _ = s.http_get("hollow/plan", {"hive": h["id"]})
    c1, b1, _ = s.http_get("hollow/plan", {"hive": h["id"], "key": "nope"})
    c2, b2, _ = s.http_get("hollow/plan", {"hive": h["id"], "key": key})
    c3, b3, _ = s.http_get("hollow/plan", {"hive": h1["id"], "key": key})
    check(c0 == 403 and c1 == 403 and c2 == 200 and b2 == H.plan_msg(h) and c3 == 404,
          "GET /api/hollow/plan: refused without the key and with a wrong one (%d, %d), the plan for the admin (%d), none for "
          "a v1 hive (%d)" % (c0, c1, c2, c3))
    mgr = s.npcs
    out = [nid for nid in H.captives_of(h) if nid not in mgr.active and (mgr.index.get(nid) or {}).get("pos_valid")]
    nid = out[0] if out else None
    c4, b4, _ = s.http_get("hollow/activate", {"nid": nid})
    still_out = nid is not None and nid not in mgr.active
    if nid is not None:
        pos = mgr.index[nid]["pos"]
        unload(s.world, (int(pos[0]) >> 4, int(pos[2]) >> 4))          # (her chunk not loaded: the tour flies there first)
        cp, bp, _ = s.http_get("hollow/activate", {"nid": nid, "key": key})
        check(cp == 200 and bp.get("pending") and not bp.get("ok") and nid not in mgr.active,
              "... for the admin, while her chunk is not loaded yet: pending, to be asked again (%s)" % bp)
        load_round(s, pos[0], pos[2], r=0)
    c5, b5, _ = s.http_get("hollow/activate", {"nid": nid, "key": key})
    check(nid is not None and c4 == 403 and still_out, "GET /api/hollow/activate refused without the key (%d; she stays "
          "out of the world: %s)" % (c4, still_out))
    check(nid is not None and c5 == 200 and b5.get("ok") and nid in mgr.active,
          "... and for the admin it brings her into the world (%s: %s)" % (nid, b5))
    # through the real HTTP server (sentient/net/server.py's /api/ dispatch)
    from sentient.net.server import serve
    srv, th, port = serve(app, os.path.join(ROOT, "web"), port=19000 + random.randrange(500))

    def get(url):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, None
    try:
        base = "http://127.0.0.1:%d/api/hollow/plan?hive=%s" % (port, h["id"])
        st0, _ = get(base)
        st1, body = get(base + "&key=" + key)
    finally:
        srv.shutdown()
        srv.server_close()
    check(st0 == 403 and st1 == 200 and isinstance(body, dict) and body.get("kind") == "plan" and body.get("hive") == h["id"],
          "through the HTTP server: 403 without the key, the plan with it (%s, %s)" % (st0, st1))
    # hollow_admin hive_found {size, doctrine}: a joined browser founds it; a socket that never joined is refused
    wsx = FakeWS()
    conn_x = app.connect(wsx)
    t = max((t_ for t_ in s.towns if not t_.get("destroyed")),
            key=lambda t_: min(math.hypot(t_["x"] - x_["x"], t_["z"] - x_["z"]) for x_ in H.hives.values()))
    nj = len(H.jobs)
    s._handle(conn_x, {"t": "hollow_admin", "op": "hive_found", "pos": [t["x"], 64, t["z"]], "size": "small", "doctrine": "choir"})
    refused = [x for x in wsx.sent if x.get("t") == "notify" and "admin" in (x.get("text") or "")]
    check(len(H.jobs) == nj and refused, "hollow_admin from a socket that never joined is refused (%s)" % [x.get("text") for x in refused])
    app.disconnect(conn_x)
    n_h = len(H.hives)
    s._handle(X.conn, {"t": "hollow_admin", "op": "hive_found", "pos": [t["x"], 64, t["z"]], "size": "small", "doctrine": "choir"})
    job = H.jobs[-1] if len(H.jobs) > nj else None
    check(job is not None and job.size == "small" and job.doctrine == "choir",
          "hollow_admin hive_found {size, doctrine} from the joined browser starts that founding (%s %s)" %
          (getattr(job, "size", None), getattr(job, "doctrine", None)))
    until(s, 1500, lambda: not H.jobs, every=1)
    new = [x for x in H.hives.values() if x["id"] not in X.before_admin and x is not h]
    if len(H.hives) > n_h and new:
        hn = new[-1]
        from sentient.hollow.hive2 import table as T
        pn = H.plans.get(hn["id"]) or {}
        miss = [k for k in T.NEW_KINDS if (pn.get("counts") or {}).get(k, 0) < 1]
        check(hn["size"] == "small" and hn["doctrine"] == "choir" and int(hn.get("gen", 1)) == 2 and not miss,
              "... and %s grows: small, choir, generator v2, every one of the 33 new kinds (missing %s)" % (hn["id"], miss))
    else:
        texts = [x.get("text") for x in X.ws.sent if x.get("t") == "notify"]
        print("     (no room for the admin's small hive near %s: %s)" % (t.get("name"), texts[-1:]))


def sec_band(X):
    from sentient.hollow import dev_maw as DM, dev_cradle as DCR
    from sentient.life.memory import GAME_DAY
    s, H, h = X.s, X.H, X.h2
    mgr = s.npcs
    every = H.captives_of(h)
    caps = [nid for nid in every if nid not in mgr.active]
    sent_out = []
    if len(caps) < 2:
        # (the earlier sections keep the player by this hive for a number of ticks that a loaded machine stretches - its
        # stamp's queue empties more slowly - so the activation may have brought every captive into the world: two of them
        # go back out of it, their records written from the world as they are)
        for nid in [x for x in every if x in mgr.active][:2]:
            mgr.release(nid)
            sent_out.append(nid)
        caps = [nid for nid in every if nid not in mgr.active]
    recs = [(nid, mgr.load_record(nid)) for nid in caps[:6]]
    seeded = [(nid, r) for nid, r in recs if r]
    check(seeded and all((r.get("med") or {}).get("band") == DM.band_of(h, nid) and "mark" not in (r.get("med") or {}) and
                         (r.get("taken") or {}).get("band") == DM.band_of(h, nid) and (r.get("taken") or {}).get("mark") is True
                         and ((mgr.index.get(nid) or {}).get("med") or {}).get("band") == DM.band_of(h, nid)
                         for nid, r in seeded),
          "the founding's seeded captives wear the hive's band - in her record and the index - and no glyph (%d of %d; %d "
          "sent back out of the world first)" % (len(seeded), len(every), len(sent_out)))
    # the out-of-world intake bands her too
    woman = next((nid for nid, sm in mgr.index.items() if nid not in mgr.active and sm.get("alive") and sm.get("sex") == "f"
                  and 20 <= (sm.get("age") or 0) < 50 and not sm.get("ax") and not sm.get("party")), None)
    if check(woman is not None, "a woman of a town out of the world"):
        ok = H.abduct_record(h, woman, how="raid")
        r = mgr.load_record(woman) or {}
        check(ok and (r.get("med") or {}).get("band") == DM.band_of(h, woman) and "mark" not in (r.get("med") or {}) and
              ((mgr.index.get(woman) or {}).get("med") or {}).get("band"),
              "the out-of-world intake bands her, never marks her (%s)" % (r.get("med") or {}).get("band"))
    # escaped: the band comes off, no scar is written; an older glyph fades within three game days
    if len(seeded) < 2:
        return
    a, b = seeded[0][0], seeded[1][0]
    rb = mgr.load_record(b)
    rb.setdefault("med", {})["mark"] = True                 # (an older save's glyph on her hand - and the index's mirror)
    mgr._write(rb)
    smb = mgr.index.get(b) or {}
    smb.setdefault("med", {})["mark"] = True
    for nid in (a, b):
        if ((mgr.index.get(nid) or {}).get("taken") or {}).get("dev"):
            H.devices.release_record(nid, "rescued")
        H.escaped(nid, h, why="rescued")
    ra, rb = mgr.load_record(a), mgr.load_record(b)
    now = s.clock.t
    check("band" not in (ra.get("med") or {}) and "band" not in ((mgr.index.get(a) or {}).get("med") or {}) and
          (ra.get("med") or {}).get("mark") in (None, False) and "taken" not in ra and (ra.get("was_taken") or {}).get("back"),
          "escaped: the hive's band is off her wrist - her record and the index - and nothing on her skin (%s)" % ra.get("med"))
    check((rb.get("med") or {}).get("mark") is True and DCR.mark_glows(rb, now) and not DCR.mark_glows(rb, now + 3.01 * GAME_DAY)
          and "band" not in (rb.get("med") or {}), "escaped with an older glyph: never a scar written - it fades within three "
          "game days (%s)" % (rb.get("med") or {}).get("mark"))


def sec_marker(X):
    """Audit 2 #10's server part (sim/travel.py, the coordinator's hand-off of WP-14's patch): a map marker the browser
    sends with a deck's height inside a v2 hive keeps it - so the per-deck map can show that deck - and every other one
    gets the land's height; a journey to the deck marker ends on the land above it, never down on the deck."""
    s, H, h, h1 = X.s, X.H, X.h2, X.h1
    p, tr = s.player, s.travel
    x, z = h["x"] + 0.5, h["z"] + 0.5
    ground = tr._map_ground(x, z)
    y2 = int(h["y"]) - 25                           # (deck 2's feet: local -25)
    tr.set_marker({"x": x, "z": z, "y": y2})
    mk = dict(p.marker or {})
    dk = H.deck_of(h, (x, y2, z))
    sent = [m for m in X.ws.sent if isinstance(m, dict) and m.get("t") == "marker"]
    check(mk.get("y") == y2 and dk >= 1 and y2 < ground and sent and (sent[-1].get("marker") or {}).get("y") == y2,
          "a marker sent with a deck's height inside the v2 hive %s keeps it (y %s; deck %s; the land %s) - and the browsers "
          "are told it" % (h["id"], mk.get("y"), dk, ground))
    far = (h["x"] + 700.5, h["z"] + 40.5)
    tr.set_marker({"x": far[0], "z": far[1], "y": 20})
    y_far = (p.marker or {}).get("y")
    tr.set_marker({"x": x, "z": z, "y": ground + 30})
    y_up = (p.marker or {}).get("y")
    tr.set_marker({"x": x, "z": z})
    y_none = (p.marker or {}).get("y")
    x1, z1 = h1["x"] + 0.5, h1["z"] + 0.5
    g1 = tr._map_ground(x1, z1)
    tr.set_marker({"x": x1, "z": z1, "y": g1 - 12})
    y_v1 = (p.marker or {}).get("y")
    check(y_far == tr._map_ground(far[0], far[1]) and y_up == ground and y_none == ground and y_v1 == g1,
          "every other marker gets the land's height: far from every hive (%s; the land %s), above the land in the hive (%s), "
          "without a height (%s), below the land in the v1 hive %s, which has no decks to show (%s; the land %s)" % (
              y_far, tr._map_ground(far[0], far[1]), y_up, y_none, h1["id"], y_v1, g1))
    # a journey to the deck marker: it ends on the land above it
    tr.set_marker({"x": x, "z": z, "y": y2})
    tg = tr._wild_target(tr.destination("marker"))
    for c in list(s.creatures.items.values()):
        if c.alive and c.hostile:
            s.creatures.items.pop(c.id, None)
    keep, mode = list(p.pos), p.gamemode
    p.pos = [h["x"] + 400.5, p.pos[1], h["z"] + 0.5]       # (away from the hive: a journey to make)
    p.pos[1] = float(tr._map_ground(p.pos[0], p.pos[2])) + 0.01
    load_round(s, p.pos[0], p.pos[2], r=1)
    p.gamemode = "creative"                                  # (a journey to the map marker is creative mode's, F4)
    try:
        plan = tr.plan("marker")
        s._handle(X.conn, {"t": "travel", "to": "marker"})
        went = tr.busy()
        if went:
            tr.finish_now()
    finally:
        p.gamemode = mode
    end = list(p.pos)
    check(tg["y"] >= ground and went and not tr.busy() and end[1] >= ground - 3 and end[1] > y2 + 8 and
          math.hypot(end[0] - x, end[2] - z) < 48.0,
          "a journey to the deck marker aims at the land above it (target y %s; the land %s) and ends there (%s; %.0f m from "
          "the marker; set off: %s %s)" % (tg["y"], ground, [round(v, 1) for v in end], math.hypot(end[0] - x, end[2] - z),
                                          went, plan.get("reason") or plan.get("label")))
    p.pos = keep
    tr.set_marker({"clear": True})


SECTIONS = [("the plan message", sec_plan_msg), ("when it is sent", sec_sends), ("the consoles map", sec_consoles),
            ("growth's blocks", sec_grow), ("place_blocks", sec_place), ("buds and levels", sec_bud),
            ("the tools API", sec_api), ("the Maw's band", sec_band), ("the map marker on a deck", sec_marker)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 4242
    keep = "--keep" in sys.argv
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer

    class X:
        pass
    errors.reset()
    data = tempfile.mkdtemp(prefix="hollow_plan_")
    t0 = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Plans", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world (%s)" % (app.job.get("error") or "%.0f s" % (time.time() - t0))):
            return 1
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        X.app, X.s, X.ws, X.conn, X.H = app, s, ws, conn, s.hollow
        load_round(s, s.player.pos[0], s.player.pos[2], 2)
        s.player.body.immortal = True
        ticks(s, 60)
        H = X.H
        X.h2 = found_v2(s, H, "harvest", "medium", 11)
        t1 = time.time()
        towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: -math.hypot(t["x"] - X.h2["x"], t["z"] - X.h2["z"])) \
            if X.h2 else []
        X.h1 = None
        for i, t in enumerate(towns[:8]):
            X.h1 = H.found_hive(t, random.Random(40 + i), "harvest", "small", gen=1)
            if X.h1 is not None:
                break
        if not check(X.h2 is not None and X.h1 is not None and int(X.h2.get("gen", 1)) == 2 and int(X.h1.get("gen", 1) or 1) == 1,
                     "a v2 hive (%s) and a v1 hive (%s) founded (%.0f s)" % ((X.h2 or {}).get("id"), (X.h1 or {}).get("id"),
                                                                           time.time() - t1)):
            return 1
        X.before_admin = set(H.hives)
        ticks(s, 20)
        for name, fn in SECTIONS:
            print("-- " + name, flush=True)
            try:
                fn(X)
            except Exception:
                traceback.print_exc()
                check(False, "%s: the checks ran to the end" % name)
        check(not errors.counts(), "no error in the game loop (%s)" % (errors.counts(),))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        if keep:
            print("     the world is kept in %s" % data)
        else:
            shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
