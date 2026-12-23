import sys
W = sys.argv[1].rstrip("/") + "/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()
for a, b in (('''  * days       a small, a medium''', '''  * arc        the spire is asked before its pile is spent on a bolt (a launch, a black start), the asking bounded; and
               whoever fills the pile is not shed with a launch planned;
  * days       a small, a medium'''), ('''# ====================================================================== four days alone
''', '''@guarded
def arc(seed=1):
    """A kind that keeps the spire's bolt answers may_arc(H, hive, dev, now): asked by the launch and the black start."""
    say, asked = {"arc": True}, []

    def may(self, H, hive, dev, now):
        asked.append(dev["id"])
        if say["arc"] == "boom":
            raise RuntimeError("a pile that breaks")
        return say["arc"]

    class Ships:
        def __init__(self):
            self.gone = []

        def launch(self, hive, plan):
            self.gone.append(plan)
            return {"id": "ship%d" % len(self.gone)}

    def ready():
        H, hive, dev = bench("tk_pile", 1, hooks={"may_arc": may}, makes={"charge": 0.125}, st={"on": 0}, shed=2)
        del asked[:]
        H.ships = Ships()
        H.s.npcs.index["p0"] = {"id": "p0", "alive": True, "hcaste": "pilot", "pos": [0.5, 60.0, 0.5], "first": "p0"}
        hive["units"].append("p0")
        hive["known"] = {"t1": {"x": 300, "z": 0}}
        hive["reach"], hive["eco"]["line"]["charge"] = 0.6, 1.0
        hive["eco"]["missions_v2"] = {"serum_need": 0.0, "launch_plan": {"t": H.now() - 1.0, "town": "t1"}}
        return H, hive, dev

    def dusk(H, hive, n):
        """n decisions from dusk on: which of them launched."""
        cs = C._cs(hive)
        return [C._launch_plan(H, hive, cs, H.now() + 30.0 * i) is not None for i in range(n)]
    try:
        H, hive, dev = ready()
        got = dusk(H, hive, 2)
        check(got == [True, False] and asked == [dev["id"]] and len(H.ships.gone) == 1
              and abs(ECO.level(hive, "charge") - 0.4) < 1e-6, "arc: the gallery says yes: the ship goes at once (%s)" % got)
        H, hive, dev = ready()
        say["arc"] = False
        first = dusk(H, hive, 1)
        held = dict(hive["eco"]["missions_v2"]["launch_plan"] or {})
        say["arc"] = True
        got = first + dusk(H, hive, 1)
        check(got == [False, True] and held.get("town") == "t1" and len(H.ships.gone) == 1,
              "arc: not now - nothing spent, nobody gone, and the next decision asks again and launches (%s)" % got)
        H, hive, dev = ready()
        say["arc"] = False
        got = dusk(H, hive, 6)
        check(not any(got) and len(asked) == ECO.ARC_TRIES and hive["eco"]["missions_v2"]["launch_plan"] is None
              and ECO.level(hive, "charge") == 1.0, "arc: told no %d times, tonight goes without a launch, the charge kept (asked %d "
              "times)" % (ECO.ARC_TRIES, len(asked)))
        H, hive, dev = ready()
        dev["st"]["on"] = False
        check(dusk(H, hive, 1) == [True] and not asked, "arc: a gallery that stands still is not asked")
        H, hive, dev = ready()
        say["arc"] = "boom"
        c0 = said()
        got, out = quiet(lambda: dusk(H, hive, 6))
        check(not any(got) and said() - c0 == ECO.ARC_TRIES and "tk_pile.may_arc" in out,
              "arc: a hook that breaks is a no, said and counted (%d)" % (said() - c0))

        # the black start: bounded too, but a dark deck is lit in the end
        def dark(H, hive):
            pw = hive["eco"]["power"]
            pw["failed"][1], pw["bank"][1], pw["fail_t"][1] = True, 0.0, H.now()
            return pw
        H, hive, dev = ready()
        say["arc"] = False
        pw = dark(H, hive)
        hive["eco"]["line"]["charge"] = 1.0
        got = [ECO.black_start(hive, 2, H.now() + 8.0 * i, by="w", H=H) for i in range(3)]
        check(got == [False, False, True] and not pw["failed"][1] and "arc_no" not in pw,
              "arc: a black start waits for the spire twice, and the third time lights the deck all the same (%s)" % got)
        H, hive, dev = ready()
        say["arc"] = True
        dark(H, hive)
        hive["eco"]["line"]["charge"] = 1.0
        check(ECO.black_start(hive, 2, H.now(), by="w", H=H) and asked == [dev["id"]], "arc: told yes, he strikes it at once")

        # not shed before a planned launch
        H, hive, dev = ready()
        sp = ECO.row("tk_pile")
        eco = hive["eco"]
        eco["t"] = H.now()
        bands = {}
        for name, plan in (("none", None), ("tomorrow", {"t": H.now() + 20 * GH}), ("tonight", {"t": H.now() + 5 * GH})):
            eco["missions_v2"]["launch_plan"] = plan
            bands[name] = ECO.eff_shed(hive, sp)
        check(bands == {"none": 2, "tomorrow": 2, "tonight": 3}, "arc: whoever fills the pile is shed with the herd's keepers, but "
              "not within %g game hours of a planned launch (%s)" % (ECO.LAUNCH_NEAR_H, bands))
        eco["missions_v2"]["launch_plan"] = {"t": "soon"}
        check(ECO.eff_shed(hive, sp) == 2, "arc: a plan that is no plan changes nothing")
    finally:
        unbench("tk_pile")


# ====================================================================== four days alone
'''), ('''stray, trays, hoard, called)
''', '''stray, trays, hoard, called, arc)
''')):
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
