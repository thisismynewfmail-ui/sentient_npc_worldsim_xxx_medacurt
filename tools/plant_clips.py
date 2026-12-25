"""Clips of a reclamation plant at work, for tools/plant_gallery.mjs: one of every way each of its machines has of doing what it does, as a browser is
told of it - who is in there at the start, and every event until it is done.

    python3 tools/plant_clips.py <out.json> [seconds of its time to look through, 2400] [seed] [grand]        (SENTIENT_TEST_WORLD: a world to stand it in)

grand: the works of a metropolis, with its thirty-one machines more.
"""
import collections
import json
import os
import random
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
ALSO = {"ladle": ("crucible", "caster"), "caster": ("ladle",), "drop": ("compactor",), "compactor": ("drop",), "chandelier": ("well",), "well": ("chandelier",), "magpie": ("bay",), "bay": ("magpie",), "boiler": ("lungs",)}                   # what else one has to see to make sense of it


def main(out, secs=2400.0, seed=7, grand=False):
    import plantground as G
    import test_androids as T
    data = tempfile.mkdtemp(prefix="clips")
    app, s = G.world(data)
    h = T.Harness(data, s)
    x, z = G.meadow(s, 114, 102) if grand else G.meadow(s)
    h.goto([x + 30, 100, z + 30], 5 if grand else 4)
    e, p = G.stand(s, x, z, yard="grand" if grand else False)
    at = p.pl.p(53.5, 12.1, 43.5) if grand else p.pl.p(14.5, 0, 20.5)
    s.player.pos, s.player.gamemode = [at[0], at[1] + .1, at[2]], "creative"
    ps, clips, live = h.m.plants, {}, []
    p.rng = random.Random(seed)
    ps.step(0.6)
    O = p.pl.p(0, 0, 0)

    def rel(v):
        return [round(v[0] - O[0], 3), round(v[1] - O[1], 3), round(v[2] - O[2], 3)]

    def full(sid):
        keep = {sid} | set(ALSO.get(p.st[sid]["k"], ()))
        f = json.loads(json.dumps(p.full()))
        L = f["lay"]
        eds = [q for q in L["ed"] if q["a"] in keep or q["b"] in keep]
        near = {q["id"] for q in eds}
        L["st"], L["ed"], L["stops"] = [q for q in L["st"] if q["id"] in keep], eds, []
        for q in L["st"]:
            q["p"] = rel(q["p"])
            if "bays" in q:
                q["bays"] = [rel(b) for b in q["bays"]]
        for q in L["ed"]:
            q["pts"] = [rel(b) for b in q["pts"]]
        L["box"] = rel(L["box"][:3]) + rel(L["box"][3:])
        f["toks"] = [t for t in f["toks"] if t[1][0] == "e" and t[1][1] in near or t[1][0] in ("s", "b") and t[1][1] in keep]
        f["st"] = {k: v for k, v in f["st"].items() if k in keep}
        f["runs"] = [r for r in f["runs"] if r[0] in keep and r[0] != sid]
        return f, keep, near

    n, t, sold = 0, 0.0, 0
    t0 = time.time()
    if grand:                                                    # (two blows from below, a flare, and a row of hands that is asked to: what they look like when somebody has leant on a button)
        cues = [(sid, w) for k, w in (("lungs", "blow"), ("well", "flare"), ("crucible", "flare"), ("facering", "face"), ("row", "clench"), ("boiler", "flare")) for sid in [next((i for i, q in p.st.items() if q["k"] == k), None)] if sid]
    while t < secs and time.time() - t0 < (150 if grand else 80):
        s.clock.t += 0.1
        t += 0.1
        if grand and n % 90 == 60 and cues:
            sid, w = cues[(n // 90) % len(cues)]
            p.tell("cue2", sid, w, 3.0)
        p.policy["poor"] = ("mix", "press", "shred", "melt")[int(4 * t / secs) % 4]                      # (every way there is of going)
        if n % 260 == 40:                                        # (somebody over the counter now and then: by both arms, and small things on the pan)
            sold += 1
            q = p.newcomer("whole" if sold % 3 else "head")
            if q is not None and "scale" in p.st:
                p._lift(q)
                q["at"] = ["s", "scale", "in"]
                p.st["scale"]["hold"].append([q["id"], "in"])
                if sold % 3 and sold % 4:
                    q["from"] = [round(v, 2) for v in p.pl.p(8 + (sold % 5), 0, 6.2)]
        h.sent.clear()
        ps.step(0.1)
        n += 1
        for m in h.sent:
            if m.get("t") != "plant":
                continue
            m = json.loads(json.dumps(m))                        # (as it is now: where something is goes on being written to)
            for c in live:
                if m["a"] == "ev":
                    c["ev"].append([round(t - c["t0"], 2), m["ev"]])
                elif m["a"] == "mv":
                    c["mv"].append([round(t - c["t0"], 2), [q for q in m["l"] if q[0] in c["ids"] or True]])
            for ev in m.get("ev", ()):
                if ev[0] == "run":
                    k = (p.st[ev[1]]["k"] if grand else ev[1]) + "/" + ev[2]["name"]
                    q = p.c.get(ev[2].get("c"))                  # (of two that go the same way the one with more to them: whole, awake, a head, a torso)
                    size = 0 if q is None else 10 * (q["k"] == "unit") + 4 * bool(q.get("aid")) + 2 * bool(q.get("gut")) + min(3, len(str(q.get("body") or "").split("+")))
                    if k in clips and clips[k]["size"] >= size or p.st[ev[1]]["k"] == "tip" and not ev[2]["b"]:
                        continue
                    f, keep, near = full(ev[1])
                    for q in f["toks"]:
                        if q[0].get("from"):
                            q[0]["from"] = rel(q[0]["from"])
                    f["runs"].append([ev[1], dict(ev[2])])
                    if k in clips:
                        live = [q for q in live if q is not clips[k]]
                    c = clips[k] = {"size": size, "id": ev[1], "k": p.st[ev[1]]["k"], "name": ev[2]["name"], "dur": ev[2]["dur"], "b": ev[2]["b"], "full": f, "ev": [], "mv": [], "t0": t, "ids": set(), "near": sorted(near), "keep": sorted(keep)}
                    live.append(c)
        live = [c for c in live if t - c["t0"] < c["dur"] + 1.0]
    if grand:                                                    # (and those that never have anybody in them: as they stand and go)
        for k in sorted({q["k"] for q in p.st.values()} - {c["k"] for c in clips.values()}):
            sid = next(i for i, q in p.st.items() if q["k"] == k)
            f, keep, near = full(sid)
            clips[k + "/idle"] = {"size": 0, "id": sid, "k": k, "name": "idle", "dur": 8.0, "b": [], "full": f, "ev": [[2.0, [["cue2", sid, "blow" if k == "lungs" else "flare", 3.0]]]], "mv": [], "t0": t, "ids": set(), "near": sorted(near), "keep": sorted(keep)}
    for c in clips.values():
        near, keep = set(c.pop("near")), set(c.pop("keep"))
        own = c["full"]["runs"][-1][1].get("c") if c["b"] and c["full"]["runs"] else 0
        c.pop("ids")
        c.pop("t0")
        ids = {q[0]["id"] for q in c["full"]["toks"]}
        ev2 = []
        for tt, L in c["ev"]:
            K = []
            for ev in L:
                if ev[0] == "add" and (ev[2][0] == "s" and ev[2][1] in keep or ev[2][0] == "e" and ev[2][1] in near or ev[2][0] == "x"):
                    ids.add(ev[1]["id"])
                    K.append(ev)
                elif ev[0] == "ch" and ev[1]["id"] in ids or ev[0] in ("del", "at", "jolt") and ev[1] in ids or ev[0] in ("run", "end", "st") and ev[1] in keep and ev[1] != c["id"] or ev[0] in ("st", "cue2") and ev[1] in keep or ev[0] == "end" and ev[1] == c["id"] and ev[2] == own:
                    K.append(ev)
            if K:
                ev2.append([tt, K])
        c["ev"] = ev2
        c["mv"] = [[tt, [q for q in L if q[0] in ids]] for tt, L in c["mv"][::2]]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(clips, f)
    by = collections.Counter(c["k"] for c in clips.values())
    print("%d clips of %d machines in %.0f s of its time (%.0f of ours): %s" % (len(clips), len(by), t, time.time() - t0, dict(by)))
    T.leave(0)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 2400.0, int(sys.argv[3]) if len(sys.argv) > 3 else 7, len(sys.argv) > 4)
