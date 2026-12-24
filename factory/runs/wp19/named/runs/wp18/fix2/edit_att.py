"""Finding 4, its other half: what a frozen device hangs on an occupant's joints goes when she does."""
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2/'
def edit(p, reps):
    s=open(W+p,encoding='utf-8').read()
    for a,b in reps:
        assert s.count(a)==1,(s.count(a),a[:120])
        s=s.replace(a,b)
    open(W+p,'w',encoding='utf-8').write(s)
edit('web/js/hollow/devices.js',[
("""    if (dev.gBroken || dev.sm.gr < 0.95) {
      if (dev.bat) dev.bat.set(dev);
      if (this.standins && this.standins.device) this.standins.device(this, dev, f);
      return;
    }
""","""    if (dev.gBroken || dev.sm.gr < 0.95) {
      dev.va.visible = full && this._occOf(dev.key).length > 0;             // (cuffs, a mask, a lens: gone when she is)
      if (dev.bat) dev.bat.set(dev);
      if (this.standins && this.standins.device) this.standins.device(this, dev, f);
      return;
    }
"""),
])
edit('tests/test_hollow_factory_client.py',[
("""    d.st = st0; d.pw = 0.1; frames(D, cam, 15); d.pw = 0.9;
    d.occ = [null]; frames(D, cam, 12);
    r.errors = [...D._errs.keys()].filter((e) => e.includes(k));
""","""    d.st = st0; d.pw = 0.1; frames(D, cam, 15); d.pw = 0.9;
    // what it hangs on her joints (cuffs, a mask, tendrils, a lens): kept as it breaks with her in it, gone once she is out
    const hung = () => { let n = 0; d.vis.att.traverseVisible((o) => { if (o.isMesh) n++; }); return n; };
    const her = [...g.entities.map.values()].filter((e) => D.devAt(...e.last.hold.at) === d);
    d.sm.gr = 1; frames(D, cam, 20); r.hung = [hung()];                       // (grown again after the states above)
    d.st = Object.assign({}, st0, { broken: 1 }); frames(D, cam, 6); r.hung.push(hung());
    for (const e of her) g.entities.map.delete(e.id);
    frames(D, cam, 3); r.hung.push(hung());
    for (const e of her) g.entities.map.set(e.id, e);
    d.st = st0; frames(D, cam, 6); r.hung.push(hung());
    d.occ = [null]; frames(D, cam, 12);
    r.errors = [...D._errs.keys()].filter((e) => e.includes(k));
"""),
("""        check(not nb, "every kind is built near and drawn in its far tier between its radii (%s)" % nb)
""","""        check(not nb, "every kind is built near and drawn in its far tier between its radii (%s)" % nb)
        hung = {k: r["hung"] for k, r in E.items()}
        hb = ["%s %s" % (k, h) for k, h in hung.items() if h[1] != h[0] or h[2] or bool(h[3]) != bool(h[0])]
        check(not hb and sum(h[0] > 0 for h in hung.values()) >= 6, "what a kind hangs on her joints (cuffs, a mask, tendrils, a lens) stays as it breaks with her in "
              "it, is gone once she is out of it and there again when it is mended round her (%s; %s)" % (hb[:3], {k: h[0] for k, h in hung.items() if h[0]}))
"""),
])
