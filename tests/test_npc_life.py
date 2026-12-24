"""NPC life regression test: people in a town look after themselves, keep their personal space, learn their
town, react to a crime, and can be talked into things - and what they remember survives a save.

    python tests/test_npc_life.py [seed] [game_hours]

Runs a fresh world without the LLM (template replies) for a game day (about two minutes) and checks:
  * nobody dies of thirst, hunger or cold, and hunger/thirst stay in a healthy range on average;
  * eating and drinking errands mostly succeed (walks to wells, pantries and shops don't fail);
  * standing people almost never overlap (personal space);
  * everyone knows where water and food are (the map of places), and memories accumulate;
  * a theft seen by bystanders leaves a 'witness' memory, and those who mean to report it do (the bystanders, old
    enough to go to a guard, are picked by the light at the spot, as the game itself judges who saw it; the scene is the
    first there is, never the busiest; while every witness rightly keeps quiet - they like the thief, or do not care -
    another theft a game hour on, three at most);
  * warming up, someone is shoved off the spot only out of its room indoors (never while beside it), or well away
    from it outdoors;
  * a stranger asked politely and persistently agrees to follow - and really follows; the chat history
    comes back when the conversation window is reopened (the stranger is someone with time for a chat, not
    someone hiding, fleeing or going to see what a cry for help was);
  * minds (memories, places, intentions, company meter) round-trip through save/load.
"""
import collections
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
        self.out = []

    def send_json(self, m):
        self.out.append(m)

    def send_text(self, t):
        pass


def ordinary(n):
    """One of the town's own people: not one of the Hollow, nor someone they have taken or hold (sentient/hollow/; on a seed
    whose world grows a hive by the town they come into the world too - the town's life is what this test is about), nor an
    android (tests/test_androids.py)."""
    d = n.d
    return not (d.get("android") or d.get("species") or d.get("taken") or d.get("ahold") or d.get("tether") or d.get("crown"))


def warm_checks(s, people):
    """WarmUp's own test of being shoved off the spot, on this town's buildings: a fire or a seat in a room - anywhere in
    that room is in its warmth (a crowd round the hearth jostles people about in it), out of the room is off it; a fire
    outdoors - more than 2.2 m from it is off it."""
    from sentient.ai import actions as A
    reg = s.townreg
    n = people[0] if people else None
    found = None
    for es in reg.buildings.values():
        for e in es:
            for a in e.get("anchors", []):
                if a.get("k") not in ("hearth", "stove", "seat") or found:
                    continue
                aa = s.npcs._with_stand(a)
                st = (aa or {}).get("s") or (aa or {}).get("p")
                room = reg.room_at(st[0], st[1], st[2])[1] if st else None
                if room is None:
                    continue
                p = aa["p"]
                far = None
                for x in range(room["x0"], room["x1"] + 1):
                    for z in range(room["z0"], room["z1"] + 1):
                        dx = max(p[0] - (x + 0.5), 0.0, (x + 0.5) - (p[0] + 1))
                        dz = max(p[2] - (z + 0.5), 0.0, (z + 0.5) - (p[2] + 1))
                        if math.hypot(dx, dz) > 2.4 and reg.room_at(x, st[1], z)[1] == room:
                            far = [x + 0.5, float(st[1]), z + 0.5]
                out = None
                for k in range(1, 12):
                    for c in ((room["x1"] + k, room["z0"]), (room["x0"] - k, room["z0"]), (room["x0"], room["z1"] + k), (room["x0"], room["z0"] - k)):
                        if out is None and reg.room_at(c[0], st[1], c[1])[0] is None:
                            out = [c[0] + 0.5, float(st[1]), c[1] + 0.5]
                if far and out:
                    found = (aa, far, out)
    if n is None or found is None:
        print("skip  no fire or seat in a room with space to be shoved in this town")
        return
    aa, far, out = found
    edge = None                     # (a fire or seat at its room's edge - a seat by the door: a step across that edge, beside it)
    for es in reg.buildings.values():
        for e in es:
            for a in e.get("anchors", []):
                if a.get("k") not in ("hearth", "stove", "seat") or edge:
                    continue
                ea = s.npcs._with_stand(a)
                st = (ea or {}).get("s") or (ea or {}).get("p")
                room = reg.room_at(st[0], st[1], st[2])[1] if st else None
                if room is None:
                    continue
                q = ea["p"]
                for x, z in ((q[0] - 0.4, q[2] + 0.5), (q[0] + 1.4, q[2] + 0.5), (q[0] + 0.5, q[2] - 0.4), (q[0] + 0.5, q[2] + 1.4)):
                    if edge is None and reg.room_at(math.floor(x), st[1], math.floor(z))[1] != room:
                        edge = (ea, [x, float(st[1]), z])
    pos0 = list(n.pos)
    act = A.WarmUp(anchor=aa)
    act.a = aa

    def shoved(at, a=None):
        act.a = a or aa
        n.pos = list(at)
        return act._shoved(n, s.npcs)
    try:
        inside = shoved(far)
        outside = shoved(out)
        fire = {"k": "campfire", "p": [int(out[0]), int(out[1]), int(out[2])], "s": [int(out[0]), int(out[1]), int(out[2])]}
        near_fire = shoved([out[0] + 1.5 * (1 if out[0] > far[0] else -1), out[1], out[2]], fire)
        away = shoved([out[0] + 3.5 * (1 if out[0] > far[0] else -1), out[1], out[2]], fire)
        beside = shoved(edge[1], edge[0]) if edge else None
    finally:
        n.pos = pos0
    check(not inside and outside, "warming up indoors: jostled across its room (%.1f m off) is still in the warm; pushed out of "
          "it is shoved off (%s %s)" % (math.dist(far, aa["p"]), inside, outside))
    if edge:
        check(beside is False, "... and beside a seat or fire at its room's edge, a step across that edge, still at it (%s)" % beside)
    else:
        print("skip  no fire or seat at the edge of its room in this town")
    check(not near_fire and away, "warming up outdoors: a step off the fire is still by it, 3 m off is shoved off (%s %s)" % (near_fire, away))


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 777
    hours = float(sys.argv[2]) if len(sys.argv) > 2 else 24.0
    from sentient.app import App
    from sentient.ai import brain as BR
    from sentient.ai import perception as P
    from sentient.life.mind import Mind
    data = tempfile.mkdtemp(prefix="npclife_")
    t0 = time.time()
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Life", "seed": seed, "size": 2048})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join"})
        p = s.player
        p.body.god = True
        w = s.world
        cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                w.request(cx + dx, cz + dz)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                w.wait_chunk(cx + dx, cz + dz, 30)
        # count how errands end
        outcomes = collections.Counter()
        orig_step = BR.Brain.step

        def step(self, ctx, dt):
            act = self.current
            orig_step(self, ctx, dt)
            if act is not None and self.current is None and act.name in ("eat", "drink", "fetch_food", "buy", "sleep"):
                outcomes[(act.name, self.cooldown.get(act.name, 0) > ctx.now() + 25)] += 1
        BR.Brain.step = step
        ticks = int(hours * 50 / 0.05)
        overlaps = samples = 0
        staged = []                      # [(thief, witnesses, victim, the witnesses who meant to report it at once)]
        next_stage = ticks // 4
        seen = set()
        for i in range(ticks):
            s._tick(0.05)
            if i % 200 == 0:
                st = [n for n in s.npcs.active.values() if n.alive and not n.sitting and not n.sleeping]
                seen.update(n.id for n in s.npcs.active.values())
                for a in range(len(st)):
                    for b in range(a + 1, len(st)):
                        if abs(st[a].pos[1] - st[b].pos[1]) < 1.2:
                            samples += 1
                            if math.hypot(st[a].pos[0] - st[b].pos[0], st[a].pos[2] - st[b].pos[2]) < 0.5:
                                overlaps += 1
            # stage a theft in plain view of bystanders, a quarter of the way through: the first scene there is at that moment,
            # as it comes (never the busiest: a crowd of witnesses would hide witnesses who seldom report).  A witness who likes
            # the thief, or does not care, rightly keeps quiet (society.witnessed): while nobody who saw it means to report
            # it, another theft a game hour on, by others, three at most
            if len(staged) < 3 and i >= next_stage and i % 100 == 0 and not any(st_[3] for st_ in staged):
                people = [n for n in s.npcs.active.values() if n.alive and not n.sleeping and not n.body.unconscious and ordinary(n)]
                used = {x.id for th_, ws_, v_, m_ in staged for x in [th_, v_] + ws_}
                for v in people:
                    if v.profession in ("guard", "soldier") or v.id in used:
                        continue
                    # bystanders who can see it: in their line of sight and in front of them (nobody sees behind their back) -
                    # judged as NPCManager.witness judges it, by the light there is at the spot (and from their eyes, crouched
                    # or not): picked in full daylight while the game used the real light (a stormy noon, a room indoors),
                    # the "witness" could have seen nothing at all, and remembered nothing.  And old enough to tell a guard
                    # (Brain.candidates offers ReportCrime from ten): a three-year-old who saw it is no witness to report it
                    lit = max(P.light_at(w, v.pos, s.clock.daylight(), s.npcs.light_cache), 0.2)
                    vis = [o for o in people if o is not v and o.id not in used and o.profession not in ("guard", "soldier")
                           and o.age >= 10 and math.dist(o.pos, v.pos) < 18
                           and P.view_check(w, (o.pos[0], o.pos[1] + (1.25 if o.crouch else 1.62), o.pos[2]), s.npcs._view_yaw(o),
                                            (v.pos[0], v.pos[1] + 1.6, v.pos[2]), (v.pos[0], v.pos[1] + 1.1, v.pos[2]), 150.0, 40.0, lit)[0] > 0.3]
                    if len(vis) >= 2:
                        thief, witnesses = vis[0], vis[1:]
                        s.npcs.witness(v.pos, "theft", thief.id, v.id)
                        meant = [o for o in witnesses if any(it.get("target") == thief.id for it in o.mind.intents.of("report"))]
                        staged.append((thief, witnesses, v, meant))
                        next_stage = i + int(50.0 / 0.05)          # (a game hour on, if another is wanted)
                        break
        BR.Brain.step = orig_step
        # --- survival
        deaths = []
        for nid in seen:
            sm = s.npcs.index.get(nid)
            if sm and not sm.get("alive"):
                rec = s.npcs.load_record(nid) or {}
                deaths.append((rec.get("body") or {}).get("cause_of_death"))
        bad = [d for d in deaths if d in ("dehydration", "starvation", "hypothermia")]
        check(not bad, "nobody died of thirst, hunger or cold (%d people, deaths: %s)" % (len(seen), deaths or "none"))
        alive = [n for n in s.npcs.active.values() if n.alive]
        hun = sum(n.body.hunger for n in alive) / max(1, len(alive))
        thi = sum(n.body.thirst for n in alive) / max(1, len(alive))
        check(hun < 0.65 and thi < 0.65, "people eat and drink (average hunger %.2f, thirst %.2f)" % (hun, thi))
        tot = sum(v for (a, f), v in outcomes.items() if a != "sleep")
        failed = sum(v for (a, f), v in outcomes.items() if f and a != "sleep")
        check(tot > 0 and failed / tot < 0.35, "eating and drinking errands succeed (%d of %d failed)" % (failed, tot))
        check(samples > 0 and overlaps / samples < 0.01, "standing people keep their personal space (%d overlaps in %d samples)" % (overlaps, samples))
        # --- the map of places and memories
        knows = [n for n in alive if n.mind.places.known("water", s.clock.t, 0.0) and
                 (n.mind.places.known("food", s.clock.t, 0.0) or n.mind.places.known("pantry", s.clock.t, 0.0))]
        check(len(knows) >= len(alive) * 0.6, "people know where water and food are (%d of %d)" % (len(knows), len(alive)))
        mems = sum(len(n.mind.memories) for n in alive)
        check(mems > len(alive), "memories accumulate (%d memories for %d people)" % (mems, len(alive)))
        # --- the crime
        if staged:
            def saw(o, th):
                return [m for m in o.mind.memories if m["kind"] == "witness" and m.get("who") == th.id]
            rem = [len([o for o in ws if saw(o, th)]) for th, ws, v, meant in staged]
            check(all(rem), "every staged theft seen by bystanders is remembered (%s of %s witnesses, %d thefts)"
                  % (rem, [len(ws) for th, ws, v, meant in staged], len(staged)))
            # who meant to report it is the game's own judgement of each witness at the moment (duty against liking the
            # thief); that they then do - tell a guard, or still mean to by evening - is what is checked, for most of them
            meant = [(th, o) for th, ws, v, mt in staged for o in mt]
            told = [o for th, o in meant if any(m.get("told") for m in saw(o, th))]
            pending = [o for th, o in meant if o not in told and any(it.get("target") == th.id for it in o.mind.intents.of("report"))]
            print("     (thefts staged: %d; witnesses meaning to report: %d; told a guard: %d; still meaning to: %d)"
                  % (len(staged), len(meant), len(told), len(pending)))
            if meant:
                check(2 * (len(told) + len(pending)) >= len(meant),
                      "witnesses who mean to report it do: they told a guard or still mean to (%d of %d)" % (len(told) + len(pending), len(meant)))
            elif len(staged) >= 3:
                check(False, "somebody who saw one of three staged thefts means to report it")
            else:
                print("skip  every witness of the staged theft rightly keeps quiet (they like the thief, or do not care)")
        else:
            print("skip  no bystanders in view for the staged theft this run")
        # --- talking someone into following
        # someone with no pressing need (a parched or exhausted person rightly sees to that first) - and nothing on hand that
        # comes before a stranger's chat: running from or hiding from something, going to see what a cry for help in the
        # night was, fighting, ashamed or hurting (NPCManager.wont_stop_for_player) rightly gets the player a "Not now!" and
        # no talk at all.  Talking round someone with time for it is what is checked here
        calm = [x for x in alive if not x.d.get("party") and not x.sleeping and not x.body.unconscious and ordinary(x)
                and x.body.thirst < 0.55 and x.body.hunger < 0.6 and x.body.energy > 0.45 and x.age >= 16]
        free = [x for x in calm if not s.npcs.wont_stop_for_player(x)]
        for x in calm or alive:
            x.body.thirst = min(x.body.thirst, 0.3) if not calm else x.body.thirst
        n = min(free or calm or alive, key=lambda x: math.dist(x.pos, p.pos))
        n.pos = [p.pos[0] + 2.0, p.pos[1], p.pos[2]]
        for text in ("Hello there", "Will you follow me?", "Please, come with me", "Please follow me, I need your help",
                     "Please follow me - just for a while"):
            s.npcs.player_talk(n, text, conn)
            for _ in range(4):
                s._tick(0.05)
            if n.d.get("party"):
                break
        for _ in range(60):
            s._tick(0.05)
        br = s.npcs.brains[n.id]
        if not (n.d.get("party") and br.current is not None and br.current.name == "follow"):
            print("     party=%s in_party=%s scores=%s log=%s" % (n.d.get("party"), n.id in p.party, br.last_scores[:4],
                                                              n.d.get("chat_log", [])[-4:]))
        check(bool(n.d.get("party")) and n.id in p.party and br.current is not None and br.current.name == "follow",
              "a stranger talked round really follows (%s: %s)" % (n.d["first"], br.current.name if br.current else None))
        ws.out.clear()
        n.pos = [p.pos[0] + 2.0, p.pos[1], p.pos[2]]
        s.npcs.on_message(conn, {"t": "npc_interact", "id": n.id})
        menus = [m for m in ws.out if m.get("t") == "npc_menu"]
        s._handle(conn, {"t": "npc_bye"})                   # (the window shut again: the world goes on)
        check(bool(menus) and len(menus[-1].get("log", [])) >= 4, "the chat history comes back when the window reopens")
        # --- warming up: shoved off the spot only out of its room (indoors) or well away from it (outdoors)
        warm_checks(s, alive)
        # --- minds survive a save
        m = n.mind
        m2 = Mind.from_json(m.to_json())
        check(len(m2.memories) == len(m.memories) and len(m2.places.places) == len(m.places.places)
              and abs(m2.company - m.company) < 1e-3 and len(m2.intents.items) == len(m.intents.items),
              "memories, places, intentions and the company meter survive a save")
        old = Mind.from_json({"memories": [{"t": 1, "kind": "talk", "text": "hi", "who": "x", "where": None, "v": 0.1, "imp": 0.2}]})
        check(len(old.recall()) == 1, "minds from older saves still load")
    finally:
        try:
            app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "SOME CHECKS FAILED", time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
