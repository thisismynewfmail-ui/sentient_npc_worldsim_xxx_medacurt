# Mirror Hands (`mirrorhands`)

The Hollow call it Thaesk-Venn, "the kept hands". Two long sleeves of glass lined with fine filaments. A woman good at a
trade works it here on nothing, and every motion of her hands is kept and given to the looms.

Deck 3, the Atelier of Hands, behind dark glass at the Loom Hall: she sees the looms, and the women at the looms see her. One
place. Tended by Wrights (they crank a finished spool into the machines) and Drones (they carry it off).

## The chain

1. **Her hands.** The machine takes the best hand trade she has, weighed down by what the hive already knows of it
   (`_seat`): a cook who also sets bones sets bones here once the hive has all it wants of cooks. That is `st.sk`, and the
   motion her hands make: 0 weaving, 1 carving, 2 kneading, 3 stitching, 4 setting bones, 5 playing strings.
2. **How true.** Fidelity is `1 - 0.8 x spoil`, `spoil` being her own will to do it wrong on purpose. Out of the world `spoil`
   is 0.05.
3. **The library.** `eco.study.hands[skill]` grows by 0.25 a working game hour x fidelity. Looms run up to 1.3 times as fast on a
   full library of weaving, cradles and arbours mend faster on medicine. Cooking is kept for the Palate's recipe, but nothing
   reads it yet, so the panel claims no gain from it. What nobody refreshes fades. When a trade is all taken the machine goes on to her next one, or lets her go.
4. **The reel and the spool.** Two true hours fill the reel (`st.rec`); it is cut off into the cradle at the tail's end with
   her name and how false it is. While the last spool still lies there the full reel waits: nothing is wound over it, and it is
   cut the moment the cradle is empty, whoever sits there then.
5. **The looms.** A Wright cranks a fresh spool into every machine its trade serves (`install`); only then does a Drone carry it
   to the vaults (`collect`). A loom that works to a false pattern may jam: 0.02 a game hour x its falsehood. The Wright who
   mends it draws the bad pattern out; the next bad pattern it is given has a fate of its own. The hive's log says "Error not located": it never learns whose hands did it.

So a woman who quietly ties the wrong knot ends, hours later and a hall away, as a stopped loom.

## What it costs her, and what it never does

Strain 0.03 a game hour (0.018 while the sleeves are warm), and an ache in her hands of 0.05 + 0.3 x strain. At strain 0.4 it
asks nothing more of her and she is "spent". A session is three game hours at most and nothing lengthens it: a rest is paid by
the machine, not by her. The sleeves lie over her own sleeves, on her hands and forearms and nowhere else; nothing pierces and
nothing grips. While she is failing nothing is asked of her, in the world or out of it. A unit's hand works at the tail's cradle and crank, never on her.

`run_on()` is the one rule of what an hour does; `tick`, `bg`, `work`, the panel's forecast and its `exposure` all integrate with
it. `work()` cuts its step wherever something changes (a rest over, a reel full, a trade all taken, an unwatched Wright's hour
come), so one long step is many short ones. A rest that ran out inside a step still counts for the hours it lasted.

## Her mind

| mode | shown as | when |
|---|---|---|
| `perform` | work | disciplined, calm: she does it well because it is hers |
| `spoil` | defiant | proud, resisting: the wrong knot, with a straight face; it feeds her hope |
| `tire` | slump | strain, tiredness, little will to hold her hands up with |
| `watch` | watch | curious, or resting: she studies the reel, the threads, the looms |
| `despair` | despair | nine days of it, and little hope |

What she says of her own body follows the machine (`ah.mh`, kept by `tick` and `ease`): her hands work, or lie in her lap with the
sleeves drawn back, or the threads lie still.

Events: `taken` (she sees the reel has a quarter of her trade), `eased` (the sleeves drew back), `undone` (the reel ran backwards).

## The panel

Head: Fidelity. **Held**: strain with its stop, what her hands do beside what the filaments heard (the two waves match when she
works true), where it aches (from her own body's pain), her strain three hours on, what has been taken and what is wanted next. **Machine**: the
path from hand to loom, the filaments that agree with her, the reel, the library, what it buys them, every loom and whose hand
it works to, the falsest pattern in use, the cradle. With nobody there the fidelity gauge reads nothing, not nought.

| verb | class | what it does |
|---|---|---|
| `rest` | care | the sleeves draw back for a game hour, then come forward by themselves |
| `warm` | care | for two game hours the work costs her 0.6 of the strain; the warmth is the glass's and outlasts whoever sits there |
| `sleeves`, `free` | release | the sleeves first, then she is out |
| `scramble` | sabotage | the reel runs back; the library loses its last hour; she sees it |
| `spool` | loot | a Hand-Pattern Spool; the library forgets an hour of it and no loom is given it |
| `ov_open`, `ov_push` | sabotage | the overload every machine has |

Looks: the sleeves' glow.

## What the browser draws

`kind_mirrorhands.js`: one spine out of a plated mantle under her seat, along the floor beneath her feet and up into a harp of
two ribs that carries the reel; two pairs of horns with web between them sling the sleeves in tendon; a tail curls from the
root to the cradle and the crank on the Wright's side.

| part | shows |
|---|---|
| the sleeves | blown glass in three swollen rings between a bone mouth and a claw collar; lie round her real forearms and follow them; drawn back and tipped up when resting, empty, off, faulted or without power |
| the filaments | lit by the speed of the hand inside; they break up as she works false |
| the threads | run from each collar's claws onto the reel, wandering along it as they are wound; a tail of the winding runs down into the root |
| the reel | a dark body under pale strands: turns while she is copied, swells with `rec`; `scr` greys it and hangs its last turns loose |
| the tendons | tied into eyes grown on the sleeves; taut while it takes, slack when it lets be |
| the cradle | holds the finished spool (`st.sp`), with or without a woman in the seat; it is wound in, turning, when the reel is cut |

`hold` carries `fd` (fidelity), `wm` (warm), `wk` (the machine is following her) and `sp` (a spool in the cradle).
`pose_mirrorhands.js` moves her hands: `BEAT` is the server's `HZ`, so the panel's waves beat as she does. Her hands are at
home where her own shoulders, chest and lap leave the sleeves room, a little further out for the trades that swing toward
her. Her seat is at the anchor (0.64 high, 0.08 toward the reel): `dev_mirrorhands.SEAT` and the kind's `seats` are the same
numbers. The sleeves take the width, depth, way and roll of her own forearms, their mouths short of her elbows, whatever her
size. `tests/kinds/mirrorhands.py` seats eight women at all six trades in five moods and measures it: nothing in her, the
sleeves at least 12 cm apart, every tendon tied. `out` is the cradle, for the loading arms.
Budget: 9 draws and 14k triangles near (8 and 13.9k used), 4 draws far (2 and 3k used); nothing allocated in a frame.

## Tile state

`sk` the trade 0..5, `rec` the reel 0..1 (step 0.05), `scr` scrambled, `rest` the sleeves are back, `sp` a finished spool in
the cradle.

Its files: `sentient/hollow/kspec/mirrorhands.py`, `sentient/hollow/dev_mirrorhands.py`, `sentient/hollow/klines/mirrorhands.py`,
`web/js/hollow/kind_mirrorhands.js`, `web/js/hollow/pose_mirrorhands.js`, `tests/kinds/mirrorhands.py` (its own checks).
