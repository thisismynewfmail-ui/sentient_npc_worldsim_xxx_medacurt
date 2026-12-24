"""The Hollow's castes in a live world (sentient/hollow/alien_mind.py, alien_actions.py):

  * the hive's people come into the world and take up their castes' work (counted by caste over 1200 ticks);
  * a Keeper carries out an order end to end: a captive out of a harvest frame, on its tether, into a hush cradle;
  * a Sentinel that sees the player inside the walls screeches (the hive's alarm rises) and fights;
  * the strip reflex takes everything a captive carries and never her clothes;
  * a Drone puts a haul away in a vault; a Wright frees a jammed dynamo's axle;
  * a Reaper on a raid at night stuns, takes and slings a woman walking alone - and never goes for a man or a girl
    standing alone nearer to it;
  * a Seeker on a seek mission learns a town that comes into its sight;
  * a Mask in a town lures a willing woman out past its edge and takes her; a refusal is a refusal;
  * a Mask whose face is torn to nothing sheds it in front of everyone;
  * words, a blow answered, a freed captive taken back, a pen fed, the hive's people out of the world (a Mask's face
    wearing in town, a new one from the skin vat);
  * what it costs (ms per alien per tick), and no errors anywhere.

The device kinds' extras (dev_*.py) and the gallery are used where they are there; without them the castes fall back to
the plain fixtures (the test passes either way).

    python tests/test_hollow_aliens.py [seed]
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class FakeWS:
    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)

    def send_text(self, t):
        try:
            self.sent.append(json.loads(t))
        except Exception:
            pass
        if len(self.sent) > 6000:
            del self.sent[:3000]


def load(s, x, z, r=4):
    w = s.world
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, 60)


def set_hour(s, hour):
    """Forward to the next time the clock shows this hour."""
    c = s.clock
    t = ((c.day + hour / 24.0) - 0.25) * 1200.0
    while t <= c.t:
        t += 1200.0
    c.t = t


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.ai import nav
    from sentient.ai import actions as A
    from sentient.items import items as I
    data = tempfile.mkdtemp(prefix="hollow_aliens_")
    t_start = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Aliens", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(not app.job.get("error"), "the world was made (%s)" % app.job.get("error"))
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        mgr = s.npcs
        p = s.player
        p.body.immortal = True
        for i in range(800):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and i > 40:
                break
        check(bool(H.hives), "the world has hives (%d)" % len(H.hives))
        from sentient.hollow import alien_mind as AM
        from sentient.hollow import alien_actions as AA
        hive = max(H.hives.values(), key=lambda h: len(h.get("units") or ()))
        a = hive["a"]
        g = a["gate_out"]
        set_hour(s, 11.0)

        kept = []                                       # (person, spot): kept standing there (the test's extras)
        aside = []                                      # [a spot]: who else of a town comes near them is put there

        def keep_still():
            for o in list(mgr.active.values()) if aside and kept else ():
                if o.alive and not o.d.get("species") and not o.d.get("taken") and all(o is not k for k, _ in kept) \
                        and any(math.dist(o.pos, k.pos) < 16.0 for k, _ in kept):
                    put_npc(o, [aside[0][0] + (hash(o.id) % 7), aside[0][1], aside[0][2]])
            for o, spot in list(kept):
                if o.id not in mgr.active:              # (gone from the world: brought back where she stood)
                    o2 = mgr.activate(o.id, at=list(spot))
                    if o2 is None:
                        continue
                    kept[kept.index((o, spot))] = (o2, spot)
                    o = o2
                br = mgr.brains.get(o.id)
                cur = br.current if br is not None else None
                if o.d.get("taken"):
                    kept.remove((o, spot))
                    continue
                if isinstance(cur, A.Follow):
                    o.d["went_with"] = cur.kw.get("target")      # (she said yes: she keeps to it, whatever the night)
                    continue
                if o.d.get("went_with") and br is not None and not o.body.unconscious and not isinstance(cur, A.Idle):
                    br.switch(A.Follow(target=o.d["went_with"], dist=2.2, until=480.0), mgr)
                    continue
                if o.d.get("went_with"):
                    continue                            # (the Mask's own doing: the turn)
                if o.body.unconscious or not o.alive or br is None:
                    continue
                o.body.cold_stress = 0.0
                if not isinstance(cur, A.Idle) or math.dist(o.pos, spot) > 2.5:
                    put_npc(o, spot)
                    br.switch(A.Idle(dur=900.0), mgr)

        def ticks(k, every=None, fn=None):
            for i in range(k):
                s._tick(0.05)
                if kept and (i % 10 == 0 or any(o.d.get("went_with") for o, _ in kept)):
                    keep_still()
                if fn is not None and every and i % every == 0:
                    if fn(i):
                        return i
            return None

        def active(nid):
            return mgr.active.get(nid)

        def stand_at(cell):
            c = nav.nearest_standable(s.world, int(cell[0]), int(cell[1]), int(cell[2]), 3) or cell
            return [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]

        def open_at(cell):
            """A place to stand out in the street, on the ground at about cell's height (never in or on someone's house)."""
            y0 = int(cell[1])
            for r in range(0, 8):
                for dx in range(-r, r + 1):
                    for dz in (range(-r, r + 1) if abs(dx) == r else (-r, r)):
                        x, z = int(cell[0]) + dx, int(cell[2]) + dz
                        for y in (y0, y0 + 1, y0 - 1):
                            ok = nav.node_ok(s.world, x, y, z)
                            if ok and ok[1] >= nav.STAND_H and nav.on_ground(s.world, x, y, z) == 2 \
                                    and s.townreg.privacy_at(x, y, z) in ("outdoors", "public"):
                                return [x + 0.5, y + 0.01, z + 0.5]
            return stand_at(cell)

        def town_people(T, want=()):
            """People of town T in the world - brought in at its square if they were not - with as many of each kind as
            want asks ((predicate on {"sex", "age"}, how many): a man, two women, a girl...)."""
            out = [o for o in mgr.active.values() if o.town == T["id"] and o.alive and not o.d.get("species") and not o.d.get("taken")
                   and not o.d.get("ahold")]
            load(s, T["x"], T["z"], 2)
            sq = AA.ground_cell(mgr, T["x"], T["z"], y_ref=T.get("h"))

            def short():
                return [w for w, k in want if sum(1 for o in out if w({"sex": o.sex, "age": o.age, "prof": o.profession})) < k]
            for nid in list(mgr.by_town.get(T["id"], ())):
                need = short()
                if not need and len(out) >= 8:
                    break
                sm = mgr.index.get(nid) or {}
                if nid in mgr.active or not sm.get("alive") or sm.get("ax") or sm.get("state") == "capsule":
                    continue
                if need and not any(w(sm) for w in need) and len(out) >= 8:
                    continue
                o = mgr.activate(nid, at=[sq[0] + 0.5, sq[1] + 0.01, sq[2] + 0.5])
                if o is not None:
                    out.append(o)
            return out

        def bring(nid, pos):
            """One of the hive's people put at pos - moved there if in the world, else brought into it there."""
            o = mgr.active.get(nid)
            if o is not None:
                put_npc(o, pos)
                return o
            return H.activate(nid, list(pos))

        def hold(o, pos, face=None):
            """Someone set down at pos and kept there a while, up and about at whatever hour (no bed calling).  Returns
            the person (brought back into the world there if they had left it)."""
            if o.id not in mgr.active:
                o = mgr.activate(o.id, at=list(pos)) or o
            put_npc(o, pos)
            b = o.body                                  # (nothing pressing to see to: no meal, no bed, no errand)
            b.energy, b.hunger, b.thirst, b.bladder, b.hygiene = 1.0, 0.0, 0.0, 0.0, 1.0
            for k_ in o.mind.needs:
                o.mind.needs[k_] = max(o.mind.needs[k_], 0.9)
            o.d["sched"] = {"wake": 0.0, "bed": 24.5, "work": (0.0, 0.0)}
            o.d["wardrobe"] = {}                        # (no going home to change for the evening, either)
            br = mgr.brains.get(o.id)
            if br is not None:
                br.switch(A.Idle(dur=900.0), mgr)
            if face is not None:
                o.yaw = math.atan2(-(face[0] - o.pos[0]), -(face[2] - o.pos[2]))
            return o

        def lure_started(mk, her, k):
            """Give the Mask's own mind k ticks to go to her (whom it goes for is its choice); if it has not, the lure is
            begun on it here (what is tested next is the lure itself)."""
            def on_her(i):
                br = mgr.brains.get(mk.id)
                on = br is not None and br.current is not None and br.current.name == "hollow_lure"
                return bool(on and getattr(br.current, "tid", None) == her.id) \
                    or her.id in (mk.d["hollow"].get("refused") or {}) or bool(her.d.get("taken"))
            if ticks(k, 5, on_her) is not None:
                return "its own choice"
            ok_ = mgr.brains[mk.id].switch(AA.HollowLure(target=her.id, tid=T2["id"]), mgr)
            print("     (the lure on %s begun by the test: %s)" % (her.id, ok_))
            return "begun by the test"

        def lure_diag(mk, her):
            br_ = mgr.brains.get(mk.id)
            cur_ = br_.current if br_ else None
            print("     (the Mask at %s: %s %s, scores %s; she at %s %.1f m off, %s, %s, asleep %s; watchers %s; hour %.1f; lure_next %s)"
                  % ([round(v, 1) for v in mk.pos], cur_.name if cur_ else None, getattr(cur_, "phase", None),
                     br_.last_scores[:3] if br_ else None, [round(v, 1) for v in her.pos], math.dist(her.pos, mk.pos),
                     mgr.privacy_of(her),
                     mgr.brains[her.id].current.name if mgr.brains.get(her.id) and mgr.brains[her.id].current else None,
                     her.sleeping, [o.id for o in AA.watchers(mgr, her.pos, exclude=(her.id, mk.id), r=12.0)], s.clock.hour,
                     mk.d["hollow"].get("lure_next")))

        def put_npc(n, pos):
            br = mgr.brains.get(n.id)
            if br is not None and br.current is not None:
                br.finish(mgr, interrupted=True)        # (first: getting up from a bed puts them by it)
            n.sleeping = False
            n.sitting = None
            n.pos = list(pos)
            n.vel = [0.0, 0.0, 0.0]
            n.fall_start = None

        # ---- timing: the aliens' own brains (decisions and steps)
        from sentient.ai import brain as BR
        cost = {"t": 0.0}
        _dec, _stp = BR.Brain.decide, BR.Brain.step

        def decide(self, ctx, force=False):
            if self.npc.d.get("species") == "hollow":
                t0 = time.thread_time()                 # (the processor's time, not the wall's: the machine is shared)
                try:
                    return _dec(self, ctx, force)
                finally:
                    cost["t"] += time.thread_time() - t0
            return _dec(self, ctx, force)

        def step(self, ctx, dt):
            if self.npc.d.get("species") == "hollow":
                t0 = time.thread_time()
                try:
                    return _stp(self, ctx, dt)
                finally:
                    cost["t"] += time.thread_time() - t0
            return _stp(self, ctx, dt)
        BR.Brain.decide, BR.Brain.step = decide, step

        # ================================================================ 1. every caste at its work
        gi = a["gate_in"]
        ox, oz = g[0] - gi[0], g[2] - gi[2]
        ol = math.hypot(ox, oz) or 1.0
        outside = stand_at([g[0] + ox / ol * 6.0, g[1], g[2] + oz / ol * 6.0])
        p.pos = list(outside)                                   # just outside the gate: not an intruder
        load(s, hive["x"], hive["z"], 5)
        ticks(60)
        tally = {}
        cost["t"] = 0.0
        alien_ticks = 0
        t0 = time.time()
        for i in range(1200):
            s._tick(0.05)
            units = [active(nid) for nid in hive["units"]]
            units = [u for u in units if u is not None]
            alien_ticks += len(units)
            if i % 10 == 0:
                for u in units:
                    br = mgr.brains.get(u.id)
                    c = u.d["hollow"]["caste"]
                    tally.setdefault(c, {})
                    nm = br.current.name if br and br.current else None
                    tally[c][nm] = tally[c].get(nm, 0) + 1
        wall = time.time() - t0
        per_alien = cost["t"] * 1000.0 / max(1, alien_ticks)
        print("     1200 ticks: %.1f s (%.2f ms a tick); the aliens' own minds %.3f ms per alien per tick (%d alien-ticks)"
              % (wall, wall / 1200 * 1000, per_alien, alien_ticks))
        for c in sorted(tally):
            print("     %-9s %s" % (c, ", ".join("%s %d" % (k, v) for k, v in sorted(tally[c].items(), key=lambda kv: -kv[1]))))
        want = {"sentinel": ("hollow_patrol", "hollow_post"),
                "keeper": ("hollow_post", "hollow_order", "hollow_feed", "hollow_lead", "hollow_tend", "hollow_handoff",
                           "hollow_call", "hollow_settle"),
                "wright": ("hollow_tend",), "drone": ("hollow_post", "hollow_haul", "hollow_deposit", "hollow_tend", "hollow_goods"),
                "cantor": ("hollow_post", "hollow_tend"), "pilot": ("hollow_post",), "seeker": ("hollow_seek", "hollow_post"),
                "reaper": ("hollow_patrol", "hollow_post"), "mask": ("hollow_post", "hollow_seat")}
        for c, names in want.items():
            if c not in tally:
                check(False, "a %s came into the world" % c)
                continue
            seen = sum(tally[c].get(k, 0) for k in names)
            tot = sum(tally[c].values())
            check(seen >= tot * (0.42 if c == "mask" else 0.5), "the %ss take up their caste's work (%s: %d of %d looks)" % (c, "/".join(names), seen, tot))
        check(tally.get("sentinel", {}).get("hollow_patrol", 0) > 0, "Sentinels walk the perimeter")
        check(tally.get("wright", {}).get("hollow_tend", 0) > 0, "Wrights tend the machines")
        check(per_alien < 1.0, "an alien's mind costs little (%.3f ms per alien per tick)" % per_alien)

        # ================================================================ 2. a Keeper carries out an order
        frames = [d for d in H.devices.devices_of(hive, "frame") if any(d["occ"])]
        cradles = [d for d in H.devices.devices_of(hive, "cradle") if H.devices.free_slot(d) is not None]
        her = None
        if frames:
            nid = next(x for x in frames[0]["occ"] if x)
            her = active(nid)
        if her is None:
            # nobody in a frame here: put one of the hive's captives into one
            free = [d for d in H.devices.devices_of(hive, "frame") if H.devices.free_slot(d) is not None]
            for nid in H.captives_of(hive):
                o = active(nid)
                if o is not None and free and (o.d.get("ahold") or {}).get("kind") not in ("cradle",):
                    if H.devices.put(o, free[0]["id"], None, by=hive.get("cantor")) is None:
                        her = o
                        frames = [free[0]]
                        break
        check(her is not None and bool(cradles), "a captive in a harvest frame, and a cradle with room")
        if her is not None and cradles:
            cradle = cradles[0]
            frame_id = (her.d.get("ahold") or {}).get("dev")
            hive.setdefault("orders", []).append({"id": her.id, "to": cradle["id"], "why": "test", "t": round(s.clock.t, 1)})
            seen = {"tether": None, "keeper": None, "others": False}

            def watch(i):
                tt = her.d.get("tether")
                if tt and seen["tether"] is None:
                    seen["tether"] = tt.get("by")
                for kid in H.units_of(hive, "keeper"):
                    br = mgr.brains.get(kid)
                    if br and br.current is not None and br.current.name == "hollow_order" and getattr(br.current, "tid", None) == her.id:
                        seen["keeper"] = kid
                if H.devices.free_slot(cradle) is None and her.id not in (cradle.get("occ") or ()):
                    seen["others"] = True               # (the Cantor's own moves filled it first: she goes where there is room)
                ah = her.d.get("ahold") or {}
                return ah.get("dev") == cradle["id"] or (seen["tether"] and ah.get("dev") and ah.get("dev") != frame_id)
            done = ticks(6000, 5, watch)
            ah = her.d.get("ahold") or {}
            if ah.get("dev") != cradle["id"]:
                k_ = active(seen["keeper"]) if seen["keeper"] else None
                br_ = mgr.brains.get(seen["keeper"]) if seen["keeper"] else None
                cur_ = br_.current if br_ else None
                print("     (the Keeper: %s %s %s at %s goal %s; she: %s at %s; the cradle holds %s; orders %s)"
                      % (cur_.name if cur_ else None, getattr(cur_, "phase", None), getattr(cur_, "to", None),
                         [round(v, 1) for v in k_.pos] if k_ else None, getattr(cur_, "fgoal", None), her.d.get("tether"),
                         [round(v, 1) for v in her.pos], cradle["occ"], hive.get("orders")))
            check(seen["keeper"] is not None and (H.s.npcs.index.get(seen["keeper"]) or {}).get("hcaste") == "keeper",
                  "a Keeper took up the order (%s)" % seen["keeper"])
            check(seen["tether"] is not None and seen["tether"] == seen["keeper"],
                  "she was led on its tether (%s)" % seen["tether"])
            check((ah.get("dev") or "").rsplit(":", 1)[0] == cradle["id"].rsplit(":", 1)[0] or (seen["others"] and ah.get("dev") and ah.get("dev") != frame_id),
                  "she is in the cradle at the end - or, someone else put in it first, wherever there was room (%s, after %s ticks)"
                  % (ah.get("dev"), done))
            check(not any(o.get("id") == her.id for o in hive.get("orders") or ()), "the order is done with")
            check(not her.d.get("tether"), "off the tether once put in")

        # ================================================================ 3. the strip reflex
        cap = None
        for nid in H.captives_of(hive):
            o = active(nid)
            if o is not None and o.alive and (o.d.get("ahold") or {}).get("kind") in ("frame", "organ", "echo", "memory", "cocoon"):
                cap = o                                 # (held at the height of the floor a Keeper stands on)
                break
        # (the reflex is every unit's: a Keeper free of a captive if there is one - the Cantor keeps them busy - else another)
        keeper = next((active(k) for caste in ("keeper", "drone", "wright", "sentinel") for k in H.units_of(hive, caste)
                       if active(k) is not None and not active(k).d["hollow"].get("lead")
                       and not any(AA.holder_of(o) == k for o in mgr.active.values())), None)
        check(cap is not None and keeper is not None, "a held captive and one of the hive free for the strip reflex")
        if cap is not None and keeper is not None:
            outfit0 = json.dumps(cap.outfit, sort_keys=True)
            cap.inv.slots[0] = I.make("bread", 2)
            cap.inv.slots[1] = I.make("knife", 1) if I.get("knife") else I.make("bread", 1)
            cap.wallet = 12.0
            cap.d["wallet"] = 12.0
            ah = cap.d["ahold"]
            hv_, dv_ = H.devices.get(ah["dev"])
            put_npc(keeper, stand_at(dv_["stand"]))
            print("     the %s %.2f m from her" % (keeper.d["hollow"].get("caste"), math.dist(keeper.pos, cap.pos)))
            br = mgr.brains.get(keeper.id)
            br.switch(A.Idle(dur=30.0), mgr)
            ok = ticks(400, 5, lambda i: not AA.carries(cap))
            check(ok is not None, "the unit within arm's reach took everything she carried")
            check(json.dumps(cap.outfit, sort_keys=True) == outfit0, "and not one thing she wears")
            check(not any(it and not str(it.get("k", "")).startswith("cloth:") for it in cap.inv.slots) and cap.wallet == 0.0,
                  "her pockets and purse are empty")
            check(int((keeper.d["hollow"].get("stats") or {}).get("stripped", 0)) > 0,
                  "the items went to its haul (and on to the stores: %d in it now)" % len(keeper.d["hollow"].get("haul") or []))

        # ================================================================ 4. a Drone puts a haul away
        drone = next((active(k) for k in H.units_of(hive, "drone") if active(k) is not None), None)
        check(drone is not None, "a Drone in the world")
        if drone is not None:
            def vault_items():
                # (how many plates: stacks merge in a vault's chest)
                n_ = 0
                for c in a["vaults"]:
                    t = s.world.get_tile(c[0], c[1], c[2]) or {}
                    n_ += sum(int(it.get("n", 1)) for it in (t.get("inv") or ()) if it and it.get("k") == "chitin_plate")
                return n_ + sum(int(it.get("n", 1)) for it in hive.get("vault_q") or () if it and it.get("k") == "chitin_plate")
            before = vault_items()
            drone.d["hollow"]["haul"] = [I.make("chitin_plate", 3), I.make("chitin_plate", 2)]
            # (its own haul gone, and plates in a vault: another unit's plate put away meanwhile does not end the wait)
            ok = ticks(3600, 10, lambda i: not drone.d["hollow"].get("haul") and vault_items() > before)
            check(not drone.d["hollow"].get("haul"), "the Drone's haul is put away")
            check(ok is not None, "the plates are in a vault (%d -> %d)" % (before, vault_items()))

        # ================================================================ 4b. a Wright frees a jammed wheel
        wheel = next((d for d in H.devices.devices_of(hive, "dynamo") if d.get("stand") and not d.get("broken")), None)
        wr = next((active(k) for k in H.units_of(hive, "wright") if active(k) is not None), None)
        if wheel is not None and wr is not None:
            wheel.setdefault("st", {})["jam"] = True
            put_npc(wr, stand_at(wheel["stand"]))
            ok = ticks(2400, 10, lambda i: not (wheel.get("st") or {}).get("jam"))
            check(ok is not None, "a Wright frees the jammed axle of the dynamo (after %s ticks)" % ok)
        else:
            print("     (no dynamo with a Wright in this hive: the jammed axle is not tried)")

        # ================================================================ 5. a Sentinel and the player inside the walls
        set_hour(s, 11.0)                                       # (by day: what its eyes miss at dusk is another matter)
        sent = None
        for k in H.units_of(hive, "sentinel"):
            u = active(k)
            if u is not None and H.inside(hive, u.pos) and u.pos[1] > hive["y"]:
                sent = u
                break
        check(sent is not None, "a Sentinel on the surface")
        if sent is not None:
            alarm0 = float(hive.get("alarm", 0.0))
            ws.sent.clear()
            # in front of it, a few paces off, in the courtyard
            fx_, fz_ = -math.sin(sent.yaw), -math.cos(sent.yaw)
            spot = stand_at([sent.pos[0] + fx_ * 4.0, sent.pos[1], sent.pos[2] + fz_ * 4.0])
            p.pos = list(spot)
            seen = {"fight": False, "hit": False}

            def watch2(i):
                for k in H.units_of(hive, "sentinel"):
                    br = mgr.brains.get(k)
                    if br and br.current is not None and br.current.name == "hollow_fight" and br.current.target == p.id:
                        seen["fight"] = True
                if any(m.get("t") == "combat" and m.get("t2") == p.id and (mgr.index.get(m.get("a")) or {}).get("hcaste") == "sentinel"
                       for m in ws.sent[-60:]):
                    seen["hit"] = True
                return seen["fight"] and seen["hit"]
            ticks(1200, 5, watch2)
            scr = [m for m in ws.sent if m.get("t") == "fx" and m.get("kind") == "hollow_screech"]
            check(bool(scr), "a screech (%d)" % len(scr))
            check(float(hive.get("alarm", 0.0)) > alarm0, "the hive's alarm rose (%.2f -> %.2f)" % (alarm0, hive.get("alarm", 0.0)))
            check(seen["fight"], "a Sentinel fights the intruder")
            check(seen["hit"], "and strikes at the player")
            p.pos = list(outside)
            ticks(200)

        # ================================================================ 6. a Seeker learns a town in its sight
        towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - hive["x"], t["z"] - hive["z"]))
        # for the raid and the lure: the nearest town with people enough (a hamlet of five has no woman walking alone)
        T2 = next((t for t in towns if len(mgr.by_town.get(t["id"], ())) >= 25), towns[0])
        T = towns[0]
        hive["known"] = {}
        hive["missions"] = [m for m in hive.get("missions") or () if m.get("kind") != "seek"]
        # a spot out past its edge with the town's roofs in plain sight (a hill or a wood in the way hides a town)
        from sentient.ai import perception as P
        load(s, T["x"], T["z"], 6)
        ang0 = math.atan2(hive["z"] - T["z"], hive["x"] - T["x"])
        c, clear = None, False
        for k_ in range(16):
            ang = ang0 + (k_ // 2 + 1) * 0.4 * (1 if k_ % 2 else -1) if k_ else ang0
            for dd in (T["r"] + 40, T["r"] + 25):
                cc = AA.ground_cell(mgr, T["x"] + math.cos(ang) * dd, T["z"] + math.sin(ang) * dd, y_ref=T.get("h"))
                eye = (cc[0] + 0.5, cc[1] + 1.7, cc[2] + 0.5)
                if P.raycast_visibility(s.world, eye, (T["x"], float(T.get("h", cc[1])) + 7.0, T["z"])) > 0.2:
                    c, clear = cc, True
                    break
            if c is not None:
                break
        if c is None:
            c = AA.ground_cell(mgr, T["x"] + math.cos(ang0) * (T["r"] + 40), T["z"] + math.sin(ang0) * (T["r"] + 40), y_ref=T.get("h"))
        p.pos = [c[0] + 6.5, c[1] + 0.01, c[2] + 0.5]
        sk = bring(H.units_of(hive, "seeker")[0], [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5])
        check(sk is not None, "a Seeker in the world")
        if sk is not None:
            ticks(20)
            m = {"id": "mseek", "kind": "seek", "unit": sk.id, "tid": None, "state": "out", "t0": round(s.clock.t, 1),
                 "t": round(s.clock.t, 1), "cargo": [], "dir": round(math.atan2(T["z"] - c[2], T["x"] - c[0]), 3),
                 "until": round(s.clock.t + 900, 1), "out_until": round(s.clock.t + 450, 1)}
            hive["missions"].append(m)
            sk.d["hollow"]["task"] = {"k": "seek", "mission": "mseek", "tid": None}
            mgr.brains[sk.id].interrupt = "task"
            if clear:
                ok = ticks(600, 5, lambda i: T["id"] in (hive.get("known") or {}))
                kn = (hive.get("known") or {}).get(T["id"]) or {}
                check(ok is not None, "the Seeker learned %s, in plain sight (%s)" % (T["name"], sorted((hive.get("known") or {}).keys())))
            else:                                       # (no clear view of it anywhere about: whatever town it sees first)
                ok = ticks(1200, 5, lambda i: bool(hive.get("known")))
                kn = next(iter((hive.get("known") or {}).values()), {})
                check(ok is not None, "the Seeker learned a town in its sight (%s)" % sorted((hive.get("known") or {}).keys()))
            check(kn.get("how") == "seeker" and (mgr.index.get(kn.get("by")) or {}).get("hcaste") == "seeker",
                  "by a Seeker's own sight (%s, %s)" % (kn.get("how"), kn.get("by")))

        # ================================================================ 7. a Reaper's raid at night
        # (the night's wild creatures are another story: none spawn near these scenes, and those about are gone)
        s.creatures._night_spawns = lambda: None
        for c_ in list(s.creatures.items.values()):
            if c_.hostile:
                s.creatures.items.pop(c_.id, None)
        # (nor do the hive's ships fly a raid of their own over these scenes, drafting this Reaper as crew: ufo.py)
        ships_ = getattr(H, "ships", None)
        launch0 = getattr(ships_, "launch", None)
        if launch0 is not None:
            ships_.launch = lambda *a_, **k_: None
        set_hour(s, 23.0)
        woman = None
        ang = math.atan2(hive["z"] - T2["z"], hive["x"] - T2["x"])
        spot = [T2["x"] + math.cos(ang) * (T2["r"] * 0.95), 0, T2["z"] + math.sin(ang) * (T2["r"] * 0.95)]
        load(s, spot[0], spot[2], 5)
        c = AA.ground_cell(mgr, spot[0], spot[2], y_ref=T2.get("h"))
        # the player far enough off to be no witness (and no light): 45 m out
        pc_ = AA.ground_cell(mgr, T2["x"] + math.cos(ang) * (T2["r"] + 45), T2["z"] + math.sin(ang) * (T2["r"] + 45), y_ref=T2.get("h"))
        p.pos = [pc_[0] + 0.5, pc_[1] + 0.01, pc_[2] + 0.5]
        reaper = bring(H.units_of(hive, "reaper")[0], [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5])
        check(reaper is not None, "a Reaper in the world")
        if reaper is not None:
            ticks(20)
            hive["missions"] = [m for m in hive.get("missions") or () if m.get("unit") != reaper.id]
            hive["missions"].append({"id": "mraid", "kind": "raid", "unit": reaper.id, "tid": T2["id"], "state": "work",
                                     "t0": round(s.clock.t, 1), "t": round(s.clock.t, 1), "cargo": [], "work_t": round(s.clock.t, 1)})
            reaper.d["hollow"]["task"] = {"k": "raid", "mission": "mraid", "tid": T2["id"]}
            # a man, a girl and a woman of the town brought out (everyone else of it set down out of the way, in the square)
            far = AA.ground_cell(mgr, T2["x"], T2["z"], y_ref=T2.get("h"))
            # (the man an unarmed one: a guard would shoot at a true form - the watch's business, town_watch.py)
            people = town_people(T2, want=((lambda e: e.get("sex") == "m" and e.get("age", 0) >= 18
                                            and e.get("prof") not in ("guard", "soldier"), 1),
                                           (lambda e: e.get("sex") == "f" and 18 <= e.get("age", 0) < 60
                                            and e.get("prof") not in ("guard", "soldier"), 1),
                                           (lambda e: 4 <= e.get("age", 0) < 18, 1)))
            man = next((o for o in people if o.sex == "m" and o.age >= 18 and o.profession not in ("guard", "soldier")), None)
            girl = next((o for o in people if o.age < 18 and o.sex == "f" and o.age >= 4), None) or \
                next((o for o in people if o.age < 18 and o.age >= 4), None)
            woman = next((o for o in people if o.sex == "f" and o.age >= 18 and o.age < 60 and o is not man
                          and o.profession not in ("guard", "soldier")), None)
            check(man is not None and woman is not None and girl is not None, "a man, a woman and a girl of %s in the world" % T2["name"])
            for o in mgr.active.values():
                if o.town == T2["id"] and not o.d.get("species") and o.alive and o not in (man, woman, girl):
                    put_npc(o, [far[0] + 0.5 + (hash(o.id) % 7), far[1] + 0.01, far[2] + 0.5])
            # (the watch is another story too: a guard who sees a true form at night may shoot it - town_watch.py - so
            # the guards and soldiers about are sent far off, out of the world, while the Reaper works)
            gone = [T2["x"] - math.cos(ang) * (T2["r"] + 260.0), 80.0, T2["z"] - math.sin(ang) * (T2["r"] + 260.0)]
            for o in list(mgr.active.values()):
                if o.profession in ("guard", "soldier") and not o.d.get("species") and o.alive and o not in (man, woman, girl):
                    try:
                        put_npc(o, gone)
                        mgr.release(o.id)
                    except Exception:
                        pass

            rp = reaper.pos
            reaper.yaw = math.atan2(-(c[0] + 0.5 - rp[0]), -(c[2] + 0.5 - rp[2]))
            def on_raid():
                """The Reaper set down at the spot on its raid (brought back if a ship took it aboard as crew meanwhile)."""
                r_ = bring(reaper.id, [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]) or reaper
                if not any(m_.get("id") == "mraid" for m_ in hive.get("missions") or ()):
                    hive["missions"].append({"id": "mraid", "kind": "raid", "unit": r_.id, "tid": T2["id"], "state": "work",
                                             "t0": round(s.clock.t, 1), "t": round(s.clock.t, 1), "cargo": [],
                                             "work_t": round(s.clock.t, 1)})
                r_.d["hollow"]["task"] = {"k": "raid", "mission": "mraid", "tid": T2["id"]}
                br0 = mgr.brains.get(r_.id)
                if br0 is not None:
                    br0.interrupt = "task"
                return r_

            if man is not None and girl is not None:
                man = hold(man, stand_at([rp[0] + 4.0, rp[1], rp[2] + 1.0]))
                girl = hold(girl, stand_at([rp[0] - 4.0, rp[1], rp[2] - 1.0]))
                reaper = on_raid()
                ticks(300)
                check(not man.d.get("taken") and not man.body.unconscious, "it leaves the man alone")
                check(not girl.d.get("taken") and not girl.body.unconscious, "it leaves the girl alone (%.0f)" % girl.age)
                hold(man, [far[0] + 0.5, far[1] + 0.01, far[2] + 3.5])
                hold(girl, [far[0] + 3.5, far[1] + 0.01, far[2] + 0.5])
            if woman is not None:
                woman.inv.slots[2] = I.make("bread", 1)
                ws.sent.clear()
                ok = None
                for attempt in range(3):
                    # (a lash can miss, she can take fright and go: then another night - set down by it again)
                    reaper = on_raid()
                    rp = reaper.pos
                    wp = stand_at([rp[0] + 4.0, rp[1], rp[2] - 2.5])
                    woman = hold(woman, wp, face=[wp[0] + 5.0, wp[1], wp[2] - 3.0])          # (looking away from it)
                    reaper.yaw = math.atan2(-(wp[0] - reaper.pos[0]), -(wp[2] - reaper.pos[2]))
                    br0 = mgr.brains.get(reaper.id)
                    if br0 is not None:
                        br0.interrupt = "task"
                    ok = ticks(1200, 5, lambda i: bool(woman.d.get("taken")))
                    if ok is not None:
                        break
                    print("     (attempt %d: not yet)" % (attempt + 1))
                tt = woman.d.get("tether") or {}
                br_ = mgr.brains.get(reaper.id)
                check(ok is not None, "it took the woman alone in the dark (after %s ticks; %s %s)"
                      % (ok, br_.current.name if br_ and br_.current else None, br_.last_scores[:3] if br_ else None))
                if ok is None:
                    cur_ = br_.current if br_ else None
                    print("     (the Reaper at %s: %s tid %s freeze %.1f; she at %s, %.1f m off, %s; watchers %s; percepts %s)"
                          % ([round(v, 1) for v in reaper.pos], getattr(cur_, "phase", None), getattr(cur_, "tid", None),
                             getattr(cur_, "freeze", 0.0), [round(v, 1) for v in woman.pos], math.dist(woman.pos, reaper.pos),
                             mgr.brains[woman.id].current.name if mgr.brains.get(woman.id) and mgr.brains[woman.id].current else None,
                             [o.id for o in AA.watchers(mgr, woman.pos, exclude=(woman.id, reaper.id))],
                             [(pc["id"], round(pc.get("dist", 0), 1)) for pc in reaper.percepts or () if pc.get("kind") == "person"][:5]))
                check(woman.body.unconscious and any(e[0] == "sedation" for e in woman.body.effects), "stunned senseless by the lash")
                check(tt.get("by") == reaper.id and tt.get("sling"), "slung on its tether (%s)" % tt)
                check((woman.d.get("taken") or {}).get("how") == "raid", "taken on a raid")
                check(not AA.carries(woman), "everything she carried is gone")
                check(woman.alive and woman.body.health() > 0.5,
                      "and she is alive and unharmed but for the blow (%.2f)" % woman.body.health())
                m = next((m for m in hive.get("missions") or () if m.get("id") == "mraid"), None)
                check(m is not None and m.get("state") == "back" and woman.id in (m.get("cargo") or ()), "the raid turns home with her")
                check(any(m_.get("t") == "fx" and m_.get("kind") == "hollow_stun" for m_ in ws.sent), "the lash's flash (fx hollow_stun)")
                ticks(100)
                br = mgr.brains.get(reaper.id)
                check(br is not None and br.current is not None and br.current.name == "hollow_lead",
                      "it carries her home (%s)" % (br.current.name if br and br.current else None))
            if man is not None and girl is not None:
                check(not man.d.get("taken") and not girl.d.get("taken"), "never a man, never a girl")

        # ================================================================ 8. a Mask's lure
        set_hour(s, 17.1)                                              # (an evening, still light: no ghouls about yet)
        ang = math.atan2(hive["z"] - T2["z"], hive["x"] - T2["x"])
        ax_, az_ = math.cos(ang), math.sin(ang)                         # from the town toward the hive
        px_, pz_ = -az_, ax_                                            # (across it)
        R2 = float(T2["r"])
        load(s, T2["x"] + ax_ * R2, T2["z"] + az_ * R2, 7)
        start = AA.ground_cell(mgr, T2["x"] + ax_ * R2 * 0.65, T2["z"] + az_ * R2 * 0.65, y_ref=T2.get("h"))
        # the player off to one side, far enough that what happens past the edge has no witness, near enough to watch
        pl = AA.ground_cell(mgr, T2["x"] + ax_ * R2 * 0.8 + px_ * 32, T2["z"] + az_ * R2 * 0.8 + pz_ * 32, y_ref=T2.get("h"))
        p.pos = [pl[0] + 0.5, pl[1] + 0.01, pl[2] + 0.5]
        mask = bring(H.units_of(hive, "mask")[0], [start[0] + 0.5, start[1] + 0.01, start[2] + 0.5])
        check(mask is not None, "a Mask in the world")
        adult_w = (lambda e: e.get("sex") == "f" and 18 <= e.get("age", 0) < 60)
        people = [o for o in town_people(T2, want=((adult_w, 4),)) if o.sex == "f" and 18 <= o.age < 60 and not o.body.unconscious
                  and o is not woman and not o.d.get("taken")]
        check(len(people) >= 2, "two women of %s for the Mask" % T2["name"])
        if mask is not None and len(people) >= 2:
            # everyone else of the town well off the Mask's way (and still in the world: no farther than the player can be)
            away = AA.ground_cell(mgr, T2["x"] + ax_ * R2 * 0.1 - px_ * 25, T2["z"] + az_ * R2 * 0.1 - pz_ * 25, y_ref=T2.get("h"))
            for o in list(mgr.active.values()):
                if o.town == T2["id"] and not o.d.get("species") and o.alive and o not in people[:2] and not o.d.get("taken"):
                    put_npc(o, [away[0] + 0.5 + (hash(o.id) % 7), away[1] + 0.01, away[2] + 0.5])
            mh = mask.d["hollow"]
            mh["form"] = "mask"
            mh["mask"]["integrity"] = 0.9
            mask.pos = [start[0] + 0.5, start[1] + 0.01, start[2] + 0.5]
            hive["missions"] = [m for m in hive.get("missions") or () if m.get("unit") != mask.id]
            hive["missions"].append({"id": "mlure", "kind": "lure", "unit": mask.id, "tid": T2["id"], "state": "work",
                                     "t0": round(s.clock.t, 1), "t": round(s.clock.t, 1), "cargo": [], "work_t": round(s.clock.t, 1)})
            mh["task"] = {"k": "lure", "mission": "mlure", "tid": T2["id"]}
            mh.pop("lure_next", None)
            mh.pop("refused", None)
            # (a) she says no
            no, yes = people[0], people[1]
            no = hold(no, open_at([start[0] + px_ * 3.0, start[1], start[2] + pz_ * 3.0]), face=mask.pos)
            kept[:] = [(no, list(no.pos))]
            aside[:] = [[away[0] + 0.5, away[1] + 0.01, away[2] + 0.5]]     # (a friend who keeps her company all evening
            #                                                                  is a witness: the Mask would never have her alone)
            yes = hold(yes, [away[0] + 0.5, away[1] + 0.01, away[2] + 6.5])
            mask.yaw = math.atan2(-(no.pos[0] - mask.pos[0]), -(no.pos[2] - mask.pos[2]))
            real = AA.willingness
            AA.willingness = lambda *a_, **k_: 0.0
            ws.sent.clear()
            mgr.brains[mask.id].interrupt = "task"
            started = lure_started(mask, no, 200)
            ok = ticks(1600, 5, lambda i: bool(mask.d["hollow"].get("refused")))
            said = [m_.get("text") for m_ in ws.sent if m_.get("t") == "say" and m_.get("id") == mask.id]
            nos = list((mask.d["hollow"].get("refused") or {}).keys())
            her_said = [m_.get("text") for m_ in ws.sent if m_.get("t") == "say" and m_.get("id") in nos]
            print("     the Mask:", said[:6])
            print("     she (%s):" % ("the one placed" if no.id in nos else "another"), her_said[:4])
            check(ok is not None, "she would not go: the Mask takes no for an answer")
            if ok is None:
                lure_diag(mask, no)
            check(all(not (mgr.active.get(x) or no).d.get("taken") for x in nos), "nobody taken who said no")
            check(mask.d["hollow"].get("lure_next", 0) > s.clock.t, "it will try someone else another evening")
            # (b) she goes with it
            no = hold(no, [away[0] + 0.5, away[1] + 0.01, away[2] + 9.5])
            AA.willingness = lambda *a_, **k_: 1.2              # (past any doubt: coaxed on, she always goes on)
            mh.pop("lure_next", None)
            yes.inv.slots[3] = I.make("bread", 1)
            mask.pos = [start[0] + 0.5, start[1] + 0.01, start[2] + 0.5]
            yes = hold(yes, open_at([start[0] - px_ * 3.0, start[1], start[2] - pz_ * 3.0]), face=mask.pos)
            kept[:] = [(yes, list(yes.pos))]
            mask.yaw = math.atan2(-(yes.pos[0] - mask.pos[0]), -(yes.pos[2] - mask.pos[2]))
            ws.sent.clear()
            mgr.brains[mask.id].interrupt = "task"
            seen = {"follow": set(), "her": None}

            def watch3(i):
                for o in mgr.active.values():
                    br = mgr.brains.get(o.id)
                    if br and isinstance(br.current, A.Follow) and br.current.kw.get("target") == mask.id:
                        seen["follow"].add(o.id)
                    tk = o.d.get("taken") or {}
                    if tk.get("how") == "lure" and tk.get("by") == mask.id:
                        seen["her"] = o
                return seen["her"] is not None
            started = lure_started(mask, yes, 200)
            ok = ticks(6000, 5, watch3)
            AA.willingness = real
            kept[:] = []
            aside[:] = []
            yes = seen["her"] or yes
            said = [m_.get("text") for m_ in ws.sent if m_.get("t") == "say" and m_.get("id") == mask.id]
            her_said = [m_.get("text") for m_ in ws.sent if m_.get("t") == "say" and m_.get("id") == yes.id]
            print("     the Mask:", said[:8])
            print("     she:", her_said[:5])
            check(yes.id in seen["follow"], "she agreed and followed it")
            if ok is None:
                lure_diag(mask, yes)
            check(ok is not None and (yes.d.get("taken") or {}).get("how") == "lure", "out past the edge it took her (%s)" % ok)
            check((yes.d.get("tether") or {}).get("by") == mask.id, "on its tether")
            check(math.hypot(yes.pos[0] - T2["x"], yes.pos[2] - T2["z"]) > R2, "beyond the town's edge (%.0f m from its middle, r %.0f)"
                  % (math.hypot(yes.pos[0] - T2["x"], yes.pos[2] - T2["z"]), R2))
            check(len(said) >= 3, "it spoke to her (greeting, the lure, the slip)")
            check(not AA.carries(yes), "everything she carried is gone")
        if launch0 is not None:
            ships_.launch = launch0

        # ================================================================ 9. a Mask torn to nothing sheds its face
        mask2 = None
        if len(H.units_of(hive, "mask")) > 1:
            mask2 = bring(H.units_of(hive, "mask")[1], [start[0] + 2.5, start[1] + 0.01, start[2] + 2.5])
        mask2 = mask2 or mask
        check(mask2 is not None, "a Mask in the street")
        if mask2 is not None:
            mh = mask2.d["hollow"]
            mh["form"] = "mask"
            mh["mask"]["integrity"] = 0.08
            mgr.brains[mask2.id].interrupt = "task"
            ticks(5)
            part = mask2.body.parts["chest"]
            part["hp"] = max(1.0, part["hp"] - part["max"] * 0.25)
            ws.sent.clear()
            mgr.brains[mask2.id].interrupt = "hit"
            ticks(40)
            check(mh.get("form") == "true", "the torn face came away")
            check(any(m_.get("t") == "fx" and m_.get("kind") == "hollow_shed" and m_.get("id") == mask2.id for m_ in ws.sent),
                  "everyone near saw it (fx hollow_shed)")
            snap = {}
            from sentient.hollow import hooks as HK
            HK.snapshot(mgr, mask2, snap)
            check(snap.get("al") == 1 and snap.get("name") == mh.get("desig"),
                  "its name over its head is its designation (%s)" % snap.get("name"))

        # ================================================================ 10. words, a blow answered, a captive freed, the pens fed
        import random as _r
        rng = _r.Random(5)
        mk = mask2 or mask
        if mk is not None:
            mk.d["hollow"]["form"] = "mask"
            mk.d["hollow"]["mask"]["integrity"] = 0.9
            r1 = AM.reply(rng, mk, "hello there", mgr, p.id)
            r2 = AM.reply(rng, mk, "what's your name?", mgr, p.id)
            r3 = AM.reply(rng, mk, "will you dance with me?", mgr, p.id)
            check(all(isinstance(r, dict) and set(r) >= {"say", "emotion", "action", "like"} and r["say"] for r in (r1, r2, r3)),
                  "a Mask answers like a man (%s / %s / %s)" % (r1["say"], r2["say"], r3["say"]))
            check(r3["say"] in AM.MASK_DEFLECT, "and turns aside anything like courting (%s)" % r3["say"])
            check(mk.name.split(" ")[0] in r2["say"] or mk.d.get("first", "?") in r2["say"], "with the name its face goes by")
            pc_txt = AM.persona_clause(mk, mgr)
            check("not human" in pc_txt and "never flirt" in pc_txt and "conceal" in pc_txt, "its persona: conceal what it is, never flirt")
        # back to the hive, outside its gate
        p.pos = list(outside)
        load(s, hive["x"], hive["z"], 5)
        ticks(100)
        kp = next((active(k) for k in H.units_of(hive, "keeper") if active(k) is not None and not active(k).d["hollow"].get("lead")), None)
        tf = kp or next((active(k) for k in H.units_of(hive)
                         if active(k) is not None and active(k).d["hollow"].get("form") != "mask"), None)
        if tf is not None:
            rtf = AM.reply(rng, tf, "what are you?", mgr, p.id)
            check(bool(rtf.get("say")), "a true form answers in the Choir's words (%s)" % rtf.get("say"))
            check("not human" in AM.persona_clause(tf, mgr), "its persona: the Choir's voice")
            p.pos = [tf.pos[0] + 1.1, tf.pos[1], tf.pos[2]]
            hp0 = sum(q["hp"] for q in tf.body.parts.values())
            for i in range(20):                          # (until a blow lands: some miss)
                mgr.attack(p, tf.id)
                if sum(q["hp"] for q in tf.body.parts.values()) < hp0 - 1e-6:
                    break

            def fights(i):
                br = mgr.brains.get(tf.id)
                cur = br.current if br is not None else None
                return cur is not None and cur.name == "hollow_fight" and cur.target == p.id
            ok = ticks(200, 2, fights)
            check(ok is not None, "struck, it fights back")
            p.pos = list(outside)
            ticks(100)
        # a captive set free from her frame by the player: the alarm, and a Keeper takes her back
        dev = next((d for d in H.devices.devices_of(hive, "frame") if any(d["occ"]) and active(next(x for x in d["occ"] if x))), None)
        if dev is not None:
            slot = next(i for i, o in enumerate(dev["occ"]) if o)
            fr = active(dev["occ"][slot])
            p.pos = stand_at([dev["stand"][0] + 2, dev["stand"][1], dev["stand"][2]])
            ticks(10)
            alarm0 = float(hive.get("alarm", 0.0))
            H.devices.free_slot_by(hive, dev, slot, p.id)
            p.pos = list(outside)
            ks = [active(k) for k in H.units_of(hive, "keeper") if active(k) is not None]
            check(any((AA.rt_of(k).get("alarm") or {}).get("nid") == fr.id for k in ks), "the hive's Keepers hear of it (the alarm)")
            check(float(hive.get("alarm", 0.0)) > alarm0, "and the hive's alarm rose")
            seen = {"sub": None}

            def back(i):
                for k in H.units_of(hive):
                    br = mgr.brains.get(k)
                    cur = br.current if br is not None else None
                    if cur is not None and cur.name == "hollow_subdue" and getattr(cur, "tid", None) == fr.id:
                        seen["sub"] = (mgr.index.get(k) or {}).get("hcaste")
                if seen["sub"] is None and AA.holder_of(fr) in H.units_of(hive) and fr.body.unconscious:
                    seen["sub"] = (mgr.index.get(AA.holder_of(fr)) or {}).get("hcaste")      # (stung and on its tether already)
                return bool(fr.d.get("ahold")) or AA.stage_of(H, fr) == "pen"
            ok = ticks(6000, 1, back)
            check(seen["sub"] in ("keeper", "sentinel"), "one of the hive went after her with a sting (a %s)" % seen["sub"])
            check(ok is not None, "and she is held again (%s)" % ((fr.d.get("ahold") or {}).get("kind") or AA.stage_of(H, fr)))
            if ok is None:
                hid = AA.holder_of(fr)
                br_ = mgr.brains.get(hid) if hid else None
                print("     (she at %s, %s, tether %s; its holder doing %s %s; orders %s)"
                      % ([round(v, 1) for v in fr.pos], "senseless" if fr.body.unconscious else "awake", fr.d.get("tether"),
                         br_.current.name if br_ and br_.current else None, getattr(br_.current, "phase", None) if br_ and br_.current else None,
                         hive.get("orders")))
        # a hungry captive in a pen: a bowl of gel set down by her
        cap2 = next((active(x) for x in H.captives_of(hive)
                     if active(x) is not None and (active(x).d.get("ahold") or {}).get("kind") == "berth"), None)
        if cap2 is not None and hive.get("pens"):
            pen = hive["pens"][0]
            H.devices.release(cap2, "transfer")
            AA.pen_in(H, hive, pen, cap2)
            AA.push_in(pen, cap2)
            cap2.body.hunger = 0.8
            cells = pen["cells"]
            mid = cells[len(cells) // 2]

            def fed(i):
                return any(e.item.get("k") == "hollow_gel" for e in s.entities.near((mid[0] + 0.5, mid[1] + 0.5, mid[2] + 0.5), 3.0))
            ok = ticks(6000, 10, fed)                   # (every Keeper may be leading someone the length of the hive first)
            check(ok is not None, "a Keeper fed the pen (a bowl of gel inside it)")
            if ok is None:
                for k in H.units_of(hive, "keeper"):
                    br_ = mgr.brains.get(k)
                    print("     (keeper %s: %s %s)" % (k, br_.current.name if br_ and br_.current else None,
                                                     dict(br_.current.kw) if br_ and br_.current else None))
                print("     (the vines: %s; orders: %s; she: %s, hunger %.2f)"
                      % ([(v["id"], v.get("st")) for v in H.devices.devices_of(hive, "vine")],
                         [(o.get("id"), o.get("to"), o.get("why")) for o in hive.get("orders") or ()],
                         [round(v, 1) for v in cap2.pos], cap2.body.hunger))
        # out of the world: a Mask's face wears in town; the hive's people stand at home
        if len(H.units_of(hive, "mask")) > 1:
            m2 = H.units_of(hive, "mask")[-1]
            if m2 in mgr.active:
                mgr.release(m2)
            sm = mgr.index[m2]
            hive["missions"] = [m for m in hive.get("missions") or () if m.get("unit") != m2]
            hive["missions"].append({"id": "mbg", "kind": "lure", "unit": m2, "tid": T2["id"], "state": "work", "t0": s.clock.t,
                                     "t": s.clock.t, "cargo": [], "work_t": s.clock.t})
            sm["mask_i"] = 0.6
            AM.bg_hive(H, hive, 1200.0, s.clock.t, False)
            check(sm.get("mask_i", 1.0) < 0.6, "a Mask away in a town wears its face down (%.2f)" % sm.get("mask_i", 1.0))
            hive["missions"] = [m for m in hive.get("missions") or () if m.get("id") != "mbg"]
            sm["pos"] = [T2["x"] + 0.5, 60.0, T2["z"] + 0.5]
            AM.bg_hive(H, hive, 60.0, s.clock.t, False)
            check(H.inside(hive, sm["pos"]), "home again when it has no mission (%s)" % sm.get("pos"))
            sm["mask_i"] = 0.2
            if AA.skin_start() is not None:
                # the vat grows the face itself, over a game day, from one the Memory Loom read out (hive["faces"])
                for o_id in H.units_of(hive, "mask"):
                    if o_id != m2 and o_id not in mgr.active:
                        mgr.index[o_id]["mask_i"] = 1.0         # (no other Mask away from the world takes the vat first)
                for v in H.devices.devices_of(hive, "skinvat"):
                    v.pop("mask", None)
                sm.pop("vat", None)                     # (as its record has it too: a worn face, none growing)
                rec_ = mgr.load_record(m2)
                if rec_ is not None and isinstance(rec_.get("hollow"), dict):
                    rec_["hollow"].setdefault("mask", {})["integrity"] = 0.2
                    mgr._write(rec_)
                hive["faces"] = max(1, int(hive.get("faces", 0) or 0))
                AM.bg_hive(H, hive, 60.0, s.clock.t, False)
                vat = AA.vat_for(H, hive, m2)
                check(vat is not None, "a worn Mask at home: the skin vat begins a face for it (faces left %s)" % hive.get("faces"))
                if vat is not None:
                    from sentient.hollow.devices import KINDS
                    KINDS["skinvat"].work(H, hive, vat, 1300.0, s.clock.t)
                    AM.bg_hive(H, hive, 60.0, s.clock.t, False)
            else:
                for _ in range(8):
                    AM.bg_hive(H, hive, 60.0, s.clock.t, False)
            check(sm.get("mask_i", 0) == 1.0, "a worn Mask at home grows a new face (%s)" % sm.get("mask_i"))

        # ================================================================ errors
        act_err = [(o.id, o.debug.get("action_error")) for o in mgr.active.values() if o.d.get("species") and o.debug.get("action_error")]
        check(not act_err, "no action of theirs broke (%s)" % act_err[:3])
        mine = [(sig, rec.get("total")) for sig, rec in errors._seen.items()
                if any(isinstance(f, tuple) and f[0] in ("alien_mind.py", "alien_actions.py") for f in sig[1:])]
        for sig, k in mine:
            print("     error:", sig, k)
        check(not mine, "no errors from the alien minds")
        others = [sig for sig in errors._seen if sig not in dict(mine)]
        for sig in others:
            print("     (elsewhere)", sig)
        log = os.path.join(data, "errors.log")
        check(not os.path.exists(log) or not open(log).read().strip() or not mine, "the errors log has nothing of ours")
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
    print("%d check(s) failed" % len(FAILS) if FAILS else "all checks passed", "(%.0f s)" % (time.time() - t_start))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
