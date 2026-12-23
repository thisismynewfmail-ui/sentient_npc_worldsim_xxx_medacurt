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
