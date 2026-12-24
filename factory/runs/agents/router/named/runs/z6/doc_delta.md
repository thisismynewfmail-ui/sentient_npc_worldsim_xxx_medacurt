# WP-Z6 (fp/z6) - doc delta (plan 4.6), for the phase closer

No shared doc was edited. Each entry gives the file, the old text (found once in the docs as of factory-next be88ae38) and the new
text. Entry 5 carries the table and the sketches of the sixteen layouts; both are printed from the code (out/z6/doc/make_delta.py
asserts every old text and every seed in the table).


## docs/hollow.md

### 1. The file table, the generator's row: the two new modules

**old**

```
| `hive_gen2.py`, `hive2/` | generator v2 (`build_hive2`), the three-deck factory every new hive grows from (`hive["gen"] = 2`): the dense grid, the decks' halls, every kind's placement, the doctrine x size table, lights, people's places, the portal graph, tubes (docs/factory-design/design/layout.md) |
```

**new**

```
| `hive_gen2.py`, `hive2/` | generator v2 (`build_hive2`), the three-deck factory every new hive grows from (`hive["gen"] = 2`): the dense grid, the decks' halls, every kind's placement, the doctrine x size table, lights, people's places, the portal graph, tubes; `variants.py`: the sixteen proved layouts a hive's seed chooses from, `turn.py`: the frame a hall is built through when it stands in another sector (docs/factory-design/design/layout.md) |
```

### 2. The founding of a hive, "Generator v2": which layout a hive is (a paragraph after the record's keys)

**old**

```
   `zones`, `r` and `escaped_r`.
4. Device records from the blueprint
```

**new**

```
   `zones`, `r` and `escaped_r`.

   Which factory a hive is, its seed says: `hive_gen2.variant_of(seed)` picks one of the fifteen variants of
   `hive2/variants.TABLE` - which hall stands in which sector of decks 2 and 3, which of its proved forms a hall takes,
   where a Long Throat winds - and the plan carries its number as `plan["variant"]`. (Entry 0
   is the first plan, cell for cell as before; no hive a player can find is built as it: only the suites' own seeds,
   `variants.PINNED`, are.) The second hive a player finds is a different place, learnt anew; the column, the towers, the spokes and the
   Long Throat, every hall's name, size, devices and place in the flow are the same in all sixteen, and nothing is ever
   mirrored. A hive's record holds the seed and **not** the variant - every rebuild derives it again - so the table's
   order, its length and its salt never change once a hive has been founded with them (tests/test_hive_gen2.py holds
   fifteen real hives' seeds to it). `variant=` of `build_hive2` is for tests and tools. layout.md 10.5 and 10.6 have the
   rules, the table and a sketch of each.
4. Device records from the blueprint
```

## docs/testing.md

### 3. test_hollow_route.py's row: the options and the time

**old**

```
| `python tests/test_hollow_route.py [--quick]` | ~10 s | runtime routing in a v2 hive (route.py, docs/factory-design/design/layout.md 19), on one plan per size: every walked cell has its segment and seg_at agrees at every turn of the hive; no segment over 24; every door its own segment; with the key every segment reached; from the gate's outside to every stand below the surface leg by leg with the real nav.PathSearch, each leg within its budget; a walker of 17.9 gets no route into the hive (one of 18 gets every one), no plain search in its place, and one already inside only the way out; a follower under 18 never follows in - with the one she follows inside (halls on every deck, the courtyard) she stops where she stands just outside, or waits at the gate spot (clear of the hive and its pad) when far off or too near; 18.0 follows; nobody waits for one outside; with every seal-door slack a keyless walker gets out from every deck-3 stand to the gate's inside, with them shut there is no way - and the first door on the way out is found and reached; the doors' state read from the world (no cache cleared): every seal-door broken, not slack - out from every deck-3 stand through the empty doorways, walked without the key, no door left to pound on; the ramp's door shut but unlocked - her way goes through it, locked again - none; capsule legs only for riders; a called walk never crosses a shut door; a captive's short walks stay her plain search between stands in one segment or two a portal joins, never between two decks (near_segs); the cache, the bad pairs after three failures, ECONOMY's legs() and route_time |
```

**new**

```
| `python tests/test_hollow_route.py [--quick] [--variants all\|none\|3,7] [--sizes small,medium,large] [--day N] [--only-variants]` | (…) (`--variants all`: (…)) | runtime routing in a v2 hive (route.py, docs/factory-design/design/layout.md 19), on one plan per size, and its graph, routes and escapes on a layout variant that changes by the day (`--day N` repeats a day's, `--variants all` takes every one, `--only-variants` leaves the first plan out): every walked cell has its segment and seg_at agrees at every turn of the hive; no segment over 24; every door its own segment; with the key every segment reached; from the gate's outside to every stand below the surface leg by leg with the real nav.PathSearch, each leg within its budget; a walker of 17.9 gets no route into the hive (one of 18 gets every one), no plain search in its place, and one already inside only the way out; a follower under 18 never follows in - with the one she follows inside (halls on every deck, the courtyard) she stops where she stands just outside, or waits at the gate spot (clear of the hive and its pad) when far off or too near; 18.0 follows; nobody waits for one outside; with every seal-door slack a keyless walker gets out from every deck-3 stand to the gate's inside, with them shut there is no way - and the first door on the way out is found and reached; the doors' state read from the world (no cache cleared): every seal-door broken, not slack - out from every deck-3 stand through the empty doorways, walked without the key, no door left to pound on; the ramp's door shut but unlocked - her way goes through it, locked again - none; capsule legs only for riders; a called walk never crosses a shut door; a captive's short walks stay her plain search between stands in one segment or two a portal joins, never between two decks (near_segs); the cache, the bad pairs after three failures, ECONOMY's legs() and route_time |
```

### 4. test_hive_gen2.py's row: the options, the time, the variants

**old**

```
| `python tests/test_hive_gen2.py [--quick] [--jobs=N]` | ~70 s on two cores (`--quick` ~15 s, `--jobs=1` ~120 s) | generator v2, the three-deck factory (hive_gen2.py; docs/factory-design/design/layout.md section 21): 3 sizes x 5 doctrines x 2 seeds, each proved as stamped today (the old kinds' devices, every new kind's placement an empty bay) and with every device (the new kinds by stand-ins): deterministic and built in well under 1.5 s; JSON-friendly; every cell inside its extent, nothing below -39, the land's cover over the wings; block ids, tiles, anchors, ids, capacity, every kind's count equal to the doctrine x size table, slots, footprints, panel reach, consoles, growth slots, stations, display stands; every open cell lined; with nav.py's moves and walkcheck's (they agree) every stand, walk-in anchor, walker, pen, vault, gullet, dock, stair end, post, patrol point, spawn point, growth slot, rest niche and the nexus reached from the gate and back, no trap, no hop, no duck spot, every fall of 2 or more railed, nobody on bars, every reached cell in a named room; nothing inside without the key, from deck 3 never the surface past locked seal-doors and the gate with them forced, every pen shut; no dark walked cell; belts in flow order into their gullets, tanks clear of walkers, tube vertices above heads; the stamp (compile_hive2 applied at every rotation) equal to the plan, within its budgets (compile, memory, a chunk's apply); seed 77 differs from 1234 in dressing only; the Somnarium's rows 2 / 3 / 5 (labour +1), caps 2 / 4 / 6 with no growth slot of its own, a large labour hive's sixth row stand reached; every plan places every one of the 33 new kinds (both seeds alike), and the table leaves none out of any size and doctrine |
```

**new**

```
| `python tests/test_hive_gen2.py [--quick] [--jobs=N] [--variants all\|none\|3,7] [--sizes small,medium,large] [--day N] [--only-variants]` | (…) on two cores (`--quick` (…), `--variants all --only-variants` (…), by night) | generator v2, the three-deck factory (hive_gen2.py; docs/factory-design/design/layout.md section 21): 3 sizes x 5 doctrines x 2 seeds, each proved as stamped today (the old kinds' devices, every new kind's placement an empty bay) and with every device (the new kinds by stand-ins): deterministic and built in well under 1.5 s; JSON-friendly; every cell inside its extent, nothing below -39, the land's cover over the wings; block ids, tiles, anchors, ids, capacity, every kind's count equal to the doctrine x size table, slots, footprints, panel reach, consoles, growth slots, stations, display stands; every open cell lined; with nav.py's moves and walkcheck's (they agree) every stand, walk-in anchor, walker, pen, vault, gullet, dock, stair end, post, patrol point, spawn point, growth slot, rest niche and the nexus reached from the gate and back, no trap, no hop, no duck spot, every fall of 2 or more railed, nobody on bars, every reached cell in a named room; nothing inside without the key, from deck 3 never the surface past locked seal-doors and the gate with them forced, every pen shut; no dark walked cell; belts in flow order into their gullets, tanks clear of walkers, tube vertices above heads; the stamp (compile_hive2 applied at every rotation) equal to the plan, within its budgets (compile, memory, a chunk's apply); seed 77 differs from 1234 in dressing only; the Somnarium's rows 2 / 3 / 5 (labour +1), caps 2 / 4 / 6 with no growth slot of its own, a large labour hive's sixth row stand reached; every plan places every one of the 33 new kinds (both seeds alike), and the table leaves none out of any size and doctrine; the layout variants (layout.md 10.6), every check above for every one of the fifteen beside the first plan, in every size, for a harvest and a labour hive (`--variants all`; a plain run takes one a size and `--quick` one, others every day, `--day N` repeats a day's), and against the first plan: the same rooms, hall sizes, devices, slots, growth slots, mains, tanks, doors, stations and belts, no placement mirrored or bent (each compared as seen from its own front), no two decks open into each other, every spoke looks into its hall, the Long Throat nowhere under three wide, high enough for its racks and inside its square, the Crown closed but for its seal-door, no hall more than (…) times as far from the gate, half the extent within siting's; a real hive's seed gives the same geometry in its own dressing; the table itself, the pinned seeds, that no other seed is the first plan, fifteen founded hives' seeds and what they were founded as |
```

## docs/factory-design/design/layout.md

### 5. 10.5 rewritten ("What the seed varies"), a new 10.6 "The layout variants" after it

**old**

````
### 10.5 What the seed varies (and what it never does)

Varies (dressing only): the lining's flesh patches (v1's salted `_noise`; flesh, carapace and bone are all opaque cubes,
so walking and light never change), the gallery taste (v1's `gallery_cfg`), the veins' colour phase (client). With the
site and the rotation (siting's own seed) that is what makes two hives of one doctrine and size differ. Never: the
skeleton, rooms, stairs, doors, rails, slots (a hall fills its first `count` slots in its fixed order, the rest become
growth alcoves), devices, lamps. So the walk proof of one seed holds for every seed: the prototype's matrix builds two
seeds per doctrine x size and their walks are cell-for-cell identical (`matrix.py`); the v2 test keeps that check
(a seed that changed a walk would be a bug). Doctrine and size are what vary the halls.
````

**new**

````
### 10.5 What the seed varies (and what it never does)

Two things.

* **The layout variant** (10.6): which of fifteen proved plans a hive is - which hall stands in which sector of decks 2 and
  3, which of its forms a hall takes, where a Long Throat winds. `hive_gen2.variant_of(seed)`, a salted hash over 1 to 15.
  Variant 0 is the plan of sections 4 - 6, cell for cell: the frame of reference, and the plan of the test suites' own seeds
  alone. No hive a player can find is built as it (10.6).
* **Dressing**: the lining's flesh patches (v1's salted `_noise`; flesh, carapace and bone are all opaque cubes, so walking
  and light never change), the gallery taste (v1's `gallery_cfg`), the spawn points, the veins' colour phase (client).

With the site and the rotation (siting's own seed) that is what makes two hives of one doctrine and size different places:
the second hive has to be learnt anew. Never varied: the skeleton (the column, the stair towers, the spokes, the Long
Throat's square, the seal-doors), so nobody is ever lost; the extents; the halls' names, their sizes (one form of the Coil
Hall is five cells narrower), their own devices, slots (a hall fills its first `count` slots in its fixed order, the rest
become growth alcoves), lamps and rails, and the way people come to them; the flow (intake -> Fold -> Works -> Engine, belts
to gullets to capsules); the handedness of anything - a hall is turned and moved, never mirrored. Doctrine and size vary how
many devices fill the halls.

So a walk proof holds for every seed of a variant: `tests/test_hive_gen2.py` compares two seeds of the first plan cell for
cell per doctrine x size, and one more seed per variant (a seed that changed a walk would be a bug).

### 10.6 The layout variants

**Whose choice.** `variants.TABLE` holds the first plan and fifteen variants, each a composition: an arrangement of deck 2's four hall groups
(S the Sanguine Hall with its side halls, R the Recovery Wing, W the Warm Gallery with the Root Hall, C the Choir Crown with
the Cognition Vault), one of deck 3's (C the Coil Hall, N the Night Ward with the Deep Rock, G the Galley and the Well Hall,
L the Loom Hall with the Atelier of Hands and the Wrights' Studio), both read east, south, west, north; and the forms. Each
variant is as likely as any other (1 in 15). No two entries have the same pair of decks. The Recovery Wing, the Choir Crown, the
Loom Hall and the Night Ward are found in all four sectors, the Sanguine Hall, the Warm Gallery and the Coil Hall in three
(never south), the Galley with the Well Hall in two (west and east).

**Save format.** A hive's record holds its seed and not its variant; every rebuild (a load, a growth slot built out, a plan
message) derives it again. The table's order, its length and `SALT` therefore never change once a hive has been founded
with them; a new layout needs a new generation. The `PINNED` seeds (1234, 77, 7, 3) and no
others are the first plan: the suites' counts, recorded plans and tuned runs were made with them. It keeps, byte for byte, a
few faults no variant has (inner seal-doors one can walk round: the Crown's, the West Tower's on decks 1 and 2, the South-East
Tower's from the halls beside it; `galley_link` a cell short of the cross corridor in small and medium hives; a few bed feet
over a vault's open air), which is why no player is given it.

**How a hall is built elsewhere** (`turn.py`). Every hall is written once, in the coordinates of sections 5 and 6. Its
builder is handed a frame, `v = h.at(k, dx, dz)`: k quarter turns round the column's axis (30.0, 30.0), then a shift. What
it asks of the frame - carve, block, rail, stair run, belt, door, room, device with its parts, slot cells, footprint and
paths - lands in the plan turned by the stamp's own rule (`blueprint.rotate_meta`, `devices.SPEC_*`), and what it reads back
comes in the hall's own coordinates. `h.at()` without a turn is `h` itself, so the first plan is built by the very calls it
always was. Rooms' boxes, devices, alcoves, stations, tanks, belts and tubes keep their shapes in the plan: siting, stamping,
routing, logistics, growth and the plan message do not know that there are variants (`plan["variant"]` tells who asks).

**What a sector asks of a hall it was not drawn for** is written once, in `SHIFT` and `ROOM_FOR`:

* East belongs partly to the South-East Tower: a hall whose floor comes nearer the core than x 66 ends at z 42, so the
  tower's corridor (z 44..48) stays behind its seal-door.
* The Crown keeps its own seal-door as the only way in: it stands off the Long Throat or, where the plan has no room for
  that, behind a choir screen - bars three high under a beam of bone, the dais seen through it - with the seal-door in it.
* The Sanguine Hall lies so that its spoke opens past the last orrery, the Recovery Wing so that it opens on a tree: the
  designed sightlines (10.3) hold in every sector.
* A form a place has no room for gives way to the next that fits (the plan's edge, the West Tower, the South-East Tower).
* Where a vault of full height on deck 3 lies under a grate, a pipe or resin on a footing of deck 2, the vault stays a cell
  lower: two decks are always parted by a solid cell.

* The racks of the overhead rails (transport.md 4) go through every hall and both rings: the winding Long Throat's vault is
  as high over them as the true ring's, the Recovery arcade's beams are broken where they pass, the ichor, sap and water
  mains keep clear of the halls' loops. A rail is laid in its hall's own frame (`h.frame(name).point(x, z)`).

**The forms.** Deck 1's west wing half round (the racks south of its corridor, the pens north); the Keepers' Hall behind the
Paddock; a small hive's one Shelf Ward gallery north of the Bell-Well; the Sanguine Hall's side halls behind the keepers'
lane (either way round) or at its two ends, the Mending Hall then in the inner quadrant beside the hall's spoke, between
the landing and the Long Throat; the Recovery Wing in bays under an arcade, one a tree; the Root Hall at the Warm Gallery's
far end or through one of its long walls; the Crown's vault and Murmur alcoves changed over; a Coil Hall five cells narrower;
the Loom Hall's, the Galley's and the Night Ward's pairs changed over; the Mill Hall, the gut annex and the quarters of deck 3
in other quarters of the inner ring; and one quarter of a Long Throat that winds: past a spoke it swings out, never beyond the
square the ring touches at its spokes, crosses its circle on the diagonal and swings in before the next spoke, never narrower
than three cells. The quarter of the South-East Tower always runs true.

| variant | deck 2: E S W N | deck 3: E S W N | forms (a medium hive) | a seed that is it |
|---|---|---|---|---|
| 0 | S R W C | C N G L | the first plan | 1234 |
| 1 | W R S C | G N C L | wing half round; north gallery (small); wards behind the lane; Root Hall at the far end; Night Ward and Deep Rock changed over; Long Throat winds NE on deck 2; inner rooms moved | 44 |
| 2 | S C W R | C L G N | Keepers' Hall behind the Paddock; north gallery (small); wards behind the lane, changed over; Recovery arcade; Root Hall through the other long wall; Vault and Murmur changed over; narrow Coil Hall; Galley and Well changed over; Long Throat winds SW on deck 3; inner rooms moved | 11 |
| 3 | W C S R | G L C N | wing half round; Keepers' Hall behind the Paddock; wards behind the lane, changed over; Root Hall through a long wall; narrow Coil Hall; Atelier and Studio changed over; Night Ward and Deep Rock changed over; Long Throat winds NW on deck 2; Long Throat winds NE on deck 3; inner rooms moved | 8 |
| 4 | C R W S | L N G C | north gallery (small); wards at the ends; Recovery arcade; Root Hall through a long wall; narrow Coil Hall; Long Throat winds NW on deck 3; inner rooms moved | 22 |
| 5 | W R C S | G N L C | wing half round; wards at the ends; Root Hall at the far end; Vault and Murmur changed over; narrow Coil Hall; Atelier and Studio changed over; Night Ward and Deep Rock changed over; Long Throat winds SW on deck 2 | 4 |
| 6 | S R C W | G L N C | Keepers' Hall behind the Paddock; wards at the ends; Recovery arcade; Root Hall through the other long wall; narrow Coil Hall; Long Throat winds NW on deck 2; inner rooms moved | 21 |
| 7 | C R S W | N L G C | wing half round; Keepers' Hall behind the Paddock; north gallery (small); wards behind the lane; Root Hall through a long wall; narrow Coil Hall; Atelier and Studio changed over; Galley and Well changed over; Long Throat winds NE on deck 3; inner rooms moved | 26 |
| 8 | W C R S | C L G N | Keepers' Hall behind the Paddock; north gallery (small); wards at the ends; Recovery arcade; Root Hall through a long wall; Vault and Murmur changed over; Atelier and Studio changed over; Night Ward and Deep Rock changed over; Long Throat winds NE on deck 2; Long Throat winds NW on deck 3; inner rooms moved | 12 |
| 9 | S C R W | L N G C | wing half round; Root Hall through a long wall; narrow Coil Hall; Atelier and Studio changed over; Galley and Well changed over; Night Ward and Deep Rock changed over; Long Throat winds SW on deck 3; inner rooms moved | 1 |
| 10 | R C S W | G N C L | wing half round; north gallery (small); wards behind the lane, changed over; Recovery arcade; Root Hall through the other long wall; narrow Coil Hall; Atelier and Studio changed over; Long Throat winds SW on deck 2; Long Throat winds NE on deck 3; inner rooms moved | 5 |
| 11 | R C W S | N L G C | Keepers' Hall behind the Paddock; north gallery (small); wards at the ends; Vault and Murmur changed over; narrow Coil Hall; Night Ward and Deep Rock changed over; Long Throat winds NW on deck 3; inner rooms moved | 9 |
| 12 | W R S C | G L N C | wing half round; Keepers' Hall behind the Paddock; wards behind the lane, changed over; Recovery arcade; Root Hall through a long wall; Vault and Murmur changed over; narrow Coil Hall; Atelier and Studio changed over; Night Ward and Deep Rock changed over; Long Throat winds NW on deck 2 | 13 |
| 13 | S C W R | G N L C | Keepers' Hall behind the Paddock; north gallery (small); Root Hall through a long wall; narrow Coil Hall; Long Throat winds NE on deck 2; Long Throat winds SW on deck 3; inner rooms moved | 18 |
| 14 | S R C W | G L C N | wing half round; wards behind the lane, changed over; Root Hall through a long wall; Vault and Murmur changed over; Long Throat winds NW on deck 3; inner rooms moved | 15 |
| 15 | W C S R | C N G L | Keepers' Hall behind the Paddock; wards behind the lane; Recovery arcade; Root Hall at the far end; Vault and Murmur changed over; narrow Coil Hall; Atelier and Studio changed over; Galley and Well changed over; Night Ward and Deep Rock changed over; Long Throat winds SW on deck 2; Long Throat winds SW on deck 3; inner rooms moved | 6 |

`python tools/hive_plans.py medium harvest <seed> --full` prints any of them in full (Appendix A's legend).

**Sketches** (medium, harvest; one letter for 3 x 3 cells, deck 2 on the left, deck 3 on the right, the gate's side at the
top). `=` the spokes and the Long Throat, `O` the column and its landing, `t` the stair towers, `-` doorways and connectors, `+`
small alcoves. Deck 2: `S` the Sanguine Hall, `g` its Mill Gallery, `w` the Lower Ward, `m` the Mending Hall, `R` the Recovery
Wing, `W` the Warm Gallery, `o` the Root Hall, `C` the Choir Crown, `v` the Cognition Vault. Deck 3: `E` the Coil Hall, `L` the Loom
Hall, `a` the Atelier of Hands, `s` the Wrights' Studio, `G` the Galley, `Q` the Well Hall, `N` the Night Ward, `D` the Deep Rock,
`M` the Mill Hall, `u` the gut annex, `q` the quarters.

```
variant 0   deck 2: S R W C   deck 3: C N G L
                   CC                                  LLLLLLLLLLLL
                CCCCCCCC                            sssLLLLLLLLLLLLLa
            vvv CCCCCCCC                            sssLLLLLLLLLLLLLaa
            vvv-CCCCCCCCC                           ss-LLLLLLLLLLLLLaa
            vvv-CCCCCCCCC                           ss-LLLLLLLLLLLL-
            vvv CCCCCCCCC       mmmm                   LLLLLLLLLLLL
                 CC--CC        mmmmm                         --
               ++CC--CC=       mmmmm                     ++==--===
              ============     mmmmm                    ============     EEEEEEEE
             ===   ==   ===    S--SS        GGGGGGGG   ===   ==   ===   EEEEEEEEE
            ===    ==    ===  SSSSSS        GGGGGGGG  ===    ==    ===  EEEEEEEEE
           ===     ==     === SSSSSSggg     GGGGGGGG ===qqqq == MMMM=== EEEEEEEEE
           ==      ==      ==+SSSSSSggg     GGGGGGGG == qqq---= MMMM ==+EEEEEEEEE
          ==       ==       =++SSSSS-gg     GGGGGGGG==  qqqq-== MMMM  =+EEEEEEEEE
   +WWWWWW==      +==       ==SSSSSSggg     GGGGG-- ==  qqq  ==--MMM  ==EEEEEEEEE
 oo+oWWWWW==     +OOOO      ==SSSSSSggg          -- ==      OOO--MMM  ==EEEEEEEEE
 oo+-WWWWW-=======OOOO=======--SSSSSwww          ----=======OOOO=======--EEEEEEEE
 oo+-WWWWW-====t==OOOO=======--SSSSSwww          ----=======OOOO=======--EEEEEEEE
  o+oWWWWW==  ttt OOOO      ==SSSSSS-ww     QQQQQQQ ==   tt+OOO--     ==EEEEEEEEE
   +WWWWWW==  ttt  ==       ==SSSSSSwww     QQQQQQQQ==-  tt +==--uuu  ==EEEEEEEEE
          +=  t    ==       ==SSSSSSwww     QQQQQQQ-----     == uuuu  ==EEEEEEEEE
          +==      ==      t=ttSSSSSwww     QQQQQQQ----      == uuuu t=ttEEEEEEEE
           ===     ==     tttttt            QQQQQQQQ ===     == uuuutttttt
            ===    ==    === ttt            QQQQQQQQ  ===    ==    ==ttttt
             ===   ==   ===  ttt            QQQQQQQQ   ===   ==   ===    t
              ============                  QQQQQQQ     ============
                ===--==++                                 ===--==++
            RRRRRRR--RRRR                             NNNNNNN--DDDDDDD
            RRRRRRRRRRRRR                             NNNNNNN--DDDDDDDD
            RRRRRRRRRRRRR                             NNNNNNN--DDDDDDDD
            RRRRRRRRRRRRR                             NNNNNNNN DDDDDDDD
            RRRRRRRRRRRRR                             NNNNNNNN DDDDDDDD
            RRRRRRRRRRRRR                                      DDDDDDDD
             R   R    R                                        DDDDDDDD
```

```
variant 1   deck 2: W R S C   deck 3: G N C L
                   CC                                  LLLLLLLLLLLL
                CCCCCCCC                            sssLLLLLLLLLLLLLa
            vvv CCCCCCCC                            sssLLLLLLLLLLLLLaa
            vvv-CCCCCCCCC                           ss-LLLLLLLLLLLLLaa
            vvv-CCCCCCCCC                           ss-LLLLLLLLLLLL-     QQQQQQQ
            vvv CCCCCCCCC                              LLLLLLLLLLLL     QQQQQQQQ
                 CC--CC                                      --         QQQQQQQQ
               ++CC--CCC=                                ++==--===      QQQQQQQQ
              ============                              ============    QQQQQQQQ
             ===   ==    ==                            ===   ==   ===----QQQQQQQ
            ===    ==     ==                          ===    ==    ==----QQQQQQQ
           ===     ==     ==                         ===qqqq == uuuu=== QQQQQQQQ
 ww SSSSS  ==      ==     == +             EEEEEEEE  == qqq---= uuuu ==+ --
 wwwSSSSSS==       ==      =++             EEEEEEEEE==  qqqq-== uuuu  =+ --
 wwwSSSSSS==      +==      == WWWWWW+      EEEEEEEEE==  qqq  ==--uuu  == --
 wwwSSSSSS==     +OOOO      ==WWWWWo++     EEEEEEEEE==      OOO--     == --
 wwwSSSSS--=======OOOO=======--WWWW-+oo    EEEEEEEE--=======OOOO=======--GGGGGGG
 wwwSSSSS--====t==OOOO=======--WWWW-+oo    EEEEEEEE--=======OOOO=======--GGGGGGG
 ww SSSSSS==  ttt OOOO      ==WWWWWo+oo    EEEEEEEEE==   tt+OOO--     ==GGGGGGGG
 gggSSSSSS==  ttt  ==       ==WWWWWW+      EEEEEEEEE==   tt +==--MMM  ==GGGGGGGG
 gggSSSSSS==  t    ==       ==             EEEEEEEEE+=       ==MMMMM  ==GGGGGGGG
 gg-SSSSSS ==      ==      t=tt            EEEEEEEEE+==      ==MMMMM t=ttGGGGGGG
 gggSSSSSS ===     ==     tttttt           EEEEEEEEE ===     ==MMMMMtttttt
 gggSSSSSS  ===    ==    === ttt           EEEEEEEEE  ===    ==    ==ttttt
    SSSSSS   ===   ==   ===  ttt           EEEEEEEEE   ===   ==   ===    t
    mm--      ============                 EEEEEEEE     ============
    mmmmm       ===--==++                                 ===--==++
    mmmmm   RRRRRRR--RRRR                             DDDDDDD--NNNNNNN
    mmmmm   RRRRRRRRRRRRR                             DDDDDDD--NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDD--NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDDD NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDDD NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDDD
             R   R    R                               DDDDDDDD
```

```
variant 2   deck 2: S C W R   deck 3: C L G N
                 R    R   R                          DDDDDDDD
               RRRRRRRRRRRRR                         DDDDDDDD
               RRRRRRRRRRRRR                         DDDDDDDD NNNNNNNN
               RRRRRRRRRRRRR                         DDDDDDDD NNNNNNNN
               RRRRRRRRRRRRR                         DDDDDDDD--NNNNNNN
               RRRRRRRRRRRRR   mmmmm                 DDDDDDDD--NNNNNNN
               RRRR--RRRRRRR   mmmmm                  DDDDDDD--NNNNNNN
               ++==--===       mmmmm                     ++==--===
              ============      --mm        QQQQQQQ     ============    EEEEEEE
             ===   ==   ===   SSSSSS        QQQQQQQQ   ===   ==   ===   EEEEEEE
      oo    ===    ==    ===  SSSSSSwww     QQQQQQQQ  ===    ==    ===  EEEEEEE
     oooo  ===     ==     === SSSSSSwww     QQQQQQQQ ===MMMMM== qqqq=== EEEEEEE
    ++++++ ==      ==      == SSSSSS-ww     QQQQQQQ---- MMMMM== qqqq ==+EEEEEEE
      --o ==       ==       ==SSSSSSwww     QQQQQQQ-----MMMMM== qqqq  =+EEEEEEE
    WWWWWW==      +==       ==SSSSSSwww     QQQQQQQQ==- MMM--==  q-q  ==EEEEEEE
    WWWWWW==     +OOOO      ==SSSSSSwww     QQQQQQQQ==     --OOO --   ==EEEEEEE
    WWWWWW-=======OOOO=======--SSSSS gg          ----=======OOOO==-====--EEEEEE
    WWWWWW-====t==OOOO=======--SSSSSggg          ----=======OOOO=======--EEEEEE
    WWWWWW==  ttt OOOO      ==SSSSSS-gg          -- ==   tt+OOO--     ==EEEEEEE
    WWWWWW==  ttt  ==       ==SSSSSSggg          --  ==  tt +==--uuu  ==EEEEEEE
          +=  t    ==       ==SSSSSSggg     GGGGGGGG++=      == uuuu  ==EEEEEEE
          +==      ==      t=ttSSSSS gg     GGGGGGGG+ ==     == uuuu t=ttEEEEEE
           ===     ==     tttttt            GGGGGGGG  ==     == uuuutttttt
            ===    ==    === ttt            GGGGGGGG  ==     ==    ==ttttt
             ===   ==   ===  ttt            GGGGGGGG   ==    ==   ===    t
              ============                  GGGGGGG     ============
                ===--==++                                ====--==++
                  C--C                                       --
                 CCCCCC                                  LLLLL-LLLLLL
            vvv CCCCCCCC                                -LLLLLLLLLLLL-ss
            vvv-CCCCCCCCC                             aaaLLLLLLLLLLLL-ss
            vvv-CCCCCCCCC                             aaaLLLLLLLLLLLLLss
             v  CCCCCCCCC                              aLLLLLLLLLLLLLLss
                CCCCCCCC                                 LLLLLLLLLLLL
                   CC
```

```
variant 3   deck 2: W C S R   deck 3: G L C N
                 R    R   R                                   DDDDDDDD
               RRRRRRRRRRRRR                                  DDDDDDDD
               RRRRRRRRRRRRR                         NNNNNNNN DDDDDDDD
               RRRRRRRRRRRRR                         NNNNNNNN DDDDDDDD
               RRRRRRRRRRRRR                         NNNNNNNN--DDDDDDD   QQQQQQQ
               RRRRRRRRRRRRR                         NNNNNNNN--DDDDDDD  QQQQQQQQ
               RRRR--RRRRRRR                          NNNNNNN--DDDDDDD  QQQQQQQQ
               ++ =--===                                 ++==--====     QQQQQQQQ
                +=========                              ============    QQQQQQQQ
             ===== ==   ===                            ===   ==    ==----QQQQQQQ
            ====   ==    ===    oo                    ===    ==     =----QQQQQQQ
           ==      ==     ===  oooo                  ===uuuu == qqqq==  QQQQQQQQ
 gg SSSSS ==       ==      == ++++++         EEEEEE  == uuuu == qqqq== + --
 gggSSSSSS==       ==       ==  --o          EEEEEEE==  uuuu == qqqq =++ --
 gggSSSSSS==      +==       ==WWWWWW         EEEEEEE==  uuu--==  q-q ==  --
 gggSSSSSS==     +OOOO      ==WWWWWW         EEEEEEE==     --OOO --   == --
 gggSSSSS--=======OOOO=======--WWWWW         EEEEEE--=======OOOO==-====--GGGGGGG
 gg SSSSS--====t==OOOO=======--WWWWW         EEEEEE--=======OOOO=======--GGGGGGG
 wwwSSSSSS==  ttt OOOO      ==WWWWWW         EEEEEEE==   tt+OOO--     ==GGGGGGGG
 wwwSSSSSS==  ttt  ==       ==WWWWWW         EEEEEEE==   tt +==--MMM  ==GGGGGGGG
 wwwSSSSSS==  t    ==       ==               EEEEEEE+=       ==MMMMM  ==GGGGGGGG
 ww-SSSSSS ==      ==      t=tt              EEEEEEE+==      ==MMMMM t=ttGGGGGGG
 wwwSSSSSS ===     ==     tttttt             EEEEEEE ===     ==MMMMMtttttt
 wwwSSSSSS  ===    ==    === ttt             EEEEEEE  ===    ==    ==ttttt
    SSSSSS   ===   ==   ===  ttt             EEEEEEE   ===   ==   ===    t
    mm--      ============                   EEEEEE     ============
    mmmmm       ===--==++                                 ===--==++
    mmmmm         C--C                                       --
    mmmmm        CCCCCC                               ssLLLLLL-LLLLLLLa
               CCCCCCCCC vvv                          sssLLLLLLLLLLLLLaa
               CCCCCCCCC-vvv                          sssLLLLLLLLLLLLLaa
               CCCCCCCCC-vvv                          ss-LLLLLLLLLLLL-
                CCCCCCCC vvv                          ssLLLLLLLLLLLLLL
                CCCCCCCC                                 LLLLLLLLLLLL
                   CC
```

```
variant 4   deck 2: C R W S   deck 3: L N G C
                                                     EEEEEEEEEEEEEE
            SSSSSSSSSSSSS                            EEEEEEEEEEEEEE
      wwwww SSSSSSSSSSSSSggggg                       EEEEEEEEEEEEEE
     wwwwww-SSSSSSSSSSSS-ggggg                       EEEEEEEEEEEEEE
     wwwwww-SSSSSSSSSSSS-ggggg                       EEEEEEEEEEEEEE
            SSSSSSSSSSSSS                            EEEEEEEEEEEEEE
            SSSSSSS--SSS                              EEEEEEE--EEE
                ===--===                                 ++ =--===         ssss
              ============                                +=========       ssss
             ===   ==   ===     vvvv        GGGGGGGG   ===== ==   ===     L--sL
            ===    ==    ===    vvvv        GGGGGGGG  ====   ==    ===    LLLLL
           ===mmmmm==     ===   vvvv        GGGGGGGG == uuuu == MMMM===   LLLLL
           == mmmm--=      ==+   --         GGGGGGGG==  uuuu == MMMM ==+  LLLLL
          ==  mmmmm==       =+  CCCCC       GGGGGGGG==  uuuu == MMMM  =+  LLLLL
    WWWWWW==  mmmmm==       == CCCCCC       GGGGG-- ==  uuu--==--MMM  ==  LLLLL
    WWWWWW==     +OOOO      ==CCCCCCC            -- ==     --OO--MMM  ==  LLLLL
    WWWWWW-=======OOOO=======--CCCCCCC           ----=======OOOO=======---LLLLL
    WWWWWW-====t==OOOO=======--CCCCCCC           ----=======OOOO=======---LLLLL
    WWWWWW==  ttt OOOO      ==CCCCCCC       QQQQQQQ ==   tt+OOOO      ==  LLLLL
    WWWWWW==  ttt  ==       == CCCCCC       QQQQQQQQ==-  tt +==  qqq  ==  LLLLL
     o--  ==  t    ==       ==  CCCCC       QQQQQQQ-----     ==-qqqq  ==  LLLLL
    ++++++ ==      ==      t=tt CCC         QQQQQQQ----      =---qqq t=tt LLLLL
     oooo  ===     ==     tttttt            QQQQQQQQ ===     == qqqqttttttL-LLL
      oo    ===    ==    === ttt            QQQQQQQQ  ===    ==    ==ttttt aaa
             ===   ==   ===  ttt            QQQQQQQQ   ===   ==   ===    t  aa
              ============                  QQQQQQQ     ============
                ===--==++                                 ===--==++
            RRRRRRR--RRRR                             NNNNNNN--DDDDDDD
            RRRRRRRRRRRRR                             NNNNNNN--DDDDDDDD
            RRRRRRRRRRRRR                             NNNNNNN--DDDDDDDD
            RRRRRRRRRRRRR                             NNNNNNNN DDDDDDDD
            RRRRRRRRRRRRR                             NNNNNNNN DDDDDDDD
            RRRRRRRRRRRRR                                      DDDDDDDD
             R   R    R                                        DDDDDDDD
```

```
variant 5   deck 2: W R C S   deck 3: G N L C
                                                     EEEEEEEEEEEEEE
            SSSSSSSSSSSSS                            EEEEEEEEEEEEEE
      wwwww SSSSSSSSSSSSSggggg                       EEEEEEEEEEEEEE
     wwwwww-SSSSSSSSSSSS-ggggg                       EEEEEEEEEEEEEE
     wwwwww-SSSSSSSSSSSS-ggggg                       EEEEEEEEEEEEEE      QQQQQQQ
            SSSSSSSSSSSSS                            EEEEEEEEEEEEEE     QQQQQQQQ
            SSSSSSS--SSS                              EEEEEEE--EEE      QQQQQQQQ
                ===--===                                 ++==--===      QQQQQQQQ
              ============                              ============    QQQQQQQQ
     vvv     ===   ==   ===                   sssss    ===   ==   ===----QQQQQQQ
    vvvv    ===    ==    ===                  sssss   ===    ==    ==----QQQQQQQ
     vvv   ===mmmmm==     ===                 L-ssL  ===qqqq == MMMM=== QQQQQQQQ
     --    == mmmm--=      ==+               LLLLLL  == qqq---= MMMM ==+ --
   CCCCC  ==  mmmmm==       =+               LLLLLL ==  qqqq-== MMMM  =+ --
   CCCCCC ==  mmmmm==       ==WWWWWW+        LLLLLL ==  qqq  ==--MMM  == --
   CCCCCCC==     +OOOO      ==WWWWWo++       LLLLLL ==      OOO--MMM  == --
  CCCCCCC--=======OOOO=======--WWWW-+oo      LLLLLL--=======OOOO=======--GGGGGGG
  CCCCCCC--====t==OOOO=======--WWWW-+oo      LLLLLL--=======OOOO=======--GGGGGGG
   CCCCCCC==  ttt OOOO      ==WWWWWo+oo      LLLLLL ==   tt+OOO--     ==GGGGGGGG
   CCCCCC  == ttt  ==       ==WWWWWW+        LLLLLL ==   tt +==--uuu  ==GGGGGGGG
   CCCCC  ++= t    ==       ==               LLLLLL +=       == uuuu  ==GGGGGGGG
    CCC   + ==     ==      t=tt              LLLLLL +==      == uuuu t=ttGGGGGGG
            ==     ==     tttttt             LLLLLL  ===     == uuuutttttt
            ==     ==    === ttt             LLLLLL   ===    ==    ==ttttt
             ==    ==   ===  ttt              L-LLL    ===   ==   ===    t
              ============                      aaa     ============
               ====--==++                       aa        ===--==++
            RRRRRRR--RRRR                             DDDDDDD--NNNNNNN
            RRRRRRRRRRRRR                             DDDDDDD--NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDD--NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDDD NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDDD NNNNNNNN
            RRRRRRRRRRRRR                             DDDDDDDD
             R   R    R                               DDDDDDDD
```

```
variant 6   deck 2: S R C W   deck 3: G L N C
                                                     EEEEEEEEEEEEEE
                 WWWWWW +                            EEEEEEEEEEEEEE
                 WWWWWW +o      ww                   EEEEEEEEEEEEEE
                 WWWWWW-+oo     www                  EEEEEEEEEEEEEE
                 WWWWWW-+oo     www                  EEEEEEEEEEEEEE      QQQQQQQ
                 WWWWWWo+o      www                  EEEEEEEEEEEEEE     QQQQQQQQ
                 WWWWWW +       www                   EEEEEEE--EEE      QQQQQQQQ
               ++ =--===        www                      ++==--===      QQQQQQQQ
                +=========      --                      ============    QQQQQQQQ
             ===== ==   ===   SSSSSS           NNNNN   ===   ==   ===----QQQQQQQ
            ====   ==    ===  SSSSSS           NNNNN  ===    ==    ==----QQQQQQQ
           ==      == mmmm=== SSSSSS           NNNNN ===MMMMM== uuuu=== QQQQQQQQ
     CCC  ==       == mmmm == SSSSSS           NNNNN == MMMMM== uuuu ==+ --
   CCCCC  ==       == mmmm  ==SSSSSS           NNNNN==  MMMMM== uuuu  =+ --
   CCCCCC ==      +== mmmm  ==SSSSSS           NNNNN==  MMM--==--uuu  == --
   CCCCCCC==     +OOOOmm-m  ==SSSSSS           NNNNN==     --OO--     == --
  CCCCCCC--=======OOOO==-====--SSSSS           NN----=======OOOO=======--GGGGGGG
  CCCCCCC--====t==OOOO=======--SSSSS             ----=======OOOO=======--GGGGGGG
   CCCCCCC==  ttt OOOO      ==SSSSSS         DDDDDDD==   tt+OOOO      ==GGGGGGGG
   CCCCCC ==  ttt  ==       ==SSSSSS         DDDDDDD==   tt +==  qqq  ==GGGGGGGG
   CCCCC  +=  t    ==       ==SSSSSS         DDDDDDD+=       ==-qqqq  ==GGGGGGGG
     --   +==      ==      t=ttS--SS         DDDDDDD+==      =---qqq t=ttGGGGGGG
    vvvv   ===     ==     ttttttggg          DDDDDDD ===     == qqqqtttttt
    vvvv    ===    ==    === tttggg          DDDDDDD  ===    ==    ==ttttt
    vvvv     ===   ==   ===  tttggg          DDDDDDD   ===   ==   ===    t
              ============      ggg          DDDDDD     ============
                ===--==++       ggg                       ===--==++
            RRRRRRR--RRRR                                    --
            RRRRRRRRRRRRR                                LLLLL-LLLLLL
            RRRRRRRRRRRRR                               -LLLLLLLLLLLL-ss
            RRRRRRRRRRRRR                             aaaLLLLLLLLLLLL-ss
            RRRRRRRRRRRRR                             aaaLLLLLLLLLLLLLss
            RRRRRRRRRRRRR                              aLLLLLLLLLLLLLLss
             R   R    R                                  LLLLLLLLLLLL
```

```
variant 7   deck 2: C R S W   deck 3: N L G C
                                                     EEEEEEEEEEEEEE
               + WWWWWW                              EEEEEEEEEEEEEE
              o+oWWWWWW                              EEEEEEEEEEEEEE
             oo+-WWWWWW                              EEEEEEEEEEEEEE
             oo+-WWWWWW                              EEEEEEEEEEEEEE
              o+ WWWWWW                              EEEEEEEEEEEEEE     DDDDDDD
               + WWWWWW                               EEEEEEE--EEE      DDDDDDD
                ===--===                                 ++==--====     DDDDDDD
              ============                  QQQQQQQ     ============    DDDDDDD
             ===   ==   ===     vvvv        QQQQQQQQ   ===   ==    ==   DDDDDDD
            ===    ==    ===    vvvv        QQQQQQQQ  ===    ==     ==  DDDDDDD
           ===     ==     ===   vvvv        QQQQQQQQ ===uuuu == qqqq==  DDDDDDD
 ww SSSSS  ==      ==      ==+   --         QQQQQQQ---- uuuu == qqqq== ++--DDDD
 wwwSSSSSS==       ==       =+  CCCCC       QQQQQQQ-----uuuu == qqqq =++ --
 wwwSSSSSS==      +==       == CCCCCC       QQQQQQQQ==- uuu--==  q-q == NNNNN
 wwwSSSSSS==     +OOOO      ==CCCCCCC       QQQQQQQQ==     --OOO --   ==NNNNN
 wwwSSSSS--=======OOOO=======--CCCCCCC           ----=======OOOO==-====--NNNN
 wwwSSSSS--====t==OOOO=======--CCCCCCC           ----=======OOOO=======--NNNN
 ww SSSSSS==  ttt OOOO      ==CCCCCCC            -- ==   tt+OOO--     ==NNNNN
 gggSSSSSS==  ttt  ==       == CCCCCC            -- ==   tt +==--MMM  ==NNNNN
 gggSSSSSS==  t    ==       ==  CCCCC       GGGGGGGG+=       ==MMMMM  ==NNNNN
 gg-SSSSSS ==      ==      t=tt CCC         GGGGGGGG+==      ==MMMMM t=ttNNNN
 gggSSSSSS ===     ==     tttttt            GGGGGGGG ===     ==MMMMMtttttt
 gggSSSSSS  ===    ==    === ttt            GGGGGGGG  ===    ==    ==ttttt
    SSSSSS   ===   ==   ===  ttt            GGGGGGGG   ===   ==   ===    t
    mm--      ============                  GGGGGGG     ============
    mmmmm       ===--==++                                 ===--==++
    mmmmm   RRRRRRR--RRRR                                    --
    mmmmm   RRRRRRRRRRRRR                             ssLLLLLL-LLLLLLLa
            RRRRRRRRRRRRR                             sssLLLLLLLLLLLLLaa
            RRRRRRRRRRRRR                             sssLLLLLLLLLLLLLaa
            RRRRRRRRRRRRR                             ss-LLLLLLLLLLLL-
            RRRRRRRRRRRRR                             ssLLLLLLLLLLLLLL
             R   R    R                                  LLLLLLLLLLLL
```

```
variant 8   deck 2: W C R S   deck 3: C L G N
                                                              DDDDDDDD
            SSSSSSSSSSSSS                                     DDDDDDDD
      wwwww SSSSSSSSSSSSSggggg                       NNNNNNNN DDDDDDDD
     wwwwww-SSSSSSSSSSSS-ggggg                       NNNNNNNN DDDDDDDD
     wwwwww-SSSSSSSSSSSS-ggggg                       NNNNNNNN--DDDDDDD
            SSSSSSSSSSSSS                            NNNNNNNN--DDDDDDD
            SSSSSSS--SSS                              NNNNNNN--DDDDDDD
                ===--====                                ++ =--===
              ============                                +=========    EEEEEEEEE
    RRRRRR   ===   ==    ==                 GGGGGGGG   ===== ==   ===   EEEEEEEEE
   RRRRRRR  ===    ==     ==    oo          GGGGGGGG  ====   ==    ===  EEEEEEEEE
    RRRRRR ===mmmmm==     ==   oooo         GGGGGGGG == qqqq == uuuu=== EEEEEEEEE
    RRRRRR == mmmm--=     ==  ++++++        GGGGGGGG==  qqq---= uuuu ==+EEEEEEEEE
    RRRRRR==  mmmmm==      ==   --o         GGGGGGGG==  qqqq-== uuuu  =+EEEEEEEEE
   RRRRRRR==  mmmmm==      == WWWWWW        GGGGG-- ==  qqq  ==--uuu  ==EEEEEEEEE
    RRRRRR==     +OOOO      ==WWWWWW             -- ==      OOO--     ==EEEEEEEEE
    RRRRR--=======OOOO=======--WWWWW             ----=======OOOO=======--EEEEEEEE
    RRRRR--====t==OOOO=======--WWWWW             ----=======OOOO=======--EEEEEEEE
    RRRRRR==  ttt OOOO      ==WWWWWW        QQQQQQQ ==   tt+OOO--     ==EEEEEEEEE
   RRRRRRR==  ttt  ==       ==WWWWWW        QQQQQQQQ==-  tt +==--MMM  ==EEEEEEEEE
    RRRRRR+=  t    ==       ==              QQQQQQQ-----     ==MMMMM  ==EEEEEEEEE
    RRRRRR+==      ==      t=tt             QQQQQQQ----      ==MMMMM t=ttEEEEEEE
           ===     ==     tttttt            QQQQQQQQ ===     ==MMMMMtttttt
            ===    ==    === ttt            QQQQQQQQ  ===    ==    ==ttttt
             ===   ==   ===  ttt            QQQQQQQQ   ===   ==   ===    t
              ============                  QQQQQQQ     ============
                ===--==++                                 ===--==++
                  C--C                                       --
                 CCCCCC                               ssLLLLLL-LLLLLLLa
            vvv CCCCCCCC                              sssLLLLLLLLLLLLLaa
            vvv-CCCCCCCCC                             sssLLLLLLLLLLLLLaa
            vvv-CCCCCCCCC                             ss-LLLLLLLLLLLL-
             v  CCCCCCCCC                             ssLLLLLLLLLLLLLL
                CCCCCCCC                                 LLLLLLLLLLLL
                   CC
```

```
variant 9   deck 2: S C R W   deck 3: L N G C
                                                     EEEEEEEEEEEEEE
               + WWWWWW                              EEEEEEEEEEEEEE
              o+oWWWWWW                              EEEEEEEEEEEEEE
             oo+-WWWWWW                              EEEEEEEEEEEEEE
             oo+-WWWWWW                              EEEEEEEEEEEEEE
              o+ WWWWWW        mmmmm                 EEEEEEEEEEEEEE
               + WWWWWW        mmmmm                  EEEEEEE--EEE
                ===--===       mmmmm                     ++==--===         a
              ============      --mm        QQQQQQQ     ============      aaa
    RRRRRR   ===   ==   ===   SSSSSS        QQQQQQQQ   ===   ==   ===     LaL-L
   RRRRRRR  ===    ==    ===  SSSSSSggg     QQQQQQQQ  ===    ==    ===    LLLLL
    RRRRRR ===     ==     === SSSSSSggg     QQQQQQQQ ===uuuu == MMMM===   LLLLL
    RRRRRR ==      ==      == SSSSSS-gg     QQQQQQQ---- uuuu == MMMM ==+  LLLLL
    RRRRRR==       ==       ==SSSSSSggg     QQQQQQQ-----uuuu == MMMM  =+  LLLLL
   RRRRRRR==      +==       ==SSSSSSggg     QQQQQQQQ==- uuu--==--MMM  ==  LLLLL
    RRRRRR==     +OOOO      ==SSSSSS ww     QQQQQQQQ==     --OO--MMM  ==  LLLLL
    RRRRR--=======OOOO=======--SSSSSwww          ----=======OOOO=======---LLLLL
    RRRRR--====t==OOOO=======--SSSSS-ww          ----=======OOOO=======---LLLLL
    RRRRRR==  ttt OOOO      ==SSSSSSwww          -- ==   tt+OOOO      ==  LLLLL
   RRRRRRR==  ttt  ==       ==SSSSSSwww          --  ==  tt +==  qqq  ==  LLLLL
    RRRRRR+=  t    ==       ==SSSSSSwww     GGGGGGGG++=      ==-qqqq  ==  LLLLL
    RRRRRR+==      ==      t=ttSSSSS ww     GGGGGGGG+ ==     =---qqq t=tt LLLLL
           ===     ==     tttttt            GGGGGGGG  ==     == qqqqttttttLL--L
            ===    ==    === ttt            GGGGGGGG  ==     ==    ==tttttssss
             ===   ==   ===  ttt            GGGGGGGG   ==    ==   ===    tssss
              ============                  GGGGGGG     ============
                ===--==++                                ====--==++
                  C--C                                DDDDDDD--NNNNNNN
                 CCCCCC                               DDDDDDD--NNNNNNNN
               CCCCCCCCC vvv                          DDDDDDD--NNNNNNNN
               CCCCCCCCC-vvv                          DDDDDDDD NNNNNNNN
               CCCCCCCCC-vvv                          DDDDDDDD NNNNNNNN
                CCCCCCCC vvv                          DDDDDDDD
                CCCCCCCC                              DDDDDDDD
                   CC
```

```
variant 10   deck 2: R C S W   deck 3: G N C L
                                                       LLLLLLLLLLLL
                 WWWWWW +                             LLLLLLLLLLLLLLss
                 WWWWWW +o                            -LLLLLLLLLLLL-ss
                 WWWWWW-+oo                         aaaLLLLLLLLLLLLLss
                 WWWWWW-+oo                         aaaLLLLLLLLLLLLLss   QQQQQQQ
                 WWWWWWo+o                           aLLLLLLLLLLLLLLss  QQQQQQQQ
                 WWWWWW +                                    --         QQQQQQQQ
               ++==--===       RRRRR                     ++==--====     QQQQQQQQ
              ============    RRRRRR                    ============    QQQQQQQQ
             ===   ==   ===   RRRRRRR                  ===   ==    ==----QQQQQQQ
            ===    ==    ===  RRRRRRR                 ===    ==     =----QQQQQQQ
           ===     ==     === RRRRRR                 ===MMMMM== qqqq==  QQQQQQQQ
 gg SSSSS  ==      ==      ==+RRRRRR         EEEEEE  == MMMMM== qqqq== + --
 gggSSSSSS==       ==       =+RRRRRR         EEEEEEE==  MMMMM== qqqq =++ --
 gggSSSSSS==      +==       ==RRRRRRR        EEEEEEE==  MMM--==  q-q ==  --
 gggSSSSSS==     +OOOO      ==RRRRRR         EEEEEEE==     --OOO --   == --
 gggSSSSS--=======OOOO=======--RRRRR         EEEEEE--=======OOOO==-====--GGGGGGG
 gg SSSSS--====t==OOOO=======--RRRRR         EEEEEE--=======OOOO=======--GGGGGGG
 wwwSSSSSS==  ttt OOOO      ==RRRRRRR        EEEEEEE==   tt+OOO--     ==GGGGGGGG
 wwwSSSSSS == ttt  ==       ==+RRRRR         EEEEEEE==   tt +==--uuu  ==GGGGGGGG
 wwwSSSSSS == t    ==       == RRRR          EEEEEEE+=       == uuuu  ==GGGGGGGG
 ww-SSSSSS  ==     ==      t=tt              EEEEEEE+==      == uuuu t=ttGGGGGGG
 wwwSSSSSS  ==     ==     tttttt             EEEEEEE ===     == uuuutttttt
 wwwSSSSSS  ==     ==    === ttt             EEEEEEE  ===    ==    ==ttttt
    SSSSSS   ==    ==   ===  ttt             EEEEEEE   ===   ==   ===    t
    mm--      ============                   EEEEEE     ============
    mmmmm      ====--==++                                 ===--==++
    mmmmm         C--C                                NNNNNNN--DDDDDDD
    mmmmm        CCCCCC                               NNNNNNN--DDDDDDDD
               CCCCCCCCC vvv                          NNNNNNN--DDDDDDDD
               CCCCCCCCC-vvv                          NNNNNNNN DDDDDDDD
               CCCCCCCCC-vvv                          NNNNNNNN DDDDDDDD
                CCCCCCCC vvv                                   DDDDDDDD
                CCCCCCCC                                       DDDDDDDD
                   CC
```

```
variant 11   deck 2: R C W S   deck 3: N L G C
                                                     EEEEEEEEEEEEEE
            SSSSSSSSSSSSS                            EEEEEEEEEEEEEE
      wwwww SSSSSSSSSSSSSggggg                       EEEEEEEEEEEEEE
     wwwwww-SSSSSSSSSSSS-ggggg                       EEEEEEEEEEEEEE
     wwwwww-SSSSSSSSSSSS-ggggg                       EEEEEEEEEEEEEE
            SSSSSSSSSSSSS                            EEEEEEEEEEEEEE     NNNNN
            SSSSSSS--SSS                              EEEEEEE--EEE      NNNNN
                ===--===       RRRRR                     ++ =--===      NNNNN
              ============    RRRRRR                      +=========    NNNNN
             ===   ==   ===   RRRRRRR       GGGGGGGG   ===== ==   ===   NNNNN
            ===    ==    ===  RRRRRRR       GGGGGGGG  ====   ==    ===  NNNNN
           ===mmmmm==     === RRRRRR        GGGGGGGG == MMMMM== uuuu=== NNNNN
           == mmmm--=      ==+RRRRRR        GGGGGGGG==  MMMMM== uuuu ==++--NN
          ==  mmmmm==       =+RRRRRR        GGGGGGGG==  MMMMM== uuuu  =+ --
   +WWWWWW==  mmmmm==       ==RRRRRRR       GGGGG-- ==  MMM--==--uuu  ==DDDDDDD
 oo+oWWWWW==     +OOOO      ==RRRRRR             -- ==     --OO--     ==DDDDDDD
 oo+-WWWWW-=======OOOO=======--RRRRR             ----=======OOOO=======--DDDDDD
 oo+-WWWWW-====t==OOOO=======--RRRRR             ----=======OOOO=======--DDDDDD
  o+oWWWWW==  ttt OOOO      ==RRRRRRR       QQQQQQQ ==   tt+OOOO      ==DDDDDDD
   +WWWWWW==  ttt  ==       ==+RRRRR        QQQQQQQQ==-  tt +==  qqq  ==DDDDDDD
          +=  t    ==       == RRRR         QQQQQQQ-----     ==-qqqq  ==DDDDDDD
          +==      ==      t=tt             QQQQQQQ----      =---qqq t=ttDDDDDD
           ===     ==     tttttt            QQQQQQQQ ===     == qqqqtttttt
            ===    ==    === ttt            QQQQQQQQ  ===    ==    ==ttttt
             ===   ==   ===  ttt            QQQQQQQQ   ===   ==   ===    t
              ============                  QQQQQQQ     ============
                ===--==++                                 ===--==++
                  C--C                                       --
                 CCCCCC                                  LLLLL-LLLLLL
            vvv CCCCCCCC                                -LLLLLLLLLLLL-ss
            vvv-CCCCCCCCC                             aaaLLLLLLLLLLLL-ss
            vvv-CCCCCCCCC                             aaaLLLLLLLLLLLLLss
             v  CCCCCCCCC                              aLLLLLLLLLLLLLLss
                CCCCCCCC                                 LLLLLLLLLLLL
                   CC
```

```
variant 12   deck 2: W R S C   deck 3: G L N C
                   CC                                EEEEEEEEEEEEEE
                CCCCCCCC                             EEEEEEEEEEEEEE
               CCCCCCCCC  v                          EEEEEEEEEEEEEE
               CCCCCCCCC-vvv                         EEEEEEEEEEEEEE
               CCCCCCCCC-vvv                         EEEEEEEEEEEEEE      QQQQQQQ
                CCCCCCCC vvv                         EEEEEEEEEEEEEE     QQQQQQQQ
                 CC--CC                               EEEEEEE--EEE      QQQQQQQQ
               ++ C--CC=                                 ++==--===      QQQQQQQQ
                +=========                              ============    QQQQQQQQ
             ===== ==   ===                  DDDDDDD   ===   ==   ===----QQQQQQQ
            ====   ==    ===    oo           DDDDDDD  ===    ==    ==----QQQQQQQ
           ==      ==     ===  oooo          DDDDDDD ===qqqq == MMMM=== QQQQQQQQ
 gg SSSSS ==       ==      == ++++++         DDDDDDD == qqq---= MMMM ==+ --
 gggSSSSSS==       ==       ==  --o          DDDDDDD==  qqqq-== MMMM  =+ --
 gggSSSSSS==      +==       ==WWWWWW         DDDDDDD==  qqq  ==--MMM  == --
 gggSSSSSS==     +OOOO      ==WWWWWW         DDDDDDD==      OOO--MMM  == --
 gggSSSSS--=======OOOO=======--WWWWW         DDDD----=======OOOO=======--GGGGGGG
 gg SSSSS--====t==OOOO=======--WWWWW             ----=======OOOO=======--GGGGGGG
 wwwSSSSSS==  ttt OOOO      ==WWWWWW           NNNNN==   tt+OOO--     ==GGGGGGGG
 wwwSSSSSS==  ttt  ==       ==WWWWWW           NNNNN==   tt +==--uuu  ==GGGGGGGG
 wwwSSSSSS==  t    ==       ==                 NNNNN+=       == uuuu  ==GGGGGGGG
 ww-SSSSSS ==      ==      t=tt                NNNNN+==      == uuuu t=ttGGGGGGG
 wwwSSSSSS ===     ==     tttttt               NNNNN ===     == uuuutttttt
 wwwSSSSSS  ===    ==    === ttt               NNNNN  ===    ==    ==ttttt
    SSSSSS   ===   ==   ===  ttt               NNNNN   ===   ==   ===    t
    mm--      ============                     NNNN     ============
    mmmmm       ===--==++                                 ===--==++
    mmmmm   RRRRRRR--RRRR                                    --
    mmmmm   RRRRRRRRRRRRR                             ssLLLLLL-LLLLLLLa
            RRRRRRRRRRRRR                             sssLLLLLLLLLLLLLaa
            RRRRRRRRRRRRR                             sssLLLLLLLLLLLLLaa
            RRRRRRRRRRRRR                             ss-LLLLLLLLLLLL-
            RRRRRRRRRRRRR                             ssLLLLLLLLLLLLLL
             R   R    R                                  LLLLLLLLLLLL
```

```
variant 13   deck 2: S C W R   deck 3: G N L C
                 R    R   R                          EEEEEEEEEEEEEE
               RRRRRRRRRRRRR                         EEEEEEEEEEEEEE
               RRRRRRRRRRRRR                         EEEEEEEEEEEEEE
               RRRRRRRRRRRRR                         EEEEEEEEEEEEEE
               RRRRRRRRRRRRR                         EEEEEEEEEEEEEE      QQQQQQQ
               RRRRRRRRRRRRR   mmmmm                 EEEEEEEEEEEEEE     QQQQQQQQ
               RRRR--RRRRRRR   mmmmm                  EEEEEEE--EEE      QQQQQQQQ
               ++==--====      mmmmm                     ++==--===      QQQQQQQQ
              ============      --mm                    ============    QQQQQQQQ
             ===   ==    ==   SSSSSS           aa      ===   ==   ===----QQQQQQQ
            ===    ==     ==  SSSSSSggg       aaa     ===    ==    ==----QQQQQQQ
           ===     ==     ==  SSSSSSggg       Laa-   ===uuuu == qqqq=== QQQQQQQQ
           ==      ==     ==  SSSSSS-gg      LLLLLL  == uuuu == qqqq ==+ --
          ==       ==      == SSSSSSggg      LLLLLL ==  uuuu == qqqq  =+ --
    WWWWWW==      +==      == SSSSSSggg      LLLLLL ==  uuu--==  q-q  == --
    WWWWWW==     +OOOO      ==SSSSSS ww      LLLLLL ==     --OOO --   == --
    WWWWWW-=======OOOO=======--SSSSSwww      LLLLLL--=======OOOO==-====--GGGGGGG
    WWWWWW-====t==OOOO=======--SSSSS-ww      LLLLLL--=======OOOO=======--GGGGGGG
    WWWWWW==  ttt OOOO      ==SSSSSSwww      LLLLLL ==   tt+OOO--     ==GGGGGGGG
    WWWWWW==  ttt  ==       ==SSSSSSwww      LLLLLL  ==  tt +==--MMM  ==GGGGGGGG
     o--  ==  t    ==       ==SSSSSSwww      LLLLLL ++=      ==MMMMM  ==GGGGGGGG
    ++++++ ==      ==      t=ttSSSSS ww      LLLLLL + ==     ==MMMMM t=ttGGGGGGG
     oooo  ===     ==     tttttt             LLLLLL   ==     ==MMMMMtttttt
      oo    ===    ==    === ttt             LLLLLL   ==     ==    ==ttttt
             ===   ==   ===  ttt              LL--     ==    ==   ===    t
              ============                    ssss      ============
                ===--==++                     ssss       ====--==++
                  C--C                                NNNNNNN--DDDDDDD
                 CCCCCC                               NNNNNNN--DDDDDDDD
               CCCCCCCCC vvv                          NNNNNNN--DDDDDDDD
               CCCCCCCCC-vvv                          NNNNNNNN DDDDDDDD
               CCCCCCCCC-vvv                          NNNNNNNN DDDDDDDD
                CCCCCCCC vvv                                   DDDDDDDD
                CCCCCCCC                                       DDDDDDDD
                   CC
```

```
variant 14   deck 2: S R C W   deck 3: G L C N
                                                     DDDDDDDD
               + WWWWWW                              DDDDDDDD
              o+oWWWWWW                              DDDDDDDD NNNNNNNN
             oo+-WWWWWW                              DDDDDDDD NNNNNNNN
             oo+-WWWWWW                              DDDDDDDD--NNNNNNN   QQQQQQQ
              o+ WWWWWW        mmmmm                 DDDDDDDD--NNNNNNN  QQQQQQQQ
               + WWWWWW        mmmmm                  DDDDDDD--NNNNNNN  QQQQQQQQ
                ===--===       mmmmm                     ++ =--===      QQQQQQQQ
              ============      --mm                      +=========    QQQQQQQQ
     vvv     ===   ==   ===   SSSSSS                   ===== ==   ===----QQQQQQQ
    vvvv    ===    ==    ===  SSSSSSwww               ====   ==    ==----QQQQQQQ
     vvv   ===     ==     === SSSSSSwww              == MMMMM== qqqq=== QQQQQQQQ
     --    ==      ==      == SSSSSS-ww    EEEEEEEE ==  MMMMM== qqqq ==+ --
   CCCCC  ==       ==       ==SSSSSSwww    EEEEEEEEE==  MMMMM== qqqq  =+ --
   CCCCCC ==      +==       ==SSSSSSwww    EEEEEEEEE==  MMM--==  q-q  == --
   CCCCCCC==     +OOOO      ==SSSSSSwww    EEEEEEEEE==     --OOO --   == --
  CCCCCCC--=======OOOO=======--SSSSS gg    EEEEEEEE--=======OOOO==-====--GGGGGGG
  CCCCCCC--====t==OOOO=======--SSSSSggg    EEEEEEEE--=======OOOO=======--GGGGGGG
   CCCCCCC==  ttt OOOO      ==SSSSSS-gg    EEEEEEEEE==   tt+OOO--     ==GGGGGGGG
   CCCCCC ==  ttt  ==       ==SSSSSSggg    EEEEEEEEE==   tt +==--uuu  ==GGGGGGGG
   CCCCC  +=  t    ==       ==SSSSSSggg    EEEEEEEEE+=       == uuuu  ==GGGGGGGG
    CCC   +==      ==      t=ttSSSSS gg    EEEEEEEEE+==      == uuuu t=ttGGGGGGG
           ===     ==     tttttt           EEEEEEEEE ===     == uuuutttttt
            ===    ==    === ttt           EEEEEEEEE  ===    ==    ==ttttt
             ===   ==   ===  ttt           EEEEEEEEE   ===   ==   ===    t
              ============                 EEEEEEEE     ============
                ===--==++                                 ===--==++
            RRRRRRR--RRRR                                    --
            RRRRRRRRRRRRR                                LLLLL-LLLLLL
            RRRRRRRRRRRRR                               -LLLLLLLLLLLL-ss
            RRRRRRRRRRRRR                             aaaLLLLLLLLLLLL-ss
            RRRRRRRRRRRRR                             aaaLLLLLLLLLLLLLss
            RRRRRRRRRRRRR                              aLLLLLLLLLLLLLLss
             R   R    R                                  LLLLLLLLLLLL
```

```
variant 15   deck 2: W C S R   deck 3: C N G L
                 R    R   R                            LLLLLLLLLLLL
               RRRRRRRRRRRRR                          LLLLLLLLLLLLLLss
               RRRRRRRRRRRRR                          -LLLLLLLLLLLL-ss
               RRRRRRRRRRRRR                        aaaLLLLLLLLLLLLLss
               RRRRRRRRRRRRR                        aaaLLLLLLLLLLLLLss
               RRRRRRRRRRRRR                         aLLLLLLLLLLLLLLss
               RRRR--RRRRRRR                                 --
               ++==--===                                 ++==--===
              ============                  QQQQQQQ     ============    EEEEEEE
             ===   ==   ===                 QQQQQQQQ   ===   ==   ===   EEEEEEE
            ===    ==    ===                QQQQQQQQ  ===    ==    ===  EEEEEEE
           ===     ==     ===               QQQQQQQQ ===MMMMM== uuuu=== EEEEEEE
 ww SSSSS  ==      ==      ==+              QQQQQQQ---- MMMMM== uuuu ==+EEEEEEE
 wwwSSSSSS==       ==       =+              QQQQQQQ-----MMMMM== uuuu  =+EEEEEEE
 wwwSSSSSS==      +==       ==WWWWWW+       QQQQQQQQ==- MMM--==--uuu  ==EEEEEEE
 wwwSSSSSS==     +OOOO      ==WWWWWo++      QQQQQQQQ==     --OO--     ==EEEEEEE
 wwwSSSSS--=======OOOO=======--WWWW-+oo          ----=======OOOO=======--EEEEEE
 wwwSSSSS--====t==OOOO=======--WWWW-+oo          ----=======OOOO=======--EEEEEE
 ww SSSSSS==  ttt OOOO      ==WWWWWo+oo          -- ==   tt+OOOO      ==EEEEEEE
 gggSSSSSS == ttt  ==       ==WWWWWW+            --  ==  tt +==  qqq  ==EEEEEEE
 gggSSSSSS == t    ==       ==              GGGGGGGG++=      ==-qqqq  ==EEEEEEE
 gg-SSSSSS  ==     ==      t=tt             GGGGGGGG+ ==     =---qqq t=ttEEEEEE
 gggSSSSSS  ==     ==     tttttt            GGGGGGGG  ==     == qqqqtttttt
 gggSSSSSS  ==     ==    === ttt            GGGGGGGG  ==     ==    ==ttttt
    SSSSSS   ==    ==   ===  ttt            GGGGGGGG   ==    ==   ===    t
    mm--      ============                  GGGGGGG     ============
    mmmmm      ====--==++                                ====--==++
    mmmmm         C--C                                DDDDDDD--NNNNNNN
    mmmmm        CCCCCC                               DDDDDDD--NNNNNNNN
            vvv CCCCCCCC                              DDDDDDD--NNNNNNNN
            vvv-CCCCCCCCC                             DDDDDDDD NNNNNNNN
            vvv-CCCCCCCCC                             DDDDDDDD NNNNNNNN
             v  CCCCCCCCC                             DDDDDDDD
                CCCCCCCC                              DDDDDDDD
                   CC
```
````

### 6. 14.1 the signature

**old**

```
def build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True):
    h = Hive2(seed, doctrine, size)            # Grid over EXTENT_BOX[size] + 2 (a tight static box per size)
```

**new**

```
def build_hive2(seed, doctrine="harvest", size="medium", grown=(), blocks=True, variant=None):
    h = Hive2(seed, doctrine, size, variant)   # Grid over EXTENT_BOX[size] + 2 (a tight static box per size);
                                               # variant None: variant_of(seed) (10.6; tests and tools ask for one)
```

### 7. 14.1 the decks are built through frames

**old**

```
    deck1(h); deck2(h); deck3(h)               # rooms, each room's structures and devices (4-6), then the deck's
                                               # rails step after its last carve (D7)
```

**new**

```
    deck1(h); deck2(h); deck3(h)               # rooms, each room's structures and devices (4-6), every lower hall through
                                               # its variant's frame (10.6), then the deck's rails step after its last
                                               # carve (D7)
```

### 8. 15 the plan's key

**old**

```
 "gen": 2, "w": 60, "d": 60, "skirt": 6, "seed": int, "doctrine": str, "size": str,
```

**new**

```
 "gen": 2, "w": 60, "d": 60, "skirt": 6, "seed": int, "doctrine": str, "size": str,
 "variant": int,                                   # the layout variant the seed gave (10.6); not in the hive's record
```

### 9. 21.2 the variants' checks (a row after l)

**old**

```
| l | the walk per deck is printed (cells per deck and level, nav and walkcheck seconds) | - |
```

**new**

```
| l | the walk per deck is printed (cells per deck and level, nav and walkcheck seconds) | - |
| m | the variants (10.6): for each of the fifteen beside the first plan, in every size, harvest and labour (`--variants all`, by night; a plain run takes one a size, `--quick` one of all, others every day), checks a - k again and, against the first plan of its size and doctrine: the same rooms with their kinds, decks and hall sizes; the same placements, each compared as seen from its own anchor with its front to the north (parts, slots, paths, footprint, stand: nothing mirrored); the same mains, tanks, doors, stations and belts; two decks parted by a solid cell everywhere but at the column, the stairs and the shafts; every spoke's view at least 20 cells or the first plan's; the Long Throat at least three wide and high enough for the racks of its rails; the Crown's dais out of reach without the key; no hall over (…) times as far from the gate; the extent within siting's; a real hive's seed building it cell for cell but for the dressing | (…) |
```

### 10. 21.3 the route graph over a variant

**old**

```
One plan per size (seed 1234; harvest and archive, which builds the most Tier C kinds):
```

**new**

```
One plan per size (seed 1234; harvest and archive, which builds the most Tier C kinds); and one layout variant (10.6), another every day, every one with
`--variants all`):
```
