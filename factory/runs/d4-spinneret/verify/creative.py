"""The I-ALARM pair for the Spinneret: every sabotage, loot and the release sequence, survival against creative.  usage: creative.py <tree>"""
import sys
T = sys.argv[1]; sys.path[:0] = [T, T + "/tests"]; sys.dont_write_bytecode = True
import kinds as K
from sentient.hollow import alarm as AL
for mode in (False, True):
    for v in ("toggle", "snarl", "bobbin", "out", "override"):
        ctx = K.Ctx("spinneret", seed=5); b = ctx.bed(mind=False); h = b.put("rested"); b.run(80 if v != "snarl" else 95)
        b.tray("clotsilk", 2.4); b.run(2)
        AL_h = AL.hidden if hasattr(AL, "hidden") else None
        import sentient.hollow as HO
        AL.player_hidden = lambda s, n=None, m=mode: m
        b.hive["alarm"] = 0.0; b.dev.pop("sab", None); b.offers(0)
        r = b.release(h) if v == "out" else b.act(v, 0 if v == "override" else None, list(b.dev["st"]["clue"]["seal"]) if v == "toggle" else 0 if v == "bobbin" else None)
        b.run(1)
        print(getattr(r, "text", ""), "| creative" if mode else "survival", v, bool(r), "alarm %.3f" % b.hive.get("alarm", 0), "sab", b.dev.get("sab"), "held", h.held, "seal", b.dev["st"]["seal"])
print(K.errors.counts())
