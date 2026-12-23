# WAYS1: where the ways run (geometry), the Marshalling Yard, the placements

## Read first
1. `F/design/transport.md` (F = /tmp/claude-0/s/700943689241/scratchpad/factory): the binding design of the whole transport system ("the Ways"). There is no section in plan.md for it: that file is your plan section. The
   owner asked for it in capitals on Dec 23; read the quotation at its head and measure your work by it.
2. `F/design/decisions.md` (content boundaries: they override everything), `F/runs/devkit/LESSONS.md` (what sixty builders found out; the numbers after 128 say what is new in factory-next).
3. The parts of `F/design/layout.md`, `economy_minds.md` 2.8, `client_arch.md` 3 and 8 that your part touches.
Where the design and the code disagree on a detail, find the best solution yourself, say so in your report and in `F/runs/<your id>/interface.md`; do not stop to ask. The exact field and function names of design section 3 and
10 are a contract between five packages that are built at the same time: keep them; when you must change one, write it at the TOP of your `interface.md` the same minute (the others read it).
Base: `factory-next` (edca05b or newer; NOT 4d83f02, b7de72e, f8acb99). Run owncheck with --base factory-next. Commit early, signed. `F/runs/<your id>/READY.md`: one line per finished, green, signed commit that may be merged.

## Your job: design sections 3.1, 3.2, 4, 5 and the placements of section 6 and 7 (two agents' worth of work: go step by step, deliver each step)
Files yours: `sentient/hollow/ways_path.py` (new), `sentient/hollow/hive2/ways.py` (new), `sentient/hollow/hive2/yard.py` (new), `tests/test_hollow_ways.py` (new), `tests/ways_vectors.json` (new), hunks in `hive_gen2.py` (call order, plan field),
`hive2/{table,spots,graph,people,build,deck1,deck2,deck3,__init__}.py`, `manager.py` (plan_msg only), `tools/hive_plans.py`, and the pins of tests/test_hive_gen2.py, test_hollow_route.py, test_hollow_decks.py that your additions move (never weaken a rule).

**Step 1, within the first 40 minutes: the fixture.** `ways_path.py` with fillet / at / speed / metres / mix32 / slot and `tests/ways_vectors.json`; `hive2/ways.py` with the rings of decks 2 and 3 and one honest loop in every hall design section 4 names (no yard yet), clear by the rules of 3.1 as far
as you have proved them; write `F/runs/ways1/fixture_small.json`, `_medium.json`, `_large.json` (the plan message as the browser gets it, seed 1234, harvest, with `ways` in world coordinates; plus the same list in local coordinates under `local_ways`) and `F/runs/ways1/FIXTURE_READY`. The browser packages (ways3, ways4) and
the team that is building the halls' vaults, ribs and arcades (F/runs/halls/shared.md: B, C) wait for it: their architecture must leave the racks' swept volume free. Say in shared.md, in one short paragraph at its end, what they must keep clear and where the numbers are.
A plan for a quick start without building a whole hive: F/out/halls-t/data/{small,medium,large}/meta.json hold real plan messages (rooms, tubes, devices) and chunks.bin / keep.json the cells.
**Step 2: every way of section 4** for the three sizes and five doctrines, stations at every producing and eating device (from the kindspec rows' tray / makes / eats; the station's `p` is over the device's tray side; `arm` by the kind), rock stretches, hatches, mixes; the clearance and headroom proofs in the test. Be inventive: levels
crossing, a way that dives through a hatch and comes out one hall further at another height, a loop round a pillar: complex, but every metre provable.
**Step 3: the Marshalling Yard** (section 5) as a room of the generator with floor, gallery, bridges, inner stair, corridors, nav, lights, spawn, patrols, posts, zones, room title, growth slots, and its ways on four levels.
**Step 4: the placements** of the nine kinds (table.py: a WORKS table of its own beside the 33, counts per size as in section 6; spots; consoles; `fp`; growth slots), behind the stubs of package ways0 (branch fp/ways0; until it is merged guard by B.bid's existence).
Each step: commit, test, READY.md. Existing rooms, devices and tubes stay cell for cell the same (prove it: the same plan without your additions).
**Speed**: a plan may take at most 10 % longer to build; the test suite for all 15 size x doctrine plans must share the plan cache of tests/test_hive_gen2.py if it has one. The machine is very full (load 45): build plans rarely, in the light lane, one size at a time; work on dumped plans (pickle your own) as much as you can.


**NEWEST (binding): read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/from_coordinator.md` too: the ring rails have new numbers.**
