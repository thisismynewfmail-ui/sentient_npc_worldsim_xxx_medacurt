## For everyone
- A shaft that ends in a round knob: hook it with a `ribBand` claw (tip 0.15) keyed to the same bone; it costs about 100 triangles.
- A smooth dark mass reads as a blob: the same volume as pairs of pointed `ribBand` scutes over a thin core costs about as much and reads at 10 m.
- `KIND.service._` is a trap: it makes every guiding job (`put`, `round`) a named point, so a Keeper's hand goes to it. Name your jobs one by one, `reach` is not a style (`reach_up` is).
- A spec's tile has no `st.on` until something stopped it: `st.on !== false` in frame().
- If the player must see a lock's clue without opening the panel, call `panel.ensure_clues(H, hive, dev)` in `work`.

## tests/test_hollow_safety.py (fails for any live kind with a lock)
- "nothing undeclared ... reaches it" compares `dev["st"]` with a copy taken BEFORE the panel is opened; opening writes `st.clue` (panel.ensure_clues). Nothing was reached here: the only difference is `clue`. Leave `clue` out of the comparison.
- "each refusal is counted ('dynamo','unjam')": devices.REFUSED stops taking new keys at 500 and the walk over more declared verbs fills it first. Clear it between kinds.
## tests/test_hollow_chores.py (fails for any live kind with service rows)
- "the hub's fallback is watched" and "given the near face" run jobs that my kind names a row for (unjam, repair, collect): rowed jobs must be left out. Its check that no hand comes near her passes.
## tests/kinds/__init__.py (wp31r)
- `Bed.meet(["body.blood_loss", ">=", 0.1])` sets the blood to 0.9 of the maximum and reads 0.09999999999999998: never met. My row says "> 0.1" because of it.
- `let_out("transfer")` picks the vine; the runner says "hive_gen2 places no spinneret", but a founded hive has three (runs/d4-spinneret/world_scene.py).
## hive2/deck2.py
- The Mill Gallery's spots list one row first, so with cap 2 to 4 nobody ever faces anybody (a founded hive: x 1380, z 933, 936, 939). Interleave: `((80,13),(85,14),(80,16),(85,17),(80,19),(80,22))[:cap]`; my row's social range must then be 5.5.
## client
- docs/factory-design: the pose table calls the spinneret "reclined"; she stands.
## Pins that any live kind breaks
- test_hollow_minds2 "no factory kind is live yet"; test_hollow_factory_client N-5b (`O["n"] == 40`: 4 more cases a live holding kind); test_hollow_growth U6 "a non-live kind is never grown" (requires that no shell alcove takes a live kind).

# Repair round 1 (factory-next edca05b)
## tests/test_hollow_panel_kind.py
- "loot bobbin never offered": its world warms up 60 clock s and brakes the machine first (care before loot), so no bobbin is ever whole (75 s and more each). With `warm=400` the verb answers ok. Repair: in `world(fill=True)` put one whole piece of each of the row's `tray` goods into `dev["tray"]`.
## tests/test_hollow_registry.py
- "kindspec in a clean interpreter loads nothing of the game": kindspec.py line 958 imports life.mind to check a live row's emotions, so any live kind fails it (d1-throatway, d6-lattice alike). Allow those five modules, or copy EMOTIONS' names as the other shared numbers are.
## tests/test_hollow_creative.py
- "I-ALARM creative" picks a sabotage and gives it no argument: a lock's verb answers "wrong". Pick one without an argument or give the lock's answer.
## for the other draw kinds
- Out of the world a failing body (`sm.failing`) was still drawn from here; nothing in the framework stops it. The other kinds that draw in `bg` should be asked the same.
## chores (transport)
- `KIND.out` is given (the rack's middle). No `in`: it eats only ichor, by its own feed.
