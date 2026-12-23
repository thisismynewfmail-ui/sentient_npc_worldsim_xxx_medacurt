"""Finding 5: the suite's frame time measured as WP-31's 8d585cc (in the preview) measures it, word for word, so that the two merge."""
p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2/tests/test_hollow_factory_client.py'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:120])
    s=s.replace(a,b)
rep("""     class; frame() at most 0.05 ms a device (all kinds, 600 frames: the mean of the best of ten windows, so that what other
     programs take of the processor meanwhile is not counted as the kind's);
""","""     class; frame() at most 0.05 ms a device (the fastest of six rounds of 100 frames, all kinds);
""")
rep("""  // frame() a device: every kind's own frame timed over 600 more frames of the warm scene (its KIND entry, wrapped) - in ten
  // windows of 60, the same work in each (one flip in its middle), and the kind's best window taken: a program that takes the
  // processor away in the middle of a call adds its milliseconds to the windows it falls into, a frame() that costs more
  // adds to all ten
""","""  // frame() a device: every kind's own frame timed over 600 more frames of the warm scene (its KIND entry, wrapped). In
  // six rounds of 100, each with its flip, and a kind's fastest round counts: this is a clock on the wall, and a round in
  // which another program held the processor says nothing of the kind
""")
rep("""  const best = {}, sum = {};
  for (const k of ALL) { best[k] = Infinity; sum[k] = 0; }
  for (let win = 0; win < 10; win++) {
    for (const k of ALL) { tm[k].t = 0; tm[k].n = 0; }
    for (let i = 0; i < 60; i++) { n++; if (i === 29) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }
    for (const k of ALL) { const ms = tm[k].n ? tm[k].t / tm[k].n : Infinity; best[k] = Math.min(best[k], ms); sum[k] += ms; }
  }
  const frameMs = {}, frameMean = {};
  for (const k of ALL) {
    frameMs[k] = Number.isFinite(best[k]) ? +best[k].toFixed(4) : null;
    frameMean[k] = Number.isFinite(sum[k]) ? +(sum[k] / 10).toFixed(4) : null;
    kindDef(k).frame = orig[k];
  }
""","""  const frameMs = {};
  for (let r = 0; r < 6; r++) {
    for (const k of ALL) { tm[k].t = 0; tm[k].n = 0; }
    for (let i = 0; i < 100; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }
    for (const k of ALL) if (tm[k].n) { const m = +(tm[k].t / tm[k].n).toFixed(4); if (!(frameMs[k] <= m)) frameMs[k] = m; }
  }
  for (const k of ALL) { frameMs[k] ??= null; kindDef(k).frame = orig[k]; }
""")
rep("return { light, alloc, frameMs, frameMean, errs };","return { light, alloc, frameMs, errs };")
rep("""            fm = (res.get("heap") or {}).get("frameMs", {}).get(k)
            if fm is not None and fm > 0.05:
                slow.append("%s %.4f ms" % (k, fm))
""","""            fm = (res.get("heap") or {}).get("frameMs", {}).get(k)
            if fm is None or fm > 0.05:
                slow.append("%s not timed" % k if fm is None else "%s %.4f ms" % (k, fm))
""")
rep("""        untimed = [k for k in BUDGETS if ((res.get("heap") or {}).get("frameMs") or {}).get(k) is None]
        check(not slow and not untimed, "frame() at most 0.05 ms a device (its best of ten windows of 60 frames of the warm scene) (%s; not timed: %s)"
              % (slow[:5], untimed[:3]))
""","""        check(not slow and (res.get("heap") or {}).get("frameMs"), "frame() at most 0.05 ms a device (the fastest of six rounds of 100 frames of the warm scene) (%s)" % slow[:5])
""")
rep("""        Fm = [(res.get("heap") or {}).get(x) or {} for x in ("frameMs", "frameMean")]
        print("     frame() ms a device (warm; the best window, and the mean over all ten): %s" % ", ".join(
            "%s %.4f %.4f" % (k, Fm[0].get(k) or 0, Fm[1].get(k) or 0) for k in BUDGETS))
""","""        print("     frame() ms a device (warm): %s" % ", ".join("%s %.4f" % (k, ((res.get("heap") or {}).get("frameMs") or {}).get(k) or 0) for k in BUDGETS))
""")
open(p,'w',encoding='utf-8').write(s)
