"""The last claims of the section that no other script proves."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import BG, CM, D, ECO, HS, KS, P, errors
mod = M.mount(); k = D.KINDS["demo"]
print("a. what session_done emptied is refilled by the tick of the part before the end, and given back by ease:")
H, hive, dev = M.stand(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); n.body.blood *= .9; M.ticks(H, 1.3, 1.0, work=False)
seen = []; base = type(k)
class Spy(base):
    def session_done(self, H, hive, dev, slot, nid, n, sm, now): r = base.session_done(self, H, hive, dev, slot, nid, n, sm, now); seen.append(("after session_done", round(self.loop(dev, slot, nid)["ml"], 2))); return r
    def tick(self, H, hive, dev, slot, n, ah, dtc, now): r = base.tick(self, H, hive, dev, slot, n, ah, dtc, now); seen.append(("after tick %.2f" % dtc, round(self.loop(dev, slot, n.id)["ml"], 2))); return r
    def ease(self, H, hive, dev, slot, n, ah, dtc, now): r = base.ease(self, H, hive, dev, slot, n, ah, dtc, now); seen.append(("after ease %.2f" % dtc, round(self.loop(dev, slot, n.id)["ml"], 2))); return r
D.KINDS["demo"] = Spy(); e = H.now() + 0.4; n.d["ahold"]["end_t"] = H.s.npcs.index["w"]["taken"]["end_t"] = e; M.ticks(H, 1.05, 1.0, work=False); D.KINDS["demo"] = k; print("  ", seen)
print("b. vals and snap keys with and without a place:", sorted(k.vals(H, hive, dev, None, None, None)), sorted(k.vals(H, hive, dev, 0, n, None)), k.snap(H, dev, 0, n, n.d["ahold"]))
print("c. the allocator's dev:", [sorted(x) for x in __import__("sentient.hollow.cantor", fromlist=["x"])._devices_snap(H, hive)][:1])
print("d. a tuple and an int key through a save:", __import__("json").loads(__import__("json").dumps({"proc": {"t": (1, 2), 3: "x"}})))
print("e. rules out of the world:", {r[0][0]: KS.compile_rule(r)({"med": {"strain": .1}, "body": None, "mind": None, "ah": None}) for r in ([["body.energy", ">", 0.0]], [["mind.fear", ">=", 0.0]], [["med.strain", "<", 0.3]], [["ah.end_t", ">", 0]], [["ah.ease", "is", False]])})
row = dict(__import__("kspec_demo").ROW)
for what, ch in (("no session", {"session": None}), ("a stray field", {"colour": 1}), ("an exit to nobody", {"exit": [([["med.strain", ">=", .4]], ("nowhere",), "x")]}), ("three poses for two places", {"pose": ("demo",) * 3}),
                 ("a chore on a foreign st key", {"chores": [dict(row["chores"][0], when=[["dev.st.nope", "is", True]])]}), ("free not a release", {"verbs": dict(row["verbs"], free="care")}), ("no alien name", {"alien": None}), ("an unknown resource", {"makes": {"gold": 1.0}})):
    try: KS._K(**dict(row, **ch)); print("f. %-28s passes _K" % what)
    except ValueError as x: print("f. %-28s %s" % (what, str(x)[:150]))
print(errors.counts(), dict(D.GUARDED))
