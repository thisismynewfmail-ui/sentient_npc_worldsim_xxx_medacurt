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
