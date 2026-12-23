# KITS: later finds, in the order of their worth (coordinator, 09:58 UTC). The reports named here lie in runs/<id>/needs.md; nearly all were READ, not run: prove first.

A. **One lock for ten niches** (d3-shelfward 1): `Lock(on="slot")` keys epoch, runtime, tries, answer and clue by the lock id only, so every place of a device shares one pattern and one open state. CONTROLS 4.1.3 / integration 2.2 want one lock per
   place. Key them by lock id + slot for a slot lock, give the client a clue per place, keep v1's saved locks valid.
B. **`economy.running(dev)`: any truthy `st["jam"]` stops the machine** (d3-shelfward 2); there `jam` is a mask of niches. Only a kind's plain 0/1 flag may mean "jammed as a whole".
C. **The crown stays on a woman let go by the floor / power / gone / admin** (d1-stepmill): `devices.CROWN_OFF_WITH`. Prove with a floor release out of a crowned kind.
D. **No gate per place** (d2-arbour 1): `Devices.free_slot`, `background.free_slot`, alloc's `D.free` give out any free place; a place with a role of its own (the arbour's healer) needs an optional kind hook `slot_ok(hive, dev, slot, sm)` read by all three.
E. **`kindspec.recovery_for(need, gen=1)`** offers gen-2 recovery kinds to a v1 hive (d2-arbour 3).
F. **`consoler:4` stands in a mirrored alcove** (d5-consoler 1, MEASURED) and the alcove footprints leave out the effigy's cell (2): `hive2/spots.py`. Together with the spinneret's row (item 10): one commit for the generator's places; then the plan fixtures once.
G. **A knowledge key in an effect cannot name its part** (`stale:hands:<skill>`, `stale:lexicon:<town>` = the last hour's words of that town only; d6-mirrorhands 1, d6-lexicon 3).
H. **Her best skill out of the world** (d6-mirrorhands 3): `npcs._summary` mirrors no skills, so the Cantor cannot pick the skilled in a hive nobody is near: mirror her best skill and level (small, saved, old saves load); a DSL path for "her trade is not
   yet in study.hands" (4).
I. **"A fine plate at 0.1 x hands[crafting]"** is nowhere (d6-mirrorhands 2): with the readers of the studies (item 7).
J. **A public `growth.wear(H, hive, dev, amount, why)`** and "a flaw in another device's work" (d6-mirrorhands 6; the Lathe has the same need).
K. **`panel.rekey` from a kind's own `work()`** when a new round begins (d6-mimic 4): say whether it is allowed, make it safe, and say so in READY.md.
L. **A mode named `talk`** makes a captive choose again at every tick (d6-mimic, "For everyone"): `captive_mind._pick_mode` compares the name. Either reserve the name loudly (the validator refuses it) or compare something that is no name.
M. **Foul women in the niches never get back to the Lavage** (d3-lavage 4): look up what ECONOMY / integration say (hygiene < 0.35) and build the way the Cantor sends her (an appointment like the Carousel's "grade").
N. **Fluids at a tray** (d4-bellows): `logistics.put`/`collect` silently ignore haem, ichor and gel. Say so loudly in the validator (a `collect` chore on a fluid without its own fn is an error).
O. `panel_math.IN["arbour"]["cage"]` seems clamped to >= .5 (d2-arbour 5): check the whole IN table for such triples.
P. **`energy` and `mind` gates**: d3-drover tested N2's effect on its own row: use that as one of N2's checks.
Not for you, passed on elsewhere: injuries to the arbour (wp28), the Mask's seat and willingness (wp23), the runner's gaps (wp31r), service frame and beacons (kitc).

## 10:02 UTC: from the builders on the helper machines (their needs.md lie in farm/<id>/needs.md)
Q. **A lock per place at an EMPTY place** (d1-stepmill 1, d2-yoke 1, d3-drover; found independently by three): `panel.lock_state` answers `st: "shut"` there while `_offers_of` offers nothing ("Nobody is held there."): I-GUARD red for every kind with an on-slot lock, the handbook's demo too
   (`runs/devkit/demo/panel/gate.py --only table,offers,browser`). An empty place's lock answers `st: "none"` (tell `kitc` in READY.md: the browser draws a dash and no live control). Same commit as A. **This one is hot: many of the 33 kinds hit it. Do A + Q first.**
R. `devices.lower_end` rounds to 0.1 s, sometimes UP, so a care dial's held_s can rise by 0.05 s and the monitor undoes the act: floor it (d3-drover).
S. **A verb whose argument is chosen live** (d4-bloom 1: a flask; d5-murmur 2: a deck; others: a woman, a town): `ArgSpec.pick(...)` on a plain button sends nothing. Add a `chips` widget: the server sends `[[value, label, on?], ...]` (at most 12, from the pick's own choices,
   dimmed when not offered), the browser sends the verb with the value (kitc draws it). Fuzz it (stale value, value of another place).
T. `cantor.py` (`c["call"]`, ~line 1011) is True for any non-empty `med.calls`: only patterns of strength >= 0.3 answer: `max(calls.values(), default=0) >= 0.3` (d3-carillon).
U. `tests/test_hollow_minds2.py` M4 asserts that NO factory kind is live: the first live kind turns it red (d4-thorn). Let it check the live kinds' rows the way it checks v1's (hold.m of every live kind among the documented modes), the stubs' only for emptiness.
V. The Lavage promises "a ward's miasma down" and the Shelf Ward makes miasma (`pr.mia`, integration 2.2 / 2.4 of `shelfward`): nothing reads or lowers it. Give it one home: `hive["eco"]`'s ward value (`eco_signal`, your item) that the Shelf Ward's kind raises by foul
   occupants and a Lavage pass or a Censer's haze lowers; read by the Cantor's lavage appointments (M). Write the two calls down in READY.md for d3-shelfward, d3-lavage and d5-censer.
