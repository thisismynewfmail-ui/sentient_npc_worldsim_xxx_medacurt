# Ichor Bellows (`bellows`)

Status: built (WP-D4.4). `sentient/hollow/dev_bellows.py` runs it, `web/js/hollow/kind_bellows.js` draws it.

The Hollow call it Uloura-Seth, "the breathing sleeves".

## What it is

An open ribbed bed. Dark sleeves over bone hoops press her arms, and her lower legs where no long cloth is in the way, in
slow waves, over her clothes; a fine line draws plasma, the hive's ichor is filtered from it, and the rest goes back.

The Hollow mend in a bath of ichor - the clear fraction of human plasma, carrying a trace of lumen. Rows of women lie on
open ribbed beds while segmented sleeves of dark membrane over bone hoops - like huge ribbed caterpillars - breathe in
slow travelling waves from wrist to shoulder and from ankle to knee, over the clothes; a single fine line in the inner
elbow draws plasma that a membrane filters into ichor, the rest returned, and glinting droplets race up hair-fine
capillaries into a crown of faintly green flasks at the bed's head. Rows of beds pulsing out of step: a hall that
breathes. The aliens' own healing, the Spinneret's gland, the Bloom's flasks and the Arbour's resin drink it; a wounded
alien mends more slowly while ichor is short, and the hive's ichor target never rises with its wounds - fighting the
Hollow never draws more from the women.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Lower Ward off the Sanguine Hall, beside the aliens' Mending Hall (rest
  niches): rows of six to ten beds head to head.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, lying (supine, a bolster under the knees, arms and lower legs in the sleeves over her
  clothes; in a long skirt, dress, robe or coat only her arms).
* **Tended by:** Drones (flasks to the niches), Keepers, Wrights; wounded units at the niches.

* **Where she lies:** the anchor block is the bed's head. Whatever her height, the top of her head lies at the same place
  under the flasks and her feet over the next cell (`Bellows.body_at`: her hips 0.7425 of her height, less 0.45 m, toward
  the foot), so nothing of her stands out of the bed.

## How it works

One rule, `Bellows.ahead()`, moves her body, the hive's ledger and the panel's promise of what is still to come. It is a
closed form, so a second near the player, a turn of the ledger far away and a whole game day in one step agree. Rates are
a game hour's (50 clock seconds).

* **The draw.** 35 ml of ichor, times the ledger's rate (power, the cisterns' water, the hall's beat, its blood and its
  skill), times the wave dial, times (1 - 0.4 tense): a woman who holds her arms stiff against the sleeves gives up to 0.4
  less. Every ml costs her 0.024 / 35 of plasma deficit. 150 ml is a cell of lumen.
* **The end.** The draw ends for good at the first of: 300 ml in the session, plasma deficit 0.45, thirst 0.7, a systolic
  pressure under 95. Her session is then over and the hive moves her on (an orchard, a cradle, a berth).
* **The drip.** The full draw makes her thirsty by 0.04 a game hour and the drip gives it all back while the cisterns are
  full. A half-dry cistern slows the draw by half and leaves her half of that thirst.
  The bed feeds her, so her thirst itself never passes 0.45; what low cisterns do to her is in her mouth: how thirsty she
  is, felt a third while the drip runs full and wholly when no drop comes. Over a half of that she says so, asks for water,
  her face shows it, and the panel names the cisterns. With the cisterns at their reserve the pump stands, too.
* **The bladder.** While the pump runs, up to 100 ml of her own blood stands in the bladder under the bed (less with the
  pressure dial), counted in her blood loss. It is hers. When the pump stops for any reason it runs back within 20 clock
  seconds, and on every way out of the bed whatever is left is given back at once.
* **The crown.** Ichor goes by vein into the hive's bank as it is drawn. The five flasks at the bed's head (60 ml each) are
  a view of the last of it: a Drone lifts the full ones and carries them to the Mending Hall, and nothing is counted twice. When
  the bank runs low (the wounded bathe, the tank is holed) the crown sinks with it.

## What a hand can do

| act | class | what it does |
|---|---|---|
| Pressure governor, Sleeve wave rate | care | down to 0.3 of the hive's. Slower waves draw less, and her session still ends when it would have |
| Return the last draw | care | the bladder runs back and stays empty for the rest of her session |
| Open the drip a little | care | her thirst down by 0.12, from the cisterns; refused while she is unconscious |
| Settle the line in her elbow | care | an align lock; the better it sits, the less it troubles her |
| Free her | release | open the bleed valve, let the bladder empty, withdraw the line, open the four latches |
| Spring the latches | release | the override: all of that at once, loudly |
| Puncture the ichor tank | sabotage | 150 ml of the bank lost, once, until a Wright patches it |
| Back-flush the pump | sabotage | only with no line in anyone: the crown bursts and what stood in it is lost from the bank (booked as spoiled) |
| Catch the sleeve cam | sabotage | a timing lock: the pump jams until a Wright frees it |
| Turn the foot plate's rings, or show it a sigil | sabotage, release (the sigil) | the bed takes nobody for three game hours |
| Take ichor vials | loot | up to two full flasks, one vial of 50 ml for each, out of the bank |

A bed stopped by the valve stays still until a Wright closes it (`restart`, 3 game hours at the latest) or a Keeper puts
someone in. A burst crown is mended by the restart, a holed tank by a Wright's service (or unseen, after 6 game hours).
The hive's own work here: a Wright restarts it (`restart`) and retunes the dials, tank and crown (`retune`); a Drone, or a
Wright, carries the full flasks (`collect`, from 60 ml up). The looks: the glow, the sleeves' membrane, the bone, how bright
the drops run, how loud it wheezes; none of them touches her.

None of the player's acts starts the pump, raises a dial or moves the end of her session later.

## Her

Six modes: `endure`, `drift` (the slow waves lull her), `plead` (a dry mouth), `struggle` (her arms held stiff: the flasks
fill slower), `despair`, `watch` (she follows the drops up into the flasks). Words for five events: a wave, a flask
filled, the sleeves going slack, her blood running back, a dry mouth. Her words: `klines/bellows.py`, under `bellows.<mode or
event>` and `sight.bellows`. Her will: `tense`.

## The model

One long-bodied thing lying on its back. A knuckled spine creeps out of the floor at the foot, runs under the bed and rears up
behind her head, where it splits into claws; each claw holds one of the five flasks in a dark cup. Ribs stand open along both
sides, no two alike: some arch up to the rails, some lie splayed and low, one pair rears, one has broken and is splinted. Skin
hangs torn between them in two places. She lies on a dry black hide in two halves, laced to each other over a gap; it ends at
her shoulders, and behind that her head hangs free in an open cradle of thin ribs. Six bony toes grip the
floor under the crest. The roll under her knees swells until it carries them, whatever her height.

The bellows it is named for stand on those roots, one at each side of the crest: two great pleated bags of black hide under
bone lids, hung on one beam that rocks across the crest. As the one is pressed flat the other draws, and a wind trunk leads
from each along the floor into the bladder that feeds the sleeves. Every stroke is one wave through the sleeves and one large
drop on its way. When the pump stops, both sink level and everything stands with them.

The four sleeves are veined skin over bone hoops: one round each arm, bent with her elbow, and two wide ones round both her
lower legs together, at the ankles and below the knees; each is fed by a black hose that comes from the bladder
under the bed and over the rail. The wave is a squeeze that climbs each limb a quarter behind the last. With nobody in them the
sleeves lie slack on the hide. Nothing ever goes under a hem or round it: where cloth hides her calves the two leg sleeves hang
over the rails by their hoses like shed skins, the roll sinks away under the cloth, and the sleeves on her arms begin where the
cloth ends. The panel says so. Without power the wave stands still.

The way of the ichor can be followed without a word: her blood goes out by the line, the clear drops climb a hair-fine thread from
the knot behind her head to each flask, and from the crest a black vein with a cord of light on its back runs them down into the
floor, to the hive's bank. The drops run by the pump's strokes, a large one to each, and stand where they are when it
stands. (So the kind has no `in`, and its `out` is the place behind the crest where a full flask is lifted off.) Her own line runs from the inside of her left elbow out over the
rail to a port on her left side, never over her; drawn out, it is let back to the port and hangs there. A holed tank shows on the
crown: one flask is split, runs quite dry in twenty seconds, and a thread falls from it to the floor. A burst crown is five jagged
stumps that spill until they have run out. A jam, or a flask lifted, shakes the whole animal for a moment.

Near: 6 draws, under 8,000 triangles. Past 24 m: one pale line (foot, rails, crest), the dark bed
in it, and the fluid of the flasks, which burns brighter with distance: 3 draws. Heard close
by: two reeds that breathe with the wave and a low heave from the bladder; the effects are `hollow_flask` (flasks lifted or
burst) and `hollow_jam`.

## What it never does

No lymph cannula and no needle fields: one fine needle line in the inner elbow draws plasma that is filtered and
returned; the sleeves press only over the clothes and are capped; thirst 0.7, a plasma floor or blood pressure under 95
stops it.

## The row

| | |
|---|---|
| block | 500 `hdev_bellows` "Ichor Bellows", carpet, light 4 |
| decks, halls | 2: `lower_ward`, `sanguine` |
| tier | A |
| places | 1, pose `bellows` |
| release | "Open the four limb latches" |
| power | 0.005 a place at work, let go third when a deck runs short |
| makes a game hour | ichor 35, lumen 0.23 |
| uses a game hour | water 0.04; heat 0.005 |
| holds | adds room for ichor 300; no tray (ichor goes straight into the bank) |
| wanted most by | the harvest doctrine |

How the rates are read: ml of ichor; the water is what the draw takes, given back at her lips.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `wv` | 0.1 | the wave's pace, 0..1 |
| `pr` | 0.1 | its pressure, 0..1 |
| `fl` | 0.05 | the crown of flasks, 0..1 (each of the five is a fifth) |
| `punct` | 0 | the tank holed |
| `back` | 0 | the crown burst |

Its files: `sentient/hollow/kspec/bellows.py`, `sentient/hollow/dev_bellows.py`, `sentient/hollow/klines/bellows.py`,
`web/js/hollow/kind_bellows.js`, `web/js/hollow/pose_bellows.js`, `tests/kinds/bellows.py`. The design: plan.md WP-D4.4,
controls.md 4.2.4, client_arch.md 6.16, integration.md 2.1-2.3 (docs/factory-design/design/).
