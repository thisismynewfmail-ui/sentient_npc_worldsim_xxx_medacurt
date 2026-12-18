"""Verifier probe: integration.md 3.1's canonical example row (the Haem Orrery), verbatim, through kindspec._K."""
import sys
sys.path.insert(0, ".")
sys.dont_write_bytecode = True
from sentient.hollow import kindspec as K
row = dict(
    key="orrery", name="Haem Orrery", noun="the haem orrery",
    describe="Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, "
             "the rest goes back.",
    alien=("Morauveth-Ulm", "the turning red"),
    gen=(2,), tier="A", module="dev_orrery",
    hooks=("st0", "on_enter", "tick", "ease", "bg", "work", "catch_up", "on_free", "give_back", "emergency", "restart",
           "unjam", "session_s", "exposure", "vals", "shown", "scores", "feel", "body_text",
           "do_ret", "do_clamp", "do_withdraw", "do_weight"),
    deck=(2,), hall=("sanguine",),
    block={"id": 497, "label": "Haem Orrery", "shape": "carpet", "rgb": (46, 70, 56), "light": 5},
    slots=1, holds=True, capacity=True, pose="orrery", crowned=False,
    recovery=None, care=False,
    draw=0.02, idle=0.0, needs_power=True, shed=3,
    makes={"haem": 0.58}, eats={"salt": 0.01}, stores={"haem": 6.0}, heat=0.01,
    mult=("rhythm", "perfusion", "calm", "anatomy"), tray={"haem": 3},
    st={"sp": 0.05, "bowl": 0.05, "tilt": 0.1, "cw": 0, "fl": 1},
    session={"kind": "session", "cap_h": 5.0, "min_h": 0.5, "cap_vol": {"haem": 2.9}},
    exit=[({"any": [[["ah.drawn", ">=", 2.9]], [["med.hb", ">=", 0.25]], [["body.blood_loss", ">=", 0.12]],
                    [["body.consciousness", "<", 0.6]], [["ah.hr130_s", ">=", 60]]]},
           ("orchard", "cradle", "berth"), "drained")],
    entry=[["med.hb", "<", 0.06], ["med.plasma", "<", 0.25], ["body.hunger", "<", 0.4], ["med.draw_h", ">=", 24]],
    fit={"apt": [("ledger.hb", 1.0), ("calm", 0.2)], "hist": ("faint", "drained")},
    med={"hb": {"in": 0.04, "cap": 0.25}},
    stops=[[["med.hb", ">=", 0.25]], [["body.blood_loss", ">=", 0.12]], [["body.consciousness", "<", 0.6]],
           [["body.hr", ">", 130]], [["ah.drawn", ">=", 2.9]]],
    body={"fed": True, "warmth": 1.1, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pain", 0.2), ("r_forearm", "pain", 0.2), ("back", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    chores=[
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "==", True]],
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "==", True]],
         "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"),
         "when": {"any": [[["dev.tray.haem", ">=", 3]], [["hive.line.torque", "<", 0.3], ["dev.tray.haem", ">", 0]]]},
         "w": 0.9, "dur": 4.0, "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"ret": "care", "dial": "care", "clamp": "release", "withdraw": "release", "free": "release",
           "override": "release", "weight": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage", "flask": "loot",
           "restart": "hive", "unjam": "hive", "rebalance": "hive", "retune": "hive", "rekey": "hive"},
    effects={"weight": "jam", "flask": "take:haem_flask:1", "override": "stop", "ov_push": "break"},
    mind={"modes": ("endure", "count", "dizzy", "faint", "plead", "struggle", "cold"),
          "hm": {"dizzy": "sag", "cold": "endure"},
          "spec": {"dizzy": (0.3, 0.5, 0.7, (12, 20), "down", None),
                   "cold": (0.2, 0.3, 0.9, (14, 24), "down", None)},
          "class": {"dizzy": "quiet", "cold": "quiet"},
          "scores": "scores",
          "events": {"bowl": ("count", 4.0, "orrery.bowl", [("disgust", 0.1)], None)},
          "will": {"struggle": "tense"}, "reads": {"tense": "the draw x (1 - 0.3 tense)"}, "bg": {"tense": 0.1},
          "context": ("hb",), "words": {"count": "Counting what drains into the bowl"}, "pains": "orrery",
          "persona": "orrery", "body_text": "body_text",
          "lines": ("enter", "endure", "count", "dizzy", "faint", "plead", "struggle", "cold", "bowl")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
)
for live in (False, True):
    r = dict(row, live=live, distressing=True)
    try:
        K._K(**r)
        print("live=%s: accepted" % live)
    except ValueError as e:
        print("live=%s: REFUSED - %s" % (live, e))
r = dict(row, live=True, distressing=True, label="Haem Orrery", passage=False, free_label="Unfasten her", free_s=2.0,
         med_drift=False, harsh={"on": "up"})
try:
    K._K(**r)
    print("live with the strict extras: accepted")
except ValueError as e:
    print("live with the strict extras: REFUSED - %s" % e)
