"""The Reckoning Lattice's own checks (runner: runs/wp31r/interface.md).  DRAFT: never run; the bed's calls are from the interface's text."""


def checks(ctx):
    # 1. reckon: +0.05 a mind-gh of consensus
    b = ctx.bed()
    b.fill("rested", 6)
    r0 = b.eco["study"]["reckon"]
    b.run(ctx.GH)
    ctx.check(b.eco["study"]["reckon"] > r0, "six minds for an hour raise reckon")
    # 2. a lone liar never makes a false sum; three do, unless the cross-check finds them
    for liars, want in ((1, False), (3, True)):
        b = ctx.bed()
        hers = b.fill("rested", 6)
        for h in hers[:liars]:
            h.pin(collude=1.0)
        b.run(3 * ctx.GH)
        flown = bool((b.eco.get("missions_v2") or {}).get("false_sum"))
        noted = any((b.hive.get("notes") or {}).get(h.nid, {}).get("collude") for h in hers)
        ctx.check((flown or noted) == want, "%d liar(s): a false sum or a found one = %s" % (liars, want))
    # 3. the ache is bounded, and 4 game hours is the end
    b = ctx.bed()
    her = b.put("rested", 0)
    b.run(6 * ctx.GH)
    ctx.check(her.body.get("head_pain", 0) <= 0.4 + 1e-6, "head ache <= 0.4")
    # to do: pause / lift / easeseat never lengthen her stay; closeh fails the next mission once; the hive's own hand restarts it
    return ctx.results
