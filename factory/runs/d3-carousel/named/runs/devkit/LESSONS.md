# Lessons for the 33 device builders and their verifiers (the coordinator's running list; newest last; binding where it says so)

1. (09:20) **The per-kind runner's interface is out**: F/runs/wp31r/interface.md - what `tests/kinds/<key>.py` is written against (the signatures are fixed). Write your scenarios to it now; no need to wait for the runner.
2. (09:20) **The halls get their own architecture and light** (new package `halls`, F/runs/halls/brief.md): vaults, ribs, portals and a mood of coloured light per hall. Your device stands in it: do not build walls, arches or
   lamps for the room; make the machine. Your model's own light must read in dim coloured light of any hue (keep contrast in the silhouette, not only in the hue).

## Build farm: what the first builder left you (09:43 UTC)
Every device package was begun on the main machine for about 45 minutes before it moved to a helper machine. What that first builder found out (notes, shared-code faults in needs.md, a design, drafts) lies in
`runs/<your id>/from_main/` on your machine (refreshed by the machine's loop; the last state arrives at about 10:00 UTC). Read it before you finish your design.md and again before your first commit: it is a colleague's work
to use, correct and go beyond, not a rule. Faults in shared code it lists are already with the coordinator.

## Framework facts every kind trips over (collected 09:50 UTC from the first builders' reading of f43b66c; read in the code by one or more of them, few proven by a run: check what you rely on)
Server
1. **`st`** (CORRECTED 10:30): `st0` returns exactly the row's `st` keys. `st["on"]` is the hive's SWITCH, never "somebody works here", and it is NOT on the tile of a new machine until its first stop: the browser tests `st.on !== false` (never `st.on ? ... : 0`, which
   leaves a new machine standing still), a rule asks `["dev.proc.stopped","is",True]`. A kind WITHOUT a `Controls` table has its care verbs' raised `st` values put back by `Devices._act_kept`; for your kinds (with a table) the monitor watches `procedure`, `exposure`, the
   dials, the session clock and her body instead. `ECO.resume` sets `st["on"] = True` even where the row has none (being fixed).
2. **Making and eating** (CORRECTED 10:30; the old text was WRONG and a kind that followed it makes nothing): the settle books only the LINES (torque, sap, pneuma, flow, heat ...), WATER and everything in `eats`. **STOCKS (salt, haem, gel, serum, resin, bloom ...), trays
   and KNOWLEDGE (anatomy, reflex, reckon, hands, lexicon ...) are put by your own `work()`**: `ECO.made(H, hive, dev, res, h, occ)` gives the amount, then `logistics.put` / `ECO.put` / `ECO.learn` book it (proof: runs/devkit/scratch/server/who_makes.py; recipe:
   `01_server.md`). Never put a line or water yourself: that counts twice. An own formula goes into `eco_units(hive, dev, res, occ_list)`; it REPLACES workers(), so it must itself return 0 for not running, failing, eased, resting (a stopped machine whose formula forgets
   it goes on making); it gets no `now`; an exception there is swallowed and reads as "makes nothing" (being changed to a loud one). Study values do not decay in the settle yet (being added: `kits`).
3. **Gates**: `body.*` / `mind.*` clauses are False for a woman out of the world, whatever the operator: an entry rule with only those never staffs your kind in a hive nobody is near. Being fixed in alloc.py (WP-30's finding N2: such clauses are
   waived out of the world); write the rule as designed. The Cantor's exit rules see no `proc`: say it with `cantor.note(hive, nid, key, n)` instead, once per full event, never a fraction for the "at once" keys.
4. **Same life near and far (U8)**: one 1200 s step = 1200 one-second steps within 0.01 on med, st, proc numbers and trays: closed forms, no "per call" counts; whole items (a bobbin, a reel) are events. `work()` is not cut at her session's end,
   only `bg` is: stop her part at `end_t` yourself.
5. **Panel**: `fx="tap"` / `"phrase"` verbs never reach `do_<verb>`: read `ah["tap_ev"]` / `["phrase_ev"]` in your `tick`, do not pop them. `free` with a `when` needs a per-slot release Seq that ends in `free`. Slot map, vitals, log and find
   tabs are the framework's: pass `slotmap={...}`, never build those widgets. A device verb's predicate has no focused woman (`c.nid` None): use `c.dev["occ"]`. After a timing lock opens, its input verb is shut until the hive re-keys
   (`panel.rekey`): re-key when the next round starts. An `align` lock never opens for good (CORRECTED 10:46: it is a state the player holds, not a key). `end_t` moves only through `devices.lower_end`; easing or pausing never lengthens a session.
6. **Sabotage effects**: `<line>_zero:<deck>` holds the line, it does not stop your machine; `line_zero:<line>:0` empties it once; `...@dev:0` holds until mended. The player's chosen argument is not passed on (being fixed). `ECO.mend` /
   `ECO.resume` lift holds: your own flags (`cut`, `cpl`, `gnd`) must follow. `sabotage(..., "jam")` sends no fx: send `hollow_jam` yourself; no alarm either: the panel raises it.
7. **Stops**: the framework does not enforce the row's `stops`: your tick/bg does. `Devices._floor` clears `ah["ease"]` as soon as every vital is clear: keep your own flag for your own stops.
8. **Where she sits**: the default `body_at` is the cell's floor + 0.0625, i.e. she would stand IN the block. Override it with your seat's height; `tile.g.sc`, `body_at` and the kind's `seats` must be the same numbers. The anchor's block shape
   (stool, chair ...) and `hollow_socket`s are drawn by the chunk mesher under your model: swallow them or sit on them. LAYOUT's cells win over CLIENT's sketches wherever they differ (N-5b).
9. **Social range** is measured between the places: neighbours pair with `<=` your row's range; look at the real distance in hive2/deck*.py (2.0 m benches need 2.2, facing rows 5.5).
Client
10. `parts()` is merged with position/normal/uv only: whatever a shader animates (aT, aW, aR, aK: SWAY, BREATHE, SKIN, fluid) is made once in `build()` with `mergeX`. Only program forms already in `bmat.PROGRAM_FORMS` compile.
11. `service` points turn round the ANCHOR's cell and facing, not `g.ax`; they are one table for all variants and are reached from `dev["stand"]`: give a point near the stand. Beacons and pick boxes cannot follow `g.h`; `atOf` can.
12. An `fx` reaches the nearest device with an `onFx` within 4 m; `hollow_arc` moves the women whose `hold.at` is the fx's cell: send it with an ANCHOR cell.
13. The two galleries give your kind its DEFAULT seats, not the hive's (`g` is not on their tiles): being added (`kitc`: `demo.g`, `demo.variants`). Until then look at the real layout through a private harness (runs/devkit/demo/client/run.py).
14. Nothing allocated in `frame()`; pose helpers called with computed numbers box them; glow only through `glowStep`; broken devices get no `frame()` call.
Words
15. test_hollow_lines.py and test_hollow_minds2.py (its M7) refuse: egg(s), womb, caul, breed-, fertil-, larva-, intimate, lover(s), any "strip", brand/scar/mark on captives, girl/lass/maiden, daughter/son/child/baby/mother, wet/damp/soaked/dripping/clinging/sheen, ok/yeah/gonna; lines
    <= 110 characters, >= 4 unique (plain, strong) pairs a key, only keys starting with your kind's name (or `sight.<key>`).

## Branch names (09:50 UTC)
`claude/bold-tesla-5qkxg2-wip/wp28` on GitHub is not a package of this build: it holds the owner's own, unrelated work under that name. Never read, merge or build on it. WP-28 (recovery, the floor ladder) is `wp28-b2`; the machines' loop makes
`fp/wp28` point there from now on (thanks to d4-orrery's builder for noticing). Take shared work only from `factory-next`.

## More framework facts (10:00 UTC, from the first builders' needs.md; read in the code, few proven)
16. **Your real place first.** Before you draw, print the 27+ cells round your anchor in the kind's OWN frame (-z facing, +x right): `runs/d5-consoler/scratch/alcoves.py`, `runs/d5-censer/columns.py` (on your machine under runs/<that id>/) do it in one light
    run; change the kind's name. The generator (hive2/deck*.py, spots.py) wins over every number in CLIENT and LAYOUT.
17. **Stool blocks and hollow_sockets are 0.625 m high** as drawn; `SEATS.stool.h` is 0.48: seat her at >= 0.63, the same number in `seats`, `body_at` and the pose (`kitc` settles it once).
18. `KIND.origin` = the local centroid of the seats (the model is placed by `g.ax`). With places on two facing walls read a slot's local x from `dev.g.sc`: one model fits both walls.
19. **Service points** turn about the anchor cell, not `g.ax`: off by metres for kinds whose places come from `sc` (being fixed by `kitc` to the model's frame `dev.ox/oy/oz`): write yours in the MODEL's frame.
20. Never name a mode `talk` (captive_mind reads the name): use `answer` with the same hold.m.
21. The monitor weighs a player's act over ALL occupied places: exposure from the machine's own rate, never from what a neighbour's share takes off her. Freeing one may leave nobody else worse.
22. `eats` takes plain numbers only and is drawn per head-hour: a per-event cost (a geode a fracture) is 0.0 in the row and paid by a chore's `needs` or `ECO.draw`. `chores.do` spends a chore's `needs` itself after your effect returned True: do not draw them again.
23. A new device has NO chore open at birth (the castes' suite checks it): supply trays start stocked.
24. Fluids (haem, ichor, gel) and knowledge (hands, lexicon ...) never ride in a tray: `logistics.put/collect` ignore them; give the chore its own fn. `ECO.learn` writes no statistics.
25. `align` locks never fail, but still go into the alarm's record: `found=0.0`. A care verb's lock too.
26. Exits read `ah.*` as None out of the world: decide exits by `med.*`. In `release_record` only `sm["med"]` survives what `give_back` writes.
27. A lit material's base colour is per material, not per device: "turns from grey to gold" is a second part (GROW) or the crystal material. Membranes have only the BREATHE variant.
28. The fuzz suite takes `--kinds <key>`, most others `--kind <key>`; CORRECTED 10:46: `test_hollow_panel.py` has no such option: use `runs/devkit/demo/panel/gate.py --kind <key>`.

## Decisions of the coordinator (binding)
- **State keys**: your own `kspec` row may add `st` keys the stub lacks when the drawing would otherwise lie (drover's `rest`, lavage's `o`): publish only what the browser needs, inside the budget of the live message; name each in doc_delta.md. Never rename or drop a stub's key.
- **Words follow the machine**: where a design text promises what the mechanism does not do (lavage: "the arches keep breathing warm air" on `stop`), make both true or change the text; a player must be able to trust every sentence.
- **`doing it myself`**: a gap listed as "being fixed" here (kits, kitc, wp23, wp28, wp31r) is worked round only where your kind would not run without it; mark the place `# until kits: ...`, and remove the work-round when the fix is in `factory-next`
  (runs/kits/READY.md and runs/kitc/READY.md say what has landed).

## 10:02 UTC
29. **Your own scratch folder.** Several builders share one machine and one session scratchpad: two of them overwrote each other's `tree/` (one deleted it). Everything of yours goes under `<scratchpad>/<your id>/` or `F/out/<your id>/`; never use or delete
    a folder that does not carry your id, however much it looks like yours.
30. **A lock per place (`on="slot"`) at an EMPTY place**: today `lock_state` answers "shut" there while the verb is refused, so I-GUARD goes red for every such kind (the handbook's demo too). `kits` is changing it: an empty place's lock answers "none" and is
    drawn as a dash. Keep the lock where your design has it (per place); do not move it to the device to please the gate. Until the fix lands, that one I-GUARD line is a known red: say so in your report and go on.
31. `devices.lower_end` rounds to 0.1 s, sometimes UP, and then the monitor undoes a care act (MONOTONE): `kits` floors it. Until then pass `math.floor(t * 10) / 10`.
32. A kind with many places: `Kind.vals` runs once a place for the slot map, twice a second for every open browser and on every push (CORRECTED 10:46: not five times): let costly values be worked out when they are read (d3-drover's draft: a dict subclass, `dev_drover.Vals`).
33. `Her.set/pin(hope=...)` in the runner sets her FEELING of hope; a will flag of the same name (murmur, consoler) is being made pinnable (`wp31r`).
34. A button whose argument is chosen live (a flask, a deck, a woman): there is no widget for it yet; `kits` + `kitc` add a `chips` widget (server list of `[value, label]`, the chosen value goes with the verb). Declare the verb with `ArgSpec.pick(...)`.
35. An order's `call` in the Cantor's records is the hall she is in (or "call"), not the name of a pattern: the Carillon's `pattern_of(hive, order)` gives the pattern.
36. The registry stubs of all 33 kinds land in `factory-next` at about 10:10 UTC (block ids 485-517, one row, bones module, words module, kind and pose module, test module and page each). Your loop fast-forwards `factory-next`; merge it into your branch
    (`git merge --no-ff factory-next`, signed) and write your kind INTO the stub files. A later small commit will correct test expectations of the registry suite: merge again before your acceptance run.

## 10:25 UTC (from the first kinds whose code is up: yoke, tally, thorn, censer, carillon, murmur; and from the part library's re-check)
37. **The stubs are in `factory-next`** (4bf2378): merge it now if you have not. The handbook's `02_panel.md`, `04_mind.md`, `06_look.md` are there too; `runs/wp28/interface.md` (recovery, `tended`, med drift, injuries, `tests/test_hollow_floor2.py --kind <key>`: your floor
    gate) and `runs/wp23/interface.md` (chores: what a `fn` returns, what is done for you; `tests/test_hollow_castes2.py --kind <key> --unit`) are stable: read the sections for device packages.
38. **BINDING, the look.** (a) No shaft with a free round end, ever: `longBone`, `spar`, a `lathe` rod, a lamp stalk that ends in the open gets a `boneKnot`, a claw, a hook or a `rootFlare` on it (the library's own longBone head is being given two real condyles). (b) No
    ring or tube of FLESH round an opening, nothing that squeezes or gapes: an intake is a toothed collar with an iris of chitin blades, rollers under a grate, a jaw of bone. (c) Flesh and cartilage are becoming matte and dry in the library (their gloss was a mistake):
    do not lay highlights on them and do not tune your colours to today's gloss. (d) A skull, if your design has one, is a beast's that never lived on this world (more than two sockets, a crest, a muzzle, wrong proportions, larger than a person's body): nobody may take
    it for a human one, from any side, at 30 m either.
39. `st["clue"]` belongs to the panel engine as soon as the kind has a Lock (`panel.ensure_clues` writes `{lock id: pattern}`): never write your own value there, or the player loses the clue.
40. A release `Seq` whose steps are only offered on SOME visits (a press line, a mask that is sometimes on) turns `I-PREFIX` red: every step must be offered within 40 clock s of a rested woman sitting down.
41. `devices.hold_marks(hard=False)` at a release puts back a temperature ABOVE the one she had before, never one below: `give_back` may cool her.
42. (CORRECTED 10:30) A rule on a `dev.st.*`, `dev.proc.*` or `dev.p.*` key that is not there: every ordered comparison and `==` is False, but **`is False`, `!=` and `not in` are TRUE**. No new kind has `on` in its `st`, so `["dev.st.on","is",False]` is true on every new
    machine (a restart chore that is always open: lavage, stepmill). Say `["dev.proc.stopped","is",True]`, or ask a key you publish. Missing `med.*` and `ah.*` read as their defaults (table: runs/devkit/scratch/server/missing.py).
43. `test_hollow_controls_fuzz.py --kinds <one kind>`: "I-PREFIX ran on 0 prefixes" (a kind without a release sequence), F-8 (its two stand-in dials are not in the run) and S4's `ECO._fail` AttributeError are the suite's, not yours (repair under way). `test_hollow_minds2.py` M4 is red
    for every live kind until `kits` item U. `test_hollow_captive_mind.py`: a mode only your machine's own process brings about (a fever) is never reached by its scene: say so in needs.md, `kits` adds the cause.
44. The client manager owns `v.ember` and `v.emberDv`: a kind that uses those names loses its own part without a word.
45. Heap gate in `frame()`: a `let` number merged from several branches in a loop, `Math.hypot` and `Euler.set` box their values; keep them in a `Float64Array` on `v`, prepare quaternions once.
46. A kind whose shapes come from `S.g` / `tile.g` is registered `@register @from_spec` on the server: without `from_spec` a fixture keeps Kind's default place. `webbing` with a membrane is drawn from one side: `flip: true` turns it.
47. `limp`, like `talk`, is the framework's own mode name. A game hour is 50 clock seconds, a game day 1200.
48. The far branch of an entry rule: `["ah.t","==",0.0]` is true for a woman out of the world AND for one loose in it. If that matters, wait for `world` (asked of `kits`).
49. Two things worth copying: the Yoke states ONE rule for its machine (`_going`) that her body, the yield, the panel and the picture all read; the Tally's knowledge comes only from what its bands report. That is what "emergent" means here: one cause, many readers, no scripted scene.

## 10:32 UTC: the server chapter is there: `01_server.md` (with a working two-seat demo kind, `demo/server/run_demo.py [seed]`, a few seconds, no lane)
50. Read it even if your `dev_<key>.py` is written: its "Design versus code" list is what the designs get wrong: `on_enter` never runs for a woman put in out of the world; her hold and place are already cleared when `give_back` and `on_free` run; one more `tick` follows
    `session_done`; `work` runs before `bg`; the row's `stops` are never enforced by the framework; `cap_vol` alone sets no session clock; nothing on the server moves a held body.
51. Known faults of shared code it found (repair: `kits`): blood given back out of the world does not reach her body (`release_record`); an absence of 25 clock s or less loses what the background did to her (`_update_held`); a kind whose module fails to import is not registered at
    all (its device stands there and "holds nobody"): if your machine refuses everybody, import your module by hand first; a literal `%` in an event's memory text loses the event.
52. The registry suite's word scan matches inside words ("Grading", "cluster", "scraper", "drapes"): not your fault; repair under way. Its 12 failures at 4bf2378 are the baseline (runs/devkit/scratch/server/registry_4bf2378.log).
53. **`05_client.md` is there** (10:36), with a working demo model (`demo/client/kind_demo.js`, `check.mjs`, `run.py`; picture: `pictures/demo_client.jpg`). Its trap 0: `st.on !== false`. Still being written: `03_economy.md`. The small proofs the chapters and this list name travel to your
    machine too (`runs/devkit/scratch/<chapter>/`).

## 10:31 UTC: `06_look.md` is finished (poses, fit, pictures, art direction) - with tools that need neither a browser nor a lane
54. `demo/look/check_pose.py` (the neutral-pose envelope on YOUR pose, three heights), `demo/look/check_fit.py` (is a part of the machine inside her body or through her skirt; do hands and soles rest on something), `demo/look/sketch.py` (nine views in about 25 s). Run all three before you call a model
    done, and again after every change to a seat, a rest, a clamp or a pose: the shared people suite does not check registered poses yet.
55. **Positive `lean`, `spineX`, `chestX` lean her BACK.** Six cases of client_arch.md 5.3 are written the other way round (healer, stepmill, drover, ignition, yoke, lavage), and plan.md section 2 supersedes 5.3 for throatway, inmost, ignition, galvanic and vigil. A palm lies 13-17 cm under the grip point;
    her feet hang 20-35 cm above the floor on every normal seat (give her a foot rest); no back rest touches every woman (backs lie at z .10 to .24).
56. All 32 branches that have code join without a single conflict (trial merge at 10:29), and a large hive holds all 244 machines. Machines are now being photographed in their REAL places here; findings come as `runs/<id>/coordinator_look.md`: binding for the repair round.
57. `tests/test_hollow_people.py` could not find `pose_carousel.js` on the preview: repaired (copier), comes with the next preview; the registry, generator and client suites of 3da8272 (live kinds of any number) are in it already.
58. `Kind.vals` must look at `ah["ease"]` (while the framework eases her, `tick` is not called: a rate reckoned there is a lie). A number read out of a mixed array and reassigned is boxed at each write: Float64Array. Split a long `frame()` into functions that take only objects.
59. `tests/test_hollow_kind.py`: a headache is `body.head_pain`, which the runner cannot see yet (U2/U3; being fixed); document `body.pain` (a third of it) as well. A `pins` lock is refused by U6 wrongly (being fixed).

## 10:41 UTC: WHAT THE FIRST FIVE INDEPENDENT CHECKS FOUND (Tally, Censer, Somnarium, Mind's-Eye Lathe: 51 findings, all FAIL). Look for these in your own machine BEFORE you hand it over; every checker looks for them now
60. **Pictures at 3 m, 10 m, 30 m, by day and by night, and in EVERY state**: running, no power (`pw` 0), stopped (`on` false), broken, jammed, empty, full. Found: a drum that turns and glows without power, a dead slab whose seams stay lit, a machine that vanishes at 30 m, a haze that pops out at 48 m.
61. **One organism**: nothing ends in the open, nothing hangs on nothing (a spine of separate vertebrae with air between them; a keel that never reaches the chair; a foot beside its cord). Follow every big part from end to end in a picture.
62. **Again a smooth round end** (38a) at the crown of two machines of four. A shaft that ends in a knob: hook it with a `ribBand` claw (tip 0.15) keyed to the same bone (about 100 triangles). A smooth dark mass reads as a blob: the same volume as pairs of pointed `ribBand` scutes over a thin core (d4-spinneret).
63. **Fit**: run `demo/look/check_fit.py` on every mode and height and put its output into your report: "the chair stands inside her body at all three heights" was not mentioned by its builder.
64. **`KIND.origin` = the centroid of the kind's seats** (server body frames): the server places the tile by it (`g.ax`); without it a model with several places stands metres off in a real hive, and no gallery shows it (only N-5b, once the row is live).
65. **Heap and draw budgets hold in the machine's BUSIEST state**, not in `demo.st`: put the haze, the full trays, the jam into `demo.st2` and measure there.
66. **Creative mode (F-6)**: whatever the hidden player does raises nothing, LATER either: a delayed alarm, a "missing" count, a band dropped, a woman freed: store with the deed whether he was hidden, and test each of your sabotage, release and loot verbs hidden.
67. **Real-time floors at 60x**: every event of yours that can chain (a nightmare that brings fear that brings a nightmare) needs a floor in real seconds and must end by itself; prove it over two game days at 60x. A repeated event stores ONE memory, not a copy each time.
68. **A rule that exists for the shift, the roster, the count must be tested with the real one** (two hives' rosters over two days), not with a scene the test empties itself.
69. **Looks**: a new machine's cfg was `{}`: the browser drew its green default and the first slider recoloured everything (repair: `kitd`). Read your colours from `dev.cfg` with YOUR declared defaults, never a constant beside them.
70. **The grey anchor block and the hall's sockets** under your model: they will no longer be drawn for the 33 factory kinds (repair: `kitc`). If your seat, step or base IS that block, make it your own geometry now.
71. **The panel shows a healthy woman CRITICAL** for many kinds (repair: `kitp`); until then: `toll={...}` in Controls when one of your readings is called temp, hunger, thirst or energy.
72. **What a text says must be there**: "amber runs down the roots", "high vents grind open", "spare bands on its hooks": if a line, page or log names it, the model shows it; else change the words.
73. **Pregnancy**: no machine ever holds a pregnant woman (boundary); the doors refuse her (repair: `kitd`): do not work round G4.
74. Smaller: a chore that `needs` water cannot be done when it is needed (shelfward); `KIND.service._` makes every guiding job a named point (spinneret); a `sweep` profile is [height, across]; a body that glows by itself needs `ownGlow: true`; exertion of 0.1 or more ends in hyperthermia in one long step, 0.08 is usable; junk in a save must
    heal, not raise every beat; `dev_<key>._fade` of a study goes out when `kits` brings the shared decay (READY.md will say so).

## 10:46 UTC: the mind chapter is finished: `04_mind.md`, with a gate for ONE kind that runs in a second
75. **Run it now**: `python3 -B $D/demo/mind/check_mind.py --kind <key>` (D = runs/devkit; `--draft <dir>` for uncommitted files; 32 planted faults, all caught). At 10:35 twelve drafts failed it; the exact lines are in `runs/devkit/scratch/mind/gate_all/<key>.txt`:
    arbour ("breastbone" on the docs page), consoler (reader of `turn` is a helper `turn_of`; "thigh" on the page), galley (event mode `flinch` has no signs), galvanic (reader of `share` is `Line.__init__`, a form R-5 cannot match), ignition (no emotion `relief`), lavage (reader of `stop` is `_stops`; "like children" twice in
    `sight.lavage`: CONTENT BOUNDARY, change it first), mindseye (no emotion `amusement`), orrery (`tense` missing in `readers`), palate ("girls" in `palate.feign`), shelfward (no emotion `defiance`), stepmill ("thighs" in dev_stepmill.py:345 and pose_stepmill.js:127), vigil ("wet" in PAINS).
76. **CORRECTED: `mind.readers` is REQUIRED** (until 10:36 the chapter said to leave it out): the registry suite asks a live kind to name, for every will flag, the function whose own source holds `KS.will(ah, "<flag>", bg)` or `ah.get("<flag>"`: not a helper it calls, not a constant for the name.
77. A stub (`live: False`) may hold no mind, verbs or words: `live: True` comes in the same commit as the words.
78. Hope has two homes: an event row's `("hope", x)` moves only the feeling, `cm["hope"]` drives despair, call and plead. `[defiant]` counts as resisting only when `mind.class` says so. There is no `mind_event` and no `mind.feel` key: the `feel` hook is found by its name.
79. Event names that act by themselves whatever your row says: `wake`, `gem`, `pulse`, `band`, `taken_*` (captive_mind.py:1530-1549): galley and stepmill use `pulse`, carousel `band`: choose another word or read what it does. A bare `%` in an event's memory text loses her whole second: write "per cent".
80. A mode is taken for a flinch at a unit's touch only when it is named panic, struggle, resist, claustro, terror or break (captive_mind.py:2213).

## 10:56 UTC: NEW IN factory-next (from `kitc`; what you can rely on now)
81. **Service points stand in the MODEL's own frame** (like `pick` and `beacons`: x across, y up, -z the way the device faces, origin = the anchor cell's floor centre for one place, the middle of the row or ring, `g.ax`, for several). A 4th field `'a'` puts a point in the ANCHOR cell's frame instead (a console, a jar, a valve beside the unit's
    stand): `service: { stoke: ['tap', [-7, 1.1, -0.6], null], tune: ['tend', [0.6, 1.2, -0.3], null, 'a'] }`. A unit does not walk along the machine: a point more than 0.4 m beyond its arm, measured from the device's `stand`, is watched, not worked: give every chore a point near the stand.
82. **`layoutOf(dev, at)`** (one optional hook, read once when the device is placed): returns any of `{pick, beacons, service}` for THIS device's layout (`dev.g`, `dev.f`); `at([x, y, z])` turns a place given as `tile.g` gives it into the model's frame. For machines whose height, length or lectern differs from hall to hall (censer, stepmill,
    galley, murmur). There is no `beaconAt`.
83. **One effect, several galleries**: a `hollow_*` fx may carry `also: [[x, y, z], ...]` (world, at most 7 more places): bolt and sound play once at `pos`, everybody held within reach of each place flinches (ignition).
84. **Haze gone is silent**: `hollow_haze` with `on: 0` plays no breath.
85. A thing leaving the floor for the belts goes through a dry iris now (bone collar, chitin blades on pins): throatway and halls use the same language; no flesh torus, no ring that squeezes.

## 10:52 UTC: NEW IN factory-next (from `kits`)
86. **A machine at rest is a place**: `economy.running(dev)` = "does it work now", `economy.usable(dev)` = "may the hive put someone here". `st.on = False` because nobody works there yet bars nobody any more; only a stop (`pr.stopped`), a jam of the WHOLE machine, a break, a dark deck or the switch does.
87. **`st.jam`**: only `True` means "the whole machine is jammed". A NUMBER is your own mask or count of places (Shelf Ward's niches, Bellows' lines) and stops nothing; a Wright's restart clears `True`, never your mask: clear that in your own `restart`.
88. **Entry rules out of the world**: the allocator reads `body.*` / `mind.*` / `ah.*` clauses of an ENTRY gate for a woman nobody sees as a body at rest: fitness clauses hold, complaints (`hygiene < .35`, `fear >= .6`) do not. Exits and stops are never waived. Write your gates plainly.

## 11:00 UTC: TEN MORE CHECKS ARE IN (Somnarium, Lavage, Bellows, Murmur, Mind's-Eye: 7 machines checked, every one FAILED at first). The faults that came more than once: look for each in your own machine now
89. **A lying woman's head goes through the bed** (Somnarium, Bellows): her head is a cube twice as deep as her chest, and hair adds more: with her back ON the bed the back of her head hangs 0.12 to 0.2 m BELOW it. A bed needs a hollow or an open ring under the head (0.24 m deep, open at the back or carved), or it ends at her shoulders with a
    neck rest. Prove it with check_fit.py at 1.5, 1.67 and 1.92 m, with long hair, and with a picture from BEHIND the bed.
90. **Tall and broad women, wide and long skirts** cut through ribs, bands, hoods, plinths and portals (Somnarium, Lavage, Bellows, Murmur, Mind's-Eye): what stands close to her must follow her (`C.B`, `occ` scale, the person's measures the gallery gives), or keep the room of the broadest. Waiting places and places to step aside count too (Lavage).
91. **The mode is `C.hold.m`; `C.m` is the figure's MODEL** (Somnarium compared C.m with 'dream': none of its modes ever showed). `C.md` is the mode's row, `C.sg` / `C.sa` its strength of fight and weariness: read them, or fear and sadness have no body.
92. **`u`, `sp`, `m`, `k` of the server's snapshot win over your `KIND.hx`**: an extra of your own with such a name is overwritten in the game (Lavage: she lifts her sleeve at the wrong arch). Give your extras other names, and test the pose with the values the SERVER sends (`hold` of a real tile), not with hx alone.
93. **Looks that do nothing** (Lavage: `hue` and `arch` are never read): for every row of your cosmetics table find the line that reads it, and look at the picture before and after.
94. **Without power, off, jammed, broken: each must look different and stand still** (Murmur, Lavage, Tally, Mind's-Eye). A broken machine gets no `frame()`: what you eased stays as it was (kitc darkens it for all; until then check your own).
95. **The same life near and far**: a pass, a session, a skill learnt out of the world is credited when she comes back, whatever the length of the absence, and an exit rule must also hold for a woman out of the world (Lavage's `washed`, Mind's-Eye's craft, Somnarium's shift). `body.*` and `mind.*` clauses in an EXIT are never true out there.
96. **A line to the arm stays on that arm**: from the inner elbow outwards, never over her chest, neck or head (Bellows: the port stood on the wrong side). Look at it from above.
97. **Row says `body.fed = True`: her thirst and hunger are clamped at 0.45**, so every event, word and stop you build on more than that is dead (Bellows). Same for any clamp in your row: read what the framework does with it.
98. **The runner has moved** (fp/wp31r: U4 to U7, U-M, U-E): "97 ok, 0 failed" from an older runner is not proof. Run the newest before you report, and name its commit in the report.
99. A module of a kind imports from `.devices` before `.dev_basic` (else it fails when it is the first Hollow module imported). `const S = D.S` in `build()`: never name a module constant `S`. A kind drawn from `S.g` shapes needs `@register @from_spec`.
100. An open membrane (`webbing` with membF) is drawn from one side: `flip: true` turns it to the visitor. aT on a flex cord is 0..1, not metres: speeds and spacings are fractions of the thread; a speed switched while the shader multiplies it by absolute time makes every drop jump: add up a phase instead.
101. `st.clue` belongs to the panel engine (`{lock id: pattern}`): never write your own number there; call `panel.ensure_clues(H, hive, dev)` once in `work` when your model shows a clue.
102. Work in `scratchpad/<your package>/`: the scratchpad is shared by all builders of a machine (`tree`, `wt`, `run.sh` belong to somebody).

## 10:59 UTC: TWO FAULTS OF THE HANDBOOK'S OWN DEMO, COPIED INTO MANY DRAFTS (corrected in 05_client.md, demo/client/kind_demo.js and demo/look/kind_look.js: compare yours)
103. **Machines ran on without power**: `dev.pwK` and `dev.glowK` never fall below 0.25, so a motor on `run = on ? dev.pwK : 0` still turns at a quarter speed at `pw` 0. Copy these two lines, every motor goes by `run`, every light by `lit`:
     `const live = st.on !== false ? k01(dev.pw * 5) : 0;`
     `const run = live * dev.pwK, lit = (0.25 + 0.75 * live) * dev.glowK;`
104. **The catch-all service row `_: ['probe', p, 'wand']`** (19 of 33 drafts) makes every job without a row of its own prod with a wand, the unit that leads her in and out too. Write `_: ['tend', p]` (p on the machine, clear of her): each job keeps its own gesture and tool.

## 10:59 UTC: THE PER-KIND RUNNER IS IN factory-next (1418ad4, fp/wp31r 9c9975f)
105. `python3 -B tests/test_hollow_kind.py --kind <key>` (also `--only U4,U6`, `--live`, `--list`, `--self-test`): every check U1-U9, U-E, U-W, U-C, U-M, G1, G4, G5, OWN; `phrase` and `tap` are heard, `body.head_pain` is seen, pins locks are answered, `st.clue`, resting machines and the framework's own record I/O no longer count against you.
     Take factory-next into your branch, run it, and take your work-rounds out. `--world` (the real session) is still to come. G4 ("a pregnant woman is refused") stays red until `kitd` lands: say so, do not work round it.

## 11:01 UTC: NEW IN factory-next (from `kits`, 8f098f9): locks
106. **One lock a place, and no lock where nobody is**: `Lock(id, type, on="slot")` = every place its own pattern, tries, open state, clue and re-key; `on="device"` = one for the machine. `dev["st"]["clue"][<lock id>]` is a LIST for a lock per place (index = place). The clue is written before the device is ever published: `ensure_clues` in `work` is no
     longer needed. A lock is `shut` exactly where its verb is offered: an honest `when` on its verb is enough. A sigil's verb for a lock per place must be `on="slot"` too.
107. `panel.lock_is_open(H, dev, "grille", place=3)` is the one way to ask; never read `H.devices.lockrt`. **shelfward**: your `key_open` reads `lockrt[(dev id, "grille")]`, which no longer exists for an `on="slot"` lock: declare the lock `on="device"` (one key bar for the tier) or ask `lock_is_open`.
108. `panel.rekey(H, hive, dev, "drum")` may be called from your own `work()` when a new round begins (mimic, spinneret, drover).
109. A verb with `arg=ArgSpec.pick(...)` and `effect="line_zero:calm@deck:0"` hits the deck the player picked. **murmur**: take your work-round out (give `cut` its `effect=`, drop the `ECO.sabotage` call and the two lines that patch the row).

## 11:03 UTC: EIGHT MORE CHECKS ARE IN (Inmost, Murmur, Mind's-Eye, Censer, Orchard, Shelf Ward, Bloom, Spinneret: all FAILED at first). New faults, and old ones that came again: go through your own machine with this list BEFORE you report
### Server
110. **The machine goes on drawing from a woman who has reached her stops** (Mind's-Eye, Inmost): the row's `stops` keep the Cantor from putting her IN; while she sits nobody applies them. `eco_units` leaves her out, `tick` / `work` / `bg` do nothing more to her, the panel says why ("Resting: she has given enough"). One helper `at_stop(med, body)`, read by all of them.
     And after a "stop" no player's verb may set it going again (Mind's-Eye: `smear`, a sabotage, and `slate`, a loot, freed the tray and her headache went on: **a boundary fault**). Test every sabotage and loot verb of yours at her stops: her load after it is never higher than before.
111. **While the floor eases her (`ah["ease"]`) the machine must not live on its last reading of her** (Inmost: a calm beat and full pumping while she is failing; Murmur): eased = it draws nothing, shows nothing it does not know, and says "sparing her". The gauges too (Spinneret: "Load 1.00 AT THE LIMIT" in red beside "SPARING HER").
112. **`sm['taken']['t']` is when she was CAPTURED, not when she sat down** (Murmur's settling hour was never given). Use your own mark, set in `on_enter` and, for a woman put in out of the world, at the first `bg` that sees her.
113. **One long step = many short ones** (Inmost: three timed events were judged only at the end of a step). Cut the step at each event's time, or work with `background.renewals` / closed forms; the test: 1 x 1800 s against 180 x 10 s, 2 %.
114. **Keep what your stub had**: `@register` + `@from_spec` on the class (without it: no needs_power, no med_drift, wrong recovery; Censer, Tally), PERSONA and PAINS in klines, the page's first heading. And everything the panel engine adds at import (`dial`, `override`, `ov_open`, `ov_push`, `retune`, `take:`)
     must stand in the ROW itself until `kitp` 17 lands: the registry suite compares the row read alone with the row in the game (Murmur, Drover, Tally, Carousel).
115. **`eats` and `makes` are per GAME HOUR, on average** (Censer: 0.25 a breath, at most 6 breaths a day = 0.0625 an hour, not 0.25). What comes by the event is `0.0` with `_how`, and `_how` names a method that exists.
116. **A device's effect ends with its cause** (Censer): sedation or calm that a machine gives must leave with it, whatever the length of the beat (cap the entry's life in seconds, not in beats), and what it covered comes back (her fear, less what she has calmed of herself). A page that says "it comes back" needs the line of code that does it.
117. **The castes' contract for `collect`**: `chores.py` stores the goods; a kind that stores them itself makes the chore "not done" (Mind's-Eye). Read `wp23`'s interface.md section 2 (`F/runs/wp23/interface.md`), and run `tests/test_hollow_castes2.py` of fp/wp23 in a scratch tree for `keep` and `collect`.
118. **Nobody is blamed for what is not hers** (Murmur: "Voice unsuitable. Replace." while the power was shed or the player rested her; Mind's-Eye: the player's bent line as her own flaw). Every note about a woman asks first: did the machine run, was she let work, was it she?
119. **What you publish for others has an end**: a record another module reads (`eco.amb[...]`, `med.calls`) is cleared when she falls silent, leaves, the power goes; with two machines of a kind the empty one must not wipe the busy one's (Murmur).
120. Care verbs ask whether she can take it: no water for an unconscious woman (Murmur). A care dial that does nothing, or could only add fear, is a boundary fault (Inmost `warm`): each step of it must be seen in her numbers.
121. Not wet, in words too: "damp cloth", "ran like wet ink" were counted as a boundary fault on a machine that touches her face. Choose dry words (cool cloth, dry pad) unless the design gives you water by name.
### Client
122. **Lines are drawn from the state the panel shows** (Orchard, Bloom, Spinneret: after "Ease the line out" / "Withdraw the lines" they still ran into her elbows, lit and flowing; Bloom's vanished while her blood was still running home). One number a line (0 out .. 1 in), eased; the tip leaves the arm, hangs at its rest, goes dark. Look at the picture after EACH step of the release.
123. **Something stands inside her** in every machine checked today: head through the pad, spars through the forearms, wrist bands into hips, ribs and board through back, skirt and hair. Measure every part against her body at 1.50, 1.67, 1.92 m, slim and broad, long skirt and robe, loose long hair, in EVERY mode and at both ends of every swing (`check_fit.py` does it):
     nothing deeper than 2 cm. Her soles rest on something, her hands close ON the bar they hold (Shelf Ward: on air).
124. **Looks that do nothing** came three times more (Orchard's `Fruit glow` and `Trunk veins`, Shelf Ward's `Floor-lamp hue` with all presets, Spinneret's `Thread sheen`). Proof: one picture per cosmetics row at its ends; two equal pictures = a dead control.
125. **A text may only name what is drawn, and only movements the machine makes** (all eight): basin and spout, flask rack, salt port, bone crest, "the bulb turns the other way", "clenches and goes grey", "thirty turns for one". Either model it (better: that is the wealth of a machine) or say something else. Same for "goes grey" / "falls silent" when stopped, jammed, sealed, withered.
126. **The cheapest part is what the eye finds**: smooth black bolsters, pedestals, bell and collar masses, upright horns with blunt round ends (also a boundary risk: no shaft with a free round end), light-bulb flasks, pumpkins for fruit, cotton reels for spindles, bent pipes with hard knees, ribs that end in mid-air, flat scraps when something "opens". For each: grow it out of its neighbour,
     scutes or seams at two scales, a fluid with a level and sediment, an end that dives into something.
127. Doors, grilles and lids go somewhere when they open (into a slot, up behind a lip), they are not squashed flat; drops start at a spout and end in a cup; a stopped drip has no drop hanging in the air. Things that move are heard (`onFx` with an event your kind really sends).

## 11:13 UTC: NEW IN factory-next (edca05b; NOT 4d83f02, b7de72e or f8acb99: their devices.js does not parse): merge it before you go on; every repair below was one builders had worked round: take the work-round out
128. **The doors refuse a pregnant woman** (kitd): `put`, `put_record`, the canister, a move out of the world and the Cantor's plan ask `hollow.takeable`; the runner's G4 can be green now: a red G4 is yours. Her time out of the world is hers however short, and blood given back out there reaches her body.
129. **The panel** (kitp): an effect the economy refuses is no act (nothing taken, no alarm, no "It is done."); what a `do_<verb>` took from the pack is given back when the act fails; `vals()` runs once a place in a pass (budgets: LESSON 32 stands); a lock shows its own number of tries;
     **chips**: a verb with `ArgSpec.pick/num/pair/keys` is a row of chips the player chooses from, at most twelve (Bloom's `wither`, Murmur's `cut`, Drover, Carillon). Refused by name at load: `Verb.take`, `Controls.variant`, a lock's answer without a lock.
130. **`python3 -B tests/test_hollow_panel_kind.py --kind <key>`** judges one panel in seconds (every verb acted, words, sizes, offers, invariants, U-EXP, care twins, every control pressed in the real browser code). It replaces devkit's gate.py for panels; an unknown key is an error now. `test_hollow_controls_fuzz.py --kind <key>` works too.
     The suites' stand-in no longer uses the key `orrery` (it is `tk_orrery`): the Orrery's own panel is what runs.
131. **Her mind** (kitw): a row that names an unknown emotion, gaze or shout, a mode without signs, a mode called `talk` or `limp`, or a bare `%` in a memory is refused at load; unconscious she wills nothing and what reached her is one dim memory; your own event does what its row says whatever its name;
     neighbours are those within the row's `range` in one hall, across two machines too; the trunk passes rumours, not ties; a machine without places is a sight while it is on (Tally, Censer, Carillon, Mimic: write `sight.<key>` lines that speak of nobody held in it).
132. **Shared suites no longer count on an empty registry** (kitm): framework2, captive_mind, minds2 (`--kind <key>` for your kind's M1, M2, M4), fuzz.
133. **A broken machine goes dark by itself** (kitc): all lights, beacons, lamps and sound of a broken or dormant machine sink to a tenth and come back when mended. Do not do it a second time; only what MOVES by a phase of yours stops by itself. Also: a held pose's `speed(hold, m)` gets her model; the Carillon's peal follows `cfg.peal`.
134. **The runner's second half** (wp31r): `REACH["woman"]` / `REACH["bed"]` in `tests/kinds/<key>.py` say which woman and which neighbours your checks are about; the hive's own do your open chores while goods are counted; a rate of the whole machine is read as such. `--live`: 775 ok, 0 failed.
135. **Sigils**: each kind's anchor shows its own (textures.js). `docs/hollow.md`'s tables are written by `tools/hollow_docs.py` from the rows; you need not touch that page, a wave's closer pastes it.
136. **`fp/wp28` on GitHub is the owner's own, unrelated work: never fetch, merge or read it.** Ours is `wip/wp28-b2` (thanks to d4-orrery).

## 11:40 UTC: THE OWNER'S NEW WORDS (Dec 23, 11:17): "All of the images so far seem correct. MAKE SURE YOU'RE NOT JUST BUILDING SEATS!!!!!! A FACTORY MEANS FACTORY!!!!!!! MASS AMOUNTS OF "RESOURCES" MOVED IN RACKS ON UPPER RAILINGS THROUGHOUT THE FACILITY, EXTREME COMPLEXITY AND MULTIPLE METHODS OF TRANSPORTING THE PRODUCT/RESOURCES!!!!!"
137. **Your machine is a MACHINE that has a person in it, not a seat with ornaments.** Look at your sheet and cover the person with your thumb: is something still being made there? What must be seen without reading a word: the raw thing going in (its line, pipe, hopper), the making in stages (things that turn, press,
     spin, fill, sort, cut to length), the finished piece leaving. A kind whose product is no thing (torque, pneuma, calm, power) shows where it GOES: shaft, main or cable run from the machine into the wall, floor or column with a root flare or a coupling, and it moves with the true rate. If your build has that already,
     nothing to do; if not, it is one commit in your next repair round (movement and matter first, no new panels, no second seat).
138. **The product leaves by a rail.** A transport system for the whole factory is being built (F/design/transport.md: overhead racks through every hall, hoist, cranes, belts, ropes, screws, small throats, walking haulers; packages ways0-ways4). A jointed loading arm will come to every machine that makes or eats something solid.
     Give it what it needs, on your client KIND, in the model's own frame: `out: [x, y, z]` (where the finished piece lies: the tray's middle) and `in: [x, y, z]` (where salt, resin, empties, gel are put in), metres, both on a side the arm reaches from above without crossing the person (0.5 m free over them). The tray shows
     the TRUE number of whole pieces in `dev.tray` (they come one by one, they go when the tray is emptied, they never pop in view: they are set down, they are lifted off). A few unknown fields on a KIND do no harm today.
139. **A shader's speed is set once, or summed up by you** (client handbook's author, checked in bmat.js 684-688): the liquids and threads draw at `uTime * uFlow` / `uTime * uSpeed`, and uTime is the whole game's clock: easing uFlow from .2 to 1 after ten minutes of play makes every point of the liquid jump for seconds (a fine flicker: a light-rule fault).
     Sum the way up and divide by the same clock: `s.tide += speed * dt; dv.uFlow = s.tide / Math.max(0.01, f.t % 3600);` for threads `s.bead = (s.bead + speed * dt) % spacing; dv.uSpeed = s.bead / Math.max(0.01, f.t % 3600);`. `uScroll`, `uPh`, `uBT`, `uLevel` are places, not speeds: free to move.
     Seen in the drafts of arbour, bellows, bloom, censer, galley, orrery, palate, spinneret, thorn, yoke: look for `uFlow =` and `uSpeed =` outside `build` in your kind file.

## 12:18 UTC: the handbook's economy section is ready: `runs/devkit/03_economy.md` (451 lines, with a working demo: `demo/economy/run_demo.py`). Read 2.5 (your row's line), 2.10 (what the Cantor can see), 4 (traps) before your next round
140. **An `exit` or `entry` may ask `med.*`, `notes.*`, `held_h`, `hive.*` - nothing of your machine's own state.** The Cantor's picture of a machine holds only `id kind deck hall slots free on jam fault broken`. A rule on `dev.proc.*`, `dev.st.*`, `dev.tray`, `dev.wear` never fires (with `is False` or `!=`: at once, for everybody); `dev.p.<dial>` is
     the hive's setting, not the player's. Dead today: Murmur Shell's `dev.proc.restless`, Mimic Glass's `dev.st.rec` (she leaves only at `cap_h`). Cure: write the fact into her record (`med.*`) or call `CANTOR.note`, and decide by that.
141. **`stops` ends nothing by itself**: it only keeps the Cantor from seating her. Your `tick`, `bg` and `eco_units` must stop at the same number. (kits makes the settle honour it for all; do not rely on it before it is in.)
142. **Pay at the event, or by the hour, never both**: a kind that credits a finished piece itself (Mind's-Eye Lathe, Marrow Bloom, the Orrery's haem) writes `0.0` for that line in its row; the settle then books nothing and U-E judges your event.
143. **A number in the row is per working woman and hour** unless `eco_units` says otherwise. A row that means "per string", "per beam", "per dose" or "per injury" must answer `eco_units` with the number of those (an Arbour with two resting women ate 20 geodes a day).
144. `sap`, `pneuma`, `charge`, `brine` and `knowledge` in `eats` are neither taken nor checked by the engine: if your machine runs on them, look at `ECO.level` yourself and show it (LESSON 137: the pipe is there; its flow must be true).
145. Two red lines of the runner are its own (repair is with wp31r): U-E reads the rate of a WHOLE machine too low when `eco_units` is 1 (Yoke -8.9 %, Galvanic's heat -2.2 %) and judges what it eats x places (Galvanic's salt and water). Do not bend your row to them; say so in needs.md.
146. **THE FIRST ONE THROUGH: d3-tally passed its third verdict with no finding** (12:15). What it did that others can copy: every line of a repair list cured at the root and proved by an attack script kept in `verify/`; mutations of its own checks; the one gap it could not close stands on its page and in needs.md.
147. `F/plan/tools`: `bootstrap.sh` now also brings what travels in the carriers (kit*, ways*, z6): `git show fp/ways1:sentient/hollow/ways_path.py`, `F/runs/ways1/interface.md`, the rails' fixtures.

