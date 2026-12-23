"""The Mending Arbour's own checks (tests/kinds/__init__.py; the universal ones are test_hollow_kind.py's)."""
import copy
import random

from sentient.hollow import dev_arbour as A
from sentient.hollow import economy as ECO


def _pains(bed, her, t):
    """Both limbs broken and the pain of it, as a fall leaves them."""
    if t < 1.0:
        hurt(her, "l_shin", "r_forearm", bleed=0.2)
    her.n.body.pain = max(her.n.body.pain, 0.8)


def _breaks(bed, her, t):
    if t < 1.0:
        hurt(her, "l_shin", bleed=0.2)
        bed.stock_for("resin")
    elif rec(bed)["ph"] == "knit" and not rec(bed)["cast"]:
        bed.do("resin")


def _nearly(bed, her, t):
    """A break that came to the board nearly whole, in resin."""
    if t < 1.0:
        hurt(her, "l_shin")
        her.med["inj"] = {"l_shin": 0.78}
    _breaks(bed, her, 1.0)


def _healer(spell):
    """Another captive at her side who has been at it for a while: what she does comes round by the game hour."""
    def fn(bed, her, t):
        _breaks(bed, her, t)
        if t < 1.0:
            other = bed.put("calm", slot=1)
            other.n.skills["medicine"] = 0.6                  # (nothing is copied from a woman who knows nothing of it)
            other.ah["spell"] = spell
            other.ah["spk"] = int(spell - 0.5)
    return fn


def _ache(bed, her, t):
    _pains(bed, her, t)
    bed.eco["stock"]["medicine"] = max(bed.eco["stock"].get("medicine", 0.0), 3.0)


def _craft(bed, her, t):
    """An hour with work on the board from end to end and a skilled healer beside it: what she hides is the hive's loss."""
    if t == 0.0:
        if her.ah["slot"] == 0:
            hurt(her, "l_shin", "l_thigh", "r_shin", "r_thigh")
            for q in ("l_shin", "l_thigh", "r_shin", "r_thigh"):
                her.med.setdefault("inj", {})[q] = 0.1
        else:
            her.n.skills["medicine"] = 0.8


REACH = {"U-W": _craft, "pain": _pains, "set": _breaks, "dress": _breaks, "cast": _breaks, "knit": _nearly, "tended": _healer(1.4),
         "taken_note": _healer(2.4), "verb:guide": _breaks, "verb:draught": _ache}


def hurt(her, *parts, bleed=0.0):
    for q in parts:
        p = her.n.body.parts[q]
        p["frac"], p["hp"] = True, p["max"] * 0.5
        p["bleed"] = max(p["bleed"], bleed)
    return her


def patient(bed, *parts, **kw):
    her = bed.woman("rested")
    hurt(her, *parts, **kw)
    return bed.put(her, slot=0)


def healer(bed, skill):
    """Another captive at the healer's step, of a given skill."""
    other = bed.woman("rested")
    other.n.skills["medicine"] = skill
    return bed.put(other, slot=1)


def plain(bed):
    """Every multiplier at one, and no splint on the rack nor in the vaults (a break mends 1.3 times as fast with one)."""
    bed.nominal()
    bed.stock("medicine", 0.0)
    bed.tray("medicine", 0.0)


def rec(bed):
    return bed.dev["proc"]["s"][0]


def to_knit(bed, cast=True):
    """Run until the break is set; the Wright's resin poured and hard."""
    bed.run(40, until=lambda *a: rec(bed)["ph"] == "knit")
    if cast:
        bed.stock_for("resin")
        ok = bed.do("resin")
        bed.run(60)
        return ok


def checks(ctx):
    GH = ctx.GH
    # 0. a break her record carries is mended by a far hive that has never seen her body
    b = ctx.bed()
    plain(b)
    her = b.woman("rested")
    hurt(her, "l_forearm")
    her.med["inj"] = {"l_forearm": 0.5}
    b.put(her, slot=0)
    b.leave(her)
    dict.update(rec(b), inj=None, ph="idle")
    b.far(2 * GH, 4)
    ctx.check(her.med.get("inj", {}).get("l_forearm", 0.0) > 0.55, "out of the world her record's break knits on: %s" % her.med.get("inj"))
    # 1. the knitting: 0.133 a game hour in resin, half of it bare, done at 0.8 - the numbers of design 3.2
    b = ctx.bed()
    plain(b)
    her = patient(b, "l_shin")
    ctx.check(to_knit(b) is True, "the Wright's resin is poured on a set break")
    want = A.KNIT_H * b.rate()
    k0 = rec(b)["inj"]["l_shin"][4]
    b.run(2 * GH)
    ctx.near("knit in 2 game hours in resin", rec(b)["inj"]["l_shin"][4] - k0, 2 * want, rel=0.02)
    ctx.check(her.n.body.parts["l_shin"]["frac"], "under 0.8 the bone is not whole yet")
    b.run(6 * GH, step=2.0)
    ctx.check(not her.n.body.parts["l_shin"]["frac"], "at 0.8 the break is over")
    ctx.check(her.ah.get("mended") == 1, "mended, she is marked to move on")
    b2 = ctx.bed()
    plain(b2)
    patient(b2, "r_forearm")
    to_knit(b2, cast=False)
    k0 = rec(b2)["inj"]["r_forearm"][4]
    b2.run(2 * GH)
    ctx.near("knit in 2 game hours without resin", rec(b2)["inj"]["r_forearm"][4] - k0, want, rel=0.02)
    ctx.check("resin" in b2.open_chores(), "a break in the bare ribs calls for the Wright")
    ctx.check(b2.k.cast(b2.H, b2.hive, b2.dev, b2.H.s.player.id) is False, "the player cannot pour the resin")

    # 2. a wound is dressed once: 80 % less bleeding, one dressing from the tray
    b = ctx.bed()
    plain(b)
    b.tray("clotsilk", 3.0)
    her = b.woman("rested")
    p = her.n.body.parts["l_thigh"]
    p["bleed"], p["infect"] = 0.6, 0.2
    b.put(her, slot=0)
    b.run(12, until=lambda *a: p["dressed"])
    ctx.check(p["dressed"] and p["bleed"] <= 0.2 * 0.6 + 1e-6, "dressed: the bleeding at most a fifth (%.3f)" % p["bleed"])
    ctx.near("one dressing from the tray", b.tray("clotsilk"), 2.0, tol=1e-6)
    i0 = p["infect"]
    b.run(GH)
    ctx.check(p["infect"] <= i0 - 0.9 * A.INFECT_H, "infection falls by 0.08 a game hour")
    ctx.near("no second dressing", b.tray("clotsilk"), 2.0, tol=1e-6)

    # 3. the set: a spike the guidance halves, sedation never above 0.3, and never a wound
    pains = []
    for q in (0.0, 1.0):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_forearm")
        b.run(15)
        if q:
            said = [b.k.do_guide(b.H, b.hive, b.dev, 0, x, "p", None).text for x in (0.0, 0.4, 0.1, q)]
            ctx.check(said == [A.GUIDED[x] for x in ("off", "near", "held", "met")], "each line of the player's rings is answered as it is: %s" % said)
        hp = {k: v["hp"] for k, v in her.n.body.parts.items()}
        b.run(30, until=lambda *a: rec(b)["ph"] == "knit")
        pains.append(her.n.body.parts["l_forearm"]["pain"])
        ctx.check(all(v["hp"] >= hp[k] - 1e-6 for k, v in her.n.body.parts.items()), "the set wounds nothing")
        b.run(2 * GH)
        ctx.check(her.n.body.sedation <= 0.3, "sedation never above 0.3 (%.2f)" % her.n.body.sedation)
    ctx.check(pains[1] <= pains[0] - 0.1, "guided well it hurts less (%.2f against %.2f)" % (pains[1], pains[0]))

    # 4. a healer who hides her craft: the hive learns less, the patient mends as fast
    got = []
    for hide in (0.0, 1.0):
        b = ctx.bed()
        plain(b)
        patient(b, "l_shin")
        h = b.woman("rested")
        h.n.skills["medicine"] = 0.8
        b.put(h, slot=1)
        h.pin(hide=hide)
        to_knit(b)
        m0, k0 = ECO.study(b.hive, "medicine"), rec(b)["inj"]["l_shin"][4]
        b.run(GH)
        got.append((ECO.study(b.hive, "medicine") - m0, rec(b)["inj"]["l_shin"][4] - k0))
    ctx.near("hidden craft: the medicine learned", got[1][0], got[0][0] * (1.0 - A.HIDE_K), rel=0.03)
    # (what the hive learned in that hour quickens every mend a little: study.medicine, at most a hundredth here)
    ctx.near("hidden craft: the knitting", got[1][1], got[0][1], rel=0.02)
    ctx.near("an open healer teaches 0.02 a game hour", got[0][0], A.LEARN_H * b.rate(), rel=0.03)

    # 5. half a mend goes with her, and goes on
    b = ctx.bed()
    plain(b)
    her = patient(b, "r_shin")
    to_knit(b)
    b.run(GH)
    k0 = rec(b)["inj"]["r_shin"][4]
    b.release(her)
    ctx.near("the splint goes with her", her.med["inj"]["r_shin"], k0, tol=0.02)
    b.put(her, slot=0)
    b.run(3)
    ctx.check(rec(b)["ph"] == "knit" and rec(b)["inj"]["r_shin"][4] >= k0 - 0.02, "back on the board it goes on from there, not set again")

    # 6. out of the world: one long step as many short ones, and her body has it when she is back
    ends = []
    for steps in (1, 120):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_shin", "r_forearm")
        b.run(2)
        b.leave(her)
        b.far(12 * GH, steps)
        ends.append((rec(b)["inj"]["l_shin"][4], b.dev["st"]["knit"]))
        b.come(her)
        b.run(2)
        ctx.check(her.med.get("inj", {}).get("l_shin", 0.0) >= ends[-1][0] - 1e-3, "back in the world the mend is hers")
    ctx.near("one step as 120", ends[0][0], ends[1][0], tol=0.01)

    # 6b. ... with a healer beside her, whose teaching quickens the mending of the same hour
    ends = []
    for steps in (1, 4, 1200):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_shin", "r_forearm", "l_forearm", "r_shin")
        other = healer(b, 0.8)
        b.run(2)
        rec(b)["cast"] = True
        b.leave(her)
        b.leave(other)
        b.far(1200, steps)
        ends.append((sum(v[4] for v in rec(b)["inj"].values()), ECO.study(b.hive, "medicine"), other.sm["med"]["strain"]))
    for i, what in enumerate(("the knitting", "the medicine learned", "her tiredness")):
        ctx.near("a healer beside her, one step as 1200: %s" % what, ends[0][i], ends[2][i], tol=0.01)
        ctx.near("a healer beside her, 4 steps as 1200: %s" % what, ends[1][i], ends[2][i], tol=0.01)

    # 6c. what is finished out of the world is never lost: it goes with her, and is hers as soon as a body can take it
    b = ctx.bed()
    plain(b)
    her = patient(b, "l_shin")
    her.n.body.parts["r_forearm"]["bleed"] = 0.4
    b.run(2)
    her.n.body.parts["r_forearm"]["dressed"] = False
    her.n.body.parts["r_forearm"]["bleed"] = 0.4
    rec(b)["inj"]["r_forearm"] = [False, 0.4, 0.0, False, 0.0]
    b.leave(her)
    b.far(20 * GH, 20)
    ctx.near("a break mended out of the world waits in her med record", her.sm["med"]["inj"]["l_shin"], A.KNIT_OK, tol=1e-6)
    ctx.check(her.sm["med"].get("bound") == ["r_forearm"], "and so does a limb bound there: %s" % her.sm["med"].get("bound"))
    niche = b.device("rest")
    b.D.put_record(her.nid, niche["id"], None, by="a1", how="keeper")
    ctx.near("moved on to a niche she still has it", her.sm["med"]["inj"]["l_shin"], A.KNIT_OK, tol=1e-6)
    b.come(her)
    b.D.release(her.n, "moved")
    b.put(her, slot=0)
    b.run(1)
    p = her.n.body.parts
    ctx.check(not p["l_shin"]["frac"] and p["r_forearm"]["dressed"], "the first arbour that sees her finds her whole and bound")
    ctx.check("inj" not in her.med and "bound" not in her.med, "and her med record is clear of it")

    # 7. loot from the trays, and none from an empty one
    b = ctx.bed()
    plain(b)
    b.tray("clotsilk", 1.0)
    b.tray("medicine", 1.0)
    for verb, res in (("splint", "medicine"), ("silk", "clotsilk")):
        ctx.check(bool(b.act(verb)), "%s is taken from the tray" % verb)
        ctx.near("%s: the tray is one less" % verb, b.tray(res), 0.0, tol=1e-6)
        ctx.check(not b.act(verb), "%s: nothing from an empty tray" % verb)

    # 8. two women, two parts to play: the healer's modes are the step's, the patient's the board's; her pain shows
    seen = {0: set(), 1: set()}
    for k in range(4):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_shin", "r_forearm", bleed=0.1)
        other = b.put("angry" if k % 2 else "calm", slot=1)
        if k >= 2:
            her.pin(pain=0.8)
        b.run(60, every=10, until=lambda *a: [seen[w.slot].add(w.mode) for w in (her, other) if w.mode] and False)
    ctx.check(seen[1] & {"tend", "hide", "chat"} and not seen[1] & {"pain", "calm", "plead"}, "the healer tends, hides or talks: %s" % sorted(seen[1]))
    ctx.check("pain" in seen[0] and not seen[0] & {"tend", "hide", "chat"}, "the patient in pain shows it: %s" % sorted(seen[0]))

    # 9. limbs only: a wound of the head or the trunk is left alone, and she is sent where it is looked after
    for part in ("head", "neck", "abdomen", "back"):
        b = ctx.bed()
        plain(b)
        b.tray("clotsilk", 3.0)
        her = b.woman("rested")
        p = her.n.body.parts[part]
        p["bleed"], p["infect"] = 0.5, 0.5
        b.put(her, slot=0)
        b.run(3)
        ctx.check(her.ah["trunk"] == 1 and not her.ah["mended"], "a wound of the %s: she is for a cradle, not mended" % part)
        b.run(9)
        ctx.check(not p["dressed"] and p["infect"] >= 0.499 and b.tray("clotsilk") == 3.0 and "dress" not in b.words(), "a wound of the %s is not touched" % part)

    # 10. a woman with no craft teaches the hive none, near and far, and has nothing copied from her; her hands still ease
    for skill, want in ((0.0, 0.0), (0.35, 0.5), (0.9, 1.0)):
        b = ctx.bed()
        plain(b)
        her = patient(b, "l_shin")
        other = healer(b, skill)
        other.pin(hide=A.HIDE_BG)
        to_knit(b)
        m = ECO.study(b.hive, "medicine")
        b.run(GH)
        near = ECO.study(b.hive, "medicine") - m
        b.leave(her)
        b.leave(other)
        m = ECO.study(b.hive, "medicine")
        b.far(GH, 5)
        far = ECO.study(b.hive, "medicine") - m
        full = A.LEARN_H * b.rate() * (1.0 - A.HIDE_K * A.HIDE_BG)
        ctx.near("skill %.2f: the medicine learned from her in a game hour" % skill, near, want * full, tol=0.03 * full)
        ctx.near("skill %.2f: the same out of the world" % skill, far, near, tol=0.03 * full)

    # 11. a healer's skill quickens the knit; a splint from the rack too, and the Drones bring each thing by its own chore
    got = []
    for skill in (None, 0.8):
        b = ctx.bed()
        plain(b)
        patient(b, "l_shin")
        if skill:
            healer(b, skill)
        to_knit(b)
        k0 = rec(b)["inj"]["l_shin"][4]
        b.run(GH)
        got.append(rec(b)["inj"]["l_shin"][4] - k0)
    ctx.near("a skilled healer's care", got[1] / got[0], 1.0 + A.CARE_K * 0.8, rel=0.02)
    b = ctx.bed()
    b.nominal()
    b.tray("medicine", 1.0)
    b.stock("medicine", 5.0)
    patient(b, "l_shin")
    to_knit(b, cast=False)
    ctx.check(rec(b)["x"] is True and b.tray("medicine") == 0.0, "a break is set with the splint from the rack")
    ctx.check("splint" in b.open_chores(), "the empty rack calls a Drone")
    b.tray("clotsilk", 1.0)
    m = b.used("medicine")
    ctx.check(b.do("carry") is True and b.used("medicine") == m and b.tray("medicine") == 0.0, "a dressing brought is a dressing, nothing else")
    ctx.check(b.do("splint") is True, "a splint brought to the rack")
    ctx.near("the rack has it", b.tray("medicine"), 1.0, tol=1e-6)
    b.run(2)
    ctx.check((b.dev["st"]["roll"], b.dev["st"]["spl"]) == (int(b.tray("clotsilk")), 1), "the rack shows its true number of pieces (%s)" % b.dev["st"])
    b = ctx.bed()
    b.nominal()
    b.tray("clotsilk", 3.0)
    b.tray("medicine", 1.0)
    b.run(2)
    was = b.dev["st"]["roll"]
    patient(b, "l_shin", bleed=0.2)
    b.run(2)
    ctx.check(was == 3 and b.dev["st"]["roll"] == 2 and b.dev["st"]["silk"] == 3, "a roll leaves the rack for the limb it binds (%d, %s)" % (was, b.dev["st"]))
    b.run(60, until=lambda *a: rec(b)["ph"] == "knit")
    ctx.check(b.dev["st"]["spl"] == 0, "and the splint for the break it holds (%s)" % b.dev["st"])

    # 12. the way out is seen on the machine step by step: the bands hang, then the fingers fold, then the cage opens with her
    b = ctx.bed()
    plain(b)
    her = patient(b, "l_shin")
    to_knit(b)
    st = b.dev["st"]
    was = dict(st)
    ctx.check(was["tie"] == 1 and was["cg"] >= 0.99, "in resin: the bands drawn, the cage shut")
    ctx.check(b.k.snap(b.H, b.dev, 0, her, {}).keys() == {"u"}, "her hold leaves the limb to the tile (a key of it here would win over what is drawn)")
    b.act("bands", 0)
    one = dict(st)
    b.act("fingers", 0)
    two = dict(st)
    b.act("free", 0)
    ctx.check(one["tie"] == 0 and one["cg"] == was["cg"] and one["fing"] > 0.0, "the bands loosened: only they hang (%s)" % one)
    ctx.check(two["fing"] == 0.0 and two["cg"] == was["cg"], "the fingers lifted: they fold (%s)" % two)
    ctx.check(her.dev is None and st["cg"] <= 0.25 and st["lim"] == 0, "she is out: the cage stands open (%s)" % st)

    # ... and the override opens it all at once, while she is still in it
    b = ctx.bed()
    plain(b)
    patient(b, "l_shin")
    to_knit(b)
    st = b.dev["st"]
    ctx.check(isinstance(st["clue"]["set"][0], (list, tuple)) and len(st["clue"]["set"][0]) == 2,
              "the two rings lit on her limb are the board's own answer, st.clue.set[0] (%s)" % st["clue"])
    b.k.emergency(b.H, b.hive, b.dev, 0)
    b.run(1)
    ctx.check(st["cg"] <= 0.1 and st["tie"] == 0 and st["fing"] == 0.0, "the override: bands, fingers and cage at once (%s)" % st)

    # ... and nobody pours a draught into a woman who is out of her senses: nothing given, nothing spent
    b = ctx.bed()
    plain(b)
    her = patient(b, "l_shin")
    b.eco["stock"]["medicine"] = 3.0
    for p in her.body.parts.values():
        p["pain"] = 0.5
    her.body.consciousness, her.body.unconscious = 0.1, True
    ctx.check(b.k.vals(b.H, b.hive, b.dev, 0, her.n, {})["out"] is True, "the panel knows she is out of her senses")
    said = b.k.do_draught(b.H, b.hive, b.dev, 0, None, "p", None)
    ctx.check(said == A.CANNOT_DRINK and b.eco["stock"]["medicine"] == 3.0 and her.body.parts["l_shin"]["pain"] == 0.5, "no draught for her while she is out (%s)" % said)
    her.body.consciousness, her.body.unconscious = 1.0, False
    ctx.check(b.k.do_draught(b.H, b.hive, b.dev, 0, None, "p", None) is None and b.eco["stock"]["medicine"] == 2.0
              and her.body.parts["l_shin"]["pain"] < 0.3, "awake she drinks it, and hurts half as much")

    # 13. whatever a damaged save holds, the arbour reads it and goes on
    rnd = random.Random(99)
    junk = [None, [], {}, "x", -1, 1e9, float("nan"), float("inf"), True, [[]], {"a": 1}, [1, 2], {"l_shin": None}, {"l_shin": [1]}, {(1, 2): 3},
            {"l_shin": [True, 0, 0, False, "x"]}, {"zz": [True, 0, 0, False, 0.1]}, "set", "knit", "feel", 7, ["l_shin"], [["l_shin"]]]
    base = ctx.bed()
    plain(base)
    h0, h1 = patient(base, "l_shin"), base.put("rested", slot=1)
    base.run(40)
    broke = {}
    for _ in range(300):
        t = base.twin()
        d, w, v = t.dev, rnd.random(), copy.deepcopy(rnd.choice(junk))
        if w < 0.65:
            what = rnd.choice(sorted(set(A.FRESH) | set(A.FRESH1)))
            d["proc"]["s"][rnd.choice((0, 0, 1))][what] = v
        elif w < 0.75:
            what, d["proc"]["s"] = "s", v
        elif w < 0.8:
            what, d["proc"]["job"] = "job", v
        elif w < 0.9:
            what, d["tray"] = "tray", v
        else:
            what = rnd.choice(("inj", "bound"))
            t.women[h0.nid].med[what] = v
        n0, n1, idx = t.women[h0.nid].n, t.women[h1.nid].n, t.H.s.npcs.index
        args = (t.H, t.hive, d)
        for hook, fn in (("vals", lambda: t.k.vals(*args, 0, n0, {})), ("exposure", lambda: t.k.exposure(*args, 0, n0, {})),
                         ("tick 0", lambda: t.k.tick(*args, 0, n0, n0.d["ahold"], 1.0, t.now)), ("tick 1", lambda: t.k.tick(*args, 1, n1, n1.d["ahold"], 1.0, t.now)),
                         ("work", lambda: t.k.work(*args, 1.0, t.now)), ("bg 0", lambda: t.k.bg(*args, 0, h0.nid, idx[h0.nid], 50.0, t.now)),
                         ("bg 1", lambda: t.k.bg(*args, 1, h1.nid, idx[h1.nid], 50.0, t.now)), ("catch_up", lambda: t.k.catch_up(*args, 0, n0, n0.d["ahold"], 50.0, t.now))):
            try:
                fn()
            except Exception as e:
                broke["%s, %s" % (hook, what)] = "%r: %r" % (v, e)
    ctx.check(not broke, "300 damaged records, every hook: %s" % (sorted(broke.items())[:4] or "none raises"))
