def E(p,prs):
    s=open(p).read()
    for a,b in prs:
        assert s.count(a)==1,a; s=s.replace(a,b)
    open(p,'w').write(s)
E('sentient/hollow/dev_lexicon.py',[('''        t0, busy = now - dtc, False
''','''        t0, busy = now - dtc, False
        _heal(pr, now)
'''),('''        if isinstance(t0, bool) or not isinstance(t0, (int, float)) or not -1e9 < t0 <= now:       # (none yet, or junk in a save)
''','''        if isinstance(t0, bool) or not isinstance(t0, (int, float)):
'''),('''def _draw(dev, num, salt):''','''def _heal(pr, now):
    """Junk a save may hold that would never end by itself: a moment that has not come yet, a count beyond what is ever set."""
    for k, ahead in (("rest_until", REST_GH * GH), ("load_t", 0.0), ("rec_t", 0.0), ("salted_t", 0.0), ("hush_t", 0.0), ("halt_t", 0.0)):
        if k in pr and not f_(pr[k], 1e18) <= now + ahead + 1.0:
            del pr[k]
    for k, most in (("load", LOAD), ("swap", SWAP_N)):
        if k in pr and not 0 <= f_(pr[k], -1.0) <= most:
            pr[k] = 0


def _draw(dev, num, salt):'''),
])
E('tests/kinds/lexicon.py',[('''    ctx.check(not bad, "junk in %d places''','''    bed, her = _bed(ctx)
    bed.dev["proc"].update({k: 1e308 for k in ("rest_until", "load_t", "rec_t", "salted_t", "hush_t", "halt_t", "swap", "load")})
    bed.run(2 * ctx.GH, scale=5.0)
    pr = bed.dev["proc"]
    ctx.check(her.med["hoarse"] > 0.05 and not bed.dev["st"]["salt"] and not pr["swap"] and pr.get("load_t", 0) <= bed.now and pr["load"] <= LX.LOAD,
              "... and a time that never comes holds nothing up (%s)" % {k: pr.get(k) for k in ("rest_until", "load_t", "salted_t", "swap", "load")})
    ctx.check(not bad, "junk in %d places''')])
