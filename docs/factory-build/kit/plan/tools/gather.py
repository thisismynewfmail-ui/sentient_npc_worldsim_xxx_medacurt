"""Gather every design's per-kind data into one JSON (scratch; reference for integration.md)."""
import json, re, sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/plan/tools")
import mdtab
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/design/"
E, L, C = D + "economy_minds.md", D + "layout.md", D + "client_arch.md"
K = {}
def row(k):
    return K.setdefault(k, {})
def take(path, lo, hi, tag, keycol=0):
    for t in mdtab.tables(path, lo, hi):
        for r in t["rows"]:
            k = mdtab.key_of(r[keycol])
            row(k)[tag] = dict(zip(t["head"], r))
take(E, 719, 781, "econ_R1")
take(E, 781, 831, "econ_R8")
take(E, 831, 889, "econ_R2")
take(E, 889, 937, "econ_R3")
take(E, 937, 981, "econ_R4")
take(E, 981, 1025, "econ_R7")
take(E, 1476, 1518, "econ_R5")
take(L, 586, 642, "layout_82")
take(C, 1256, 1302, "client_60", keycol=1)
take(C, 1302, 1347, "client_60b")
take(C, 2282, 2324, "client_73")
# chores by kind (R6)
for t in mdtab.tables(E, 1354, 1389):
    for r in t["rows"]:
        d = dict(zip(t["head"], r))
        job = mdtab.key_of(d["job"])
        for k in re.findall(r"\b([a-z]+)\b", d["kinds"]):
            row(k).setdefault("chores", []).append([job, d["caste"], d["kinds"]])
ctl = json.load(open(D + "controls.json"))
for o in ctl["kinds"]:
    row(o["key"])["controls"] = {"verbs": [[v["v"], v["cls"], v["on"], v.get("item"), v.get("needs"), v.get("hold")] for v in o["verbs"]],
                                  "seqs": [[s["s"], s["cls"], [x["v"] for x in s["steps"]]] for s in o["seqs"]],
                                  "locks": [[l.get("l"), l.get("type"), l.get("verb")] for l in o["locks"]],
                                  "dials": [[p["p"], p.get("scope"), p.get("dir")] for p in o["params"]],
                                  "effects": o["effects"], "pose": o["pose"], "console": o["console"], "layout": o["layout"],
                                  "overload": o["overload"], "override": o["override"], "care_kind": o["care_kind"],
                                  "fixture": o["fixture"], "slots": o["slots"], "where": o["where"], "exposure": o["exposure"]}
json.dump(K, open("/tmp/claude-0/s/700943689241/scratchpad/factory/plan/kinds_all.json", "w"), indent=1)
print(len(K), sorted(K))
