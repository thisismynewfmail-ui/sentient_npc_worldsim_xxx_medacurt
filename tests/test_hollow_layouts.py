"""The layouts a hive gives its machines, as the pictures and the builders use them (tools/hollow_layouts.py and its json).

    python tests/test_hollow_layouts.py            (half a minute of work: the fifteen hives are built once)
    python tests/test_hollow_layouts.py --quick    (without the hives: only what the file says of itself)

  1. tools/hollow_layouts.json is what the generator gives: every distinct layout of every kind in the fifteen hives (three
     sizes, five doctrines), its counts, its place, the light there.  Changed the generator?  Then:
         python3 -B tools/hollow_layouts.py --write
     and look at what the changed kinds make of it (node tools/hollow_layouts.mjs --kinds <kind> --out <dir>).
  2. Turning a layout is what the stamp does: the static geometry (tile.g) of a device made from a layout of the file, turned
     to a facing, equals that of the device the hive itself builds there, for every kind and every facing the hives have.
  3. The file holds together: the cells fill their boxes, a machine's own cells and its keeper's are free, the keeper stands
     on something, every kind of the registry is in it.
  4. What the pictures are made from: a real device record a layout, a woman in every place, each within the layout's box.
  5. The tools' manners: --show, --help, no picture into the repository.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import hollow_layouts as HL                                             # noqa: E402

FAILS = []


def check(ok, text):
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        FAILS.append(text)
    return ok


def geometry(H, hive, spec, at=(0, 60, 0)):
    """The tile's static g of a device made from a spec that stands at its own anchor."""
    from sentient.hollow import devices as D
    dev = H.devices.make(hive, spec, lambda x, y, z: (x, y, z), 0)
    k = D.KINDS.get(spec["kind"])
    return json.loads(json.dumps(dev["g"])), [int(dev["stand"][i] - dev["a"][i]) for i in range(3)], k is not None


def rounded(x):
    """Every number of a structure to a centimetre (a quarter turn's sines leave dust), angles folded into one turn."""
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [rounded(v) for v in x]
    if isinstance(x, float):
        return round(x, 2) + 0.0
    return x


def same_g(a, b):
    """Two g's alike: sc's yaws compared as angles."""
    import math
    a, b = rounded(a), rounded(b)
    sa, sb = a.pop("sc", None), b.pop("sc", None)
    if a != b or (sa is None) != (sb is None):
        return False
    for p, q in zip(sa or (), sb or ()):
        if max(abs(p[i] - q[i]) for i in range(3)) > 0.011 or abs(math.remainder(p[3] - q[3], 2 * math.pi)) > 0.02:
            return False
    return len(sa or ()) == len(sb or ())


def the_hives(data):
    """1. and 2.: the generator run once."""
    kept = []                                                          # (spec as the hive has it, its layout's key)
    real = HL.placements

    def watch(plan):
        out = real(plan)
        kept.extend((s, plan) for s, _how in out)
        return out
    HL.placements = watch
    try:
        new = json.loads(json.dumps(HL.collect()))
    finally:
        HL.placements = real
    diff = HL.differences(data, new)
    n = sum(len(v) for v in new["kinds"].values())
    check(not diff, "the file holds what the generator gives: %d kinds, %d layouts%s"
          % (len(new["kinds"]), n, "" if not diff else " - NOT: " + "; ".join(diff[:6]) + "  (python3 -B tools/hollow_layouts.py --write)"))

    import hollowstand as HS
    H = HS.stand_h()
    hive = HS.v1_hive(H)
    by_key = {}
    for kind, rows in new["kinds"].items():
        for r in rows:
            by_key[(kind, json.dumps(r["spec"], sort_keys=True))] = r
    seen, bad, facings, coded = set(), [], set(), set()
    for spec, _plan in kept:
        geo = HL.turned(spec, (4 - spec["f"]) & 3)
        key = (spec["kind"], json.dumps({k: v for k, v in geo.items() if k not in HL.PLACE_KEYS}, sort_keys=True))
        if (key, spec["f"]) in seen:
            continue
        seen.add((key, spec["f"]))
        r = by_key.get(key)
        if r is None:
            bad.append("%s: a layout that is not in the file" % spec["kind"])
            continue
        where = {k: spec.get(k) for k in HL.PLACE_KEYS if k in spec}
        a, sa, has = geometry(H, hive, dict(spec))
        b, sb, _ = geometry(H, hive, dict(HL.turned(dict(r["spec"], **where), spec["f"], spec["a"]), id="x"))
        facings.add(spec["f"])
        if has:
            coded.add(spec["kind"])
        if not same_g(a, b) or sa != sb:
            bad.append("%s %s facing %d: %s, the hive's %s" % (spec["kind"], r["name"], spec["f"], json.dumps(b)[:160], json.dumps(a)[:160]))
    check(not bad and len(facings) == 4, "a layout turned to a facing is the device the hive builds there: %d layouts with a facing, %d kinds with code%s"
          % (len(seen), len(coded), "" if not bad else " - NOT: " + " | ".join(bad[:4])))


def the_file(data):
    from sentient.hollow import kindspec as KS
    from sentient.world import blocks as B
    kinds = set(data["kinds"])
    want = {b["name"][5:] for b in B.BLOCKS if b["name"].startswith("hdev_")}
    check(kinds == want, "every kind of the registry is in it (%d; missing %s, unknown %s)" % (len(kinds), sorted(want - kinds), sorted(kinds - want)))
    bad = []
    for kind, rows in data["kinds"].items():
        names = [r["name"] for r in rows]
        if len(set(names)) != len(names) or not all(names):
            bad.append("%s: names %s" % (kind, names))
        for r in rows:
            who, s = "%s '%s'" % (kind, r["name"]), r["spec"]
            try:
                cells = HL.cells_of(r, data["legend"])
            except ValueError as e:
                bad.append("%s: %s" % (who, e))
                continue
            if s["f"] != 0 or s["a"] != [0, 0, 0] or s["parts"][0][:3] != [0, 0, 0] or s["parts"][0][3] != "hdev_" + kind:
                bad.append(who + ": not turned to facing 0 about its anchor")
            for p in s["parts"]:
                if cells.get(tuple(p[:3]), (None,))[0] != "air":
                    bad.append("%s: its own cell %s is not free (%s)" % (who, p[:3], cells.get(tuple(p[:3]))))
            st = s.get("stand")
            if st:
                c, under = cells.get(tuple(st)), cells.get((st[0], st[1] - 1, st[2]))
                if c is None or c[0] not in ("air", "hollow_conduit", "hollow_vein", "hollow_lamp") and B.BY_NAME[c[0]]["solid"]:
                    bad.append("%s: its keeper's cell is not free (%s)" % (who, c))
                if under is None or under[0] == "air":
                    bad.append("%s: its keeper stands on nothing (%s)" % (who, under))
            if sum(r["as"].values()) != r["n"] or not r["sizes"] or not r["halls"] or not (0 <= r["light"] <= 15) or r["clear"][0] > r["clear"][1]:
                bad.append(who + ": its counts")
            if HL.unpack(HL.pack(list(cells.values()), data["legend"]), data["legend"]) != list(cells.values()):
                bad.append(who + ": its cells do not come back as they were packed")
            for n in (1, 2, 3):
                back = HL.turned(HL.turned(dict(s), n), 4 - n)
                if json.loads(json.dumps(back)) != json.loads(json.dumps(HL.turned(dict(s), 0))):
                    bad.append("%s: %d turns and back is not the same" % (who, n))
    check(not bad, "its layouts hold together: facing 0, free cells of its own, a keeper on his feet, names apart%s" % ("" if not bad else " - NOT: " + " | ".join(bad[:5])))
    alcove = {k for k in KS.SPECS if len([r for r in data["kinds"].get(k, ()) if set(r["as"]) == {"shell"}]) == 2}
    check(len(alcove) >= 10, "the growth kinds have both shells, the ring's and the niche's (%d: %s)" % (len(alcove), ", ".join(sorted(alcove))))


def the_stage(data):
    kinds = ["dynamo", "consoler", "berth"]
    st = HL.stage(kinds)
    L = st["layouts"]
    check([(r["kind"], r["i"]) for r in L] == [(k, i) for k in kinds for i in range(len(data["kinds"][k]))] and len(st["blocks"]) > 300 and st["stations"] and st["clothes"],
          "the pictures' data: a row a layout, the registry with it (%d rows)" % len(L))
    bad = []
    for r in L:
        who = "%s %d" % (r["kind"], r["i"] + 1)
        if r.get("error"):
            bad.append("%s: %s" % (who, r["error"]))
            continue
        t, b = r["tile"], r["box"]
        if t["type"] != "hdev" or t["f"] != r["f"] or not t.get("g") or len(t["occ"]) != len(r["people"]) or [p["id"] for p in r["people"]] != t["occ"] or not all(t["lk"]):
            bad.append("%s: its tile %s" % (who, json.dumps(t)[:200]))
        for p in r["people"]:
            if not (b[0] <= p["p"][0] <= b[3] + 1 and b[1] <= p["p"][1] <= b[4] + 1 and b[2] <= p["p"][2] <= b[5] + 1) or not p["app"] or "k" not in p["hold"] or "at" in p["hold"]:
                bad.append("%s: her %s" % (who, json.dumps({k: v for k, v in p.items() if k != "app"})[:200]))
        if any(not (b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5]) for c in r["cells"] + r["parts"] + r["other"]):
            bad.append(who + ": cells outside its box")
    check(not bad and {r["f"] for r in L} == {1, 2, 3}, "... each a real device, turned, a woman in every place inside its box%s" % ("" if not bad else " - NOT: " + " | ".join(bad[:4])))
    one = HL.stage(["yoke"], facing=0)["layouts"][0]
    check(one["f"] == 0 and [c[:3] for c in one["parts"]] == [p[:3] for p in data["kinds"]["yoke"][0]["spec"]["parts"]], "... and at the facing that is asked for")


def the_manners():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    py = os.path.join(ROOT, "tools", "hollow_layouts.py")
    r = subprocess.run([sys.executable, "-B", py, "--show", "censer"], capture_output=True, text=True, env=env)
    check(r.returncode == 0 and "censer: " in r.stdout and "S" in r.stdout and "hang" in r.stdout, "--show says a kind's layouts and draws their floors (%d lines)" % r.stdout.count("\n"))
    r = subprocess.run([sys.executable, "-B", py, "--show", "nosuch"], capture_output=True, text=True, env=env)
    check(r.returncode == 1 and "no hive builds or grows it" in r.stdout, "... and that there is no such kind")
    node = shutil.which("node")
    if not node:
        print("skip the pictures' tool: no node")
        return
    js = os.path.join(ROOT, "tools", "hollow_layouts.mjs")
    r = subprocess.run([node, js, "--help"], capture_output=True, text=True, env=env)
    check(r.returncode == 0 and "--kinds" in r.stdout and "\nsheet: " not in "\n" + r.stdout, "the pictures' tool: --help says how and draws nothing")
    inside = os.path.join(ROOT, "tools", "nowhere")
    r = subprocess.run([node, js, "--kinds", "consoler", "--out", inside], capture_output=True, text=True, env=env)
    check(r.returncode == 2 and "refused" in r.stderr and not os.path.exists(inside), "... and it writes nothing into the repository")
    with tempfile.TemporaryDirectory() as tmp:
        link = os.path.join(tmp, "in")
        os.symlink(os.path.join(ROOT, "tools"), link)
        r = subprocess.run([node, js, "--kinds", "consoler", "--out", os.path.join(link, "nowhere")], capture_output=True, text=True, env=env)
        check(r.returncode == 2 and not os.path.exists(inside), "... not through a link either")


def main():
    data = HL.load()
    the_file(data)
    the_stage(data)
    the_manners()
    if "--quick" not in sys.argv:
        the_hives(data)
    print("\n" + ("%d FAILED" % len(FAILS) if FAILS else "all good"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
