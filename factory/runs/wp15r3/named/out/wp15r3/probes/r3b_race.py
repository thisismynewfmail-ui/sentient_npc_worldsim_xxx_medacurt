"""WP15R3 (resumed): the vault mirror under random play - stones counted by kind, chunks that go and come, a missing
cell, the router, draws, gifts, saves.  python3 -B <this> <seeds> <ops> <split|room|settled> [first seed]
 split  : each vault's chunk goes and comes by itself, and a hand may take in the very tick it loads
 settled: the same, but a tick passes between a load and the next move (chunks load well out of reach)
 room   : all vaults' chunks go and come together, a tick after (the hall is one room)"""
import json, os, random, sys
ROOT = os.getcwd()
for d in (os.path.join(ROOT, "tests"), ROOT):
    sys.path.insert(0, d)
sys.dont_write_bytecode = True
import test_hollow_logistics as T
from sentient.hollow import economy as ECO, logistics as L
from sentient.items import items as I
from sentient.core import errors
SEEDS, OPS, MODE = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
FIRST = int(sys.argv[4]) if len(sys.argv) > 4 else 0
BOOKED = os.environ.get('BOOKED', '1') == '1'     # a take is read before its vault goes away
KINDS = ["gem_ruby", "gem_sapphire", "gem_topaz", "gem_diamond", "gem_quartz"]
bad = {"KIND": [], "CONS": [], "OFFER": [], "QUIET": [], "D3": [], "ERR": []}
stats = {"takes": 0, "owed": 0, "unread_tick_kind": 0, "runs": 0}


def stones(slots):
    return [s for s in slots or () if s and s["k"].startswith("gem_")]


class Split(T.World):
    """Each vault cell can be away by itself (as if every vault stood in a chunk of its own)."""
    def __init__(self):
        super().__init__()
        self.off = set()

    def get(self, x, y, z):
        return None if (int(x), int(y), int(z)) in self.off else super().get(x, y, z)

    def get_tile(self, x, y, z):
        return None if (int(x), int(y), int(z)) in self.off else super().get_tile(x, y, z)

    def set_tile(self, x, y, z, d):
        return False if (int(x), int(y), int(z)) in self.off else super().set_tile(x, y, z, d)


T.World = Split


def spl(hive):
    return hive['eco'].get('stats', {}).get('spill', {}).get('gems', 0.0)


def one(seed):
    rng = random.Random(seed)
    H, hive = T.rig()
    T.Interact(H)
    v = [tuple(c) for c in hive["a"]["vaults"]]
    cells = list(hive["a"]["vaults"])
    hive["vault_q"] = []
    st = hive["eco"]["stock"]
    st["gems"], st["geodes"] = 6.0, 0.0
    got, intro = {}, {k: 0 for k in KINDS}
    intro["gem_quartz"] = 10 ** 9
    made, used, given = 6.0, 0.0, 0.0
    out = {}                                       # player's net stones by kind
    T.hall(H, hive)
    H.s.tick_n = 10000
    H.logi.step(0.05)
    away, hspill = set(), 0.0
    trace = []

    def tick(n=1):
        T.tick(H, n)

    def load(cs):
        for c in cs:
            H.s.world.off.discard(c)
            away.discard(c)

    def say(k, x):
        if len(bad[k]) < 400:
            bad[k].append("seed %d op %d %s | %s" % (seed, op, x, "; ".join(trace[-int(os.environ.get('TL', 9)):])))
    for op in range(OPS):
        r = rng.random()
        k = rng.choice(KINDS)
        n = rng.randint(1, 4)
        if r < .10:                                # goods arrive in the stock
            s0 = ECO.stock_of(hive, "gems"); p0 = spl(hive); L._receive(hive, [I.make(k, n)], "store"); hspill += spl(hive) - p0
            made += ECO.stock_of(hive, "gems") - s0; intro[k] += n; trace.append("bank %d %s" % (n, k))
        elif r < .22:                              # ... or in the hoard, to be routed
            L.hoard_add(hive, [I.make(k, n)], "store"); made += n; intro[k] += n; trace.append("hoard %d %s" % (n, k))
        elif r < .34:
            s0 = ECO.stock_of(hive, "gems"); q0 = sum(s["n"] for s in stones(hive["vault_q"]))
            p0 = spl(hive); L.hoard_route(hive, rng.randint(1, 8)); hspill += spl(hive) - p0
            made += (ECO.stock_of(hive, "gems") - s0) - (q0 - sum(s["n"] for s in stones(hive["vault_q"])))
            trace.append("route")
        elif r < .44:                              # the hive uses stones
            d = ECO.draw(hive, "gems", float(rng.randint(1, 6))); used += d; trace.append("draw %g" % d)
        elif r < .68:                              # the player takes from a vault it can reach
            c = rng.choice([v[0], v[4], v[0], v[4], rng.choice(v)])
            i = v.index(c)
            t = H.s.world.get_tile(*c)
            if c in away or not t or hive["a"]["vaults"][i] is None:
                continue
            H.s.player.open = {"kind": "container", "pos": list(c)}
            if rng.random() < .25:
                tick()
                t = H.s.world.get_tile(*c)
            for j, s in enumerate(t["inv"]):
                if s and s['k'].startswith('gem_') and rng.random() < .7:
                    m = rng.randint(1, s["n"])
                    out[s["k"]] = out.get(s["k"], 0) + m
                    s["n"] -= m
                    if s["n"] <= 0:
                        t["inv"][j] = None
                    stats["takes"] += 1
                    trace.append("TAKE %d %s chest %d%s" % (m, s["k"], i, " (not read since it loaded)" if
                                 c in (H.logi._away.get(hive["id"]) or ()) else ""))
                    if out[s["k"]] > intro.get(s["k"], 0):
                        late = c in (H.logi._away.get(hive["id"]) or ())
                        stats["unread_tick_kind"] += late
                        say("KIND", "%s out %d of %d%s" % (s["k"], out[s["k"]], intro.get(s["k"], 0),
                                                           " LATE" if late else ""))
                        intro[s["k"]] = out[s["k"]]
            if rng.random() < .6:
                H.s.player.open = None
        elif r < .73:                              # a gift
            c = rng.choice(v)
            i = v.index(c)
            t = H.s.world.get_tile(*c)
            have = [x for x in out if out[x] > 0]
            if c in away or not t or not have or hive["a"]["vaults"][i] is None or None not in t["inv"]:
                continue
            x = rng.choice(have)
            s = I.make(x, 1)
            H.s.player.open = {'kind': 'container', 'pos': list(c)}
            out[x] -= 1
            t["inv"][t["inv"].index(None)] = s
            trace.append("GIVE %s chest %d" % (x, i))
        elif r < .80:                              # chunks go
            if BOOKED:
                H.logi.mirror(hive)
            cs = v if MODE == "room" else [rng.choice([v[0], v[4], rng.choice(v)])]
            if MODE == "room" or H.logi._open_chest() in cs:
                H.s.player.open = None
            for c in cs:
                H.s.world.off.add(c)
            away.update(c for c in v if H.s.world.get(*c) is None)
            trace.append("unload %s" % [v.index(c) for c in cs])
        elif r < .87 and away:
            cs = list(away) if MODE == "room" else [rng.choice(sorted(away))]
            load(cs)
            away.intersection_update(c for c in v if H.s.world.get(*c) is None)
            trace.append("load %s" % [v.index(c) for c in cs])
            if MODE != "split":
                tick()
        elif r < .89:
            if BOOKED:
                H.logi.mirror(hive)
            i = rng.randrange(len(v))
            hive["a"]["vaults"][i] = None if hive["a"]["vaults"][i] else cells[i]
            trace.append("cell %d %s" % (i, "back" if hive["a"]["vaults"][i] else "gone"))
            if hive["a"]["vaults"][i]:             # (a junk plan is mended at a load of the save: a fresh Logistics)
                H.logi = L.Logistics(H)
            H.logi._geo.clear()
            tick()
        elif r < .92:
            hive["eco"]["logi"] = json.loads(json.dumps(hive["eco"]["logi"]))
            trace.append("save")
        elif r < .96:
            H.logi.after_beat(hive); trace.append("after_beat")
        else:
            H.s.tick_n += 100; H.logi.step(0.05); trace.append("pass")
        if rng.random() < .4:
            tick()
            trace.append("tick")
            runs, real = [0], type(H.logi).mirror

            def counted(h, write=True):
                runs[0] += 1
                return real(H.logi, h, write)
            tick()                               # (a booked take may leave the hoard changed: one run more)
            if H.s.tick_n * .05 - H.logi._t1 < 4.7:
                H.logi.mirror = counted
                tick(2)
                del H.logi.mirror
                stats["runs"] += runs[0]
                if runs[0]:
                    say("QUIET", "%d runs in 2 idle ticks, away %d" % (runs[0], len(away)))
            free = int(L._free(hive, "gems") + 1e-9)
            if hive["a"]["vaults"][0] and v[0] not in away:
                sh = sum(s["n"] for s in stones(H.s.world.get_tile(*v[0])["inv"]) if not s.get("geode"))
                if sh > free and L._sigs(H.s.world.get_tile(*v[0])['inv']) == L._mir_of(H.s.world.get_tile(*v[0])):
                    say("OFFER", "chest 0 offers %d, free %d" % (sh, free))
        if os.environ.get('TR') and int(os.environ['TR'].split(',')[0]) <= op <= int(os.environ['TR'].split(',')[1]):
            tl = {i: {str(x['k']) + ('o' if 'owner' in x else ''): x['n'] for x in stones(H.s.world.tiles[c]['inv'])} for i, c in enumerate(v)}
            print('OP', op, trace[-3:], 'open', H.s.player.open and v.index(tuple(H.s.player.open['pos'])), 'stock', ECO.stock_of(hive, 'gems'), 'mix', dict(L._st(hive)['gems_q']), 'owed', L._st(hive)['owed'], 'q', sum(x['n'] for x in stones(hive['vault_q'])), 'out', sum(out.values()), 'bal', made - used - sum(out.values()) - (ECO.stock_of(hive, 'gems') - L._st(hive)['owed'].get('gems', 0) + sum(x['n'] for x in stones(hive['vault_q']))), {a: b for a, b in tl.items() if b}, 'away', [v.index(c) for c in away], 'cells', [i for i, c in enumerate(hive['a']['vaults']) if not c])
        stats["owed"] = max(stats["owed"], L._st(hive)["owed"].get("gems", 0))
        if op % 40 == 39:                          # everything loaded, booked: the ledger
            for i, c in enumerate(cells):
                hive["a"]["vaults"][i] = c
            H.logi._geo.clear()
            load(list(away)); H.s.player.open = None
            sp = lambda: hive['eco'].get('stats', {}).get('spill', {}).get('gems', 0.0)
            H.logi.mirror(hive)
            have = ECO.stock_of(hive, "gems") - L._st(hive)["owed"].get("gems", 0.0) \
                + sum(s["n"] for s in stones(hive["vault_q"]))
            net = sum(out.values()) + sp() - hspill
            if abs(made - used - net - have) > 1e-6 - 0:
                say("CONS", "made %g used %g out %g have %g" % (made, used, net, have))
                made += have - (made - used - net)


n0 = len(errors._seen)
with T.Alarms():
    for sd in range(FIRST, FIRST + SEEDS):
        op = -1
        try:
            one(sd)
        except Exception as e:
            import traceback
            bad["ERR"].append("seed %d %s" % (sd, traceback.format_exc()[-500:]))
if len(errors._seen) > n0:
    bad["ERR"].append(str(list(errors._seen)[n0:][:3]))
print(MODE, SEEDS, "x", OPS, {k: len(x) for k, x in bad.items()}, stats)
for k, x in bad.items():
    for e in x[:3]:
        print("  ", k, e)
