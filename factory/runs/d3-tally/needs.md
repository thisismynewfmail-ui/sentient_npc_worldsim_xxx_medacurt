# For everyone
- A kind drawn from `S.g` shapes must be registered with `@register @from_spec`: without `from_spec` a fixture keeps Kind's default place and the panel shows a held woman.
- The session scratchpad of a helper machine is shared by its builders: work in a directory named after your package (two of us both used `scratchpad/tree`).
- An open membrane sheet (`webbing` with membF) is drawn from one side only: `flip: true` turns it to the visitor.
- A game hour (`life.memory.GAME_HOUR`) is 50 clock seconds: a wait of one is short.
- Import `sentient.hollow.devices` before any `dev_<key>`: a kind's module imported first ends in a circular import and every kind fails to load.
- Close a chore even when nothing is left to do: `read_rounds` must return True on a stale list, or test_hollow_castes2 finds the chore open.
- Fill `verbs` and `effects` in the row by hand (they must equal what the panel table compiles to): test_hollow_registry's dump reads the row alone, without devices.
- `s.entities.drop(...)` puts an item in the world; a far hive's work beat is seldom, so drive `H.devices.work` in a world scene.

# Requests
1. `docs/factory-design/design/client_arch.md` 6.2: the drum centred at z 1.1 with r 0.85 stands 0.45 m in the count-room's wall (`tally_room` ends at z 62, 1.5 m behind the anchor). Mine is centred at z 0.42.
2. `tests/test_hollow_controls_fuzz.py:994` (S4) calls `ECO._fail`, which `sentient/hollow/economy.py` on factory-next f43b66c does not have (AttributeError). Another package's; not touched.
3. tests/test_hollow_registry.py: `live_kinds(): the 14` hard-codes 14 live kinds, so it fails with the first factory kind set live (tally); please make it ask for the v1 kinds among the live ones. 10 more failures on factory-next 4bf2378 itself, since the 33 stubs came in (v1 row counts, capacity, the word scan on "Grading Carousel" ...). wp31s / the registry's owner.
4. tests/test_hollow_factory_client.py: `arbour`'s pose is not in HOLD_KINDS (on factory-next too). tests/test_hollow_framework2.py: the stand-in kind's body_at check has 0 bodies (on factory-next too).
5. tests/test_hollow_people.py: registry_run.mjs cannot resolve a module in Node (on factory-next 4bf2378 too).
6. tests/test_hollow_cantor2.py A12: a decision over 47 kinds takes 3.1 to 3.9 ms against 3.0 ms here (3.15 ms on factory-next). Not the tally's; the registry grew.
7. The runner (fp/wp31r) had no `--world` yet and castes2 (fp/wp23) is unmerged: both were run in a private tree. Run them again when they are in factory-next.

## Added by the repair
(Items 3 and 5 above are settled: both suites pass with factory-next d6a9bea.)
8. **`web/js/hollow/devices.js` (`_updateDev`)**: a broken device gets no `frame()`, so every light a kind eases there stays as it was while `dev.glowK` sinks. The tally sinks its own from `v.halos.onBeforeRender` (marked "until devices.js darkens what stands broken"). Better once for all: when `dev.gBroken`, ease each `dv.uI` and `dv.uInner` of the body to 0.1 with `glowStep`. Then those lines in kind_tally.js can go.
9. **`web/js/hollow/widgets.js` (tones)**: the finder's dot has no violet and no dark, so an asleep woman's dot looks green and a dark vial's looks amber-orange. The tally says the state in words on the row's own line. Two more tones (asleep, unheard) would settle it.
10. **`sentient/hollow/ambient.py:188`**: a sight is listed only when somebody is in the machine (`any(dev["occ"])`), so no fixture is ever one, and the lines and thoughts under `sight.tally` (klines/tally.py) can never be said. Wanted: a machine with `slots` 0 counts as a sight when it is on, with a memory text of its own ("what it does to the women held in it" is wrong for it).
11. **`sentient/hollow/manager.py:1369` (`escaped`)**: raises the hive's alarm by 0.2 also when a hidden (creative) player freed her. The tally itself is silent now.
12. **fp/wp31r, `tests/kinds/__init__.py`, `Panel.find`**: each Panel opens a connection of its own and never sends `hdev_find`, so a verb offered on find rows (`dim`, `silence`; anybody else's `acts`) counts as "offered in no state" in U6. A patch that sends it is in `runs/d3-tally/runner_find.patch.py`; with it tally passes.
13. **fp/wp31r d01ac2e, `do_chore` without chores.py**: calls the kind's own `service` alone, while chores.py (fp/wp23) always does the common service as well. A kind whose `service` is True only when it had something to free (tally, tangled) fails "service: open, and its wright cannot do it" until wp23 is in. With fp/wp23's files it passes.
14. **Nobody reads `dev_tally.rounds()` yet** outside the kind: the amber rounds (a bowl, warmth, a cleansing, a walk) are listed, called and logged, and wait on the Keepers' package to act on them.

## Added by repair round 2
(With factory-next edca05be items 8, 10 and 12 are settled and the work-round of 8 is out of kind_tally.js; 13 no longer shows there. 9, 11 and 14 stand.)
15. **`sentient/sim/session.py` `_m_creative`** (the `elif not on and p.gamemode == "creative":` branch), or whoever owns the hidden player (F-6): the drum notes "the player is hidden" on the hive's beats (1 clock second near, 20 far). A player who goes into creative mode, frees a banded woman and is back in survival before the next beat is not seen, and her vial is cried out later. Reproduction: runs/d3-tally/verify/rv2/attack.py, A1 "no-beat". Fix: just before `p.gamemode = "survival"`, for every hive and each of its `tally` devices call `sentient.hollow.dev_tally.note_hidden(H, hive, dev)` (it exists, stamps the moment and the lone bands; guard it with errors.report). Then the sentence "One gap is left" on docs/hollow-kinds/tally.md can go.
16. For everyone with several states: `run.py`'s heap line in `demo.st2`: a frame() that reads `dev.st` / `dev.cfg` all over is thrown back to V8's interpreter by every tile of a new shape and every branch taken for the first time. What took the tally from 1,460 to 1 byte a frame: one small `state()` copies the tile into an Int32Array, the rest reads that; no arithmetic on a value that can be a whole 0 (add 1e-4); `Math.max/min` for rare branches; pass `f`, never `f.dt`.
17. **`tests/test_hollow_panel_kind.py`** (new in factory-next, fp/kitp): 3 failures for tally that are the scene's, not the kind's. `world()` writes a census row with `nid` None for a machine that holds nobody, so nobody can be found ("dim / silence never offered"); `sec_care` builds a device of its own but `twin_levers` picks the hive's first one of a kind without occupants, and the filter then leaves 0. Patch: runs/d3-tally/panel_kind_fixture.patch.py (argv 1: the suite's file). With it: all ok, dim and silence answered, a creative player's three sabotages silent, I-CARE on 2 verbs.
