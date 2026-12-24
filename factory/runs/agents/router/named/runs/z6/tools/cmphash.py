import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3])
bad = 0
assert set(a) == set(b), (sorted(set(a) ^ set(b)))
for k in a:
    for f in a[k]:
        if a[k][f] != b[k][f]:
            bad += 1
            if f == "rest":
                print("DIFF", k, "rest:", [q for q in a[k]["rest"] if a[k]["rest"][q] != b[k]["rest"].get(q)])
            else:
                print("DIFF", k, f)
print("%d plans compared, %d differences" % (len(a), bad))
sys.exit(1 if bad else 0)
