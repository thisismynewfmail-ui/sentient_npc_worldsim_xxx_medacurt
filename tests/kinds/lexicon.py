"""The Lexicon Well (WP-D6.3): what is this kind's alone (plan.md WP-D6.3): her town's lexicon +0.08 a game hour of answers;
10 of the hoard's things named and routed a game hour, each to its sink; the horn lets her be at hoarse 0.6; the tray is the
hoard's own head, so a thing taken from it is that very thing, its owner's name still on it; lies and silence reach the Masks."""
from sentient.hollow import dev_lexicon as LX
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as LG


def goods(n=1, owner="wA"):
    """n of each of the five sorts, in turn, as a haul brings them."""
    keys = ("bread", "iron_knife", "bandage", "coin_purse", "gem_ruby")
    return [dict({"k": k, "n": 1, "from": "a kitchen"}, **({"coins": 6} if k == "coin_purse" else {}), owner="%s%d" % (owner, i)) for i in range(n) for k in keys]


def _own_thing(bed, her, t):
    LG.hoard_add(bed.hive, [{"k": "pocket_watch", "n": 1, "owner": her.nid}], "haul")


def _known_thing(bed, her, t):
    her.n.mind.rel.setdefault("wK", {}).update(like=0.8)
    LG.hoard_add(bed.hive, [{"k": "pocket_watch", "n": 1, "owner": "wK"}], "haul")


def _some_things(bed, her, t):
    if len(bed.hive.get("vault_q") or ()) < 12:
        LG.hoard_add(bed.hive, goods(4), "haul")
    if f(bed.dev["proc"].get("load")) < 2:
        bed.dev["proc"]["load"] = LX.LOAD


def f(v):
    return float(v or 0.0)


def _salt(bed, her, t):
    if t < 4:
        _some_things(bed, her, t)
    elif bed.dev["proc"].get("rec"):
        bed.act("salt")


REACH = {
    "item": _some_things,
    "own": lambda bed, her, t: (_own_thing(bed, her, t), bed.dev["proc"].update(load=LX.LOAD)),
    "known": lambda bed, her, t: (_known_thing(bed, her, t), bed.dev["proc"].update(load=LX.LOAD)),
    "hush": lambda bed, her, t: bed.act("rest") if t > 2 else None,
    "salted": _salt,
    "spent": lambda bed, her, t: her.set(hoarse=0.5999) if t < 2 else None,
    "phrase": lambda bed, her, t: bed.act("speak", 0, "help"),
    "hoarse": lambda bed, her, t: her.set(hoarse=0.58, energy=0.3),
    "silence": lambda bed, her, t: her.set(anger=0.9, stubborn=1.0, proud=1.0, courage=1.0, willpower=1.0, fear=0.0, outgoing=0.0),
    "lie": lambda bed, her, t: her.set(intellectual=1.0, kind=1.0, courage=1.0, fear=0.0, anger=0.3),
    "endure": lambda bed, her, t: her.set(disciplined=1.0, calm=1.0, fear=0.0, anger=0.0, courage=0.2, stubborn=0.0, willpower=0.6),
    "verb:salt": _some_things,
    "verb:take": _some_things,
}


def checks(ctx):
    GH = ctx.GH
    # ---- the plan's numbers: +0.08 a game hour of willing answers; 10 things a game hour, each to its sink
    bed = ctx.bed(mind=False)
    LG.hoard_add(bed.hive, goods(8), "haul")
    bed.unit("drone")
    bed.away()
    her = bed.put("rested")
    her.n.d["town"] = her.sm["town"] = "tA"
    was = {k: ECO.stock_of(bed.hive, k) for k in ("food", "tools", "medicine")}
    coins = f(bed.hive.get("money"))
    bed.run(GH)
    ctx.near("an hour of willing answers teaches the hive 0.08 of her town's talk", ECO.study(bed.hive, "lexicon", "tA"),
             0.08, tol=0.0008)
    tot = bed.dev["proc"]["tot"]
    ctx.near("ten things named and sent on in that hour", sum(tot.get(k, 0) for k in LX.ROUTES), 10, tol=1.0)
    ctx.check(all(tot.get(k) for k in LX.ROUTES), "all five mouths fed, from five sorts of loot (%s)" % tot)
    ctx.check(all(ECO.stock_of(bed.hive, k) >= was[k] + tot[k] - 0.6 for k in was) and f(bed.hive.get("money")) > coins,
              "the food, tools and medicine are in their stocks, the coins in the purse")
    kept = [s for s in bed.hive["vault_q"][:LX._sorted(bed.hive)]]
    ctx.check(kept and all(s["k"] == "gem_ruby" and str(s["owner"]).startswith("wA") for s in kept),
              "the valuables went back up as bait, their owners' names on them (%d)" % len(kept))
    rec = [r for r in bed.eco["stats"]["routed"] if r.get("by") == "lexicon"]
    ctx.check(rec and all(r.get("owner") for r in rec), "every thing routed is remembered with whose it was (%d)" % len(rec))
    ctx.near("the hour cost her voice 0.08", her.med["hoarse"], 0.08, rel=0.03)

    lex = ECO.study(bed.hive, "lexicon", "tA")
    her.leave() if hasattr(her, "leave") else bed.H.devices.release(her.n, "freed")
    bed.run(24 * GH, scale=20.0)
    ctx.near("with nobody to talk, her town's talk fades by 0.05 a game day", lex - ECO.study(bed.hive, "lexicon", "tA"), LX.DECAY_D, tol=0.002)

    # ---- the player's own voice through the wall
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(5)
    t0 = her.feel("trust")
    ok = bed.act("speak", 0, "help")
    bed.run(2)
    ctx.check(ok and any(x.get("why") == "a voice that asked me nothing" for x in her.n.mind.sources.get("trust", ())),
              "a voice from outside that asks her nothing: she trusts it a little (%.2f, was %.2f)" % (her.feel("trust"), t0))

    # ---- will: what she keeps back, what she says wrong
    a, b = ctx.beds(2, mind=False)
    for x, pin in ((a, dict(silence=1.0)), (b, dict(lie=1.0))):
        w = x.put("rested")
        w.n.d["town"] = w.sm["town"] = "tB"
        w.pin(**pin)
        x.run(GH)
    full = ECO.study(b.hive, "lexicon", "tB")
    ctx.near("a held tongue: the horn learns x (1 - 0.7)", ECO.study(a.hive, "lexicon", "tB"), 0.08 * 0.3, tol=0.0008)
    ctx.check(LX.lie_share(b.hive, "tB") > 0.98 and LX.slip_factor(b.hive, "tB") > 1.5,
              "a liar's town: the lexicon grows (%.3f) and every word of it is false: a Mask's slips there x %.2f"
              % (full, LX.slip_factor(b.hive, "tB")))
    ctx.check(LX.slip_factor(a.hive, "tB") < 1.0, "an honest word helps a Mask pass (slips x %.2f)" % LX.slip_factor(a.hive, "tB"))
    liar = LX.noted_slip(b.hive, "tB", b.now)
    ctx.check(liar and b.hive["notes"][liar].get("lie") == 1 and LX.noted_slip(a.hive, "tB", a.now) is None,
              "a slip in the liar's town is noted against her, and never against the one who only kept quiet")
    ctx.check(all(LX.town_word("t%d" % t, k, True, n) != LX.town_word("t%d" % t, k) for t in range(6) for k in
                  ("iron_knife", "bread", "candle", "gem_ruby", "rope", "book") for n in range(3)),
              "a lie is never by accident her town's true word")

    # ---- the voice's floor, and the rest that no clock pays for
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    her.set(hoarse=0.595)
    bed.run(40)
    ctx.check(abs(her.med["hoarse"] - 0.6) < 1e-6 and "spent" in bed.words(), "the horn lets her be at hoarse 0.6 (%.4f)"
              % her.med["hoarse"])
    lex = dict(bed.eco["study"]["lexicon"])
    bed.run(20)
    ctx.check(all(v <= lex[k] for k, v in bed.eco["study"]["lexicon"].items()), "... and learns nothing more from her")
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    bed.run(5)
    end, h0 = her.ah.get("end_t"), her.med["hoarse"]
    ok = bed.act("rest")
    bed.run(45)
    ctx.check(ok and her.med["hoarse"] == h0 and her.ah.get("end_t") == end,
              "a rested voice: an hour of nothing asked, and her session ends when it would have (%s)" % (ok.text or ok.code))
    bed.run(15)
    ctx.check(her.med["hoarse"] > h0, "... after which the horn turns back to her")

    # ---- the tray: carried by the hive's hand, read off the hoard, robbed by identity
    bed = ctx.bed(mind=False)
    LG.hoard_add(bed.hive, goods(3), "haul")
    bed.run(2)
    ctx.check(bed.dev["st"]["q"] == 0 and "carry" in bed.open_chores(), "watched, a bare tray waits for a Drone")
    ctx.check(not bed.k.carry(bed.H, bed.hive, bed.dev, "p") and bed.do("carry"), "a Drone's hand lays it, never the player's")
    bed.run(1)
    ctx.check(bed.dev["st"]["q"] == LX.Q_SHOW and bed.dev["st"]["it"] == "bread", "nine things on the tray, the oldest before the chair")
    n0, third = sum(s["n"] for s in bed.hive["vault_q"]), dict(LX.waiting(bed.hive)[2][1])
    got = bed.act("take", None, 2)
    mine = [s for s in bed.H.s.player.inv.slots if s and s.get("owner")] if hasattr(bed.H.s.player.inv, "slots") else []
    ctx.check(got and mine and mine[0]["k"] == third["k"] and mine[0]["owner"] == third["owner"],
              "the third thing on the tray is taken as itself: %s, %s's (%s)" % (third["k"], third["owner"], got.text or got.code))
    ctx.check(sum(s["n"] for s in bed.hive["vault_q"]) == n0 - 1, "... and the hoard is one thing the poorer")

    # ---- sabotage: a salted record, swapped plaques
    bed = ctx.bed(mind=False)
    LG.hoard_add(bed.hive, goods(8), "haul")
    bed.unit("drone")
    bed.away()
    her = bed.put("rested")
    her.n.d["town"] = her.sm["town"] = "tC"
    bed.run(2 * GH)
    v0 = ECO.study(bed.hive, "lexicon", "tC")
    bed.come_near()
    s = bed.act("salt")
    ctx.near("the salted record: an hour's words gone (%s)" % s.code, v0 - ECO.study(bed.hive, "lexicon", "tC"), 0.08, tol=0.002)
    ctx.check(bed.dev["st"]["salt"] == 1 and not bed.act("salt"), "the horn greys, and there is nothing new to spoil")
    food = ECO.stock_of(bed.hive, "food")
    bed.dev["proc"].update(swap=3, load=LX.LOAD)
    n = bed.dev["proc"]["n"]
    bed.run(0.31 * GH)
    ctx.check(bed.dev["proc"]["n"] == n + 3 and ECO.stock_of(bed.hive, "food") <= food and not bed.dev["proc"]["swap"],
              "swapped plaques: three things named (%d), and none of them fed the hive (food %.2f, was %.2f)"
              % (bed.dev["proc"]["n"] - n, ECO.stock_of(bed.hive, "food"), food))

    # ---- far away: one long step is the many short ones
    a, b = ctx.beds(2, near=False, mind=False)
    for x in (a, b):
        LG.hoard_add(x.hive, goods(60), "haul")
        x.unit("drone")
        w = x.put("rested", out=True)
        x.nid = w.nid
    a.far(400, 1)
    b.far(400, 400)
    pa, pb = a.dev["proc"], b.dev["proc"]
    ctx.check(pa["n"] == pb["n"] and abs(pa["acc"] - pb["acc"]) < 0.01 and pa["tot"] == pb["tot"] and
              [x["w"] for x in pa["ans"]] == [x["w"] for x in pb["ans"]],
              "eight hours unseen in one step or in 400: the same %d things, the same words (%s / %s)" % (pa["n"], pa["tot"], pb["tot"]))
    ctx.near("... the same hoarseness, stopped at the floor", a.H.s.npcs.index[a.nid]["med"]["hoarse"],
             b.H.s.npcs.index[b.nid]["med"]["hoarse"], tol=0.001)
    la, lb = a.eco["study"]["lexicon"], b.eco["study"]["lexicon"]
    ctx.check(set(la) == set(lb) and all(abs(la[k] - lb[k]) < 0.005 for k in la), "... and the same talk learned (%s / %s)" % (la, lb))
    return ctx.results
