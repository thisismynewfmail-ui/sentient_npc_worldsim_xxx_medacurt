"""The Throatway Station's own checks (tests/kinds/__init__.py's ctx): a hive with its four stations and somebody ordered to
another deck.  The trip end to end, F3's two halves (no launch without the far Keeper, the 60 seconds), the pressure, the
player's hands (a reroute is a release), the way out of every phase, and what the browser shows of it."""
from types import SimpleNamespace as NS

from sentient.hollow import devices as D
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as LG

VARS = ("fold", "spine_d2", "spine_d3", "surface_lock")


def _keeper(bed, dev, off=9.0):
    """A Keeper in the world, `off` metres from a station (what the castes' index asks of one: a place, a body, no cord)."""
    u = bed.unit("keeper")
    a = dev["a"]
    pos = [a[0] + 0.5 + off, a[1], a[2] + 0.5]
    bed.H.s.npcs.index[u]["pos"] = list(pos)
    bed.H.s.npcs.active[u] = NS(id=u, pos=pos, alive=True, body=NS(unconscious=False), d={"id": u, "hollow": {}})
    return u


class Net:
    """The bed's hive with a station on every deck, a cradle on deck 3 and (keeper=True) a Keeper at the third landing."""

    def __init__(self, ctx, keeper=True, **kw):
        self.ctx = ctx
        self.bed = b = ctx.bed(var="fold", **kw)
        self.st = {"fold": b.dev}
        for v in VARS[1:]:
            self.st[v] = b.device("throatway", var=v)
        b.hive["a"]["stations"] = [{"dev": d["id"], "deck": d["deck"], "name": v, "dock": d["a"], "stand": d["stand"], "run": "spine"}
                                   for v, d in self.st.items()]
        self.goal = b.device("cradle", deck=3)
        self.k = b.k
        self.keeper = None
        if keeper:
            self.keeper = _keeper(b, self.st["spine_d3"])

    def order(self, her, prio=1):
        o = {"id": her.nid, "to": self.goal["id"], "why": "to work", "t": self.bed.now, "prio": prio, "fb": []}
        self.bed.hive.setdefault("orders", [])
        self.bed.hive["orders"] = [x for x in self.bed.hive["orders"] if x.get("id") != her.nid] + [o]
        return o

    def put(self, at="fold", **kw):
        her = self.bed.put("calm", dev=self.st[at], **kw)
        self.order(her)
        return her

    def ph(self, her):
        t = self.k.trip(her.dev) if her.dev is not None else None
        return t["ph"] if t else None

    def until(self, secs, fn):
        """Seconds until fn() held, or None."""
        t0 = self.bed.now
        self.bed.run(secs, step=0.5, every=1.0, until=lambda b: bool(fn()))
        return self.bed.now - t0 if fn() else None


def _trip(ctx):
    for castes in (True, False):
        import sentient.hollow.dev_throatway as M
        was, M.CH = M.CH, (M.CH if castes else None)
        tag = "with the castes' promise" if castes else "with the station's own"
        try:
            w = Net(ctx)
            b = w.bed
            b.line("pneuma", 0.9)
            b.free("pneuma", "sap")
            her = w.put()
            end0 = her.ah.get("end_t")
            b.run(2.0, every=1.0)
            ctx.check(w.ph(her) in ("board", "seal") and not b.fx("hollow_capsule"), "%s: nothing leaves before it is sealed" % tag)
            pn = b.line("pneuma")
            t = w.until(30.0, lambda: her.dev is w.st["spine_d3"])
            ctx.check(t is not None, "%s: sealed, she is launched to the station of the deck she is ordered to" % tag)
            if t is None:
                continue
            fx = b.fx("hollow_capsule")
            ctx.check(len(fx) == 1 and fx[0]["from"] == w.st["fold"]["id"] and fx[0]["to"] == w.st["spine_d3"]["id"]
                      and fx[0]["cargo"] == "captive" and fx[0]["nid"] == her.nid and 5.0 <= fx[0]["dur"] <= 20.0,
                      "%s: one capsule in the tubes, from her station to the far one, 5-20 s" % tag)
            ctx.check(w.st["fold"]["occ"] == [None] and w.k.trip(w.st["fold"]) is None, "%s: the near cradle is bare" % tag)
            ctx.check(b.used("plates") > 0.0 and pn - b.line("pneuma") > 0.0, "%s: the trip cost pressure and a little plate" % tag)
            ctx.check(her.ah.get("end_t") is None or end0 is None or her.ah["end_t"] <= end0 + 1e-6, "%s: her session's end came with her" % tag)
            ctx.check(((w.st["spine_d3"]["proc"].get("meet") or {}).get("by")) == w.keeper, "%s: the far Keeper is kept for her" % tag)
            far, near_ = w.st["spine_d3"], w.st["fold"]
            ctx.check(far["st"]["dock"] == 0 and far["st"]["who"] == 1 and near_["st"]["dock"] == 0 and near_["st"]["who"] == 0,
                      "%s: the far tile says that a car is on its way, the near one that it is gone" % tag)
            wide = w.until(25.0, lambda: far["st"]["ir"] == 1.0)
            ctx.check(wide is not None and w.ph(her) == "fly", "%s: the far iris draws wide before she is there" % tag)
            t = w.until(25.0, lambda: w.ph(her) == "docked")
            t = None if t is None or wide is None else t + wide
            ctx.check(t is not None and t <= fx[0]["dur"] + 1.6, "%s: she docks when the ride is over (%s)" % (tag, t))
            b.run(2.0)
            ctx.check({"hatch", "swallow", "dock"} <= set(her.events), "%s: the hatch, the swallow and the docking reached her" % tag)
            ctx.check(0.0 < her.body.nausea <= 0.35, "%s: the ride made her a little sick (%.2f)" % (tag, her.body.nausea))
            ctx.check(w.k.meet(b.H, b.hive, her.dev, w.keeper) is True, "%s: the Keeper at the station lets the air in" % tag)
            ctx.check(w.until(8.0, lambda: w.ph(her) == "open") is not None, "%s: five seconds of air, then the hatch" % tag)
            ctx.check(b.D.transfer(her.n, w.goal["id"], None, w.keeper) is None and her.dev is w.goal,
                      "%s: he hands her on to where her order says" % tag)
            ctx.check(b.now - b.t0 < 20.0 + ctx.GH * 2, "%s: the whole way within a trip and a game hour" % tag)
        finally:
            M.CH = was


def _alone(ctx):
    w = Net(ctx, keeper=False)
    b = w.bed
    her = w.put()
    t = w.until(90.0, lambda: w.ph(her) == "eq")
    ctx.check(not b.fx("hollow_capsule") and her.dev is w.st["fold"], "no Keeper on the far deck: no launch")
    ctx.near("the car takes in air 60 clock seconds after it closed on her", t, 60.0, tol=1.6)
    ctx.check(w.k.vals(b.H, b.hive, her.dev, 0, her.n, her.sm)["ph"] == "eq", "the panel shows the air coming in")
    ctx.check(w.until(8.0, lambda: w.ph(her) == "open") is not None, "and opens")
    ctx.check(w.until(24.0, lambda: her.dev is None) is not None, "she climbs out by herself")
    ctx.check(any(o.get("id") == her.nid for o in b.hive["orders"]), "her order is kept")
    ctx.check(not b.hive["stats"].get("freed"), "nobody freed her: no alarm")
    # out of the world nobody is launched or let out by the station, whatever the step
    w = Net(ctx)
    her = w.put(out=True)
    io = w.bed.io
    w.bed.far(58.0, 1)
    ctx.check(her.sm["taken"].get("dev") == w.st["fold"]["id"] and w.bed.io == io, "out of the world: no launch, no record read")
    # sick, she is not sent
    w = Net(ctx)
    her = w.put()
    w.bed.pins[her.nid] = {"nausea": 0.7}
    w.bed.run(20.0)
    ctx.check(her.dev is w.st["fold"] and w.k.trip(her.dev)["why"] == "sick", "too sick to ride: she waits")
    # wanted on this very deck: it opens at once
    w = Net(ctx)
    her = w.put(at="spine_d3")
    t = w.until(30.0, lambda: w.ph(her) == "open")
    ctx.check(t is not None and t < 25.0, "ordered to this deck: the hatch opens at once (%s)" % t)


def _idle(ctx):
    """A Keeper stands at the station and does nothing: the car opens at its hour all the same, and long before the
    framework's bound sets her down out of a closed one - and what the hive lets out so, it tends."""
    for where in ("docked", "wait"):
        w = Net(ctx, keeper=where == "docked")
        b = w.bed
        her = w.put()
        if where == "docked":
            w.until(40.0, lambda: w.ph(her) == "docked")
        u = w.keeper or _keeper(b, her.dev)
        s = her.dev["stand"]
        b.H.s.npcs.active[u].pos[:] = [s[0] + 0.5, s[1], s[2] + 0.5]
        t = w.until(120.0, lambda: w.ph(her) == "eq")
        ctx.check(t is not None and t <= 60.0 + 1.6, "a Keeper stands idle beside a car that is %s: it takes in air after a minute (%s s)" % (where, t))
        ctx.check(w.until(8.0, lambda: w.ph(her) == "open") is not None, "and the hatch opens on her")
        why = []
        real = b.D.release
        b.D.release = lambda n, y, *a, **k: (why.append(y), real(n, y, *a, **k))[1]
        try:
            ctx.check(w.until(80.0, lambda: her.dev is None) is not None and w.ph(her) is None, "she climbs out of an open car")
        finally:
            del b.D.release
        ctx.check(why and why[0] == "bound", "the hive's own let-out, so a failing woman is fetched: %s" % why)
    # however little of her session is left, the car has opened before the bound takes her out of it
    w = Net(ctx)
    b = w.bed
    her = w.put()
    w.until(40.0, lambda: w.ph(her) == "docked")
    her.ah["end_t"] = b.now
    seen = []
    w.until(60.0, lambda: (seen.append(w.ph(her)) and False) or her.dev is None)
    ctx.check("open" in seen, "her session over: the hatch opens before she is set down (%s)" % sorted(set(map(str, seen))))


def _pressure(ctx):
    w = Net(ctx)
    b = w.bed
    her = w.put()
    w.until(30.0, lambda: w.ph(her) == "fly")
    b.run(1.0)
    b.line("pneuma", 0.0)
    b.run(1.5)
    fx = b.fx("hollow_capsule")
    ctx.check(len(fx) == 2 and fx[1]["id"] == fx[0]["id"] and fx[1]["from"] is None, "the pressure gone: the same car, from where it is")
    ctx.check(w.k.trip(her.dev)["coast"] and her.dev in w.st.values(), "it coasts to a station")
    ctx.check(her.dev is not w.st["spine_d3"], "to a nearer one than it was bound for")
    t = w.until(25.0, lambda: w.ph(her) == "open")
    ctx.check(t is not None, "and opens there by itself (%s s)" % t)
    b.run(1.5)
    ctx.check("coast" in her.events, "she feels the breath go out of it")
    # a launch is refused below 0.3
    w = Net(ctx)
    w.bed.line("pneuma", 0.29)
    her = w.put()
    w.bed.run(20.0)
    ctx.check(her.dev is w.st["fold"] and w.k.trip(her.dev)["why"] == "pressure", "below 0.3 nothing is carried")
    ctx.check("free_capsule" in w.bed.open_chores(), "a Wright is called to a car that cannot leave")
    ctx.check(w.bed.do("free_capsule") and w.ph(her) == "eq", "and opens it")


def _hands(ctx):
    k = D.KINDS["throatway"]
    ctx.check(k.free_label == "Open the hatch", "the release verb reads \"Open the hatch\"")
    w = Net(ctx)
    b = w.bed
    her = w.put()
    w.until(30.0, lambda: w.ph(her) == "fly")
    b.beside(w.st["spine_d2"])
    cid = w.k.trip(her.dev)["cid"]
    a0 = b.hive.get("alarm", 0.0)
    got = b.act("reroute", None, [cid, "here"], dev=w.st["spine_d2"])
    ctx.check(got.ok, "a car in the tubes is turned aside (%s %s)" % (got.code, got.text))
    at = w.st["spine_d2"]
    ctx.check(her.dev is not None and not b.hive["stats"].get("freed") and b.hive.get("alarm", 0.0) <= a0 + 1e-9,
              "the lever pulled, she is still in the tube: nobody is free yet, no alarm")
    ctx.check(not any(o.get("id") == her.nid for o in b.hive["orders"]), "nobody's order stands for her")
    b.run(1.5, step=0.5, every=0.5)
    fx = b.fx("hollow_capsule")
    ctx.check(len(fx) == 2 and fx[1]["id"] == cid and fx[1]["from"] is None and fx[1]["to"] == at["id"],
              "the same car, from where it is, to the player's station")
    ctx.check(her.dev is at and w.ph(her) == "fly" and at["st"]["who"] == 1 and at["st"]["dock"] == 0, "she rides in it, and its tile says so")
    t, shut = b.now, []
    got = w.until(40.0, lambda: (shut.append((w.ph(her), her.dev is at)) and False) or her.dev is None)
    ctx.check(got is not None and got >= fx[1]["dur"] - 1.5 and [p for p, here in shut if here and p in ("fly", "eq", "open")],
              "she is out only after her car came in (%s s; it rode %s)" % (got, fx[1]["dur"]))
    seen = [p for k, (p, _) in enumerate(shut) if not k or shut[k - 1][0] != p]
    ctx.check([p for p in seen if p not in ("docked", None)] == ["fly", "eq", "open"], "it rides, takes in air and opens: %s" % (seen,))
    ctx.check(b.hive["stats"].get("freed") == 1 and b.hive.get("alarm", 0.0) > a0, "a reroute is a release: free once she is on her feet, the alarm told so then")
    ctx.check(all(o is None for d in w.st.values() for o in d["occ"]), "she is in no station")
    # the station it was turned to filled while the lever moved: she comes in where she was bound for, and is free there
    w = Net(ctx)
    b = w.bed
    her = w.put()
    w.until(30.0, lambda: w.ph(her) == "fly")
    b.beside(w.st["spine_d2"])
    ctx.check(b.act("reroute", None, [w.k.trip(her.dev)["cid"], "here"], dev=w.st["spine_d2"]).ok, "a second car turned aside")
    other = b.put("calm", dev=w.st["spine_d2"])
    got = w.until(60.0, lambda: her.dev is None)
    ctx.check(got is not None and b.hive["stats"].get("freed") == 1 and other.dev is w.st["spine_d2"], "its cradle taken meanwhile: free where it was bound for")
    # the way out of each phase: the sequence, and the override from the tube
    for ph in ("board", "wait", "docked", "fly", "coast"):
        w = Net(ctx, keeper=ph in ("docked", "fly", "coast"))
        b = w.bed
        her = w.put()
        if ph == "coast":
            w.until(30.0, lambda: w.ph(her) == "fly")
            b.line("pneuma", 0.0)
            b.run(1.5)
        else:
            w.until(50.0, lambda: w.ph(her) == ph)
        dev = her.dev
        b.beside(dev)
        blood, pain = her.body.blood, her.body.pain
        if ph in ("fly", "coast"):
            w.k.emergency(b.H, b.hive, dev, 0)
            b.D.free_slot_by(b.hive, dev, 0, "p", None)
        else:
            b.release(her)
        ctx.check(her.dev is None and her.body.blood >= blood - 5.0 and her.body.pain <= pain + 0.02, "out, whole, from a car that is: %s" % ph)
    w = Net(ctx)
    b = w.bed
    her = w.put()
    w.until(50.0, lambda: w.ph(her) == "docked")
    b.run(1.0)
    b.beside(her.dev)
    sick = her.body.nausea
    got = b.act("air", 0, dev=her.dev)
    ctx.check(got.ok and her.body.nausea < sick, "the hall's air: less sick (%.2f from %.2f)" % (her.body.nausea, sick))
    soft = w.st["spine_d3"]
    ctx.check(b.act("dial", None, ["soft", 0.4], dev=soft).ok and b.D.tile(b.hive, soft) is not None, "the docking can be softened")
    # the wheels lock trips not yet launched, never one in the tube
    w = Net(ctx)
    b = w.bed
    her = w.put()
    w.until(30.0, lambda: w.ph(her) == "fly")
    b.effect("wheels")
    ECO.sabotage(b.H, b.hive, w.st["spine_d3"], "lockout:2", "p", b.now)
    ctx.check(w.until(25.0, lambda: w.ph(her) == "docked") is not None and her.dev is w.st["spine_d3"], "a lock leaves a car in the tube alone")
    her2 = w.put()
    b.run(20.0)
    ctx.check(her2.dev is w.st["fold"] and w.k.trip(her2.dev)["why"] == "lock", "and holds the next one")


def _goods(ctx):
    w = Net(ctx)
    b = w.bed
    LG.gullet_put(b.hive, 2, {"n": {"plates": 3.0}, "q": [{"k": "bread", "n": 2}]})
    b.line("pneuma", 0.0)
    b.run(1.0, every=1.0)
    dev = w.st["spine_d2"]
    ctx.check(dev["st"]["who"] == 2 and dev["st"]["dock"] == 2, "crates wait on the ledge of the deck's landing")
    b.beside(dev)
    n0 = sum(1 for x in b.H.s.player.inv.slots if x)
    got = b.act("goods", None, 0, dev=dev)
    ctx.check(got.ok and sum(1 for x in b.H.s.player.inv.slots if x) > n0, "a crate is taken: real things out of the hive's own goods (%s)" % got.code)


def _will(ctx):
    a, b = ctx.beds(2, mind=False)
    ha, hb = a.put("calm"), b.put("calm")
    for bed, her, v in ((a, ha, 0.0), (b, hb, 1.0)):
        her.pin(wedge=v)
    a.run(0.5, step=0.5, every=0.5)
    b.run(0.5, step=0.5, every=0.5)
    a0, b0 = a.k.trip(a.dev)["c"], b.k.trip(b.dev)["c"]
    a.run(1.0, step=0.5, every=0.5)
    b.run(1.0, step=0.5, every=0.5)
    ta, tb = a.k.trip(a.dev)["c"] - a0, b.k.trip(b.dev)["c"] - b0
    ctx.near("a foot in the hatch slows it x (1 - 0.8 wedge)", tb, ta * 0.2, rel=0.05)


def _count(ctx):
    """She keeps count: it is in the car's record, it gets her out sooner, and only the counted part of the way counts."""
    out = []
    for v in (0.0, 1.0):
        w = Net(ctx, keeper=False, mind=False)
        b = w.bed
        her = w.put()
        her.pin(count=v, fear=0.0)
        w.until(90.0, lambda: w.ph(her) == "open")
        share = w.k.counted(w.k.trip(her.dev))
        out.append((share, w.until(40.0, lambda: her.dev is None)))
    ctx.check(out[0][0] == 0.0 and out[1][0] > 0.95, "the record knows what she counted: %s" % (out,))
    ctx.check(out[0][1] is not None and out[1][1] is not None and out[1][1] < 0.75 * out[0][1], "she who kept count is on her feet sooner: %s s" % (
        [x[1] for x in out],))


def _client(ctx):
    try:
        src, pose = ctx.js("kind"), ctx.js("pose")
    except OSError:
        return ctx.check(False, "the client files are there")
    ctx.check("'glass'" not in src and '"glass"' not in src, "the car is opaque: no glass anywhere in it")
    k = D.KINDS["throatway"]
    got = ctx.node("""
import kind from './js/hollow/kind_throatway.js';
console.log(JSON.stringify({ seats: kind.seats, pose: kind.pose, low: kind.low, sil: kind.standin }));
""")
    if got is None:
        return None
    dev = {"a": [0, 0, 0], "f": 0}
    (x, y, z), yaw = k.body_at(dev, 0)
    s = got["seats"][0]
    ctx.check(abs(s[0] - (x - 0.5)) < 1e-6 and abs(s[1] - y) < 1e-6 and abs(abs(s[2]) - abs(z - 0.5)) < 1e-6 and s[3] == 0,
              "the seat the browser draws is where the server holds her, upright: %s" % (s,))
    ctx.check(got["pose"] == "throatway" and "registerPose('throatway'" in pose, "its pose is its own")


def checks(ctx):
    for f in (_trip, _alone, _idle, _pressure, _hands, _goods, _will, _count, _client):
        f(ctx)
    return ctx.results


def _go(bed, her, t):
    """A far station, an order for its deck and a Keeper there: she rides."""
    if t == 0 or not bed.hive.get("orders"):
        far = bed.device("throatway", var="spine_d3")
        goal = bed.device("cradle", deck=3)
        _keeper(bed, far)
        bed.hive["orders"] = [{"id": her.nid, "to": goal["id"], "why": "to work", "t": bed.now, "prio": 1, "fb": []}]


def _coast(bed, her, t):
    _go(bed, her, t)
    if any(((d.get("proc") or {}).get("trip") or {}).get("ph") == "fly" for d in bed.hive["devices"].values()):
        bed.line("pneuma", 0.0)                          # (the breath goes while she is on her way)


def _crates(bed, her, t):
    """Crates wait at a landing: there is no gullet at the surface, so the hand goes to the one of the second deck."""
    if t == 0:
        bed.dev = bed.device("throatway", var="spine_d2")
        LG.gullet_put(bed.hive, 2, {"n": {"plates": 3.0}, "q": []})


REACH = {"swallow": _go, "dock": _go, "coast": _coast, "hollow_capsule": _go, "verb:reroute": _go, "verb:goods": _crates}
