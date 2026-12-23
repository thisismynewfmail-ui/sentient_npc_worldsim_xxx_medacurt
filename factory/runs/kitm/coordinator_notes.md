# Coordinator notes: KITM All thirty-three together: the shared suites with every kind live (coordinator package; there is NO plan section for it)

## Where you stand
Base `factory-next`. Read first: `runs/kits/coordinator_notes.md` ("Your base", "Rules", "Common": all binding for you too, with your own package name), plan 2.0, 4.1, 4.3 and 4.4 (the gates), `runs/devkit/LESSONS.md` and the chapters of the handbook.
The shared suites were written while the hive had fourteen kinds. Now 32 of the 33 new ones have code (branches `wip/d*`, `origin/claude/bold-tesla-5qkxg2-wip/d*`); on Dec 23 10:29 UTC all of them merged into the preview without one conflict, and a large hive builds all 244 machines. Every builder reports the same reds that
are not his: suites that count on "no factory kind is live yet". And nobody has yet looked at all of them TOGETHER. That is you.

## Your brief
A. **A trial tree of your own**: a detached worktree (`.claude/worktrees/live`, outside your package's branch): `factory-next`, then `git merge --no-ff` of every `refs/remotes/wip/d*` that has code, and `live=True` in every row that still says False (in this tree only; plan: a row goes live with its own package). Never push it; make it
   again when the branches moved. All your measuring happens there; all your commits go on `fp/kitm`, and must be green on plain `factory-next` as well as in the trial tree.
B. **The shared suites say the truth however many kinds are live.** Known so far (first prove, then fix the suite, never a kind; a real fault of a kind goes to its folder as `runs/<id>/from_kitm.md` and into your report):
   1. `test_hollow_minds2.py` M4 "no factory kind is live yet": check the live kinds' rows the way it checks v1's; the stubs only for emptiness.
   2. `test_hollow_captive_mind.py` `scen()`: a mode only the machine's own process brings about is never reached (thorn's fever, mindseye.flaw / .strain, murmur's hoarse): let a kind's test module give the cause (`scene = {"fever": fn}`), so that no later kind has to touch the suite.
   3. `test_hollow_controls_fuzz.py --kinds <key>`: F-8's two stand-in dials (`tk_lab`, `tk_ward`) must be in the run whatever the filter; "I-PREFIX ran on 0 prefixes" must not be red for a kind without a release sequence. (S4's `ECO._fail` is repaired on fp/wp21a.)
   4. `test_hollow_framework2.py`: "a stand-in kind's bodies sit on its spec's slot cells: 0 bodies, 0 devices".
   5. `test_hollow_cantor2.py` F2 ("on the live registry") and A12 (3.0 ms: a wall-clock limit on a loaded machine; make every such bound a share of a fixed piece of work measured in the same run, as test_hollow_registry.py does since 3da8272; the same for test_hollow_economy.py's 3 s and the frame budget of
      test_hollow_factory_client.py) - without losing the real limit: measure the true cost with 47 live kinds in CPU time and say it.
   6. `test_hollow_factory_client.py`: the heap bound (256 bytes a frame for all kinds) is at 224 with stubs only: a bound a kind, not one for all.
   7. `test_hollow_chores.py` section K (fp/wp23, fp/wp26): written when no kind had a service table: a named point is judged as a named point.
   8. `test_hollow_people.py`: the neutral-pose envelope (G9) covers every REGISTERED pose, not only v1's, and the poses' own `checks` are asserted, not printed (`runs/devkit/demo/look/check_pose.py` holds the gate; `runs/devkit/06_look.md`). `check_fit.py`'s "nothing of the machine inside her body or through her skirt"
      belongs into the suites the same way, over every kind and seat.
   9. The plan's per-kind flags (plan.md:988-994) do not exist in test_hollow_people.py, test_hollow_factory_client.py, test_hollow_shaders.py; `tools/hollow_people_gallery.mjs` reads `--kinds` and ignores it: build them (`--kind <key>`): eight machines need them for the definition of done.
   10. `test_hollow_economy.py` STANDINS registers a stand-in under the key `galvanic` before `captive_mind` is imported: `load_klines` raises four times once the real one has words: a `sx_` key, and look through every suite for stand-ins with a real kind's name (`orrery` in the panel suite: kitp).
   11. `test_hollow_safety.py`: "nothing undeclared reaches it" compares `dev["st"]` with a copy from before the panel was opened; opening writes `st.clue`: leave `clue` out. (The cap of `REFUSED`: kitd.)
   12. `test_hollow_factory_client.py`: N-5b's `server_geometry` must take `g` from `Devices.geometry` with the row (the Carousel's `wheel`); `ax` for any kind with several places. `test_hollow_shaders.py` "every kind covers pixels" stands every kind 4 m from the next: hide the others while one is measured.
   13. `test_hollow_creative.py` "I-ALARM creative" presses the first offered sabotage without its argument and `free` without the sequence's first step: send the first allowed argument, follow the sequence. `test_hollow_growth.py` U6 takes a live alcove kind for a shell.
   14. `test_hollow_captive_mind.py` `sec_modes`: modes only a second place, a pair or a neighbour can bring (galvanic `share`, arbour `tend`, yoke's seven): from tests/kinds/<key>.py `REACH`.
C. **The whole light and heavy gate on the trial tree** (`plan/gate.sh`, KINDS = all): triage every red: the suite's expectation (yours), a kind's fault (its folder), shared code (kits / kitd / kitp / kitc / integ: `runs/<id>/from_kitm.md`), with a reproduction each.
D. **What only shows when all are there** - measure and write it down (`runs/kitm/together.md`, with numbers and the kinds responsible), propose, do not tune (Z1 tunes): the economy of a small, a medium and a large hive of each doctrine with every kind live over 6 game days (does it settle, which lines starve, which kinds never get a woman
   or never run, is any machine always first or always last); the Cantor's staffing over 47 kinds; the server's tick with the player inside a large hive (p50, p95, max in CPU ms) and three hives near; the size of the plan message and of a device's state; the browser's draw calls, triangles, textures and frame time in the densest hall
   (all machines of it on), and the memory of the client after walking all three decks.
E. **Commit and hand over in steps**: one line each in `runs/kitm/READY.md` (`<item> <sha> <what>`). Items 1-4, 8 and 9 first: they block the builders.

Files: the suites named above, tests/hollowstand.py, tests/kinds/__init__.py only by arrangement with wp31r (its branch is fp/wp31r: look before you touch), tools/hollow_people_gallery.mjs; no game code (findings go to the owners).

## Added 11:00 UTC
- `test_hollow_captive_mind.py` `scen()`: `fever` (thorn: `b.temp = 38.5`), `strain` (lattice), `fear` as `panic` (ignition), `hoarse` (murmur: `med["hoarse"] = .55`): take the scene from tests/kinds/<key>.py `REACH`, do not write a table of 33.
- `test_hollow_registry.py`: `cantor._rested's limits == rested(med, CROWNED)` supposes every crowned kind has the loom's entry gate (the Stair's is strain < .25, energy > .7); `dump()` against the tool: the test's own side masks the factory kinds, the tool does not.
- `test_hollow_castes2.py` (fp/wp23, when merged): its generated `collect` check opens for `voices`, which no belt takes (Consoler); `cut` / `grow` need `REACH["chore:<job>"]` (Bloom).
- `hive2/deck2.py`: the Mill Gallery's spots fill one row first, so with a cap of 2 to 4 no two Spinnerets ever face each other: interleave `((80,13),(85,14),(80,16),(85,17),(80,19),(80,22))[:cap]` (d4-spinneret; check nav and the generator suites; tell its builder that the social range is then 5.5).

## 11:13 UTC: merged into factory-next: everything up to c13bbeb (as 4fbbcbe). Thank you
- test_hollow_minds2.py: your `main_kinds` and kitw's sections G stand side by side. After each finished item: push to `wip/kitm` and add the line to `runs/kitm/READY.md`: the watcher looks there.
