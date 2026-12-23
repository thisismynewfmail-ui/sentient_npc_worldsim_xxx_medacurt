# Ichor Bellows (`bellows`) - design (first builder, Dec 23; leaning = not proven yet)

## 1. The machine as ONE organism
The Hollow mend in a bath of ichor, the clear part of human plasma. This is the animal that makes it: it lies on its back on the floor of the ward and breathes, and she lies in its open ribs.

**Silhouette at 30 m.** A long low ribbed keel, a comb of paired bone ribs standing open to the sides like the hull of a boat half built, and at the head end a leaning crown of six pale-green flasks on bone claws, above a dark
chitin hood. Two things say "bellows" from far: the comb of ribs (pale, unbroken contour) and the crown (the one light). In a row the crowns rise and dim out of step: a hall that breathes.

**The spine (root).** A vertebral column runs the bed's length under her (z +.45 .. -1.45, y .18-.3), rooted in the floor by 7-9 `rootFlare`s that hide the anchor block. From each vertebra a pair of ribs rises, curves out and
ends below the bed's edge: open at the sides, never closing over her. The bed pad lies in them (`seatGeo('bed')` as it is, top y .62) with a low bolster under her knees. `tendonWrap` where the ribs meet the spine, `webbing`
between the last three pairs at the feet (dark membrane, thin).

**The bladder (the heart of it).** Under the bed, between the ribs and seen from both sides: a ribbed accordion organ (`ribBellows` pleats, bone caps, tendon straps) that opens and closes at the sleeves' own period. It is what
drives the wave, and it holds what is on its way back to her (0-120 ml): fuller = it rides higher. Never closed round a person; it is a pump under a bed.

**Four sleeves.** Over each arm from wrist to shoulder top and each lower leg from ankle to below the knee: six open segments each, a bone hoop that is OPEN underneath (a C, its ends in the bed's rib) and a dark membrane between
hoops. They are carried by the bed's ribs (each sleeve grows from two ribs through a `boneKnot`), not lying loose on her. The wave runs from the hand up to the shoulder and from the ankle to the knee, limb-long: one segment
presses while its neighbours open. Over the clothes; the hand and the foot stay free and visible, the face, the throat, the chest and the lap are free and open to the air.

**The line, the filter, the crown.** A single hair-fine line lies in the inner crook of her left arm (over the turned-back cuff of the sleeve, no gore), runs along the bed's rib to the filter: a fist-sized comb of gill-like
membranes (`plates`) at the head end, lit from inside. Dark in, and two ways out: a dark return into the bladder, and a pale green rise in six capillaries (beads) to six flasks on claws round a leaning chitin crown. Flasks fill one
after another, so the crown is a clock of her session: six flasks = 300 ml = she is done.

**The drip.** A small bone spout from the crown's hood bends to beside her cheek and lets a clear drop fall into a shallow cup at her shoulder; she turns her head to drink when she wants. It never points at her mouth and never touches.

**The drain grate** at the foot of the crown: where the punctured tank and the burst flasks empty. No pools.

**Wear, asymmetry.** One rib broken and regrown with a knot; the left sleeve's hoops older than the right's; one flask replaced (a different neck); scratches where drones have set down flasks; a crust of dried ichor on the claws.

### What each living part shows (all from `st` and the occupant, nothing decorative)
| part | shows | from |
|---|---|---|
| sleeves' travelling wave | the wave's pace and depth | `wv` (period), `pr` (depth); still when 0 |
| bladder | the same period; height = the ml waiting to go back to her | `wv`, vitals (near) |
| line, filter glow | drawing or not | `wv` > 0 and occupied |
| capillary beads | ichor rising now | rate = `wv` |
| six flasks | how much of her session lies in the crown | `fl` |
| one cracked flask, thread to the grate | the tank was punctured | `punct` |
| all flasks dark, stained inside | the pump was run backwards | `back` |
| drip bead | water reaches her | vitals water |
| hood lamp (pinpoint) | the state: hive green / amber | `D` state |
Asleep hive or dark deck: the sleeves sink open (they do not stay pressed), beads stop where they are and fade, flasks keep their level without light.

## 2. The procedure as a chain of causes (one closed form)
power of the deck, water in the vats, the wave dial, her own calm -> the wave's pace -> plasma leaves her (line) -> the filter splits it: ichor to the crown's current flask (35 ml a gh), the rest to the bladder -> the bladder gives it back
behind the draw -> the crown fills flask by flask -> a Drone carries full flasks to the rest niches -> the hive's wounded mend x1.6. In return the drip takes water from the vats. If the water fails she thirsts; if the power fails the
wave slows and stops; if she fights the sleeves her arms are tense and it draws 40 % less.

Leaning "Option A": ONE function `ahead(...)` that `tick`, `bg`, `exposure` and `exit_t` all call:
```
rate   = 35 * wave * power_f(P) * (1 - 0.4*tense) * ECO.rate factors      (ml ichor a gh; ECO.rate = min sat x power x mult)
stop_h = the first of: (300 - ichor_ml)/rate, (0.45 - plasma)/(0.024*rate/35), thirst (only when water fails), systolic (blood clock)
h      = min(dt_h, stop_h)
ichor += rate*h ; plasma += .024*rate/35*h (net) ; lumen += rate*h/150 ; bladder -> its steady level (closed form exponential)
```
tick and bg then put the ichor and lumen themselves (`ECO.put`) and advance the crown; `work()` keeps only the device's own things (`wv`, `pr`, crown clamp, unseen collect). So one 1200 s background step = 1200 one-second steps (U8).
Per place in dev["proc"]["s"][slot]: `ichor_ml` (this session), `bladder_ml`, `valve` (0/1), `line` (1 in / 0 out). Device-wide dev["proc"]: `crown_ml`.

**The bladder (0-120 ml).** What is out of her at any moment: rises toward `40 + 80*press*wave` over ~half a game hour, falls to 0 over 20 clock s when the valve opens. It is HER blood: booked out of `n.body.blood` / the blood clock and
booked back by: the valve, `retlast`, `ease`, the session's end, every way out (RX `give_back`), except death. U2 will see at most 120/4000 = .03 of blood loss: name it in the row's med (`body.blood_loss` in/cap) if the runner asks.

**The crown is a PLACE, not a second store.** ichor goes to the bank at once (fluids run in veins); `crown_ml` says how much of the bank stands in this crown: 0 <= crown <= 300 and the sum over all crowns <= the bank. `fl` = crown/300.
 collect: a unit lifts the full flasks (crown -= 50 each; bank unchanged; fx `hollow_flask`), they go to the niches. vials: the player takes up to 2 full flasks: bank -50 each through `take_loot`, crown -50 each. puncture: bank -150
 (effect), crown -min(150, crown), `punct`=1 until a Wright mends it. backflush: the crown's ml leave the bank (own debit), crown 0, `back`=1. A bank drained by others (niches, Spinneret, Bloom) lowers the crowns: flasks empty by
 themselves when the wounded bathe - visible cause and effect.

**Stops**: 300 ml ("filtered"), plasma .45, thirst .7, systolic < 95; a stop -> the wave stops, the valve opens by itself, the bladder returns, she lies waiting for her transfer (exit orchard -> cradle -> berth).

## 3. Verbs: effect and clue (classes from CONTROLS 4.2.4)
| verb | effect in the world | clue |
|---|---|---|
| `press` dial down | the sleeves press lighter: `pr` down, the squeeze lower | "The sleeves hold her less." |
| `wave` dial down | slower waves AND a slower draw; her end is lowered first (`keep_ends`) | the crown fills slower |
| `retlast` care | the bladder drains back to her over 20 s | the organ sinks; her colour |
| `valve` release | the draw stops at once, the bladder starts home | the beads turn round |
| `withdraw` release | the line comes out (hold 1 s) | the filter goes dark |
| `free` release | four latches, freed +.35, hold 2 s | the hoops open one after another |
| `puncture` sabotage | bank -150, a cracked flask, a thread to the grate, hiss | the row's other crowns dim if the bank runs low |
| `backflush` sabotage | only with no line in: the six flasks burst, the crown is dark | loud; a Wright comes |
| `vials` loot | up to 2 ichor vials (100 ml of the bank) | two sockets empty |
Out sequence `out`: valve -> wait (the bladder empties, a gauge) -> withdraw -> free. A jam or a dark deck never blocks it.
The hive's answer: puncture and backflush raise `restart`/repair chores; the Cantor's ichor target stays the same; the wounded mend slower.

## 4. Her mind (modes, each with four voices in klines)
The Bellows is quiet. It does not hurt much and does not hurry; what is hard is that it breathes and she cannot stop matching it.
* **endure**: counting waves; keeping a rhythm of her own against it (a hymn, a loom's beat, a rowing song, a multiplication table).
* **drift**: the waves put her half to sleep and she is angry on waking; or grateful for the first rest in days and ashamed of it.
* **plead**: for water when the drip fails; to be told what it is for; for the one in the next bed.
* **struggle**: arms braced against the hoops: it draws less when she is tense (she can find that out: thought "it takes less when I fight it", the will flag `tense`, `ichor x (1 - 0.4 tense)`).
* **despair**: the crown fills and is carried away and an empty one is hung; it is for them, not for her.
* **watch**: the green climbing flask by flask; six and she is finished here; who carries them off and which of the wounded units comes back whole.
Events: `wave` (the wave reaches the shoulder, endure 2 s, rate-limited), `flask` (one filled; no forced mode; memory).
Emergent scenes wanted: (a) two in adjacent beds hold their arms tense in turns so that neither row runs dry; (b) a woman sees the unit she wounded come back mended by her own ichor; (c) the drip fails when the player steals water from
the vats, she pleads, the player fixes it: gratitude with the true cause; (d) someone who knows six flasks = done tells the newcomer in the next bed.

## 5. Open questions with my answers
1. Is the tile's `tray` used? No: `dev["tray"]["ichor"]` stays 0 (fluids go by vein; a count there would double in the runner's "tray + bank + spill"). The six flasks of the row's `tray` are the crown's view. Check how U5 counts when the runner lands.
2. med_drift: True with own drift, so that plasma is +.024 net by construction (see notes trap 10).
3. Does the valve stop the session's clock? No: only lowered.
4. `failing` women: `ease` = wave to the floor, valve open, bladder home.
5. Beds z-extent and seat: like the berth (notes conflict 1).
