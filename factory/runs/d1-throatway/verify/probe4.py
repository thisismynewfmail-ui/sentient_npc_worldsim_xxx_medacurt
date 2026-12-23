"""Where a rerouted woman is set down, and when, against her car's remaining way (spies on _set_down)."""
import sys, os
sys.argv = [sys.argv[0], "5", "none"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe1.py")).read())
def spy():
    w, her = fly(); b = w.bed; at = w.st["spine_d2"]; b.beside(at); got = []; o = b.D._set_down
    def f(n, dev, ah, spot=None): got.append((b.now, spot, dev["id"])); return o(n, dev, ah, spot)
    b.D._set_down = f; t0 = b.now
    b.act("reroute", None, [w.k.trip(her.dev)["cid"], "here"], dev=at)
    P_("set down %.2f s after the press at" % (got[0][0] - t0), got[0][1], "(the player's station stands at", at["stand"], ") while its car arrives in", b.fx("hollow_capsule")[-1]["dur"], "s; the station's tile", at["st"]["dock"], at["st"]["who"])
sect(spy)
def far_promise():
    w, her = fly(); b = w.bed; at = w.st["spine_d2"]; b.beside(at); far = her.dev
    b.act("reroute", None, [w.k.trip(far)["cid"], "here"], dev=at); P_("far keeper promise after", far["proc"].get("meet"))
sect(far_promise)
