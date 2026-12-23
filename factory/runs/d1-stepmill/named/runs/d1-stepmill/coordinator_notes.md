# Coordinator notes: WP-D1.4 `stepmill` - Endless Stair

## Your base is the integration preview (read this first)
`factory-next` = the trunk `factory` + the current heads of the packages still in their last checks (WP-21a, WP-22, WP-16, WP-24, WP-25, WP-26, v1img,
WP-27, WP-14's births fix) + the 33 kinds' registry stubs (WP-31). Their verifiers may still change details (small repairs on their own branches): build against
their interfaces, not against accidents of their code.
- The coordinator merges finished work into `factory-next` as it lands. Before your final acceptance runs: `git merge --no-ff factory-next` into your branch if it
  moved since (a merge, signed; never a rebase), resolve, re-run what the merge touched.
- Run owncheck with `--base factory-next`.
- A failure that comes from another package's code: prove it on factory-next itself, write it into `F/runs/<your id>/needs.md` (file, function, reproduction,
  the fix you propose) and into your report, and go on. Do not fix it in their files. (`F` = /tmp/claude-0/s/700943689241/scratchpad/factory; the package `integ` reconciles the preview's cross-package
  failures: read F/runs/integ/notes.md if it exists.)

## Your brief: `stepmill` - Endless Stair (plan heading "#### WP-D1.4 `stepmill`")
Files, exactly these: `sentient/hollow/kspec/stepmill.py`, `sentient/hollow/dev_stepmill.py`, `sentient/hollow/klines/stepmill.py`, `tests/kinds/stepmill.py`, `web/js/hollow/kind_stepmill.js`, `web/js/hollow/pose_stepmill.js`, `docs/hollow-kinds/stepmill.md`.
- `crowned=True`: `KIND.crown` gives tether.js its sockets; the crown comes off on every way out (with WP-23's `alarm.raise_alarm` route, not a raw +0.35).
- Torque feeds the whole factory (belts, the Carousel, the Ring, the Lavage floor, the Spark belt): the line shafts of WP-25 turn at your speed.

## The handbook (read it before you write a line; it saves you hours)
`F/runs/devkit/` (F = /tmp/claude-0/s/700943689241/scratchpad/factory): `01_server.md` (kindspec row, the Kind hooks, the record, med fields), `02_panel.md` (Controls, verbs, effects,
invariants), `03_economy.md` (lines, stocks, the Cantor, chores, far hives), `04_mind.md` (modes, will, events, every word table), `05_client.md` (the KIND v2 contract,
biomech.js, bmat.js, budgets), `06_look.md` (poses, galleries, art direction), each with a working demo under `F/runs/devkit/demo/`. A section that is not there yet
is still being written: look again a little later. Where the handbook and the code differ, the code is right: say so in your needs.md. `F/runs/devkit/LESSONS.md` (when it exists): what
the builders before you found out; read it before you code and again before your final gate.

## How to work
- If `git cat-file -e factory-next:sentient/hollow/dev_<key>.py` fails, the stubs have not landed yet: follow `F/runs/devkit/EARLY_START.md` (read, design, draft outside the
  repository, then fast-forward). If it succeeds and your branch does not have them, fast-forward or merge `factory-next` first.
- Your seven files, nothing else (allow.txt = exactly those). Order that has worked: the `kspec` row and `st` keys -> the procedure with `bg` -> the panel -> the mind and
  the words -> the kind's own checks -> the model -> the pose -> the pictures -> the page. Commit each part as it works.
- Something you need that the infrastructure lacks, or a bug in it: `F/runs/<your id>/needs.md` (file, function, reproduction, the fix you propose), work round
  it visibly (a line in your report), never edit it. The coordinator routes it the same hour and merges the fix into `factory-next`.
- Gates still being built beside you: the per-kind runner `tests/test_hollow_kind.py` (package wp31r: F/runs/wp31r/interface.md, branch fp/wp31r), the floor suite
  `tests/test_hollow_floor2.py` (wp28: runs/wp28/interface.md), the castes' suite `tests/test_hollow_castes2.py` and `chores.py` (wp23: runs/wp23/interface.md), the harness
  `tests/test_hollow_balance.py` (wp29), the v1 kinds' rich control tables (wp21b, branch fp/wp21b: read its dev_cradle.py, dev_frame.py, dev_memory.py as worked
  examples). When you reach a gate whose suite is not in `factory-next` yet, merge the package's branch into a scratch worktree of your own to run it, or prove the
  same rule in your tests/kinds/<key>.py; list in the report which gates ran in which form. Set `live=True` when everything that can run is green; the wave's
  closer runs the rest.
- The live game around you is being wired by wp30 in parallel: until it lands, a v2 hive in a real world still runs v1's beat. Your proofs run on the stand-in hive
  (`tests/hollowstand.py`) and in the per-kind runner's world mode once it exists.
- `pads` is re-dressing the seat pads (biomech.js `seatGeo`: veined membrane, ribbed quilting, sinew straps instead of glossy upholstery) and `clip` fixes occupants that
  clip their devices: use `SEATS` / `seatGeo` as they are; do not restyle pads locally.
- The machine: 4 cores for some sixty agents. The Node-only and stand-in checks are cheap: run them as often as you like through the light lane. A gallery render of
  one kind takes 10-20 s of the browser lane: render when you have something new to look at, one kind, and read every picture. World suites: once, at the end.

## What makes yours good (the owner reads and plays this)
- "HR Giger, body horror, human factory, human farm ... BE EXTREME", "INTRICATE DESIGN, WELL-DONE VAST INTRICATE PLAYER ACCESSIBLE CONTROLS LIKE THE NPC STAND, FULLY ANIMATED
  DEVICES AND NPCs", "ALL BEHAVIORS MUST BE EMERGENT ... SENTIENT MEANS SENTIENT". The horror is the machine: bone, chitin, tendon, vertebral pipe, a hive that runs on
  people; the person in it is a person (clothed, whole, neutral, thinking).
- One grown organism, not parts standing apart (the art pass's own criticism of its scenes): start from a spine or a root and let everything branch from it with the
  junction generators (`rootFlare`, `boneKnot`, `tendonWrap`, `webbing`, `boneClamp`); a silhouette of its own at 30 m (06_look.md's table gives every kind a different one:
  keep to yours); living parts that show the device's true state (flow, strain, her breath and pulse, power failing, jammed, sabotaged, asleep, empty);
  wear, asymmetry, grime; matte bone and dark lacquer with few warm lights.
- Cause and effect chained and visible: what she does changes the machine (her will flags), what the machine does changes her (rates the panel shows honestly), what
  the hive lacks changes both, what the player does shows in all three and lasts.
- The panel is a machine's own instrument board, vast and usable: every reading true, every control with an effect one can see, hear or read about later; care,
  sabotage, release, loot and looks all reachable; clues to be found by watching the machine.
- Her mind: a named adult with a life, in every mode a different person: afraid, stubborn, joking, bargaining, numb, kind to her neighbour, planning. Lines worth
  reading twice. Never a rating, never a caricature.

## Routed to every device package
- Decisions of Dec 19 (decisions.md, last entries): a unit's hand works only at the named service points of the machine, never on her; nobody pregnant is ever taken;
  buds and growths are ridged chitin knots, never eggs; the Throatway car.
- `med.draw_t` is stamped by every draw (blood, plasma, platelets, marrow) and the daily draw budget (WP-28) gates it; `cantor.note(...)` keys for a noted stop,
  a refusal, an ache (03_economy.md); an eased or paused session never lengthens her stay.
- Hoard things with an identity leave only through `logistics.take` (economy.take_loot `take:hoard`); tray keys other packages read: reeds `voices`, splints `medicine`.
- `panel_math`: pass `held_for` (not `held_s`) and exactly the flags the formula names (care verbs and stops; eased); a wrong formula is a needs.md line, never a local copy.
- Pose helpers called from rarely taken pose cases box their numbers in V8 (the heap bound of test_hollow_standins shows it): pass constants or write the arithmetic out.
- The light rule holds for looks too: `uSheen` / `uTone` only through `bmat.stepSheen` / `stepTone`; no glow steps over the bound, ever, also in fx.

## Common
 Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/%(id)s/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.

## Added Dec 23, 10:40 (binding: corrections by the main coordinator)
Re-read `F/runs/devkit/LESSONS.md` 1, 2, 42 (all three CORRECTED: earlier text was wrong) and 50-59, and the new handbook chapters 01-06. In short: stocks, trays and knowledge are put by the kind's own `work()` (the settle books only lines, water and `eats`);
a new tile has no `st.on` until its first stop, so the browser tests `st.on !== false`, and a rule `["dev.st.on","is",False]` is true on every new device; positive `lean` / `spineX` / `chestX` lean her BACK. Builder, verifier and repairer: check the code against these.

## Added Dec 23, 11:00 (binding, from the main coordinator)
1. The per-kind runner is in factory-next (1418ad4): merge factory-next (signed), run `tests/test_hollow_kind.py --kind <key>`, remove work-rounds it made needless. Only G4 (pregnant woman refused) stays red until `kitd` lands. `--world` follows.
2. factory-next also has: service points in the MODEL's frame + `layoutOf`, one effect for several galleries (`also: [...]`), `economy.usable` and "a machine at rest is a place", entry rules out of the world (LESSONS 81-88).
3. Go through `F/runs/devkit/LESSONS.md` 60-105 line by line before you report: head or skirt through the machine, tall and broad women, pictures without power / off / jammed / broken, looks that do nothing, parts that hang on nothing, near and far
   that differ, the mode read from C.m, a machine that runs on without power (103), a catch-all service row `probe` with a wand (104).
4. The mind gate: `python3 -B F/runs/devkit/demo/mind/check_mind.py --kind <key>`; fix what it names. Content boundary first: no captive is ever compared to a child or children, in any string.

## Added Dec 23, 11:45 (binding, from the main coordinator; the owner's new demand)
1. The owner: "MAKE SURE YOU'RE NOT JUST BUILDING SEATS!!! A FACTORY MEANS FACTORY! MASS AMOUNTS OF RESOURCES MOVED IN RACKS ON UPPER RAILINGS THROUGHOUT THE FACILITY, EXTREME COMPLEXITY AND MULTIPLE METHODS OF TRANSPORTING THE PRODUCT".
   The factory-wide transport is other packages' (F/design/transport.md). Yours: LESSONS 137 (raw goods in, making in stages, the piece leaving are SEEN; a kind whose product is torque or calm shows where it GOES) and
   138 (client KIND gets `out: [x,y,z]` and `in: [x,y,z]`; a tray shows its true number of pieces).
2. Read LESSONS 110-138 and, where it exists, F/runs/d1-stepmill/from_main/coordinator_look.md (the coordinator's judgement of your pictures).
3. Merge factory-next at edca05b or later (4d83f02, b7de72e and f8acb99 do not parse); work-rounds that LESSONS 128-136 made needless go out.
All content boundaries stand unchanged.
4. The Stepmill's shaft visibly turns on into the wall and the hall's line shaft.

## Added Dec 23, 12:05 (binding)
factory-next is at ecde7dd: merge it. The blocks under the factory's models are no longer drawn (kitc ead6726): every seat, cushion, back or step must be the model's own; look at your sheets again after the merge for anything that now floats or is missing.
Read the end of F/runs/kitc/READY.md (seat height; `f.rt`, the server's clock; `D.wave`; seams of a stopped machine sink by themselves).

## Added Dec 23, 12:15 (binding)
Your KindSpec row lacks entries your panel table has (`verbs` and `effects`, the framework's `dial`, `override`, `ov_open`, `ov_push` and the hive's own as "hive" included). With kitp's change nothing completes the row any more, so the kind would silently lose them.
The exact lines for `stepmill` are in F/runs/kitp/patches/rows_missing.txt: put them into sentient/hollow/kspec/stepmill.py, check them against your table (safety classes unchanged), then re-run the per-kind gates.
