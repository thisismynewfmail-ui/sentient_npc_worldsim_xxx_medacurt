"""Puts the demo kind into the running game without writing a file into the repository, and builds a stand-in hive with one
of it.  `import mount; m = mount.mount(); H, hive, dev = mount.stand(m)`.  HOLLOW_ROOT names the worktree (default: the preview)."""
import importlib
import importlib.util
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("HOLLOW_ROOT", "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next")
sys.dont_write_bytecode = True
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests"), HERE]

import hollowstand as HS                                      # noqa: E402  (tests/hollowstand.py)
from sentient.core import errors                              # noqa: E402
from sentient.hollow import (background as BG, captive_lines as CL, captive_mind as CM, devices as D, economy as ECO,   # noqa: E402
                             kindspec as KS, panel as P, panel_text as PT)

KEY = "demo"


def mount():
    """What `kspec.KINDS`, load_kinds() and klines.KINDS do at import for a kind of the repository, in the same order."""
    import kspec_demo
    KS.SPECS[KEY] = KS._K(**kspec_demo.ROW)                    # 1. the row, checked (live True: strictly)
    spec = importlib.util.spec_from_file_location("sentient.hollow.dev_demo", os.path.join(HERE, "dev_demo.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)                               # 2. the module: @register compiles the controls, KINDS[KEY]
    pkg = types.ModuleType("demo_klines")
    pkg.__path__, pkg.KINDS = [], (KEY,)
    sys.modules["demo_klines"], sys.modules["demo_klines." + KEY] = pkg, importlib.import_module("klines_demo")
    CM.load_minds((KEY,))                                      # 3. the mind's tables, then the words, in this order
    for loader in (CL, CM, PT):
        loader.load_klines(package="demo_klines", kinds=(KEY,))
    return mod


def stand(near=True, power=1.0, others=(), spec=None):
    """A small v2 hive that holds one Pulse Bench made by the real Devices.make from a layout spec (sc: a cell a place)."""
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=others)
    s = {"kind": KEY, "id": "dm0", "a": [0, 0, 0], "f": 0, "stand": [0, 0, -2], "room": "sanguine", "deck": 2, "hall": "sanguine",
         "slots": 2, "sc": [[-1, 0, 0, 0], [1, 0, 0, 0]], "var": 0}
    dev = H.devices.make(hive, dict(s, **(spec or {})), lambda x, y, z: (x + 20, y + 20, z + 20), 0)
    hive["devices"][dev["id"]] = dev
    H.devices.index_hive(hive)
    hive["eco"]["power"]["bank"] = [power] * 3
    hive["eco"]["power"]["band"] = [ECO.band_of(power)] * 3
    if near:
        H.s.player.pos = [21.5, 20.0, 18.5]
    return H, hive, dev


def person(H, nid, world=True, **kw):
    """A made-up adult; world=True: in the world (HS.woman alone leaves her out of npcs.active)."""
    n = HS.woman(H, nid, **kw)
    if world:
        H.s.npcs.active[nid] = n
    return n


def ticks(H, real, scale=1.0, work=True, hive=None):
    """`real` seconds of the server: 20 ticks a second, the clock at `scale`, everyone held updated, the devices worked once a
    clock-10 s.  (HS.run moves tick_n by 1 a step: real-time floors hardly move under it.)"""
    H.s.clock.scale, acc = scale, 0.0
    for _ in range(int(round(real * 20))):
        H.s.tick_n += 1
        H.s.clock.t += 0.05 * scale
        acc += 0.05 * scale
        for n in list(H.s.npcs.active.values()):
            if n.d.get("ahold"):
                H.devices.update_held(n, 0.05, 0.05 * scale / 50.0, H.now())
        if work and acc >= max(10.0, 0.05 * scale):
            for h in H.hives.values():
                H.devices.work(h, acc, H.now())
            acc = 0.0
    if work and acc:
        for h in H.hives.values():
            H.devices.work(h, acc, H.now())


def leave(H, n):
    """Out of the world as the game does it: her record written, the index mirror brought up to it, the NPC gone."""
    sm = H.s.npcs.index[n.id]
    sm["med"] = dict(n.d.get("med") or {})
    sm["needs"] = {k: getattr(n.body, k) for k in ("hunger", "thirst", "energy")}
    H.s.npcs._write(n.to_json())
    H.s.npcs.active.pop(n.id, None)
    H.devices.held.discard(n.id)


def come(H, nid):
    """Back into the world (npcs.activate's part that matters here): a new NPC from the record, the index's needs on her body."""
    from sentient.life.npc import NPC
    n = NPC(H.s.npcs.load_record(nid))
    for k, v in (H.s.npcs.index[nid].get("needs") or {}).items():
        setattr(n.body, k, v)
    n.state, n.next_perceive = "active", 1e18
    H.s.npcs.active[nid] = n
    return n


def halted():
    """A Demo that does nothing: swapped into KINDS while a twin runs (same seed: the difference is the procedure's)."""
    base = D.KINDS[KEY]

    class Halted(type(base)):
        def tick(self, *a, **k):
            return []
        ease = tick

        def bg(self, *a, **k):
            return None

        def work(self, *a, **k):
            return False
    return Halted()


def press(H, dev, verb, tab, slot=None, arg=None, hold=0.0):
    """The player's hand on a verb, through the real door: the panel opened on its tab (only what is on it is offered: held,
    machine, hive, tamper), the verb pressed - or held for `hold` real seconds."""
    conn, a = "conn", list(dev["a"])
    H.devices.on_message(conn, {"t": "hdev_open", "pos": a, "focus": slot, "tab": tab})
    msg = {"t": "hdev_act", "pos": a, "a": verb, "slot": slot, "rid": 1}
    if hold:
        H.devices.on_message(conn, dict(msg, ph="down"))
        ticks(H, hold + 0.2, 1.0, work=False)
        msg.update(ph="up", rid=2)
    elif arg is not None:
        msg["arg"] = arg
    H.devices.on_message(conn, msg)
    got = [m for c, m in H.s.sent if isinstance(m, dict) and m.get("t") == "hdev_result"]
    return (got[-1].get("code"), got[-1].get("text")) if got else ("no answer", None)
