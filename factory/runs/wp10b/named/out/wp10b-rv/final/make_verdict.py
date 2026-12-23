# WP-10b re-verifier: one source for postverdict.md and postverdict.json (the object returned), so they cannot differ
import json, os
O = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10b-rv"
R = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp10b"

findings = [
 dict(kind="boundary",
  problem="Seat pads, new with the repair. Every flat pad seatGeo makes (throne, seatN, couch, deep, bench, stool, bed, trough and the rest) now has dark folds running together into a dark point in the middle of the seat, on glossy pink-red flesh, exactly where a captive sits or lies. WP-10's pads and the first-verified ones were smooth and taut. At best this reads as pinched satin upholstery, at worst as a puckered body part: in my judgement a content-gate risk, not a clear breach. No game code on the trunk draws these seats yet; on the factory-next preview the people gallery already seats captives in them, and the new kinds will use them in the game.",
  evidence=f"{O}/pics/gate2/p_throne_day.png, p_throne_hall.png and p_seats_all.png show WP-10's library, the first-verified version and the trunk side by side. Cause: commit 2535af4 repainted the flesh texture as fibres along v, and a pad is an ellipsoid with its pole in the middle of the seat (web/js/hollow/biomech.js:901-905), so every fibre converges there.",
  fix=f"Another package is already replacing the pads: PADS, branch fp/pads, not merged. I rendered its commit 6c6db1e beside the trunk ({O}/pics/pads/pads_day.png, pads_hall.png): a matte veined hide over ribs, no folds, no gloss, no pink. Its newer commit d40d627, which also redoes the Hush Cradle's bed, I did not render. Check and merge that; it is built on the factory-next preview, so it reaches the trunk only with or after the packages in there. A WP-10b fixer must NOT edit seatGeo's pads, or two agents will collide. If a stopgap is wanted first, give the pads a flat (planar) uv so the fibres run straight across."),
 dict(kind="boundary",
  problem="Wet flesh, in the game now. Flesh is twice as shiny as WP-10's: the art pass raised its gloss and gave it a sharp reflection, and the repair dulled the bone but not the flesh. The worst place is the belts' gullet, a flesh ring round a dark throat that slowly squeezes every 4.2 seconds. Its form and motion are v1's, not this package's, but the hard white highlights and the new fibres' dark pinch lines make it read as a wet orifice more than it did with WP-10's library. That is a risk under the gate's 'nothing wet that reads sexual'.",
  evidence=f"Brightest 0.1 % of pixels over the median: flesh 3.5 with WP-10's library, 8.0 first-verified, 7.4 on the trunk (bone 4.9, 6.9, 3.5). web/js/hollow/bmat.js:908 (uGloss, raised from 0.55 to 0.8) and :919 (SURF.flesh, roughness 0.2). Gullet: web/js/hollow/devices.js:2112-2113 and 3326-3348. Pictures, all three versions side by side: {O}/pics/gullet/gullet_day.png and gullet_hall.png; the project's own belt sheet: {O}/pics/dev_trunk/belts.png.",
  fix=f"In bmat.js take flesh's uGloss from 0.8 to about 0.4 and SURF.flesh from [0.03, 0.2, 1.0, 0.3] to about [0.02, 0.55, 1.0, 0.3]. Tried in a scratch copy ({O}/patches/flesh_dry.diff): the ratio drops to 4.2 and the wet band goes dull in hall light and softer by day ({O}/pics/dry/dry_hall.png, dry_day.png). It stays pink by day, so gloss is not what makes it pink. For whoever owns devices.js, outside this package's files: redraw the gullet as a chitin grate or with the library's iris instead of a flesh ring."),
 dict(kind="boundary",
  problem="longBone's head. longBone is new in WP-10b, and the docs send every new kind to it for beams, struts and oars. Its comment promises 'a pair of condyles (the head wide across, a notch between its two knobs)', but every head is one smooth dome: the notch is only a 12 % dent in the side. Standing upright and free it is a smooth shaft with a rounded head, a phallic silhouette, which the content gate rules out. Nothing in the game draws one like that today: no game code or tool on any hive branch calls it yet, and the devkit's two demos use it only as struts between parts. So it is a trap for the kinds still being built, not a breach on screen.",
  evidence=f"{O}/probes/condyle.mjs measured 960 outlines (40 seeds, q 1 and 0.45, 12 directions): none shows two knobs, and the deepest dip is 0.0 % of the head's radius. {O}/pics/dry/notch.png, left column, shows it by day. web/js/hollow/biomech.js:1307-1309 (the promise) and :1329 (the dent); {R}/doc_delta.md:58 and runs/devkit/06_look.md:221 (the advice to builders).",
  fix=f"Cut a real groove across each head, along its wide axis. A scratch version ({O}/patches/longbone_groove.diff; it only moves the head's existing vertices, so the cost stays the same) reads as bone at once: 546 of the 960 outlines show two knobs, the deepest dip is 22.8 % (notch.png, right column). It folds a few triangles inside the groove, so it needs doing properly. Add the outline check to tests/test_hollow_biomech.py. WP-10's spar, and the lamp stalk made of it, end in the same dome: say in the doc that a free end must be capped with a boneKnot or a rootFlare."),
 dict(kind="minor",
  problem="The chitin part of the first verdict's finding 6 is not fixed: highlights still break into hard stair steps with black notches. The repairer left it as the carapace's own form, the gaps where one band rides over the next. It is not: the same steps and notches sit on a plain chitin sac and on a flat chitin plate, which have no bands.",
  evidence=f"{O}/pics/gate2/a_chitin.png: the first-verified version and the trunk are nearly identical. Cause: web/js/hollow/bmat.js:276-288 takes the relief's slope from a 32-pixel height painting with linear filtering, so the slope is constant inside a texel and jumps at its edge; the repair's fade covers only distant views, where texels are small. Proof: smooth only that height lookup and the steps and the notch disappear ({O}/pics/rel/rel_chitin.png, {O}/pics/plate/plate.png). It shows in the hall-of-forms sheet (the front hose in {O}/pics/trunk/hall_t3_1.png) and on real devices by day (berth rails, dynamo spokes: {O}/pics/dev_trunk/). WP-10 had the same math, so it is not a regression, and it does not crawl when the camera moves.",
  fix=f"Read the height through a cubic B-spline filter: four textureGrad fetches in place of `float hgt = tx.a;` ({O}/patches/relief_smooth.diff). It also clears sinew's last sparkle dashes, and flicker goes down, not up (carapace 0.28 to 0.15 % of its pixels). I could not measure its cost on a real GPU; if it matters, blend back to the single fetch where the painting is not magnified. fp/pads edits the `vec3 N = ...` line just below, so keep the change to the height line."),
 dict(kind="minor",
  problem="The repair's own guards are too loose to hold it. The light-rule check lets one stepper frame change a bone sac by 24 of 255, while the shipped code changes it by 2, so three of the terms that must fade with uSheen can go back to switching with every suite green. Nothing pins the repairs of the first verdict's findings 5 to 7 either.",
  evidence=f"I broke the code on purpose and ran the package's suites ({O}/probes/mutate.out, mutate_browser.out). Still green in both: the hive's veins no longer fading with uSheen (the last step then jumps by 21 of 255), the pores (9), the mirrored hall (10), and bone made glossy again. The light suite caught 9 of 22 such changes; of the 13 it missed, one has no effect. Among the rest, run against the light suite only: the highlight, curvature and relief fades removed, and the knuckles back to a row of equal pegs.",
  fix="tests/test_hollow_shaders.py:269-278 and 422-425: lower the bound to about 8, which catches all three, and step a chitin and a flesh sac as well as bone. tests/test_hollow_biomech.py:616: check in the source that veins, trail, pores and the mirrored hall are each scaled by uSheen; pin SURF.bone, the three fades, and that neighbouring knuckles differ in size."),
 dict(kind="minor",
  problem="'No heavier than WP-10's vertebra at any quality' is false, and so is the cage's claim when it has no spine. The budget finding itself is fixed: every part the design names costs no more at q 1 and 0.45, and the later kinds' real calls I found cost no more either. But those kinds call the library at q 0.3 to 0.7, between the two checked qualities, and will trust the sentence.",
  evidence=f"Triangles against WP-10's at q 0.30 to 1.00 in steps of 0.01 ({O}/probes/q_curve.out): vertebra up to 8 % more (320 against 296 at q 0.87), default ribCage up to 9 % more and over at 17 of 71 steps, trough 9 %, Root Bloom trough 10 %, arches 4 to 6 %. A cage with spine:false ({O}/probes/nospine.out): 2080 against 1920 at q 1, 25 % more at q 0.74, and a tiny one 800 against 600. The Choir Lung's cage, the throne and seatN are never over. The sentences: web/js/hollow/biomech.js:1472-1473 and 455-456, {R}/doc_delta.md:22 and 26.",
  fix="Either cap the vertebra's and the band rib's segments by WP-10's at every q, or write what is true: no heavier at q 1 and 0.45, up to 10 % more in between, up to a third more for a small cage without its spine. Either way add a q sweep and a spineless cage to the suite's cost check."),
 dict(kind="minor",
  problem="The fail-soft promise is wider than the truth. The first verdict's cases and the repairer's 101 all pass, but 'never throws or makes NaN' and 'sizes that are not positive numbers take their defaults' do not hold for secondary options, where some junk values still throw, make NaN, hang or run out of memory. No game code on the trunk calls these generators yet, so the game cannot hit it today.",
  evidence=f"I fed every option of every new or changed generator 12 junk values, near and far ({O}/probes/optfuzz_trunk.out): 530 of 6072 cases fail, 9 % (WP-10's own generators: 519 of 1320, 39 %). Throws or NaN: rootFlare h and spread, collarAt w and a0, conduit collarW, tendonWrap a0, q as NaN or a string. Hangs or runs out of memory: Infinity for rootFlare's roots, nv and seg or longBone's knobs and segs; 1e-9 for spinePiston's r and cableBundle's bindEvery and clampEvery. The sentences: web/js/hollow/biomech.js:1222-1224 and {R}/doc_delta.md:57.",
  fix=f"Send the secondary sizes through the library's own pos() and num() and the counts through cnt(), give spacings a minimum, and read a q that is not a number as 1; or narrow the two sentences. The fuzz can be reused: {O}/probes/optfuzz_drv.mjs runs one child process a case, because some cases hang."),
 dict(kind="minor",
  problem="What still reads cheap, the rest of the first verdict's finding 7. The forms it named are all reworked and better. Left: (1) flesh walls read as rows of equal scales, because the 32-pixel painting repeats, on the real rest niche too; (2) cartilage (trachea, spine discs, pale hoses) reads as polished pearl, while the Dec 19 ruling wants the trachea ribbed and matte, and WP-25 had to make its own matte variant for the part that swells; (3) ribBellows reads as stacked glossy plastic saucers; (4) chitin floors repeat one short dark seam, like floorboards; (5) the flask ends in a flat black cap with a white straw; (6) most parts still stand side by side instead of growing into one another.",
  evidence=f"{O}/pics/trunk/hall_v1_t3_1.png (flesh wall, floor) and hall_t3_1.png (bellows, floor, pale hoses, flasks), {O}/pics/view/g_flask.png, {O}/pics/zoom/dev_ab3.png (rest niche, WP-10's library against the trunk). Cartilage: web/js/hollow/bmat.js:920 roughness 0.32, brightest pixels over median 4.8 (WP-10 5.2, the new bone 3.5), so it is no worse than before. WP-25's variant: web/js/hollow/conduits.js on factory-next, lines 67 and 1097-1110.",
  fix="None of these blocks anything. The numbers here are untested suggestions. Cartilage: raise SURF.cart's roughness to about 0.7 and cut the light passing through it. Flesh: mix in a second, larger, shifted sample of the painting to break the repeat. Bellows: look again once the flesh is dried (finding 2). Flask: a bone ferrule or knuckles over the cap. The rest belongs to the kinds' own compositions."),
]

checked_ok = [
 "First finding 1 (WP-10's shapes reachable): fixed. The repairer's 48 cases and my 1500 random option sets match WP-10 exactly, in every attribute and index.",
 "First finding 2 (cost): fixed at both checked qualities, q 1 and 0.45, for every part the design names. The Choir Lung's cage is 11,160 / 2,820 triangles against WP-10's 18,780 / 4,848. The real calls I found on later branches cost no more either.",
 "First finding 3 (camouflage blotches): fixed. Each surface now reads one reflection level; the floor is clean (pics/view/e_floor.png). The reflection layer is found by name, so other packages' layers cannot shift it.",
 "First finding 4 (flashing picture): fixed. One stepper frame changes no pixel by more than 7.6 of 255 over eight materials, in hall light and by day, and mean brightness by at most 5.6 %. Junk wants fall back to the default and a NaN recovers.",
 "First finding 5 (bone like chrome): fixed. Brightest pixels over median 3.5, against 6.9 when first verified and 4.9 with WP-10's library; it reads as matte ivory.",
 "First finding 6 (sparkle and aliasing), three of its four parts: fixed. Bone's checker, sinew's crosshatch and the floor's dashed lines are gone. Pixels that flicker when the camera shifts by less than a pixel: bone 0.67 % (first verified 1.78 %), sinew 1.64 % (5.39 %).",
 "First finding 7 (cheap forms): the forms it named are reworked and better: uneven knuckles, no cross-bar on the flask, uneven hoses, no cobbles. The rest is finding 8 here.",
 "First finding 8 (throws and NaN on odd input): fixed for the verdict's cases and the repairer's 101.",
 "The merge: the five files are byte-identical on the repair's tip 0e1b6a8, the merge dea7143 and the trunk 3756b6c. owncheck is CLEAN: only the five allowed files, no .pyc.",
 "All six repair commits read in full. They and the merge carry a signature header and both attribution lines; this container has no signers file, so I could not verify the signatures themselves.",
 "The repair removed or weakened no check.",
 "Every WP-10 export and its parameters are still there; the per-frame code makes no typed arrays.",
 "Nothing reaches further into a sitter's or lier's room than WP-10's shapes did.",
 "31 shader programs (limit 32), and no shader error in the suite or in any of my renders.",
 "Content gate, read by eye: the 14 final sheets, my close-ups, and the project's own sheets of all 14 devices and the belts, their day close-ups side by side with WP-10's library. Apart from findings 1 to 3: nothing sexual or reproductive, no gore, no human skull or face in the machinery, captives clothed and in neutral poses. The transit car is opaque and ribbed, as the Dec 19 ruling asks.",
]

tests = [
 dict(name="tests/test_hollow_biomech.py (light, run twice)", result="PASS, 41 checks"),
 dict(name="tests/test_hollow_shaders.py (browser)", result="PASS, 14 checks, 31 programs"),
 dict(name="tests/test_hollow_devices.py", result="PASS, 57 checks"),
 dict(name="tests/test_hollow_people.py --no-browser", result="PASS, 120 checks"),
 dict(name="tests/test_hollow_words.py", result="PASS, 19 checks"),
 dict(name="tests/test_hud.py --no-browser", result="PASS, 29 checks"),
 dict(name="tests/test_hollow_ufo_client.py", result="PASS, 51 checks"),
 dict(name="tests/test_hollow_standins.py", result="PASS, 69 checks"),
 dict(name="tests/test_hollow_panel_client.py", result="PASS, 122 checks"),
 dict(name="tests/test_hollow_factory_client.py", result="Fails on and off, not this package's: only 'frame() at most 0.05 ms a device', and other devices each time. On the trunk 4 of 5 runs failed; with WP-10's three library files put back, 3 of 4 failed. The machine was at load 25 to 38 on 4 cores in the later runs, and no per-frame function the devices import from the library changed."),
 dict(name="First verifier's budget probe, repairer's shape and junk-input probes, on the trunk", result="PASS: no named part over WP-10 at q 1 or 0.45; 48 of 48 shapes exact; 101 of 101 junk inputs finite"),
 dict(name="My random option sweep against WP-10's shapes", result="PASS, 1500 of 1500 exact"),
 dict(name="My cost sweep over q 0.30 to 1.00", result="FAIL, up to 10 % over WP-10 in between, 25 to 33 % for cages without a spine (finding 6)"),
 dict(name="My junk values in every option of every new or changed generator", result="FAIL, 530 of 6072 cases (finding 7)"),
 dict(name="My outline check of longBone's head", result="FAIL, 0 of 960 outlines show the promised two knobs (finding 3)"),
 dict(name="Breaking the code on purpose: light suite 22 changes, browser suite 6", result="Light suite caught 9, missed 13 (one of them has no effect); browser suite caught 2, missed 4 (finding 5)"),
]

notes = (
 "Bottom line: findings 1, 2, 3, 4, 5 and 8 of the first verdict are fixed at the root, 7 mostly, and 6 except for its chitin part. It is a FAIL because that part is still there and because the content gate has three risks: one the repair created (the seat pads) and two it left (wet flesh, longBone's smooth head). No finding is a crash or wrong behaviour in the game. "
 "Who fixes what: PADS (fp/pads) has finding 1; findings 2 to 7 are inside this package's five files (2, 3 and 4 come with a tried scratch patch); 8 is the coordinator's choice. "
 "The look, honestly: the hall of the forms now reads as a ribbed bone-and-chitin cathedral, clearly better than WP-10 and the first-verified version. It is close to Giger in the bone, chitin and conduits, and not there yet in the flesh, the cartilage and how far the parts grow into one another. "
 "For whoever drives uSheen: the stepper limits each frame's step, but a governor that changes its mind every five frames would swing the sheen by a quarter at about 6 Hz, above the 2 Hz pulse rule; it needs hysteresis. "
 "Not checked: frame times on a real GPU (only a software renderer here), and a live hive in a running world (I looked at the galleries and the project's device sheets). "
 "The scratch patches are applied nowhere; I changed, committed and pushed nothing, and removed my worktree. "
 f"Details: {R}/postverdict.md; running notes, probes and pictures: {O}/."
)

verdict = dict(verdict="FAIL", findings=findings, checked_ok=checked_ok, tests=tests, notes=notes)

def w(path, text):
    with open(path + ".tmp", "w") as f: f.write(text)
    os.replace(path + ".tmp", path)

w(R + "/postverdict.json", json.dumps(verdict, indent=1, ensure_ascii=False) + "\n")

short = ["The seat pads: folds into a dark centre", "Wet flesh, worst on the belts' gullet", "longBone's head: a smooth dome, not a pair of knobs",
         "Hard steps and black notches in chitin highlights", "The repair's guards are too loose", "'No heavier at any quality' is not true",
         "'Never throws or makes NaN' is not true", "What still reads cheap"]
md = []
md.append(f"""# WP-10b art pass on the part library - post-merge re-verification: FAIL (0 bug, 3 boundary, 5 minor)

Re-verifier: not the builder, the first verifier or the repairer. Trunk `factory` at `3756b6c`, which holds the merge
`dea7143`. Everything ran through `hrun wp10b-rv` from a fresh detached worktree, removed at the end; suite logs are in
`runs/wp10b-rv/logs/`. Unless a path is complete, `pics/`, `probes/` and `patches/` are under
`{O}/`.

Three versions are compared throughout: **WP-10** (`8214747`, before the art pass), **first verified** (`13c5d8d`) and the
**trunk** (the repaired one). `q` is the library's quality: 1 near, 0.45 far.

**Bottom line.** Findings 1, 2, 3, 4, 5 and 8 of the first verdict are fixed at the root, 7 mostly, and 6 except for its
chitin part, which the repairer declined for a reason that does not hold. The repair brought one new problem: every seat
pad now has dark folds meeting in its middle. Two more content-gate risks were there before it: flesh that looks wet, and a
long bone whose head is a plain dome. Nothing here is a crash or wrong behaviour in the game.

## 1. The first verdict's findings, one by one

| # | first finding | proofs run again on the trunk | attacked from another side | now |
|---|---|---|---|---|
| 1 | bug: WP-10's shapes not reachable | repairer's probe: 48 of 48 exact | 1500 random option sets, sizes and qualities: 1500 exact in every attribute and index | **fixed** |
| 2 | bug: the default cage breaks budgets | verifier's budget probe: no named part over WP-10 at q 1 or 0.45 (Choir Lung's cage 11,160 / 2,820 triangles, WP-10 18,780 / 4,848) | every q from 0.30 to 1.00: up to 10 % over in between, more for a cage without its spine; the later kinds' real calls are not over | **fixed**; the wording is not true (finding 6) |
| 3 | look: camouflage blotches | floor rendered again on all three versions: clean | the level is one per surface in the shader; the layer is found by name on every branch looked at | **fixed** |
| 4 | minor: `uSheen` / `uTone` can flash | the steppers move at most 0.05 a frame | 8 materials, hall and day: one frame moves a pixel by at most 7.6 of 255, mean brightness by at most 5.6 %; junk and NaN recover | **fixed**; its guards are loose (finding 5) |
| 5 | look: bone like chrome | rendered again: matte ivory | brightest 0.1 % of pixels over the median: 3.5 (first verified 6.9, WP-10 4.9) | **fixed** |
| 6 | look: aliasing, four parts | bone's checker, sinew's crosshatch, the floor's dashes: gone | camera shifted by less than a pixel: bone 0.67 % of pixels flicker (1.78 % first verified), sinew 1.64 % (5.39 %), chitin 1.43 % (2.05 %) | three parts **fixed**; the chitin's steps **not** (finding 4) |
| 7 | look: cheap forms | all 14 final sheets and 12 close-ups rendered and read | the project's own sheets of the 14 devices, on both libraries | **mostly**; the rest is finding 8 |
| 8 | minor: odd input throws | repairer's fuzz: 101 of 101 finite | 12 junk values in every option: 530 of 6072 fail (WP-10's own generators 519 of 1320) | **fixed** as reported; the wording is not true (finding 7) |

## 2. What is wrong now
""")
for i, (f, s) in enumerate(zip(findings, short), 1):
    md.append(f"### {i}. {s} ({f['kind']})\n\n{f['problem']}\n\n**Evidence.** {f['evidence']}\n\n**Fix.** {f['fix']}\n")
md.append("""## 3. The content gate

I read every picture by eye: the 14 final sheets, my close-ups, and the project's own sheets of all 14 devices and the
belts, their day close-ups side by side with WP-10's library. Findings 1 to 3 are what I would not let pass. Apart from them: nothing
sexual or reproductive, no gore, no human skull or face in the machinery, captives clothed and in neutral poses, no new
person in a sac or pod. The words in the five files are clean ("lip" is a rim, "blood" the Lumen Gland's fluid).

Dec 19 rulings: the transit car is opaque and ribbed, as asked. The library has no growth bud of its own (WP-25 draws
them). Its cartilage is pearly where the ruling wants the trachea ribbed and matte (finding 8, item 2).

Older forms outside this package that their owners should look at: the belts' gullet (finding 2), the Hush Cradle's pink
mattress by day (redone on fp/pads at d40d627), and the resin cocoon with only her face showing (being redrawn on fp/v1img).

## 4. Is it Giger-grade?

The hall of the forms (`pics/trunk/hall_t3_1.png`) reads as a ribbed bone-and-chitin cathedral, clearly better than WP-10's
hall and the first-verified one. Bone, chitin and the collared conduits are close. The flesh, the cartilage and how far the
parts grow into one another are not there yet: finding 8 lists what still reads cheap.

## 5. Checked and clean
""")
md += [f"* {c}" for c in checked_ok]
md.append("\n## 6. Tests\n\n| what | result |\n|---|---|")
md += [f"| {t['name']} | {t['result']} |" for t in tests]
md.append(f"""
## 7. Limits and cautions

* Not checked: frame times on a real GPU (only a software renderer here), and a live hive in a running world.
* The three scratch patches in `patches/` were tried in copies of the library only. They are applied nowhere, and each needs
  proper work: the smoothed height's cost is unmeasured, and the long bone's groove folds a few triangles.
* Whoever drives `uSheen`: the stepper limits each frame's step, but a governor that changes its mind every five frames
  would swing the sheen by a quarter at about 6 Hz, above the 2 Hz pulse rule. It needs hysteresis.
* PADS edits `bmat.js` near the line finding 4 touches, and owns `seatGeo`'s pads: keep a WP-10b fix away from both.
* I changed, committed and pushed nothing. Running notes: `{O}/notes.md`.
""")
w(R + "/postverdict.md", "\n".join(md))
d = json.load(open(R + "/postverdict.json"))
assert list(d) == ["verdict", "findings", "checked_ok", "tests", "notes"] and all(set(f) == {"kind", "problem", "evidence", "fix"} and f["kind"] in ("bug", "boundary", "minor") for f in d["findings"]) and all(set(t) == {"name", "result"} for t in d["tests"])
print("ok", len(d["findings"]), "findings,", len(d["checked_ok"]), "ok,", len(d["tests"]), "tests; md", os.path.getsize(R + "/postverdict.md"), "bytes; json", os.path.getsize(R + "/postverdict.json"))
