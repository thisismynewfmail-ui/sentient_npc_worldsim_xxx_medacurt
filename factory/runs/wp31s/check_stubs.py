"""Compares stub_data.py with the designs' own tables (integration.md 2.1 and 2.2, layout.md 8.5, client_arch.md 6.0b,
plan.md Appendix B, tests/data/registry47_model.json).  Prints every difference; nothing is written."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stub_data as S                       # noqa: E402

D = os.path.join(HERE, "..", "..", "design")
FIELDS = ("key", "label", "shape", "rgb", "light", "deck", "tier", "slots", "capacity", "posture", "cls", "wp", "agg")
K = {r[0]: dict(zip(FIELDS, r), id=485 + i) for i, r in enumerate(S.IDENT)}
KEYS = [r[0] for r in S.IDENT]
bad = 0


def diff(where, k, what, mine, theirs):
    global bad
    bad += 1
    print("%-14s %-12s %-10s mine %r  theirs %r" % (where, k, what, mine, theirs))


integ = open(os.path.join(D, "integration.md"), encoding="utf-8").read().split("\n")
i21 = next(i for i, x in enumerate(integ) if x.startswith("### 2.1 "))
i22 = next(i for i, x in enumerate(integ) if x.startswith("### 2.2 "))
i23 = next(i for i, x in enumerate(integ) if x.startswith("### 2.3 "))
seen = []
for ln in integ[i21:i22]:
    m = re.match(r"\| (\d+) \| `(\w+)` \| (\d+): (.+?), (\w+)(?: \([^)]*\))?, \((\d+),(\d+),(\d+)\), (\d+) \| (.+?) \| (\w+) \| (\d+)", ln)
    if not m:
        if re.match(r"\| \d+ \| `", ln):
            print("UNPARSED", ln[:120])
        continue
    n, k = int(m[1]), m[2]
    if n > 33:
        continue
    seen.append(k)
    d = K[k]
    if KEYS.index(k) != n - 1:
        diff("I2.1", k, "order", KEYS.index(k), n - 1)
    for what, mine, theirs in (("id", d["id"], int(m[3])), ("label", d["label"], m[4]), ("shape", d["shape"], m[5]),
                               ("rgb", d["rgb"], (int(m[6]), int(m[7]), int(m[8]))), ("light", d["light"], int(m[9])),
                               ("tier", d["tier"], m[11]), ("slots", d["slots"], int(m[12]))):
        if mine != theirs:
            diff("I2.1", k, what, mine, theirs)
    halls = re.findall(r"`(\w+\*?)`", m[10])
    for h in halls:
        if h.endswith("*") and not any(x.startswith(h[:-1]) for x in S.HALLS[k]) or not h.endswith("*") and h not in S.HALLS[k]:
            diff("I2.1", k, "hall", S.HALLS[k], h)
print("integration 2.1:", len(seen), "rows")
# 2.2: the keys and their steps (a step stands in the last bracket after a key when it is a number)
n = 0
for ln in integ[i22:i23]:
    m = re.match(r"\| `(\w+)` \| (.+?) \|", ln)
    if not m or m[1] not in K:
        continue
    k, cell = m[1], m[2]
    n += 1
    keys = {}
    for part in cell.split(";"):
        a = re.search(r"`(\w+)`", part)
        if not a:
            print("??", k, part)
            continue
        st = re.findall(r"\((?:step )?([0-9.]+)(?: each| rad)?\)", part)
        keys[a[1]] = float(st[-1]) if st else 0
    if list(keys) != list(S.ST[k]):
        diff("I2.2", k, "st keys", list(S.ST[k]), list(keys))
    for a, v in keys.items():
        if a in S.ST[k] and float(S.ST[k][a]) != v:
            diff("I2.2", k, "step " + a, S.ST[k][a], v)
    if set(S.STWORDS[k]) != set(S.ST[k]):
        diff("words", k, "st words", sorted(S.STWORDS[k]), sorted(S.ST[k]))
print("integration 2.2:", n, "rows")
# plan Appendix B: package, client module, poses, aggregator
plan = open(os.path.join(D, "plan.md"), encoding="utf-8").read().split("\n")
b = next(i for i, x in enumerate(plan) if x.startswith("## Appendix B"))
n = 0
for ln in plan[b:b + 70]:
    c = [x.strip() for x in ln.strip().strip("|").split("|")]
    if len(c) < 4:
        continue
    m = re.search(r"`(\w+)`", c[1]) or re.search(r"`(\w+)`", c[0])
    if not m or m[1] not in K:
        continue
    n += 1
    k = m[1]
    wp = re.search(r"D\d\.\d", ln)
    if wp and wp[0] != K[k]["wp"]:
        diff("plan B", k, "package", K[k]["wp"], wp[0])
    agg = re.search(r"kinds_(\w+)\.js", ln)
    if agg and agg[1] != K[k]["agg"]:
        diff("plan B", k, "aggregator", K[k]["agg"], agg[1])
print("plan Appendix B:", n, "rows")
model = json.load(open(os.path.join(sys.argv[1], "tests/data/registry47_model.json"), encoding="utf-8"))["kinds"]
for k in KEYS:
    r, d = model[k], K[k]
    for what, mine in (("tier", d["tier"]), ("slots", d["slots"]), ("capacity", d["capacity"]), ("crowned", k in S.CROWNED),
                       ("care", k in S.CARE), ("holds", d["slots"] > 0),
                       ("distressing", d["slots"] > 0 and k not in S.CALM)):
        if what in r and r[what] != mine:
            diff("model", k, what, mine, r[what])
    if "deck" in r and tuple(r["deck"]) != tuple(d["deck"]):
        diff("model", k, "deck", d["deck"], r["deck"])
    if "body" in r and (r["body"] or {}).get("posture") not in (None, d["posture"]):
        diff("model", k, "posture", d["posture"], r["body"]["posture"])
    w = {x for x in S.WANTS if k in S.WANTS[x]}
    if "doctrine" in r and set((r["doctrine"] or {}).get("wants", {})) != w:
        diff("model", k, "wants", sorted(w), r["doctrine"])
    if "makes" in r:
        a, bb = {x for x in r["makes"] if x != "_how"}, set(S.ECON[k][3])
        if a != bb:
            diff("model", k, "makes", sorted(bb), sorted(a))
print("model keys of a row:", sorted(model["lung"]))
print("differences:", bad)
