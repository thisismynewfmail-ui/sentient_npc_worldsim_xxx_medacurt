"""Scratch (never in the repository): a small v1 save made with mainline at M0 (2ace123) for tests/data/save_v1/.

Run from the scratch worktree at 2ace123:  hrun wp13 heavy 1800 <this file> <out_data_dir>
A world (seed 4242, 2048, hollow always) grows its v1 hive with prefilled women held in its devices; the player walks
to the hive so some held women are live (records with their holds); one captive's med gets the old Maw's "scar"; the
world is saved (App.unload) and the save's files listed."""
import json
import math
import os
import shutil
import sys
import time

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

from sentient.app import App               # noqa: E402


class FakeWS:
    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)
        del self.sent[:-200]

    def send_text(self, t):
        pass


def join(app, around=2):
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



def main():
    out = sys.argv[1]
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    app = App(ROOT, out)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    _, name = app.new_world({"name": "SaveV1", "seed": 4242, "size": 2048, "party": False, "world": {"hollow": "off"}})
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.2)
    print("job", app.job)
    s, conn, ws = join(app)
    H = s.hollow
    mgr = s.npcs
    for i in range(200):
        s._tick(0.05)
        if H.rolled and i > 60:
            break
    import random as _random
    p0 = s.player
    towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - p0.pos[0], t["z"] - p0.pos[2]))
    for t in towns[:12]:
        if H.found_hive(t, _random.Random(7), "harvest", "small"):
            break
    print("hives", {h: (hv.get("gen"), hv.get("doctrine"), hv.get("size"), len(hv.get("devices") or {}), len(hv.get("captives") or ()))
                    for h, hv in H.hives.items()})
    p = s.player
    # the smallest hive (crew and captives): a small fixture
    hive = min(H.hives.values(), key=lambda h: (len(h.get("units") or ()) + len(h.get("captives") or ()), h["id"]))
    print("hive", hive["id"], "gen", hive.get("gen"), "at", hive["x"], hive["y"], hive["z"])
    # the player to the hive's gate (outside its core): its held women near come into the world
    a = hive.get("a") or {}
    gate = a.get("gate_out") or [hive["x"], hive["y"] + 1, hive["z"] + 40]
    p.pos = [gate[0] + 0.5, gate[1] + 1.0, gate[2] + 0.5]
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            s.world.request(cx + dx, cz + dz)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            s.world.wait_chunk(cx + dx, cz + dz, 30)
    for i in range(400):
        s._tick(0.05)
    held = []
    for dev in hive["devices"].values():
        for slot, nid in enumerate(dev.get("occ") or ()):
            if nid:
                held.append((nid, dev["kind"], slot, nid in mgr.active))
    print("held", len(held), "live", sum(1 for x in held if x[3]), sorted({k for _, k, _, _ in held}))
    # the old Maw's scar on one captive (a woman who is the hive's: held in a device if any, else a loose one)
    scar = held[0][0] if held else (hive.get("captives") or [None])[0]
    if scar is not None:
        n = mgr.active.get(scar)
        if n is not None:
            n.d.setdefault("med", {})["mark"] = "scar"
        else:
            rec = mgr.load_record(scar)
            rec.setdefault("med", {})["mark"] = "scar"
            mgr._write(rec)
            sm = mgr.index.get(scar)
            if sm is not None and isinstance(sm.get("med"), dict):
                sm["med"]["mark"] = "scar"
    print("scar on", scar)
    info = {"world": name, "hive": hive["id"], "scar": scar, "held": held, "clock": s.clock.t,
            "devices": {d["id"]: {"kind": d["kind"], "occ": d["occ"], "st": d.get("st"), "keys": sorted(d)} for d in hive["devices"].values()}}
    app.unload()
    time.sleep(1.0)
    wdir = os.path.join(out, "worlds", name) if os.path.isdir(os.path.join(out, "worlds", name)) else None
    for root_, dirs, files in os.walk(out):
        for f in files[:6]:
            pth = os.path.join(root_, f)
            print("  %8d %s" % (os.path.getsize(pth), os.path.relpath(pth, out)))
        if len(files) > 6:
            print("  ... %d files in %s" % (len(files), os.path.relpath(root_, out)))
    json.dump(info, open(os.path.join(out, "_info.json"), "w"), indent=1, default=str)
    print("done")


if __name__ == "__main__":
    main()
