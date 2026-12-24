"""Scratch validation of the map's worked example (dev_still) against a COPY of the package (never the repo)."""
import json, math, os, random, sys, types
SIM = "/tmp/claude-0/s/700943689241/scratchpad/factory/sim"
sys.path.insert(0, SIM)
sys.dont_write_bytecode = True
FAILS = []
def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)

from sentient.world import blocks as B
from sentient.hollow import devices as D
from sentient.hollow import dev_still as S
from sentient.hollow import dev_cradle as DC
from sentient.life.memory import GAME_HOUR, GAME_DAY
from sentient.life.npc import make_npc, NPC
import sentient.hollow as HL
check(B.HOLLOW_DEVICE.get("still") == 485 and B.DEVICE_KIND.get(485) == "still" and B.NUM_BLOCKS == 486, "block appended at id 485")
K = D.KINDS.get("still")
check(isinstance(K, S.Still) and K.needs_power and K.med_drift, "the full kind registered over the bones")
check(K.st0({"slots": 1}) == {"on": True, "flow": 0.0, "salt": 0.0}, "st0 on a bare dict")

class App:
    def __init__(self): self.sent = []
    def broadcast(self, m): self.sent.append(m)
class Clock:
    def __init__(self): self.t, self.scale = 5000.0, 1.0
class NPCs:
    def __init__(self): self.active, self.index, self.records = {}, {}, {}
    def load_record(self, nid): return json.loads(json.dumps(self.records.get(nid))) if nid in self.records else None
    def _write(self, d): self.records[d["id"]] = json.loads(json.dumps(d))
    def say(self, n, t): pass
    def _death(self, n, why): FAILS.append("death: %s" % why)
class Logi:
    def __init__(self): self.stored, self.lined = [], []
    def store(self, hive, items): self.stored.extend(items)
    def drop_on_line(self, hive, item, near): self.lined.append((item, near)); return True
class Player:
    def __init__(self): self.id, self.pos = "p1", [0.0, 61.0, 0.0]
class Sess:
    def __init__(self):
        self.app, self.clock, self.npcs, self.player = App(), Clock(), NPCs(), Player()
        self.tick_n, self.sent, self.chunk_hooks = 0, [], []
        self.world = types.SimpleNamespace(get=lambda *a: None, update_tile=lambda *a, **k: None)
    def send(self, conn, m): self.sent.append(m)
class FH:
    def __init__(self):
        self.s = Sess(); self.hives = {}; self.logi = Logi(); self.events = []
        self.devices = D.Devices(self)
    def now(self): return self.s.clock.t
    def log(self, *a, **k): pass
    def deposit(self, hive, items, money=0.0, why=""): self.logi.store(hive, items)
    def units_of(self, hive, caste=None): return ["w1"] if caste == "wright" else []
H = FH()
hive = {"id": "h1", "name": "the hive", "x": 0, "y": 60, "z": 0, "rot": 0, "devices": {}, "captives": [], "units": ["w1"],
        "power": 1.0, "alarm": 0.0, "lumen": 0, "stats": {}}
H.hives["h1"] = hive
spec = {"kind": "still", "a": [3, -14, 5], "f": 2, "stand": [3, -14, 6], "room": "hall", "id": "still:1", "slots": 1}
dev = H.devices.make(hive, spec, lambda x, y, z: (x, 60 + y, z), 0)
hive["devices"][dev["id"]] = dev
H.devices.index_hive(hive)
check(dev["st"] == {"on": True, "flow": 0.0, "salt": 0.0} and len(dev["body"]) == 1, "Devices.make builds the record %s" % dev["body"])

d = make_npc(random.Random(3), "c1", None, None, sex="f", age=30.0)
n = NPC(d)
ah = {"dev": dev["id"], "kind": "still", "slot": 0, "by": "a1", "hive": "h1", "t": H.now(), "last": H.now(), "how": "keeper",
      "at": dev["body"][0][:3], "yaw": dev["body"][0][3], "m": "enter"}
n.d["ahold"] = ah
n.d["taken"] = {"hive": "h1", "stage": "held"}
n.d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0}
dev["occ"][0] = n.id
H.s.npcs.active[n.id] = n
H.s.npcs.index[n.id] = {"id": n.id, "alive": True, "sex": "f", "age": 30.0, "med": dict(n.d["med"]), "ax": "captive",
                         "taken": {"hive": "h1", "stage": "held", "dev": dev["id"], "slot": 0}}
K.on_enter(H, hive, dev, 0, n, ah, H.now())
rt = {"ev": []}
evs = []
mx_thirst = 0.0
for i in range(int(20 * GAME_HOUR)):              # 20 game hours, a real second at a time, the framework's body step too
    H.s.clock.t += 1.0
    H.s.tick_n += 20
    D.Devices._body(H.devices, n, K, hive, dev, ah, rt, 1.0, H.now())
    evs += K.tick(H, hive, dev, 0, n, ah, 1.0, H.now()) or []
    H.s.npcs.index[n.id]["med"] = dict(n.d["med"])
    mx_thirst = max(mx_thirst, n.body.thirst)
    if i % 50 == 0:
        if K.work(H, hive, dev, 50.0, H.now()):
            H.devices.touch(dev)
salt = n.d["med"]["salt"]
check(0.69 <= salt <= 0.7 + 1e-12, "salt rises to its cap and never past it (%.4f; drift holds it a hair under)" % salt)
check(mx_thirst <= D.FED_MAX + 0.01 and n.alive, "fed: thirst held under FED_MAX through the framework's body step (max %.3f)" % mx_thirst)
check("dizzy" in evs and n.body.parts["neck"]["pain"] >= 0.05 + 0.2 * 0.7 - 0.01, "a 'dizzy' event; the neck aches (%.2f)" % n.body.parts["neck"]["pain"])
K.work(H, hive, dev, 50.0, H.now())
made = len(H.logi.lined)
check(made >= 7 and hive["lumen"] == made and dev["out"] == made, "cells to the line, counted (%d: the cap, plus what drift lets it draw again)" % made)
check(dev["st"]["flow"] == 0.0 or dev["st"]["flow"] >= 0, "st.flow sane %s" % dev["st"])
# background: a game day in one step == 1200 one-second steps
sm1 = {"med": {"salt": 0.0, "plasma": 0.3}}; sm2 = {"med": {"salt": 0.0, "plasma": 0.3}}
dv1 = dict(dev, proc={}, held_t=None); dv2 = dict(dev, proc={}, held_t=None)
K.bg(H, hive, dv1, 0, "x", sm1, GAME_DAY * 0.2, H.now())
for _ in range(int(GAME_DAY * 0.2)):
    K.bg(H, hive, dv2, 0, "x", sm2, 1.0, H.now())
check(abs(sm1["med"]["salt"] - sm2["med"]["salt"]) < 1e-4 and abs(sm1["med"]["plasma"] - sm2["med"]["plasma"]) < 1e-4,
      "bg: one big step lands where many small ones do (salt %.4f / %.4f)" % (sm1["med"]["salt"], sm2["med"]["salt"]))
# recovery outside and in a cradle
m = {"salt": 0.6}; DC.drift(m, 24.0); m2 = {"salt": 0.6}; DC.drift(m2, 24.0, DC.IN_CRADLE)
check(abs(m["salt"] - 0.3) < 1e-6 and abs(m2["salt"] - 0.0) < 1e-6, "salt recovers: -0.3/day outside, -0.9/day in a cradle")
check("salt" not in DC.OUT_BODY or DC.OUT_BODY["salt"] == -0.3, "OUT_BODY follows OUT")
# panel
acts = K.actions(H, hive, dev, "p1")
check([a["a"] for a in acts] == ["halt"] and acts[0]["enabled"], "panel: halt only")
check(K.act(H, hive, dev, "increase", 0, "p1", None) is False and dev["st"]["on"] is True, "act refuses anything else")
check(K.act(H, hive, dev, "halt", 0, "p1", {"ws": None}) is True and dev["st"]["on"] is False, "halt stops it")
salt0 = n.d["med"]["salt"]; n.d["med"]["salt"] = 0.2
evs2 = K.tick(H, hive, dev, 0, n, ah, 50.0, H.now() + 50)
check(n.d["med"]["salt"] <= 0.2 + 1e-9, "halted: nothing drawn")
check(not K.actions(H, hive, dev, "p1")[0]["enabled"], "halted: the action is off")
check(S.restart(H, hive, dev, "w1") is True and dev["st"]["on"] is True, "the hive restarts it")
K.act(H, hive, dev, "halt", 0, "p1", None)
H.s.player.pos = [500.0, 61.0, 500.0]
H.s.clock.t += S.HALT_WAIT + 1
K.work(H, hive, dev, 1.0, H.now())
check(dev["st"]["on"] is True, "unseen, a Wright restarts it after the wait")
check(K.clean_cfg({"glow": "#AABBCC", "x": 1}, {}) == {"glow": "#aabbcc"}, "clean_cfg (fields called with H=None)")
check(set(K.vitals(H, dev, 0, n, None)) == {"salt"} and set(K.snap(H, dev, 0, n, ah)) == {"flow"}, "vitals {salt}, snap {flow}")
spec_ = H.devices.panel_spec(hive, dev, "p1")
check(spec_["t"] == "hdev_open" and spec_["occ"][0]["vit"].get("salt") is not None and [a["a"] for a in spec_["actions"]] == ["free", "halt"],
      "panel_spec end to end: vit has salt, actions %s" % [a["a"] for a in spec_["actions"]])
json.dumps(hive)
check(True, "the hive record (device included) is JSON-safe")
# the word scan of tests/test_hollow.py over the new module's strings
sys.path.insert(0, "/home/user/sentient_npc_worldsim_xxx_medacurt/tests")
import ast, re
FORBIDDEN = ("sex", "sexual", "naked", "nude", "nudity", "breast", "nipple", "genital", "erotic", "aroused", "arousal",
             "orgasm", "lust", "seduc", "undress", "strip her", "lewd", "fondl", "grope", "rape", "molest", "intercourse",
             "breed", "pregnan", "womb", "ovar", "fertil", "lingerie", "panties", "thong")
bad = []
for fn in ("dev_still.py", "dev_basic.py"):
    tree = ast.parse(open(os.path.join(SIM, "sentient/hollow", fn), encoding="utf-8").read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            low = node.value.lower()
            if len(low) < 4 or low.isidentifier():
                continue
            bad += [(fn, w) for w in FORBIDDEN if re.search(r"\b" + re.escape(w), low)]
check(not bad, "word scan clean %s" % bad)
print("FAILS:", FAILS)
