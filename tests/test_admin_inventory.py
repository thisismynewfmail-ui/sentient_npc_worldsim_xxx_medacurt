"""The F6 panel's inventory (docs/client.md, "the player's own inventory"): the overseer's own pack below the NPC's,
and the drag between them, checked end to end on the server through the same messages the browser sends.

  1. the addresses: the panel's NPC slots ('n:<id>:<slot>', 'p:<id>:<slot>') resolve on the server, the player's
     ('i:'/'o:') as always;
  2. a drag from the NPC's pocket into an empty slot of the player's pack: it moves, the browser is told (t 'inv'),
     and the person notices (a feeling whose source is the player);
  3. a drag back out of the player's pack into an empty slot of the NPC's pocket;
  4. a garment off the NPC's body into the player's own (empty) outfit slot, and back;
  5. a swap: two mismatched things dragged at each other trade places (the xfer rule as always);
  6. a non-garment onto an outfit slot is refused and nothing moves;
  7. shift-click (op 'quick') drains an NPC slot into the player's pack;
  8. Take everything (op 'take_everything'): every item and every garment comes off them and into the player's pack;
     the person notices; nothing is lost or doubled;
  9. a full pack: what doesn't fit stays with the NPC (the add's leftover), and nothing is lost;
 10. no errors anywhere.

    python tests/test_admin_inventory.py [seed]
"""
import os
import random
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


class FakeWS:
    """A browser that keeps what it is sent."""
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


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 909
    from sentient.app import App
    from sentient.core import errors
    from sentient.items import items as I
    from sentient.items import clothing as C
    from sentient.life.npc import make_npc
    rng = random.Random(seed)
    data = tempfile.mkdtemp(prefix="admin_inv_")
    t0 = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "AdminInv", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(not app.job.get("error"), "the world was made (%s)" % app.job.get("error"))
        s, conn, ws = join(app)
        mgr, p = s.npcs, s.player
        ticks(s, 200)

        def person(sex, age):
            """An adult of a town, brought into the world beside the player (the holds test's way: the first
            candidate the world will take)."""
            made = []
            for _ in range(6):
                nid = mgr.new_id()
                d = make_npc(rng, nid, None, s.hist, sex=sex, age=float(age))
                mgr._register(d)
                mgr._write(d)
                made.append(nid)
            for nid in made:
                n = mgr.activate(nid, at=[p.pos[0] - 1.5, p.pos[1], p.pos[2]])
                if n is not None:
                    return n
            check(False, "%s %s comes into the world" % (sex, age))
            return None

        n = person("f", 31.0)
        if n is None:
            return 1
        check(I.get("bread") and I.get("apple") and C.CLOTHES.get("straw_hat") and C.CLOTHES.get("flat_cap"),
              "the test's items and garments exist")
        # deterministic: both sides empty, then place exactly what each check needs
        p.inv.slots[:] = [None] * 36
        p.outfit = {}
        n.inv.slots[:] = [None] * n.inv.size
        n.outfit = {}
        n.inv.slots[0] = I.make("bread", 2)
        n.outfit["hat"] = C.garment("straw_hat", rng)
        p.inv.slots[10] = I.make("apple", 3)
        ia = s.interact
        check(ia._ref("n:%s:0" % n.id) and ia._ref("p:%s:hat" % n.id) and ia._ref("i:10") and ia._ref("o:hat"),
              "the panel's addresses resolve on the server (n:/p:, and the player's i:/o: as always)")

        def drag(a, b, n_=None):
            ws.sent.clear()
            s._handle(conn, {"t": "inv", "op": "xfer", "a": a, "b": b, "n": n_})
            return any(m.get("t") == "inv" for m in ws.sent)

        def notices(who, emo, src):
            return any((x.get("src") == src) for x in (who.mind.sources.get(emo) or []))

        # 2. their pocket into an empty slot of your pack
        told = drag("n:%s:0" % n.id, "i:11")
        check(p.inv.slots[11] and p.inv.slots[11]["k"] == "bread" and p.inv.slots[11]["n"] == 2 and not n.inv.slots[0],
              "a drag from their pocket into your pack moves it")
        check(told, "the browser is told (t 'inv')")
        check(notices(n, "surprise", p.id), "the person notices their things moving")

        # 3. back out of your pack into an empty slot of their pocket
        drag("i:10", "n:%s:1" % n.id)
        check(n.inv.slots[1] and n.inv.slots[1]["k"] == "apple" and n.inv.slots[1]["n"] == 3 and not p.inv.slots[10],
              "a drag back out of your pack into their pocket moves it")

        # 4. a garment off their body into your own (empty) outfit slot, and back
        drag("p:%s:hat" % n.id, "o:hat")
        check((p.outfit.get("hat") or {}).get("k") == "cloth:straw_hat" and not n.outfit.get("hat"),
              "a garment comes off their body into your own outfit")
        drag("o:hat", "p:%s:hat" % n.id)
        check((n.outfit.get("hat") or {}).get("k") == "cloth:straw_hat" and not p.outfit.get("hat"),
              "and goes back on their body")

        # 5. a swap: two mismatched things dragged at each other trade places
        n.inv.slots[2] = I.make("apple", 1)
        p.inv.slots[11] = I.make("bread", 1)
        drag("n:%s:2" % n.id, "i:11")
        check(p.inv.slots[11] and p.inv.slots[11]["k"] == "apple" and n.inv.slots[2]
              and n.inv.slots[2]["k"] == "bread", "mismatched things dragged at each other swap")

        # 6. a non-garment onto an outfit slot is refused
        before = (dict(n.outfit), dict(p.outfit))
        drag("n:%s:2" % n.id, "p:%s:hat" % n.id)
        check(n.outfit == before[0] and p.outfit == before[1], "a non-garment can't go onto an outfit slot")

        # 7. shift-click drains their slot into your pack
        ws.sent.clear()
        s._handle(conn, {"t": "inv", "op": "quick", "a": "n:%s:2" % n.id})
        check(not n.inv.slots[2] and any(x and x["k"] == "bread" for x in p.inv.slots),
              "shift-click drains their slot into your pack")

        # 8. Take everything: the fast way to empty a person into your pack
        n.inv.slots[3] = I.make("apple", 4)
        n.outfit["jacket"] = C.garment("flat_cap", rng)          # a hat-slot garment carried in a pocket, as it is
        n.outfit["hat"] = C.garment("straw_hat", rng)
        had = sum(x["n"] for x in n.inv.slots if x) + sum(x["n"] for x in n.outfit.values() if x)
        p.inv.slots[:] = [None] * 36
        p.outfit = {}
        ws.sent.clear()
        s._handle(conn, {"t": "npc_admin", "id": n.id, "op": "take_everything"})
        check(not any(x for x in n.inv.slots) and not any(n.outfit.values()), "Take everything empties them")
        got = sum(x["n"] for x in p.inv.slots if x) + sum(x["n"] for x in p.outfit.values() if x)
        check(got == had, "and your pack has it all, nothing lost or doubled (%d of %d)" % (got, had))
        check(any(x and x["k"] == "cloth:flat_cap" for x in p.inv.slots), "the garments come as items in your pack")
        check(notices(n, "surprise", p.id), "the person notices being emptied")
        check(any(m.get("t") == "inv" for m in ws.sent), "the browser is told")

        # 9. a full pack: what fits comes, what doesn't stays, nothing is lost
        n2 = person("f", 28.0)
        if n2 is not None:
            # non-stackable books so the pack genuinely overflows (stackables would just merge and fit):
            # the player's pack has 20 books and 16 empty slots, the NPC carries 24 -> 16 fit, 8 stay
            n2.inv.slots[:] = [None] * n2.inv.size
            n2.outfit = {}
            for i in range(24):
                n2.inv.slots[i] = I.make("book", 1)
            p.inv.slots[:] = [None] * 36
            for i in range(20):
                p.inv.slots[i] = I.make("book", 1)
            p.outfit = {}
            had2 = sum(x["n"] for x in n2.inv.slots if x)
            s._handle(conn, {"t": "npc_admin", "id": n2.id, "op": "take_everything"})
            got2 = sum(x["n"] for x in p.inv.slots if x)
            left2 = sum(x["n"] for x in n2.inv.slots if x)
            check(got2 + left2 == 20 + had2 and got2 == 36 and left2 == 8,
                  "a full pack: what fits comes, the rest stays with them, nothing is lost (%d in pack, %d stayed)" % (got2, left2))

        # 10. whose clothes the panel leaves on: a child's, and those of a woman the Hollow holds (their pockets it empties)
        for who, age, held in (("a child", 9.0, False), ("a girl of seventeen", 17.0, False), ("a woman a hive holds", 28.0, True)):
            n3 = person("f", age)
            if n3 is None:
                continue
            n3.outfit = {"hat": C.garment("straw_hat", rng)}
            n3.inv.slots[:] = [None] * n3.inv.size
            n3.inv.slots[0] = I.make("apple", 2)
            p.inv.slots[:] = [None] * 36
            if held:
                n3.d["ahold"] = {"hive": "x"}
            ws.sent.clear()
            s._handle(conn, {"t": "npc_admin", "id": n3.id, "op": "take_everything"})
            told = [m.get("text") for m in ws.sent if m.get("t") == "notify"]
            s._handle(conn, {"t": "npc_admin", "id": n3.id, "op": "toggle_slot", "slot": "hat"})
            drag("p:%s:hat" % n3.id, "i:5")
            s._handle(conn, {"t": "inv", "op": "quick", "a": "p:%s:hat" % n3.id})
            n3.d.pop("ahold", None)
            check(n3.outfit.get("hat") and not n3.inv.slots[0] and [x["k"] for x in p.inv.slots if x] == ["apple"] and told,
                  "%s keeps her clothes on, whichever button is pressed and wherever they are dragged (it says: %r)" % (who, told[:1]))

        # 11. errors
        for sig in errors._seen:
            print("     error:", sig)
        check(not errors._seen, "no errors anywhere")
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
    print("%d check(s) failed" % len(FAILS) if FAILS else "all checks passed", "(%.0f s)" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
