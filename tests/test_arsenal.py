"""The procedural arsenal and combat, checked on the server:

  * generation: deterministic from a seed, wildly varied (makers x archetypes x parts x finishes x traits x elements),
    every gun with a magazine, a rate of fire and ammunition, every melee weapon with a reach; the Shock Stick as made;
  * the player starts with the Shock Stick in hotbar slot 7 (charged, two spare batteries), and a world from before the
    arsenal gets one too;
  * competence: a guard knows a sidearm, a farm girl from a hearth village can work a shotgun badly and can't work an
    alien raygun at all; children can't; appeal: children never want a gun, the gentle less, the scared more;
  * the Shock Stick on a grown-up's forearm: a charge spent, intense pain and a cry heard round, the hand flies open
    (what they held drops), a tremor; a paired burn mark on the skin where it touched; fear and anger as they are,
    remembered, a trauma record of being shocked by the player, and a conditioned fear of shock sticks - they flinch at
    the sight of one;
  * gun fights: a guard draws the gun they know, fires it (rounds out of its own magazine), reloads from their pack;
    someone who can't work a gun clubs with it; dropped weapons are looted by those who want them;
  * the same people live in the world as without an arsenal: its weapons are drawn from a stream of their own;
  * what goes into them: a battery charges a prod to the full, a cell is several shots, a flintlock holds one, a double
    gun two; a worn weapon is worth less than a new one;
  * the world's arms: guards and hunters armed by their people's makers, most people not; every shop that sells a weapon
    sells what goes into it (but a pawnshop), a modern town's armoury sells guns, of the town's makers;
  * a gun and its rounds bought, loaded and sold again through the messages the browser sends, the price as shown; the
    shopkeeper hands it over; somebody frightened buys what they can use, with rounds for it, never a farm girl a raygun;
  * marks heal by their own medicine, and marks, weapons and fear survive a save and reload.

    python tests/test_arsenal.py [seed]
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def unit():
    from sentient.items import weapongen as WG
    from sentient.items import items as I
    from sentient.ai import weaponmind as WM
    from sentient.life.body import Body
    from sentient.life import wounds as WD
    a, b = WG.generate(seed=4242), WG.generate(seed=4242)
    check(a == b, "the same seed makes the same weapon")
    rng = random.Random(1)
    looks, makers, archs = set(), set(), set()
    ok_guns = ok_melee = True
    for _ in range(4000):
        inst = WG.generate(rng=rng, tech=rng.random(), culture=rng.choice(["ashen", "iron", "meridian", "neo", "elder", "hearth"]))
        w = inst["w"]
        looks.add(json.dumps([w["f"], w["a"], w["pk"], w["pat"], w["pt"], w["tr"], w["el"]], sort_keys=True))
        makers.add(w["f"])
        archs.add(w["a"])
        st = w["st"]
        if WG.ARCH[w["a"]]["kind"] != "melee":
            ok_guns = ok_guns and st["mag"] >= 1 and st["rof"] > 0 and bool(st["ammo"]) and st["rng"] > 0 and st["spr"] > 0
        else:
            ok_melee = ok_melee and st["reach"] > 1.5 and st["dmg"] > 0
    check(len(looks) > 3900, "4000 rolls give %d distinct weapons (parts, finish, traits, element)" % len(looks))
    check(len(makers) >= 7 and len(archs) >= 18, "every maker (%d) and archetype (%d) turns up" % (len(makers), len(archs)))
    check(ok_guns and ok_melee, "every gun has a magazine, a rate, ammunition, a range and a spread; every blade a reach")
    ss = WG.make_shock_stick()
    check(ss["k"] == "wpn_shockstick" and ss["name"] == "Shock Stick" and ss["ld"] == ss["w"]["st"]["mag"] > 0
          and ss["w"]["st"]["dt"] == "shock", "the Shock Stick: a charged prod that shocks")
    hollow_ray = WG.generate(seed=77, faction="hollow", archetype="raygun")
    hearth_gun = WG.generate(seed=78, faction="oldworld", archetype="shotgun", tech=0.4)

    class Fake:
        def __init__(self, **d):
            self.d = d
            self.age = d.get("age", 24)
            self.tags = d.get("tags", {})
            self.skills = d.get("skills", {"firearm": 0.06, "melee": 0.15, "energy": 0.0})
            self.stats = d.get("stats", {"intelligence": 0.5, "strength": 0.5, "courage": 0.5})
            self.values = d.get("values", {"violence": 0.2, "honesty": 0.6})
            self.outfit = d.get("outfit", {})
            self.mind = None
    girl = Fake(culture="hearth", profession="farmer", tech=0.35)
    guard = Fake(culture="meridian", profession="guard", skills={"firearm": 0.45, "melee": 0.5}, tech=0.85)
    kid = Fake(culture="hearth", age=9)
    c_ray = WM.competence(girl, hollow_ray, tech=0.35)
    c_gun = WM.competence(girl, hearth_gun, tech=0.35)
    check(c_ray < WM.CAN_FIRE, "a farm girl can't work an alien raygun (competence %.2f)" % c_ray)
    check(WM.CAN_FIRE <= c_gun < WM.EXPERT, "she can work her village's shotgun, roughly (%.2f)" % c_gun)
    pist = WG.generate(seed=5, faction="meridian", archetype="pistol", tech=0.85)
    c_g = WM.competence(guard, pist, tech=0.85)
    check(c_g > c_gun and c_g >= WM.CLUMSY, "a Meridian guard knows a service pistol (%.2f)" % c_g)
    check(WM.competence(kid, hearth_gun, tech=0.35) < WM.CAN_FIRE and WM.appeal(kid, hearth_gun) == 0.0, "a child can't work a gun and never wants one")
    gentle = Fake(culture="hearth", tags={"gentle": 0.9, "kind": 0.8}, values={"violence": 0.0, "honesty": 0.8})
    scared = Fake(culture="hearth", tags={}, trauma={"ev": [{"k": "shot", "by": "x", "s": 0.7}]})
    check(WM.appeal(scared, hearth_gun) > WM.appeal(gentle, hearth_gun), "someone who was shot wants a gun more than a gentle soul does")
    red = Fake(culture="ashen", tags={"flashy": 0.9, "trendy": 0.8}, outfit={"outer_top": {"col": "#a65f47"}, "jacket": {"col": "#7e4532"}})
    blue = Fake(culture="ashen", tags={"flashy": 0.9, "trendy": 0.8}, outfit={"outer_top": {"col": "#a0e020"}, "jacket": {"col": "#20e0a0"}})
    copper = WG.generate(seed=9, faction="scrap", archetype="pistol")
    copper["w"]["pal"] = dict(WG.PAL["scrap_copper_plum"])
    check(WM.appeal(red, copper) > WM.appeal(blue, copper), "a copper gun appeals more to someone dressed in copper tones than in lime and jade")
    # what goes into them
    ss["ld"] = 0
    used, put = WG.fill(ss, 3)
    check((used, put) == (1, ss["w"]["st"]["mag"]), "one battery charges the prod to the full (%d used, %d charges)" % (used, put))
    cell = next(x for x in (WG.generate(seed=k, faction="neon", tech=0.95) for k in range(400)) if x["w"]["st"].get("ammo") == "cell_energy" and x["w"]["st"]["mag"] >= 6)
    cell["ld"] = 0
    used, put = WG.fill(cell, 50)
    check(put == cell["w"]["st"]["mag"] and used < put, "a cell is several shots (%s: %d cells, %d shots)" % (WG.describe(cell), used, put))
    old = [WG.generate(seed=k, faction="oldworld", archetype=a, tech=0.4) for k in range(60) for a in ("pistol", "shotgun", "blunderbuss")]
    check(all(x["w"]["st"]["mag"] == 1 for x in old if x["w"]["a"] == "pistol"), "a flintlock holds one")
    dbl = [x for x in old if WG.breaks_open(x["w"])]
    check(dbl and all(x["w"]["st"]["mag"] == WG.breaks_open(x["w"]) and WG.breaks_open(x["w"]) in (2, 4) for x in dbl), "a gun that breaks open holds as many as it has barrels (%d of them)" % len(dbl))
    new, worn = I.value_of(pist), I.value_of(dict(pist, d=pist["d"] * 0.2))
    check(new == pist["value"] and 0.35 * new < worn < 0.6 * new, "a worn gun is worth less than a new one (%.0f, new %.0f)" % (worn, new))
    # the same people as without it
    from sentient.life import npc as L
    town = {"id": "t0", "name": "Testham", "culture": "meridian", "tech": 0.85, "wealth": 0.5}

    def folk():
        r = random.Random(99)
        jobs = [None, "guard", "farmer", "hunter", "cook", "soldier", "gunsmith", "miner", "explorer", None]
        out = [L.make_npc(r, "q%d" % k, town, None, profession=jobs[k % 10], age=18 + k % 50) for k in range(60)]
        return out, r.random()
    with_, r1 = folk()
    real, WM.starting_weapons = WM.starting_weapons, lambda *a, **k: []
    try:
        without, r2 = folk()
    finally:
        WM.starting_weapons = real

    def rest(d):
        return json.dumps({k: v for k, v in d.items() if k not in ("inv", "wv")}, sort_keys=True, default=str)
    armed = sum(any(x and x.get("w") for x in d["inv"]["slots"]) for d in with_)
    check(armed >= 20 and r1 == r2 and all(rest(a) == rest(b) for a, b in zip(with_, without)),
          "sixty people, %d of them armed: the same people as without an arsenal" % armed)
    # wounds: the prod's paired burn, the welt, the bruise that ages
    b = Body(mass=60, height=1.66, sex="f", age=26)
    ev = b.hit("r_forearm", 2.0, "shock", "p", random.Random(3), now=0.0, face=0, u=0.5, v=0.5, shk=0.6)
    check("drop" in ev and "cry" in ev and b.marks and b.marks[0]["k"] == "shock", "a shock to the forearm: the hand opens, a cry, a burn mark (%s)" % ev)
    check(any(e[0] == "tremor" for e in b.effects), "... and a tremor afterwards")
    b2 = Body()
    b2.hit("chest", 8, "blunt", "p", random.Random(1), now=0.0)
    st0 = WD.heal_stage(b2.marks[0], 0.0)
    WD.tick(b2, 3 * WD.GAME_DAY)
    check(b2.marks and WD.heal_stage(b2.marks[0], 3 * WD.GAME_DAY) > st0, "a bruise ages day by day")
    WD.tick(b2, 30 * WD.GAME_DAY)
    check(not b2.marks, "... and is gone in a few weeks")
    b3 = Body()
    b3.hit("chest", 40, "bullet_hi", "p", random.Random(2), now=0.0)
    WD.tick(b3, 40 * WD.GAME_DAY)
    check(any(m.get("scar") for m in b3.marks), "a gunshot wound leaves a scar")


def shops(s, conn, ws, ticks):
    """Who sells weapons sells what goes into them; one bought, loaded and sold again as the browser does it."""
    from sentient.items import weapongen as WG
    from sentient.items import items as I
    from sentient.ai import weaponmind as WM
    from sentient.ai import actions as A
    p, mgr, eco = s.player, s.npcs, s.economy
    guns = lambda st: [x for x in st["inv"] if WG.spec(x) and WG.ARCH[x["w"]["a"]]["kind"] != "melee"]
    lack, sell, own, smiths = [], 0, [0, 0], []
    for t in s.towns:
        for e in s.townreg.buildings.get(t["id"], []):
            if not e.get("store") or e.get("status") != "built":
                continue
            st = eco.store(e["key"])
            arms = [x for x in st["inv"] if WG.spec(x)]
            if not arms or st["type"] == "pawnshop":
                continue
            sell += 1
            have = {x["k"] for x in st["inv"]}
            lack += [(st["name"], x["name"]) for x in arms if x["w"]["st"].get("ammo") not in have | {None, "lumen_cell"}]
            if st["type"] in ("armory", "gunsmith") and t.get("tech", 0) >= 0.55:
                smiths.append(st)
                mk = WG.culture_makers(t.get("culture"))
                own[0] += sum(x["w"]["f"] in mk for x in guns(st))
                own[1] += len(guns(st))
    check(sell > 20 and not lack, "all %d shops that sell weapons sell what goes into them (%s)" % (sell, lack[:3]))
    check(smiths and sum(bool(guns(st)) for st in smiths) >= 0.9 * len(smiths) and own[0] >= 0.9 * own[1],
          "a modern town's armourers and gunsmiths sell guns (%d of %d), of its people's makers (%d of %d)" % (sum(bool(guns(st)) for st in smiths), len(smiths), own[0], own[1]))
    st = max(smiths, key=lambda st: len(guns(st)))
    key, inst = st["key"], min(guns(st), key=lambda x: x["value"])
    wid, am, mag = inst["w"]["id"], inst["w"]["st"]["ammo"], inst["w"]["st"]["mag"]

    def view():
        return [m for m in ws.out if m.get("t") == "shop"][-1]

    def send(**m):
        s._handle(conn, m)
        return view()
    p.wallet = 20000.0
    slots, p.inv.slots[2] = list(p.inv.slots), None
    # (somebody is behind the counter, and we are at it)
    clerk = next(n for n in mgr.active.values() if n.adult() and n.alive and not n.d.get("species") and not n.sleeping and not n.d.get("party"))
    clerk.pos = [p.pos[0] + 1.5, p.pos[1], p.pos[2]]
    act = A.Vend(building=key, anchor={"k": "station", "p": [0, 0, 0]})
    mgr.brains[clerk.id].current, mgr.vendors[key] = act, clerk.id
    v = send(t="shop_open", key=key)["view"]
    row = next(r for r in v["items"] if (r["item"].get("w") or {}).get("id") == wid)
    w0 = p.wallet
    send(t="shop_buy", key=key, i=row["i"], n=1)
    slot = next((i for i, x in enumerate(p.inv.slots) if (WG.spec(x) or {}).get("id") == wid), None)
    check(slot == 2 and abs(w0 - p.wallet - row["price"]) < 0.02 and p.inv.slots[slot]["w"] == inst["w"], "bought at the price shown (%.2f): the very weapon, spec and all (%s)" % (row["price"], row["item"]["name"]))
    held = mgr._held_inst(clerk) if clerk.id in mgr.active else None
    check((WG.spec(held) or {}).get("id") == wid and held is not p.inv.slots[slot] and not any(x is held for x in st["inv"]), "the shopkeeper hands it over (%s)" % ((held or {}).get("name"),))
    mgr._drop_held(clerk)
    check(not any((WG.spec(e.item) or {}).get("id") == wid for e in s.entities.items.values()), "... and struck from their hand it does not turn into a second one")
    n = max(1, WG.items_for(inst["w"], mag))
    row = max((r for r in view()["view"]["items"] if r["item"]["k"] == am), key=lambda r: r["item"]["n"])
    send(t="shop_buy", key=key, i=row["i"], n=min(n, row["item"]["n"]))
    had = p.inv.count(am)
    p.hotbar, p.weapon_drawn, p.reload_until = slot, True, 0.0
    s._handle(conn, {"t": "reload"})
    ld = p.inv.slots[slot]["ld"]
    check(0 < ld <= mag and p.inv.count(am) < had and p.reload_until > s.tick_n / 20.0, "its rounds bought and loaded: %d of %d, %d %s used" % (ld, mag, had - p.inv.count(am), am))
    st["cash"] = 9000.0
    v = send(t="shop_open", key=key)["view"]
    offer, w0 = v["offers"][slot], p.wallet
    v = send(t="shop_sell", key=key, slot=slot, n=1)
    check(offer[0] == inst["k"] and v["ok"] and abs(p.wallet - w0 - offer[1]) < 0.02 and any((WG.spec(x) or {}).get("id") == wid for x in st["inv"]),
          "sold again for what was offered (%.2f)" % offer[1])
    p.inv.slots[:] = slots
    p.inv._touch()
    p.weapon_drawn, p.reload_until = False, 0.0
    # somebody who no longer feels safe
    buyers = [q for q in mgr.active.values() if q.adult() and q.alive and not q.d.get("species") and q is not clerk and not any(WG.spec(x) for x in q.inv.slots if x)][:6]
    got, badly = [], []
    for q in buyers:
        purse, q.wallet = q.wallet, 900.0
        if eco.npc_buy(q, key, "weapon"):
            a = next(x for x in q.inv.slots if x and WG.spec(x))
            got.append(a["name"])
            if WG.ARCH[a["w"]["a"]]["kind"] != "melee" and (WM.competence(q, a, ctx=mgr) < WM.CAN_FIRE or not q.inv.count(a["w"]["st"]["ammo"])):
                badly.append((q.name, a["name"], round(WM.competence(q, a, ctx=mgr), 2), q.inv.count(a["w"]["st"]["ammo"])))
            q.inv.slots[:] = [x if not (x and (WG.spec(x) or x["k"] == a["w"]["st"].get("ammo"))) else None for x in q.inv.slots]
            q.inv._touch()
        q.wallet = purse
    check(got and not badly, "people buy what they can use, with rounds for it (%s%s)" % (", ".join(got), " - " + str(badly) if badly else ""))
    mgr.brains[clerk.id].finish(mgr, interrupted=True)
    ticks(s, 2)


def world(seed):
    from test_captivity import join, ticks
    from sentient.app import App
    from sentient.ai import nav
    from sentient.items import weapongen as WG
    from sentient.items import items as I
    from sentient.ai import weaponmind as WM
    from sentient.ai import trauma as TR
    from sentient.ai import actions as A
    from sentient.persist import writer
    data = tempfile.mkdtemp(prefix="arsenal_")
    t0 = time.time()
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Arsenal", "seed": seed, "size": 2048})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = join(app)
        p, w, mgr = s.player, s.world, s.npcs
        p.body.immortal = True
        s.clock.t = ((s.clock.day + 11 / 24.0) - 0.25) * 1200.0
        ticks(s, 120)
        stick = p.inv.slots[6]
        check(stick is not None and stick.get("name") == "Shock Stick" and int(stick.get("ld", 0)) > 0,
              "the player starts with a charged Shock Stick in hotbar slot 7")
        check(p.inv.count("battery_pack") >= 2, "... and two spare batteries")
        # the world's arms
        armed = [n for n in mgr.active.values() if any(WG.spec(x) for x in n.inv.slots if x)]
        guards = [n for n in mgr.active.values() if n.profession in ("guard", "soldier") and not n.d.get("android")]   # (a watch unit has its hands)
        check(len(armed) < len(mgr.active) * 0.6, "most people carry no weapon (%d of %d armed)" % (len(armed), len(mgr.active)))
        check(not guards or all(any(WG.spec(x) for x in g.inv.slots if x) for g in guards), "every guard carries a weapon (%d guards)" % len(guards))
        check(not any(n.age < 16 and any(WG.spec(x) and WG.ARCH[x["w"]["a"]]["kind"] != "melee" for x in n.inv.slots if x)
                      for n in mgr.active.values()), "no child carries a gun")
        # the Shock Stick on a grown-up
        cand = [n for n in mgr.active.values() if n.adult() and n.alive and not n.d.get("species") and not n.sleeping
                and n.profession not in ("guard", "soldier") and math.dist(n.pos, p.pos) < 40]
        check(bool(cand), "someone to try it on (%d near)" % len(cand))
        if cand:
            v = cand[0]
            v.held = None
            # something in their hand that will fly out of it
            v.inv.add(I.make("apple", 1))
            v.held = "apple"
            c = nav.nearest_standable(w, int(math.floor(v.pos[0] + 1.2)), int(math.floor(v.pos[1])), int(math.floor(v.pos[2])), 2)
            p.pos = [c[0] + 0.5, c[1], c[2] + 0.5]
            p.hotbar = 6
            ld0 = int(stick["ld"])
            now = s.tick_n / 20.0
            p.next_attack = 0.0
            heard = set(map(id, mgr.noises))                     # (the list holds the last 120: a busy town fills it)
            old_noises = list(mgr.noises)
            # aim at the right forearm, as the browser's crosshair would say
            s.interact.attack(conn, {"t": "attack", "id": v.id, "part": "r_forearm", "face": 0, "u": 0.5, "v": 0.6})
            hits = 0
            tries = 1
            # (a jab goes where it is put nearly every time: three that land, and at least one burn is on the forearm)
            while len([m for m in v.body.marks if m.get("k") == "shock"]) < 3 and tries < 16:
                p.next_attack = 0.0
                s.interact.attack(conn, {"t": "attack", "id": v.id, "part": "r_forearm", "face": 0, "u": 0.5, "v": 0.6})
                tries += 1
            check(int(stick["ld"]) < ld0, "a prod spends a charge of its battery (%d -> %d)" % (ld0, int(stick["ld"])))
            mk = [m for m in v.body.marks if m.get("k") == "shock"]
            check(bool(mk), "a shock burn on their skin (%s)" % [(m["p"], m["k"]) for m in v.body.marks])
            check(any(m["p"] == "r_forearm" for m in mk), "... where the prod touched: the right forearm (%s)" % [m["p"] for m in mk])
            check(any(nz.kind == "scream" and nz.src == v.id for nz in mgr.noises if id(nz) not in heard), "they cry out and it is heard")
            del old_noises
            check(v.mind.emotions.get("fear", 0) > 0.1 or v.mind.emotions.get("anger", 0) > 0.1,
                  "they feel it: fear %.2f, anger %.2f" % (v.mind.emotions.get("fear", 0), v.mind.emotions.get("anger", 0)))
            check(TR.level(v, "shocked", p.id) > 0, "it stays: a trauma record of being shocked by the player (%.3f)" % TR.level(v, "shocked", p.id))
            check(float((v.d.get("wfear") or {}).get("shockstick", 0)) > 0, "and a fear of shock sticks (%.3f)" % float((v.d.get("wfear") or {}).get("shockstick", 0)))
            mem = [m for m in v.mind.memories if m.get("kind") == "assault" and m.get("who") == p.id]
            check(bool(mem), "they remember it: %s" % (mem[0].get("text") if mem else None))
            # the conditioned flinch: holding the stick in view makes them flinch
            v.d["wfear"]["shockstick"] = 0.8
            p.weapon_drawn = True
            v.d.pop("wseen", None)
            WM.sees_weapon(mgr, v, p.id, stick, False, mgr.now())
            check(WM.flinching(v, mgr.now()), "the sight of a shock stick makes them flinch")
        # gun fights: a guard draws the gun they know, fires from its magazine, reloads from the pack
        shooters = [g for g in mgr.active.values() if g.alive and any(WG.spec(x) and WG.ARCH[x["w"]["a"]]["kind"] in ("gun", "energy")
                                                                      for x in g.inv.slots if x)]
        if not shooters:
            g = next((n for n in mgr.active.values() if n.alive and n.adult() and not n.d.get("species")), None)
            if g is not None:
                g.d["profession"] = "guard"
                g.skills["firearm"] = 0.5
                pist = WG.generate(seed=321, faction="meridian", archetype="pistol", tech=0.9)
                pist["ld"] = pist["w"]["st"]["mag"]
                g.inv.add(pist)
                g.inv.add(I.make(pist["w"]["st"]["ammo"], 20))
                shooters = [g]
        if shooters:
            g = shooters[0]
            tgt = next((n for n in mgr.active.values() if n is not g and n.alive and n.adult() and not n.d.get("species")), None)
            if tgt:
                mgr.draw_weapon(g, math.dist(g.pos, tgt.pos))
                inst = mgr._held_inst(g)
                gun = WG.spec(inst) is not None and WG.ARCH[inst["w"]["a"]]["kind"] in ("gun", "energy")
                check(gun, "%s (%s) draws a gun: %s" % (g.name, g.profession, inst.get("name") if inst else None))
                if gun:
                    comp = WM.competence(g, inst, ctx=mgr)
                    ld = WM.rounds(inst)
                    inst["ld"] = 1
                    g.pos = [tgt.pos[0] + 4, tgt.pos[1], tgt.pos[2]]
                    if comp >= WM.CAN_FIRE:
                        mgr.attack(g, tgt.id)
                        check(WM.rounds(inst) == 0, "a shot takes a round out of the gun's own magazine")
                        have = g.inv.count(inst["w"]["st"]["ammo"])
                        cd = mgr.attack(g, tgt.id)
                        check(have == 0 or getattr(g, "reload_until", None) is not None, "empty, they reload from their pack (%.1fs)" % cd)
                        if have:
                            g.reload_until = mgr.now() - 0.01
                            mgr._finish_reload(g)
                            check(WM.rounds(inst) > 0, "... and the magazine is full again (%d)" % WM.rounds(inst))
        # someone who can't work a gun clubs with it
        civ = next((n for n in mgr.active.values() if n.alive and n.adult() and not n.d.get("species") and n.profession not in
                    ("guard", "soldier", "hunter", "gunsmith", "tinkerer")), None)
        if civ is not None:
            ray = WG.generate(seed=99, faction="hollow", archetype="raygun")
            ray["ld"] = 10
            civ.inv.add(ray)
            civ.d.setdefault("wxp", {}).clear()
            mgr.draw_weapon(civ, 10.0)
            if mgr._held_inst(civ) is ray:
                check(mgr.weapon_reach(civ) < 4.0, "someone who can't work an alien raygun closes in to club with it")
        shops(s, conn, ws, ticks)
        # a gun out in the street: a guard covers whoever carries it until it is put away
        gd = next((n for n in mgr.active.values() if n.profession in ("guard", "soldier") and n.alive and not n.sleeping
                   and n.town and not n.d.get("species") and not n.d.get("party")), None)
        if gd is None:
            # (every guard here is along with the player: someone else is sworn in for this)
            gd = next((n for n in mgr.active.values() if n.alive and n.adult() and not n.sleeping and n.town and not n.d.get("species")
                       and not n.d.get("party") and n.profession not in ("guard", "soldier")), None)
            if gd is not None:
                gd.d["profession"] = "guard"
                gd.stats["courage"] = 0.9
                pist = WG.generate(seed=4321, faction="meridian", archetype="pistol", tech=0.9)
                pist["ld"] = pist["w"]["st"]["mag"]
                gd.inv.add(pist)
        if gd:
            t = s.town_by_id.get(gd.town)
            spot = nav.nearest_standable(w, int(t["x"]), int(gd.pos[1]), int(t["z"]), 6) if t else None
            if spot:
                gd.pos = [spot[0] + 0.5, spot[1], spot[2] + 0.5]
                st2 = None
                for dx, dz in ((7, 0), (-7, 0), (0, 7), (0, -7), (5, 5), (-5, 5), (5, -5), (-5, -5), (6, 0), (0, 6)):
                    c_ = nav.nearest_standable(w, spot[0] + dx, spot[1], spot[2] + dz, 1)
                    if c_ and abs(c_[1] - spot[1]) <= 1:
                        st2 = c_                               # (in the same street, not up on a roof)
                        break
                st2 = st2 or spot
                p.pos = [st2[0] + 0.5, st2[1], st2[2] + 0.5]
                p.yaw = math.atan2(-(p.pos[0] - gd.pos[0]), -(p.pos[2] - gd.pos[2]))   # (facing away: carried, not aimed)
                gd.yaw = math.atan2(-(p.pos[0] - gd.pos[0]), -(p.pos[2] - gd.pos[2]))  # (the guard looking their way)
                # (a quiet street: nothing else going on, the guard calm - nor anybody lying there whom this test has shot)
                for o_ in list(mgr.active.values()):
                    if o_ is not gd and o_.alive and (o_.body.health() < 0.99 or o_.body.total_bleed() > 0 or o_.body.unconscious or o_.d.get("kd")):
                        kept_ = o_.body.marks                      # (the marks stay: they are looked for again after the reload)
                        o_.body.full_heal()
                        o_.body.marks, o_.body.unconscious = kept_, False
                        o_.d.pop("kd", None)
                    b_ = mgr.brains.get(o_.id)
                    if b_ is not None and b_.current is not None and b_.current.name in ("fight", "brandish", "aid", "investigate", "flee"):
                        b_.finish(mgr, interrupted=True)
                    if o_ is not gd and math.dist(o_.pos, gd.pos) < 25.0:
                        away_ = nav.nearest_standable(w, int(o_.pos[0]) + 45, int(o_.pos[1]), int(o_.pos[2]) + 20, 8)
                        if away_ and not o_.d.get("kd"):
                            o_.pos = [away_[0] + 0.5, away_[1], away_[2] + 0.5]
                mgr.noises.clear()
                for k in ("fear", "anxiety"):
                    gd.mind.emotions[k] = 0.0
                for r_ in gd.mind.rel.values():
                    r_["fear"] = 0.0                      # (nor afraid of whoever did the shooting above)
                gun = WG.generate(seed=777, faction="meridian", archetype="pistol", rarity=1)
                p.inv.slots[3] = gun
                p.hotbar = 3
                p.weapon_drawn = True
                covered = False
                from sentient.ai import actions as ACT
                b_ = mgr.brains.get(gd.id)
                for _ in range(16):
                    # (on duty in that street, with an eye on it - not on the way home to put the kettle on)
                    if b_ is not None and (b_.current is None or b_.current.name in ("use_prop", "idle", "sit", "wander", "eat", "fetch_food", "warm_up")):
                        gd.yaw = math.atan2(-(p.pos[0] - gd.pos[0]), -(p.pos[2] - gd.pos[2]))
                        b_.switch(ACT.Idle(dur=8.0), mgr)
                        gd.next_perceive = 0
                    ticks(s, 20)
                    br = mgr.brains.get(gd.id)
                    if br and br.current is not None and br.current.name == "brandish" and br.current.target == p.id:
                        covered = True
                        break
                check(covered and gd.wdrawn and WG.spec(mgr._held_inst(gd)) is not None,
                      "%s (%s) covers the player walking the street with a gun out (%s)" % (gd.name, gd.profession,
                                                                                    (mgr._held_inst(gd) or {}).get("name")))
                p.weapon_drawn = False
                for _ in range(8):
                    ticks(s, 20)
                    br = mgr.brains.get(gd.id)
                    if not (br and br.current is not None and br.current.name == "brandish"):
                        break
                br = mgr.brains.get(gd.id)
                check(not (br and br.current is not None and br.current.name == "brandish"),
                      "... and lowers it once it is put away (%s)" % ((gd.speech or {}).get("text") if isinstance(gd.speech, dict) else gd.speech))
                p.inv.slots[3] = None
        # dropped weapons are looted by those who want them
        knife = WG.generate(seed=1234, faction="oldworld", archetype="knife", rarity=3)
        knife["value"] = 400
        # (not the one just shocked three times: their new aversion to weapons - appeal() - would see the knife left lying;
        # unarmed: one already armed wants less; and of those the one who minds weapons least: greed does not make a gentle
        # soul pick up a knife, and who happens to be first in the street is chance)
        greedy = min((n for n in mgr.active.values() if n.alive and n.adult() and not n.d.get("species") and not n.sleeping
                      and not (cand and n is cand[0]) and not n.d.get("wfear") and not n.d.get("party")
                      and not any(WG.spec(x) for x in n.inv.slots if x)), key=lambda n: (WM.aversion(n), n.id), default=None)
        if greedy:
            greedy.tags["greedy"] = 1.0
            greedy.values["honesty"] = 0.0
            eid = s.entities.drop(knife, (greedy.pos[0] + 1, greedy.pos[1] + 0.5, greedy.pos[2]))
            ticks(s, 30)
            mgr._perceive(greedy, mgr.now())
            lt = WM.loot_target(mgr, greedy)
            had = next((n for n in mgr.active.values() if any((WG.spec(x) or {}).get("id") == knife["w"]["id"] for x in n.inv.slots if x)), None)
            check(lt is not None or had is not None, "a greedy soul wants the fine knife lying there (%s; appeal %.2f, minds weapons %.2f)" % (
                had.name + " had it already" if had else
                lt[3] if lt else None, WM.appeal(greedy, knife, mgr), WM.aversion(greedy)))
        # off the dead: someone armed dies, their gun falls by the body, and someone who wants it walks over and takes it
        dead = next((n for n in mgr.active.values() if n.alive and n.adult() and not n.d.get("species") and not n.d.get("party")
                     and any(WG.spec(x) and WG.ARCH[x["w"]["a"]]["kind"] == "gun" for x in n.inv.slots if x)), None)
        taker = next((n for n in mgr.active.values() if n.alive and n.adult() and not n.d.get("species") and not n.d.get("party")
                      and n is not dead and n is not greedy and not n.sleeping and n.profession not in ("guard", "soldier")), None)
        if dead is not None and taker is not None:
            # (a known gun, so the check doesn't hang on what the generator rolled for them: a fine service pistol)
            i_ = next(i for i, x in enumerate(dead.inv.slots) if x and WG.spec(x) and WG.ARCH[x["w"]["a"]]["kind"] == "gun")
            gun = WG.generate(seed=4242, faction="meridian", archetype="pistol", rarity=2, tech=0.9)
            gun["ld"] = gun["w"]["st"]["mag"]
            dead.inv.slots[i_] = gun
            gid = WG.spec(gun)["id"]
            for i, x in enumerate(taker.inv.slots):
                if x and WG.spec(x):
                    taker.inv.slots[i] = None                   # (empty-handed: it is worth having)
            # (someone who knows guns, and is not above taking a dead man's: a gun they can't work is little use to them -
            # appeal() - and the honest leave the dead's things to their heirs)
            taker.tags["greedy"] = 0.8
            taker.values["honesty"] = 0.1
            taker.skills["firearm"] = 0.6
            taker.d.setdefault("wxp", {})
            # (out in the street, on open level ground - no well, ditch or terrace for the gun to drop into: about the
            # town's middle, the taker a few steps off)
            t_ = s.town_by_id.get(dead.town) or {}
            tx, tz = int(t_.get("x", dead.pos[0])), int(t_.get("z", dead.pos[2]))

            def level(c):
                y0 = (nav.node_ok(w, *c) or (-1, 0))[0]
                return sum(1 for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2)
                           if (nav.node_ok(w, c[0] + dx, c[1], c[2] + dz) or (-2, 0))[0] == y0)
            spots = [nav.nearest_standable(w, tx + dx, int(dead.pos[1]), tz + dz, 6) for dx in range(-16, 17, 4) for dz in range(-16, 17, 4)] if t_ else []
            at = max([c for c in spots if c], key=lambda c: level(c) - 0.05 * math.hypot(c[0] - tx, c[2] - tz), default=None)
            if at:
                dead.pos = [at[0] + 0.5, at[1], at[2] + 0.5]
            # (a few steps off at street level - not up on a roof beside it)
            spot = None
            for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, 2), (2, -2), (-2, -2), (4, 0), (0, 4)):
                c_ = nav.nearest_standable(w, int(dead.pos[0]) + dx, int(dead.pos[1]), int(dead.pos[2]) + dz, 1)
                if c_ and abs(c_[1] - int(dead.pos[1])) <= 1:
                    spot = c_
                    break
            if spot:
                taker.pos = [spot[0] + 0.5, spot[1], spot[2] + 0.5]
            br_t = mgr.brains.get(taker.id)
            if br_t is not None:
                br_t.cooldown.pop("pickup", None)
            for e in list(s.entities.items.values()):
                if WG.spec(e.item) is not None:
                    s.entities.remove(e.id)                    # (nothing else lying about to want first)
            mgr._death(dead, "a test")
            near = [e for e in s.entities.near(dead.pos, 3) if (WG.spec(e.item) or {}).get("id") == gid]
            check(bool(near), "%s dies and their gun falls by the body (%s)" % (dead.name, gun.get("name")))
            # (a death before their eyes sends people running: it's later, the panic past, that someone comes across the
            # body - here, the taker, a few steps off it)
            ticks(s, 600)
            if spot:
                taker.pos = [spot[0] + 0.5, spot[1], spot[2] + 0.5]
            holder = lambda: next((n for n in mgr.active.values() if n.alive and any((WG.spec(x) or {}).get("id") == gid
                                                                                   for x in n.inv.slots if x)), None)
            got = holder()                                     # (someone may have been bolder and quicker)
            # coming across it, they want it ...
            for k in ("fear", "anxiety", "grief"):
                taker.mind.emotions[k] = 0.0
            mgr._perceive(taker, mgr.now())
            lt = WM.loot_target(mgr, taker)
            wants = lt is not None and (WG.spec(lt[2]) or {}).get("id") == gid
            check(wants or got is not None, "%s comes across the body and wants the gun lying by it (%s)" % (
                taker.name, (lt and (round(lt[0], 2), lt[3])) if got is None else "%s had it already" % got.name))
            # ... and walk over and take it
            br_t = mgr.brains.get(taker.id)
            if got is None and wants and br_t is not None:
                for _ in range(6):
                    if br_t.current is None or br_t.current.name != "pickup":
                        br_t.switch(A.PickUp(item=lt[1]), mgr)
                    for _ in range(8):
                        ticks(s, 20)
                        got = holder()
                        if got is not None:
                            break
                    if got is not None:
                        break
            why = ""
            if got is None:
                it_ = [e for e in s.entities.items.values() if (WG.spec(e.item) or {}).get("id") == gid]
                cur_ = br_t.current if br_t else None
                why = "; %s doing %s (%s), at %s, the gun at %s, %s, fear %.2f, threat %s" % (
                    taker.name, cur_ and cur_.name, taker.debug.get("action_error") or taker.anim, [round(v, 1) for v in taker.pos],
                    [round(v, 1) for v in it_[0].pos] if it_ else "?", "asleep" if taker.sleeping else "awake",
                    taker.mind.emotions.get("fear", 0), mgr.threat_of(taker))
            check(got is not None, "... and takes it off the dead (%s%s%s)" % (got.name if got else "nobody",
                                                                            " - " + got.speech if got and isinstance(got.speech, str) else "", why))
        # saved and back
        vid = cand[0].id if cand else None
        app.save_and_quit() if hasattr(app, "save_and_quit") else s.save()
        writer.flush()
        if vid:
            with open(os.path.join(s.dir, "npcs", vid + ".json")) as f:
                rec = json.load(f)
            check(any(m.get("k") == "shock" for m in rec["body"].get("marks", [])), "the burn mark is saved with them")
            check(float((rec.get("wfear") or {}).get("shockstick", 0)) > 0, "and their fear of the stick")
        print("world checks in %.1fs" % (time.time() - t0))
    finally:
        try:
            app.unload()
        except Exception:
            pass
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 31
    unit()
    world(seed)
    print("all good" if not FAILS else "%d FAILED" % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
