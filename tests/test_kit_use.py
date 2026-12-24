"""Every furnishing does something (sentient/sim/kituse.py, docs/kit.md).

    python tests/test_kit_use.py            (under a minute)

Sets one of every kind of the kit before the player in a real session and uses it, standing and crouching: something must come of
it - a message, a window, an item in the pack, a block that changed - and nothing may fail.  Then the particular ones: coffee picked
up off a table and drunk, or drunk where it stands and the cup left; food set down; lamps lit and put out; a theft seen; a machine
hall started with one valve; a kitchen range cooked at.
"""
import collections
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from test_captivity import join, ticks, flat_spot               # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    from sentient.app import App
    from sentient.ai import nav
    from sentient.core import errors
    from sentient.items import items as I
    from sentient.world import blocks as B, kit as K
    KID = B.KIT_ID
    t0 = time.time()
    data = tempfile.mkdtemp(prefix="kituse_")
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.new_world({"name": "Props", "seed": 77, "size": 1024})
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.2)
    s, conn, ws = join(app, 3)
    p, w, it = s.player, s.world, s.interact
    home = list(p.pos)
    houses = [((e["x0"] + e["x1"]) // 2, (e["z0"] + e["z1"]) // 2) for e in s.townreg.by_key.values() if "x0" in e]
    spot = flat_spot(w, B, nav, p.pos[0], p.pos[2], 8, houses)
    if not check(spot is not None, "a floor to set things on, in %.0f s (%s)" % (time.time() - t0, spot)):
        return 1
    x, y, z = spot[0] + 4, spot[1], spot[2] + 4
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            w.set(x + dx, y - 1, z + dz, B.bid("stone"), 0)
            for dy in range(0, 5):
                w.set(x + dx, y + dy, z + dz, 0, 0)
    p.pos = [x + 0.5, float(y), z - 0.6]
    p.wallet = 500.0
    sent = []
    s.send = lambda c, m, _o=s.send: (sent.append(m), _o(c, m))[1]
    bcast = app.broadcast
    app.broadcast = lambda m: (sent.append(m), bcast(m))[1]
    p.inv.slots[0] = I.make("letter", 1, text="Dear nobody")

    def lay(kind, v=None, on=0):
        d = K.BY_KIND[kind]
        w.set(x, y + on, z, 0, 0)
        w.set(x, y + on, z, KID[kind], K.meta(0, v if v is not None else K.variant("hearth", 2) if d["vt"] == "style" else 1))
        return d

    def use(sneak=False, on=0):
        del sent[:]
        it.use_block(conn, {"x": x, "y": y + on, "z": z, "sneak": sneak})
        return [m for m in sent if m.get("t") in ("notify", "read", "station", "container", "chest", "sit", "write_open", "shop", "fx", "inv", "travel_open", "board", "phone") or m.get("text")]

    # ---- one of everything
    e0 = dict(getattr(errors, "_seen", {}) or {})
    dumb, broke, verbs = [], [], collections.Counter()
    for kind, d in K.BY_KIND.items():
        if not d["use"]:
            continue
        verbs[d["use"]] += 1
        for sneak in (False, True):
            lay(kind)
            p.sitting = None
            p.pos = [x + 0.5, float(y), z - 0.6]
            for i in range(4, len(p.inv.slots)):
                p.inv.slots[i] = None
            before = (w.get(x, y, z), w.get_meta(x, y, z))
            try:
                out = use(sneak)
            except Exception as e:
                broke.append((kind, sneak, "%s: %s" % (type(e).__name__, e)))
                continue
            if not out and (w.get(x, y, z), w.get_meta(x, y, z)) == before and p.open is None and p.sitting is None:
                dumb.append((kind, d["use"], sneak))
            p.open = None
    check(not broke, "nothing fails when it is used (%d pieces, %d uses) %s" % (sum(verbs.values()), len(verbs), broke[:4]))
    check(not dumb, "every piece with a use does something %s" % dumb[:6])
    idle = [k for k, d in K.BY_KIND.items() if not d["use"] and d["furniture"] not in ("table", None)]
    check(not idle, "no furniture is without a use %s" % idle[:8])

    # ---- coffee
    p.sitting = None
    p.pos = [x + 0.5, float(y), z - 0.6]
    n0 = sum(q["n"] for q in p.inv.slots if q and q["k"] == "coffee")
    lay("table")
    lay("drink", 0, on=1)
    use(on=1)
    check(sum(q["n"] for q in p.inv.slots if q and q["k"] == "coffee") == n0 + 1 and w.get(x, y + 1, z) == 0, "a cup of coffee is picked up off the table")
    i = next(i for i, q in enumerate(p.inv.slots) if q and q["k"] == "coffee")
    p.hotbar = 3
    p.inv.slots[3], p.inv.slots[i] = p.inv.slots[i], p.inv.slots[3]
    s._m_use(conn, {"t": "use", "x": x, "y": y, "z": z, "face": 1, "sneak": True})
    check(w.get(x, y + 1, z) == KID["drink"] and w.get_meta(x, y + 1, z) >> 2 == 0, "and set down on it again")
    p.body.thirst = 0.8
    use(True, on=1)
    check(p.body.thirst < 0.8 and w.get(x, y + 1, z) == KID["cup_empty"], "or drunk where it stands, and the cup is left (thirst %.2f)" % p.body.thirst)
    use(on=1)
    check(w.get(x, y + 1, z) == 0, "until somebody clears it away")
    lay("dish", 3, on=1)
    use(on=1)
    check(any(q and q["k"] == K.FOODS[3][0] for q in p.inv.slots), "what is on a plate is what one gets (%s)" % K.FOODS[3][0])
    it.growth.clear()
    w.set(x, y + 1, z, 0, 0)

    # ---- lamps and machines
    lay("table_lamp_off")
    use()
    lit = w.get(x, y, z) == KID["table_lamp"] and w.get_meta(x, y, z) == K.meta(0, K.variant("hearth", 2))
    use()
    check(lit and w.get(x, y, z) == KID["table_lamp_off"], "a lamp is lit and put out, and stays the lamp it was")
    lay("valve")
    for dx in (-2, 2):
        w.set(x + dx, y, z + 2, KID["gear_train_off"], K.meta(0, 1))
    use()
    on = all(w.get(x + dx, y, z + 2) == KID["gear_train"] for dx in (-2, 2))
    use()
    check(on and all(w.get(x + dx, y, z + 2) == KID["gear_train_off"] for dx in (-2, 2)), "one valve starts the machines of the room, and stops them")

    # ---- a range is cooked at
    lay("range")
    use()
    st = next((m for m in sent if m.get("t") == "station"), None)
    check(st is not None and st["station"] == "cooking_range" and st["recipes"], "a kitchen range is a range to cook at (%d recipes)" % len((st or {}).get("recipes") or ()))
    p.open = {"kind": "station", "pos": [x, y, z]}
    from sentient.items import crafting as C
    r = next(r for r in C.for_station("cooking_range", 1) if len(r["in"]) <= 2)
    for k, n in r["in"].items():
        p.inv.add(I.make(k, max(1, int(n)) * 2))
    del sent[:]
    it.craft(conn, {"rid": r["id"], "pos": [x, y, z], "n": 1})
    got = list(r["out"].keys())[0] if isinstance(r.get("out"), dict) else (r["out"][0] if isinstance(r.get("out"), (list, tuple)) else r.get("out"))
    check(not any("stand at the" in str(m.get("text")) for m in sent), "and what one cooks there is cooked (%s)" % got)

    # ---- a conveyor is one machine, and carries what lies on it
    from sentient.ai import nav as NV
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            for dy in range(0, 4):
                w.set(x + dx, y + dy, z + dz, 0, 0)
    cargo = K.CARGO.index("torsos")
    for dx in range(-3, 2):
        w.set(x + dx, y, z, KID["belt"], K.meta(0, cargo))
    w.set(x + 2, y, z, B.bid("chest"), 0)
    w.set_tile(x + 2, y, z, {"type": "chest", "inv": [None] * 27, "owner": p.id})
    p.pos = [x + 0.5, float(y), z - 1.4]
    e_ = s.entities.drop(I.make("bread", 2), (x - 2.5, y + 1.0, z + 0.5), (0.0, 0.0, 0.0), None, 999.0)
    ticks(s, 40)
    mid = list(e_.pos)
    ticks(s, 220)
    inside = [q for q in (w.get_tile(x + 2, y, z) or {}).get("inv", ()) if q]
    check(mid[0] > x - 2.4 and e_.id not in s.entities.items and inside and inside[0]["k"] == "bread" and inside[0]["n"] == 2,
          "a belt carries what is put on it along (%.1f after two seconds) and into the chest at its end (%s)" % (mid[0] - x + 2.5, [q["k"] for q in inside]))
    w.set(x + 2, y, z, KID["shredder"], K.meta(0, 0))
    e_ = s.entities.drop(I.make("bread", 4), (x + 0.2, y + 1.0, z + 0.5), (0.0, 0.0, 0.0), None, 999.0)
    ticks(s, 200)
    check(e_.id not in s.entities.items and any(q.item["k"] == "scrap_metal" for q in s.entities.items.values()), "... and a shredder makes scrap of it")
    w.set(x + 2, y, z, KID["reclaimer"], K.meta(0, 0))
    e_ = s.entities.drop(I.make("bread", 4), (x + 0.2, y + 1.0, z + 0.5), (0.0, 0.0, 0.0), None, 999.0)
    ticks(s, 200)
    check(e_.id not in s.entities.items, "... and a furnace burns it")
    ws.out.clear() if hasattr(ws, "out") else None
    it.use_block(conn, {"x": x, "y": y, "z": z})
    check([w.get(x + dx, y, z) for dx in range(-3, 2)] == [KID["belt_off"]] * 5, "switched off at one place it stops along its whole length")
    e_ = s.entities.drop(I.make("bread", 1), (x - 0.5, y + 1.0, z + 0.5), (0.0, 0.0, 0.0), None, 999.0)
    ticks(s, 60)
    check(abs(e_.pos[0] - (x - 0.5)) < 0.2, "and carries nothing any more")
    it.use_block(conn, {"x": x - 1, "y": y, "z": z})
    check(all(w.get(x + dx, y, z) == KID["belt"] for dx in range(-3, 2)), "and starts again")
    n_ = next((q for q in s.npcs.active.values() if q.alive and q.age >= 18), None)
    if n_ is not None:
        n_.pos = [x - 1.5, y + 0.5725, z + 0.5]
        n_.d["kd"] = s.npcs.now() + 30.0
        x0 = n_.pos[0]
        ticks(s, 40)
        check(n_.pos[0] - x0 > 0.5, "somebody lying on it goes where it goes (%.2f in two seconds)" % (n_.pos[0] - x0))
        n_.d.pop("kd", None)

    # ---- what hangs, what stands written, what is drawn
    from sentient.items import items as I
    from sentient.items import clothing as CL
    from sentient.sim.interact import RACKS
    for kind in ("weapon_rack", "tool_rack", "pot_rack", "spice_rack", "coat_stand", "clothes_rail", "mannequin", "hanging_goods"):
        w.set_tile(x, y, z, None)
        lay(kind, 0 if kind != "hanging_goods" else K.GOODS.index("meat"))
        got = use()
        inv = [q for q in ((w.get_tile(x, y, z) or {}).get("inv") or []) if q]
        fit = RACKS[kind]
        ok = bool(inv) and any(m.get("t") == "container" for m in got) and all(q["k"].startswith("cloth:") if fit == "clothes" else q["k"].startswith("raw_") if fit == "goods" else any(q["k"] in g[2] for g in fit) for q in inv)
        ok = ok and (fit != "clothes" or all(CL.template_of(q)["slot"] in ("jacket", "hat", "outer_top", "outer_bottom") for q in inv))
        check(ok, "%s holds what belongs on it (%s)" % (kind, ", ".join(I.name_of(q) if not q["k"].startswith("cloth:") else q["k"] for q in inv)))
    w.set_tile(x, y, z, None)
    lay("curtain", 4)
    for dx, dy in ((1, 0), (0, 1), (1, 1)):
        w.set(x + dx, y + dy, z, KID["curtain"], K.meta(0, 4))
    use()
    shut = [w.get(x + dx, y + dy, z) == KID["curtain_shut"] and w.get_meta(x + dx, y + dy, z) == K.meta(0, 4) for dx in (0, 1) for dy in (0, 1)]
    use()
    check(all(shut) and w.get(x + 1, y + 1, z) == KID["curtain"], "a curtain is drawn over the whole window, and opened again")
    for dx, dy in ((1, 0), (0, 1), (1, 1)):
        w.set(x + dx, y + dy, z, 0, 0)
    shop = next((e for es in s.townreg.buildings.values() for e in es if e.get("store") and e.get("status") == "built" and (s.economy.store(e["key"]) or {}).get("inv") and s.life.hours(e)), None)
    if check(shop is not None, "there is a shop"):
        was = s.townreg.building_at
        s.townreg.building_at = lambda *a, **k: shop
        an = it._anchor_at
        it._anchor_at = lambda *a, **k: (shop, None)
        lay("price_board")
        got = use()
        st = s.economy.store(shop["key"])
        one = next(q for q in st["inv"] if q and not q["k"].startswith("cloth:")) if any(q and not q["k"].startswith("cloth:") for q in st["inv"]) else None
        check(any(m.get("t") == "read" and m["title"] == st["name"] and (one is None or I.name_of(one) in m["text"]) for m in got), "the price board shows what %s sells, at its price" % st["name"])
        lay("trade_sign")
        got = use()
        check(any(s.life.says(shop).capitalize() in (m.get("text") or "") for m in got), "the sign says when it is open: %s" % (got[0].get("text") if got else None))
        s.townreg.building_at, it._anchor_at = was, an
    town = next(t for t in s.towns if t.get("events"))
    was = s.townreg.town_at
    s.townreg.town_at = lambda *a, **k: town
    lay("monument")
    got = use()
    told = [s.hist.events[i]["text"] for i in town["events"] if isinstance(i, int)]
    check(any(m.get("t") == "read" and str(town["founded"]) in m["text"] and any(q in m["text"] for q in told) for m in got), "a statue tells what %s remembers" % town["name"])
    lay("niche_wall")
    got = use()
    check(any(m.get("t") == "read" and len(m["text"].split("\n")) == 4 for m in got), "the little doors have names on them")
    s.townreg.town_at = was
    w.set(x, y, z, 0, 0)

    # ---- carried and set down: the look it had, the way it stands
    from sentient.sim.session import block_drops
    me = ("player", p.id)
    chair = I.piece(KID["armchair"], K.variant("iron", 3))
    ok = s.place_block(x, y, z, KID["armchair"], chair, 0.0, 1, me)
    m = w.get_meta(x, y, z)
    back = block_drops(w.get(x, y, z), m, None, None, s.rng)
    check(ok and m >> 2 == K.variant("iron", 3) and m & 3 == 2 and back == [chair], "an armchair is set down facing you, and taken up again the one it was: %s" % I.name_of(chair))
    check(block_drops(KID["table_lamp_off"], K.meta(1, 7), None, None, s.rng)[0]["k"] == "b:k_table_lamp" and block_drops(KID["curtain_shut"], 0, None, None, s.rng)[0]["k"] == "b:k_curtain", "a lamp that is out is a lamp, a drawn curtain a curtain")
    w.set(x, y, z, 0, 0)
    ok = s.place_block(x, y, z, KID["wardrobe"], I.piece(KID["wardrobe"], 0), 0.0, 1, me)
    check(ok and not s.place_block(x, y + 1, z, B.bid("stone"), None, 0.0, 1, me) and w.get(x, y + 1, z) == 0, "nothing goes into the upper half of a wardrobe")
    w.set(x, y, z, 0, 0)
    w.set(x, y + 1, z, B.bid("stone"), 0)
    check(not s.place_block(x, y, z, KID["wardrobe"], None, 0.0, 1, me), "and no wardrobe where there is no height for it")
    hang = s.place_block(x, y, z, KID["pendant"], None, 0.0, 0, me)
    w.set(x, y, z, 0, 0)
    w.set(x, y + 1, z, 0, 0)
    check(hang and not s.place_block(x, y, z, KID["pendant"], None, 0.0, 1, me), "a lamp hangs from a ceiling, not from the air")
    check(not s.place_block(x, y, z, KID["wall_clock"], None, 0.0, 1, me), "a clock wants a wall")
    w.set(x, y, z + 1, B.bid("stone"), 0)
    check(s.place_block(x, y, z, KID["wall_clock"], None, 0.0, 2, me) and w.get_meta(x, y, z) & 3 == 0, "... and hangs on it, its face to the room")
    w.set(x, y, z, 0, 0)
    w.set(x, y, z + 1, 0, 0)

    # ---- somebody else's
    p.home = None
    p.pos = list(home)
    for _ in range(12):
        ticks(s, 20)
        if any(n.alive and n.age >= 16 and (n.d.get("home") or {}).get("key") in s.townreg.by_key and not s.townreg.by_key[n.d["home"]["key"]].get("store")
               for n in s.npcs.active.values()):
            break
    who = next((n for n in s.npcs.active.values() if n.alive and n.age >= 16 and (n.d.get("home") or {}).get("key") in s.townreg.by_key
                and not s.townreg.by_key[n.d["home"]["key"]].get("store")), None)              # (over a shop the price is left: no theft)
    if check(who is not None, "somebody has a home near by"):
        e = s.townreg.by_key[who.d["home"]["key"]]
        tab = next((a for a in e["anchors"] if a["k"] == "table"), None) or next(a for a in e["anchors"] if a.get("s"))
        cell = tuple(int(v) for v in (tab.get("s") or tab["p"]))
        seen = []
        wit = s.npcs.witness
        s.npcs.witness = lambda pos, what, *a, **k: (seen.append(what), wit(pos, what, *a, **k))[1]
        w.set(cell[0], cell[1], cell[2], KID["dish"], K.meta(0, 0))
        p.pos = [cell[0] + 0.5, float(cell[1]), cell[2] + 1.0]
        p.wallet = 500.0
        it.use_block(conn, {"x": cell[0], "y": cell[1], "z": cell[2]})
        check("theft" in seen, "bread taken off somebody's table is a theft (%s's)" % who.name)
        g = it.growth.get("%d,%d,%d" % cell)
        check(g is not None and g["kind"] == "kit", "and they will lay the table again")
        p.pos = [cell[0] + 60.0, float(cell[1]) + 20, cell[2] + 1.0]
        g["t"] -= g["after"] + 1
        it._grow_step()
        check(w.get(*cell) == KID["dish"], "once nobody is looking")
    log = {k: v for k, v in (getattr(errors, "_seen", {}) or {}).items() if v != e0.get(k)}
    check(not log, "nothing went wrong behind the scenes %s" % list(log)[:3])
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  FAILED: " + f)
    sys.stdout.flush()
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
