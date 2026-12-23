# Replenishment Orchard (`orchard`)

The Hollow call it Kaeul-Nai, "the refilling grove". Deck 2, the Recovery Wing; six reclined couches; a care device. Block 580.

## What it is

One tree of twisted vertebrae. Its roots are six couches, its boughs an umbrella over them, its fruit the lamps they lie
under: furrowed amber pods in bone sepals, the amber settled bright in the lower half, a glass slung under each on three
sinews. One more root, roofed in pointed scutes, runs out between two couches to the hive's stand and comes up as a bone
cup: a valve with three hooked keys beside it, a rack of flasks in nets of cord with broth in them, a crust of salt at its
foot. The hive's own supply comes up through the floor in a hoop of bone claws: water and salt in two lean lines, the
broth in a thick amber one between them. Every half minute a mouthful of it comes in there, runs along the floor and
climbs the trunk to the crown; from each fruit it comes down again, a drop at a time, through a glass and a line into a left forearm. Women drained on the
frames and the Orrery, starved, dry or cold are filled here, so that they can give again. It is the gentlest place in
the factory, and nobody in it is under any illusion about why.

## Reading it from outside

| you see | it means |
|---|---|
| the fruit full and bright, or small and dull | how much broth hangs in the crown (`st.fr`) |
| drops falling in a glass, quick, slow or not at all | that couch's drip (`st.dr[k]`; 0.7 is the hive's own setting) |
| a fruit gone dark red, and the red running down its line | a unit of blood is going back to the woman under it (`st.tx`, bit k) |
| a line hooked over the rest's claw instead of in her arm | somebody has drawn it out (`st.ln`, bit k) |
| the ember seams along the roots | how warm the couches are set (`st.warm`) |
| a swell in the amber vessel, in at the floor and up the trunk, every half minute | the trunk is lifting broth (`st.up`): somebody lies here, the deck has power, and the hive owes no gel |
| one more swell, at once | somebody poured food into the cup (`st.po` counts the pours) |

## How it works

Rates are a game hour's (50 seconds of the clock).

* **The share.** What reaches her is the hive's drip x the deck's care power x (1 - 0.5 x how hard she pulls at the line);
  x 1.25 while her drip is opened to full. A shut valve or a drawn line: nothing.
* **What it mends**, at a share of 1: red cells 0.18 a day, clotting 0.5, plasma 0.75, and never slower than lying still
  anywhere does. Strain, a hoarse throat and her tone go at a resting body's rate whatever the drip does.
* **Food and water.** Hunger and thirst come down toward 0.2; energy rises 0.06 an hour net; what hunger and thirst did to
  her heals three times as fast. The couch warms her to its dial (36.6, at most 36.9) and never past it.
* **Cold.** The halls hold her core from the first second; what the couch thaws is her hands and feet, from the warmth she
  came in with, 0.6 C an hour. A woman brought in at 34.5 C has cold hands for three and a half hours, and the panel shows
  them ("Hands, feet") woman by woman.
* **Fluids.** 75 ml an hour, at most 1.5 litres a stay. After that the line is only kept open and she mends at the hive's
  setting.
* **Out of sight** she mends by the same sums, her bones with them; near or far makes no difference.
* **A transfusion.** One unit over one hour, once a stay, never past her full volume, never from a bank under 5 units, and
  only of a type that suits her: her line needs half an hour to taste it. The tree gives one to whoever has given most
  (red cells down by 0.15, plasma by 0.4); a player can ask for anyone who has lost blood.
* **The fruit.** The trunk lifts what six couches are owed; the drips let down what is taken. The fruit over a ring that
  refuses swells; a drip at full draws it down; with gel owed to the bank nothing climbs, and the hive feeds
  the lines past the tree from its own store and books the debt. Under a third, a Drone comes with
  a canister of gel and salt. What a player pours counts by the food in it (0.04 gel for each point of nourishment, a flask
  0.2); the plainest goes first, and nothing that would do harm is taken.
* **The end.** A stay is at most 20 hours. She is moved on when she is whole enough to be used: the panel's list "Whole
  enough for" counts it down in plain figures: her blood, and also her hunger, her thirst and her strength.

## What she does

Modes: `rest`, `whisper` (talking across the ring), `eat` (taking every drop on purpose), `refuse` (pulling at the line),
`despair`, `doze`. The knot of it: the better she gets, the nearer the day they use her again. So a woman who is nearly
well grows uneasy, and the stubborn ones pull the line to stay ill. She cannot tear it: it seals, and half of it stops.
She is never starved for it.

Events: `drip`, `transfusion`, `warm` (the cold has just left a woman's hands and feet), `warmer` (the dial over her was turned up),
`sealed`, `mended` (once a stay). Each has a floor of real seconds between two.

## What a player can do

| | |
|---|---|
| care | open her drip to full; return fluids; warm the couch; pour food from your pack into the root's cup; speak to her; tap the couch |
| release | close the valve (her drip stops, and so does her mending, until it is set again), ease the line out, open the cuffs - or trip the cuffs with the panel's override |
| loot | a Drip Flask and salt, only above what the women here need |

Nothing here can be sabotaged, and nothing a player does slows her or keeps her longer. A valve shut and left alone for an
hour, or a line drawn and left, is set again by the hive's own hand.

## What it never does

A needle line only; blood only of a matched type and never past her full volume; the line seals if she pulls it; the couch
never above 38 C; no mark that lasts; no hand on her.

## For whoever changes it

* `sentient/hollow/dev_orchard.py`: `after()` is the only place her deficits move; `tick`, `bg` and `catch_up` all go
  through it, in closed form, cut where something begins or ends (her type tasted, the cap, the unit).
* `body_at` puts the couches on a true ring (`RING`, `SEAT_Y`) round the middle of the layout's six cells;
  `kind_orchard.js` draws the same numbers.
* The hive's stand is 4 m from the middle. `CUP` and `TAP` in `kind_orchard.js` must stay within an arm of it, or the units
  only watch: `tests/kinds/orchard.py` measures it.
* The Looks (`fruit`, `veins`) colour the fruit's light and drive the vessel and the membrane's veins; their defaults stand
  in `dev_orchard.py` and in `LOOK` in `kind_orchard.js`, the same in both.
* The fruit's level is `dev.proc.fr` in units of gel, not a tray: a hive's belts empty trays.
* Haem is 0 in the row's `eats`: a transfusion draws its unit when it begins.
* `tests/kinds/orchard.py` holds the numbers above.
