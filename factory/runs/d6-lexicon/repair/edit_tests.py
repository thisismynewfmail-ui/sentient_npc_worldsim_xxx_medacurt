p='tests/kinds/lexicon.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
R('''from sentient.hollow import dev_lexicon as LX
''','''import re

from sentient.hollow import dev_lexicon as LX
''')
R('''from sentient.hollow import logistics as LG
''','''from sentient.hollow import logistics as LG
from sentient.items import items as I
''')
R('''    # ---- far away: one long step''','''    _salted_twice(ctx)
    _nobody_to_ask(ctx)
    _silence_shows(ctx)
    _where_it_goes(ctx)
    _plain_english(ctx)
    _junk(ctx)
    _her_best(ctx)

    # ---- far away: one long step''')
s=s.rstrip()+'''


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
        if says != (rec[0]["to"] if rec else None) or (rt == 4) != (not rec) or (LX.route_of(it) in ("bait", "kept")) != (not rec) \\
                or LX.route_of(it) not in LX.WHERE:
            wrong.append((key, says, rt, rec))
    ctx.check(not wrong and seen >= {"product", "food", "tools", "medicine", "money", "bait", None},
              "every one of %d sorts of thing goes where the tray says it will %s" % (len(I.ITEMS), wrong[:4]))
    bed, her = _bed(ctx, n=0)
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
    rx = re.compile(r"\\b(an?) (an?)\\b|\\ba [aeiou]|\\ban [^aeiou]|\\ban? (?:%s)\\b|\\bthe (?:an?|the)\\b|[{}()]" % many, re.I)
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
    cases = [("eco", k, j) for k in ("lexicon_lie", "lexicon_by") for j in junk] + \\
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
'''
open(p,'w').write(s)
