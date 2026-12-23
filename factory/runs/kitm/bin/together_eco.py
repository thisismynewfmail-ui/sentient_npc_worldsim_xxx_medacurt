"""together_eco.py <out.json> [sizes] [doctrines] [days] - run inside the trial tree: hives of generator 2 with every kind live, crewed as a founding
crews them and 30 % full (the prefill's round over the kinds), nobody near (beats of 20 clock s), over 6 game days: what settles, what starves, who is never
staffed, who never makes."""
import sys, json, random, time, collections
sys.path[:0] = ["tests", "."]
import hollowstand as HS
from sentient.hollow import captive_mind, hive_gen2 as G2, devices as D, economy as ECO, kindspec as K, logistics as L, CREW, beat2
from sentient.core import errors
D.load_kinds()
out, sizes = sys.argv[1], (sys.argv[2].split(",") if len(sys.argv) > 2 else ["small", "medium", "large"])
docs = sys.argv[3].split(",") if len(sys.argv) > 3 else list(K.DOCTRINES)
days = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
fill = float(sys.argv[5]) if len(sys.argv) > 5 else 0.30
DAY, GH = K.GAME_DAY, K.GAME_HOUR
res = json.load(open(out)) if __import__("os").path.exists(out) else {}


def one(size, doc, seed=7):
    H = HS.stand_h()
    plan = HS.trim_plan(G2.build_hive2(seed, doc, size))
    hive = HS.v2_hive(H, plan=plan)
    ex = plan["extent"]; hive["bounds"] = list(ex)
    H.plans = {hive["id"]: plan}
    H.s.player.pos = [ex[2] + 3000.0, 61.0, 0.0]
    for caste, n in CREW[size].items():
        for i in range(n):
            nid = "u_%s%d" % (caste, i)
            H.s.npcs.index[nid] = {"id": nid, "alive": True, "hcaste": caste, "ax": "unit", "name": "one of the hive"}
            hive["units"].append(nid)
            if caste == "cantor": hive["cantor"] = nid
    rng = random.Random(seed)
    places = collections.defaultdict(list)
    for dev in hive["devices"].values():
        k = D.KINDS[dev["kind"]]
        if k.holds and k.capacity:
            places[dev["kind"]] += [(dev, s) for s in range(dev["slots"])]
    cap = sum(map(len, places.values())) + 3 * len(hive["pens"])
    order = []
    ks = sorted(places); rng.shuffle(ks)
    while any(places.values()):
        for k in ks:
            if places[k]: order.append(places[k].pop())
    n = int(round(cap * fill))
    ids = []
    for i in range(n):
        w = HS.woman(H, "w%d" % i, seed=rng.randrange(1 << 30), age=rng.uniform(19.0, 48.0))
        dev, s = order[i] if i < len(order) else (None, None)
        if dev is None or HS.hold_out(H, hive, dev, w, s) is not None:
            H.mark_taken(H.s.npcs.records["w%d" % i], hive, "a1", how="raid", stage="pen"); H.pen_put_record(hive, H.pen_for(hive), "w%d" % i)
        hive["captives"].append("w%d" % i); ids.append("w%d" % i)
    n_dev = collections.Counter(d["kind"] for d in hive["devices"].values())
    slots = collections.Counter()
    for d in hive["devices"].values(): slots[d["kind"]] += d["slots"] if D.KINDS[d["kind"]].holds else 0
    staffed, first, made, lines, stocks, bands, lum, seen = collections.Counter(), {}, {}, [], [], [], [], collections.defaultdict(set)
    ledger0 = None
    t0, c0 = H.now(), time.process_time()
    beats = 0
    e0 = len(errors._seen)
    while H.now() - t0 < days * DAY - 1e-6:
        H.s.clock.t += 20.0; H.s.tick_n += 400
        beat2.run(H, hive, 20.0, H.now()); beats += 1
        for d in hive["devices"].values():
            for o in d["occ"]:
                if o: staffed[d["kind"]] += 1; seen[d["kind"]].add(o)
        if beats % 15 == 0:                                   # every 6 game hours
            eco = hive["eco"]
            lines.append({k: round(v, 3) if isinstance(v, (int, float)) else [round(x, 3) for x in (v.values() if isinstance(v, dict) else v) if isinstance(x, (int, float))] for k, v in eco["line"].items()})
            stocks.append({k: round(v, 2) for k, v in eco["stock"].items() if isinstance(v, (int, float))})
            bands.append(list(eco["power"]["band"])); lum.append(round(ECO.lumen_total(hive), 1))
    made = collections.Counter()
    for d in hive["devices"].values():
        for r, v in (d.get("out") or {}).items() if isinstance(d.get("out"), dict) else ():
            if isinstance(v, (int, float)): made["%s.%s" % (d["kind"], r)] += v
    where = collections.Counter()
    for nid in ids:
        tk = (H.s.npcs.index.get(nid) or {}).get("taken") or {}
        where["dev" if tk.get("dev") else tk.get("stage") or "out"] += 1
    return dict(size=size, doctrine=doc, devices=len(hive["devices"]), kinds=len(n_dev), women=n, places=sum(slots.values()), beats=beats,
                cpu_ms_beat=round(1000 * (time.process_time() - c0) / beats, 2), n_dev=dict(n_dev), slots=dict(slots),
                staff={k: round(staffed[k] / beats / slots[k], 3) for k in slots if slots[k]}, women_seen={k: len(v) for k, v in seen.items()},
                lines=lines, stocks=stocks, bands=bands, lumen=lum, made={k: round(v, 2) for k, v in made.items()}, where=dict(where),
                broken=sum(1 for d in hive["devices"].values() if d.get("broken")), stats={k: v for k, v in hive["eco"].get("stats", {}).items()}, dead=sum(1 for i in ids if not H.s.npcs.index[i].get("alive")),
                deaths=hive.get("stats"), queue=(hive["eco"].get("growth") or {}).get("queue"), errors=[str(x)[:200] for x in list(errors._seen)[e0:][:5]])


for size in sizes:
    for doc in docs:
        t = time.time()
        r = res["%s/%s" % (size, doc)] = one(size, doc)
        json.dump(res, open(out, "w"), default=str)
        print(size, doc, r["devices"], r["women"], r["where"], "%.0f s" % (time.time() - t), r["cpu_ms_beat"], r["errors"], flush=True)
