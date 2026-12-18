"""Verifier probe (WP-02): a captive loose on deck 3 of a v2 hive whose seal-doors between her and the gate the player
has BROKEN (the door blocks gone, air) - not slack.  v1's rule for the gate (captive_mind._sealed: "Broken, or never
there: the way out is open") and layout.md 19.4 ("today's gate behaviour moved inward") say she gets out.  The probe
records what the router says (plan_route for a keyless walker, nearest_door) and what she does.

    hrun wp02-v heavy 1800 <this file>      (from the verifier's worktree root)
"""
import math
import os
import shutil
import sys
import tempfile
import time

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

import test_hollow as T     # noqa: E402  (join, ticks, until, load_round)

OUT = []


def say(*a):
    line = " ".join(str(x) for x in a)
    print(line, flush=True)
    OUT.append(line)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 4242
    from sentient.app import App
    from sentient.world import blocks as B
    from sentient.hollow import route as RT, captive_mind as CM
    data = tempfile.mkdtemp(prefix="probe_door_")
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "ProbeDoor", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = T.join(app, around=2)
        H, mgr, w, p = s.hollow, s.npcs, s.world, s.player
        for i in range(2400):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and not H.jobs and i > 60:
                break
        hives = [h for h in H.hives.values() if int(h.get("gen", 1) or 1) == 2]
        say("hives", [(h["id"], h["size"], h["doctrine"]) for h in hives])
        h = hives[0]
        go = h["a"]["gate_out"]
        p.pos = [go[0] + 0.5, go[1] + 0.01, go[2] + 0.5]
        T.load_round(s, h["x"], h["z"], r=5)
        T.ticks(s, 200)
        seal = [d for d in h["a"].get("doors") or () if d.get("role") not in ("gate", "pen")]
        stands = {}
        for dev in sorted(h["devices"].values(), key=lambda d_: d_["id"]):
            dk = RT.deck_of(h, dev["a"])
            if dk >= 1 and dk not in stands and dev.get("stand"):
                stands[dk] = dev
        dev3 = stands.get(3)
        her = None
        for nid in H.captives_of(h):
            o = mgr.active.get(nid)
            if o is not None and o.alive and not o.d.get("tether") and not o.body.unconscious and not o.d.get("display") \
                    and not o.d.get("crown") and not o.d.get("beam") \
                    and ((o.d.get("taken") or {}).get("stage") or "held") != "gallery":
                her = o
                break
        say("dev3", dev3 and dev3["id"], "her", her and her.id, "seal doors", len(seal))
        if her is None or dev3 is None:
            say("RESULT: nothing to try")
            return 2
        away = list(h.get("units") or ())
        for nid in away:
            if nid in mgr.active:
                mgr.release(nid)
        h["units"] = []
        if her.d.get("ahold"):
            H.devices.release(her, "test")
        br = mgr.brains.get(her.id)
        if br is not None and br.current is not None:
            br.finish(mgr, interrupted=True)
        # the player breaks every seal-door (the doors' blocks gone; their sap NOT slack)
        door = B.bid("hollow_door")
        n_broken = 0
        for d in seal:
            for c in d["cells"]:
                for yy in (c[1], c[1] + 1):
                    if w.get(c[0], yy, c[2]) == door:
                        w.set(c[0], yy, c[2], 0, 0, ("player", "probe"))
                        n_broken += 1
        H.hives[h["id"]]["alarm"] = 0.0
        say("door blocks broken:", n_broken, "hive['doors']:", h.get("doors"))
        st3 = dev3["stand"]
        gi = h["a"]["gate_in"]
        her.pos = [st3[0] + 0.5, st3[1] + 0.01, st3[2] + 0.5]
        her.vel = [0.0, 0.0, 0.0]
        tk = her.d.setdefault("taken", {"hive": h["id"]})
        tk["stage"] = "loose"
        (mgr.index.get(her.id) or {}).setdefault("taken", {})["stage"] = "loose"
        her.d.pop("hollow_gate", None)
        lg = RT.plan_route(H, h, her.pos, gi, who=RT.CAPTIVE, near=1.5)
        nd = RT.nearest_door(H, h, her.pos, RT.CAPTIVE, to=gi)
        say("router, keyless walker from the deck-3 stand to the gate's inside with every seal-door broken:",
            "plan_route ->", None if lg is None else "%d legs" % len(lg), "; nearest_door ->", nd)
        if nd is not None:
            c = [int(math.floor(v)) for v in nd[0]]
            say("   the door it names still a door block?", any(w.get(*cc) == door for dd in seal if dd["id"] == nd[1]
                                                            for cc in dd["cells"]))
        act = CM.HollowEscape(mode="away")
        act.interruptible = False
        oke = br.switch(act, mgr) if br is not None else False
        trace = []

        def watch():
            trace.append((round(her.pos[0], 1), round(her.pos[1], 1), round(her.pos[2], 1), getattr(act, "phase", None)))
            return math.dist(her.pos, [gi[0] + 0.5, gi[1], gi[2] + 0.5]) < 3.0 or br.current is not act or \
                bool(her.d.get("hollow_gate"))
        t_g = T.until(s, 3600, watch, every=20)
        dgate = math.dist(her.pos, [gi[0] + 0.5, gi[1], gi[2] + 0.5])
        say("escape started:", oke, "ended after ticks:", t_g, "phase:", getattr(act, "phase", None),
            "her deck now:", RT.deck_of(h, her.pos), "distance to the gate's inside: %.1f" % dgate,
            "despaired at a door (hollow_gate):", bool(her.d.get("hollow_gate")))
        say("her last positions:", trace[-6:])
        say("RESULT:", "GOT OUT (reached the gate)" if dgate < 3.0 else "STUCK below - the broken doors were no way out")
        return 0
    finally:
        try:
            app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    rc = main()
    sys.exit(rc or 0)
