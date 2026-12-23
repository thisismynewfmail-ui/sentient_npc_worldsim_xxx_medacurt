# Coordinator notes: KITS The devices' shared ground, server side (coordinator package)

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
THERE IS NO PLAN SECTION FOR THIS PACKAGE. Thirty-three device builders work on eight other machines right now, each allowed to touch only its own seven files. Their first readers found faults and gaps in the shared
server code that every one of them would trip over or have to work round. You fix them at the root, in small separate commits, fast (the most blocking first), so that the coordinator can merge your branch into
`factory-next` step by step while you go on. Write `runs/kits/READY.md`: one line per finished item (`<item> <commit> <what a device builder now can rely on>`); the coordinator watches it.

Sources (read them: they hold file:line, reasoning, proposed fixes): `runs/wp30/needs.md` (N1, N2 with working monkeypatches in `F/out/wp30/fixes.py`), `runs/d*/needs.md` and the "Findings"/"Traps" sections of `runs/d*/notes.md`,
`runs/devkit/LESSONS.md` ("Framework facts"), and `runs/kits/more_from_coordinator.md` when it exists (later finds; look again before each new item). Nearly all of them were READ, not run: first prove each with a
failing check, then fix, then the check stays in the suite. If a report is wrong, say so in READY.md with the evidence: that helps the builders just as much.

### In this order
1. **N1**: `cantor._devices_snap` / `_dev_usable` read a published `st["on"] == False` as "switched off", so a loom, memory loom, echo (and every new kind whose `st0` starts `on: False`) is never offered a woman. (`runs/wp30/needs.md`)
2. **N2**: entry gates with `body.*` / `mind.*` clauses are False for a woman out of the world, so in a hive nobody is near the wheel and the looms are never staffed and the power dies within days. Waive those clauses for the entry rule only,
   never for exits. Prove it on a small, a medium and an archive hive over 4 game days without a player near.
3. **The player's chosen argument is lost on the way to a sabotage effect**: `panel._effect` -> `apply_effect` -> `economy.sabotage(..., arg=None)`: an effect like `line_zero:calm@deck:0` always hits the device's own deck. (d5-murmur)
4. **`ECO.resume` adds `st["on"] = True`** to kinds whose row has no such key. (d5-ganglion; check that no v1 kind relies on it)
5. **An exception in a kind's economy hook (`eco_units`, `eco_reach`, ...) is swallowed** and reads as "makes nothing": report it loudly once per kind and message (the server log, and a counter the suites read as an error), keep the game running.
6. **Tap and phrase verbs** never reach the kind's `do_<verb>` (`panel._effect` returns after `ah["tap_ev"]`). Decide the clean contract: the kind's `do_<verb>`, when it defines one, is called too, under the same throttle, after `tap_ev` is set.
   See that no v1 kind changes.
7. **Studies**: nothing decays `eco["study"]` and almost nobody reads it. ECONOMY 2.2's table "Knowledge" (design/economy_minds.md, line 221 on) gives every key's decay per game day and its readers. Build both: the decay in the settle, one table,
   exact in closed form for any step length (U8), kinds never decay themselves (tell the builders in READY.md: this is the one thing that changes for them); and the readers it names: the Mask's tell and slips, a town's suspicion growth, lure
   willingness and odds, raid odds, the Reapers' freeze threshold and lash reach, body kinds' yields, looms' and menders' hands, gel refusal. Readers that lie in files a running package owns (castes: WP-23; recovery: WP-28, see their allow.txt)
   go into that package's folder as `runs/<id>/from_kits.md` with the exact hunk you propose.
8. **The nerve line hears only strain and nothing out of the world** (d5-ganglion S1): an optional kind hook `eco_signal(hive, dev, occ)` 0..1 a relay, None = left out of the mean; without it today's rule.
9. **The launch does not ask the spire** (d5-ignition 1, 2): before `cantor._launch_plan` and `ECO.black_start` draw the charge, ask every running device whose kind defines `may_arc(H, hive, dev, now)`; a no = try again at the next beat. And
   `eff_shed`: a kind with a row flag (or hook) is not shed while a launch is planned within 6 gh.
10. **The Mill Gallery's facing row never gets a spinneret** (d4-spinneret): interleave the spots in `hive2/deck2.py`. Check every generator proof, plan fixtures, capacities and pinned positions (tests/data/plan_meta_small.json, the registry model), and
    tell wp31s/wp31r (runs/<id>/from_kits.md) if their data must be regenerated.
11. **Hoard by identity**: a public `logistics` function that takes or routes the oldest UNSORTED things (d6-lexicon), and chores whose `needs` name `hoard` can be met.
12. **Neighbours by slot number**: `social._groups`' "row" channel pairs slot +-1; the galley's benches are interleaved (real neighbours are +-2; +-1 sits across the keel). Pair by the real distance between the places (`body_at`), as in the world. (d1-galley)
13. Whatever else the needs.md files name in server code that no running package owns.

For WP-23 (not you): the crowns' grip x (0.7 + 0.3 nerve), `cm["scream_heard"]`: the coordinator has passed them on.

### Rules
- Files: whatever under sentient/hollow and tests an item needs, with the smallest hunk that fixes the root; list each in allow.txt with the item. `integ` (fp/integ: background.py, economy.py, beat2.py), wp22's verifier (cantor.py, alloc.py), wp21a (panel.py) and
  wp24 (social.py, captive_mind.py) work on some of the same files on their own branches: look at their newest commits before each item (`git log fp/integ`), keep your hunks apart from theirs, and never reformat.
- Every item: a check that failed before; the framework suites it touches; `tests/hivetwin.py --self-test`; the background equality (near = far). Commit and list it in READY.md as soon as it is green: do not wait for the others.
- Suites only through hrun, name `kits`. The full light + heavy gate once at the end.
- Behaviour must stay organic: a hive nobody watches lives the same life. The economy's balance is tuned later (Z1): change no rates.

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/kits/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
