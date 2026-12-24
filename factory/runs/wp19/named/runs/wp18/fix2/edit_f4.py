"""Finding 4: a broken or growing device's stand-ins follow who is in it (devices.js), and its check (the suite)."""
import sys
W = sys.argv[1]
def edit(path, reps):
    s = open(path, encoding="utf-8").read()
    for old, new in reps:
        assert s.count(old) == 1, (s.count(old), old[:140])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)

edit(W + "/web/js/hollow/devices.js", [("""    // the frame: far ones every third frame (with the time gone by); broken: frozen where it stopped; growing: not before
    // it is nearly grown
    dev.acc += f.dt0;
    if (dev.gBroken || dev.sm.gr < 0.95 || (!full && (this.frameN + (dev.seed & 3)) % 3)) { if (dev.bat) dev.bat.set(dev); return; }
    let stut = 1;
    if (fault) { flick(this, 0.5, dev.seed); stut = 0.55 + 0.45 * FLK[0]; }
    f.dt = Math.min(0.3, dev.acc) * stut;
    dev.acc = 0;
    f.full = full;
    f.tier = tier;
""", """    // the frame: far ones every third frame (with the time gone by); broken: frozen where it stopped; growing: not before
    // it is nearly grown - the device, not who is in it: the crowd looks at it as at any other (a woman taken out of it is
    // drawn in it no longer, one still in it goes on breathing)
    dev.acc += f.dt0;
    if (!full && (this.frameN + (dev.seed & 3)) % 3) { if (dev.bat) dev.bat.set(dev); return; }
    let stut = 1;
    if (fault) { flick(this, 0.5, dev.seed); stut = 0.55 + 0.45 * FLK[0]; }
    f.dt = Math.min(0.3, dev.acc) * stut;
    dev.acc = 0;
    f.full = full;
    f.tier = tier;
    if (dev.gBroken || dev.sm.gr < 0.95) {
      if (dev.bat) dev.bat.set(dev);
      if (this.standins && this.standins.device) this.standins.device(this, dev, f);
      return;
    }
""")])

edit(W + "/tests/test_hollow_factory_client.py", [
("""    it, its seats the server's body frames; and through the hub, as the game makes it, the crowd's stand-in of every slot
    drawn there, with the tile the server sends today (no g) and with its g; the KIND v2 contract on the synthetic kinds -
    variant (geometry, batch and warm-up per kind:variant), atOf, sig (the hub signals), hx, sound.fn;
""", """    it, its seats the server's body frames; and through the hub, as the game makes it, the crowd's stand-in of every slot
    drawn there, with the tile the server sends today (no g) and with its g - and, in a device broken or growing back
    (frozen), drawn while her slot is occupied and no longer; the KIND v2 contract on the synthetic kinds - variant
    (geometry, batch and warm-up per kind:variant), atOf, sig (the hub signals), hx, sound.fn;
"""),
("""// (DATA.geo's sc) - from the tile the server sends today (no g: the kind's own seats place her) and from one with its g
""", """// (DATA.geo's sc) - from the tile the server sends today (no g: the kind's own seats place her) and from one with its g.
// Then devices that break or grow back: frozen, but not who is in them
"""),
("""      res.errs.push(...W.hub.devices._errs.keys(), ...W.hub._errs);
      W.hub.dispose();
    }
    return res;
""", """      if (!withG) res.frozen = frozen(W);
      res.errs.push(...W.hub.devices._errs.keys(), ...W.hub._errs);
      W.hub.dispose();
    }
    return res;
"""),
("""    const P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
    for (const withG of [false, true]) {
""", """    // every kind four times, each facing another case: broken with its slots still occupied (f 0), broken as it is emptied
    // (f 1), growing back as it is emptied (f 2), emptied (f 3): the figures drawn before, half a second after, and the pose
    // steps of those kept meanwhile; then the first emptied too, and in the second a live woman the crowd draws (too far for
    // her model: entities.js has hidden it) - once she is there, and once she is out again
    const frozen = (W) => {
      const S = W.hub.standins, keyAt = (k, f) => W.at[k + ':' + f].join(','), r = {};
      const figs = (k, f) => kindMeta(k).seats.map((_, s) => S.figureAt(keyAt(k, f), s)).filter(Boolean);
      const count = () => [0, 1, 2, 3].map((f) => KS.reduce((n, k) => n + figs(k, f).length, 0));
      let ver = 1;
      const push = (f, occupied, st) => { ver++; for (const k of KS) W.hub.onDeviceState({ t: 'hdev_state', pos: W.at[k + ':' + f],
        tile: tileFor(k, { f, v: ver, occ: kindMeta(k).seats.map((_, s) => (occupied ? 'n_' + k + f + s : null)), st: Object.assign({}, kindMeta(k).demo.st, st) }) }); };
      r.before = count();
      push(0, true, { broken: 1 }); push(1, false, { broken: 1 }); push(2, false, { gr: 0.2 }); push(3, false, {});
      const n0 = KS.map((k) => figs(k, 0)[0]).map((F) => (F ? F.n : NaN));
      W.run(30);
      r.after = count();
      r.still = KS.filter((k, i) => { const F = figs(k, 0)[0]; return !(F && F.n > n0[i] + 3); });
      push(0, false, { broken: 1 });
      const live = KS.map((k) => { const p = W.at[k + ':1'], e = addPerson(W.g, 'live_' + k, p, 0, [p[0] + 0.5, p[1], p[2] + 0.5], kindMeta(k).pose || k); e._shown = true; e._crowd = true; return e; });
      W.run(30);
      r.taken = count();
      r.live = KS.filter((k) => S.drawn.get(keyAt(k, 1) + ':0') !== 'crowd');
      for (const e of live) W.g.entities.map.delete(e.id);
      W.run(30);
      r.gone = count();
      return r;
    };
    const P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
    for (const withG of [false, true]) {
"""),
("""    Cn = res.get("contract")
""", """        Fz = Cd["frozen"]
        check(Fz["before"] == [12, 12, 12, 12] and Fz["after"] == [12, 0, 0, 0] and not Fz["still"], "... a device that breaks or grows back is frozen, not who is in it: "
              "broken with its slots occupied, broken as it is emptied, growing as it is emptied, emptied - %s figures before, %s after; those kept go on "
              "breathing (%s)" % (Fz["before"], Fz["after"], Fz["still"]))
        check(Fz["taken"] == [0, 10, 0, 0] and not Fz["live"] and Fz["gone"] == [0, 0, 0, 0], "... one taken out of a broken device is drawn in it no longer (%s), "
              "and a live woman too far for her model is drawn in one while she is held there (%s; then %s)" % (Fz["taken"], Fz["live"], Fz["gone"]))
    Cn = res.get("contract")
"""),
])
