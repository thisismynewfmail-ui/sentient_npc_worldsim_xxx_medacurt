"""Writes runs/wp19/postverdict.json and postverdict.md (one source for both; PENDING marks a result not in yet)."""
import json, sys
S = "/tmp/claude-0/s/700943689241/scratchpad/factory"
R = json.load(open(S + "/runs/wp19-rv/results.json"))            # the outcomes of the last runs
g = lambda k: R.get(k, "PENDING")

F = [
 {"kind": "boundary",
  "problem": "The Memory Loom's ten threads go into her head (web/js/hollow/tether.js:477-504). This package's own comment above them (7cf6804) says \"never into it\", and its report says \"nothing pierces her\". Audit D4 (MUST) and errata D-6 want filaments resting on the hair.",
  "evidence": "The threads hang from a fixed ring 1.62 m up; a head taller than that stands through it, and WP-18's manager now draws the ring somewhere else (haloOf). Real models in the real hub (probes/int/h12_filaments.mjs, log 105000_32291), settled, points inside her head of 80: 0 at 1.50 m, 1 at 1.60, 3 at 1.67, 33 at 1.72 (2.0 cm deep), 69 at 1.80 (5.6 cm), 69 at 1.85 (7.4 cm), 70 at 1.92 (11.7 cm). The hung ends are 0.28-0.40 m off the drawn ring. out/wp19-rv/real/loom_heads.png: threads over the hair at 1.50 m, stumps in her crown at 1.67 m, none to be seen at 1.80 and 1.92 m because they are inside. The first verifier checked the new name, not the place. WP-18's re-verdict has the same as its finding 1; this is an independent measurement.",
  "fix": "runs/wp18/rv/fix/1_boundary_filaments.patch (hang them from haloOf's ring, end them just over the hair; brings a check for test_hollow_ufo_client.py), together with 3_loom_entering.patch. Tried in my own probe (log 105114_11004): 0 of 80 points at every height, the nearest 1.3-2.0 cm outside, the hung ends on the ring."},
 {"kind": "bug",
  "problem": "First finding 5 is not fixed in the merged game: the wheel's stand-ins of slots 0 and 2 change places again. The repair corrected the table in standins.js, but the crowd asks WP-18's definition first, and KIND.dynamo.seats (web/js/hollow/devices.js:1138) still has the mirrored seats. No tile carries g on the trunk (sentient/hollow/devices.py:354, TILE_V2 = False), so nothing corrects it.",
  "evidence": "Real hub, manager and crowd on the server's own devices (h4_seats, log 091623_1617; h11_wheel, log 104917_22836): 28 of 42 dynamo stand-ins in 14 hives are 1.90 m from their place; of the other nine kinds 0 of 696. With one walker live, another woman's stand-in stands 0.10 m from her and the third place is empty; a woman who changes between live and stand-in jumps 1.9 m. Seen in Chromium: out/wp19-rv/real/dynamo.png. The first verdict had asked to tell WP-18. The suite cannot see it: section K asks standinSpec(kind, null) (tests/test_hollow_standins.py:766), never the definition the game uses.",
  "fix": "runs/wp18/rv/fix/2_wheel_seats.patch: seats [[1, -3, 0, 0], [0, -3, 0, 0], [-1, -3, 0, 0]]. Tried (log 103023_13658): 0 of 738 seats off in all ten kinds, walkers 1.00 m apart. Section K should ask hub.kindDef(kind) as well (the test of finding 8 does). Later the coordinator's TILE_V2 hand-off (runs/wp13/handoff_chunk_hdev_tile.patch) sends g and settles it from the server's side too."},
 {"kind": "bug",
  "problem": "Women vanish at the hand-over: past her crowd radius a live woman is drawn by nobody until the manager first calls the crowd for her device. (a) At a device that is not built yet, nobody draws her at all: the server sends people up to 72 m, the manager builds from 64 m. (b) When a far device is shown again (deck, F6 cutaway, coming back), for 2 frames. (c) When the camera jumps from near to far, for 1-2 frames. CLIENT 4.4 wants exactly one figure in every frame, and the repair's own comment says \"never a frame without her\".",
  "evidence": "h3_trans (log 090819_22320; 73 women, v1 large, 72 m snapshots): walking in at 5 m/s, 63 women are drawn by nobody for up to 106 frames (1.8 s); whoever stops at 68 m does not see them at all; decks hidden and shown at 14-65 m, F6 at 45 m, jumps to 50 m: 2 frames each time. Cause: drawsAt() (standins.js:799) is true for every device the manager has not hidden, so entities.js:700-703 hides her model before the crowd has a figure of her, and far devices call the crowd only every third frame (devices.js:2886). f55d0d9 covered hide() alone. Section M cannot see it: its far device is called on every frame, and none is ever left uncalled. WP-25's deck hiding (factory-next) makes (b) common.",
  "fix": "runs/wp19-rv/fix/2_drawn_by_nobody.patch: drawsAt() is true only for a device the manager drives now (a set filled by device() and emptied by hide()); flush() draws a woman handed over since her device's last call in that same frame, or gives her back to her model when no figure is free. Tried: no violation in any of h3's 26 scenarios (log 105255_32169) nor in h1's fly-through (log 103636_9232)."},
 {"kind": "bug",
  "problem": "The crowd is never told about a broken or growing device: devices.js:2886 returns before the stand-ins are called. Whoever was drawn there when it broke stays drawn, and a woman still in it can vanish or be drawn twice. The repair passed this on (STATUS.md: \"CHECK AT WP-18's MERGE\"); nobody did it.",
  "evidence": "h2_broken (log 090544_11241): everyone let go and broken: 1 in one push: the figure is still there after all 900 frames watched, and a live woman led away is drawn twice. A woman still in a broken or dormant device: nobody draws her when the camera goes from 10 to 40 m, two figures when it comes from 40 to 10 m. Not reachable on factory today (economy.py:3671 refuses to break an occupied device, a broken anchor block takes the device away, growth.py is still a stub), but on factory-next: WP-16's growth._break lets everyone go and breaks the device in one call. The same as WP-18's re-verdict, finding 4.",
  "fix": "runs/wp18/rv/fix/4_broken_standins.patch: call the crowd before the return. " + g("h2_fix")},
 {"kind": "minor",
  "problem": "`shut: true` holds only for the crowd's figure. poses.js:230 promises that her face is never held open, as the Echo's, but holdPose closes the face in its echo case alone (poses.js:423).",
  "evidence": "a2_faces (log 091941_18887): a registered pose with shut: true is open-mouthed on her own model in 5,712 of 32,640 cases of expression, mode, lids and struggle; the Echo in 0. On factory no pose registers `shut` yet. The first that does, the Lung (wip/d1-lung, pose_lung.js), had to bring its own list of closed-mouth faces to get round this; only mode hum still gets through it (102 of 4,416 cases), and the Lung's mind has no such mode. So nothing is wrong on screen today, but every device has to know about it.",
  "fix": "Already done on factory-next (198c908, merged there at 12:09 UTC today): it only has to reach factory. " + g("next_shut") + " For factory alone runs/wp19-rv/fix/4_shut_on_her_model.patch does the same; tried: 5,712 -> 0 and, on the Lung, 102 -> 0, every other case unchanged."},
 {"kind": "minor",
  "problem": "The hair flickers through every crowd figure's forehead: the front of the hair cap and the front of the head lie in one plane (web/js/hollow/standins.js:228-229, both at z -4 px). It comes from CLIENT 4.2's table, box 1.",
  "evidence": "a3_coplanar (log 094428_25641): 360 of 360 figures, 42 % of the face; a6_rays: 7,918 undecided pixels at 7.6 m. In out/wp19-rv/real (kicks_crowd.png, curl.png, heads.png) the forehead is hair, skin or a torn mix from one frame to the next, at 7.6, 15 and 30 m.",
  "fix": "runs/wp19-rv/fix/5_figure_boxes.patch: box 1's centre z 0.3 -> 0, so its front is at -4.3 px; the same in the design's table. Tried: 7,918 -> 8 pixels."},
 {"kind": "minor",
  "problem": "The crowd's shoes hang below the ground she stands on: boxes 14 and 15 run from 1.2 px under the ankle up to the ankle (web/js/hollow/standins.js:238; CLIENT 4.2, rows 14 and 15), but the ankle is her sole.",
  "evidence": "h7_feet (log 095001_7152, real devices, women of 1.50-1.92 m): the shoes' lowest corner is 6.1-8.5 cm under her place and at most 2.5 cm of a corner is over it, so they are buried in the anchor's plate and a figure with bare shins looks barefoot (curl.png).",
  "fix": "The same patch: centre y 0.5, height 1.4, width shinW + 0.3; the same in the design's table. Tried: the lowest corner 1.6-2.6 cm under her place, as a shoe pressed into the plate."},
 {"kind": "minor",
  "problem": "No suite runs WP-18's manager and WP-19's crowd together. test_hollow_standins.py brings a manager of its own, test_hollow_factory_client.py runs the manager without a crowd. So findings 2, 3 and 4 passed every gate.",
  "evidence": "Both suites are green on the trunk (section 3 of postverdict.md). A test that joins the real parts is red there: " + g("cm_trunk"),
  "fix": "Take runs/wp19-rv/fix/test_hollow_crowd_manager.py into tests/ (real hub, manager, crowd and people layer on hive_gen's devices; light lane). With the patches: " + g("cm_fixed")},
 {"kind": "minor",
  "problem": "An effect that should make the held women start reaches them only when its pos lies in the device's anchor cell: kickAt (web/js/hollow/index.js:259-273) looks the device up by that exact cell. The machine itself hears the same effect up to 4 m from its middle or anchor (devices.js:2488, onFx). Neither the design (integration 3.5, CLIENT 8.2: only \"pos\") nor this package's notes say that pos has to be the anchor cell.",
  "evidence": "No server code on factory sends such an effect yet, so nothing is wrong on screen today. But three of the five waiting kinds that send one put it elsewhere: the Lung 1.0 m over its anchor (wip/d1-lung, dev_lung.py:239), the Ganglion 1.6 m over it (wip/d5-ganglion, dev_ganglion.py:299), the Carousel at her body (wip/d3-carousel, dev_carousel.py:591). There the machine shudders and no woman starts, though all three poses are written for that kick. The coil and the ignition send the anchor cell and work. " + g("place_ev"),
  "fix": "runs/wp19-rv/fix/6_kick_place.patch: kickAt finds the device by the manager's own rule (the anchor cell, else the nearest within 4 m). " + g("place_fix")},
]

OK = [
 "Merge 29d15fa is exactly git's own merge; the package's 20 commits are signed and attributed and touch only the 9 allowed files; later merges changed none of this package's checks for the worse.",
 "First finding 1 (garments): fixed. 2,940 real outfits, half of them dyed in her skin tone, and 63,000 random and default looks: every garment is drawn whole, never nearer than 96 to her skin; server and browser looks identical. Sheets read: nobody looks undressed.",
 "First finding 2 (the Echo's face): fixed. Never open-mouthed: 32,640 live cases, 630 crowd cases, and the sheets.",
 "First finding 3 as reported (sling, beam, hidden device): fixed; what is left of the same fault is finding 3.",
 "First finding 4 (a broken pose keeps nothing): fixed; NaN and junk in every field, live and crowd, leave her standing, all joints finite.",
 "First finding 6 (carried kinds): fixed; stand-ins and live women ride the slot frame (0 at 10 m, 2 cm at 30 m), and keep the last good place when it throws or gives NaN.",
 "First finding 7 (heap): fixed at the root. The crowd alone makes about 0 B a frame over 24,000 frames; with the real manager and 73 stand-ins it adds 0-4 B a frame once warm.",
 "First finding 8 (test gaps): closed; 22 of the repairer's 23 mutations are caught, the one missed is the one he declared. No test was weakened. The gaps left are finding 8.",
 "First finding 9 (ropes): fixed; with real models no rope is ever drawn to a hidden model, none is missing on a drawn one.",
 "First finding 10 (crown): fixed. " + g("f10"),
 "First finding 11 (dock kick): fixed. " + g("f11"),
 "First finding 12 (speech bubble): fixed; steady in 48 of 48 frames from 18 to 27.8 m.",
 "Boundaries, read on re-rendered sheets (crowd, 18 holds from 3 sides, cradle, 10 kicks x 6 holds live and crowd, 12 outfits, wheel): every woman clothed, every pose and kick neutral, nothing sexual, kicks small.",
 "Built-in poses are unchanged by the repair: 1,247,400 numbers compared, 0 differ.",
 "Life cycle: chunks gone and back, half of the occupants replaced by pushes, dispose and next world: nobody lost, nobody twice, no figure left over, no error.",
]

T = [
 {"name": "test_hollow_standins.py (trunk)", "result": "rc 0"},
 {"name": "test_hollow_people.py, --no-browser and full with Chromium (trunk)", "result": "rc 0, rc 0; 0 failures"},
 {"name": "test_hollow_ufo_client.py, test_hollow_devices.py, test_hollow_factory_client.py (trunk)", "result": "rc 0 each"},
 {"name": "test_motion_client.py, test_placement.py, test_client_state.py, test_hollow_biomech.py, test_hollow_words.py (trunk)", "result": "rc 0 each"},
 {"name": "First verifier's probes (findings 1, 2, 3, 4, 5)", "result": "1, 2, 3, 4 fixed; 5 right in the v1 table only (36 seats)"},
 {"name": "Repairer's 23 mutations", "result": "22 caught, 1 missed (declared)"},
 {"name": "h1, h3: hand-over with the real manager, 26 scenarios", "result": "trunk: women drawn by nobody in all 26; with patch 2: none"},
 {"name": "h4, h11: seats and wheel, 14 hives", "result": "trunk: 28 of 42 wheel places off by 1.90 m, other kinds 0 of 696; with the seat patch 0 of 738"},
 {"name": "h2: broken, dormant, growing devices", "result": g("h2_result")},
 {"name": "h12: Memory Loom threads, 7 heights", "result": "trunk: up to 70 of 80 points in her head, 11.7 cm deep; with WP-18's patches 1 and 3: none"},
 {"name": "h5 hand-over jumps, h8 ropes, carried places and bubble, h10 life cycle, h13 crown and dock", "result": g("h13_result")},
 {"name": "h9: heap of the whole hub, 71 devices, 73 stand-ins", "result": "crowd 0-4 B a frame once warm; the whole frame about 1 kB (not this package's, see notes)"},
 {"name": "a1 looks, a2 faces, a3/a6 shared planes, a4 NaN, h7 feet", "result": "looks, NaN and the Echo right; findings 5, 6 and 7"},
 {"name": "Chromium sheets: crowd, holds, cradle, kinds, outfits, wheel, kicks, heads, loom", "result": "rendered with a clean console and read"},
 {"name": "NEW test_hollow_crowd_manager.py", "result": g("cm_result")},
 {"name": "Suites on scratch copies with the patches", "result": g("fixed_suites")},
]

N = ("Checked on factory 3756b6c, still its tip at the end. " + g("fn_note") + " My four patches and WP-18's 1-4 apply together. "
     "For the coordinator, not findings: (1) Until TILE_V2 is on, every stand-in wears the same default look. (2) The heap of the whole Hollow frame is about 1 kB, over CLIENT 0.4's 256 B, "
     "made by the berth's and the cradle's frame (devices.js:279, 1008) and by ufo.js:735 (_stopHums, every frame with no ship). (3) A berth stand-in is 4.4-4.8 cm off for women of 1.50 and 1.92 m; I-6 judges 1.70 m only. "
     "(4) The crowd holds 256 figures: enough today (74 places a hive), not for the 303-331 places of a large hive with every planned kind; then whoever comes last is not drawn (first come, first served). "
     "(5) A garment too near her skin colour is recoloured only in the crowd, so 15-45 % of outfits change one colour at the hand-over, and the crowd is lit green like the devices: both are as designed. "
     "(6) WP-27's shot of a cradle place drawn by nobody fits finding 3. (7) index.js still sends a unit's hand to the device's middle; WP-26 owns that. "
     "Limits: Node and headless Chromium on a loaded machine; nobody has looked at it in the running game.")

V = {"verdict": "FAIL", "findings": F, "checked_ok": OK, "tests": T, "notes": N}
txt = json.dumps(V, ensure_ascii=False, indent=1)
open(S + "/runs/wp19/postverdict.json", "w", encoding="utf-8").write(txt + "\n")
print("json", len(txt), "chars; findings", len(F), "ok", len(OK), "tests", len(T), "notes", len(N), "| PENDING left:", txt.count("PENDING"))

MD = """# WP-19 People v2 (looks, stand-ins, crowd, poses, carried holds, kicks) - post-merge re-verification: FAIL (1 boundary, 3 bug, 5 minor)

Independent re-verifier: I did not build, verify or repair this package. Checked in a worktree of my own at `factory` `3756b6c`
(still its tip at the end), 23 December 2026. Nothing in the repository was changed. Probes, logs and patches:
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/`. Pictures:
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp19-rv/`. Paths that begin with `runs/` or `out/` are relative to
`/tmp/claude-0/s/700943689241/scratchpad/factory/`, pictures (`real/...`) to the picture folder.

**Bottom line.** Eleven of the twelve first findings are fixed. Finding 5, the wheel, is not: the repair corrected this package's
table, but the merged game reads WP-18's, which has the same mistake. Beyond that, the memory loom's threads go into a woman's
head from about 1.60 m of height up (a content boundary), and the crowd and the new device manager do not fit together in two
places: women vanish at some hand-overs, and broken devices keep drawing whoever was in them. No suite runs the two parts
together, so nothing showed it. Every fault has a tried fix: eight small patches and one new test.

## 1. Mechanical gates

Merge `29d15fa` is exactly git's own merge. The 20 package commits are signed and attributed and touch only the nine allowed
files. After the merge the package's files changed in two places only (two sections of `test_hollow_standins.py`, and `deviceAt` in
`index.js`); neither weakens a check. I read all twelve repair commits in full.

## 2. The first verdict's findings, one by one

| # | first finding | re-run on the trunk | attacked from another side | verdict |
|---|---|---|---|---|
| 1 | BOUNDARY: skin-toned garments left limbs looking bare | first probe clean | 2,940 real outfits, half dyed in her skin tone, and 63,000 random looks: 0 faults; 12 outfits rendered live and as crowd | fixed |
| 2 | BOUNDARY: Echo stand-ins with an open mouth | first probe clean | 32,640 live and 630 crowd cases: 0. A pose with `shut: true` is not kept shut on the live model: new finding 5 | fixed |
| 3 | BUG: slung or beamed women vanish past 32 m | first probe clean | devices not built yet, far devices shown again, camera jumps: new finding 3 | fixed as reported |
| 4 | BUG: a broken pose leaves her bent | first probe clean | NaN, text and junk in every field, live and crowd: she stands | fixed |
| 5 | BUG: the wheel's stand-ins mirrored | right in the package's own table (36 seats) | the merged game on 14 hives: 28 of 42 off by 1.90 m: new finding 2 | **not fixed** |
| 6 | MINOR: stand-ins do not ride carried devices | mutation caught | real manager, 10 to 52 m, a slot frame that throws or gives NaN | fixed |
| 7 | MINOR: heap of the crowd | about 0 B a frame | 24,000 frames; the whole hub with 73 stand-ins: the crowd adds 0-4 B | fixed |
| 8 | MINOR: test gaps | 22 of 23 mutations caught, 1 declared | read for what they still cannot see: new finding 8 | fixed |
| 9 | MINOR: ropes to hidden models | mutation caught | real models, quick and slow trips past the radius | fixed |
| 10 | MINOR: crowd women always crowned | mutation caught | all ten kinds: on, off, on again, off while near | fixed |
| 11 | MINOR: no dock kick | mutations caught | reroute, sent twice, two trips, junk lengths, passenger gone | fixed |
| 12 | MINOR: flickering speech bubble | mutation caught | 48 of 48 frames from 18 to 27.8 m | fixed |

## 3. The coordinator's focus

1. **Boundaries on people.** I rendered the crowd and holds sheets again with the repairer's tools and read them, with sheets of my
   own: live beside crowd for nine kinds, twelve outfits, ten kicks in six holds. Every woman is clothed and every garment whole;
   poses and kicks are neutral; the Echo's mouth is shut; nothing is sexual. One boundary is broken, and it is not on these sheets:
   the loom's threads (finding 1).
2. **The hand-over with WP-18's manager.** Between model and crowd nobody moves (0 m, ten kinds, three heights) and nobody is drawn
   twice. But women vanish at some hand-overs (finding 3), and at the dynamo a stand-in stands inside the live woman, while a woman
   who changes from one to the other jumps 1.9 m (finding 2). With `g` in the tiles, as WP-20 prepared it, the wheel is right.
3. **Heap and boxing.** Fixed at the root: the crowd makes nothing per frame once it is warm.

## 4. New findings

1. **BOUNDARY - the memory loom's threads go into her head** (`web/js/hollow/tether.js:477-504`; audit D4, errata D-6). They hang
   from a fixed ring 1.62 m up, and a taller head stands through it. Settled, of 80 points along the ten threads:

   | her height (m) | 1.50 | 1.60 | 1.67 | 1.72 | 1.80 | 1.85 | 1.92 |
   |---|---|---|---|---|---|---|---|
   | points inside her head | 0 | 1 | 3 | 33 | 69 | 69 | 70 |
   | deepest (cm) | 0 | 0.3 | 1.2 | 2.0 | 5.6 | 7.4 | 11.7 |

   The package's comment and report say that they rest on her hair, and the first verifier believed it. WP-18's re-verdict has the
   same finding. Its patches 1 and 3 cure it: in my probe, 0 points at every height. Picture: `real/loom_heads.png`.
2. **BUG - the wheel's stand-ins are mirrored again** (`web/js/hollow/devices.js:1138`). Slots 0 and 2 change places, 1.90 m each.
   With one walker live, another woman's figure stands 0.10 m from her and the third place is empty. Picture: `real/dynamo.png`.
   WP-18's patch 2 cures it: 0 of 738 seats off.
3. **BUG - women vanish at the hand-over** (`standins.js:799`, with `devices.js:2886`). Her model is hidden for the crowd before the
   crowd can draw her: at a device not built yet (64 to 72 m, for as long as one stands there), for two frames when a far device is
   shown again, for one or two when the camera jumps. My patch 2 cures all 26 scenarios.
4. **BUG - broken and growing devices are never told to the crowd** (`devices.js:2886`). A figure stays in an emptied broken device; a
   woman still in it vanishes or is drawn twice. Harmless on `factory`, real on `factory-next` with WP-16's `growth._break`. It was
   handed on as "check at WP-18's merge" and not done. WP-18's patch 4 cures it.
5. **MINOR - `shut: true` is not kept on her own model** (`poses.js:423`, against its promise at line 230). Nothing on
   `factory` uses it yet; the Lung's author had to get round it by hand. Fixed on `factory-next` since 12:09 UTC (`198c908`), so it
   only has to reach `factory`; my patch 4 does the same there.
6. **MINOR - hair flickers through every crowd forehead** (`standins.js:228-229`, from CLIENT 4.2's table): two faces in one plane. My
   patch 5, and the design's table.
7. **MINOR - the crowd's shoes are under the ground** (`standins.js:238`, from the same table), 6 to 8.5 cm deep, so bare shins look
   like bare feet. The same patch, and the design's table.
8. **MINOR - no suite joins the real manager and the real crowd.** The new test does, and is red on the trunk for findings 2 to 7
   and 9.
9. **MINOR - some effects will shake the machine but not the women in it** (`index.js:259-273`). The women's start is looked up by the
   exact anchor cell, the machine's own shudder within 4 m. Nothing on `factory` sends such an effect yet; the Lung, the Ganglion and
   the Carousel, on their branches, send it from another place, so nobody would start there. My patch 6.

The evidence and the fix of each in full: `runs/wp19/postverdict.json`.

## 5. Suites and probes

| what | result |
|---|---|
""" + "".join("| %s | %s |\n" % (t["name"], t["result"]) for t in T) + """
## 6. The fixes, all tried on scratch copies

| file | cures |
|---|---|
| `runs/wp18/rv/fix/1_boundary_filaments.patch`, `3_loom_entering.patch` | 1 |
| `runs/wp18/rv/fix/2_wheel_seats.patch` | 2 |
| `runs/wp19-rv/fix/2_drawn_by_nobody.patch` | 3 |
| `runs/wp18/rv/fix/4_broken_standins.patch` | 4 |
| `runs/wp19-rv/fix/4_shut_on_her_model.patch` (not needed on `factory-next`) | 5 |
| `runs/wp19-rv/fix/5_figure_boxes.patch` | 6, 7 |
| `runs/wp19-rv/fix/6_kick_place.patch` | 9 |
| `runs/wp19-rv/fix/test_hollow_crowd_manager.py` | 8 |

They touch different lines and apply together. """ + g("fn_md") + """

## 7. Notes for the coordinator

* Until `TILE_V2` is on, every stand-in wears the same default look: no tile brings the looks (`runs/wp13/handoff_chunk_hdev_tile.patch`).
* The whole Hollow frame makes about 1 kB of heap, against CLIENT 0.4's 256 B. The crowd has no part in it: it is the berth's and the
  cradle's `frame` (`devices.js:279`, `1008`) and `_stopHums` (`ufo.js:735`), which runs every frame even with no ship.
* A berth stand-in is 4.4-4.8 cm off for women of 1.50 and 1.92 m; I-6 judges 1.70 m only, so this is within the contract.
* The crowd holds 256 figures. That is enough today (at most 74 places a hive), not for a large hive with every planned kind
  (303-331): it is first come, first served, so whoever comes last is not drawn. With patch 2 a live woman keeps her own model instead.
* A garment too near her skin colour is recoloured in the crowd only, so 15 to 45 % of outfits change one colour at the hand-over, and
  the crowd is lit green like the devices. Both are as designed.
* WP-27's shot of a cradle place "drawn neither live nor by the crowd" fits finding 3.
* `index.js` still sends a unit's hand to the middle of the device; the decision of 19 December gives that to WP-26.
* Limits: Node and headless Chromium on a machine at load 40 to 50. Nobody has looked at this in the running game.
"""
open(S + "/runs/wp19/postverdict.md", "w", encoding="utf-8").write(MD)
print("md", len(MD), "chars,", MD.count("\n"), "lines | PENDING left:", MD.count("PENDING"))
