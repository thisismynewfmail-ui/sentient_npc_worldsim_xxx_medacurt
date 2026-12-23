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
