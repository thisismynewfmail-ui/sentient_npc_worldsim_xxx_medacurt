"""The demo kind of 03_economy.md, "the Reed Bench": two women sit side by side and wind reed cord on a slow spool.  The
belts carry the cord to the vaults, the spool's fan breathes a little into the air ducts, and every forty cords a Wright
fits a new set of reeds.

ROW    what a builder writes in sentient/hollow/kspec/<key>.py (plain data, nothing imported)
Demo   what a builder writes in sentient/hollow/dev_<key>.py

In the game the first lines are relative imports (`from . import economy as ECO`), and the class carries the two
decorators `@register` and `@from_spec` (dev_basic): they need the row in the registry, so here run_demo.py applies them
after it has put the row there (install()).
Every number in ROW is a game hour's (50 clock seconds) and, for a kind that holds, a working woman's.
"""
from sentient.hollow import background as BG
from sentient.hollow import cantor as CANTOR
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as LG
from sentient.hollow.dev_cradle import f_, med_of, shown, sm_med
from sentient.hollow.devices import Kind

GH = ECO.GAME_HOUR

ROW = dict(
    key="demo", name="Reed Bench", label="Reed Bench", noun="the reed bench",
    describe="A long bench with a slow spool. Two women wind reed cord on it, side by side.",
    alien=("osh tal", "the cord bench"), gen=(2,), tier="A", module="dev_demo", hooks=(),
    deck=(2,), hall=("hall",), block={"id": 990, "label": "Reed Bench", "shape": "stool", "rgb": (90, 84, 60), "light": 4},
    slots=2, holds=True, capacity=True, pose="loom", crowned=False, recovery=None, care=False, passage=False,
    free_label="Help her up", free_s=2.0, med_drift=False,
    # ---- the economy -------------------------------------------------------------------------------------------------
    draw=0.01, idle=0.004, needs_power=True, shed=2,          # pu a woman, pu while it stands; shed 2: off in SHED
    makes={"silk": 0.5, "pneuma": 0.03, "heat": 0.02},        # the FIRST key is the main product (alloc)
    eats={"salt": 0.1, "water": 0.2, "torque": 0.3},          # a stock, the cisterns, a line read as a threshold
    stores={"silk": 10.0}, heat=0.005,                        # +10 to the silk cap a device; pu of warmth it wants
    mult=("rhythm", "tone", "heat"), tray={"silk": 4},
    st={"tray": 0, "run": 0.1, "reed": 0.25},                 # what the tile shows, and the step worth telling
    # ---- the Cantor --------------------------------------------------------------------------------------------------
    session={"kind": "session", "cap_h": 30.0, "min_h": 2.0},
    entry=[["med.strain", "<", 0.25]],
    exit=[([["med.strain", ">=", 0.55]], ("cradle", "berth"), "tired")],
    fit={"apt": (("med.grade.stamina", 1.0), ("calm", 0.2)), "hist": ("tired",)},
    med={"strain": {"in": 0.02, "cap": 0.6}},
    stops=[[["med.strain", ">=", 0.6]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7), "touches": (), "stasis": False,
          "conscious_floor": 0.0, "posture": "seated"},
    # ---- the hive's hands (chores.py does them, sees who may, spends `needs`, and has the unseen hand; a kind with a
    #      `tray` has `collect`, every machine `repair` and `regrow`, one that can be sabotaged `service`) ---------------
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.proc.stopped", "is", True], ["dev.jam", "is", False]],
             "w": 1.25, "dur": 4.0, "fn": "restart", "unseen_h": 3.0},
            {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0,
             "fn": "unjam", "unseen_h": 2.0},
            {"job": "string", "caste": ("wright",), "when": [["dev.st.reed", "<=", 0.25]], "w": 0.9, "dur": 6.0,
             "needs": {"resin": 1}, "fn": "string", "unseen_h": 2.0}],
    verbs={"free": "release", "halt": "sabotage", "wedge": "sabotage", "pinch": "sabotage", "take_cord": "loot"},
    effects={"halt": "stop", "wedge": "jam", "pinch": "line_zero:pneuma@dev:4", "take_cord": "take:tray"},
    harsh={"run": "up"},
    mind={"modes": ("work", "answer"), "hm": {"answer": "talk"}, "spec": {}, "class": {}, "events": {}, "will": {}, "reads": {},
          "readers": {}, "bg": {}, "context": ("strain",), "words": {}, "lines": ("enter", "work", "answer")},
    social={"adjacent": "row", "range": 0.0, "channel": None}, amb={"sight": False, "adds": ()},
    doctrine={"wants": {"labor": 1.3}, "gate": None}, live=True, distressing=False,
)

STRAIN = ROW["med"]["strain"]
REED_N = 40.0                       # cords a set of reeds winds


def reeds(dev):
    """What is left of the set of reeds, 0..1 - exact in dev["proc"]; the tile shows it in quarters (st.reed)."""
    return f_((dev.get("proc") or {}).get("reed"), 1.0)


def effort(hive, dev):
    """The share of this turn the bench really turned, 0..1: 0 stopped, jammed, broken, dark or out of reeds; else its
    satisfaction x its power factor (ECO.rate is that x the multiplier dev["mx"]).  A share, never `if rate > 0`: over a
    120 s beat in which the salt ran out after 30 s it is 0.25 - the hours a near hive's 1 s beats worked too."""
    if not ECO.running(dev) or reeds(dev) <= 0.0:
        return 0.0
    return min(1.0, ECO.rate(hive, dev) / max(0.6, f_(dev.get("mx"), 1.0)))


def at_stop(med):
    """The row's `stops`: from here on she only sits.  The Cantor alone reads that rule - what she makes, and what is made
    of her, stops because the kind asks here."""
    return f_(med.get("strain")) >= STRAIN["cap"]


def on_her(med, h):
    """THE rule on her body over h working game hours, in closed form: tick and bg both call it, so a watched and an
    unwatched woman live the same life.  Never rounded (a 1 s step adds 0.0004: rounding to 1e-4 loses part of it)."""
    if not at_stop(med):
        med["strain"] = min(STRAIN["cap"], f_(med.get("strain")) + STRAIN["in"] * h)


# in the game: @register and @from_spec stand here
class Demo(Kind):
    kind = "demo"

    def st0(self, dev):
        """The row's `st`, every supply full.  No `on`: that is the hive's switch, never "somebody works here"; a `stop`
        writes st.on False and proc.stopped itself, ECO.resume takes both back, and until then a missing `on` is on."""
        return {"tray": 0, "run": 0.0, "reed": 1.0}

    # ---- her body: the same rule in the world and out of it ----------------------------------------------------------
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        on_her(med_of(n), effort(hive, dev) * dtc / GH)     # (nothing is produced here: work() does it for everybody)
        return []

    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        on_her(sm_med(sm), effort(hive, dev) * dtc / GH)    # (the index mirror only: no record read or written)
    # catch_up: the base copies sm["med"] onto her record.  ease: the base does nothing - an eased woman only sits.

    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        CANTOR.note(hive, nid, "best", kind=self.kind, now=now)     # (5.11: where she did well; fit x 1.15)

    # ---- the ledger's one question --------------------------------------------------------------------------------------
    def eco_units(self, hive, dev, res, occ):
        """How many work for `res`: each thing it makes, each thing it eats, the warmth it asks.  None: the engine's own
        count (tone, grip, nobody who fails).  That count goes on for a woman at her stop, and a bench that stands for
        want of torque goes on eating salt and water: both are the kind's to say."""
        if reeds(dev) <= 0.0 or ECO.level(hive, "torque", dev) < ROW["eats"]["torque"]:
            return 0.0
        on = [o for o in occ if not at_stop(o["med"])]
        if len(on) == len(occ):
            return None
        return ECO.workers(None, hive, dev, ECO.row(self.kind), res, {dev["id"]: on})      # (its own count of the others)

    # ---- the device: once a turn, whoever sits there ------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        st, pr = dev.setdefault("st", {}), dev.setdefault("proc", {})
        q = 0.0
        if ECO.is_v2(hive):
            # the STOCKS it makes are the kind's to put; lines (pneuma, heat) the settle takes from the row
            left = reeds(dev)                               # (the turn is cut where the reeds give out: one 1200 s step
            q = min(ECO.made(H, hive, dev, "silk", dtc / GH, occ=BG.occ_of(H, dev)), left * REED_N)     # = 1200 of 1 s)
            if q > 0:
                LG.put(hive, "silk", q, dev)                # (into the tray, the belts carry it; a full tray spills)
                pr["reed"] = max(0.0, left - q / REED_N)
        st["tray"] = int(f_((dev.get("tray") or {}).get("silk")))
        st["reed"] = round(reeds(dev) * 4.0) / 4.0
        st["run"] = round(effort(hive, dev), 2) if q > 0 else 0.0
        return shown(dev, ROW["st"])                        # (True: tell the browsers)

    # ---- the hive's hand: only the chore that is this machine's own ------------------------------------------------------
    def string(self, H, hive, dev, by=None):
        """The `string` chore's fn.  chores.do has seen to `by` and the resin and spends it once this says True."""
        dev.setdefault("proc", {})["reed"] = 1.0
        dev.setdefault("st", {})["reed"] = 1.0
        return True
