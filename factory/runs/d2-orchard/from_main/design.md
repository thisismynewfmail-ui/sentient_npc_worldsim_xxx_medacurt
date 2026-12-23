# WP-D2.4 `orchard` - the Replenishment Orchard: design (early start; written before the stubs landed)

Alien name **Kaeul-Nai, "the refilling grove"**. Block 502, deck 2, hall `recovery`, six reclined places, tier A, a hero.
A care kind and a recovery kind: the floor never eases it and never lets anyone out of it.

## 1. The idea in one breath
The gentlest place in the factory, and the most honest about why. It is an orchard, and the fruit over her head is not the
fruit: *she* is. The tree waters six women until they are ripe to be drawn from again. Everything here is warm, slow, soft to
lie on - and the instrument board says, in plain figures, "ready to give again in 16 h".

## 2. The machine as ONE organism
Everything grows from one spine. No part stands alone.

| part | what it is | what it shows (true state) |
|---|---|---|
| root flare | eight knotted roots from the trunk's foot; six of them run out under the ring, thicken, and lift into the keel and ribs of a couch each (the couch is what the root became); webbing between the root shoulders, salt crust in the crooks | ember heat-veins along each root to its couch: `warm` |
| trunk | a twisted vertebral column (y 0 - 4.3), spinous processes outward, a dark tendon wrapped once round it, a bone knot at y 1.2 (the swallow) | the gel conduit inside, seen between the vertebrae: a swell every 30 s that climbs in 8 s while the pump lives; still in the dark |
| haem conduit | a thin black vein spiralling up the trunk on its own, joined to every bough | dark red light runs in it only while a unit is given (`tx`) |
| crown | six vertebral boughs bend out over the ring to r 2.2 and droop; torn webbing between their roots; one bough broken once and set in bone clamps (asymmetry) | - |
| fruit (6) | **not an ovoid**: a lantern of seven bone ribs, flat-shouldered, angular, drawn in at a clamp below, the broth seen in matte panels between the ribs, amber salt settled at the bottom; hung in a chitin cage | swelling `0.85 + 0.2 fr`; the light in it follows the drip of its own couch; sags and dulls as it runs dry |
| valve + drip chamber (6) | a bone clamp and thumbwheel on the fruit's **side**, a glass chamber below it | a drop of light falls every `2 / (0.25 + dr[k])` s; none while the line is shut |
| line (6) | a fine flex tube from the chamber to the left inner forearm, a small chitin collar at the arm | full of broth while it runs, coiled on the rest when she is not there |
| couches (6) | the shared `couch` seat grown over by the root's ribs; soft cuffs on the arm rests | cuffs open when empty; ribs warm with `warm` |
| the port | a bone funnel with a lid at `[0.45, 0.6, 0]` on the trunk: the ONE place a unit's hand works | the Drone's canister; the swell climbs at once after a pour |
| the rack | a slatted chitin locker on the trunk with flasks behind the slats | the count is the panel's (not in `st`) |

Silhouette at 30 m: **a tree with six hanging lanterns over a ring of low couches**. Matte bone and dark lacquer; the only
lights are the broth (dim, warm `#d8c890`), the embers under the ribs, and now and then one thread of dark red.
Boundaries: no eggs, ovoids, sacs with people in them, nothing breast- or udder-like (the outlet is on the side, through a clamp),
nothing wet near her, no hand near her.

Geometry (from the generator, `hive2/deck2.py recovery()`): trunk cell centre = centroid of the couch cells; couch k at r 2.6, bearing
`60 k + 30` deg; anchor = couch 0. My own `body_at` puts her on the exact ring point facing the trunk. Pose: reclined 30 deg, head to
the tree, forearms in cuffs; now and then her hand goes toward the line and stops at the cuff.

## 3. The procedure: a chain of causes, closed both ways
```
 bank (gel, salt, water) --settle pays eats x women--> [conduit: gel, water] --pump (power)--> six fruits (gel, water, salt)
                                             \--> [the ward's crock: salt always; gel too while the pump is down] --a Drone's `carry`--> fruits
 fruits --> per couch: valve (hive or player) x collar (shut by a tug) = drip --> hunger, thirst, plasma, platelets, haem, energy
 her body --> her temper --> refuse --> the collar shuts --> drip x (1 - 0.5 refuse) --> hunger rises --> she gives in --> ...
 haem bank >= 5 --> one matched unit, once a stay --> she is ready sooner --> she is moved on sooner
```
Numbers (a game hour = 50 clock s; every rate in closed form over dtc):
* flow 1.0 = the hive's setting (60 ml/h); a valve opened to full, or a line making up what it missed, 1.25 (75 ml/h). Published
  `dr[k] = flow / 1.25`. Cap 1.5 L a stay (kept in litres).
* med at flow 1: hb -0.18, plt -0.5, plasma -0.75 a day; at another flow `max(IN x flow, OUT)` in size: never slower than her own
  body does it. Rest, not the drip: strain -0.2, hoarse -0.2, tone -0.1, calls -0.15 a day; hush 0.
* body: hunger and thirst toward 0.2 at 0.15 a gh x flow; starvation and dehydration healed at 3 x the body's own rate; energy +0.06 a gh
  net; the core held in 36.6 - 37.7 (framework's band), the dial lifts her couch's aim to at most 36.9.
* **refuse** r: flow x (1 - 0.5 r); out of the world r = 0.1. The fed clamp (<= 0.45) still holds. Rest effects are not touched.
* a tug (r passes 0.35, at most once a game hour and once in 20 real s): the collar shuts with a click, event `pull`, a bruise 0.12 on
  her left forearm that fades within 2 gh. Nothing is ever taken out of or put into her arm by a hand.
* transfusion: her type is known from the Carousel's ledger (`ledger[nid].bt`) at once, else the collar reads it in 1 gh; then, if hb > 0.15 or
  plasma > 0.4 and the bank holds >= 5 units: 1 unit over 2 gh: hb -0.07, plasma -0.03, +100 ml of blood, never past full. One a stay. An unfinished
  unit goes back to the bank.
* stores in couch-hours: gel 24, water 24, salt 48. Piecewise linear, so one long step equals many short ones (events solved exactly).
  Pump needs a bank >= 0.1; in the dark the drips run on by gravity for hours, then thin; a Drone carries jars. A long refusal: the fruit is
  full, what was paid for her drops back sour - her refusal costs the hive.
* the player shut a valve and walked off: after a game hour (and 30 real s) the tree opens it and makes up what she missed; a line eased out and
  cuffs left shut: the tendril finds the arm again after 2 gh. No player's verb slows her or keeps her longer.
* ready: hours until the exit rule holds, from these same rates - the honest figure on the board.

Stay: cap 20 gh. Exit "replenished": plasma < 0.12, hb < 0.08, plt < 0.1 and (in the world) hunger < 0.3, thirst < 0.3, energy > 0.6 - out of the
world, where a body cannot be read, held >= 9 gh stands for the body's part (by then these rates have filled anybody). To `@wants`, else a niche.
Not a needs-power kind: gravity and chitin hold it up in the dark.

## 4. Verbs: effect and clue
| verb | effect | the clue |
|---|---|---|
| `full` care | her drip 1.25 until her measure is given; the extra gel is drawn from above the reserve | the thumbwheel under her fruit stands at half |
| `transfuse` care | one matched unit now | the dark vein round the trunk; "Haem bank" in the header with its mark at 5 |
| `warm+` care | the couch warms toward 36.9 | embers in the couch ribs brighten |
| `close` -> `easeout` -> `free` release | valve, line, cuffs; +0.35 alarm | the strip under the drip meter shows the three steps |
| `dripflask` loot | one flask from the rack (gel 0.2, water 0.3 above the reserve) | flasks behind the slats; the rack fills by itself, one in 2 gh while the fruit is over half full |
| `salt` loot | one salt above the reserve | salt crust at the port |
Nothing here can be sabotaged: the Tamper tab says so and why ("whatever you broke here would be taken from them").

## 5. Her mind (modes; three voices each - more in the text file)
| mode [hold.m] | when | plain / stubborn or wry / kind |
|---|---|---|
| `rest` [drift] | worn out, warm, not afraid | "It's warm. I'd forgotten warm." / "Best bed I've had in a month, and I'd burn it." / "Close your eyes, love. I'll watch." |
| `eat` [endure] | hungry or dry: hunger wins | "Drip. Drip. I can feel it going in." / "I'll take their broth. I'll need my legs." / "Take it, girl. Starving won't spite them." |
| `whisper` [talk] | a neighbour across the ring | "What's your name? Say it. Say it again." / "Six of us and one tree. Worst tavern in the world." / "Look at me, not at the bag." |
| `refuse` [resist] | fed enough to fight; proud | "No. Not one more drop." / "Fatten someone else." / "If I'm dry they can't use me. If we're all dry -" |
| `reckon` [watch] | she works out what it is for; the longer she is filled, the more | "They're not kind. They're filling a jug." / "Nobody waters a thing they mean to keep." / "When the wheel stops I count: sixteen hours, then the glass rings." |
| `despair` [despair] | hope low | "I feel well. Gods help me, I feel well." |
| `sleep` [doze] | night, spent, unafraid | (none) |
Scores: refuse = 0.6 resist + 0.3 proud - 0.5 hunger (- 0.3 thirst); eat rises with hunger and thirst; reckon with watch, with how ready she is,
and with how often she has been here. So the better it feeds her, the harder she fights it.
Events: `drip` (the first drops), `transfusion`, `warm`, `pull`, `thin` (the fruit over her runs dry), `filled` (she is ready: the worst moment of
the stay is the one in which she feels well).

## 6. Scenes a player should find (nobody scripts them)
1. The starved one gives in, is fed, gets her temper back, pulls the line, goes hungry, gives in.
2. One woman's refusal spreads along her ties; three collars shut, their lanterns stand swollen and dull, the hive's gel is wasted.
3. The deck goes dark: the swell stops half-way up the trunk, drops still fall, slower and slower; Drones come with jars.
4. The dark red thread lights to one couch and the ring goes quiet: "Whose is that?"
5. She is well, and she knows what happens to the ones who are well.
6. A player opens a drip and she sees a person do it; later that player is at the cuffs with a flask in the other hand.

## 7. Open questions and my answers
1. The mode ECONOMY calls `talk`: `_pick_mode` keeps `talk` for speaking with the player and re-chooses it every second; it has no line gap. I use
   `whisper` (hold.m `talk`). Reported in needs.md.
2. `haem` in `eats` (integration lists "1 a transfusion"): the settle draws `eats` every hour and the care reserve would lock 6 gh of it. An event draw instead.
3. `tray.drip`: the row's tray takes resource names only; the rack is `dev["tray"]["drip"]` at run time, the row keeps what the stub has.
4. `heat` in `recovery.treats`: ECONOMY sends heat to the cradle first; prio is one number a row. Left out here (the cradle treats it).
5. Exits by body fields are False out of the world: the `held_h` alternative above.
6. Client radius 1.9 against the generator's 2.6: the generator wins (that is where the cells are).
7. The rack's count and the state of a valve are not in `st` (four keys only): the rack is slatted, a shut valve and a shut collar both read `dr[k] = 0`-ish.
8. `falter` as a note for refusing? It lowers trust in her *ledger* (Carousel). Refusing here leaves no note: nothing harsher ever follows it.
