(REPAIR, 1c5349d9: the model was made again; docs/hollow-kinds/bellows.md, "The model", describes it. Below, what is said of rings, pad, splinted rib, right-hand port, threads and the holed tank is out of date.)

# Ichor Bellows - design as built (WP-D4.4)

(The first builder's plan is design_first_builder.md; where the two differ this one is what the code does, and why.)

## One organism
A long-bodied thing lying on its back. A knuckled spine creeps out of the floor at the foot, runs under the bed and rears up behind
her head as the crest that carries the flasks. Five pairs of ribs stand open to the sides (one short, splinted and bound). Between
them a black pleated back with a roll under her knees; the bladder, an accordion of the same rings as the sleeves, hangs along the
spine. Five flasks on claws under the crest; six threads: five up to the flasks, one to the crook of her left arm.
Silhouette at 30 m: a low comb of pale ribs and one hooked crest with a cluster of green under it. Low, below everything near it.

| part | what it shows | from |
|---|---|---|
| sleeves (52 rings) | the wave: a squeeze climbing each limb, a quarter behind the last; slack when it stands | `wv`, `pr` |
| bladder (13 rings) | how much of her blood stands out of her | hold `bl` |
| five flasks | the crown, one after another; each a fifth | `fl` |
| fluid leaking off | the tank is holed | `punct` |
| no glass, dark claws | the crown is burst | `back` |
| drops in the threads | the draw runs | `wv` |
| the thread at her elbow | the line is in | hold `ln` |

## The chain
deck power, water, the hall's beat, the wave dial and her calm -> ml of ichor a moment -> her plasma, the bank and the lumen -> the crown
-> a Drone lifts full flasks -> the wounded bathe -> the bank sinks and the crown with it.  Water short: half the draw, half of the
thirst stays.  Body failing: eased, slack, the bladder home.  Player: valve -> bladder empties -> line out -> latches.

## Scenes a player can find
* A woman who fights the sleeves fills the flasks slower; the panel names her will as the cause.
* Take water from the vats and every bed's drip fails: they plead; mend it and it stops.
* Hole the tank: the crowns of the row dim together, and the wounded in the Mending Hall heal slower. The hive asks no more of the women for it.
* Open the valve and walk away: she lies in a slack bed until a Wright comes to shut it, and her end has not moved.

## Decisions
1. Five flasks of 60 ml (CLIENT 6.16), not six of 50: 300 ml either way; the vials are 50 ml each.
2. Ichor goes straight into the bank (a fluid never rides in a tray); the crown is a view of it, capped by the bank.
3. One closed form, `Bellows.ahead`, for tick, bg, exposure and exit.
4. Her head is the fixed point of the bed, not her hips: every height keeps head and feet inside it.
5. No separate lamp and no drop at the drip: the crown is the only light.
