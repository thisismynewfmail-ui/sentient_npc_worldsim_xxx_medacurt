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
  9. the hive's alarm: a captive freed and a hive block broken by the creative player alarm no unit; the I-ALARM pair
     (CONTROLS 7.1, integration F-5/F-6): a sabotage and a free through a device's own panel - in survival recorded,
     the alarm raised (0.35 for the free), the minds told, the noise heard; in creative mode the same acts work and
     raise no level, tell no mind, leave no record and make no noise;
 10. a capsule: an alien set down never knows who set it down; the Display Stand still takes one of the Hollow (held,
     its menu unaware keeps the stand's own controls, and Release from the field lets it down); held until it dawns on it,
     it blames nobody, and let down in a rage it neither answers nor turns on the player - no word, no fight or flight,
     no report; no captor, and no memory, feeling, harm or grudge from the field names them (survival control: another,
     held and let down the same way, does); let go while out of the world (the stand's Release with it away:
     display.release_record) and set down by the field's error path (display._set_down_plain), it is set down by nobody
     and no memory or harm names the player (survival controls: they do);
 11. people still see, hear and answer the creative player;
 12. F4 while a Sentinel runs to an alarm the player raised, or to their footsteps: it stops there, and nobody comes on
     to where the player was (survival control: it runs there);
 13. a door the player opens: no alien hears it or glances at it - neither the player's own noise nor the louder one a
     door makes for everyone (survival control: it hears it and glances there);
 14. the party: one of the Hollow that joined it in survival (as a conversation's "follow" does) follows the player and
     catches up when left far behind; at F4 it stays in the party but follows nobody - no Follow, no catch-up, no
     answer to the party window's Wait or Follow, and fast travel leaves it where it is - and back in survival it
     follows the player again and catches up; a collar on it (in the party) stays on through F4, the chain in the
     player's hand, and it knows no holder until survival; the player's own doings with that chain while unseen - a
     yank, a hook in the ground and off it again, the chain let go of and taken up, a fast-travel arrival on it, the
     collar taken off - are nobody's to it: no word, feeling, grudge, memory, report, flight or fight names the player
     (survival controls: they do);
 15. back in survival the Hollow go for the player again; creative set directly and creative after a reload hide the
     player as well;
 16. no errors anywhere.

Every section sets up what it needs if the world does not offer it (a Sentinel brought to the gate, one of the hive's
people brought into the world, a wider search for a place to set someone down or put a stand), so every check runs on
any seed.

    python tests/test_hollow_creative.py [seed]
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

ROOT = '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp21b'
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
    from sentient.life.npc import NPC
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

        def cell_near(pos, avoid=()):
            """A cell to stand in (to set someone down or a stand on) near pos: the nearest, searched wider and further
            round if need be - the ground by a gate can be steep.  None only if there is none at all."""
            for r in (2, 3, 5):
                for dx, dz in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (3, 3), (-3, 3), (3, -3), (-3, -3), (5, 0), (-5, 0),
                               (0, 5), (0, -5)):
                    c = nav.nearest_standable(s.world, int(math.floor(pos[0])) + dx, int(math.floor(pos[1])), int(math.floor(pos[2])) + dz, r)
                    if c is not None and tuple(c) not in avoid:
                        return list(c)
            return None
        load(s, hive["x"], hive["z"], 5)                # (first: the ground by the gate is looked at below)
        ox, oz = g[0] - gi[0], g[2] - gi[2]
        ol = math.hypot(ox, oz) or 1.0
        outside = None
        for k_ in (6.0, 5.0, 7.0, 4.0, 8.0):            # six paces out of the gate - or as near that as there is ground
            c_ = nav.nearest_standable(s.world, int(g[0] + ox / ol * k_), int(g[1]), int(g[2] + oz / ol * k_), 3)
            if c_ is not None:
                outside = [c_[0] + 0.5, c_[1] + 0.01, c_[2] + 0.5]
                break
        if outside is None:
            outside = stand_at([g[0] + ox / ol * 6.0, g[1], g[2] + oz / ol * 6.0])
        p.pos = list(outside)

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

        def alien_for(caste=None, true_form=False, exclude=(), at=None):
            """One of the hive's people in the world to try something with - of a caste (else no Cantor), in its true form
            if asked, awake, free and none of exclude.  If none is about, one is brought into the world (at `at`, else
            outside the gate) - so a section never goes without; failing that (and for no caste), one of another hive."""
            ex = {getattr(o, "id", o) for o in exclude if o is not None}

            def fit(o):
                hh = o.d.get("hollow") or {}
                if not o.alive or o.id in ex or o.d.get("display") or o.d.get("party") or o.d.get("collar") or o.body.unconscious:
                    return False
                if caste is not None:
                    return hh.get("caste") == caste
                return hh.get("caste") != "cantor" and (not true_form or hh.get("form") != "mask")
            mine = set(hive.get("units") or ())
            for o in aliens():
                if o.id in mine and fit(o):
                    return o
            for uid in H.units_of(hive, caste):
                if uid in ex or uid in mgr.active:
                    continue
                o = H.activate(uid, list(at or outside))
                if o is not None and fit(o):
                    return o
            if caste is None:
                return next((o for o in aliens() if fit(o)), None)
            return None

        def far_from(pos, dmin=55.0):
            """Somewhere to stand at least dmin from pos, on the loaded land round the hive (its own places first)."""
            cands = [c for c in list(a.get("patrol") or []) + list(a.get("rest") or []) + [a.get("pad"), a.get("nexus")] if c]
            for ang in range(0, 360, 20):
                for r in (dmin + 5.0, dmin + 15.0):
                    x, z = int(pos[0] + r * math.cos(math.radians(ang))), int(pos[2] + r * math.sin(math.radians(ang)))
                    y = s.world.surface_y(x, z)
                    if y is not None and y < 250:
                        cands.append([x, y + 1, z])
            for c in cands:
                cc = nav.nearest_standable(s.world, int(c[0]), int(c[1]), int(c[2]), 3)
                if cc is not None and math.dist([cc[0] + 0.5, cc[1] + 0.01, cc[2] + 0.5], pos) >= dmin:
                    return [cc[0] + 0.5, cc[1] + 0.01, cc[2] + 0.5]
            return None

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

        def at_the_gate(u):
            """Just inside the gate, as section 4 has it, looking into the compound."""
            put_npc(u, stand_at(gi))
            u.yaw = math.atan2(-(hive["x"] - gi[0]), -(hive["z"] - gi[2]))
            mgr.brains[u.id].switch(A.Idle(dur=1.0), mgr)
        if sent is None:
            # (none up there just now - below in the halls, or out of the world: one of the hive's Sentinels, at the gate)
            sent = alien_for("sentinel", at=stand_at(gi))
            if sent is not None:
                at_the_gate(sent)
        check(sent is not None, "a Sentinel on the surface")
        if sent is None:
            return 1

        def sentinel_fight():
            """The player four paces in front of the Sentinel: does it fight them, and strike?  (tick, where it stood, where
            the player stood, the index of the first message)"""
            fx_, fz_ = -math.sin(sent.yaw), -math.cos(sent.yaw)
            home_ = list(sent.pos)
            before_ = stand_at([sent.pos[0] + fx_ * 4.0, sent.pos[1], sent.pos[2] + fz_ * 4.0])
            p.pos = list(before_)
            i0_ = len(ws.sent)
            return ticks(1200, lambda i: fighting_player(i) and bool(blows_at_player(i0_)), 2), home_, before_, i0_
        hit, sent_home, before_sent, i0 = sentinel_fight()
        if hit is None:
            # (where it stood it never took the player for an intruder - up on a ledge, its back to the compound: once
            # more, at the gate)
            at_the_gate(sent)
            hit, sent_home, before_sent, i0 = sentinel_fight()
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
        if tf is None:
            tf = alien_for(true_form=True, exclude=(sent,))        # (nobody else about: one brought into the world)
        check(tf is not None, "one of the Hollow in its true form to try things with")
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
        check(mask is not None, "one of the hive's Masks")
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
        if can is None and hive.get("cantor") and spot:
            can = H.activate(hive["cantor"], stand_at(spot))            # (out of the world just now: brought to its dais)
        check(can is not None and bool(spot), "the hive's Cantor and its dais (%s, %s)" % (can and can.id, spot))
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
                    for rad in (4, 3, 5, 6):                    # (four paces off - or as near that as the hall allows)
                        for ang in range(0, 360, 15):
                            c = stand_at([can.pos[0] + rad * math.cos(math.radians(ang)), can.pos[1], can.pos[2] + rad * math.sin(math.radians(ang))])
                            if abs(c[1] - can.pos[1]) < 1.5 and \
                                    P.raycast_visibility(s.world, (can.pos[0], can.pos[1] + 1.6, can.pos[2]), (c[0], c[1] + 1.6, c[2])) > 0.5:
                                best = c
                                break
                        if best is not None:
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
                check(False, "a clear place before the dais, four paces or so off (none: the Cantor not tried)")
            p.gamemode = "creative"

        # ================================================================ 8. the Maw, music, a witnessed theft
        maw = next(iter(H.devices.devices_of(hive, "maw")), None)
        check(maw is not None, "the hive's Maw")
        if maw is not None:
            tw, busy = {}, {}
            for mode in ("survival", "creative"):
                p.gamemode = mode
                for attempt in range(4 if mode == "survival" else 1):     # (survival: again while it is taking someone in)
                    DMW._twitch.clear()
                    p.pos = [maw["a"][0] + 0.5, maw["a"][1] + 0.01, maw["a"][2] + 0.5]
                    i7 = len(ws.sent)
                    busy[mode] = False
                    for _ in range(60):
                        s._tick(0.05)
                        busy[mode] = busy[mode] or bool((maw.get("st") or {}).get("busy"))     # (taking someone in: no twitch)
                    tw[mode] = sum(1 for m in ws.sent[i7:] if m.get("t") == "fx" and m.get("kind") == "hollow_maw" and m.get("twitch"))
                    if not busy[mode]:
                        break
            check(not busy["survival"] and tw["survival"] >= 1, "survival control: the Maw's feelers twitch after the player (%d%s)"
                  % (tw["survival"], "; busy taking someone in" if busy["survival"] else ""))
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
        if dev is None:
            # (nobody held in a frame is in the world just now: someone in any of its devices, brought in if need be -
            # where the device holds her)
            for d_ in [d for d in H.devices.devices_of(hive) if any(d.get("occ") or ()) and d.get("stand")]:
                nid_ = next(x for x in d_["occ"] if x)
                if mgr.active.get(nid_) is not None or H.activate(nid_) is not None:
                    dev = d_
                    break
        check(dev is not None, "someone held in one of the hive's devices, in the world (%s)" % (dev and dev["id"]))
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
        check(wall is not None, "a wall of the hive to break (%s)" % (wall,))
        if wall is not None:
            al0 = float(hive.get("alarm", 0.0))
            was = {o.id: (AA.rt_of(o).get("alarm") or {}).get("t") for o in aliens()}
            s.break_block(wall[0], wall[1], wall[2], cause=("player", p.id))
            got = [o.id for o in aliens() if AA.rt_of(o).get("alarm") and (AA.rt_of(o).get("alarm") or {}).get("t") != was.get(o.id)]
            check(not got and float(hive.get("alarm", 0.0)) <= al0 + 1e-9,
                  "creative: a hive block broken by the player raises no alarm (%s; %.3f -> %.3f)" % (got[:3], al0, hive.get("alarm", 0.0)))

        # ================================================================ 9b. the I-ALARM pair (CONTROLS 7.1, F-5/F-6)
        # a sabotage and a free through a device's own panel (the real door: hdev_open / hdev_act): in survival the
        # hive's alarm rises, its minds are told (alien_mind.on_alarm), the sabotage is recorded on the device (its
        # "sab", audit F1(1)) and the device's noise is heard; in creative mode none of it - no level, no mind, no record,
        # no noise - while the acts themselves still work
        from sentient.hollow import panel as PNL
        from sentient.hollow import devices as DVC
        from kinds import an_arg
        told, heard = [], []
        real_on_alarm = AM.on_alarm
        real_hear = mgr.hear_noise

        def on_alarm_spy(*a_, **kw_):
            told.append(a_[2] if len(a_) > 2 else kw_.get("why"))
            return real_on_alarm(*a_, **kw_)

        def hear_spy(pos_, loud_, kind_, src_, *a_, **kw_):
            if src_ == p.id:
                heard.append(kind_)
            return real_hear(pos_, loud_, kind_, src_, *a_, **kw_)

        def sab_of(d_):
            return json.dumps(d_.get("sab"), sort_keys=True, default=str)

        def cell_of(d_):
            """The cell of a device the player opens its panel at from where they stand: its anchor, or - a long machine, whose
            anchor may be 8 m from its stand - the nearest of its consoles and parts."""
            c0 = tuple(d_["a"])
            if math.dist([c0[0] + 0.5, c0[1] + 0.5, c0[2] + 0.5], p.pos) <= 6.0:
                return list(c0)
            x_, y_, z_ = (int(math.floor(v_)) for v_ in p.pos)
            near_ = [(x_ + i_, y_ + j_, z_ + k_) for i_ in range(-6, 7) for j_ in range(-2, 4) for k_ in range(-6, 7)]
            mine_ = [c_ for c_ in near_ if H.devices.at(c_)[1] is d_]
            return list(min(mine_, key=lambda c_: math.dist(c_, p.pos))) if mine_ else list(c0)

        def panel_act(d_, verb, place, ao):
            m_ = {"t": "hdev_act", "pos": cell_of(d_), "a": verb, "slot": place, "rid": len(ws.sent) + 1}
            arg_ = an_arg(ao) if ao is not None and ao.kind else None      # (a verb that asks for one: the first it accepts)
            if arg_ is not None:
                m_["arg"] = arg_
            if ao is not None and ao.hold > 0:
                s._handle(conn, dict(m_, ph="down"))
                ticks(int(math.ceil(ao.hold / 0.05)) + 2)
                m_["ph"] = "up"
            s._handle(conn, m_)
            res_ = [x for x in ws.sent[-40:] if isinstance(x, dict) and x.get("t") == "hdev_result"]
            return res_[-1] if res_ else None

        def panel_free(d_, slot_, C_):
            """Her release as the panel offers it: free, or its sequence's steps in order, each when it is offered."""
            nid_, r_ = d_["occ"][slot_], None
            steps_ = [st_.v for sq_ in C_.seqs.values() if sq_.cls == "release" for st_ in sq_.steps if st_.v and not st_.auto]
            for _ in range(60):
                off_ = offers_now()
                v_, pl_ = next(((v_, pl_) for v_ in ["free"] + steps_ for pl_ in (slot_, None) if (v_, pl_) in off_), (None, None))
                if v_ is None:
                    ticks(20)                                   # (an automatic step: a wait)
                    s._handle(conn, {"t": "hdev_focus", "pos": cell_of(d_), "slot": slot_, "tab": "held"})
                    continue
                r_ = panel_act(d_, v_, pl_, off_[(v_, pl_)])
                if d_["occ"][slot_] != nid_:
                    break
                ticks(4)
            return r_

        def offers_now():
            off_ = H.devices.offers.get(id(conn))
            return off_.entries if isinstance(off_, PNL.Offer) else {}
        AM.on_alarm = on_alarm_spy
        mgr.hear_noise = hear_spy
        used, pair = set(), {}
        try:
            for mode in ("survival", "creative"):
                creative(mode == "creative")
                got = None
                # (survival: the Dynamo first - its jam is heard; creative: a device whose free prises no crown first -
                #  a crowned worker's free is judged on its own below)
                order = ((lambda d: (d["kind"] != "dynamo", d["kind"] != "frame", d["id"])) if mode == "survival" else
                         (lambda d: (d["kind"] in DVC.CROWNED, d["kind"] != "frame", d["id"])))
                for d_ in sorted(H.devices.devices_of(hive), key=order):
                    if d_["id"] in used or not any(d_.get("occ") or ()) or not d_.get("stand") or d_.get("broken"):
                        continue
                    p.pos = stand_at(d_["stand"])
                    s._handle(conn, {"t": "hdev_open", "pos": cell_of(d_), "tab": "tamper"})
                    _k, C_ = PNL.kind_of(d_, H, hive)
                    # (a lock's verb asks for the lock worked first: tests/test_hollow_panel.py works them - here the plain ones)
                    sab = sorted([key for key in offers_now() if C_.classes.get(key[0]) == "sabotage" and key[0] not in C_.lock_by_verb], key=str)
                    if sab:
                        got = (d_, sab[0], offers_now()[sab[0]])
                        break
                check(got is not None, "%s: a device of the hive whose panel offers a sabotage" % mode)
                if got is None:
                    continue
                d_, (verb, place), ao = got
                used.add(d_["id"])
                row = {}
                hive["alarm"] = 0.0
                sab0 = sab_of(d_)
                del told[:], heard[:]
                r_ = panel_act(d_, verb, place, ao)
                ticks(2)
                row["sabotage"] = {"ok": bool((r_ or {}).get("ok")), "alarm": round(float(hive.get("alarm", 0.0)), 3),
                                   "told": list(told), "heard": list(heard), "record": sab_of(d_) != sab0}
                slot_ = next((i for i, o in enumerate(d_["occ"]) if o), None)
                if slot_ is not None:
                    nid_ = d_["occ"][slot_]
                    s._handle(conn, {"t": "hdev_open", "pos": cell_of(d_), "focus": slot_, "tab": "held"})
                    hive["alarm"] = 0.0
                    del told[:], heard[:]
                    import traceback, types
                    class HD(dict):
                        def __setitem__(self,k,v):
                            if k=="alarm" and float(v)>float(self.get("alarm",0) or 0): print("RAISE",mode,v,"".join(traceback.format_stack(limit=6)[:-1]))
                            dict.__setitem__(self,k,v)
                    hid=hive["id"]; HH=HD(hive); old=hive
                    print("HTYPE",type(H.hives), [k for k in H.hives][:3])
                    H.hives[hid]=HH; hive=HH
                    r_ = panel_free(d_, slot_, C_)
                    ticks(2)
                    row["free"] = {"ok": bool((r_ or {}).get("ok")), "out": d_["occ"][slot_] != nid_,
                                   "alarm": round(float(hive.get("alarm", 0.0)), 3), "told": list(told),
                                   "heard": list(heard)}
                s._handle(conn, {"t": "hdev_close", "pos": cell_of(d_)})
                pair[mode] = ("%s %s" % (d_["kind"], verb), row)
        finally:
            AM.on_alarm = real_on_alarm
            mgr.hear_noise = real_hear
            creative(True)
        sv, cr = (pair.get("survival") or ("?", {}))[1], (pair.get("creative") or ("?", {}))[1]
        ss, sf, cs, cf = sv.get("sabotage") or {}, sv.get("free") or {}, cr.get("sabotage") or {}, cr.get("free") or {}
        check(ss.get("ok") and ss.get("record") and (ss.get("alarm", 0) > 0 or ss.get("heard")) and sf.get("ok")
              and sf.get("out") and abs(sf.get("alarm", 0) - 0.35) <= 0.005 and (sf.get("told") or []).count("freed") == 1,
              "I-ALARM survival control: a sabotage through the panel is recorded and raises the alarm or is heard; a free "
              "through it raises the hive's alarm 0.35 once for one woman and tells its minds once - a crowned worker's "
              "crown comes off with her release raising nothing of its own (%s: %s)" % (pair.get("survival", ("?",))[0], sv))
        check(cs.get("ok") and not cs.get("record") and cs.get("alarm") == 0.0 and not cs.get("told")
              and not cs.get("heard") and cf.get("ok") and cf.get("out") and cf.get("alarm") == 0.0
              and not cf.get("told") and not cf.get("heard"),
              "I-ALARM creative: the same sabotage and free work - and raise no level, tell no mind, leave no record, make "
              "no noise (%s: %s)" % (pair.get("creative", ("?",))[0], cr))
        # a crowned worker freed through her device's panel in creative mode: the crown comes off with her release,
        # quietly (devices._release -> holds.crown_off "released": inert, her belief gone, no prise and no alarm of its
        # own) - nothing raised, counted or told, her body no worse (audit D4's extended I-RX)
        crowned = next((d_ for d_ in sorted(H.devices.devices_of(hive), key=lambda d: d["id"])
                        if d_["kind"] in DVC.CROWNED and d_["id"] not in used and d_.get("stand")
                        and any(d_.get("occ") or ())), None)
        check(crowned is not None, "creative: a loom or a wheel of the hive with a crowned worker on it")
        if crowned is not None:
            slot_ = next(i for i, o in enumerate(crowned["occ"]) if o)
            nid_ = crowned["occ"][slot_]
            n_ = mgr.active.get(nid_)
            if n_ is not None and not n_.d.get("crown"):
                from sentient.hollow import holds as HLD
                HLD.crown_on(H, n_, hive, "a1")
            had_ = bool(n_ is not None and n_.d.get("crown"))
            p.pos = stand_at(crowned["stand"])
            s._handle(conn, {"t": "hdev_open", "pos": cell_of(crowned), "focus": slot_, "tab": "held"})
            hive["alarm"] = 0.0
            f0 = int((hive.get("stats") or {}).get("freed", 0))
            AM.on_alarm = on_alarm_spy
            del told[:]
            real_rel_, worse_ = H.devices.release, ["no release"]

            def rel_(n2, why2, *a2, **kw2):
                # (her body as the release finds it and as it leaves her: the rule is about the release itself - the
                #  device's own work while the free is held down, and the world after, are not the release's)
                m2 = DVC.body_mark(n2.body) if n2 is n_ else None
                out2 = real_rel_(n2, why2, *a2, **kw2)
                if m2 is not None:
                    worse_[:] = DVC.body_worse(m2, n2.body)
                return out2
            H.devices.release = rel_
            try:
                r_ = panel_free(crowned, slot_, PNL.kind_of(crowned, H, hive)[1])
                ticks(2)
            finally:
                AM.on_alarm = real_on_alarm
                H.devices.__dict__.pop("release", None)
            s._handle(conn, {"t": "hdev_close", "pos": cell_of(crowned)})
            lv_ = round(float(hive.get("alarm", 0.0)), 3)
            df_ = int((hive.get("stats") or {}).get("freed", 0)) - f0
            if n_ is None:
                worse_ = ["not in the world"]
            check(had_ and (r_ or {}).get("ok") and crowned["occ"][slot_] != nid_ and not n_.d.get("crown")
                  and lv_ == 0.0 and df_ == 0 and not told and not worse_,
                  "I-ALARM creative, a crowned worker freed through the %s's panel (%s): the crown off with her quietly - "
                  "the hive's alarm %.2f, its freed count %+d, minds told %s, her body worse in %s"
                  % (crowned["kind"], (r_ or {}).get("code"), lv_, df_, told, worse_))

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

        def clear_stand(c):
            """Nobody standing on the stand (one just let down from it may stand right there - and the field takes
            nobody while someone does): moved off it, a few paces aside."""
            for o in list(mgr.active.values()):
                if not o.d.get("display") and abs(o.pos[0] - (c[0] + 0.5)) < 1.3 and abs(o.pos[2] - (c[2] + 0.5)) < 1.3 \
                        and c[1] - 0.5 < o.pos[1] < c[1] + 3.5:
                    put_npc(o, stand_at([c[0] + 4.0, c[1], c[2] + 2.0]))
        cap_t = next((o for o in aliens() if o is not sent and o is not tf and o is not mask and o is not can), None)
        if cap_t is None:
            cap_t = alien_for(exclude=(sent, tf, mask, can))
        check(cap_t is not None, "one of the Hollow to catch in a capsule")
        if cap_t is not None:
            p.pos = [cap_t.pos[0] + 2.0, cap_t.pos[1], cap_t.pos[2]]
            s._handle(conn, {"t": "capsule", "op": "capture", "id": cap_t.id})
            check(cap_t.id not in mgr.active, "J catches one of the Hollow")
            p.pos = list(outside)
            ticks(2)
            # (two paces along from the gate - or, the ground there being too rough, the nearest place to set it down)
            cell = nav.nearest_standable(s.world, int(outside[0]) + 2, int(outside[1]), int(outside[2]), 2) or \
                cell_near([outside[0] + 2, outside[1], outside[2]]) or cell_near(outside)
            s._handle(conn, {"t": "capsule", "op": "release", "x": cell[0], "y": cell[1], "z": cell[2], "id": cap_t.id})
            o2 = mgr.active.get(cap_t.id)
            mem = [m for m in (o2.mind.memories if o2 else ()) if "capsule" in (m.get("tags") or ())]
            check(o2 is not None and (o2.d.get("placed") or {}).get("by") is None and all(m.get("who") is None for m in mem),
                  "set down, it never knows who set it down (placed %s)" % ((o2.d.get("placed") if o2 else None),))
        if tf is not None:
            p.inv.add(I.make("b:display_stand", 1))
            sl = next(i for i, it in enumerate(p.inv.slots) if it and it.get("k") == "b:display_stand")
            p.inv.slots[8], p.inv.slots[sl] = p.inv.slots[sl], p.inv.slots[8]
            p.hotbar = 8
            cell, tried = None, set()
            # (four paces along from the gate - or, the ground there too rough for a stand, somewhere else near it)
            for dx_, dz_ in ((-4, 0), (4, 0), (0, 4), (0, -4), (-6, 3), (6, -3), (-3, -6), (3, 6), (-8, 0), (8, 0)):
                c_ = nav.nearest_standable(s.world, int(outside[0]) + dx_, int(outside[1]), int(outside[2]) + dz_, 3)
                if c_ is None or tuple(c_) in tried or any(s.world.get(c_[0], c_[1] + k_, c_[2]) for k_ in range(1, 5)):
                    continue                                    # (and the open sky over it: room for the field)
                tried.add(tuple(c_))
                p.pos = [c_[0] + 3.5, c_[1], c_[2] + 0.5]
                s._handle(conn, {"t": "place", "x": c_[0], "y": c_[1], "z": c_[2], "face": 1, "hit": [c_[0] + 0.5, c_[1], c_[2] + 0.5],
                                 "pos": list(p.pos)})
                ticks(1)
                if s.world.get(*c_) == B.DISPLAY_STAND:
                    cell = list(c_)
                    break
            check(cell is not None, "a Display Stand set up by the gate (%s; %d place(s) tried)" % (cell, len(tried)))
            if cell is not None:
                p.pos = [tf.pos[0] + 2.0, tf.pos[1], tf.pos[2]]
                s._handle(conn, {"t": "capsule", "op": "capture", "id": tf.id})
                clear_stand(cell)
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
                    if sv is None:
                        sv = alien_for(true_form=True, exclude=(sent, tf, mask, can, cap_t))
                    check(sv is not None, "another of them for the survival control")
                    if sv is not None:
                        p.pos = [sv.pos[0] + 2.0, sv.pos[1], sv.pos[2]]
                        i8c = len(ws.sent)
                        s._handle(conn, {"t": "capsule", "op": "capture", "id": sv.id})
                        clear_stand(cell)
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
                            check(False, "the stand takes a second one for the survival control (%s)"
                                  % [m.get("text") for m in ws.sent[i8c:] if m.get("t") == "notify"][:3])

                    # let go while out of the world (sim/display.py release_record: the stand's Release while the one in
                    # it is away), and set down by the field's error path (_set_down_plain: the field never took it)
                    used = [sent, tf, mask, can, cap_t, sv]
                    rr, sd = {}, {}
                    for mode in ("creative", "survival"):
                        o = alien_for(true_form=True, exclude=used)
                        if o is None:
                            break
                        used.append(o)
                        creative(True)                      # (the capsule and the stand: creative mode's tools)
                        p.pos = [o.pos[0] + 2.0, o.pos[1], o.pos[2]]
                        s._handle(conn, {"t": "capsule", "op": "capture", "id": o.id})
                        clear_stand(cell)
                        p.pos = [cell[0] + 2.5, cell[1], cell[2] + 0.5]
                        i8d = len(ws.sent)
                        s._handle(conn, {"t": "capsule", "op": "display", "x": cell[0], "y": cell[1], "z": cell[2], "id": o.id})
                        ho = mgr.active.get(o.id)
                        if ho is None or not ho.d.get("display"):
                            check(False, "the stand takes one more (%s)" % [m.get("text") for m in ws.sent[i8d:] if m.get("t") == "notify"][:3])
                            break
                        creative(mode == "creative")
                        ticks(5)
                        mgr.release(o.id)                   # (out of the world, still held: as when the player walks away)
                        t_r = mgr.now()
                        away = o.id not in mgr.active and bool((mgr.load_record(o.id) or {}).get("display"))
                        s._handle(conn, {"t": "display_release", "x": cell[0], "y": cell[1], "z": cell[2]})
                        rec = mgr.load_record(o.id) or {}
                        mem = [m.get("text") for m in NPC(dict(rec)).mind.memories if "display" in (m.get("tags") or ())
                               and m.get("who") == p.id and float(m.get("t", 0)) >= t_r - 1e-6]
                        hm = [e for e in ((rec.get("trauma") or {}).get("ev") or ()) if e.get("by") == p.id]
                        rr[mode] = (away and not rec.get("display"), (rec.get("placed") or {}).get("by"), len(mem), len(hm))
                        o3 = alien_for(true_form=True, exclude=used)
                        if o3 is not None:
                            used.append(o3)
                            s.displays._set_down_plain(o3, cell)
                            sd[mode] = (o3.d.get("placed") or {}).get("by")
                    creative(True)
                    ticks(2)
                    check(rr.get("creative") == (True, None, 0, 0),
                          "creative: let go while out of the world (the stand's Release with it away), it is set down by "
                          "nobody and no memory or harm names the player (let go, placed by, memories, harms: %s)" % (rr.get("creative"),))
                    rs = rr.get("survival") or (None, None, 0, 0)
                    check(rs[0] is True and rs[1] == p.id and rs[2] >= 1 and rs[3] >= 1,
                          "survival control: the same names the player (%s)" % (rs,))
                    check("creative" in sd and sd["creative"] is None and sd.get("survival") == p.id,
                          "set down by the field's error path, it is set down by nobody - survival control: by the player (%s)" % (sd,))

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
        if human is None:
            # (none of that town could come into the world where their lives have them: a grown-up of the nearest town
            # with people, brought in by the gate)
            for T in sorted((t for t in s.towns if not t.get("destroyed")), key=lambda t: math.hypot(t["x"] - hive["x"], t["z"] - hive["z"])):
                for nid in mgr.by_town.get(T["id"], ()):
                    sm = mgr.index.get(nid) or {}
                    if sm.get("alive") and not sm.get("ax") and not sm.get("taken") and sm.get("state") != "capsule" \
                            and (sm.get("age") or 0) >= 16:
                        human = mgr.activate(nid, at=stand_at([outside[0] + 3.0, outside[1], outside[2]]))
                        if human is not None:
                            break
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

        # ================================================================ 13. a door the player opens
        # (a doorway on open ground by the gate: the door, the player a step to one side of it, one of the Hollow three
        # paces to the other, its back to them both - it can only hear what happens there)
        DOOR = B.bid("door_wood")
        dw = None
        for dx_, dz_ in ((-5, 3), (5, 3), (-5, -3), (5, -3), (0, 6), (6, 0), (-6, 0), (0, -6), (-8, 5), (8, -5), (-3, 8), (3, -8)):
            c_ = nav.nearest_standable(s.world, int(outside[0]) + dx_, int(outside[1]), int(outside[2]) + dz_, 2)
            if c_ is None or s.world.get(*c_) != 0 or s.world.get(c_[0], c_[1] + 1, c_[2]) != 0:
                continue
            for ax_, az_ in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                pl_ = (c_[0] - 2 * ax_, c_[1], c_[2] - 2 * az_)
                al_ = (c_[0] + 3 * ax_, c_[1], c_[2] + 3 * az_)
                okp, oka = nav.node_ok(s.world, *pl_), nav.node_ok(s.world, *al_)
                if okp and okp[1] >= nav.STAND_H and oka and oka[1] >= nav.STAND_H:
                    dw = (list(c_), pl_, al_, (ax_, az_))
                    break
            if dw is not None:
                break
        dal = alien_for(true_form=True, exclude=(sent, can))
        check(dw is not None and dal is not None, "a doorway by the gate, and one of the Hollow beside it (%s)" % (dw and dw[0],))
        if dw is not None and dal is not None:
            dc, pl_, al_, (ax_, az_) = dw
            s.world.set(dc[0], dc[1], dc[2], DOOR, 0, ("player", p.id))
            s.world.set(dc[0], dc[1] + 1, dc[2], DOOR, 16, ("player", p.id))
            dp = (dc[0] + 0.5, dc[1], dc[2] + 0.5)

            def heard_door(o):
                return [hh for hh in o.heard or () if hh[2] == "door" and math.dist(hh[0], dp) < 1.6]
            res13 = {}
            for mode in ("creative", "survival"):
                creative(mode == "creative")
                put_npc(dal, [al_[0] + 0.5, al_[1] + 0.01, al_[2] + 0.5])
                mgr.brains[dal.id].switch(A.Idle(dur=60.0), mgr)
                dal.yaw = math.atan2(-ax_, -az_)              # (its back to the door and the player)
                p.pos = [pl_[0] + 0.5, pl_[1] + 0.01, pl_[2] + 0.5]
                ticks(5)
                for yy in (dc[1], dc[1] + 1):                   # (shut, quietly)
                    s.world.set(dc[0], yy, dc[2], DOOR, s.world.get_meta(dc[0], yy, dc[2]) & ~4, ("player", p.id))
                mgr.noises[:] = []
                dal.look = None
                dal.heard = []
                s._handle(conn, {"t": "use_block", "x": dc[0], "y": dc[1], "z": dc[2]})
                opened = bool(s.world.get_meta(dc[0], dc[1], dc[2]) & 4)
                ours = list(mgr.noises)                         # (the door's noises: the player's own, and the louder one)
                mgr._perceive(dal, mgr.now())                 # its next look round, at once
                lk = dal.look
                glance = bool(lk) and lk[0] == "pos" and math.hypot(lk[1][0] - dp[0], lk[1][2] - dp[2]) < 1.0
                hd = len(heard_door(dal))
                later = 0
                for i in range(30):                             # (and its looks round while the noise hangs in the air -
                    s._tick(0.05)                               # until someone else comes through the door: theirs it hears)
                    if any(nz.kind == "door" and math.dist(nz.pos, dp) < 1.6 and not any(nz is o_ for o_ in ours) for nz in mgr.noises):
                        break
                    later += len(heard_door(dal))
                res13[mode] = (opened, hd, glance, later)
            creative(True)
            check(res13["creative"][0] and res13["creative"][1:] == (0, False, 0),
                  "creative: a door the player opens three paces behind one of the Hollow - it hears nothing and does not "
                  "glance there (opened, heard, glanced, heard later: %s)" % (res13["creative"],))
            check(res13["survival"][0] and res13["survival"][1] >= 1 and res13["survival"][2],
                  "survival control: it hears the door and glances there (%s)" % (res13["survival"],))
            for yy in (dc[1] + 1, dc[1]):
                s.world.set(dc[0], yy, dc[2], 0, 0, ("player", p.id))

        # ================================================================ 14. the party, and a collar
        pm = mask if (mask is not None and mask.alive and not mask.d.get("display") and not mask.d.get("collar")) else None
        if pm is None:
            pm = alien_for(exclude=(sent, can))
        far = far_from(outside, 56.0)
        check(pm is not None and far is not None, "one of the Hollow to join the party, and somewhere far from the player (%s)" % (far,))
        if pm is not None and far is not None:
            def following(o):
                cur_ = doing(o)
                return cur_ is not None and cur_.name == "follow" and getattr(cur_, "target", None) == p.id
            creative(False)
            p.pos = list(outside)
            # (the player looking out from the gate: the catch-up sets a follower down a few paces behind them - here the
            # gate's own level ground, never the slope beyond it)
            p.yaw = math.atan2(-(outside[0] - g[0]), -(outside[2] - g[2]))
            put_npc(pm, stand_at([outside[0] + 1.5, outside[1], outside[2]]))
            mgr._chat_act(pm, "follow", conn)                 # it agreed to come along (as a conversation's "follow" does)
            check(pm.id in p.party and pm.d.get("party") and mgr.follow_target(pm) == p.id and following(pm),
                  "survival: one of the Hollow joins the party and follows the player (follow_target %s, doing %s)"
                  % (mgr.follow_target(pm), doing(pm) and doing(pm).name))
            put_npc(pm, far)
            mgr.brains[pm.id].switch(A.Idle(dur=60.0), mgr)
            back = ticks(100, lambda i: math.dist(pm.pos, p.pos) < 12.0)
            check(back is not None, "survival control: left far behind, it catches up (tick %s; %.0f m off, in the world %s, doing %s)"
                  % (back, math.dist(pm.pos, p.pos), pm.id in mgr.active, doing(pm) and doing(pm).name))
            mgr._chat_act(pm, "follow", conn)
            creative(True)
            check(pm.id in p.party and pm.d.get("party") and mgr.follow_target(pm) is None and not following(pm),
                  "F4: it stays in the party, but follows nobody (follow_target %s, doing %s)" % (mgr.follow_target(pm), doing(pm) and doing(pm).name))
            put_npc(pm, far)
            mgr.brains[pm.id].switch(A.Idle(dur=60.0), mgr)
            d0 = math.dist(pm.pos, p.pos)
            near = ticks(60, lambda i: math.dist(pm.pos, p.pos) < 20.0)
            check(near is None and pm.id in mgr.active and pm.id in p.party and not following(pm),
                  "left far behind, it is not brought to the player, nor does it come (%.0f m, then %.0f m)"
                  % (d0, math.dist(pm.pos, p.pos)))
            i14 = len(ws.sent)
            s._handle(conn, {"t": "party_cmd", "cmd": "wait", "id": pm.id})
            s._handle(conn, {"t": "party_cmd", "cmd": "follow", "id": pm.id})
            check(not pm.d.get("party_wait") and not alien_words(i14, pm.id) and len(not_noticed(i14)) == 2,
                  "the party window's Wait and Follow reach nothing: no answer and nothing changes, only 'doesn't notice you'")
            comp = s.travel.companions()
            check(pm not in comp["come"] and pm in comp["wait"] and pm.id not in comp["gone"],
                  "fast travel would leave it where it is (coming: %s)" % [o.id for o in comp["come"]])
            creative(False)
            check(mgr.follow_target(pm) == p.id, "back in survival it follows the player again (follow_target %s)" % mgr.follow_target(pm))
            put_npc(pm, far)
            mgr.brains[pm.id].switch(A.Idle(dur=60.0), mgr)
            back = ticks(100, lambda i: math.dist(pm.pos, p.pos) < 12.0)
            check(back is not None, "and, left far behind, it catches up (tick %s; %.0f m off, in the world %s, doing %s)"
                  % (back, math.dist(pm.pos, p.pos), pm.id in mgr.active, doing(pm) and doing(pm).name))
            # a collar on it (the collar won't close on one of the Hollow from the hand - collar_toggle - but one on it
            # all the same, as an old save may have it): F4 neither takes it off nor takes the chain from the hand
            put_npc(pm, stand_at([outside[0] + 1.5, outside[1], outside[2]]))
            p.pos = list(outside)
            mgr._chat_act(pm, "follow", conn)                 # (in the party, with the collar on - as before F4)
            mgr.collar_on(pm, conn)
            ticks(5)
            check(bool(pm.d.get("collar")) and p.leash == pm.id and (doing(pm) is not None and doing(pm).name == "leashed"),
                  "survival: a collar on it, the chain in the player's hand (doing %s)" % (doing(pm) and doing(pm).name))
            creative(True)
            ticks(40)
            cur = doing(pm)
            check(bool(pm.d.get("collar")) and p.leash == pm.id and pm.id in p.party and not (cur is not None and cur.name == "leashed")
                  and not [k for k in noticed(pm) if k != "party"],
                  "F4: the collar stays on, the chain in the player's hand and it in the party - and it knows no holder "
                  "(doing %s; %s)" % (cur and cur.name, noticed(pm)))

            def marks(o):
                """What in its mind names the player: its memories of them (with their repeats) and the feelings it put down
                to them - a snapshot, for what a few calls add (the clock hardly moves between them)."""
                return ([(m.get("text"), m.get("t"), m.get("rt"), m.get("n")) for m in o.mind.memories if m.get("who") == p.id],
                        [(k, x.get("why"), x.get("t"), x.get("w")) for k, lst in o.mind.sources.items() for x in lst
                         if x.get("src") == p.id])

            def marks_since(o, m0):
                """(memories, feelings) naming the player that are new - or renewed - since the snapshot m0."""
                m1 = marks(o)
                return [m[0] for m in m1[0] if m not in m0[0]], ["%s: %s" % (f[0], f[1]) for f in m1[1] if f not in m0[1]]

            def chain_doings():
                """The player's own doings with the chain on it (it a few paces off, the chain in hand): a yank, the chain
                fixed to a hook in the ground at its feet and taken back off it, let go of and taken up again, and a fast
                travel's arrival with it on the chain (travel._settle_companions; a minute on the road).  What reached
                it as the player's: its words, feelings put down to them, the relationship, memories naming them - and
                whether it is on Leashed once the chain is taken up again."""
                put_npc(pm, stand_at([outside[0] + 2.0, outside[1], outside[2]]))
                p.pos = [pm.pos[0] - 2.5, pm.pos[1], pm.pos[2]]
                m0, i0, r0, done = marks(pm), len(ws.sent), rel_with(pm), []
                pm.tug_t = -1e9
                mgr.collar_tug()
                done.append(bool(getattr(pm, "tug", None)))
                bx, bz = int(math.floor(pm.pos[0])), int(math.floor(pm.pos[2]))
                by = next((y for y in range(int(math.floor(pm.pos[1] + 0.05)) - 1, int(math.floor(pm.pos[1])) - 5, -1)
                           if B.SOLID[s.world.get(bx, y, bz) or 0]), None)
                if by is not None:
                    mgr.collar_hook(conn, bx, by, bz, 1)
                done.append(bool((pm.d.get("collar") or {}).get("hook")) and p.leash is None)
                mgr.collar_unhook(conn, pm.id)
                done.append(p.leash == pm.id and not (pm.d.get("collar") or {}).get("hook"))
                p.leash = None                                  # (let go of)
                mgr._take_chain(pm, conn)
                cur_ = doing(pm)
                comp = s.travel.companions()
                done.append(p.leash == pm.id and comp["chain"] is pm)
                now_ = mgr.now()
                s.travel._settle_companions({"t0": now_ - 60.0, "t1": now_, "comp": comp, "travellers": s.travel._travellers(comp),
                                             "dest": {"kind": "town", "name": "Nowhere"}})
                p.pos = list(outside)
                mem_, felt_ = marks_since(pm, m0)
                return {"done": done, "said": alien_words(i0, pm.id), "felt": felt_, "rel": (r0, rel_with(pm)), "blamed": mem_,
                        "leashed": cur_ is not None and cur_.name == "leashed"}
            cd = chain_doings()
            check(all(cd["done"]) and not cd["said"] and not cd["felt"] and cd["rel"][0] == cd["rel"][1] and not cd["blamed"]
                  and not cd["leashed"],
                  "creative: the player's own doings with the chain on it - a yank, a hook in the ground and off it again, the "
                  "chain let go of and taken up, a fast-travel arrival on it - are nobody's to it: no word, feeling, grudge or "
                  "memory names the player, and taken up again it is not on Leashed (%s)" % cd)
            creative(False)
            ticks(10)
            check(bool(pm.d.get("collar")) and p.leash == pm.id and (doing(pm) is not None and doing(pm).name == "leashed"),
                  "back in survival it is on the chain again (doing %s)" % (doing(pm) and doing(pm).name))
            cs = chain_doings()
            felt_s = " | ".join(cs["felt"])
            check(all(cs["done"]) and bool(cs["said"]) and "they yanked the chain" in felt_s and "chained to the wall" in felt_s
                  and "dragged on a chain all the way to Nowhere" in felt_s and any("dragged me on the chain" in m for m in cs["blamed"])
                  and cs["leashed"],
                  "survival control: the same are the player's (%s)" % cs)
            # the collar taken off (collar_toggle's last step, the chain in hand): survival control first - then, put on
            # again, in creative: off it comes, and nothing names the player
            off = {}
            for mode in ("survival", "creative"):
                creative(False)
                if not pm.d.get("collar"):
                    mgr.collar_on(pm, conn)
                    ticks(2)
                creative(mode == "creative")
                put_npc(pm, stand_at([outside[0] + 1.5, outside[1], outside[2]]))
                p.pos = list(outside)
                m0, i0 = marks(pm), len(ws.sent)
                rep0 = [(it.get("w"), it.get("exp")) for it in reports(pm)]
                mgr.collar_off(pm, conn)
                mem_, felt_ = marks_since(pm, m0)
                off[mode] = {"off": not pm.d.get("collar") and p.leash is None, "said": alien_words(i0, pm.id), "blamed": mem_,
                             "felt": felt_, "report": [(it.get("w"), it.get("exp")) for it in reports(pm)] != rep0,
                             "aimed": aimed(doing(pm))}
            oc, os_ = off["creative"], off["survival"]
            check(oc["off"] and not oc["said"] and not oc["blamed"] and not oc["felt"] and not oc["report"] and not oc["aimed"],
                  "creative: the collar taken off - off it comes, the chain out of the hand, and it says nothing, remembers "
                  "nobody, reports nobody, neither flees from nor goes for the player (%s)" % oc)
            check(os_["off"] and bool(os_["said"]) and any("took the collar off" in m for m in os_["blamed"]) and os_["report"],
                  "survival control: it answers, remembers the player and means to report them (%s)" % os_)
            creative(False)
            mgr._chat_act(pm, "stop_following", conn)
            creative(True)
            ticks(2)

        # ================================================================ 15. back to survival; creative set directly; a reload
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

        # ================================================================ 16. errors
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
