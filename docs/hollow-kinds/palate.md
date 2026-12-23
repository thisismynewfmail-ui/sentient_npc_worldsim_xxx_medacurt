# Palate (`palate`)

Status: live, wave D2 (WP-D2.3). Row `sentient/hollow/kspec/palate.py`, machine `sentient/hollow/dev_palate.py`, words
`sentient/hollow/klines/palate.py`, model `web/js/hollow/kind_palate.js`, pose `web/js/hollow/pose_palate.js`, its own
checks `tests/kinds/palate.py`.

The Hollow call it Ulehhssa-Oss, "the tasting fold".

## What it is

A seat grown into the wall of the hive's gut. At the bottom of the factory the hive digests what it gathers - food from
pockets and raided carts, the vaults' spoilage - into the grey-green gel its captives are fed. It does not know what
people can stomach, so it asks: a woman sits in a fold of the gut, clothed, her forearms loosely cuffed in two troughs, her
head free. A small bone cup on a jointed arm is held out, a spoonful of the last batch. She may take it or turn her head.
Her face teaches the gut. In time it learns the taste of her own town, and that comfort is what the hive wants most:
people who taste home stop refusing.

## The chain

1. **Food goes in.** The belts bring it. When fewer than two items wait in the gut, a Drone feeds it by hand (`carry`,
   2 food). A player may feed it real food too.
2. **The gut turns.** Four items a game hour at full pace. Power, water and the hall's warmth slow it. Thin stores slow it
   to what they give. It works with nobody in the fold; the ring that rolls along the coil is this pace.
3. **An item becomes gel** by its own nutrition: 0.04 a point, times (1 + 0.5 x gel quality). A loaf has 6 points.
   Food that has gone bad gives less, and shows as "foul".
4. **Two items make a batch.** Between a tenth and a third of each batch the cup is held out. It stops at least 4 cm
   short of her mouth and never touches her.
5. **She answers.** An honest taste raises the hive's gel quality (`gel_q`) by up to 0.02 a game hour. Turning her head
   takes up to 70 % of that away, a still face up to 60 %. Better quality means more gel an item, for every captive.
6. **It learns her home.** `home[her town]` rises 0.05 a game hour. From 0.1 on, some batches taste of the town. They hush
   her a little, and make her grieve.
7. **Her stomach decides when it stops.** Nausea rises 0.05 a game hour, faster on foul food. At 0.4 the cup goes away by
   itself. It comes back under 0.3. Nothing is ever forced.
8. **An idle gut rests.** With no food in it and none in the hive, or no water to turn it, it digests what it still
   holds and goes still. The hive then sends nobody to it. Water and a batch's worth of food wake it, or a player's gift.
9. **Salt** crusts on the ribs, half as fast with nobody in the fold. The tray holds ten; a Drone clears it.

## The player at it

| control | class | what it does |
|---|---|---|
| Withdraw the cup | care | no more cups for this session |
| Rinse | care | clean water: her thirst eases; none for a woman who is not awake |
| Feed the gut | care | your best sound food goes in: better gel for everyone |
| Speak to her, Tap the trough | care | fixed words and taps; she hears them |
| Lift the cup, Open the cuffs | release | the two steps that free her |
| Loose the fold | release | the loud way: at once, and the hive hears |
| Close the crop valve, Turn the crop's valves | sabotage | shut the crop, then the three valves in the order a small light goes over them, left to right as you face it: every home flavour goes stale |
| Draw a portion of gel, Draw a Gel of her town, Take salt | loot | from the vault and the tray. The named pot is proof to her family that she lives |

No control makes it work her harder. A wrong valve order gurgles; three wrong ones lock the valves for a while. A Wright's
service opens the crop and sets the valves back.

## Place, model and pose

* **Place:** deck 3, the Gut Hall at the Vital Column's foot (`landing_d3`), two or three in a hive, each with its back
  to the great gut. A chair-shaped block, a stand cell in front, one place.
* **Model:** one organism: a coil of roped, banded muscle, sheets of mesentery between its runs, stitched lips round its
  lit panes, a couch of the same muscle (a twisted stalk under the cushion, a tongue of the lowest run behind her), two troughs with loose hooks, a jointed arm with the cup and
  its small warm lamp, a crop with three valves. Food goes in at the hopper on her left and is brown in the first panes;
  after the crop's turn it is green; the salt drops into the dish on her right, cake by cake, and crusts on the ribs. All
  of it is drawn from the machine's real state, and without power all of it stands still. Far away it is a plain hull of
  the same outline with its glow. The looks: the colour of the slurry, how far the swallowing swells, the crust on or off.
* **Pose `palate`:** reclined, clothed, knees together, head on a rest. Her head turns away when she refuses.

## The row

| | |
|---|---|
| block | 589 `hdev_palate` "Palate", chair, light 4 |
| tier, places | A, 1 (pose `palate`) |
| release | "Open the cuffs", 2 s |
| power | 0.005 a place at work, let go second when a deck runs short |
| makes a game hour | gel 0.96, salt 0.15, gel_q 0.02, home 0.05 |
| uses a game hour | food 4, water 0.05 |
| holds | adds room for salt 6, gel 10; a tray of gel 4, salt 10 |
| session | at most 4 game hours; sooner when her nausea reaches 0.4 |
| who | strain under 0.25, energy over 0.7; cooking and thoughts of home make her apt |
| chores | `carry`, `collect` (Drone), `service` (Wright), and the shared `repair`, `regrow` |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `on` | 0 | the gut is at work; off while it lies idle or is stopped |
| `bt` | 0.1 | how far the batch in the crop is, 0..1 |
| `home` | 0 | this batch tastes of a town |
| `cup` | 0 | the cup is held out to her |
| `gel` | 0.1 | how full the hive's gel vaults are, 0..1 |
| `sour` | 0 | the crop's valves have been turned |
| `salt` | 0 | the cakes of salt in its tray, 0..10 |
| `clue` | 0 | the order its valves light in |

Gel itself never lies in the fold: it goes straight to the vaults on the belts, so the four portions on the small shelf show how
full the vaults are. The salt does lie here: the dish holds as many cakes as the tray.

## Her mind

Modes: `taste`, `refuse`, `feign`, `nausea`, `remember`, and the shared `watch` and `despair`. Will flags: `refuse` and
`feign`, by the factors above; out of the world she counts as 0.15 and 0.05. Events: `cup`, `home`, `foul`, `sour`,
`eased`, `fed`, and the player's words.

## What it never does

It never touches her mouth, never forces a spoonful and never feeds her carrion. The cup goes away before she can be sick.
The hush of the home flavour is capped at 0.6 and fades after release. She stays dressed, and nothing here harms her for good.
