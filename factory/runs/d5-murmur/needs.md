# For everyone
Nothing blocks this package. Two small asks, each worked round visibly:
1. (wp31r) `tests/kinds/__init__.py` `Her.set(hope=...)` / `.pin(hope=...)` sets her FEELING of hope; the Murmur's (and the Consoler's?) will FLAG is also called `hope`, so U-W cannot pin it.
2. (panel, WP-04) `panel.apply_effect` gives `ECO.sabotage` no `arg`, so a verb whose effect is `...@deck:0` cuts the device's own deck, not the one chosen.

## 1. Her.set / pin and a will flag named `hope`
File: `tests/kinds/__init__.py`, `Her.set`. Reproduction: `her.pin(hope=1.0); bed.run(5); her.ah.get("hope")` -> 0.0/unset; `her.n.hollow_cm["hope"]` -> 1.0.
Proposed: in `pin()` (and in U-W) a name that is one of the kind's will flags (`KS.field(kind, "mind")["will"].values()`) goes to `ah` first; `feel_hope=` for the feeling.
Workaround: `tests/kinds/murmur.py` writes `her.ah` itself (`_flags`).

## 2. apply_effect without the verb's argument
File: `sentient/hollow/panel.py`, `apply_effect(H, hive, dev, key, by)` and its call in `_effect`. `economy.sabotage(..., arg=)` takes it already ("the Murmur's vein").
Proposed: `apply_effect(H, hive, dev, vb.effect, by, arg=arg)` -> `eco.sabotage(H, hive, dev, key, by, arg=arg)`.
Workaround: the verb `cut` declares no `effect=`; `Murmur.do_cut` calls `ECO.sabotage(..., arg=deck)` itself, and the module writes `effects["cut"]` into the row after registration so that readers of the row see it. The sabotage record therefore has `fx: None`.

## 3. `Conduits` has no `front('speak', point, speed)` (web/js/hollow/conduits.js)
The CLIENT row asks the horn to send a wave down the deck's conduits. `conduits.front` is a per-deck array of numbers; there is no such call.
Work-round: the front runs horn, pipe and the three veins of the machine itself and ends at the wall. Proposed: `conduits.wave(deck, x, y, z, speed)`, called by the kind on a new `st.ph` when the vein is whole.

## 4. An entry rule cannot tell "out of the world" from "in the world, held by nothing" (kindspec DSL)
`["ah.t","==",0.0]` is true for both, so the far branch of an `any` also admits a frightened but steady woman standing loose in the world. Harmless here (the grades still choose), but a path such as `world` (0/1) would say it.

## 5. The per-kind runner reads names of fields as effects (tests/test_hollow_kind.py U5, `fx_names`; fp/wp31r at 7f61f73)
For everyone whose mind hook names a place or reads a listener's hope: `hollow_where` (n.d) and `hollow_cm` (the mind's record) match `hollow_[a-z0-9_]+` and are taken for fx "never sent". The Lung's module has
the first too. Proposed: add both to `FRAMEWORK_FX`, or take only the strings passed as `kind` to a broadcast.

## 6. Suites that count on no factory kind being live (each red the moment any kind goes live)
- tests/test_hollow_minds2.py "no factory kind is live yet"
- tests/test_hollow_registry.py: `kspec.KINDS: the 14`, `live_kinds(): the 14`, `doctrine_wants` (10 more are red on factory-next without me)
- tests/test_hollow_factory_client.py N-5b: `O["n"] == 40` (44 with one more kind, nothing moved)
- tests/test_hollow_cantor2.py F2 "on the live registry": `restless_h` has no gentler rest kind until shelfward is live
- tests/test_hollow_captive_mind.py "every mode reached": its `scen` has no way to bring on `hoarse` (needs `med["hoarse"] = 0.55`). The per-kind runner reaches all seven modes by her own scores.
- tests/test_hollow_chores.py section K was written when "no kind has a service table yet": it wants a kind's named service point to be watched (`Bd["named"] == 0`) and measures a hand at that point against
  the pick boxes. A kind with a `service` row (murmur, inmost, yoke) should be left out of ways 1 and 2. The hand's distance from her body, checked in the same section, is fine.
- tests/test_hollow_creative.py "I-ALARM creative": it presses the first offered sabotage without its argument (`cut` takes a deck) and `free` without the sequence's first step (`cowl`). It should send
  `ao`'s first allowed argument and follow the release sequence.
- tests/test_hollow_growth.py U6 "a non-live kind is never grown": it takes the murmur's alcove for a shell of kinds that are not live.
