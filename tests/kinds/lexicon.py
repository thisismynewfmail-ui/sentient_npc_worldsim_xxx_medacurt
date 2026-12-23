"""The Lexicon Well (WP-D6.3): what is this kind's alone (plan.md WP-D6.3): her town's lexicon +0.08 a game hour of answers;
10 of the hoard's things named and routed a game hour, each to its sink; the horn lets her be at hoarse 0.6; the tray is the
hoard's own head, so a thing taken from it is that very thing, its owner's name still on it; lies and silence reach the Masks."""
import os
import re

from sentient.hollow import dev_lexicon as LX
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as LG
from sentient.items import items as I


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

    _salted_twice(ctx)
    _nobody_to_ask(ctx)
    _silence_shows(ctx)
    _where_it_goes(ctx)
    _plain_english(ctx)
    _junk(ctx)
    _her_best(ctx)
    _seen(ctx)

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


# ------------------------------------------------------------------------------------------ what the first verdict found
def _bed(ctx, mind=False, n=8, load=True):
    bed = ctx.bed(mind=mind)
    if n:
        LG.hoard_add(bed.hive, goods(n), "haul")
    bed.unit("drone")
    her = bed.put("rested")
    if load:
        bed.dev["proc"]["load"] = LX.LOAD
    return bed, her


def _vals(bed, her):
    return bed.k.vals(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)


def _logged(bed):
    return [str(e.get("text")) for e in bed.H.devices.logs.get(bed.dev["id"]) or ()]


def _salted_twice(ctx):
    """An hour of words can be spoiled once: not again in the next minute, however often it is pressed."""
    GH = ctx.GH
    bed, her = _bed(ctx)
    lex = bed.eco["study"]["lexicon"]
    lex.update(tX=0.9)
    bed.run(5)
    first = bed.act("salt")
    after = lex["tX"]
    bed.run(5)
    again = bed.act("salt")
    bed.run(GH / 2 - 5)
    half = bed.act("salt")
    ctx.check(first and not again and not half and lex["tX"] > after - 0.01,
              "a salted record: pressed again after 5 s and after half an hour there is nothing new to spoil (%s, %s; a town at %.3f, was %.3f)"
              % (again.code, half.code, lex["tX"], after))
    bed.run(GH / 2 + 1)
    ctx.check(bed.act("salt"), "... and after a full hour of new words there is")


def _nobody_to_ask(ctx):
    """A woman who does not hear the horn answers nothing; one who cannot swallow is given nothing to drink."""
    for what in ("unconscious", "failing"):
        bed, her = _bed(ctx)
        bed.run(5)
        lex, pr = dict(bed.eco["study"]["lexicon"]), bed.dev["proc"]
        h0, n0 = her.med["hoarse"], pr["n"]
        asked = bed.snap(her).get("ask")
        for _ in range(20):
            if what == "unconscious":
                her.body.consciousness, her.body.unconscious = 0.05, True
            else:
                her.ah["ease"] = True
            bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now + 1.0)
            if what == "unconscious":
                bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, bed.now + 1.0)
            bed.H.s.clock.t += 1.0
        v = _vals(bed, her)
        ctx.check(asked == 1 and pr["n"] == n0 and her.med["hoarse"] == h0 and
                  all(x <= lex.get(k, 0.0) for k, x in bed.eco["study"]["lexicon"].items()),
                  "%s: nothing named (%d, was %d), nothing learned, her voice not worn" % (what, pr["n"], n0))
        ctx.check(v["ask"] == 0 and v["horn"] == "waiting" and v["hoarse_rate"] == 0 and "wants" not in v["word"] and
                  bed.k.snap(bed.H, bed.dev, 0, her.n, her.ah)["ask"] == 0 and
                  bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm) == {"hoarse": 0.0},
                  "... and the panel, the horn and the forecast all say so (%r)" % v["word"])
        if what == "unconscious":
            her.body.thirst = 0.4
            r = bed.act("water")
            ctx.check(not r and her.body.thirst == 0.4 and bed.k.do_water(bed.H, bed.hive, bed.dev, 0, None, "p", None) == LX.NO_SWALLOW,
                      "... and no water is poured into her (%s)" % (r.text or r.code))
    bed, her = _bed(ctx)
    her.set(hoarse=0.6)
    ctx.check(bed.snap(her).get("ask") == 0, "her voice worn through: the horn is told to ask nothing")


def _silence_shows(ctx):
    """What she keeps back is seen: the thing has no word, in the list, the log and aloud; and the tray tips all the same."""
    for pin in (1.0, 0.0):
        bed, her = _bed(ctx)
        her.pin(silence=pin, lie=0.0)
        bed.run(30)
        got, log = _vals(bed, her)["answers"], _logged(bed)
        none = [a for a in got if a["word"] == "nothing"]
        ctx.check(len(got) >= 5 and len(none) == (len(got) if pin else 0) and bool([x for x in log if "Kept." in x]) == (not pin)
                  and bool([x for x in log if "gives no name" in x]) == bool(pin) and bool(bed.H.devices.say.get(bed.dev["id"])) == (not pin),
                  "silence %.0f: of %d things %d stand without a word" % (pin, len(got), len(none)))
        ctx.check(sum(bed.dev["proc"]["tot"].get(k, 0) for k in LX.DESTS) == bed.dev["proc"]["n"] >= 5, "... and all went on their way")


def _where_it_goes(ctx):
    """What the tray, the log and the throats say of a thing is where the hoard's router then puts it."""
    bed, wrong, seen = ctx.bed(mind=False), [], set()
    for key in sorted(I.ITEMS):
        bed.hive["vault_q"] = []
        LG._st(bed.hive)["sorted"] = 0
        LG.hoard_add(bed.hive, [{"k": key, "n": 1}], "haul")
        it = dict(bed.hive["vault_q"][0])
        c, says, rt = LG.klass(it), LX.sink_of(it), LX.gullet_of(it)
        rec = LG.hoard_route(bed.hive, 1, by="lexicon")
        seen.add(c)
        if says != (rec[0]["to"] if rec else None) or (rt == 4) != (not rec) or (LX.route_of(it) in ("bait", "kept")) != (not rec) \
                or LX.route_of(it) not in LX.WHERE:
            wrong.append((key, says, rt, rec))
    ctx.check(not wrong and seen >= {"product", "food", "tools", "medicine", "money", "bait", None},
              "every one of %d sorts of thing goes where the tray says it will %s" % (len(I.ITEMS), wrong[:4]))
    bed, her = _bed(ctx, n=0)
    bed.hive["vault_q"], LG._st(bed.hive)["sorted"] = [], 0
    LG.hoard_add(bed.hive, [{"k": "salt", "n": 1, "owner": "wA"}], "haul")
    was = ECO.stock_of(bed.hive, "salt")
    bed.run(1)
    label = _vals(bed, her)["queue"][0]["label"]
    bed.run(5)
    ctx.check("stores" in label and bed.dev["proc"]["tot"].get("stores") == 1 and not bed.dev["proc"]["tot"].get("bait")
              and ECO.stock_of(bed.hive, "salt") > was, "a bag of salt is salt for the stores, not a Mask's bait (%r)" % label)


def _plain_english(ctx):
    """Every thing, every word a town can have for it, every way of saying it."""
    bad, n = [], 0
    many = "|".join(re.escape(w) for w in LX.NO_ART)
    rx = re.compile(r"\b(an?) (an?)\b|\ba [aeiou]|\ban [^aeiou]|\ban? (?:%s)\b|\bthe (?:an?|the)\b|[{}()]" % many, re.I)
    pools = {w for _t, ws in LX.WORDS for w in ws} | {w for ws in LX.CAT_WORDS.values() for w in ws}
    ctx.check(LX.NO_ART <= pools and not any(re.match(r"an? ", w) for w in pools), "the towns' words are bare, and each knows its article")
    for key in I.ITEMS:
        d = I.get(key) or {}
        tags = d.get("tags") or ()
        pool = next((ws for t, ws in LX.WORDS if t in tags), None) or LX.CAT_WORDS.get(d.get("cat")) or LX.CAT_WORDS[None]
        for w in pool:
            for tpl in LX.NAMING:
                n += 1
                s = LX.said_aloud(tpl, LX.thing_name(key), w)
                if rx.search(s) or not s[0].isupper():
                    bad.append(s)
    ctx.check(n > 5000 and not bad, "%d sentences said to the horn, all of them English %s" % (n, sorted(set(bad))[:4]))
    bed, her = _bed(ctx)
    bed.equip()
    bed.run(1)
    bed.act("take", None, 0)
    ctx.check(any("Owner of record: a stranger." in x for x in _logged(bed)), "a thing gone from the tray is logged under a name, not a possessive (%s)"
              % _logged(bed)[-1:])


def _junk(ctx):
    """A save with junk in it heals; it does not raise at every beat."""
    bad = []
    junk = (None, "x", [], {}, [1, "a"], -5, 1e308, float("nan"), True)
    cases = [("eco", k, j) for k in ("lexicon_lie", "lexicon_by") for j in junk] + \
            [("proc", k, j) for k in ("load", "load_t", "acc", "n", "rec", "rec_t", "lie", "mute", "gave", "town", "ans", "tot", "cur", "voice",
                                      "swap", "rest_until", "salted_t", "hush_t", "halt_t", "want", "log") for j in junk]
    for where, key, j in cases:
        for on in (True, False):
            bed, her = _bed(ctx, n=2)
            her.pin(lie=1.0)
            bed.run(1)
            (bed.eco if where == "eco" else bed.dev["proc"])[key] = j
            bed.dev["st"]["on"] = on
            try:
                for i in range(1, 8):
                    bed.k.work(bed.H, bed.hive, bed.dev, 1.0, bed.now + i)
                    bed.k.tick(bed.H, bed.hive, bed.dev, 0, her.n, her.ah, 1.0, bed.now + i)
                _vals(bed, her)
                bed.k.exposure(bed.H, bed.hive, bed.dev, 0, her.n, her.sm)
                LX.slip_factor(bed.hive, "t1")
                LX.noted_slip(bed.hive, "t1", bed.now)
                bed.k.session_done(bed.H, bed.hive, bed.dev, 0, her.nid, her.n, her.sm, bed.now)
            except Exception as e:
                bad.append((where, key, repr(j), on, repr(e)[:80]))
    bed, her = _bed(ctx)
    bed.dev["proc"].update({k: 1e308 for k in ("rest_until", "load_t", "rec_t", "salted_t", "hush_t", "halt_t", "swap", "load")})
    bed.run(2 * ctx.GH, scale=5.0)
    pr = bed.dev["proc"]
    ctx.check(her.med["hoarse"] > 0.05 and not bed.dev["st"]["salt"] and not pr["swap"] and pr.get("load_t", 0) <= bed.now and pr["load"] <= LX.LOAD,
              "... and a time that never comes holds nothing up (%s)" % {k: pr.get(k) for k in ("rest_until", "load_t", "salted_t", "swap", "load")})
    ctx.check(not bad, "junk in %d places of a save: healed, never raised %s" % (len(cases), bad[:3]))


def _her_best(ctx):
    """The hive notes the Well as what she is good for only if she gave it something true."""
    for pin, best in ((dict(silence=1.0), False), (dict(lie=1.0, silence=0.0), False), (dict(lie=0.0, silence=0.1), True)):
        bed, her = _bed(ctx, n=30)
        bed.away()
        her.pin(**pin)
        bed.run(3 * ctx.GH + 5, scale=5.0)
        note = (bed.hive.get("notes") or {}).get(her.nid) or {}
        ctx.check((note.get("best") == "lexicon") == best, "a session of %s: %s her best (%s)" % (pin, "noted as" if best else "never", note))


# the real device in Node (devices.js itself: a small world with one Well in it), driven through states one after another
DEVICE_JS = r"""
class C2 { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new C2(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import(DATA.three);
const { DeviceVisuals } = await import('./js/hollow/devices.js');
const H = 128, Y = 40, X = 8, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map();
const chunk = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} }); return chunks.get(k); };
const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (chunks.get((x >> 4) + ',' + (z >> 4)) || { ids: {} }).ids[idx(x, y, z)] ?? -1, getMeta: () => 0, getTile: () => null, lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg: { blocks: ['air', 'hollow_deck', 'hdev_lexicon'].map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) },
  entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
for (let a = -7; a <= 7; a++) for (let b = -7; b <= 7; b++) chunk(X + a, X + b).ids[idx(X + a, Y - 1, X + b)] = 1;
{ const c = chunk(X, X), i = idx(X, Y, X); c.ids[i] = 2; c.tiles[String(i)] = { type: 'hdev', kind: 'lexicon', dev: 'h1:lexicon:1', v: 1, f: 0, occ: ['w0'], pw: 0.9, st: { on: 1, it: 'bread', rt: -1, q: 1, salt: 0 }, cfg: {} }; }
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
for (const c of chunks.values()) D.onChunk(c);
const dev = D.devAt(X, Y, X);
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
const hold = { k: 'lexicon', m: 'answer', ask: 1, at: [X, Y, X], s: 0 };
game.entities.map.set('w0', { id: 'w0', model: null, obj: new THREE.Group(), pos: [X, Y, X], em: ['calm', 0.2], last: { name: 'Mara', hold } });
let v = null;
const run = (s, st, each) => { if (st) Object.assign(dev.st, st); for (let i = 0; i < Math.round(s * 30); i++) { D.update(1 / 30, cam); v = dev.vis; if (each) each(); } };
const onTray = () => (v.has && v.s.slide < 1 ? 1 : 0), parcels = () => v.parcels.count - (onTray() && !v.pic.mat ? 1 : 0);
const face = () => new THREE.Vector3().setFromMatrixColumn(v.bones[13], 0);
"""


def _seen(ctx):
    """What the machine shows (kind_lexicon.js on the real devices.js): each thing the server says, one state after another."""
    r = ctx.node(DEVICE_JS + r"""
const out = {};
run(3); out.first = onTray(); out.one = parcels();
run(3, { rt: 0 }); out.gone = onTray();
run(3, { rt: -1 }); out.again = onTray();                                   // (bread again: the same key)
run(3, { rt: 0 }); run(1, { it: '', rt: -1, q: 0 });
run(0.7, { it: 'bread', q: 7 }); const y0 = []; { const m = new THREE.Matrix4(); for (let i = 0; i < 6; i++) { v.parcels.getMatrixAt(i, m); y0.push(m.elements[13]); } }
out.falling = y0.filter((y) => y > 2.9).length; out.shook = v.s.hold > 0.05; run(4); out.waiting = parcels();
{ const m = new THREE.Matrix4(); out.high = 0; for (let i = 0; i < 6; i++) { v.parcels.getMatrixAt(i, m); if (m.elements[13] > 2.8) out.high++; } }
// jam
run(3, { jam: true, on: false }); out.jam = [v.s.tip, v.s.stuck, onTray()]; run(3, { jam: false, on: 1 }); out.free = v.s.tip;
// the clue
const lit = []; run(12, { clue: { plaques: [3, 4, 1, 2, 0] } }, () => { let k = -1; for (let i = 0; i < 5; i++) if (v.lit[i] > 0.9) k = k < 0 ? i : 9; if (k !== lit[lit.length - 1]) lit.push(k); });
out.lit = lit.filter((k) => k >= 0).slice(0, 12); run(1, { clue: null });
// the swap
const tok = () => Array.from({ length: 5 }, (_, i) => Math.round(v.plaques.instanceColor.array[i * 3] * 255 * 100));
out.tok0 = tok(); run(2, { swap: 1 }); out.tok1 = tok(); run(2, { swap: 0 }); out.tok2 = tok();
// she is let rest
run(3); out.ask1 = [v.s.ask, v.earDv.uI]; const f1 = face(); hold.ask = 0; run(5); out.ask0 = [v.s.ask, v.earDv.uI]; out.turn = Math.acos(Math.min(1, f1.dot(face()))); hold.ask = 1; run(3);
// off
out.lamps1 = [v.threadDv.uI, v.earDv.uI, v.plaqueDv.uI]; run(4, { on: false }); out.lamps0 = [v.threadDv.uI, v.earDv.uI, v.plaqueDv.uI];
out.errs = [...(D._errs ? D._errs.keys() : [])];
console.log(JSON.stringify(out));
""", {"three": "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "web", "lib", "three.module.min.js")})
    if r is None:
        print("     (no Node here: what the machine shows was not tried)")
        return
    ctx.check(not r["errs"], "the machine runs through every state (%s)" % r["errs"])
    ctx.check(r["first"] == 1 and r["gone"] == 0 and r["again"] == 1, "a second loaf after the first lies on the tray too (first %s, gone %s, second %s)" % (r["first"], r["gone"], r["again"]))
    ctx.check(r["one"] == 0 and r["waiting"] == 6, "the thing on the tray is no parcel in the hopper (1 -> %s, 7 -> %s)" % (r["one"], r["waiting"]))
    ctx.check(0 < r["falling"] < 6 and r["high"] == 0 and r["shook"], "a load drops down the throat one by one, and the hopper shudders (%s still falling after 0.7 s, %s after 5)" % (r["falling"], r["high"]))
    ctx.check(abs(r["jam"][0] - 0.5) < 0.03 and r["jam"][1] > 0.9 and r["jam"][2] == 1 and r["free"] < 0.05, "wedged, the tray stands halfway with the thing askew on it; freed, it lies level (%s, %.2f)" % (r["jam"], r["free"]))
    ctx.check(r["lit"][:10] == [3, 4, 1, 2, 0, 3, 4, 1, 2, 0], "the plaques light in the lock's order, one at a time (%s)" % r["lit"])
    ctx.check(all(a != b for a, b in zip(r["tok0"], r["tok1"])) and sorted(r["tok0"]) == sorted(r["tok1"]) and r["tok2"] == r["tok0"],
              "swapped, every plaque wears another's glyph; then its own again (%s, %s)" % (r["tok0"], r["tok1"]))
    ctx.check(r["ask1"][0] > 0.8 and r["ask0"][0] < 0.05 and r["ask0"][1] < 0.1 < r["ask1"][1] and r["turn"] > 0.8, "her voice rested, the ear goes dark and turns away (asks %s -> %s, %.2f rad)" % (r["ask1"], r["ask0"], r["turn"]))
    ctx.check(min(r["lamps1"]) > 0.2 and max(r["lamps0"]) < 0.05, "stopped, no light of its own burns on (%s -> %s)" % (r["lamps1"], r["lamps0"]))
