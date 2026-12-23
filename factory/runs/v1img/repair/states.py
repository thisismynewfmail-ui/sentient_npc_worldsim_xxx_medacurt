"""Repair probe (WP-V1IMG): the people suite's own cocoon harness (COCOON_JS), with what her snapshot says of her body changed after
the bands are fitted (tick 100): a feeling, cold, pain - all at once, or gone.  Every case's whole surface against the bands (three
times in the two seconds after the change), the static body and the crystals.
Usage: python3 -B states.py <worktree> <out.json> [V1,V2,...] [devices.js to use instead]"""
import importlib.util, json, os, re, shutil, sys, tempfile, time
wt, outp = sys.argv[1], sys.argv[2]
want = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else None
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
GRIEF = {"em": ["grief", 1.0], "cold": 1.0, "pain": 1.0}
VAR = {
    "V1": ("everyone cold and in pain on top of her feeling", {"a": {"em": "own", "cold": 1.0, "pain": 1.0}, "b": {"em": "own", "cold": 1.0, "pain": 1.0}}),
    "V2": ("fitted in grief, cold and in pain; then calm", {"a": GRIEF, "b": {"em": None}}),
    "V3": ("fitted calm; then grief, cold and pain", {"a": {"em": None}, "b": GRIEF}),
    "V4": ("fitted in grief, cold and in pain; then proud", {"a": GRIEF, "b": {"em": ["pride", 1.0]}}),
    "V5": ("fitted proud; then grief, cold and pain", {"a": {"em": ["pride", 1.0]}, "b": GRIEF}),
}
def one(s, a, b):
    assert s.count(a) == 1, (s.count(a), a)
    return s.replace(a, b)
def patched(v):
    s = tp.COCOON_JS
    new = "em: e.em || undefined, cold: e.cold || undefined, pain: e.pain || undefined, yaw: e.obj.rotation.y,"
    s = one(s, new if new in s else "em: e.em || undefined, yaw: e.obj.rotation.y,", "...stateOf(e, tick), yaw: e.obj.rotation.y,")
    s = one(s, "  let tick = 0;\n", "  let tick = 0;\n  const VAR = " + json.dumps(v) + ";\n  const stateOf = (e, tk) => { const q = tk <= 100 ? VAR.a : VAR.b, r = {}, em = q.em === 'own' ? e.em : q.em; if (em) r.em = em; if (q.cold) r.cold = q.cold; if (q.pain) r.pain = q.pain; return r; };\n")
    s = one(s, "for (const c of G) { c.turn = [9, -9];", "for (const c of ROUNDS) { c.turn = [9, -9];")
    s = one(s, "if (c.band && r % 2 === 0) {", "if (c.band && r % 4 === 2) {")
    s = one(s, "bandsAgainst(c, r === 10 ? null : (part) => part === 'head' || part.startsWith('hinge_'))", "bandsAgainst(c)")
    s = one(s, "n: c.n, body: c.body });", "n: c.n, body: c.body, band: c.band });")
    return s.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(tp.captive_mind()))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
res = {}
for k, (what, v) in VAR.items():
    if want and k not in want: continue
    TMP = tempfile.mkdtemp(prefix="states_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
    t0 = time.time()
    try:
        tp.copy_modules(TMP)
        if len(sys.argv) > 4:
            src = open(sys.argv[4], encoding="utf-8").read()
            src = re.sub(r"from '\./hollow/([a-z_]+)\.js'", r"from './hollow/\1.mjs'", src)
            src = re.sub(r"from '(\.\.?)/([a-z_]+)\.js'", r"from '\1/\2.mjs'", src)
            open(os.path.join(TMP, "hollow", "devices.mjs"), "w", encoding="utf-8").write(src.replace("from 'three'", "from 'file://%s'" % tp.THREE))
        r = tp.node_run(shutil.which("node"), TMP, "states.mjs", patched(v), limit=2400)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    if not r or r.get("error"):
        print(k, what, "ERROR", str(r and r.get("error"))[:1200], flush=True); continue
    res[k] = r
    json.dump(res, open(outp, "w"))
    print("%s %s (%d s) errors %s" % (k, what, time.time() - t0, r["errors"][:2]))
    for q in ("B", "E", "HS", "G", "C"):
        if q not in r: continue
        rows = r[q]
        body = [c for c in rows if c["body"]["near"] or c["body"]["cryst"] or c["body"]["off"]]
        band = [c for c in rows if c["band"]["inside"] or c["band"]["deep"] >= 0 or c["band"].get("across") or c["band"].get("reach") != 1]
        head = [c for c in rows if c["deep"] >= 0]
        print("   %-2s %3d cases: shell %d, bands %d, head %d touch; nearest band %.1f mm, head %.2f px" % (q, len(rows), len(body), len(band), len(head), -1000 * max(c["band"]["deep"] for c in rows), -max(c["deep"] for c in rows)))
        for c in body[:6]: print("        shell", c["h"], c["md"], c["look"], c["em"], {a: c["body"][a] for a in ("near", "inside", "cryst", "off")}, c["body"]["ex"][:2])
        for c in sorted(band, key=lambda c: -c["band"]["deep"])[:8]: print("        band ", c["h"], c["md"], c["look"], c["em"], {a: c["band"].get(a) for a in ("inside", "deep", "across", "reach")}, c["band"]["ex"][:3])
        for c in head[:4]: print("        head ", c["h"], c["md"], c["look"], c["em"], c["deep"])
    sys.stdout.flush()
