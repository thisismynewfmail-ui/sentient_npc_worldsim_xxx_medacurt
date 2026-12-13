"""Creative mode (F4) and the Hollow: the player is not there for them (docs/hollow.md "Creative mode").

In creative mode no alien - true form or Mask, any caste, any hive - perceives, hears, answers, blames, hides from, waits
for, avoids or fights the player; people still do.  Back in survival the Hollow notice the player again at once.

  1. survival control: a Sentinel that sees the player inside the walls fights and strikes;
  2. F4 in the middle of that fight: at once nobody holds the player (no lkp, aware, percept, gaze, foe, action...), and
     600 ticks four paces in front of the Sentinel bring no blow and no screech;
  3. the witness functions: the player is no watcher (watchers), looks at nobody (looked_at); survival: the opposite;
  4. hearing: a door noise of the player's inside the walls is heard by nobody (survival: heard);
  5. words: a true form and a Mask neither answer nor stop; their menu opens "unaware" - only the player's own tools
     (read thoughts, inspect, favourite, attack), no talk - and reading its thoughts still works; a word to one tells
     the player it doesn't notice them (survival control: the Mask answers and its full menu opens); a push and a
     compliment from an open menu reach nothing;
  6. a blow lands (damage is physical) but is not answered: no fight, no foe, no grudge, no fear of the player;
  7. the Cantor at its dais says nothing to a creative player (survival: it speaks);
  8. the Maw's feelers do not twitch; music leaves an alien cold; it witnesses no crime (survival controls for each);
  9. the hive's alarm: a captive freed and a hive block broken by the creative player alarm no unit;
 10. a capsule: an alien set down never knows who set it down; the Display Stand still takes one of the Hollow (held,
     its menu unaware keeps the stand's own controls, and Release from the field lets it down); held until it dawns on it,
     it blames nobody, and let down in a rage it neither answers nor turns on the player - no word, no fight or flight,
     no report; no captor, and no memory, feeling, harm or grudge from the field names them (survival control: another,
     held and let down the same way, does);
 11. people still see, hear and answer the creative player;
 12. F4 while a Sentinel runs to an alarm the player raised, or to their footsteps: it stops there, and nobody comes on
     to where the player was (survival control: it runs there);
 13. back in survival the Hollow go for the player again; creative set directly and creative after a reload hide the
     player as well;
 14. no errors anywhere.

    python tests/test_hollow_creative.py [seed]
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
    print(("ok   " if ok else "FAIL ") + what, flush=True)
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
        if len(self.sent) > 8000:
            del self.sent[:4000]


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
    from sentient.ai import perception as P
    from sentient.ai import situation as SIT
    from sentient.items import items as I
    from sentient.world import blocks as B
    data = tempfile.mkdtemp(prefix="hollow_creative_")
    t_start = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Unseen", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(not app.job.get("error"), "the world was made (%s)" % app.job.get("error"))

        def join():
            s_ = app.session
            s_.stop()
            ws_ = FakeWS()
            conn_ = app.connect(ws_)
            s_._handle(conn_, {"t": "join", "mature": True})
            return s_, ws_, conn_
        s, ws, conn = join()
        H, mgr, p = s.hollow, s.npcs, s.player
        p.body.immortal = True
        for i in range(800):
            s._tick(0.05)
            if H.rolled and H.hives and i > 40:
                break
        check(bool(H.hives), "the world has hives (%d)" % len(H.hives))
        from sentient.hollow import alien_actions as AA
        from sentient.hollow import alien_mind as AM
        from sentient.hollow import dev_maw as DMW
        hive = max(H.hives.values(), key=lambda h: len(h.get("units") or ()))
        a = hive["a"]
        g, gi = a["gate_out"], a["gate_in"]
        set_hour(s, 11.0)

        def stand_at(cell):
            c = nav.nearest_standable(s.world, int(cell[0]), int(cell[1]), int(cell[2]), 3) or cell
            return [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]
        ox, oz = g[0] - gi[0], g[2] - gi[2]
        ol = math.hypot(ox, oz) or 1.0
        outside = stand_at([g[0] + ox / ol * 6.0, g[1], g[2] + oz / ol * 6.0])
        p.pos = list(outside)
        load(s, hive["x"], hive["z"], 5)

        def ticks(k, fn=None, every=1):
            for i in range(k):
                s._tick(0.05)
                if fn is not None and i % every == 0 and fn(i):
                    return i
            return None

        def put_npc(n, pos):
            br = mgr.brains.get(n.id)
            if br is not None and br.current is not None:
                br.finish(mgr, interrupted=True)
            n.sleeping = False
            n.sitting = None
            n.pos = list(pos)
            n.vel = [0.0, 0.0, 0.0]
            n.fall_start = None

        def creative(on):
            s._handle(conn, {"t": "creative", "on": bool(on)})
        ticks(60)

        def aliens():
            return [o for o in mgr.active.values() if o.d.get("species") == "hollow" and o.alive]

        def unit_ids():
            return {o.id for o in aliens()} | set(hive.get("units") or ())

        def noticed(o):
            """Every way one of the Hollow can hold the player (a list of what it holds; empty: nothing)."""
            pid = p.id
            out = []
            if pid in (o.d.get("aware") or {}):
                out.append("aware")
            if pid in (o.d.get("lkp") or {}):
                out.append("lkp")
            if any(pc.get("id") == pid for pc in o.percepts or ()):
                out.append("percept")
            if any(len(hh) > 3 and hh[3] == pid for hh in o.heard or ()):
                out.append("heard")
            if mgr.known_pos(o, pid) is not None:
                out.append("known_pos")
            if o.look == ("ent", pid):
                out.append("look")
            br = mgr.brains.get(o.id)
            cur = br.current if br else None
            if cur is not None and (getattr(cur, "target", None) == pid or pid in (cur.kw or {}).values()):
                out.append("doing:" + cur.name)
            rt = getattr(o, "hv_rt", None) or {}
            if rt.get("foe") == pid:
                out.append("foe")
            if (rt.get("alarm") or {}).get("by") == pid:
                out.append("alarm")
            if o.combat == pid:
                out.append("combat")
            if mgr.engaged.get(o.id, 0) > s.clock.t:
                out.append("engaged")
            if getattr(o, "p_seen", 0.0) > 0.15 or any(w[0] == pid for w in getattr(o, "watched_by", None) or ()):
                out.append("feels watched")
            if o.id in p.party:
                out.append("party")
            return out

        def anyone_notices():
            return {o.id: k for o in aliens() for k in [noticed(o)] if k}

        def blows_at_player(i0):
            return [m for m in ws.sent[i0:] if m.get("t") == "combat" and m.get("t2") == p.id and m.get("a") in unit_ids()]

        def screeches(i0):
            return [m for m in ws.sent[i0:] if m.get("t") == "fx" and m.get("kind") == "hollow_screech"]

        def alien_words(i0, nid=None):
            return [m.get("text") for m in ws.sent[i0:] if m.get("t") in ("say", "npc_reply") and m.get("id") in unit_ids()
                    and (nid is None or m.get("id") == nid)]

        def fighting_player(i):
            for o in aliens():
                br = mgr.brains.get(o.id)
                cur = br.current if br else None
                if cur is not None and cur.name == "hollow_fight" and getattr(cur, "target", None) == p.id:
                    return True
            return False

        # ================================================================ 1. survival control: a Sentinel fights
        sent = None
        for k in H.units_of(hive, "sentinel"):
            u = mgr.active.get(k)
            if u is not None and H.inside(hive, u.pos) and u.pos[1] > hive["y"]:
                sent = u
                break
        check(sent is not None, "a Sentinel on the surface")
        if sent is None:
            return 1
        fx_, fz_ = -math.sin(sent.yaw), -math.cos(sent.yaw)
        sent_home = list(sent.pos)
        before_sent = stand_at([sent.pos[0] + fx_ * 4.0, sent.pos[1], sent.pos[2] + fz_ * 4.0])
        p.pos = list(before_sent)
        i0 = len(ws.sent)
        hit = ticks(1200, lambda i: fighting_player(i) and bool(blows_at_player(i0)), 2)
        check(hit is not None, "survival: a Sentinel fights the player inside the walls and strikes (tick %s, %d screech)"
              % (hit, len(screeches(i0))))

        # ================================================================ 2. F4 in the middle of the fight
        creative(True)
        check(p.gamemode == "creative", "F4: creative mode")
        held = anyone_notices()
        check(not held, "at once nobody holds the player (%s)" % held)
        i1 = len(ws.sent)
        ticks(60)
        held = anyone_notices()
        check(not held, "60 ticks on, still nobody (%s)" % held)
        ticks(600)
        check(not blows_at_player(i1), "600 ticks four paces in front of a Sentinel: no blow (%d)" % len(blows_at_player(i1)))
        check(not screeches(i1), "and no screech (%d)" % len(screeches(i1)))
        held = anyone_notices()
        check(not held, "and nobody holds the player (%s)" % held)

        # ================================================================ 3. the witness functions
        u2 = sent                                       # (back where it stood on the surface, in the light)
        put_npc(u2, sent_home)
        mgr.brains[u2.id].switch(A.Idle(dur=60.0), mgr)
        eye2 = (u2.pos[0], u2.pos[1] + 1.6, u2.pos[2])
        spot3 = None
        for ang in range(0, 360, 15):                   # three paces off, with a clear sightline to it
            c = stand_at([u2.pos[0] + 3.0 * math.cos(math.radians(ang)), u2.pos[1], u2.pos[2] + 3.0 * math.sin(math.radians(ang))])
            if abs(c[1] - u2.pos[1]) < 1.5 and P.raycast_visibility(s.world, (c[0], c[1] + 1.6, c[2]), eye2) > 0.5:
                spot3 = c
                break
        p.pos = list(spot3 or [u2.pos[0] + 3.0, u2.pos[1], u2.pos[2]])
        p.yaw = math.atan2(-(u2.pos[0] - p.pos[0]), -(u2.pos[2] - p.pos[2]))
        p.pitch = 0.0

        class _PlayerAlone:
            """The manager with nobody else about: looked_at answers for the player's own eyes only (it names the
            first onlooker, and a person in view of it would come first)."""
            active = {}

            def __getattr__(self, k):
                return getattr(mgr, k)
        res = {}
        for mode in ("creative", "survival"):
            p.gamemode = mode
            w_ = [o.id for o in AA.watchers(mgr, u2.pos, exclude=(u2.id,), r=15.0, hollow=True)]
            l_ = AA.looked_at(mgr, u2, r=22.0)
            res[mode] = (p.id in w_, l_ is p, AA.looked_at(_PlayerAlone(), u2, r=22.0) is p)
        p.gamemode = "creative"
        check(res["creative"] == (False, False, False), "creative: the player is no watcher and looks at nobody (%s)" % (res["creative"],))
        check(res["survival"][0] and res["survival"][2], "survival control: the player watches and is looked at (%s)" % (res["survival"],))

        # ================================================================ 4. hearing
        heard = {}
        for mode in ("creative", "survival"):
            p.gamemode = mode
            put_npc(sent, stand_at(gi))
            mgr.brains[sent.id].switch(A.Idle(dur=60.0), mgr)
            p.pos = list(outside)
            dx, dz = hive["x"] - gi[0], hive["z"] - gi[2]
            dl = math.hypot(dx, dz) or 1.0
            pt = stand_at([gi[0] + dx / dl * 6.0, gi[1], gi[2] + dz / dl * 6.0])
            k_ = 0
            for i in range(60):
                if i % 10 == 0:
                    mgr.hear_noise(pt, 0.9, "door", p.id)
                s._tick(0.05)
                k_ += sum(1 for o in aliens() for hh in o.heard or () if len(hh) > 3 and hh[3] == p.id)
            heard[mode] = k_
        p.gamemode = "creative"
        check(heard["creative"] == 0, "creative: no alien hears a noise of the player's (%d)" % heard["creative"])
        check(heard["survival"] > 0, "survival control: they do (%d)" % heard["survival"])

        # ================================================================ 5. words (the menu opens "unaware": the player's tools)
        UNAWARE = {"thoughts", "inventory", "favorite", "attack"}

        def menus_of(i0, nid):
            return [m for m in ws.sent[i0:] if m.get("t") == "npc_menu" and m.get("id") == nid]

        def not_noticed(i0):
            return [m for m in ws.sent[i0:] if m.get("t") == "notify" and "doesn't notice you" in str(m.get("text"))]

        def unaware_menu(mn):
            """One npc_menu, unaware, offering only the player's own tools (and reading thoughts among them)."""
            return len(mn) == 1 and mn[0].get("unaware") is True and "thoughts" in (mn[0].get("menu") or ()) \
                and set(mn[0].get("menu") or ()) <= UNAWARE and not mn[0].get("labels")
        tf = next((o for o in aliens() if (o.d.get("hollow") or {}).get("form") != "mask" and o is not sent), None)
        if tf is not None:
            put_npc(tf, stand_at([outside[0] + 1.2, outside[1], outside[2]]))
            mgr.brains[tf.id].switch(A.Idle(dur=60.0), mgr)
            p.pos = list(outside)
            ticks(5)
            i2 = len(ws.sent)
            s._handle(conn, {"t": "npc_interact", "id": tf.id})
            mn = menus_of(i2, tf.id)
            check(unaware_menu(mn), "creative: a true form's menu opens unaware - only the player's own tools, no talk (%s)"
                  % [(m.get("menu"), m.get("unaware")) for m in mn])
            i2t = len(ws.sent)
            s._handle(conn, {"t": "npc_talk", "id": tf.id, "text": "Hello?"})
            s._handle(conn, {"t": "chat", "text": "hello there"})
            ticks(5)
            check(not alien_words(i2) and mgr.engaged.get(tf.id, 0) <= s.clock.t,
                  "creative: a true form neither greets, nor answers, nor stops (%s)" % alien_words(i2)[:2])
            check(bool(not_noticed(i2t)) and not [m for m in ws.sent[i2t:] if m.get("t") == "npc_reply" and m.get("id") == tf.id],
                  "a word to it: the player is told it doesn't notice them, and no reply comes")
            i2h = len(ws.sent)
            s._handle(conn, {"t": "npc_action", "id": tf.id, "a": "thoughts"})
            check(any(m.get("t") == "npc_thoughts" and m.get("id") == tf.id for m in ws.sent[i2h:]) and not alien_words(i2h)
                  and mgr.engaged.get(tf.id, 0) <= s.clock.t, "reading its thoughts still works (and it does not stop for it)")
        mask = next((o for o in aliens() if (o.d.get("hollow") or {}).get("caste") == "mask"), None)
        if mask is None:
            for mid in H.units_of(hive, "mask"):
                mask = H.activate(mid, list(outside)) or mgr.active.get(mid)
                if mask is not None:
                    break
        if mask is not None:
            mask.d["hollow"]["form"] = "mask"
            mask.d["hollow"].setdefault("mask", {})["integrity"] = 0.9
            out = {}
            for mode in ("survival", "creative"):
                creative(mode == "creative")
                put_npc(mask, stand_at([outside[0] + 1.5, outside[1], outside[2]]))
                mgr.brains[mask.id].switch(A.Idle(dur=60.0), mgr)
                p.pos = list(outside)
                ticks(10)
                i3 = len(ws.sent)
                s._handle(conn, {"t": "npc_interact", "id": mask.id})
                mn = menus_of(i3, mask.id)
                i3t = len(ws.sent)
                s._handle(conn, {"t": "npc_talk", "id": mask.id, "text": "What's your name?"})
                ticks(3)
                out[mode] = (alien_words(i3, mask.id), mn, mgr.engaged.get(mask.id, 0) > s.clock.t, bool(not_noticed(i3t)))
                mgr.engaged.pop(mask.id, None)
            sw, smn = out["survival"][0], out["survival"][1]
            check(bool(sw) and len(smn) == 1 and "talk" in (smn[0].get("menu") or ()) and not smn[0].get("unaware"),
                  "survival control: the Mask answers and its full menu opens (%s; %s)" % (sw[:1], [m.get("menu") for m in smn]))
            cw, cmn, ceng, cnote = out["creative"]
            check(not cw and unaware_menu(cmn) and not ceng and cnote,
                  "creative: the Mask says nothing, does not stop, its menu opens unaware and a word gets 'doesn't notice you' "
                  "(%s; %s; engaged %s)" % (cw[:1], [(m.get("menu"), m.get("unaware")) for m in cmn], ceng))
            like0 = (mask.mind.rel.get(p.id) or {}).get("like", 0.0)
            ang0 = mask.mind.emotions.get("anger", 0.0)
            i4 = len(ws.sent)
            s._handle(conn, {"t": "npc_action", "id": mask.id, "a": "push"})
            s._handle(conn, {"t": "npc_action", "id": mask.id, "a": "compliment"})
            ticks(3)
            check((mask.mind.rel.get(p.id) or {}).get("like", 0.0) == like0 and mask.mind.emotions.get("anger", 0.0) <= ang0 + 1e-9
                  and not alien_words(i4, mask.id), "creative: a push and a compliment from an open menu reach nothing")

        # ================================================================ 6. a blow
        if tf is not None:
            p.pos = [tf.pos[0] + 1.1, tf.pos[1], tf.pos[2]]
            hp0 = sum(q["hp"] for q in tf.body.parts.values())
            for i in range(20):
                mgr.attack(p, tf.id)
                if sum(q["hp"] for q in tf.body.parts.values()) < hp0 - 1e-6:
                    break
            check(sum(q["hp"] for q in tf.body.parts.values()) < hp0 - 1e-6, "creative: the blow lands (damage is physical)")
            i5 = len(ws.sent)
            fb = ticks(200, fighting_player, 2)
            fear = [x for x in (tf.mind.sources.get("fear") or []) if x.get("src") == p.id]
            check(fb is None and tf.combat != p.id and AA.rt_of(tf).get("foe") != p.id and not fear and not blows_at_player(i5),
                  "and it is not answered: no fight, no foe, no fear of the player (combat %s, foe %s)" % (tf.combat, AA.rt_of(tf).get("foe")))
            check(mgr.known_pos(tf, p.id) is None, "it does not know where the player is, at arm's length")

        # ================================================================ 7. the Cantor's dais
        can = mgr.active.get(hive.get("cantor")) if hive.get("cantor") else None
        devs = H.devices.devices_of(hive, "nexus")
        spot = (devs[0].get("stand") if devs else None) or a.get("nexus")
        if can is not None and spot:
            said = {}
            for mode in ("survival", "creative"):
                p.gamemode = mode
                best = None
                # (survival: up to three tries - seeing an intruder in its hive, its own mind may take it off the dais
                # for a screech or a fight before it speaks)
                for attempt in range(3 if mode == "survival" else 1):
                    put_npc(can, stand_at(spot))
                    ticks(1)
                    best = None
                    for ang in range(0, 360, 15):
                        c = stand_at([can.pos[0] + 4 * math.cos(math.radians(ang)), can.pos[1], can.pos[2] + 4 * math.sin(math.radians(ang))])
                        if abs(c[1] - can.pos[1]) < 1.5 and P.raycast_visibility(s.world, (can.pos[0], can.pos[1] + 1.6, can.pos[2]),
                                                                                   (c[0], c[1] + 1.6, c[2])) > 0.5:
                            best = c
                            break
                    if best is None:
                        break
                    p.pos = list(best)
                    can.yaw = math.atan2(-(best[0] - can.pos[0]), -(best[2] - can.pos[2]))
                    can.look = None
                    mgr.brains[can.id].switch(AA.HollowPost(spot=list(spot), post="dais", dur=300.0), mgr)
                    i6 = len(ws.sent)
                    ticks(100)
                    said[mode] = alien_words(i6, can.id)
                    if said[mode]:
                        break
                if best is None:
                    break
            if len(said) == 2:
                check(bool(said["survival"]), "survival control: the Cantor speaks for the hive before the player (%s)" % said["survival"][:1])
                check(not said["creative"], "creative: the Cantor says nothing before the player (%s)" % said["creative"][:1])
            else:
                print("     (no clear place before the dais: not tried)")
            p.gamemode = "creative"

        # ================================================================ 8. the Maw, music, a witnessed theft
        maw = next(iter(H.devices.devices_of(hive, "maw")), None)
        if maw is not None:
            tw, busy = {}, {}
            for mode in ("survival", "creative"):
                p.gamemode = mode
                DMW._twitch.clear()
                p.pos = [maw["a"][0] + 0.5, maw["a"][1] + 0.01, maw["a"][2] + 0.5]
                i7 = len(ws.sent)
                busy[mode] = False
                for _ in range(60):
                    s._tick(0.05)
                    busy[mode] = busy[mode] or bool((maw.get("st") or {}).get("busy"))     # (taking someone in: no twitch)
                tw[mode] = sum(1 for m in ws.sent[i7:] if m.get("t") == "fx" and m.get("kind") == "hollow_maw" and m.get("twitch"))
            if not busy["survival"]:
                check(tw["survival"] >= 1, "survival control: the Maw's feelers twitch after the player (%d)" % tw["survival"])
            check(tw["creative"] == 0, "creative: the Maw's feelers do not twitch at the player (survival: %d)" % tw["survival"])
            p.gamemode = "creative"
        if tf is not None:
            res = {}
            for mode in ("creative", "survival"):
                p.gamemode = mode
                put_npc(tf, stand_at([outside[0] + 3.0, outside[1], outside[2]]))
                mgr.brains[tf.id].switch(A.Idle(dur=60.0), mgr)
                p.pos = list(outside)
                tf.yaw = math.atan2(-(p.pos[0] - tf.pos[0]), -(p.pos[2] - tf.pos[2]))
                like0 = (tf.mind.rel.get(p.id) or {}).get("like", 0.0)
                p.inv.slots[p.hotbar] = I.make("lute", 1)
                s._handle(conn, {"t": "use"})
                like1 = (tf.mind.rel.get(p.id) or {}).get("like", 0.0)
                t_w = s.clock.t
                mgr.witness(list(p.pos), "theft", p.id, None)
                saw = [m for m in tf.mind.memories if m.get("kind") == "witness" and m.get("who") == p.id
                       and max(float(m.get("t", 0)), float(m.get("rt", 0) or 0)) >= t_w - 1e-6]
                res[mode] = (like1 != like0, bool(saw))
                s._tick(0.05)
            p.gamemode = "creative"
            check(res["creative"] == (False, False), "creative: music leaves it cold, and it witnesses no theft (%s)" % (res["creative"],))
            check(res["survival"] == (True, True), "survival control: music warms it, and it saw the theft (%s)" % (res["survival"],))

        # ================================================================ 9. the hive's alarm
        dev = next((d for d in H.devices.devices_of(hive, "frame") if any(d["occ"]) and mgr.active.get(next(x for x in d["occ"] if x))), None)
        if dev is not None:
            slot = next(i for i, o in enumerate(dev["occ"]) if o)
            fr = mgr.active.get(dev["occ"][slot])
            p.pos = stand_at([dev["stand"][0] + 2, dev["stand"][1], dev["stand"][2]])
            ticks(5)
            was = {o.id: (AA.rt_of(o).get("alarm") or {}).get("t") for o in aliens()}
            H.devices.free_slot_by(hive, dev, slot, p.id)
            got = [o.id for o in aliens() if AA.rt_of(o).get("alarm") and (AA.rt_of(o).get("alarm") or {}).get("t") != was.get(o.id)]
            check(not fr.d.get("ahold") and not got, "creative: a captive freed by the player alarms no unit (%s)" % got[:4])
        wall = None
        for r in range(4, 40):
            for ang in range(0, 360, 10):
                x = int(hive["x"] + r * math.cos(math.radians(ang)))
                z = int(hive["z"] + r * math.sin(math.radians(ang)))
                for y in range(int(hive["y"]) - 2, int(hive["y"]) + 8):
                    bid = s.world.get(x, y, z)
                    if bid and B.BLOCKS[bid]["name"] in ("hollow_carapace", "hollow_bone"):
                        wall = (x, y, z)
                        break
                if wall:
                    break
            if wall:
                break
        if wall is not None:
            al0 = float(hive.get("alarm", 0.0))
            was = {o.id: (AA.rt_of(o).get("alarm") or {}).get("t") for o in aliens()}
            s.break_block(wall[0], wall[1], wall[2], cause=("player", p.id))
            got = [o.id for o in aliens() if AA.rt_of(o).get("alarm") and (AA.rt_of(o).get("alarm") or {}).get("t") != was.get(o.id)]
            check(not got and float(hive.get("alarm", 0.0)) <= al0 + 1e-9,
                  "creative: a hive block broken by the player raises no alarm (%s; %.3f -> %.3f)" % (got[:3], al0, hive.get("alarm", 0.0)))

        # ================================================================ 10. capsules, and the Display Stand (it still takes one)
        def doing(o):
            br = mgr.brains.get(o.id)
            return br.current if br else None

        def aimed(cur):
            """An action at the player (a fight, a flight from them, anything with their id in it)."""
            return cur is not None and (getattr(cur, "target", None) == p.id or getattr(cur, "threat", None) == p.id
                                        or p.id in (cur.kw or {}).values())

        def reports(o):
            """Its intentions to report the player for a kidnapping (not the theft it saw in survival, section 8)."""
            return [it for it in o.mind.intents.items if it.get("kind") == "report" and it.get("target") == p.id
                    and (it.get("data") or {}).get("crime") == "kidnapping"]

        def blamed(o, t0=-1e9, kind="captive"):
            """Its memories naming the player (made since t0; of a kind, or any)."""
            return [m.get("text") for m in o.mind.memories if (kind is None or m.get("kind") == kind) and m.get("who") == p.id
                    and float(m.get("t", 0)) >= t0 - 1e-6]

        def felt_from(o, t0):
            """Feelings it put down to the player since t0."""
            return ["%s: %s" % (k, x.get("why")) for k, lst in o.mind.sources.items() for x in lst
                    if x.get("src") == p.id and float(x.get("t", 0) or 0) >= t0 - 1e-6]

        def harmed(o):
            """Harm it puts down to the player (ai/trauma.py)."""
            return [e for e in ((o.d.get("trauma") or {}).get("ev") or ()) if e.get("by") == p.id]

        def rel_with(o):
            r = o.mind.rel.get(p.id) or {}
            return tuple(r.get(k) for k in ("like", "trust", "fear"))

        def temper(o):
            """A temper that, let down from the field, turns on whoever held it (display_mind.on_release: a rage)."""
            o.mind.emotions["anger"], o.mind.emotions["fear"] = 1.0, 0.0
            o.tags["aggressive"], o.tags["anxious"] = 1.0, 0.0
            o.stats["courage"] = 0.95
        cap_t = next((o for o in aliens() if o is not sent and o is not tf and o is not mask and o is not can), None)
        if cap_t is not None:
            p.pos = [cap_t.pos[0] + 2.0, cap_t.pos[1], cap_t.pos[2]]
            s._handle(conn, {"t": "capsule", "op": "capture", "id": cap_t.id})
            check(cap_t.id not in mgr.active, "J catches one of the Hollow")
            p.pos = list(outside)
            ticks(2)
            cell = nav.nearest_standable(s.world, int(outside[0]) + 2, int(outside[1]), int(outside[2]), 2)
            s._handle(conn, {"t": "capsule", "op": "release", "x": cell[0], "y": cell[1], "z": cell[2], "id": cap_t.id})
            o2 = mgr.active.get(cap_t.id)
            mem = [m for m in (o2.mind.memories if o2 else ()) if "capsule" in (m.get("tags") or ())]
            check(o2 is not None and (o2.d.get("placed") or {}).get("by") is None and all(m.get("who") is None for m in mem),
                  "set down, it never knows who set it down (placed %s)" % ((o2.d.get("placed") if o2 else None),))
        if tf is not None:
            cell = nav.nearest_standable(s.world, int(outside[0]) - 4, int(outside[1]), int(outside[2]), 3)
            p.inv.add(I.make("b:display_stand", 1))
            sl = next(i for i, it in enumerate(p.inv.slots) if it and it.get("k") == "b:display_stand")
            p.inv.slots[8], p.inv.slots[sl] = p.inv.slots[sl], p.inv.slots[8]
            p.hotbar = 8
            p.pos = [cell[0] + 3.5, cell[1], cell[2] + 0.5]
            s._handle(conn, {"t": "place", "x": cell[0], "y": cell[1], "z": cell[2], "face": 1, "hit": [cell[0] + 0.5, cell[1], cell[2] + 0.5],
                             "pos": list(p.pos)})
            ticks(1)
            if s.world.get(*cell) == B.DISPLAY_STAND:
                p.pos = [tf.pos[0] + 2.0, tf.pos[1], tf.pos[2]]
                s._handle(conn, {"t": "capsule", "op": "capture", "id": tf.id})
                p.pos = [cell[0] + 2.5, cell[1], cell[2] + 0.5]
                i8 = len(ws.sent)
                t_in = mgr.now()
                s._handle(conn, {"t": "capsule", "op": "display", "x": cell[0], "y": cell[1], "z": cell[2], "id": tf.id})
                held = mgr.active.get(tf.id)
                check(held is not None and bool(held.d.get("display")) and not any(c["id"] == tf.id for c in p.capsules),
                      "the Display Stand still takes one of the Hollow from a capsule (%s)"
                      % [m.get("text") for m in ws.sent[i8:] if m.get("t") == "notify"][:2])
                if held is not None and held.d.get("display"):
                    ticks(10)
                    i8m = len(ws.sent)
                    s._handle(conn, {"t": "npc_interact", "id": held.id})
                    mn = menus_of(i8m, held.id)
                    mm = (mn[-1].get("menu") or []) if mn else []
                    check(len(mn) == 1 and mn[0].get("unaware") is True and {"release", "field", "thoughts"} <= set(mm)
                          and set(mm) <= UNAWARE | {"release", "field"} and not alien_words(i8m, held.id),
                          "held, its menu opens unaware and keeps the stand's own controls (%s)" % (mm,))
                    # held until it dawns on it (the belief past where a captor is named, ai/situation.py): it blames nobody
                    rel0 = rel_with(held)
                    SIT.record(held)["b"] = 0.4
                    ticks(40)
                    bl = blamed(held, t_in, None)
                    check((held.d.get("captive") or {}).get("by") != p.id and not bl and rel_with(held) == rel0,
                          "held until it dawns on it, it blames nobody: no captor, no memory naming the player, no grudge "
                          "(captor %s; %s)" % ((held.d.get("captive") or {}).get("by"), bl[:1]))
                    temper(held)
                    i8r = len(ws.sent)
                    s._handle(conn, {"t": "npc_action", "id": held.id, "a": "release"})
                    cur8 = doing(held)
                    ticks(2)
                    check(not held.d.get("display") and held.id in mgr.active, "Release from the field lets it down")
                    check(not alien_words(i8r, held.id) and not aimed(cur8) and not reports(held)
                          and (held.d.get("display_off") or {}).get("by") is None and (held.d.get("placed") or {}).get("by") is None,
                          "let down in a rage, it neither answers nor turns on the player: no word, no fight or flight, no report, "
                          "let down by nobody (%s; %s; reports %d; %s/%s)" % (alien_words(i8r, held.id)[:2], cur8 and cur8.name,
                                                                          len(reports(held)), (held.d.get("display_off") or {}).get("by"),
                                                                          (held.d.get("placed") or {}).get("by")))
                    ticks(100)
                    bl, ff, hm = blamed(held, t_in, None), felt_from(held, t_in), harmed(held)
                    check(not noticed(held) and (held.d.get("captive") or {}).get("by") != p.id and not bl and not ff and not hm
                          and rel_with(held) == rel0,
                          "and 100 ticks on it holds nothing about the player: no captor, and no memory, feeling, harm or grudge "
                          "from the field names them (%s; captor %s; %s; %s; harm %d)"
                          % (noticed(held), (held.d.get("captive") or {}).get("by"), bl[:1], ff[:2], len(hm)))
                    # survival control: another of them, held and let down the same way in survival, blames and turns on them
                    sv = next((o for o in aliens() if o not in (sent, tf, mask, can, cap_t) and not o.d.get("display")
                               and (o.d.get("hollow") or {}).get("form") != "mask" and AA.caste_of(o) != "cantor"), None)
                    if sv is not None:
                        p.pos = [sv.pos[0] + 2.0, sv.pos[1], sv.pos[2]]
                        s._handle(conn, {"t": "capsule", "op": "capture", "id": sv.id})
                        p.pos = [cell[0] + 2.5, cell[1], cell[2] + 0.5]
                        s._handle(conn, {"t": "capsule", "op": "display", "x": cell[0], "y": cell[1], "z": cell[2], "id": sv.id})
                        hs = mgr.active.get(sv.id)
                        if hs is not None and hs.d.get("display"):
                            creative(False)
                            ticks(10)
                            SIT.record(hs)["b"] = 0.4
                            ticks(40)
                            cb, bl = (hs.d.get("captive") or {}).get("by"), blamed(hs)
                            temper(hs)
                            i8s = len(ws.sent)
                            s._handle(conn, {"t": "npc_action", "id": hs.id, "a": "release"})
                            cur8s = doing(hs)
                            ticks(2)
                            check(cb == p.id and bool(bl) and bool(alien_words(i8s, hs.id)) and aimed(cur8s) and bool(reports(hs))
                                  and (hs.d.get("display_off") or {}).get("by") == p.id and bool(harmed(hs)),
                                  "survival control: held, it knows its captor; let down in a rage, it turns on the player "
                                  "(captor %s; %s; %s; %s; reports %d; harm %d)" % (cb, bl[:1], alien_words(i8s, hs.id)[:2],
                                                                                    cur8s and cur8s.name, len(reports(hs)), len(harmed(hs))))
                            creative(True)
                            ticks(2)
                        else:
                            print("     (the stand did not take a second one: no survival control)")
            else:
                print("     (no room for a stand here: not tried)")

        # ================================================================ 11. people still see the creative player
        human = next((o for o in mgr.active.values() if not o.d.get("species") and not o.d.get("taken") and not o.d.get("ahold")
                      and o.alive and not o.body.unconscious), None)
        if human is None:
            T = min(s.towns, key=lambda t: math.hypot(t["x"] - hive["x"], t["z"] - hive["z"]))
            load(s, T["x"], T["z"], 2)
            for nid in mgr.by_town.get(T["id"], ()):
                sm = mgr.index.get(nid) or {}
                if sm.get("alive") and not sm.get("ax") and sm.get("state") != "capsule":
                    human = mgr.activate(nid)
                    if human is not None:
                        break
        check(human is not None, "a person in the world")
        if human is not None:
            p.pos = list(outside)
            put_npc(human, stand_at([outside[0] + 3.0, outside[1], outside[2]]))
            mgr.brains[human.id].switch(A.Idle(dur=60.0), mgr)
            human.yaw = math.atan2(-(p.pos[0] - human.pos[0]), -(p.pos[2] - human.pos[2]))
            saw = ticks(40, lambda i: any(pc.get("player") for pc in human.percepts or ()))
            aw = (human.d.get("aware") or {}).get(p.id, 0.0)
            i9 = len(ws.sent)
            s._handle(conn, {"t": "npc_talk", "id": human.id, "text": "Hello there!"})
            ticks(3)
            said = [m.get("text") for m in ws.sent[i9:] if m.get("t") == "npc_reply" and m.get("id") == human.id]
            check(saw is not None and aw > 0.5 and bool(said),
                  "a person still sees the creative player (aware %.2f) and answers them (%s)" % (aw, said[:1]))
            mgr.engaged.pop(human.id, None)

        # ================================================================ 12. F4 while an alarm of theirs is being answered
        dx2, dz2 = hive["x"] - gi[0], hive["z"] - gi[2]
        dl2 = math.hypot(dx2, dz2) or 1.0
        spot = stand_at([gi[0] + dx2 / dl2 * 8.0, gi[1], gi[2] + dz2 / dl2 * 8.0])    # inside the walls, out of the player's way

        def converging(o):
            """Running to the spot (or looking about there): the player's alarm or footsteps answered (not someone else's
            noise there, which names them)."""
            cur = doing(o)
            return cur is not None and cur.name == "hollow_converge" and (cur.kw or {}).get("by") in (None, p.id) \
                and AA.hd((cur.kw or {}).get("pos") or (1e9, 0.0, 1e9), spot) < 3.0
        for why in ("an alarm the player raised", "the player's footsteps"):
            creative(False)
            got = None
            for attempt in range(3):
                put_npc(sent, stand_at(gi))
                mgr.brains[sent.id].switch(A.Idle(dur=1.0), mgr)
                p.pos = list(outside)
                for i in range(200):
                    if why.startswith("an alarm") and i == 0:
                        AM.on_alarm(H, hive, "noise", None, p.id, pos=list(spot))
                    elif why.startswith("the player's"):
                        mgr.noises[:] = [nz for nz in mgr.noises if nz.src == p.id]     # (the halls otherwise quiet: a fight or
                        if i % 10 == 0:                                                  # a cry elsewhere would be answered first)
                            mgr.hear_noise(spot, 0.9, "door", p.id)
                    s._tick(0.05)
                    if converging(sent):
                        got = i
                        break
                if got is not None:
                    break
            check(got is not None, "survival control: a Sentinel runs to %s (tick %s)" % (why, got))
            if got is None:
                continue
            creative(True)
            now_ = [o.id for o in aliens() if converging(o)]
            later = ticks(100, lambda i: any(converging(o) for o in aliens()))
            check(not now_ and later is None and not noticed(sent),
                  "creative: F4 stops it there - nobody comes on to where the player was (%s; tick %s; %s)" % (now_, later, noticed(sent)))

        # ================================================================ 13. back to survival; creative set directly; a reload
        creative(False)
        check(p.gamemode == "survival", "F4 again: survival")
        put_npc(sent, sent_home)
        p.pos = list(before_sent)
        ok = ticks(1200, fighting_player, 2)
        check(ok is not None, "back in survival the Hollow go for the player again (tick %s)" % ok)
        p.gamemode = "creative"                         # (as tests/test_signs.py does: no message, no toggle)
        ticks(20)
        held = anyone_notices()
        check(not held, "creative set directly: nobody holds the player 20 ticks on (%s)" % held)
        hid = hive["id"]
        app.unload()
        app.load_world("Unseen")
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, ws, conn = join()
        H, mgr, p = s.hollow, s.npcs, s.player
        hive = H.hives[hid]
        check(p.gamemode == "creative", "a reload keeps creative mode")
        p.pos = list(before_sent)
        load(s, hive["x"], hive["z"], 5)
        i10 = len(ws.sent)
        ticks(300)
        held = anyone_notices()
        check(not blows_at_player(i10) and not held, "after the reload: no blow (%d), nobody holds the player (%s)"
              % (len(blows_at_player(i10)), held))

        # ================================================================ 14. errors
        act_err = [(o.id, o.debug.get("action_error")) for o in mgr.active.values() if o.d.get("species") and o.debug.get("action_error")]
        check(not act_err, "no action of theirs broke (%s)" % act_err[:3])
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
    print("%d check(s) failed" % len(FAILS) if FAILS else "all checks passed", "(%.0f s)" % (time.time() - t_start))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
