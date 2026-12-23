# d2-palate: what other packages need to change

1. **sentient/hollow/kindspec.py:958** (registry suite, "kindspec in a clean interpreter loads nothing of the game but its
   rows"): `from ..life.mind import EMOTIONS` runs as soon as a live row has mind events, so the first live kind breaks the
   check. Clean factory-next passes; the same tree with palate live fails. Carry the names in kindspec, or allow the modules.
2. **tests/test_hollow_kind.py U-W** (wp31r): "out of the world" has every flag at mind.bg, but the in-world twin pins only the
   flag under test and leaves the others at 0. palate's `refuse` (0.15) and `feign` (0.05) act on one product, so `feign`
   misses by 9 %. With the others pinned at bg it passes: 0.01736 against 0.01702 (private copy of the runner).
3. **tests/test_hollow_chores.py** "the hub's fallback": counts every kind with a named service table (18 with palate).
4. **tests/test_hollow_growth.py U6** "a non-live kind is never grown": written for no live factory kind (last run before the
   final merge).
5. **tests/test_hollow_ground.py days**: one seed, and its loom mark (14.8 looks) lies at the ten-seed mean (13 to 17) with
   or without palate, so any new live kind can tip it. Its bank check fails on clean factory-next too. Judge several seeds.
6. **tests/test_hollow_aliens.py**: not repeatable at one seed. Clean factory-next failed twice in two runs at edca05be.
7. **Devices.geometry / devices.js TILE_V2** (kits, kitc): `g.ax` is the gut's centre; the model must stand at its anchor.
   Leave `ax` out for `palate` before TILE_V2 turns on (tests/kinds/palate.py fails until then, on purpose).
8. **alloc.wants**: a kind is wanted by the hive's need for its first product. The Palate makes gel without a taster, so the
   hive seats women for gel they do not add. An idle gut now rests; a working one still draws them for gel, not for gel_q.
9. The feeding side: home gel hushing the women fed with it, and gel_q lowering refused meals, are read by nothing yet.
10. A wrong lock answer has no noise hook.
11. docs/hollow.md's tables need tools/hollow_docs.py run at the wave's close.
