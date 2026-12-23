"""Verifier fuzz (new seeds): panel messages with real verbs, real phases, junk args/slots/phases mixed, every stand-in
kind; after each message: no exception reported, nobody put in, no continuing occupant's exposure up, no dial moved
against its way, every hdev_result code one of the fifteen, the act's text a string."""
import os, sys, json, random, math
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM, T = TP.P, TP.DV, TP.PM, TP.T
from sentient.items import items as I
SEED = int(os.environ.get("FUZZ_SEED", "0") or 0) or random.randrange(1, 10 ** 9)
print("FUZZ_SEED", SEED)
rng = random.Random(SEED)
junk = [None, True, False, 0, 1, 2, -1, 0.5, 1e308, -1e308, float("nan"), float("inf"), "", "x" * 300, "help", "hope",
        "gov", "grip", "pace", "warm", [], [None], [0, 1, 2], [2, 1, 0], ["gov", 0.6], ["grip", 0.3], ["pace", 0.5],
        ["warm", 36.9], ["warm", 40.0], ["gov", 2.0], ["gov", float("nan")], [0.5, 0.5], {}, {"a": 1}, [[True] * 6] * 3,
        "b:h1:1", 2 ** 70, "0", 3, 9, [True, False] * 9]
reports = []
orig = P.errors.report
P.errors.report = lambda *a, **kw: reports.append(a)
bad = []
codes = set()
r = TP.Rig()
H = r.H
for n in r.women.values():
    pass
H.s.player.inv.add(I.make("hive_sigil", 1))
H.s.player.inv.add(I.make("chitin_plate", 2))
r.hive["census"] = {"b:h1:1": {"nid": "w_tk_lab_0", "dev": r.dev["tk_lab"]["id"], "pos": [1, 60, 1], "t": 10.0},
                    "b:h1:2": {"nid": "w_orrery_0", "pos": [1, 60, 1], "t": 10.0}}
conn = TP.Conn("fz")
devs = list(r.dev.values())

def snap():
    out = {}
    for dev in devs:
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                out[(dev["id"], i)] = (nid, P.exposure(H, r.hive, dev, i))
    dials = {}
    for dev in devs:
        C = P.compiled(dev["kind"])
        for d in C.dials.values():
            for i in ([None] if d.on != "slot" else range(int(dev.get("slots", 1)))):
                dials[(dev["id"], d.p, i)] = (d.dir, P.dial_value(dev, d, i))
    occ = {dev["id"]: list(dev.get("occ") or ()) for dev in devs}
    return out, dials, occ

N = int(os.environ.get("FUZZ_N", "4000"))
for i in range(N):
    dev = rng.choice(devs)
    r.near(dev)
    if i % 7 == 0:
        TP.open_panel(H, conn, dev, focus=rng.choice([0, 1, 2, None, 9]), tab=rng.choice(["held", "tamper", "machine", "hive", "find"]))
    off = TP.offers(H, conn)
    m = {"t": rng.choice(["hdev_act"] * 6 + ["hdev_focus", "hdev_find", "hdev_cfg", "hdev_preset", "hdev_open"]),
         "pos": list(dev["a"]), "rid": i}
    if m["t"] == "hdev_act":
        if off is not None and off.entries and rng.random() < 0.7:
            (a, place), ao = rng.choice(sorted(off.entries.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))))
            m["a"], m["slot"] = a, place if rng.random() < 0.85 else rng.choice(junk)
        else:
            m["a"] = rng.choice(["clamp", "ret", "withdraw", "free", "dial", "override", "ov_open", "ov_push", "pick",
                                 "seal", "catch", "drum", "set", "speak", "tap", "soothe", "hum", "step1", "step2",
                                 "prise", "cap", "feed", "cell", "bleed", "latch", "take", "sigil", "tangle", "scuff",
                                 "dim", "silence", "spouts", "jam_open", "tier0", "restart", "unjam", "drain_more"])
            m["slot"] = rng.choice([0, 1, 2, None] + junk[:6])
        m["ph"] = rng.choice(["tap", "tap", "down", "up", "cancel"] + ([rng.choice(junk)] if rng.random() < 0.1 else []))
        if rng.random() < 0.6:
            m["arg"] = rng.choice(junk)
    elif m["t"] == "hdev_focus":
        m["slot"], m["tab"] = rng.choice([0, 1, 2, None] + junk[:8]), rng.choice(["held", "tamper", "machine", 5, None])
    elif m["t"] == "hdev_find":
        m["q"], m["by"], m["page"] = rng.choice(["ma", "Ash", "x", "", "  ", "\x00", "é", None, 5] + junk[:4]), \
            rng.choice(["name", "town", "kin", "x", None]), rng.choice([0, 1, -1, 1e9, None, "2"])
    elif m["t"] == "hdev_cfg":
        m["cfg"] = rng.choice([{"lk_pulse": 99}, {"lk_hue": "#00ff00"}, {"x": 1}, {str(k): k for k in range(40)}, None, []])
    elif m["t"] == "hdev_preset":
        m["op"], m["name"] = rng.choice(["load", "save", "delete", "reset", "x"]), rng.choice(["Hive", "Mine", "", None, "a" * 30])
    if rng.random() < 0.05:
        H.s.tick_n += rng.choice([2, 10, 20, 40, 60, 700])
    if rng.random() < 0.02:
        H.s.clock.t += rng.choice([1, 10, 60, 6])
    s0 = snap()
    n0 = len(H.s.sent)
    try:
        P.on_message(r.D, conn, m)
        if rng.random() < 0.1:
            P.tick_live(r.D, force=True)
    except Exception as e:
        reports.append(("escaped", repr(e), m))
    s1 = snap()
    for x in H.s.sent[n0:]:
        mm = x[1]
        if mm.get("t") == "hdev_result":
            codes.add(mm["code"])
            if mm["code"] not in T.RESULT or not isinstance(mm.get("text"), str):
                bad.append(("code", mm))
    for key, (nid, e0) in s0[0].items():
        if key in s1[0] and s1[0][key][0] == nid:
            e1 = s1[0][key][1]
            for comp in set(e0) | set(e1):
                if e1.get(comp, 0.0) > e0.get(comp, 0.0) + 1e-6 * max(1.0, e0.get(comp, 0.0)) and comp not in ("held_s", "held_after"):
                    bad.append(("exposure", key, comp, e0.get(comp), e1.get(comp), m))
    for key, (dr, v0) in s0[1].items():
        v1 = s1[1][key][1]
        if (dr < 0 and v1 > v0 + 1e-9) or (dr > 0 and v1 < v0 - 1e-9):
            bad.append(("dial", key, v0, v1, m))
    for did, o0 in s0[2].items():
        o1 = s1[2][did]
        for j, nid in enumerate(o1):
            if nid and (j >= len(o0) or o0[j] != nid):
                bad.append(("put in", did, j, m))
P.errors.report = orig
print("messages", N, "codes seen", sorted(codes))
print("reports", len(reports), reports[:3])
print("bad", len(bad), bad[:5])
print("monotone", {k: v for k, v in P.MONOTONE.items()})
