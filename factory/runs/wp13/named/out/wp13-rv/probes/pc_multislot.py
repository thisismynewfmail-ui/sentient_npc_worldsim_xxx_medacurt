"""PC (re-verify, focus 2): looks on a device of several places - every way in and out, each woman's look on her own
place only, never a neighbour's kept or published.  A 3-place dynamo (v1) and a 6-place stand-in kind (v2 hive).
Prints BAD lines and a summary.  Run from a worktree root."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.hollow import background as BG
from sentient.hollow.manager import HollowManager

bad = []
n_checks = 0


def expect(tag, H, hive, dev, who):
    """who: [nid | None] per slot - each place's look must be that woman's own (or None)."""
    global n_checks
    st = H.devices.state(hive, dev)
    for i, nid in enumerate(who):
        n_checks += 1
        want = None
        if nid:
            n = H.s.npcs.active.get(nid)
            want = D.look_of(n) if n is not None else (H.s.npcs.index.get(nid) or {}).get("hl")
        got_rec = (dev.get("looks") or [None] * 99)[i]
        got_lk = st["lk"][i]
        if dev["occ"][i] != nid:
            bad.append((tag, i, "occ", dev["occ"][i], nid))
        if got_lk != want or got_rec != want:
            bad.append((tag, i, "look", "rec=%s" % (got_rec and got_rec[-12:]), "lk=%s" % (got_lk and got_lk[-12:]),
                        "want=%s" % (want and want[-12:])))


def setup(kind="dynamo", slots=None, gen=1):
    H = HS.stand_h()
    hive = HS.v1_hive(H, hid="ms%s" % kind[:3], doctrine="labor")
    if gen == 2:
        hive["gen"] = 2
    dev = HS.device(H, hive, kind, i=1, a=[3, 46, 0], **({"slots": slots} if slots else {}))
    return H, hive, dev


def women(H, tag, k, seed0=10):
    return [HS.woman(H, "%s%d" % (tag, i), seed=seed0 + i) for i in range(k)]


# -- 1. put_record into every place (out of the world), then each way out of place 1 ------------------------------
for way in ("release_record", "heal_dead", "heal_gone", "work_dead", "bg_dead", "bare_write", "put_record_move"):
    H, hive, dev = setup()
    ws = women(H, "a" + way[:3], 3)
    for i, w in enumerate(ws):
        H.devices.put_record(w.id, dev["id"], i, by="a1")
    for w in ws:
        H.s.npcs.active.pop(w.id, None)
    expect("in:" + way, H, hive, dev, [w.id for w in ws])
    victim = ws[1].id
    if way == "release_record":
        H.devices.release_record(victim, "admin")
    elif way == "heal_dead":
        H.s.npcs.index[victim]["alive"] = False
        HollowManager._heal(H)
    elif way == "heal_gone":
        H.s.npcs.index.pop(victim)
        HollowManager._heal(H)
    elif way == "work_dead":
        H.s.npcs.index[victim]["alive"] = False
        H.devices.work(hive, 1.0, H.now())
    elif way == "bg_dead":
        H.s.npcs.index[victim]["alive"] = False
        dev["wt"] = H.now() - 10.0
        BG.work_one(H, hive, dev, H.now())
    elif way == "bare_write":
        dev["occ"][1] = None
    elif way == "put_record_move":
        other = HS.device(H, hive, "frame", i=2, a=[9, 46, 0])
        H.devices.put_record(victim, other["id"], 0, by="a1")
        expect("moved-to:" + way, H, hive, other, [victim])
    expect("out:" + way, H, hive, dev, [ws[0].id, None, ws[2].id])

# -- 2. in the world: put each (live), transfer within the device, release place 1, first touch over stale looks ----
H, hive, dev = setup()
ws = women(H, "b", 3, seed0=40)
for w in ws:
    H.s.npcs.active[w.id] = w
for i, w in enumerate(ws):
    why = H.devices.put(w, dev["id"], i, by="a1")
    if why:
        bad.append(("put", i, why))
expect("live put", H, hive, dev, [w.id for w in ws])
H.devices.release(ws[1], "admin")
expect("live release 1", H, hive, dev, [ws[0].id, None, ws[2].id])
why = H.devices.transfer(ws[2], dev["id"], 1, by="a1")          # place 2 -> place 1 within the same device
expect("transfer 2->1 (%s)" % why, H, hive, dev, [ws[0].id, ws[2].id, None])
# stale looks on every place (an old cache), then each woman's first touch
for i in range(3):
    D.Devices._look_slot(dev, i, "a:000000:000000:0:000000:0:000000:0:000000:150:0:1")
for w in (ws[0], ws[2]):
    w.ahold_rt = None
    H.devices._update_held(w, 0.1, H.now())
st = H.devices.state(hive, dev)
expect("first touch over stale looks", H, hive, dev, [ws[0].id, ws[2].id, None])

# -- 3. the index cache fill (a place filled where no look was written) per place ---------------------------------
H, hive, dev = setup()
ws = women(H, "c", 3, seed0=70)
for i, w in enumerate(ws):
    H.devices.put_record(w.id, dev["id"], i, by="a1")
for w in ws:
    H.s.npcs.active.pop(w.id, None)
dev.pop("looks", None)                                   # (an old record: occ written, no looks)
expect("cache fill per place", H, hive, dev, [w.id for w in ws])

# -- 4. a 6-place stand-in kind in a v2 hive: put_record into places 0..5, free 1 and 4 by _heal, refill 4 ----------
HS.standin_kind("tksix", slots=6, holds=True, pose="tksix", body={"posture": "standing"})
try:
    H, hive, dev = setup("tksix", slots=6, gen=2)
    ws = women(H, "d", 7, seed0=90)
    for i in range(6):
        H.devices.put_record(ws[i].id, dev["id"], i, by="a1")
    for w in ws:
        H.s.npcs.active.pop(w.id, None)
    H.s.npcs.index[ws[1].id]["alive"] = False
    H.s.npcs.index[ws[4].id]["alive"] = False
    HollowManager._heal(H)
    expect("6-place after heal", H, hive, dev, [ws[0].id, None, ws[2].id, ws[3].id, None, ws[5].id])
    H.devices.put_record(ws[6].id, dev["id"], 4, by="a1")
    expect("6-place refilled 4", H, hive, dev, [ws[0].id, None, ws[2].id, ws[3].id, ws[6].id, ws[5].id])
finally:
    HS.forget_kind("tksix")

for b in bad:
    print("BAD", b)
print("checks %d, bad %d" % (n_checks, len(bad)))
print("RESULT", "OK" if not bad else "BAD")
