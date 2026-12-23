# For everyone
Nothing blocks this package. (After the repair, at factory-next edca05b: 2 is done, most of 6 is done; 7, 8, 9 are new.)
1. (wp31r) `tests/kinds/__init__.py` `Her.set(hope=...)` / `.pin(hope=...)` sets her FEELING of hope; the Murmur's (and the Consoler's?) will FLAG is also called `hope`, so U-W cannot pin it.
2. (panel, WP-04) `panel.apply_effect` gives `ECO.sabotage` no `arg`, so a verb whose effect is `...@deck:0` cuts the device's own deck, not the one chosen.

## 1. Her.set / pin and a will flag named `hope`
File: `tests/kinds/__init__.py`, `Her.set`. Reproduction: `her.pin(hope=1.0); bed.run(5); her.ah.get("hope")` -> 0.0/unset; `her.n.hollow_cm["hope"]` -> 1.0.
Proposed: in `pin()` (and in U-W) a name that is one of the kind's will flags (`KS.field(kind, "mind")["will"].values()`) goes to `ah` first; `feel_hope=` for the feeling.
Workaround: `tests/kinds/murmur.py` writes `her.ah` itself (`_flags`).

## 2. apply_effect without the verb's argument: DONE (kits 0452830). The work-round is out of the module.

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

## 7. kindspec's clean import (kitw 20e7e08; red in test_hollow_registry the moment ANY row with `mind.events` causes is live)
`kindspec._event` does `from ..life.mind import EMOTIONS` while the rows are read, so `import sentient.hollow.kindspec` loads life.mind, life.memory and core.rng: the suite's `clean_import` is red. On factory-next alone it is green
because no live row has events. Proposed: a copy of the names in kindspec (checked against life.mind by the suite, as GAME_HOUR and the others are), or the check of the cause made in the suite.

## 8. U-W "out of the world <flag> is mind.bg's" with two will flags (tests/test_hollow_kind.py `an_hour`, for wp31r)
The woman out of the world carries BOTH constants (silence 0.1 and hope 0.1), the one in the world only the flag under test; and the line is read at the end of the hour, when the silent tenth has spared the far one's voice. Near
and far agree at every moment when both flags are pinned (own check 'one voice out of the world'). Proposed: pin all the kind's flags at their bg values in the bed in the world.

## 9. U5 still takes `getattr(w, "hollow_cm")` for an effect (5 above; `hollow_where` is fixed)

# State after repair 3 (factory-next 90af7d5a)
Done in factory-next, no longer open: 3 (`D.wave`; used), 5 and 9 (U5), 7 (clean import), 8 (both flags pinned), most of 6 (registry, growth, chores, creative, minds2, captive_mind are green with this kind live).

## 6, what is left
- test_hollow_cantor2 F2 "on the live registry": `restless_h` has no gentler rest kind until the Shelf Ward is live. Goes by itself then; or the check leaves out answers whose rest kind is not live yet.

## 10. test_hollow_controls_fuzz `--kinds murmur`: S4 has nothing to judge (for wp21a)
`twin_world` builds a hive without a murmur, so `twin_levers` finds no device of it: "the twin world offers verbs to judge (0: [])" and "I-CARE ... 0 verbs" fail. Proposed: place one device of each kind asked for in `twin_world`,
or print "skip" when the kind is not in it. (With `--kinds tally` on factory-next 5216302c the suite passed.) The care verbs' twins are judged by test_hollow_panel_kind.py, which is green.

## 11. U-W reads across a change of session (for wp31r)
`an_hour` reads the calm line after seven game hours; a session is three. At the change the seat is empty for one 5 s settle in the world and not out of it, and the slow line carries the gap (0.2893 against 0.2647; equal to four places
until 175 s). Work-round: `REACH["U-W"]` keeps one sitting open. Proposed: put her back before the settle, or read the line while the first session lasts.

## 12. The Murmur's sigil (web/js/textures.js, `murmur(sh)`) still draws "a ribbed cowl from the side"
The model has a broad fan of ribs now. The mark still reads (arcs, ribs, horn, vein); a fan of rays from one knot over the horn would be true.
