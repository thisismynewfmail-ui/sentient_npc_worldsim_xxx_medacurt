"""Compare two fuzz results (trunk, base): cases that raise on the trunk and not at the base; cases that send fewer
tiles or unclean JSON on the trunk; cases that report new errors only on the trunk.  Grouped by (target, key, op, what)."""
import json, re, sys
T, B = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
print("cases trunk %d, base %d, common %d" % (len(T), len(B), len(set(T) & set(B))))
g = {}
nums = lambda s: [int(x) for x in re.findall(r"\d+", s)]
tot = {"raise both": 0, "raise base only": 0}
for k in T:
    if k not in B:
        continue
    (rt, et), (rb, eb) = T[k], B[k]
    target, key, label, op = k.split("|")
    if op == "bg" and rb.startswith("ok n/a"):
        # (no background cursor at the base: only a raise there counts, against v1's own work())
        if not rt.startswith("RAISE"):
            continue
    why = None
    if rt.startswith("RAISE") and rb.startswith("RAISE"):
        tot["raise both"] += 1
    if rb.startswith("RAISE") and not rt.startswith("RAISE"):
        tot["raise base only"] += 1
    if rt.startswith("RAISE") and not rb.startswith("RAISE"):
        why = "RAISES on the trunk only: " + rt[6:]
    elif op in ("join", "chunk") and rt.startswith("ok") and rb.startswith("ok"):
        nt, nb = nums(rt), nums(rb)
        if nt[0] < nb[0]:
            why = "fewer tiles: %s against %s" % (rt, rb)
        elif nt[0] - nt[1] > nb[0] - nb[1]:
            why = "unclean JSON: %s against %s" % (rt, rb)
    if why is None and et and not eb and not rt.startswith("RAISE"):
        why = "errors reported on the trunk only (none at the base): %s" % sorted(re.sub(r":\d+", "", e) for e in et)[:2]
    if why is None and rt != rb and not rt.startswith("RAISE") and not rb.startswith("RAISE") and op not in ("join", "chunk"):
        why = "outcome differs: %s against %s" % (rt, rb)
    if why:
        g.setdefault((target, key, op, why[:230]), []).append(label)
for k, v in sorted(g.items()):
    print("%-6s %-10s %-14s %s\n        junk: %s" % (k[0], k[1], k[2], k[3], ", ".join(v)))
print("groups %d; %s" % (len(g), tot))
