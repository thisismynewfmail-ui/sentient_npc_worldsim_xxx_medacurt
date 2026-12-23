p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/06_look.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("### 2.7 The modes (`poses.js:57-95`)", "### 2.7 The modes (`poses.js:58-94`)")
rep("a reclined pose is drawn against an UPRIGHT back (`pr.back || 0`, 342). `--kinds` is parsed and ignored (36-41): every pose is drawn.",
    "the couch's back always stands at its own .17 (`pr.back` is never set, 342-343; also on `fp/wp27`), so a pose with another `recline` or `rc` goes into it HERE: judge the fit on your machine's sheet. `--kinds` is parsed and ignored (36-41): every pose is drawn.")
rep("2. Your kind in Node: `test_hollow_factory_client.py --kind <key>` builds it, counts draws, triangles and vertices, no browser. Fix budgets before any picture.",
    "2. Your kind in Node: `python3 -B $DK/demo/client/run.py --kind <key> --tree $W` (seconds: draws, triangles, vertices, far share, light rule, bytes, `frame()` ms, junk states). Fix budgets before any picture.")
rep("The tool writes one box per cell plus the content gate (9 boxes) and the look gate (6).",
    "The tool writes one box per cell plus the content gate (9 boxes; 13 after `fp/wp27`) and the look gate (6).")
rep("WP-27's repair is renaming panel variants: 42 of its 100 boxes could not be answered. The people gallery writes no `review.md`: say in your report which sheets you read.",
    "On the preview it also asks for panel variants that were never made (42 of 100 boxes in WP-27's own run): say so, do not tick. The people gallery writes no `review.md` yet: name the sheets you read in your report.")
rep("(never almond-shaped, lipped, folded, puckered), no pairs of domes, no eggs, sacs, wombs or pods, no hanging drop with something inside.",
    "(never almond-shaped, lipped, folded, puckered), no pairs of domes, no eggs, ovoids, smooth domes, sacs, wombs or pods, no hanging drop with something inside; nothing opens, hatches or splits like a shell. No picture, name or label of pregnancy, birth or offspring.")
rep("*Buds*: ridged irregular knots.", "*Buds*: matte ridged irregular knots, wider than tall, lit only along their ridges.")
rep("and without a table it only watches; the people gallery writes `review.md` and draws each seat at its angle with the pad in its own material; one content gate for all tools (13 boxes: hatching images, the Throatway, unit's hands added). The people gallery still has no `--kinds`.",
    "and without a table it only watches, arms down; the people gallery writes `review.md` + `report.json` and takes `--only chores_<caste>`; one content gate for all tools (13 boxes: hatching images, the Throatway, a unit's hands added). Still missing there: `--kinds` for people, the couch's back following `recline`.")
open(p, "w", encoding="utf-8").write(s)
print(len(s.splitlines()), "lines", len(s), "chars")
