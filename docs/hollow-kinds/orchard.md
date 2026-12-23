# Replenishment Orchard (`orchard`)

The Hollow call it Kaeul-Nai, "the refilling grove". Deck 2, the Recovery Wing; six reclined couches; a care device.

## What it is

One tree of twisted vertebrae. Its roots are six couches, its boughs an umbrella over them, its fruit the lamps they lie
under: amber, ribbed, sepalled. Every half minute the trunk swallows a mouthful of broth and lifts it to the crown; from
each fruit it comes down again, a drop at a time, through a glass and a line into a left forearm. Women drained on the
frames and the Orrery, starved, dry or cold are filled here, so that they can give again. It is the gentlest place in
the factory, and nobody in it is under any illusion about why.

## Reading it from outside

| you see | it means |
|---|---|
| the fruit full and bright, or small and dull | how much broth hangs in the crown (`st.fr`) |
| drops falling in a glass, quick, slow or not at all | that couch's drip (`st.dr[k]`; 0.7 is the hive's own setting) |
| a fruit gone dark red | a unit of blood is going back to the woman under it (`st.tx`, bit k) |
| the ember seams along the roots | how warm the couches are set (`st.warm`) |
| a swell climbing the amber vessel up the trunk | somebody lies here and the deck has power |

## How it works

Rates are a game hour's (50 seconds of the clock).

* **The share.** What reaches her is the hive's drip x the deck's care power x (1 - 0.5 x how hard she pulls at the line);
  x 1.25 while her drip is opened to full. A shut valve or a drawn line: nothing.
* **What it mends**, at a share of 1: red cells 0.18 a day, clotting 0.5, plasma 0.75, and never slower than lying still
  anywhere does. Strain, a hoarse throat and her tone go at a resting body's rate whatever the drip does.
* **Food and water.** Hunger and thirst come down toward 0.2; energy rises 0.06 an hour net; what hunger and thirst did to
  her heals three times as fast. The couch warms her to its dial (36.6, at most 36.9) and never past it.
* **Fluids.** 75 ml an hour, at most 1.5 litres a stay. After that the line is only kept open and she mends at the hive's
  setting.
* **A transfusion.** One unit over one hour, once a stay, never past her full volume, never from a bank under 5 units, and
  only of a type that suits her: her line needs half an hour to taste it. The tree gives one to whoever has given most
  (red cells down by 0.15, plasma by 0.4); a player can ask for anyone who has lost blood.
* **The fruit.** The trunk lifts what six couches are owed; the drips let down what is taken. The fruit over a ring that
  refuses swells; a drip at full draws it down; with gel owed to the bank nothing climbs. Under a third, a Drone comes with
  a canister of gel and salt.
* **The end.** A stay is at most 20 hours. She is moved on when she is whole enough to be used: the panel's list "Whole
  enough for" counts it down in plain figures.

## What she does

Modes: `rest`, `whisper` (talking across the ring), `eat` (taking every drop on purpose), `refuse` (pulling at the line),
`despair`, `doze`. The knot of it: the better she gets, the nearer the day they use her again. So a woman who is nearly
well grows uneasy, and the stubborn ones pull the line to stay ill. She cannot tear it: it seals, and half of it stops.
She is never starved for it.

Events: `drip`, `transfusion`, `warm`, `sealed`, `mended`.

## What a player can do

| | |
|---|---|
| care | open her drip to full; return fluids; warm the couch; pour food from your pack into the root's cup; speak to her; tap the couch |
| release | close the valve, ease the line out, open the cuffs - or trip the cuffs with the panel's override |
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
  `kind_orchard.js` draws the same numbers. The layout sets blocks under them (a socket 0.625 high under each couch, the
  anchor's chair under the first): the burls and the buttress behind the first couch are there to swallow them.
* The fruit's level is `dev.proc.fr` in units of gel, not a tray: a hive's belts empty trays.
* Haem is 0 in the row's `eats`: a transfusion draws its unit when it begins.
* `tests/kinds/orchard.py` holds the numbers above.
