"""Palate (block 589): what is this kind's alone - the gel an item gives by its own nutrition, the salt crust with and
without a taster, the cup that goes away from a queasy woman and never comes nearer than 0.04 m, the home flavour and the
lock that sours it."""
import re

from sentient.hollow import economy as ECO


def _made(ctx, held, study=0.0, secs=100.0):
    """(items digested, gel, salt) over secs, no mind."""
    bed = ctx.bed(mind=False)
    if held:
        bed.put("rested")
    bed.eco["study"]["gel_q"] = study
    bed.run(50.0)                                       # (the queue fills)
    p = bed.dev["proc"]
    salt = lambda: bed.made("salt") + float((bed.dev.get("tray") or {}).get("salt") or 0.0)      # noqa: E731
    a = (2.0 * (p["b"] + p["bt"]), bed.made("gel"), salt(), bed.eco["study"]["gel_q"])
    bed.run(secs)
    p = bed.dev["proc"]
    return (2.0 * (p["b"] + p["bt"]) - a[0], bed.made("gel") - a[1], salt() - a[2],
            (a[3] + bed.eco["study"]["gel_q"]) / 2.0, p["pts"])


def _home(bed, her, t):
    """The gut has learned her town."""
    town = bed.k.town_of(bed.H, bed.dev)
    if town is None:
        her.n.d["town"] = town = "t1"
    bed.eco["study"]["home"] = {town: 1.0}
    if bed.dev.get("proc"):
        bed.dev["proc"]["home"] = town
        bed.dev["st"]["home"] = 1


def _queasy(bed, her, t):
    her.set(nausea=0.38, disgust=0.9)


def _foul(bed, her, t):
    if bed.dev.get("proc"):
        bed.dev["proc"]["foul"] = 0.6


def _fed(bed, her, t):
    if t == 1:
        bed.H.s.player.inv.add({"k": "bread", "n": 1})
        bed.act("feed")


def _sour(bed, her, t):
    if t == 1:
        bed.act("crop")
        bed.act("valves", arg=list((bed.dev["st"].get("clue") or {}).get("sour") or ()))


def _homegel(bed, her, t):
    _home(bed, her, t)
    bed.stock("gel", 60.0)
    if t == 3:
        bed.act("homegel")


REACH = {"home": _home, "remember": _home, "nausea": _queasy, "foul": _foul, "fed": _fed, "sour": _sour,
         "verb:homegel": _homegel}
GOES_ON = {"gel": "the gut digests with nobody in the fold; her stop only sends the cup away (gel_q and home stop with it)",
           "salt": "the same: half the crust comes with no taster at all"}


def checks(ctx):
    from sentient.hollow import dev_palate as M
    # ---- the ledger: by the item, not by the hour
    for held in (True, False):
        ate, gel, salt, q, pts = _made(ctx, held)
        who = "with a taster" if held else "with nobody in the fold"
        ctx.near("items digested in two game hours " + who, ate, 8.0)
        ctx.near("gel of those items at 0.04 a nutrition point " + who, gel, ate * pts * 0.04 * (1.0 + 0.5 * q))
        ctx.near("salt crust " + who, salt, 2.0 * 0.03 * (1.0 if held else 0.5) + 0.03 * ate)
    ate, gel, _, q, pts = _made(ctx, False, study=0.8)
    ctx.near("gel at a quality of 0.8", gel, ate * pts * 0.04 * (1.0 + 0.5 * q))

    bed = ctx.bed(mind=False)
    ctx.check("carry" not in bed.open_chores(), "a new gut has its first meals in it: no Drone is called")
    bed.line("torque", 0.0)
    bed.run(200.0)
    ctx.check(bed.dev["proc"]["q"] < M.Q_LOW and "carry" in bed.open_chores(), "with the belts still the queue runs low and a Drone is called (%.2f)" % bed.dev["proc"]["q"])

    # ---- the cup: withdrawn at 0.4, back under 0.3, and never while she is failing or it was sent away
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(20.0)
    k, dev = bed.k, bed.dev
    ctx.check(k.offers(dev, bed.now), "the cup is offered to a woman who is well")
    dev["proc"]["nau"] = her.body.nausea = 0.4
    bed.run(2.0)
    ctx.check(dev["proc"]["sick"] and not k.offers(dev, bed.now) and not dev["st"]["cup"], "at a nausea of 0.4 the cup goes away by itself")
    high = her.body.nausea
    bed.run(10.0)
    ctx.check(her.body.nausea < high, "her stomach settles while it is away (%.2f -> %.2f)" % (high, her.body.nausea))
    bed.run(30.0)
    ctx.check(not dev["proc"]["sick"], "it comes round again once she is under 0.3")
    her.body.thirst, her.body.unconscious = 0.8, True
    got = bed.act("rinse")
    ctx.check(not got.ok and her.body.thirst == 0.8, "no water for a woman who is not awake (%s)" % got.text)
    her.body.unconscious = False
    dev["tray"] = {"salt": 3.6}
    k.work(bed.H, bed.hive, dev, 1.0, bed.now)
    ctx.check(dev["st"]["salt"] == int(dev["tray"]["salt"]) == 3, "the dish shows the whole cakes in its tray, no more (%r)" % dev["st"]["salt"])
    got = bed.act("cup")
    q0 = bed.eco["study"]["gel_q"]
    bed.run(50.0)
    ctx.check(got.ok and not dev["st"]["cup"] and bed.eco["study"]["gel_q"] <= q0,
              "the player's hand sends it away for the whole session, and the gut learns nothing more from her")

    # ---- the taste of home, and the order lock that sours it
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    town = k.town_of(bed.H, bed.dev)
    if town is None:
        her.n.d["town"] = town = "t1"
    bed.eco["study"]["home"] = {town: 1.0}
    bed.run(5.0)
    bed.stock("gel", 60.0)
    got = bed.act("homegel")
    pot = [i for i in bed.H.s.player.inv.slots if i and i.get("k") == "home_gel"]
    ctx.check(got.ok and pot and pot[0].get("town") == town and str(pot[0].get("name", "")).startswith("Gel of "),
              "a pot of it carries her town's name (%s; %r)" % (got.text, pot[:1]))
    seen = 0
    for _ in range(7):
        bed.run(25.0)
        seen += bed.dev["st"]["home"]
    ctx.check(3 <= seen <= 7, "a gut that knows her town well makes most batches taste of it (%d of 7)" % seen)
    ctx.check(0.0 < her.med["hush"] <= 0.6, "it hushes her, under its cap (%.3f)" % her.med["hush"])
    order = (bed.dev["st"].get("clue") or {}).get("sour") or [0, 1, 2]
    got = bed.act("valves", arg=list(order))
    ctx.check(not got.ok and not bed.dev["st"]["sour"], "the valves do not turn while the crop is open (%s)" % got.text)
    ctx.check(bed.act("crop").ok and bed.dev["proc"]["shut"], "the crop valve closes")
    order = (bed.dev["st"].get("clue") or {}).get("sour")
    ctx.check(isinstance(order, (list, tuple)) and sorted(order) == [0, 1, 2], "the lock's clue is an order of three (%r)" % (order,))
    if order:
        bad = bed.act("valves", arg=list(reversed(order)))
        ctx.check(not bed.dev["st"]["sour"], "the wrong order turns nothing (%s)" % bad.text)
        gel0 = bed.made("gel")
        ctx.check(bed.act("valves", arg=list(order)).ok and bed.dev["st"]["sour"] == 1 and not bed.dev["st"]["home"], "the right one sours the homecoming")
        bed.run(50.0)
        ctx.check(bed.made("gel") - gel0 > 0.5 and not bed.dev["st"]["home"], "the gel still comes, and tastes of nobody's home")
    ctx.check(bed.do("service") and not bed.dev["st"]["sour"] and not bed.dev["proc"]["shut"], "a Wright puts the crop back as it was")

    # ---- her mind: every mode of the row is come to by her own scores
    want, seen = set(ctx.field("mind")["modes"]), set()
    for name, how in (("nausea", _queasy), ("remember", _home), (None, None)):
        for who, over in (("rested", {}), ("angry", {}), ("calm", {}), ("worst", {})):
            if want <= seen or (name in seen):
                continue
            bed = ctx.bed()
            her = bed.put(who, **over)
            for t in range(60):
                if how is not None:
                    how(bed, her, t)
                bed.run(1.0)
                rt = getattr(her.n, "ahold_rt", None) or {}
                seen.add(rt.get("cm"))
    ctx.check({"nausea", "remember"} <= seen, "a queasy woman's stomach and a spoon of home each take her mind (%s)" % sorted(want & seen))

    # ---- the player's words reach her by the mind's own door (captive_mind._heard, not the device's event list)
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(3.0)
    got = bed.act("speak", slot=her.slot, arg="help")
    was = her.feel("hope")
    bed.run(2.0)
    ctx.check(got.ok and her.mode == "watch" and her.feel("hope") > was, "a voice at the fold: she looks up from the cup (%s), hope %.2f -> %.2f" % (
        her.mode, was, her.feel("hope")))

    # ---- an idle gut asks for nobody: the hive keeps its rested women for the work there is
    bed = ctx.bed(nominal=False)
    st = bed.dev["st"]
    bed.stock("food", 20.0)
    bed.eco["line"]["water"] = 1.0
    bed.run(60.0)
    ctx.check(st["on"] and ECO.usable(bed.dev), "with food on the belts it is a place like any")
    bed.stock("food", 0.0)
    bed.run(1000.0)
    ctx.check(not st["on"] and not ECO.usable(bed.dev) and bed.dev["proc"]["q"] < 0.1,
              "no food for hours: what lay in it is digested (%.2f left), and it rests" % bed.dev["proc"]["q"])
    bed.stock("food", 20.0)
    bed.run(25.0)
    ctx.check(st["on"] and bed.dev["proc"]["run"] > 0, "a batch's worth in the vaults wakes it (pace %.2f)" % bed.dev["proc"]["run"])
    bed.eco["line"]["water"] = 0.0
    bed.dev["sat"]["water"] = 0.0
    bed.dev["proc"]["run"] = 0.0
    bed.k.wake(bed.hive, bed.dev)
    ctx.check(not st["on"], "without water it rests too")
    bed.dev["proc"]["stopped"] = True
    bed.eco["line"]["water"] = 1.0
    bed.k.wake(bed.hive, bed.dev)
    ctx.check(not st["on"], "and a stopped one does not start itself")

    # ---- she sits where the model has its seat
    js = ctx.js("kind")
    s = [float(v) for v in re.search(r"const SEAT = \[([^\]]+)\]", js).group(1).split(",")]
    ctx.check(s == [0.0, M.SEAT_H, -M.SEAT_FWD], "her place on the server is the model's seat %s" % (s,))
    from sentient.hollow import devices as DV
    ctx.check(not DV.TILE_V2 or "ax" not in (bed.tile().get("g") or {}), "the model stands at its anchor: the tile gives no other origin (needs.md)")
    air = float(re.search(r"CUP_AIR = ([\d.]+)", js).group(1))
    ctx.check(air >= 0.04, "the cup is held no nearer than %.2f m" % air)
    return ctx.results


def world(ctx, w):
    st = w.dev.get("st") or {}
    ctx.check(set(st) >= {"bt", "home", "cup", "gel", "sour", "salt"}, "the fold publishes its state in the real hive")
