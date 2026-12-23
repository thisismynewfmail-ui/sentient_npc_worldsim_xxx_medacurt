# d5-censer: text for the shared documentation (for the closer)

## docs/hollow.md, the table of kinds (regenerate with tools/hollow_docs.py; the row by hand if it is not there)
| `censer` | Lull Censer, *Vohra-Iru* "the slow breath" | the Fold | fixture | hears the ward's unrest; at 0.6 for 30 s breathes 120 s of haze: sedation at most 0.35 (0.4 with everything), fear seen at 0.7; at most six breaths a game day | Keeper `breathe`, Wright `refill`, `restart` | [page](hollow-kinds/censer.md) |

## docs/hollow.md, a sentence where the ward's sounds and fears are told
The Shelf Ward's unrest has a listener. The Lull Censer hangs over each gallery, and small over the deep pens; when the ward has been loud for half a
minute it breathes, and for some minutes everyone under it is drowsy and less afraid. It will not breathe over anyone who is faint, short of
breath, already sedated or not an adult. When it is over, or she walks out, her fear is her own again. A player can purge the haze (care), raise the threshold it breathes at (care), brake and cap it, crack its
glass, or take its canister. A raid that wakes the ward makes it breathe.

## docs/testing.md
`python3 -B tests/test_hollow_kind.py --kind censer`: the common checks and 70 of its own (one common line, U-E calm, is red: needs.md 1) (`tests/kinds/censer.py`).

## docs/factory-design/design (where the built thing differs from the text)
- layout.md: the deep pens' Censer is at z 33, not 37. client_arch.md 6.4: 1.6 m of chain from `g.h` would hang it from nothing in the galleries and
  through the floor in the pens; the spine is rooted at the real vault (3 cells over the hang in the galleries, 1 in the pens), the pens' body at 0.54.
- economy.md: its resin is not 0.25 a game hour but 0.25 a breath, drawn at the refill (four breaths a resin).
