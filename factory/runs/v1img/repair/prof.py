"""Summarise a V8 .cpuprofile: self time by function (top N)."""
import json, sys, collections
p = json.load(open(sys.argv[1])); n = int(sys.argv[2]) if len(sys.argv) > 2 else 25
nodes = {q["id"]: q for q in p["nodes"]}; dt = p["timeDeltas"]; tot = collections.Counter(); S = 0
for sid, d in zip(p["samples"], dt):
    f = nodes[sid]["callFrame"]; tot[(f["functionName"] or "(anon)", f["url"].split("/")[-1], f["lineNumber"] + 1)] += d; S += d
print("total %.1f s" % (S / 1e6))
for k, v in tot.most_common(n): print("%6.2f s  %5.1f %%  %s" % (v / 1e6, 100 * v / S, k))
