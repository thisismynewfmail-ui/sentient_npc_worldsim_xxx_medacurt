"""One gold ring in the hoard; a lure of the hive's beat and the player both reach for it - on the game's own session.
Game code used: Session._tick (HollowManager.step, Logistics.step), interact.open_container / inv_op, Session.break_block,
cantor._lure_bait.  Stand-in: a v2 hive record whose eight vaults stand beside the player, its beat cut to the lure."""
import math, os, shutil, sys, tempfile
ROOT = os.getcwd()
for d in (os.path.join(ROOT, "tests"), ROOT):
    sys.path.insert(0, d)
import random
import test_hollow as TH
import hollowstand as HS
from sentient.app import App
from sentient.core import errors
from sentient.hollow import cantor as CA, logistics as L, manager as MG
from sentient.items import items as I
from sentient.world import blocks as B
data = tempfile.mkdtemp()
app = App(ROOT, data)
import time
app.settings["llm"]["enabled"] = False
app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
app.new_world({"name": "Ring", "seed": 4242, "size": 2048, "party": False, "world": {"hollow": "off"}})
while not (app.job.get("done") or app.job.get("error")):
    time.sleep(0.2)
s, conn, ws = TH.join(app, around=2)
Hm, p, w = s.hollow, s.player, s.world
TH.ticks(s, 3)
MG.NEAR_EVERY = MG.FAR_EVERY = 0.0
px, py, pz = (int(math.floor(v)) for v in p.pos)
ARM = {}


def beat(hive, dtc, now, near):
    if ARM.pop("lure", None):
        m = {}
        ok = CA._lure_bait(Hm, hive, m, random.Random(1))
        ARM["got"] = sum(int(x.get("n", 1)) for x in (m.get("bait") or ()) if x.get("k") == "ring_gold") if ok else 0


Hm._hive_beat = beat


def rings():
    inv = sum(int(x["n"]) for x in p.inv.slots if x and x["k"] == "ring_gold")
    floor = [e for e in s.entities.items.values() if e.item.get("k") == "ring_gold"]
    return inv + sum(int(e.item.get("n", 1)) for e in floor)


def setup():
    ARM.clear()
    Hm.hives.clear()
    p.open = None
    for i, x in enumerate(p.inv.slots):
        if x and x["k"] in ("ring_gold", "rope"):
            p.inv.slots[i] = None
    for eid in [e.id for e in s.entities.items.values() if e.item.get("k") in ("ring_gold", "rope")]:
        s.entities.remove(eid)
    hive = HS.v2_hive(Hm, kinds=(), at=(px, py, pz))
    cells = [[px + 2, py + 1 + i // 4, pz - 2 + i % 4] for i in range(8)]
    for c in cells:
        w.set(c[0], c[1], c[2], B.HOLLOW_VAULT, 0)
        w.set_tile(c[0], c[1], c[2], {"type": "chest", "inv": [None] * 27, "owner": None, "plot": "hive:h1"})
    hive["a"]["vaults"], hive["a"]["gullet"], hive["money"], hive["vault_q"] = cells, None, 100.0, []
    hive["eco"]["stock"].update(gems=0.0, geodes=0.0)
    L.hoard_add(hive, [I.make("ring_gold", 1), I.make("rope", 2)], "raid", owner="w1")
    L.hoard_route(hive, 9)
    Hm.logi._geo.clear(); Hm.logi._marks.clear(); Hm.logi._away.clear() if hasattr(Hm.logi, "_away") else None
    Hm.logi._t1 = -1e9
    TH.ticks(s, 2)
    c = cells[4]
    slot = [i for i, x in enumerate(w.get_tile(*c)["inv"]) if x and x["k"] == "ring_gold"]
    assert slot, "chest 4 shows the ring: %s" % [x for x in w.get_tile(*c)["inv"] if x]
    return hive, c, slot[0]


def click(k):
    s.interact.inv_op(conn, {"op": "quick", "a": "c:%d" % k})


def report(name, hive):
    TH.ticks(s, 110)                                   # (a pass and more: everything booked)
    n = rings() + ARM.get("got", 0) + sum(x["n"] for x in hive["vault_q"] if x["k"] == "ring_gold")
    rope = sum(int(x["n"]) for x in p.inv.slots if x and x["k"] == "rope") + sum(x["n"] for x in hive["vault_q"] if x["k"] == "rope") \
        + sum(int(e.item.get("n", 1)) for e in s.entities.items.values() if e.item.get("k") == "rope")
    print("%-58s player %d, lure %s, in all %d ring(s), %d rope: %s" % (name, rings(), ("%d (beat %d ticks on)" % (ARM["got"], ARM["ticks"])) if "got" in ARM else "NEVER RAN", n, rope,
                                                                    "once" if n == 1 and rope == 2 else "TWICE" if n > 1 else "?"), flush=True)


def lure_now():
    """Tick until the hive's beat has run the lure (the manager steps the hives every few ticks)."""
    k = 0
    while "lure" in ARM and k < 60:
        TH.ticks(s, 1); k += 1
    ARM["ticks"] = k


def wait_lure(n):
    if n > 1:
        TH.ticks(s, n - 1)
    ARM["lure"] = True
    lure_now()


hive, c, k = setup()
s.interact.open_container(conn, *c, B.HOLLOW_VAULT); TH.ticks(s, 2)
wait_lure(1); click(k)
report("held open, a lure in the beat, then the click", hive)
for n in (1, 60):
    hive, c, k = setup()
    s.interact.open_container(conn, *c, B.HOLLOW_VAULT); click(k); p.open = None
    wait_lure(n)
    report("opened, emptied, shut in a batch, a lure %d tick(s) later" % n, hive)
for n in (1, 60):
    hive, c, k = setup()
    s.break_block(*c)
    wait_lure(n)
    report("the vault broken, a lure %d tick(s) later" % n, hive)
hive, c, k = setup()
ARM["lure"] = True; lure_now(); s.break_block(*c)
report("a lure in the beat, then the vault broken", hive)
print("errors:", [str(e)[:160] for e in list(errors._seen)][:6])
shutil.rmtree(data, ignore_errors=True)
os._exit(0)
