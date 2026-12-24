"""Mimic Glass (WP-D6.2): what is the glass's alone - what a reel is worth to a Mask, what her blank or lying face costs the
hive, the drum's timing lock, and that the veil stays off her face (docs/hollow-kinds/mimic.md)."""
import re

GH, DAY = 50.0, 1200.0


def _mask(bed, face=0.7):
    """A Mask of the hive (in its index alone), its face `face` whole."""
    mid = "u_mask%d" % len(bed.H.units_of(bed.hive, "mask"))
    bed.H.s.npcs.index[mid] = {"id": mid, "alive": True, "hcaste": "mask", "ax": "unit", "name": "Oren", "mask_i": face}
    bed.hive["units"].append(mid)
    return mid


def _face(bed, mid):
    return bed.H.s.npcs.index[mid]["mask_i"]


def _session(ctx, **flags):
    """One full session out of the player's sight with the flags held -> (bed, mask, what the hive learnt)."""
    bed = ctx.bed(mind=False)
    mid = _mask(bed)
    her = bed.put("rested")
    if flags:
        her.pin(**flags)
    was = bed.eco["study"].get("mimic", 0.0)
    bed.run(2.0 * GH, scale=10.0, every=10.0)
    got = bed.eco["study"].get("mimic", 0.0) - was
    return bed, her, mid, got


def _reach_reel(bed, her, t):
    bed.dev.setdefault("proc", {})["rec"] = 0.9
    bed.dev["st"]["rec"] = 0.9


def _reach_mirror(bed, her, t):
    her.set(blank=0.0)
    m = (her.ah or {}).get("mimic")
    if m:
        m["mt"] = m["mr"] = -1e6


def _reach_catch(bed, her, t):
    pr = bed.dev.setdefault("proc", {})
    pr.setdefault("reel", {"q": 1.0, "bad": False, "mask": None, "face": "Ada", "town": None, "t": 0.0})
    bed.dev.setdefault("tray", {})["mimic"] = 1


def _reach_phrase(bed, her, t):
    bed.act("speak", 0, "name")


REACH = {"phrase": _reach_phrase, "reel": _reach_reel, "mirror": _reach_mirror, "verb:catch": _reach_catch}


def checks(ctx):
    # ---- while the floor spares her nothing is read off her
    be = ctx.bed()
    he = be.put("rested")
    be.run(20.0)
    he.ah["ease"] = "energy"
    ctx.check(not be.k._recording(be.dev, he.ah) and be.k._recording(be.dev, {}), "a woman who is being spared is not recorded")
    # ---- a voice from outside the walls (the framework hands the word straight to her mind: heard here by what it does)
    bv = ctx.bed()
    hv = bv.put("rested")
    bv.run(20.0)
    t0 = hv.feel("trust")
    r = bv.act("speak", 0, "name")
    bv.run(4.0)
    ctx.check(r.ok and hv.feel("trust") > t0, "she hears you through it all, and trusts it a little (%.2f -> %.2f)" % (t0, hv.feel("trust")))
    # ---- the gain, and her face held empty
    bed, her, mid, true = _session(ctx, blank=0.0, spoil=0.0)
    ctx.near("the Masks learn in a session of two game hours", true, 0.12, rel=0.03)
    ctx.near("a full reel after two game hours", bed.dev["st"]["rec"], 1.0, tol=0.02)
    bed.let_out(her, "transfer")
    ctx.check(bed.dev["tray"].get("mimic") == 1 and _face(bed, mid) == 0.7, "her reel lies on the drum and its Mask has not learnt it yet")
    v = bed.k.vals(bed.H, bed.hive, bed.dev, 0, None, {})
    ctx.check(v["nfaces"] == 1 and v["faces"] not in ("", "none yet"), "the glass keeps count of the faces it took, by name (%d: %s)" % (v["nfaces"], v["faces"]))
    ctx.check(bed.do("collect"), "a unit carries the reel to its Mask")
    gain = _face(bed, mid) - 0.7
    ctx.check(0.06 <= gain <= 0.1 and bed.dev["tray"].get("mimic") == 0, "the Mask's tell falls by %.3f with her true face" % gain)

    b2, h2, m2, less = _session(ctx, blank=1.0, spoil=0.0)
    ctx.near("a face held empty lets the hive learn 0.4 of it", less / max(1e-9, true), 0.4, rel=0.03)

    b3, h3, m3, _ = _session(ctx, blank=0.0, spoil=1.0)
    ctx.check(b3.dev["st"]["spoil"] == 1, "wrong faces held for a session spoil the reel")
    b3.let_out(h3, "transfer")
    b3.do("collect")
    ctx.near("the Mask that wears a spoiled reel shows more", _face(b3, m3), 0.6, tol=0.001)
    low = b3.dev
    for _ in range(9):
        low["proc"]["reel"] = {"q": 1.0, "bad": True, "mask": m3}
        low["tray"]["mimic"] = 1
        b3.do("collect")
    ctx.check(_face(b3, m3) >= 0.2 - 1e-9, "no reel takes a Mask's face right off (%.2f)" % _face(b3, m3))

    # ---- whom the reel is wound for
    b4 = ctx.bed(mind=False)
    good, bad = _mask(b4, 0.9), _mask(b4, 0.55)
    w4 = b4.woman("rested")
    w4.sm["town"] = "t9"
    b4.put(w4)
    b4.far(1.0)
    ctx.check(good != bad and b4.dev["proc"]["mask"] == bad, "the reel is wound for the Mask whose face passes worst")
    b4.hive.setdefault("missions", []).append({"id": "m", "kind": "lure", "unit": good, "tid": "t9", "state": "out"})
    b4.let_out(w4, "transfer")
    w4 = b4.woman("rested")
    w4.sm["town"] = "t9"
    if w4.n is not None:
        w4.n.d["town"] = "t9"
    b4.put(w4)
    b4.far(1.0)
    ctx.check(b4.dev["proc"]["mask"] == good, "but the Mask on its way to her own town comes first")

    # ---- what stops it: the shutter, the veil; the hive opens the glass again
    b5 = ctx.bed(mind=False)
    h5 = b5.put("rested")
    b5.run(20, every=5.0)
    r0 = b5.dev["proc"]["rec"]
    ctx.check(b5.act("cover").ok and b5.dev["st"]["cov"] == 1, "the player covers the glass")
    b5.run(20, every=5.0)
    ctx.check(b5.dev["proc"]["rec"] == r0 and h5.held, "covered, it hears her and records nothing")
    ctx.check(b5.do("uncover") and b5.dev["st"]["cov"] == 0, "a unit draws the shutter back")
    ctx.check(b5.act("veil", 0).ok, "the veil goes up")
    b5.run(20, every=5.0)
    ctx.check(b5.dev["proc"]["rec"] == r0, "with the veil up nothing is recorded")
    ctx.check(b5.release(h5), "the cuffs open")

    # ---- the drum's lock: the wrong moment, the right one, and the reel in your hand names its Mask
    from sentient.hollow import panel_math as PM
    b6 = ctx.bed(mind=False)
    m6 = _mask(b6)
    b6.dev.setdefault("proc", {})["reel"] = {"q": 1.0, "bad": False, "mask": m6, "face": "Ada", "town": None, "t": 0.0}
    b6.dev.setdefault("tray", {})["mimic"] = 1
    tl = [t * 0.05 for t in range(96)]
    dim = min(PM.timing_glow(t, 0.0) for t in tl)
    ctx.check(0.5 <= dim < 0.6, "the clue is a slow glow that dims to %.2f, never dark" % dim)
    got, wrong = None, 0
    for i in range(60):
        r = b6.act("catch")
        if r.ok:
            got = r
            break
        wrong += 1
        b6.wait(0.31 if r.code != "locked_out" else 31.0)
    held = [x for x in (b6.H.s.player.inv.slots or ()) if isinstance(x, dict) and x.get("k") == "mimic_reel"]
    ctx.check(got is not None and len(held) == 1 and "Ada" in str(held[0].get("name")), "caught after %d wrong tries: %s" % (wrong, held[:1]))
    ctx.near("the Mask that never got it shows more", _face(b6, m6), 0.6, tol=0.001)
    ctx.check(b6.dev["tray"]["mimic"] == 0, "and the drum is bare")

    # ---- the veil in the browser: never nearer than 0.08 m to her face
    js = ctx.js("kind")
    m = re.search(r"VEIL_GAP\s*=\s*([0-9.]+)", js)
    ctx.check(m and float(m.group(1)) >= 0.08, "the veil hangs %s m off her face" % (m and m.group(1)))
    # ---- the slates: as many in the rack as the panel counts, and a place at the machine for what goes in and what leaves
    t = re.search(r"\bTURNS = (\d+)", js)
    marks = b6.k.vals(b6.H, b6.hive, b6.dev, 0, None, {})["marks"]
    ctx.check(t and int(t.group(1)) == len(marks), "eight slates to a reel, on the panel (%d) and in the rack (%s)" % (len(marks), t and t.group(1)))
    ctx.check(re.search(r"\bout: OUT, in: \[", js), "the machine says where its reel lies and where blank slates go in")
    return ctx.results
