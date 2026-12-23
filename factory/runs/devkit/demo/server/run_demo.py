"""The Pulse Bench lives: put, ticked near and far beside a halted twin, eased, its session run out, let out by every way there
is in and out of the world, saved and loaded, mended.      PYTHONDONTWRITEBYTECODE=1 python3 -B run_demo.py      (about 5 s)"""
import json
import random
import sys
import time

import mount as M
from mount import CM, D, ECO, HS, KS, P, errors

BAD = []
T0 = time.time()
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)


def check(ok, what):
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        BAD.append(what)


def near(a, b, tol):
    return abs(a - b) <= tol


mod = M.mount()
KEY, k = M.KEY, D.KINDS[M.KEY]
row = KS.SPECS[KEY]

# ---------------------------------------------------------------- 1. the row, the class, the compiled table
import kspec_demo                                              # noqa: E402
again = KS._K(**kspec_demo.ROW)
check(row["live"] and {f: row[f] for f in again} == again, "the row passes the strict check, and the table compiled by @register left it as written "
      "(verbs %s, effects %s)" % (row["verbs"], row["effects"]))
from sentient.hollow import dev_basic as DB                    # noqa: E402
check(all(getattr(type(k), a) == row[a] for a in DB.ROW_ATTRS) and
      all(getattr(type(k), a) == row["body"][a] for a in DB.BODY_ATTRS if a in row["body"]), "the class is its row's copy")
check(getattr(type(k).bg, "_session", False), "bg is wrapped by the session clock")

# ---------------------------------------------------------------- 2. a put
H, hive, dev = M.stand()
girl, man = M.person(H, "g", age=17.9), M.person(H, "m", sex="m")
check(H.devices.put(girl, dev["id"]) == H.devices.put(man, dev["id"]) == "not an adult woman", "17.9 years and a man refused")
n = M.person(H, "w1", seed=3)
why = H.devices.put(n, dev["id"])
ah = n.d["ahold"]
check(why is None and dev["occ"] == ["w1", None] and ah["end_t"] == H.now() + 200, "put in: slot 0, her session ends in 4 game hours (200 clock s)")
check(ah["at"] == [19.5, 20 + mod.SEAT_H, 20.5] and dev["g"]["sc"][0][:3] == [-1, mod.SEAT_H, 0] and dev["looks"][0], "held on the seat of her own cell (sc), her look on the place")
check(H.devices.put(M.person(H, "w2"), dev["id"], slot=0) == "taken", "a taken place refused")
t = H.devices.tile(hive, dev)
check(set(t) == {"type", "kind", "dev", "v", "f", "occ", "pw", "st", "cfg"} and set(t["st"]) == set(row["st"]), "the tile: %s" % json.dumps(t))

# ---------------------------------------------------------------- 3. a game hour near, beside a halted twin
def hour(kind, scale, world=True):
    """One woman, one game hour of the bench; what moved."""
    keep, D.KINDS[KEY] = D.KINDS[KEY], kind
    try:
        random.seed(5)
        H, hive, dev = M.stand()
        n = M.person(H, "w", seed=3, world=world)
        assert (H.devices.put(n, dev["id"]) if world else HS.hold_out(H, hive, dev, n)) is None
        if world:
            M.ticks(H, 50.0 / scale, scale)
        else:
            H.s.clock.t += 50.0
            H.devices.work(hive, 50.0, H.now())
        med = n.d["med"] if world else H.s.npcs.index["w"]["med"]
        h = (n.d["ahold"]["last"] - n.d["ahold"]["t"]) / 50.0 if world else 1.0      # (the hours her ticks have covered)
        return {"h": h, "strain": med.get("strain", 0.0), "energy": n.body.energy, "blood": n.body.blood, "max": n.body.blood_max,
                "loop": (dev["proc"].get("loop") or [{}])[0].get("ml", 0.0) if dev["proc"].get("loop") else 0.0,
                "salt": dev.get("tray", {}).get("salt", 0.0), "anatomy": hive["eco"]["stock"].get("anatomy"), "med": med}
    finally:
        D.KINDS[KEY] = keep


for scale in (1.0, 40.0):
    a, z = hour(k, scale), hour(M.halted(), scale)
    check(near(a["strain"] - z["strain"], 0.04 * a["h"], .0005) and near(a["energy"] - z["energy"], -0.03 * a["h"], .0005) and
          near(a["loop"], 40, .01) and 0.3 < a["salt"] <= 0.5,
          "%.2f game hours at %gx against the twin: strain %+.4f, energy %+.4f, %.0f ml in the loop, salt %.3f"
          % (a["h"], scale, a["strain"] - z["strain"], a["energy"] - z["energy"], a["loop"], a["salt"]))

# ---------------------------------------------------------------- 4. far: one step of a day is a day of steps
def far(secs, step, **end):
    H, hive, dev = M.stand(near=False)
    n = M.person(H, "w", seed=3, world=False)
    HS.hold_out(H, hive, dev, n)
    for t in (H.s.npcs.index["w"]["taken"],):
        t.update(end)
    done = 0.0
    while done < secs:
        H.s.clock.t += step
        H.devices.work(hive, step, H.now())
        done += step
    sm = H.s.npcs.index["w"]
    return dict(sm["med"], salt=dev["tray"]["salt"] + 100 * ECO._fin(hive["eco"]["stats"].get("spill", {}).get("salt")), st=dict(dev["st"]))


one, many = far(150.0, 150.0), far(150.0, 1.0)
num = [f for f in one if isinstance(one[f], float) and not isinstance(one[f], bool)]
check(all(near(one[f], many[f], .002) for f in num), "out of the world 150 s in one step == 150 steps: %s"
      % ", ".join("%s %.4f/%.4f" % (f, one[f], many[f]) for f in num if f not in ("mt", "bl_t")))

# ---------------------------------------------------------------- 5. chatty events: a clock floor and a real one
H, hive, dev = M.stand()
n = M.person(H, "w", seed=3)
H.devices.put(n, dev["id"])
n.d["med"]["strain"] = 0.4
n.d["ahold"]["end_t"] = H.s.npcs.index["w"]["taken"]["end_t"] = H.now() + 5000     # (both: the sooner of the two counts)
heard, on_ev = [], CM.tick
CM.tick = lambda H_, n_, h_, d_, k_, ah_, rt_, dtc_, now_, evs_: (heard.extend((e, H.s.tick_n * .05) for e in evs_), on_ev(H_, n_, h_, d_, k_, ah_, rt_, dtc_, now_, evs_))[1]
M.ticks(H, 60.0, 60.0)
CM.tick = on_ev
tally = [t for e, t in heard if e == "tally"]
check(len(tally) == 3 and all(b - a >= 20 for a, b in zip(tally, tally[1:])), "a real minute at 60x (72 game hours): %d tallies, %d stiff" % (len(tally), sum(e == "stiff" for e, _ in heard)))

# ---------------------------------------------------------------- 6. the vital floor's soft mark: eased
H, hive, dev = M.stand()
n = M.person(H, "w", seed=3)
H.devices.put(n, dev["id"])
M.ticks(H, 20.0, 1.0)
n.body.blood = n.body.blood_max * (1 - 0.37)
b0, s0 = n.body.blood, n.d["med"]["strain"]
M.ticks(H, 3.0, 1.0)
check(n.d["ahold"]["ease"] == "blood" and dev["proc"]["loop"][0]["ml"] == 0 and n.body.blood > b0 + 38, "37 %% blood loss: eased (ah.ease %r), the loop's 40 ml back in her" % n.d["ahold"]["ease"])
s1, salt = n.d["med"]["strain"], dev["tray"]["salt"]
M.ticks(H, 5.0, 1.0)
check(n.d["med"]["strain"] == s1 and dev["tray"]["salt"] == salt, "eased: no strain, nothing made")

# ---------------------------------------------------------------- 7. her session's end, near and far
H, hive, dev = M.stand()
n = M.person(H, "w", seed=3)
o = M.person(H, "o", seed=4, world=False)
H.devices.put(n, dev["id"])
HS.hold_out(H, hive, dev, o)
end, sm = n.d["ahold"]["end_t"], H.s.npcs.index["o"]
M.ticks(H, (end - H.now()) / 5 + 2.2, 5.0)
check(n.d["ahold"].get("sdone") and sm["taken"].get("sdone") and [r["ml"] for r in dev["proc"]["loop"]] == [0, 0] and dev["occ"] == ["w", "o"],
      "%.0f s past end_t: session_done once in either world, both loops empty, both women still held" % (H.now() - end))
at_end = (n.d["med"]["strain"], sm["med"]["strain"], dev["tray"]["salt"])
M.ticks(H, 1.2, 5.0)
check((n.d["med"]["strain"], sm["med"]["strain"], dev["tray"]["salt"]) == at_end and near(at_end[0], 0.16, .001) and near(at_end[1], 0.16, .001),
      "nothing more is done to them (strain %.4f and %.4f: four game hours), nothing made of them" % at_end[:2])
M.ticks(H, 3.0, 5.0)
check(dev["occ"] == [None, None] and not n.d.get("ahold") and "end_t" not in sm["taken"], "no move by end + 25 clock s: both set down at the stand (\"bound\")")


# ---------------------------------------------------------------- 8. every way out, near and far
def out(way, world):
    H, hive, dev = M.stand(others=("cradle",))
    n = M.person(H, "w", seed=3, world=world)
    dv, sm = H.devices, H.s.npcs.index["w"]
    if world:
        dv.put(n, dev["id"])
        n.body.blood = 0.9 * n.body.blood_max
        M.ticks(H, 1.2, 20.0)
    else:
        HS.hold_out(H, hive, dev, n)
        mod.blood_mark(sm["med"], 0.1, H.now(), n.body.blood_max)
        H.s.clock.t += 20.0
        dv.work(hive, 20.0, H.now())
    held, mark, b0, l0 = dev["proc"]["loop"][0]["ml"], D.body_mark(n.body), n.body.blood, mod.blood_now(sm["med"], H.now())
    if way == "transfer":
        cradle = next(d for d in hive["devices"].values() if d["kind"] == "cradle")
        why = dv.transfer(n, cradle["id"], by="hive") if world else dv.put_record("w", cradle["id"], by="hive")
        assert why is None, why
    elif way == "power":
        dv.power_fail(hive)
    elif world:
        dv.release(n, way, by="p")
    else:
        dv.release_record("w", way, by="p")
    got = n.body.blood - b0 if world else (l0 - mod.blood_now(sm["med"], H.now())) * n.body.blood_max
    worse = D.body_worse(mark, n.body) if world and way not in ("death", "transfer") else []     # (the cradle makes her drowsy)
    ok = held == 40 and near(got, 0 if way == "death" else held, .1) and dev["occ"][0] is None and dev["looks"][0] is None and not worse
    return ok, got


for world in (True, False):
    ways = ("freed", "rescued", "power", "gone", "transfer", "admin", "floor", "bound", "escape", "death")
    got = [(w,) + out(w, world) for w in ways]
    check(all(ok for _, ok, _ in got), "every way out %s: the 40 ml back (%s), the place and its look empty, her body no worse"
          % ("in the world" if world else "out of it", ", ".join("%s %.0f" % (w, g) for w, _, g in got)))

# ---------------------------------------------------------------- 9. saved, loaded; away and back
def stay_or_go(go):
    H, hive, dev = M.stand()
    n = M.person(H, "w", seed=3)
    H.devices.put(n, dev["id"])
    M.ticks(H, 2.4, 10.0)
    if not go:
        M.ticks(H, 100.0 / 10 + 1.2, 10.0)
        return n, dev, hive, H
    M.leave(H, n)
    saved = json.dumps([hive, H.s.npcs.index["w"], H.s.npcs.load_record("w")])              # (the save: all of it plain JSON)
    hive2, sm, rec = json.loads(saved)
    H.hives[hive["id"]], H.s.npcs.index["w"] = hive2, sm
    H.devices.index_hive(hive2)
    dev2 = hive2["devices"][dev["id"]]
    check(dev2 == dev and k.loop(dev2, 0, "w")["ml"] == 40.0, "the hive, the index and her record through JSON: the same device, her loop full")
    for _ in range(10):
        H.s.clock.t += 10.0
        H.devices.work(hive2, 10.0, H.now())
    w = M.come(H, "w")
    M.ticks(H, 1.2, 10.0)
    return w, dev2, hive2, H


w0, _, _, _ = stay_or_go(False)
w, dev2, hive2, H = stay_or_go(True)
m0, m1 = w0.d["med"], w.d["med"]
check(near(m0["strain"], m1["strain"], .002) and near(w0.body.energy, w.body.energy, .01) and near(w0.body.blood, w.body.blood, 5),
      "two game hours away == two spent in sight: strain %.4f / %.4f, energy %.3f / %.3f, blood %.0f / %.0f ml"
      % (m1["strain"], m0["strain"], w.body.energy, w0.body.energy, w.body.blood, w0.body.blood))
s0 = w.d["med"]["strain"]
M.leave(H, w)                                                  # away for less than catch_up's 25 clock s
for _ in range(2):
    H.s.clock.t += 10.0
    H.devices.work(hive2, 10.0, H.now())
w = M.come(H, "w")
M.ticks(H, 1.2, 1.0, work=False)
check(near(w.d["med"]["strain"] - s0, 0.04 * 21 / 50, .001), "20 s away (no catch_up): the background's strain kept (%+.4f)" % (w.d["med"]["strain"] - s0))

# ---------------------------------------------------------------- 10. the player's hand, and the hive's
r = M.press(H, dev2, "dial", "machine", arg=["pace", 0.6]), M.press(H, dev2, "dial", "machine", arg=["pace", 0.9])
check(r[0][0] == "ok" and r[1][0] == "nothing" and P.dial(dev2, "pace") == 0.6, "the dial turned down to 0.6 (%r), never up again (%r)" % (r[0][1], r[1][1]))
r = M.press(H, dev2, "halt", "tamper")
s0 = w.d["med"]["strain"]
M.ticks(H, 5.0, 1.0)
check(r[0] == "ok" and not dev2["st"]["on"] and w.d["med"]["strain"] <= s0 and dev2["st"]["beat"] == 0.0 and hive2["alarm"] > 0 and "halt" in dev2["sab"],
      "halted at the panel (%r): nothing is done to her, the hive has heard it, its record is on the bench" % r[1])
chore = KS.compile_rule(row["chores"][0]["when"])
check(chore({"dev": dev2}) and not chore({"dev": M.stand()[2]}), "the restart chore is open on the halted bench, and not on a new one")
check(not k.restart(H, hive2, dev2, "p") and not k.restart(H, hive2, dev2, None) and k.restart(H, hive2, dev2, "hive") and dev2["st"]["on"],
      "restart: refused to the player and to nobody, done by the hive")
H_, hv, dv_ = M.stand()
o = M.person(H_, "o", seed=4, world=False)
HS.hold_out(H_, hv, dv_, o)
said, s0 = P.exposure(H_, hv, dv_, 0), H_.s.npcs.index["o"]["med"].get("strain", 0.0)
H_.s.clock.t += 220.0
H_.devices.work(hv, 220.0, H_.now())
check(near(said["strain"], H_.s.npcs.index["o"]["med"]["strain"] - s0, .1 * said["strain"]) and said["draw_ml"] == 40.0 and said["held_s"] == 200.0,
      "exposure said %s; her session did strain %.3f" % ({a: round(b, 3) for a, b in said.items()}, H_.s.npcs.index["o"]["med"]["strain"] - s0))

# ---------------------------------------------------------------- 11. mended: every med field back to normal
H.devices.release(w, "freed", by="p")
med = w.d["med"]
for _ in range(4):
    mod.drift(med, 24.0)                                       # (a game day: the beat's drift of a free woman, dev_cradle.OUT)
check(med["strain"] == 0.0 and near(med["bone"], 1.0, .001), "four days out of it: strain %.3f, bone %.3f" % (med["strain"], med["bone"]))

check(not D.GUARDED and not D.REFUSED and not D.MONOTONE and not errors.counts(), "no error, nothing guarded, nothing refused: %s %s %s %s"
      % (dict(D.GUARDED), dict(D.REFUSED), dict(D.MONOTONE), errors.counts()))
print("%s in %.1f s" % ("ALL OK" if not BAD else "%d FAILED" % len(BAD), time.time() - T0))
sys.exit(1 if BAD else 0)
