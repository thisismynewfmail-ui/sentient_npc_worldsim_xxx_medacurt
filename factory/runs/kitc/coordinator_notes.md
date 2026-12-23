# Coordinator notes: KITC The devices' shared ground, browser side (coordinator package)

## Your base is the integration preview (read this first)
`factory-next` = the trunk `factory` + the current heads of the packages still in their last checks: WP-21a (fp/wp21a), WP-22
(fp/wp22), WP-16 (fp/wp16), WP-24 (fp/wp24), WP-25 (fp/wp25), WP-26 (fp/wp26), v1img (fp/v1img), WP-27 (fp/wp27), WP-14's births
fix (fp/wp14r3). Wherever a note below says one of them "is merged in factory", read: it is in your base. Their verifiers may still
change details (small repairs on their own branches): build against their interfaces, not against accidents of their code.
- Before your final acceptance runs: `git merge --no-ff factory-next` into your branch if the coordinator moved it since (a merge,
  signed; never a rebase), resolve, re-run what the merge touched.
- Run owncheck with `--base factory-next`.
- A failure that comes from another package's code in the preview: prove it on factory-next itself, write it into your report's notes
  with the evidence, and go on (the package `integ` is reconciling the preview's cross-package failures right now: read
  /tmp/claude-0/s/700943689241/scratchpad/factory/runs/integ/notes.md if it exists). Do not fix it in their files.

## Your brief
THERE IS NO PLAN SECTION FOR THIS PACKAGE. Thirty-three device builders work on eight other machines right now, each allowed to touch only its own seven files. Their first readers found gaps in the shared browser code and picture tools that every one of
them would trip over. You close them at the root, in small separate commits, fast (the first one is the most valuable), so that the coordinator can merge your branch into `factory-next` step by step while you go on. Write `runs/kitc/READY.md`: one line per
finished item (`<item> <commit> <what a device builder now can rely on, with the exact command or field>`); the coordinator watches it.

Sources: `runs/d*/needs.md` and the client parts of `runs/d*/notes.md`, `runs/devkit/LESSONS.md`, `runs/devkit/06_look.md`, `runs/wp27/*.md` (the galleries), `runs/kitc/more_from_coordinator.md` when it exists (later finds; look again before each new
item). Most were READ, not run: prove each first. If a report is wrong, say so in READY.md.

### In this order
1. **The galleries show a kind's REAL layouts.** Today `tools/hollow_devices_gallery.mjs` (tileOf) and the people gallery give every kind its default seats and no `g`, so nobody ever looks at what the hive builds (the Spark Gallery's 13 m spire and its outer
   ring, the galley's interleaved benches, the censer hung from two different vault heights, the yoke 12 m apart, the lattice's ring). Take the layouts from the generator itself: for a kind, every DISTINCT layout record of its devices in generated hives (small /
   medium / large / archive, growth alcoves; `sc`, `ax`, `sp`, `h`, `var`, `fp`, `chute` ... relative to the anchor, as `Devices.state()` gives them in the full tile), cached as a small JSON that a script regenerates and a test keeps equal to the generator;
   then one occupied cell per distinct layout in both galleries (plus the default), named. A `demo.g` / `demo.variants` in a kind's file may add cells but is not needed for the real ones. wp31r's `specs.json` (branch fp/wp31r, runs/wp31r/interface.md) may already hold
   what you need: use it rather than a second source. Include what stands beside the machine in the hive that matters to its look: the floor and ceiling heights of its place, the wall behind it, the stand cell as a marker (switchable).
2. **Service points for more than one layout**: `index.js serviceTarget` turns one static table round the anchor's cell and facing. Allow a function of the device, and a row frame `at: 'ax'` (the model's own origin `g.ax`), so that a point can sit on
   the machine wherever the layout puts it; the unit must be able to reach it from where it stands (the reach rule of the suites), and say in READY.md how.
3. **One arc, two galleries**: `kickAt` and `D.onFx` match the fx's cell against one device only. An optional `also: [[x, y, z], ...]` on an fx for further anchors; the sound and the bolt play once, everybody in both galleries flinches.
4. **Beacons and pick boxes** that follow the layout's height (`g.h`, `g.sp`): the censer hangs at two heights, the drover's hub at 7 m; `beaconOf(dev)` / `pickOf(dev)` hooks or a frame flag, whichever is smaller.
5. **Chunk tiles carry no layout** (`devices.TILE_V2` is False): find out what is still missing before every v2 tile may carry `g` and `lk` from the chunk on, and either finish it or write down exactly what WP-30 must switch (runs/wp30/from_kitc.md).
6. Whatever else the needs.md files name in browser code or the picture tools that no running package owns.

### Rules
- Files: the tools, web/js/hollow/{index,devices,fx}.js and tests, with the smallest hunk that fixes the root; list each in allow.txt with the item. `pads` (biomech.js, bmat.js, devices.js pads), `clip` (poses.js, occupants), `halls` (its own files), wp23
  (chores.js, units), wp27 (the galleries, in repair) work on their own branches: look at their newest commits before each item, keep your hunks apart.
- Draw, program and heap budgets of the suites hold. Read every picture you render. Browser jobs through hrun `browser`, name `kitc`; one kind at a time.
- Commit and list each item in READY.md as soon as it is green; the full client gate once at the end.

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/kitc/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
