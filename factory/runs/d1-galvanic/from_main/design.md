# Galvanic String - design (first builder, main machine; nothing run yet, everything below is read or decided, not proven)

## 0. What it is, in one verb
It **adds**. Eight women sit in a row; each is one cell; the voltage adds from shell to shell, the current is what the weakest of them can give. Everything big on the machine shows one of those two numbers.
No current is ever shown entering, crossing or moving a body: light starts at the PLATE, in front of the palms, and runs away from her into the machine (audit E3).

## 1. The body (one organism, 19 m)
Frame of the layout (deck3.coil): slot k at zs+2k, the pile at zs+17, the stand 2 cells in front of slot 4. In the model: slot k at x = s(2k-7), pile at x = s*10, stand at (s*1, 0, -2), s = +1 facing EAST
(default variant '') and -1 facing WEST (variant 'm'); `variant(dev)` reads the sign of g.sc[7]-g.sc[0] in local x. Geometry is a function of s; nothing is mirrored by a negative scale (normals).
* **Tail** (outside slot 0): a low coil rooted in the floor with `rootFlare`, 0.8 m high: the return line comes home here.
* **Spine**: one `spineColumn` along the wall behind the shells at z ~ .75-.95, S-curved, y 1.5 at the tail rising to 2.6 at shell 7, arching up to ~4.2 over the pile and gripping its capital with claws. One pale
  contour from 30 m: a scorpion lying along the wall with its lit organ in the tail-tip.
* **Eight wing-case shells**: `carapace`/`ribBand` split backs of black chitin growing from the spine over each seat, open in front, dorsal spines taller toward the pile; no two alike (one splinted, one rib short, one plate
  replaced with `cart`). They stay >= .46 from her head sideways and >= .38 behind her below y .38 over the seat.
* **Electrocyte columns** between the shells (7) and one before the pile: thin stacked plates with membranes between them, each column taller than the last (.7 -> 2.1 m): the VOLTAGE STAIRCASE. Lit height of column k = closed
  cells up to k, brightness = current. One open cell and all go dark from the break outward.
* **The pile** (s*10): bone and glass discs in a vertebral cage, flat capital, earth rod beside it; 6 arc ribbons crawl on its rim; lit height = st.pile. Flat-topped, wide (r .55), 2.4 m: not a pole.
* **The plumb**: a bone bob on a tendon rail under the spine that slides (.4 m/s) and stops over the weakest closed cell (argmin q). The blame made visible; her lines speak of it.
* **Switch root** at the front between shells 3 and 4: knife switch (80 deg up when stopped), brine funnel, rack of bypass plates = the units' service points (never on her).
* Per seat: stool grown over the block (surface **0.64**: the anchor/socket block is 0.625 high - needs.md 2), a foot rail .25 under it, two palm plates of ribbed resin at x +-.25, y +.34, z -.27 from the seat (PLATE in the
  pose file, imported numbers shared), forearm cushions: SEALED membrane pads, matte, `sinew` under a `cart` rim - no fluid, no gloss (audit B3), a soft strap over each wrist, the bypass box with a hinged cover at her left.
Three lights: work = green-white under each lifted shell on the plates (per q), life = the vein in the cable, state = the pile. Palette lumen #80ffb0.

## 2. What the state looks like
| state | sign |
|---|---|
| running | beads run tail -> pile at .5+2.5 cur m/s (<= 2/s past a point, <= .4 m wide), columns lit to their step, arcs .2+.8 pile |
| weakest cell | the plumb hangs over her; her column glows dull |
| a cell opened by hand | the light stops at her shell and drains back over 1.5 s; columns past her dark; the arcs die into the rod over 1.5 s; a clack |
| bridged | a metal plate lies across her bypass; the bead jumps past; her plate dark |
| shunted herself (strain .7) | a small gate at her box drops, amber pinpoint |
| empty seat | shell folded .15 rad, plate dark, bridged by default |
| stopped | knife switch up, cable black |
| power failing / fault | .4 depth stutter is the engine's; nothing extra |

## 3. The procedure (closed forms, U8)
* q_i = panel_math.galvanic_q(stamina, strain); cur = q_min over CLOSED cells; power = panel_math.galvanic_power(cells) through `eco_units`/`eco_power` (it replaces workers(): return 0 when not running, failing, eased).
* drain d_i: strain +.06 a gh, tapered above .5, shunt at .7. Solve in closed form: ds/dt = r for s < .5, ds/dt = r(1-3(s-.5)) above (never reaches a stop before .7), so one 1200 s step = 1200 one-second steps.
* `warm` 34 -> 38 only up: r x (1 - .05(T-34)). `share`: 20 % x share of the weakest neighbour's rate moves onto the sharer (sum conserved), only between closed neighbours.
* will `open` > .5 and not bridged: the current is 0 while it lasts; she closes again -> the light runs back. `cantor.note(hive, nid, "open")`. A stopped SWITCH (halt, sabotage) needs the Wright's `restart` (charge .2).
* cells/br/open/q/cur/pile come from one function `state_of(H, hive, dev)` used by work(), snap, panel - never twice.
* The pile charges from what the decks leave over (economy._strings); this kind only shows it. Loot only above the care reserve.

## 4. The panel (tabs held machine hive tamper looks)
Slot map `series8` "The string" (name, quality, drain, brine, contact light, bridged). Widgets: Her drain (marks .5 'tapers', .7 'shunts itself'), flow diagram of the circuit (8 cells -> pile -> trunk), series strip, the pile, troughs,
spark of the current over the last minutes, wave of the bead (sound label "(a buzz, louder with the current)").
Verbs: cover -> lay -> closec (care, the bridge; no alarm) ; lift -> free (release; needs bridged) ; tap (phrases: hope, together, wait) ; rest her plate (care: her draw off for a while, the current falls for all - the kindness
that costs the deck light) ; open (sabotage, clack, alarm +.05) ; tap the pile (loot). Dial warm (care, up only). Seqs bridge, out. Override release "Throw her bypass". Presets Hive, Violet.
Exposure from the machine's own rate only (needs.md 4).

## 5. Her mind
Modes: endure, share (endure), slump, open (resist), despair, watch, whisper (talk), plead, hum. Events drop (all eight feel it), run, shunt. Wills: share, open.
Voices (examples to grow from):
* endure, stubborn: "Forty more breaths. Then forty more." joking: "My aunt said I'd light up a room one day. She'd be sick."
* share, kind: "Lean on me a while. I had bread this morning; you had nothing." planning: "If I carry her till the shift turns, she can carry me to the door."
* slump, numb: "The light's low. That's me. They all know it's me."
* open, angry: "Let their lamps go out. Let them come and look at me in the dark." afraid: "I took my hands off. Only for a breath. Did it hear?"
* watch: "The weight's over Marta again. It's been over her since the bell."
* despair: "Eight of us, and it only ever counts the worst one."
* whisper, planning: "When the lamps drop, the doors go soft. Hands off on my word."
* plead, bargaining (with the plumb / the Wright): "Move it along. Hang over me instead, she's done in."

## 6. Scenes to be found
1. The blame: the plumb over the same woman for hours; ties fall on her, or someone shares. 2. The strike: hands off together, the band falls, somewhere a door opens. 3. The quiet rescue: bridge, lift, free, no light lost.
4. The kindness that dims a deck: rest one plate and watch the far lamps. 5. The black start: the string runs by hand after the pile was looted down to the reserve. 6. Eight strangers learn one rhythm (ties grown by share).

## 7. Open questions, my answers
* The pose may not show the current: the only kick used is `jolt` (an arc's crack at the pile, flinch of arms and head) and only for seats 6, 7. * A held-open cell costs the hive, not the others: strain of all eight falls while the
string is dark. * The band's fall under a dark string lets devices go (shed), never warmth of care (D3). * Stand-ins: `sa = .6 q` off the row; the crowd's figure gets the same pose.
