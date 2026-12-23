# Murmur Conduit: design

**Idea.** The hive uses a kind voice as a sedative. The machine does not hurt the woman in it; it makes her useful against the others. Its horror is that it works, and that she hears it working.

**One chain, one number each** (dev_murmur.py header): her will -> `voice()` -> the ledger's `calm` per deck (`eco_units`, the cut is the economy's own hold) -> phrases (`st.ph`) -> each listener's fear and hope
-> rumour, answer, soothe -> her mind -> her will. Closed form: `wear()` over `spans()`; tick, bg and the panel's exposure all use it.

**Deviations from the spec tables, each with its reason**
- Calm factor for hope is 0.625, which makes R1's "0.4" and "-0.25 at full hope" the same number.
- Modes `listen` and the common `panic`/`despair` added; events answer, soothe, crack, hush, drink, hold.
- Restless: mean calm of the reached decks under 0.2, one game hour after a first settling hour. The device writes one Cantor note and the row's exit rule moves her.
- Entry has a far branch: out of the world no fear can be read.
- Rest gives 0.04 a game hour back. Water: wear x0.6 for 2 game hours. A lifted cowl folds down after 1.5 game hours unseen.
- `cut` is three buttons with the deck as argument; the effect is applied by `do_cut` (needs 2).
- Seat 0.64 m, not 0.46: the anchor's `stool` block is 0.625 m high.
- Horn below and to the left of her mouth, about 0.4 m away: it never covers her face and nothing crosses her body.
- Client budget 9 draws / 14k triangles (the class limit) in place of the row's 6 / 6k.
- Default glow #b69cff (art direction) instead of controls.md's #c8d8ff, which stays as the preset "Pale".
- No player speech through it (decision kept).

**Model.** Crook of vertebrae (silhouette), pointed hood hung from its tip, chitin shell held by ribs from the crook, banded plinth, bone horn, ringed pipe, crown knot, three caged veins to the walls. Every light is state:
rings and front = a phrase; gold = her own words; dark vein = cut; script moves = she reads.
