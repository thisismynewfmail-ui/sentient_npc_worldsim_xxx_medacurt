"""Runs the demo kind of 03_economy.md (dev_demo.py: the Reed Bench) against the real modules, in the stand-in hive of
tests/hollowstand.py.  Reads the tree at $HOLLOW_TREE (the integration preview by default) and writes nothing in it.

    PYTHONDONTWRITEBYTECODE=1 python3 -B run_demo.py [flows|bg|equal|watched|starve|power|sabotage|loot|chores|cantor|twin|own|runner]

No argument: every section (about 8 s of CPU, 20-30 s on a loaded machine).  Exit code 1 when a check fails.
"""
import importlib.util
import os
import random
import subprocess
import sys
import time

PREVIEW = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
TREE = os.environ.get("HOLLOW_TREE", PREVIEW)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [TREE, os.path.join(TREE, "tests"), HERE]
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402  (tests/: the stand-in hive)
import hivetwin as TWIN                                     # noqa: E402
import test_hollow_background as TB                         # noqa: E402  (its measures: Frozen, snap, worst, run_eq)
import test_hollow_economy as TE                            # noqa: E402  (its stand-in producers: sx_stair, sx_yoke ...)
from dev_demo import ROW, Demo, reeds                      # noqa: E402
from sentient.hollow import alloc as A, background as BG, beat2, cantor as CANTOR, devices as D  # noqa: E402
from sentient.hollow import economy as ECO, kindspec as K, logistics as LG  # noqa: E402
from sentient.hollow.dev_basic import from_spec             # noqa: E402

GH, DAY = ECO.GAME_HOUR, ECO.GAME_DAY
FAILS = []


def borrowed(name, path, branch="fp/wp23", need=None):
    """A module the tree has not got yet (or not with `need` in it), read out of the branch that holds it (nothing is
    written); None: nowhere."""
    try:
        m = importlib.import_module(name)
        if need is None or hasattr(m, need):
            return m
    except ImportError:
        pass
    for repo in (TREE, PREVIEW):                            # (a tree that is no worktree: the preview's repository)
        r = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (branch, path)], capture_output=True, text=True)
        if r.returncode == 0:
            break
    else:
        return None
    m = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, None))
    m.__file__ = os.path.join(TREE, path)
    sys.modules[name] = m
    if "." in name:
        setattr(sys.modules[name.rpartition(".")[0]], name.rpartition(".")[2], m)
    exec(compile(r.stdout, "%s:%s" % (branch, path), "exec"), m.__dict__)
    return m


WIRED = os.path.exists(os.path.join(TREE, "sentient", "hollow", "chores.py"))      # (then alien_mind.bg_hive calls it)
CH = borrowed("sentient.hollow.chores", "sentient/hollow/chores.py")


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


_RUN = beat2.run


def _beat(H, hive, dtc, now):
    """A hive's beat as the game will run it (WP-30): the logistics' own beats every 10 clock s (their step runs apart:
    logistics.BEAT_FAR), then the v2 beat, then logistics.after_beat - beat2.run calls none of the logistics."""
    t = now - dtc
    while t < now - 1e-9:
        t = min(now, t + LG.BEAT_FAR)
        last = LG._st(hive)["t"]
        if last is None or t - last >= LG.BEAT_FAR - 1e-6:
            H.logi.beat(hive, t)
    out = _RUN(H, hive, dtc, now)
    if CH is not None and not WIRED:
        CH.beat(H, hive, dtc, now, near=False)              # (the chore index and the hive's unseen hand)
    H.logi.after_beat(hive)
    return out


beat2.run = _beat                                           # (hollowstand.run, run_eq and hivetwin all read it there)


def near(a, b, rel=0.01, ab=1e-3):
    return abs(a - b) <= max(ab, rel * max(abs(a), abs(b)))


# ---------------------------------------------------------------------- the registry: what the loader does for a live row
def install(**change):
    """The row through kindspec's own strict validator (live: True), the class with its two decorators, the kind live."""
    row = dict(ROW, **change)
    row.pop("key")
    HS.standin_kind("demo", **row)                          # (kindspec._K(**row): an unknown field is a ValueError)
    D.register(from_spec(Demo))                             # (dev_<key>.py: @register @from_spec class ...)
    if "demo" not in K.BLOCK_ORDER:
        K.BLOCK_ORDER = K.BLOCK_ORDER + ("demo",)
        K._INDEX["demo"] = len(K.BLOCK_ORDER) - 1
    ECO._ROWS.clear()                                       # (the economy's and the allocator's caches of the rows)
    A._PLANS.clear()


# the producers round the bench: power, a Stair with 2 climbers (torque), a Yoke with 2 (water), a Lung with 4 (rhythm)
AROUND = [("sx_gen", 3, 0), ("sx_stair", 3, 2), ("sx_stair", 3, 2), ("sx_yoke", 3, 2), ("sx_lung", 1, 4)]


def hive_of(n=2, benches=1, around=AROUND, seed=1, lumen=30, salt=9.0, settle=6 * GH):
    """A v2 hive with the producers and `benches` benches of n women each, the instantaneous lines settled first."""
    H, hive, dev = TE.hive_with(list(around) + [("demo", 2, n)] * benches, seed=seed, lumen=lumen)
    hive["eco"]["stock"]["salt"] = salt
    benches = [d for d in hive["devices"].values() if d["kind"] == "demo"]
    with TB.Frozen():                                       # (the Cantor's decisions held off)
        HS.run(H, hive, settle, dt=20.0)
    return H, hive, benches


def go(H, hive, h, dt=20.0, **kw):
    """h game hours in whole beats (0.4 gh = one far beat of 20 s: a window that cuts a beat measures a beat less)."""
    assert abs(h * GH / dt - round(h * GH / dt)) < 1e-6, "%s gh is not whole beats of %s s" % (h, dt)
    with TB.Frozen():
        HS.run(H, hive, h * GH, dt=dt, **kw)


def silk(hive):
    """Every unit of cord there is: the bank and what is on its way (the tray, the belt, the gullet, a capsule)."""
    return ECO.stock_of(hive, "silk") + LG.pipeline(hive).get("silk", 0.0)


def used(hive, res):
    return float(((hive["eco"].get("stats") or {}).get("used") or {}).get(res, 0.0))


# ====================================================================== 1. the flows
def flows():
    """The worked example of the handbook: each number of the row turned into a flow a game hour, against the ledger."""
    print("== flows: one bench, two women, one game hour")
    H, hive, (dev,) = hive_of()
    eco, L = hive["eco"], hive["eco"]["line"]
    med = [H.s.npcs.index[o]["med"] for o in dev["occ"]]
    d = 1                                                   # (deck 2)
    tone = sum(0.7 + 0.3 * float(m.get("tone", 0.8)) for m in med)
    mx = (0.85 + 0.25 * L["rhythm"]) * (0.6 + 0.4 * L["heat"][d])
    pf = min(1.0, eco["power"]["bank"][d] / 0.6)
    rate = ECO.rate(hive, dev)
    print("  lines: torque %.3f rhythm %.3f heat[2] %.3f water %.3f; bank[2] %.3f (%s)"
          % (L["torque"], L["rhythm"], L["heat"][d], L["water"], eco["power"]["bank"][d], eco["power"]["band"][d]))
    print("  sat %s, mx %.4f, power factor %.3f -> rate %.4f; working units (tone) %.3f"
          % (dev["sat"], dev["mx"], pf, rate, tone))
    check(near(rate, pf * mx, 0.01), "rate = min(sat) x power factor x mult = 1 x %.3f x %.4f = %.4f (ECO.rate %.4f)"
          % (pf, mx, pf * mx, rate))
    s0, u0, w0, st0 = silk(hive), used(hive, "salt"), used(hive, "water"), med[0]["strain"]
    go(H, hive, 2.0)                                        # (5 whole far beats of 20 s)
    made = (silk(hive) - s0) / 2.0
    check(near(made, 0.5 * tone * rate, 0.01),
          "silk: 0.5 x units %.3f x rate %.4f = %.4f a gh (made %.4f; the tray holds %s)"
          % (tone, rate, 0.5 * tone * rate, made, dev.get("tray")))
    salt = (used(hive, "salt") - u0) / 2.0
    check(near(salt, 0.1 * tone, 0.02), "salt: 0.1 x units %.3f = %.4f a gh, whatever the rate (used %.4f)"
          % (tone, 0.1 * tone, salt))
    print("  water used by the whole hive: %.3f a gh (the bench 0.2 x %.3f, the Lung 0.05 x 4, %d women drinking 0.03)"
          % ((used(hive, "water") - w0) / 2.0, tone, len(hive["captives"])))
    need = 0.01 * 2 + 0.004
    print("  power it draws: 0.01 pu x 2 women + 0.004 idle = %.3f pu (a lumen cell is 0.05 pu-gh: %.2f cells a gh)"
          % (need, need / 0.05))
    want = 0.02 - 0.2 / 24.0                                # (the row's rate less what the beat mends: med_drift False)
    got = (med[0]["strain"] - st0) / 2.0
    check(near(got, want, 0.02), "her strain: +0.02 a gh by the row - 0.2 a day mended by the beat (med_drift False) = "
          "%+.5f (%+.5f)" % (want, got))
    # a fault halves the multiplier - inside the clamp 0.6 .. 1.4
    dev["fault"] = True
    go(H, hive, 0.4)
    f = dev["mx"]
    check(near(f, 0.6, 0.001), "a faulted bench: mx %.4f x 0.5 clamped to %.2f (never under 0.6)" % (mx, f))


# ====================================================================== 2. bg in closed form
def bg():
    print("== bg: one 1200 s step = 1200 steps of 1 s (U8)")
    H, hive, (dev,) = hive_of()
    k = D.KINDS["demo"]
    a, b = [H.s.npcs.index[o] for o in dev["occ"]]
    for sm in (a, b):
        sm["med"]["strain"] = 0.1
        sm["taken"]["end_t"] = H.now() + 10 * DAY           # (inside her session: bg stops at its end by itself)
    t = H.now()
    k.bg(H, hive, dev, 0, dev["occ"][0], a, 1200.0, t + 1200.0)
    for i in range(1200):
        k.bg(H, hive, dev, 1, dev["occ"][1], b, 1.0, t + i + 1.0)
    check(abs(a["med"]["strain"] - b["med"]["strain"]) < 1e-9 and near(a["med"]["strain"], 0.1 + 0.02 * 24, 1e-6),
          "strain %.6f = %.6f (0.1 + 0.02 x 24 gh)" % (a["med"]["strain"], b["med"]["strain"]))


# ====================================================================== 3. near = far = remote
def all_stocks(hive):
    """The gate's stocks (test_hollow_background.stocks), the goods on their way counted: a remote hive's cord reaches
    the bank up to one 120 s beat after a near hive's - in its tray, at the gullet or in a capsule meanwhile."""
    out = {"stock." + k: float(v) for k, v in hive["eco"]["stock"].items()}
    for r, n in LG.pipeline(hive).items():
        out["stock." + r] = out.get("stock." + r, 0.0) + n
    out["lumen.cells"] = float(ECO.lumen_total(hive))
    return out


def equal():
    print("== equal: a game day at 1 s, 20 s and 120 s beats (the gate's EQ measures and tolerances)")
    TB.stocks = all_stocks
    for name, n in (("fed", 1), ("starving", 3)):           # (10 salt is the cap: one bench eats 4.5 a day, three 13.5)
        H0, hive0, benches = hive_of(benches=n, salt=10.0)
        ids = [o for d in hive0["devices"].values() for o in d["occ"] if o]
        n0, runs = silk(hive0), {}
        for t in ("near", "far", "remote"):
            c0 = time.process_time()
            H, hive, snap, log = TB.run_eq(H0, BG.EVERY_DESIGN[t], (), ids)
            snap.update(all_stocks(hive))
            runs[t] = (snap, log)
            spill = ((hive["eco"].get("stats") or {}).get("spill") or {}).get("silk", 0.0)
            print("  %-8s %-6s silk +%.3f (spilled %.2f) salt %.3f water %.4f pneuma %.4f strain %.5f (%.2f s CPU)"
                  % (name, t, snap["stock.silk"] - n0, spill, snap["stock.salt"], snap["line.water"],
                     snap["line.pneuma"], snap["med.%s.strain" % benches[0]["occ"][0]], time.process_time() - c0))
        for t, abs_ in (("far", TB.FAR_ABS), ("remote", TB.REMOTE_ABS)):
            w = TB.worst(runs["near"][0], runs[t][0], rel=0.01, abs_=abs_)
            r = TB.beq(runs["near"][1], runs[t][1])
            check(all(x[4] <= 1.0 for x in w), "%s: near = %s at the day's end; worst %s" % (name, t, TB.fmt(w, 2)))
            check(r[0][0] <= 1.0 and r[1][0] <= 1.0 and r[3] == 0,
                  "%s: near = %s every 120 s along the day; worst stock %.2f of its 15 %%" % (name, t, r[0][0]))


def watched():
    """The same hive with the bench's women in the world (tick) and out of it (bg): the same outputs and bodies."""
    print("== watched: her tick in the world = her bg out of it (6 game hours)")
    out = {}
    for mode in ("out", "in"):
        H, hive, (dev,) = hive_of(seed=3)
        ids = list(dev["occ"])
        if mode == "in":                                    # (activated: as the world does when the player comes near)
            for i, nid in enumerate(ids):
                n = HS.npc_of(H, nid)
                n.d["med"].update(H.s.npcs.index[nid]["med"])
                end = H.s.npcs.index[nid]["taken"].get("end_t")
                ah = HS.hold_in(H, hive, dev, n, i)
                ah["end_t"] = end
        s0 = silk(hive)
        random.seed(5)
        go(H, hive, 6.0, dt=1.0)
        st = [(H.s.npcs.active[x].d if x in H.s.npcs.active else H.s.npcs.index[x])["med"]["strain"] for x in ids]
        out[mode] = (silk(hive) - s0, sum(st) / 2, hive["eco"]["line"]["pneuma"], ECO.stock_of(hive, "salt"),
                     sum(1 for x in ids if x in H.s.npcs.active))
        print("  %-3s of the world (%d in it): silk +%.3f strain %.5f pneuma %.4f salt %.3f" % ((mode,) + (out[mode][4],) +
              out[mode][:4]))
    a, b = out["out"], out["in"]
    check(near(a[0], b[0], 0.01) and abs(a[1] - b[1]) < 0.005 and near(a[3], b[3], 0.01) and b[4] == 2 and a[4] == 0,
          "the same life, seen or not: silk %.3f / %.3f, strain %.4f / %.4f" % (a[0], b[0], a[1], b[1]))


# ====================================================================== 4. starving
def made_in(H, hive, h=2.0):
    """Cord a game hour, measured over whole far beats (2 gh = 5 x 20 s; a device is worked on its beat, so 1 gh = 2.5
    beats would read 0.77 and 1.15 in turn)."""
    s0 = silk(hive)
    go(H, hive, h)
    return (silk(hive) - s0) / h


def starve():
    print("== starve: what stops it, how softly, and that nobody is harmed by it")
    H, hive, (dev,) = hive_of()
    eco = hive["eco"]
    full = made_in(H, hive)
    strain = lambda: H.s.npcs.index[dev["occ"][0]]["med"]["strain"]
    # a stock: rationed - the share left is the share worked
    eco["stock"]["salt"] = 0.0
    go(H, hive, 0.4)
    s0 = strain()
    zero = made_in(H, hive)
    check(zero < 1e-6 and strain() <= s0 and all(dev["occ"]) and ECO.running(dev),
          "no salt: silk %.3f a gh (fed: %.3f), sat %s - the bench is on, she only sits (strain %.4f -> %.4f)"
          % (zero, full, dev["sat"], s0, strain()))
    eco["stock"]["salt"] = 9.0
    go(H, hive, 0.4)
    # a line read as a threshold: torque 0.3
    for did, dv in hive["devices"].items():
        if dv["kind"] == "sx_stair":
            ECO.sabotage(H, hive, dv, "stop", "p", H.now())
    go(H, hive, 1.2)
    tq = eco["line"]["torque"]
    stand = made_in(H, hive)
    check(tq < 0.3 and stand < 1e-6 and dev["sat"]["torque"] == 0.0,
          "both Stairs stopped: torque %.3f < 0.3 -> sat.torque %s, silk %.3f a gh; the fallback flags %s"
          % (tq, dev["sat"]["torque"], stand, sorted(eco["fb"])))
    salt = eco["stock"]["salt"]
    go(H, hive, 1.2)
    check(abs(eco["stock"]["salt"] - salt) < 1e-6, "the spool stands: no salt is eaten either (eco_units gives 0; by the "
          "row alone the settle would take on: %.3f in 1.2 gh)" % (ROW["eats"]["salt"] * 1.88 * 1.2))
    for dv in hive["devices"].values():
        ECO.resume(dv, "a1", hive=hive)
    go(H, hive, 2.0)
    check(near(made_in(H, hive), full, 0.05), "started again: silk back to %.3f a gh within 2 gh" % full)
    # one of the two at her `stops` rule: nobody but the Cantor reads it, the settle would count her on
    med = [H.s.npcs.index[o]["med"] for o in dev["occ"]]
    med[0]["strain"], med[1]["strain"] = 0.75, 0.1          # (far enough past .6 to stay there for the hours measured)
    go(H, hive, 0.4)
    salt, v0 = eco["stock"]["salt"], med[0]["strain"]
    half, both = made_in(H, hive, 2.0), ROW["eats"]["salt"] * 1.88 * 2.0
    eaten = salt - eco["stock"]["salt"]
    check(near(half, full / 2.0, 0.05) and near(eaten, both / 2.0, 0.05) and med[0]["strain"] <= v0,
          "one woman at her stop: silk %.3f a gh of %.3f, salt %.4f eaten of %.4f, her strain %.4f -> %.4f"
          % (half, full, eaten, both, v0, med[0]["strain"]))


def power():
    print("== power: the bands on its deck (its row: shed 2; a hive whose doctrine wants it sheds it one band later)")
    for p, want, doctrine in ((0.80, "full", "harvest"), (0.45, "dim", "harvest"), (0.22, "shed", "harvest"),
                              (0.22, "shed", "labor"), (0.10, "release", "harvest"), (0.02, "failed", "harvest")):
        H, hive, (dev,) = hive_of()
        hive["doctrine"], hive["lumen"] = doctrine, 0
        for dv in hive["devices"].values():                 # (the generator off: the banks run on what they hold)
            if dv["kind"] == "sx_gen":
                dv["on"] = False
        pw = hive["eco"]["power"]
        pw["bank"][:] = [p, p, p]
        n0 = sum(1 for o in dev["occ"] if o)
        ECO.settle(H, hive, 1.0, H.now())
        b1, r1, idle = pw["band"][1], ECO.rate(hive, dev), ECO.shed_now(hive, dev)
        go(H, hive, 0.2, dt=1.0)
        n1 = sum(1 for o in dev["occ"] if o)
        print("  bank %.2f %-7s (%s): eff_shed %d, rate %.3f, idle %-5s held %d -> %d after 10 clock s"
              % (p, b1, doctrine, ECO.eff_shed(hive, ECO.row("demo")), r1, idle, n0, n1))
        check(b1 == want, "a bank of %.2f reads %s" % (p, want))
        if want == "dim":
            check(near(r1, 0.45 / 0.6 * dev["mx"], 0.03), "DIM: rate = bank / 0.6 x mx = %.3f" % (0.45 / 0.6 * dev["mx"]))
        if want == "shed" and doctrine == "harvest":
            check(r1 == 0.0 and n1 == 2, "SHED with eff_shed 2: it idles (rate 0) and she stays")
        if want == "shed" and doctrine == "labor":
            check(r1 > 0.0 and n1 == 2, "SHED with eff_shed 3 (labor wants it): it runs on at bank / 0.6")
        if want in ("release", "failed"):
            check(n1 == 0, "%s: its women are let go (own shed 2 <= 4; one device a clock second in RELEASE)" % want.upper())


# ====================================================================== 5. sabotage and restart
def sabotage():
    print("== sabotage: the row's effects through the economy, their tags, the hive's repair")
    if CH is None:
        return print("  skipped: no chores.py in this tree nor in fp/wp23")
    H, hive, (dev,) = hive_of()
    eco = hive["eco"]
    unit(H, hive, "a1", "keeper")                           # (no Wright: nobody mends it unseen while we look)
    full = made_in(H, hive)
    do = lambda job, by: CH.do(H, hive, dev, job, by, now=H.now())
    r = ECO.sabotage(H, hive, dev, ROW["effects"]["halt"], "p", H.now())        # (the panel's engine calls this)
    print("  halt -> %s tags %s" % (r["eff"], r["tags"]))
    go(H, hive, 1.2)
    t1 = ECO.tagged(hive, "stock:silk", H.now())
    check(made_in(H, hive) < 1e-6 and t1 and t1["by"] == "p" and t1["dev"] == dev["id"],
          "halted: nothing made, the shortfall is the player's work (tag stock:silk by %r) - past its half hour, it stands"
          % (t1 or {}).get("by"))
    check(not any(do("restart", b) for b in ("p", None, "stranger")), "the player's hand restarts nothing")
    check(do("restart", "a1") and ECO.running(dev), "a Wright's does (chores.do -> ECO.resume)")
    go(H, hive, 1.2)                                        # (a standing tag was kept to 0.5 gh past the next beat)
    again = made_in(H, hive)
    check(ECO.tagged(hive, "stock:silk", H.now()) is None and near(again, full, 0.02),
          "1.2 gh later the tag has lapsed and it makes %.3f a gh again" % again)
    # jam: the same stop with dev["jam"]
    ECO.sabotage(H, hive, dev, ROW["effects"]["wedge"], "p", H.now())
    check(dev.get("jam") and not ECO.running(dev) and not do("restart", "a1"),
          "wedge -> jam: dev.jam and st.on False; the row's `restart` is closed, `unjam` is open")
    check(do("unjam", "a1") and ECO.running(dev) and not dev.get("jam"), "unjam undoes it")
    # its own share of a line held off, for 4 gh or until a Wright's service
    def pneuma(h=2.0):
        eco["line"]["pneuma"] = 0.4                         # (away from the cap)
        go(H, hive, h)
        return (eco["line"]["pneuma"] - 0.4) / h
    gain = pneuma()
    r = ECO.sabotage(H, hive, dev, ROW["effects"]["pinch"], "p", H.now())
    held, cord = pneuma(), made_in(H, hive, 1.2)            # (3.2 of its 4 gh)
    check(near(gain - held, 0.03 * 1.88 * ECO.rate(hive, dev), 0.05) and near(cord, full, 0.03),
          "pinch -> %s, tags %s: the bench's own %.4f a gh is off (the hive %+.4f, before %+.4f), the cord goes on"
          % (ROW["effects"]["pinch"], r["tags"], gain - held, held, gain))
    check(ECO.mend(hive, dev, H.now()) == 1 and near(pneuma(), gain, 0.05), "a Wright's service (ECO.mend) lifts it")


def loot():
    print("== loot: a tray, and what the care reserve keeps back")
    H, hive, (dev,) = hive_of()
    hive["eco"]["line"]["torque"] = 0.0
    for dv in hive["devices"].values():
        if dv["kind"] == "sx_stair":
            dv["on"] = False                                # (the belts stand: the tray waits for a Drone)
    LG.put(hive, "silk", 3.4, dev)
    print("  tray %s; put again 2.0 -> %.2f goes in, the rest is spilled %s" % (
        dev["tray"], LG.put(hive, "silk", 2.0, dev), hive["eco"]["stats"].get("spill")))
    dry = ECO.take_loot(H, hive, dev, ROW["effects"]["take_cord"], "p", dry=True)
    got = ECO.take_loot(H, hive, dev, ROW["effects"]["take_cord"], "p", now=H.now())
    check(dry["items"] == got["items"] and got["n"] == 4 and ECO.tagged(hive, "stock:silk", H.now()),
          "take:tray gives whole units (%s), leaves %s and tags stock:silk for a game day" % (got["items"], dev["tray"]))
    berth = HS.device(H, hive, "berth", deck=1)
    HS.hold_out(H, hive, berth, HS.woman(H, "care1", seed=77))
    res = ECO.care_reserve(hive)
    hive["lumen"] = int(res)
    a = ECO.take_loot(H, hive, dev, "take:lumen_cell:1", "p", dry=True)
    hive["lumen"] = int(res) + 4
    b = ECO.take_loot(H, hive, dev, "take:lumen_cell:n", "p", dry=True)
    check(a["why"] == "reserve" and b["ok"] and b["n"] <= int(res) + 4 - res,
          "the care reserve is %.2f cells: with %d in the hive a take is refused (%r), with %d it gives %s"
          % (res, int(res), a["why"], int(res) + 4, b["items"]))


# ====================================================================== 6. the chores
def unit(H, hive, uid, caste):
    from test_hollow_cantor2 import _unit
    H.inside = lambda hv, pos, pad=0.0: True                # (the stand-in's manager has no world's extent test)
    return _unit(H, hive, uid, caste)


def chores():
    print("== chores: the row's jobs and the generic ones, read by the castes' own index (chores.py)")
    if CH is None:
        return print("  skipped: no chores.py in this tree nor in fp/wp23")
    for c in CH.specs("demo"):
        c = c.spec
        print("  %-8s by %-13s w %.2f dur %4.1f s needs %-30s fn %-8s unseen %s gh"
              % (c["job"], "/".join(c["caste"]), c["w"], c["dur"], c["needs"], c["fn"], c["unseen_h"]))
    check([c.job for c in CH.specs("demo")] == ["restart", "unjam", "string", "repair", "regrow", "service", "collect"],
          "its own three, then repair, regrow, service (it has a sabotage verb) and collect (it has a tray)")
    H, hive, (dev,) = hive_of()
    check(CH.refresh(H, hive, dev) == (), "nothing is open at a sound bench")
    ECO.sabotage(H, hive, dev, "stop", "p", H.now())
    check(CH.refresh(H, hive, dev) == ("restart",), "halted: `restart` is open")
    go(H, hive, 4.8)
    check(not ECO.running(dev), "4.8 gh later still halted: no Wright lives in this hive")
    unit(H, hive, "uW", "wright")
    go(H, hive, 0.8)
    check(ECO.running(dev) and not dev.get("ch"), "with a Wright in the hive and nobody near: the hive's own hand restarted it")
    # an event's price: a new set of reeds costs a resin, once - never a rate in `eats`
    res0, s0 = ECO.stock_of(hive, "resin"), silk(hive)
    dev["proc"]["reed"] = 0.02                              # (0.8 of a cord left)
    H.s.npcs.index.pop("uW")
    go(H, hive, 4.0)
    check(near(silk(hive) - s0, 0.8, 0.01) and dev["ch"] == ["string"] and ECO.workers(H, hive, dev, ECO.row("demo"), "salt",
                                                                                 BG.occ_of(H, dev)) == 0.0,
          "the last reeds wind 0.8 of a cord (%.3f), then nothing is made and no salt is eaten; `string` is open"
          % (silk(hive) - s0))
    unit(H, hive, "uW", "wright")
    go(H, hive, 2.0)
    check(near(ECO.stock_of(hive, "resin"), res0 - 1.0) and reeds(dev) > 0.9 and not dev.get("ch"),
          "new reeds fitted unseen: resin %.1f -> %.1f, reeds %.2f" % (res0, ECO.stock_of(hive, "resin"), reeds(dev)))
    # the castes' own gate for one kind: python3 -B tests/test_hollow_castes2.py --kind demo --unit
    T2 = borrowed("test_hollow_castes2", "tests/test_hollow_castes2.py")
    if T2 is not None:
        T2.QUIET[0] = True
        T2.kind_chores("demo")
        check(T2.N[0] > 0 and not T2.FAILS, "test_hollow_castes2.kind_chores('demo'): %d checks, %d failed %s"
              % (T2.N[0], len(T2.FAILS), T2.FAILS[:3]))


# ====================================================================== 7. the Cantor
def cantor():
    print("== cantor: the need draws a woman to the bench, its gate, her session's end, her exit")
    H, hive, devs = TE.hive_with(AROUND + [("demo", 2, 0), ("berth", 1, 1), ("berth", 1, 1), ("berth", 1, 1),
                                           ("cradle", 2, 0), ("cradle", 2, 0)], seed=4, lumen=30)
    dev = devs[len(AROUND)]
    hive["cantor"] = unit(H, hive, "uC", "cantor") or "uC"
    hive["eco"]["stock"].update({"silk": 0.0, "salt": 20.0})
    plan = A.plan_of(None)
    kd = plan.kinds["demo"]
    print("  alloc reads: main product %r, session %s cap %s gh min %s gh, wantable %s"
          % (kd.main, kd.skind, kd.cap_h, kd.min_h, kd.wantable))
    tired = devs[len(AROUND) + 1]["occ"][0]
    H.s.npcs.index[tired]["med"]["strain"] = 0.5            # (over the entry gate's 0.25)
    held = []
    for i in range(int(8 * GH / 20.0)):                     # (her walk alone takes 4 gh: the stand-in's devices are 80 m off)
        H.s.clock.t += 20.0
        beat2.run(H, hive, 20.0, H.now())
        held = [o for o in dev["occ"] if o]
        if len(held) == 2:
            break
    check(len(held) == 2 and tired not in held,
          "within %.1f gh the two rested women sit at the bench (%s), the tired one does not"
          % ((i + 1) * 20.0 / GH, held))
    nid = held[0]
    tk = H.s.npcs.index[nid]["taken"]
    print("  her session ends at +%.1f gh (cap_h)" % ((tk["end_t"] - H.now()) / GH))
    H.s.npcs.index[nid]["med"]["strain"] = 0.58             # (over the exit's mark)
    for i in range(int(12 * GH / 20.0)):
        H.s.clock.t += 20.0
        beat2.run(H, hive, 20.0, H.now())
        if nid not in dev["occ"]:
            break
    where = H.devices.get(H.s.npcs.index[nid]["taken"].get("dev"))[1]
    check(where is not None and where["kind"] == "cradle", "strain 0.58 >= 0.55: her exit rule moves her to %s in %.1f gh"
          % ((where or {}).get("kind"), (i + 1) * 20.0 / GH))
    other = [o for o in dev["occ"] if o and o != nid]
    if other:
        o = other[0]
        H.devices._session_done(D.KINDS["demo"], hive, dev, dev["occ"].index(o), o, None, H.now())
        check((hive.get("notes") or {}).get(o, {}).get("best") == "demo", "session_done notes best: %s"
              % (hive.get("notes") or {}).get(o))


# ====================================================================== 8. the halted twin
def twin():
    """hivetwin: the same hive twice, one with the lever pulled - nothing may be worse for any woman (I-CARE)."""
    print("== twin: halting the bench harms nobody, anywhere in the hive")
    H, hive, (dev,) = hive_of(settle=2 * GH)
    did = dev["id"]

    def lever(H_, hive_):
        ECO.sabotage(H_, hive_, hive_["devices"][did], "stop", "p")
    worse, base, lev = TWIN.check(H, hive["id"], lever, 6 * GH, dt=20.0, seed=5)
    a = [base["end"]["people"][o]["strain"] for o in dev["occ"]]
    b = [lev["end"]["people"][o]["strain"] for o in dev["occ"]]
    check(not worse, "nothing worse in the halted twin (%s); strain %.4f -> base %.4f, halted %.4f"
          % (worse[:3] or "0 differences", H.s.npcs.index[dev["occ"][0]]["med"]["strain"], a[0], b[0]))


# ====================================================================== 9. the kind's own checks, on the runner's library
def own():
    print("== own: kinds_demo.py (a kind's tests/kinds/<key>.py) on the runner's library")
    lib = borrowed("kinds", "tests/kinds/__init__.py", "fp/wp31r", need="Ctx")
    if lib is None:
        return print("  skipped: no tests/kinds/__init__.py with beds in this tree nor in fp/wp31r")
    import kinds_demo
    for ok, what in kinds_demo.checks(lib.Ctx("demo", seed=1)):
        check(ok, what)


JUDGES = ("U1", "U2", "U3", "U5", "U8", "U9", "U-E", "U-C")


def runner():
    """The per-kind runner's checks that judge the economy side: tests/test_hollow_kind.py --kind demo --only U1,U2,..."""
    print("== runner: test_hollow_kind.py's checks of the row and the class")
    if borrowed("kinds", "tests/kinds/__init__.py", "fp/wp31r", need="Ctx") is None:
        return print("  skipped: no runner in this tree nor in fp/wp31r")
    T = borrowed("test_hollow_kind", "tests/test_hollow_kind.py", "fp/wp31r")
    r = T.run_kind("demo", only=JUDGES)
    check(not [x for x in r.out if x[0] == "FAIL"], "%d of the runner's lines ok, %d failed, %d skipped" % tuple(
        sum(1 for x in r.out if x[0] == s) for s in ("ok", "FAIL", "skip")))


SECTIONS = (flows, bg, equal, watched, starve, power, sabotage, loot, chores, cantor, twin, own, runner)


def main():
    names = sys.argv[1:]
    t0 = time.process_time()
    TE.register_standins()
    install()
    for fn in SECTIONS:
        if not names or fn.__name__ in names:
            fn()
    from sentient.core import errors
    seen = list(getattr(errors, "_seen", ()))
    check(not seen, "no error was reported by the engine%s" % ("" if not seen else ": %s" % seen[:3]))
    print("\n%s  (%.1f s CPU)" % ("ALL OK" if not FAILS else "%d FAILED: %s" % (len(FAILS), FAILS),
                                  time.process_time() - t0))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
