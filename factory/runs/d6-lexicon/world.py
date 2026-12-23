"""The Well in a real session (scratch; run from OUT/tree): a factory hive founded with it, a woman in it, two game hours near and away, the panel's hand, saved and loaded."""
import json, os, random, shutil, sys, tempfile, time
ROOT = os.getcwd(); sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]; sys.dont_write_bytecode = True
import test_hollow_safety as TS
from sentient.app import App
from sentient.core import errors
from sentient.persist import writer
from sentient.hollow import dev_lexicon as LX, economy as ECO, logistics as LG
from sentient.world import blocks as B
F = []
def ck(ok, t): print(("ok   " if ok else "FAIL ") + t, flush=True); F.append(t) if not ok else None
def main():
    data = tempfile.mkdtemp(prefix="lex_world_"); app = App(ROOT, data)
    try:
        app.settings["llm"]["enabled"] = False; app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "Lex", "seed": int(os.environ.get("SEED", "4242")), "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
        s = app.session; s.stop()
        class WS:
            def __init__(self): self.out = []
            def send_json(self, m): self.out.append(m)
            def send_text(self, t): self.out.append(json.loads(t)) if t[:1] == "{" else None
        ws = WS(); conn = app.connect(ws); s._handle(conn, {"t": "join", "mature": True}); H = s.hollow
        for _ in range(40): s._tick(0.05)
        hive = None
        for t in s.towns[:14]:
            hive = H.found_hive(t, random.Random(3), "archive", "large", gen=2)
            if hive: break
        ck(hive is not None and ECO.is_v2(hive), "a factory hive founded")
        devs = H.devices.devices_of(hive, "lexicon")
        ck(bool(devs), "the Well stands in it: %s" % [(d["a"], d["f"], d.get("hall"), d.get("deck")) for d in devs])
        dev = devs[0]; a = dev["a"]; p = s.player; p.body.immortal = True
        p.pos = [dev["stand"][0] + 0.5, dev["stand"][1] + 0.01, dev["stand"][2] + 0.5]
        cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
        for f in ("request", "wait_chunk"):
            for dx in range(-3, 4):
                for dz in range(-3, 4): getattr(s.world, f)(cx + dx, cz + dz, *((60,) if f == "wait_chunk" else ()))
        for _ in range(60): s._tick(0.05)
        ck(s.world.get(*a) == B.HOLLOW_DEVICE.get("lexicon"), "its anchor is in the world")
        LG.hoard_add(hive, [{"k": k, "n": 1, "owner": "x%d" % i, "from": "a kitchen"} for i in range(8) for k in ("bread", "iron_knife", "bandage", "gem_ruby")], "haul")
        dev = TS._free_device(s, H, hive, "lexicon")
        n = TS._woman_at(s, H, list(p.pos), random.Random(5), "w"); ck(bool(H.devices.put(n, hive, dev, 0)), "she is seated")
        sess = n.d["ahold"].get("end_t")
        for _ in range(1100): s._tick(0.05)
        st = dev["st"]; pr = dev["proc"]
        ck(abs(n.pos[0] - dev["body"][0][0]) < .05 and abs(n.pos[1] - dev["body"][0][1]) < .05, "she sits where the pose has her: %s" % [round(x, 2) for x in n.pos])
        ck(n.d["med"]["hoarse"] > 0.05, "a real 55 s: hoarse %.3f, mode %s" % (n.d["med"]["hoarse"], (getattr(n, "ahold_rt", None) or {}).get("cm")))
        ck(st["q"] > 0 and pr.get("n", 0) >= 0, "the tray: %s, named %s, load %s, chores %s, drones near %d" % (st, pr.get("n"), pr.get("load"), dev.get("ch"), len(hive.get("aliens") or ())))
        ws.out.clear(); s._handle(conn, {"t": "hdev_open", "pos": a}); m = [x for x in ws.out if x.get("t") == "hdev_open"]
        ck(bool(m) and len(json.dumps(m[-1])) < 16384, "the panel opens (%d bytes)" % (len(json.dumps(m[-1])) if m else 0))
        s._handle(conn, {"t": "hdev_act", "pos": a, "a": "rest", "slot": 0}); s._tick(0.05)
        ck(pr.get("rest_until", 0) > H.now(), "the player rests her voice")
        away = [p.pos[0] + 900, p.pos[1] + 60, p.pos[2]]; p.pos = away; n0 = pr.get("n", 0); l0 = dict(hive["eco"]["study"].get("lexicon") or {})
        for _ in range(2400): s._tick(0.05)
        ck(dev["proc"].get("n", 0) > n0 and hive["eco"]["study"].get("lexicon"), "120 s away: named %s -> %s, lexicon %s -> %s, routed %s" % (n0, dev["proc"].get("n"), l0, hive["eco"]["study"].get("lexicon"), dev["proc"].get("tot")))
        j = json.loads(json.dumps(dev)); ck(j["proc"] == dev["proc"] and j["st"] == dev["st"], "its record saves as it is")
        bad = [e for e in errors._seen if "ollow" in str(e) or "exicon" in str(e)]; ck(not bad, "no errors: %s" % bad[:3])
    finally:
        try: app.unload()
        except Exception: pass
        writer.flush(); shutil.rmtree(data, ignore_errors=True)
    print("%d FAILED" % len(F) if F else "ALL OK"); sys.exit(bool(F))
if __name__ == '__main__':
    main()
