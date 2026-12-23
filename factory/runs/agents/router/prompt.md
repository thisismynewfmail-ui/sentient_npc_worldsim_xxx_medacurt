# router: reads every builder's needs.md, checks each finding against the code and writes it to its owner (runs/<package>/needs_routed.md)

Worktree: none of its own. The first instruction, word for word:

You sort and route open findings for a large build (a voxel NPC world simulation, "the Hollow" factory). You change NO code. Work only by reading files and by writing the routing files named below.

Folders: F=/tmp/claude-0/s/700943689241/scratchpad/factory ; repo preview tree NX=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next (read only). Never `cd` into a worktree in a way that changes the session's folder (use absolute paths, `git -C`). Machine is overloaded: no tests, no builds, only reading (grep/sed/cat) and short python.

INPUT: every `$F/farm/*/needs.md` (33 device packages d1..d6; many exist, some are missing) and every `$F/runs/*/needs.md`. Also read `$F/runs/devkit/LESSONS.md` (rules 1-136: many needs are answered there already), and the notes the owners already have, so that you do not repeat what they know:
 - kits (economy, cantor allocator, logistics, chores; server shared repairs): $F/runs/kits/*.md
 - kitc (browser shared repairs: devices.js, bmat, biomech, conduits, decks, poses): $F/runs/kitc/*.md
 - kitp (panel engine: panel.py, devpanel.js, widgets.js): $F/runs/kitp/*.md
 - kitd (devices.py engine, background, vital floor, safety): $F/runs/kitd/*.md
 - kitm (minds: captive_mind.py, klines loader, hollow_minds2, factory_client test): $F/runs/kitm/*.md
 - kitw (world/ambient/social/voices): $F/runs/kitw/*.md
 - wp31r (tests/test_hollow_kind.py runner, devkit gate.py, dump_kindspec): $F/runs/wp31r/*.md
 - wp31s (sigils, tools/hollow_docs.py, scaffolding): $F/runs/wp31s/*.md
 - wp30 (integration of v2 into the live game, manager.py, hooks): $F/runs/wp30/*.md
 - wp23 (castes, Drones/Keepers/Wrights walking and working), wp28 (balance / long runs), wp10b (gullet, belts), wp18 (conduits.js), wp19 (standins/crowd), wp16/wp24/wp25/wp26/wp27 etc: only if a need clearly names their file.
The owner is the one whose file must change. For each need check in $NX (grep the file and function it names) whether it is ALREADY fixed there (factory-next is at edca05b or later); drop what is fixed, drop what only concerns the writer's own package, merge duplicates of several writers into one entry naming all writers.

OUTPUT, for every owner with at least one open need: `$F/runs/<owner>/needs_routed.md` (overwrite if you wrote it before), at most ~120 lines each, ordered: SAFETY first (anything where a body can die, a minor or a pregnant woman could be taken, clothing, privacy), then BUG, then SPEED, then WISH. Each entry: a one-line title; who reports it (package names, file of the need); the exact file:line in the tree today; how to see it (the command or the snippet of the reporter, shortened); the proposed cure. Quote numbers exactly. Do not soften or exaggerate; if a need looks wrong when you read the code, say so and why under "doubtful".
Known urgent ones to place first: d2-vigil needs.md 1 (the vital floor does not see heat: `devices.lethal_step`: a body step up to 476 clock seconds long went 37.2 -> 41.2 and past 43 `Body.tick` returned "death"; owner kitd, SAFETY); d6-lexicon (logistics.take "hoard" hands out the oldest = the sorted bait; `economy.stock_of(hive,"hoard")` always 0; owner kits); d6-mirrorhands (`Devices._power` in web/js/hollow/devices.js never looks at `st.on`; kitc); d2-yoke (`panel.lock_state` on an empty slot answers "shut"; kitp); d1-galley (`Kind.vals` budget; kitp/kitd); d3-drover (`devices.lower_end` rounds up; kitd); d4-orrery (`economy.LOOT["haem_flask"]`; staffing of the looms; kits); d1-galvanic (tests/test_hollow_economy.py stands in for `galvanic`; kits or kitm); d2-somnarium (`KIND.origin` of kinds with several places); d3-lavage (cantor NOTE_KEYS `washed`; kits).

Also write `$F/runs/coord/needs_index.md`: a table of ALL needs read: package, number, one-line title, owner, state (open / fixed in factory-next / own package / doubtful / answered by LESSON n).

Finally answer me with at most 40 lines: per owner the number of open entries and the titles of the SAFETY and BUG ones; and any decision that only the coordinator can make (e.g. two packages wanting opposite things, the staffing of the looms).
