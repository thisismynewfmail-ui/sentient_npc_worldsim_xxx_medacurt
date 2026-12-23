"""The Spark Gallery (docs/hollow-kinds/ignition.md; the plan's WP-D5.5, audit E3 and D3): four women on resin pedestals round
the spire, their hands on globes; the belt charges them, the spire keeps the charge, a launch or a black start spends it.

The settle makes the charge (row `makes`; eco_units weighs it), never this module.  work() reads the line, sees what was
drawn from it and lets the spire arc: only while no heart here is over HR_HOLD, never twice in ARC_GAP, never through anyone."""
# DRAFT by the first builder: it parses; it was never imported, run or tested. OPEN = not checked against the framework.
import math

from ..core.rng import clamp
from . import dev_cradle as C
from . import economy as ECO
from . import panel as P
from . import kindspec as KS
from .devices import KINDS, Kind, hive_hand, register
from .dev_basic import from_spec

GH = 50.0                 # clock seconds a game hour
FIELD_TAU = 12.0          # clock seconds: her field's rise and fall
GROUND_TAU = 1.6          # ... with her chain down (under 0.05 in about five seconds)
HR_HOLD = 130.0           # the spire holds while any heart here beats faster
ARC_GAP = 90.0            # clock seconds between two arcs
ARC_RT = 6.0              # real seconds between two arcs, whatever the clock's speed
TORQUE_MIN = 0.3
CALM_BG = 0.5             # her calm out of the world (a constant: bg stays closed form)
UNREST_BG = 0.1           # = the row's mind.bg
STAND_H = 0.36            # OPEN: the pedestal's top; the socket block under it is 0.625 high
DRAW_SEEN = 0.15          # a fall of the line this large in one beat is a draw, not the leak


def _bit(c, k=None):
    return bool(int(c.dev["st"].get("gnd", 0)) >> (c.slot if k is None else k) & 1)


def _her_field(c):
    return float((((c.dev.get("proc") or {}).get("s") or {}).get(str(c.slot)) or {}).get("field", 0.0))


def _chain_when(k):
    """Chain k + 1 is offered while it hangs and the one before it is down."""
    def when(c):
        if _bit(c, k):
            return "That chain is down."
        return None if k == 0 or _bit(c, k - 1) else "Lower the chain before it first."
    return when


@register
@from_spec
class Ignition(Kind):
    key = "ignition"

    # ------------------------------------------------------------------ the record
    def st0(self, dev):
        return {"ch": 0.0, "bs": 0.0, "gnd": 0, "slip": 0, "bleed": 0}

    def _place(self, dev, slot):
        s = dev.setdefault("proc", {}).setdefault("s", {})
        return s.setdefault(str(slot), {"field": 0.0, "calm": CALM_BG, "unrest": UNREST_BG})   # OPEN: str or int slot keys

    def grounded(self, dev, slot):
        return bool(int(dev["st"].get("gnd", 0)) >> slot & 1)

    def turning(self, dev):
        """The belt runs: the device is on, nothing slipped or jammed, and the line shaft gives torque enough."""
        return bool(ECO.running(dev)) and not dev["st"].get("slip") and (dev.get("sat") or {}).get("torque", 1.0) > 0.0

    # ------------------------------------------------------------------ the economy
    def eco_units(self, hive, dev, res, occ_list):
        """Charge: each woman's place x (0.6 + 0.4 calm) x (1 - 0.5 unrest); a grounded place none.  None = the default (what
        it eats).  Replaces workers(): the running and failing tests are ours to make."""
        if res != "charge":
            return None
        if not self.turning(dev):
            return 0.0
        n = 0.0
        for o in occ_list:
            if o["failing"] or self.grounded(dev, o["slot"]):
                continue
            s = self._place(dev, o["slot"])
            calm, unrest = (s["calm"], s["unrest"]) if o["world"] else (CALM_BG, UNREST_BG)
            n += (0.6 + 0.4 * clamp(calm)) * (1.0 - 0.5 * clamp(unrest))
        return n

    # ------------------------------------------------------------------ her
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = self._place(dev, slot)
        s.update(field=0.0, calm=1.0 - C.fear_of(n), unrest=0.0)
        ah["hr130_n"] = 0

    def _field(self, dev, slot, dtc):
        """Her field eases to 1 while the belt turns, to 0 when it does not, and quickly to 0 with her chain down."""
        s = self._place(dev, slot)
        g = self.grounded(dev, slot)
        want = 1.0 if self.turning(dev) and not g else 0.0
        s["field"] = want + (s["field"] - want) * math.exp(-dtc / (GROUND_TAU if g else FIELD_TAU))
        return s["field"]

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        s, out = self._place(dev, slot), []
        s["calm"] = 1.0 - C.fear_of(n)
        s["unrest"] = KS.will(ah, "unrest", UNREST_BG)
        f = self._field(dev, slot, dtc)
        # a second spell over HR_HOLD ends her stay (the row's exit reads ah.hr130_n)
        hr = self._hr(n)
        if hr > HR_HOLD and not ah.get("hr_hi"):
            ah["hr_hi"] = True
            ah["hr130_n"] = int(ah.get("hr130_n", 0)) + 1
        elif hr < HR_HOLD - 10.0:
            ah["hr_hi"] = False
        if f > 0.5 and C.every(ah, "tingle_t", now, 45.0):             # + a real-time floor (dev_dynamo._ready)
            out.append("tingle")
        # OPEN: med.strain drift: C.drift(med, hours, rates) - its rates are per game DAY, the row's 0.02 is per gh
        return out

    def ease(self, H, hive, dev, slot, n, ah, dtc, now):
        """The framework's stop: her chain comes down, her field runs out, she builds nothing."""
        dev["st"]["gnd"] = int(dev["st"].get("gnd", 0)) | 1 << slot
        self._field(dev, slot, dtc)

    @staticmethod
    def _hr(n):
        return float((n.d.get("body") or {}).get("hr", 80.0) or 80.0)       # OPEN: the body's own accessor

    # ------------------------------------------------------------------ the machine
    def work(self, H, hive, dev, dtc, now):
        """Publish the charge and the belt, see what was drawn from the line, let the spire arc when it may."""
        st, pr = dev["st"], dev.setdefault("proc", {})
        ch = float(ECO.level(hive, "charge"))
        bs = 1.0 if self.turning(dev) else 0.0
        last = pr.get("ch_last", ch)
        if last - ch >= DRAW_SEEN and not st.get("bleed"):
            pr["arc"] = {"why": self._why(hive, last - ch, now), "t": now}
        pr["ch_last"] = ch
        if st.get("bleed") and ch > 0.05 and st.get("gnd") != 15:
            st["bleed"] = 0
        new = {"ch": round(clamp(ch), 2), "bs": bs}
        changed = any(st.get(k) != v for k, v in new.items())
        st.update(new)
        return self._arc(H, hive, dev, now) or changed

    def _arc(self, H, hive, dev, now):
        pr = dev["proc"]
        a = pr.get("arc")
        if not a or now - pr.get("arc_t", -1e9) < ARC_GAP or self.holds(H, dev):
            return False
        # OPEN: the real-time floor ARC_RT; the event word `arc` for every woman on the ring (C or Devices has the way)
        pr["arc"], pr["arc_t"] = None, now
        C.fx(H, {"t": "fx", "kind": "hollow_arc", "pos": list(dev["a"])}, dev["a"])
        H.devices.log(dev, "arc", "warn", why=a["why"])
        return True

    def holds(self, H, dev):
        """Is anyone here over HR_HOLD?  Then the spire holds its arc (the panel's lamp says so)."""
        return any(nid and H.s.npcs.active.get(nid) is not None and self._hr(H.s.npcs.active[nid]) > HR_HOLD
                   for nid in dev["occ"])

    def _why(self, hive, drawn, now):
        """What took the charge: 1.0 a black start, 0.6 a launch, 0.2 a restart (sizes; the ship's or the deck's own time
        stamps - mission t0, lit_t - would be surer: OPEN)."""
        return "a deck was black-started" if drawn >= 0.8 else "a harrow-ship lifted" if drawn >= 0.45 else "a deck was started"

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        """Out of the world: her field in closed form, her strain at the row's rate (OPEN: C.sm_med / C.drift)."""
        self._field(dev, slot, dtc)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        (dev.get("proc") or {}).get("s", {}).pop(str(slot), None)

    # ------------------------------------------------------------------ the hive's own levers
    def restart(self, H, hive, dev, by=None, push=True):
        if not hive_hand(H, hive, by) or not dev["st"].get("slip"):
            return False
        dev["st"]["slip"] = 0
        return True

    def unjam(self, H, hive, dev, by=None, push=True):
        return bool(hive_hand(H, hive, by) and dev.get("jam"))

    def spark(self, H, hive, dev, by=None, now=0.0, deck=None):
        """A Wright's black start of a failed deck: 1.0 of charge, and not while a heart here runs over HR_HOLD."""
        if not hive_hand(H, hive, by) or self.holds(H, dev):
            return False
        failed = ((hive.get("eco") or {}).get("power") or {}).get("failed") or [False] * 3     # (a list: deck d at d - 1)
        for d in ([deck] if deck else (1, 2, 3)):
            if failed[d - 1]:
                return bool(ECO.black_start(hive, d, now, by=by, H=H))
        return False

    # ------------------------------------------------------------------ the panel
    def exposure(self, H, hive, dev, slot, n, sm):
        return {"field": self._place(dev, slot)["field"], "grounded": self.grounded(dev, slot)}

    def _ground(self, dev, slot):
        dev["st"]["gnd"] = int(dev["st"].get("gnd", 0)) | 1 << slot

    def do_ground(self, H, hive, dev, slot, arg, by, conn):
        self._ground(dev, slot)
        H.devices.log(dev, "grounded", "info", n=slot + 1)

    def do_slip(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["slip"] = 1                                       # (the verb's effect `stop` does the rest)

    def _chain(self, H, dev, k):
        self._ground(dev, k)
        H.devices.log(dev, "grounded", "info", n=k + 1)

    def do_chain1(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 0)

    def do_chain2(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 1)

    def do_chain3(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 2)

    def do_chain4(self, H, hive, dev, slot, arg, by, conn):
        self._chain(H, dev, 3)
        dev["st"]["bleed"] = 1                                      # (its effect line_zero:charge:0 empties the line)

    # First draft from CONTROLS 4.1.11 and panel.py's signatures, never compiled. OPEN: the noise kinds (None here, `slip` wants
    # 0.3), the `next launch` readout, the find rows, the arc log on the hive tab, LOOKS. Worked example: fp-wp21b dev_frame.py.
    controls = P.Controls(
        head=[P.Wd.gauge("charge", "Charge", "line.charge", 0, 1, marks=[(0.6, "a launch", 2), (1.0, "a black start", 2)])],
        slotmap={"layout": "row4", "fields": [("field", "field", "pct", "s.field")], "names": ["1", "2", "3", "4"]},
        tabs={"held": [P.Wd.meter("field", "Her field", "s.field", 0, 1)],
              "machine": [P.Wd.meter("belt", "Belt", "st.bs", 0, 1)], "hive": [], "tamper": []},
        verbs=[
            P.Verb("ground", "care", on="slot", label="Ground her globe",
                   when=lambda c: "Her globe is grounded." if _bit(c) else None),
            P.Verb("slip", "sabotage", on="device", label="Slip the belt", effect="stop", alarm=P.Alarm(0.0, 0.05, "noise"),
                   when=lambda c: "The belt is off." if c.dev["st"].get("slip") else None),
            P.Verb("chain1", "sabotage", on="device", label="Lower the first chain", hold=1.0, when=_chain_when(0)),
            P.Verb("chain2", "sabotage", on="device", label="Lower the second chain", hold=1.0, when=_chain_when(1)),
            P.Verb("chain3", "sabotage", on="device", label="Lower the third chain", hold=1.0, when=_chain_when(2)),
            P.Verb("chain4", "sabotage", on="device", label="Lower the fourth chain", hold=1.0, when=_chain_when(3),
                   effect="line_zero:charge:0", alarm=P.Alarm(0.0, 0.05, "noise")),
            P.Verb("free", "release", on="slot", label="Lift the straps", fx="free",
                   when=lambda c: None if _bit(c) and _her_field(c) < 0.05 else "Ground her globe first."),
        ],
        seqs=[
            P.Seq("bleed", "sabotage", on="device", label="Bleed the whole charge", tab="tamper", steps=[
                P.Step("chain%d" % (k + 1), done=lambda v, k=k: int(v["st.gnd"] or 0) >> k & 1) for k in range(4)]),
            P.Seq("out", "release", on="slot", label="Free her", tab="held", steps=[
                P.Step("ground", done=lambda v: v["s.field"] < 0.05, why="her charge runs out"), P.Step("free")]),
        ],
        cos=[P.Cos("corona", "color", "Corona hue", "#b8d8ff"), P.Cos("horn", "range", "Horn glow", 0.5, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"corona": "#b8d8ff", "horn": 0.5}, "Violet": {"corona": "#c8a8ff", "horn": 0.6},
                 "Dim": {"corona": "#a0b8c8", "horn": 0.2}},
        logs={"arc": "The spire arced: {why}", "grounded": "Pedestal {n} grounded", "start": "A deck black-started"},
        exposure=("field", "held_s"), overload=True, hive_verbs=("restart", "unjam"),
    )
    # OPEN: who lifts a chain again: the Wright's service (never a care verb), and on_free for her own place.


KIND = KINDS.get("ignition")
