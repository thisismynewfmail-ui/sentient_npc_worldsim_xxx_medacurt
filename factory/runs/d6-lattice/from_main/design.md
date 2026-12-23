# The Reckoning Lattice - design (first builder; a proposal, nothing of it built or measured yet)

## 1. The machine as one organism
One skeletal hand grown up out of the vault's floor, palm upward, its six fingers closing over a turning ball of light. Nobody needs a name for it from 30 m: six tall curved fingers and a pale lit sphere held between their tips.

Frame: origin the ring's centre (g.ax), y 0 the floor. Seats on the circle r 3.1, each facing the centre.
- **The palm** (root and spine). A low boss of fused bone at the centre, r 1.0, h 0.25, grown out of the floor (rootFlare). Six metacarpals run from it as half-sunk keels to the six thrones: the floor plan already is a hand.
  Between them the palm's lines: three flat glyph rings (r .8, 1.4, 2.0). Webbing in the forks. It must be low enough to step over; the ways between two metacarpals are where a unit stands to read.
- **The six thrones** are the first joints: each metacarpal rises through a boneKnot into a tall seat (seatGeo 'throne', SEATS.throne .62 / .06 / arms .82, x +-.32). The back does not stop at her head: it goes on as the finger.
- **The fingers**: from behind her, three phalanges (longBone, condyles) with knuckles between them, curving up and inward: about (r 3.55, y 1.7) -> (3.1, 2.9) -> (2.0, 3.9) -> tip (0.95, 4.15), measured from the ring's axis. Tendons on the
  inner side (tendonWrap at each knuckle, one long tendon per finger), a ribbed conduit on the outer one. No two alike: seeded lengths +-4 %, one finger old and mended with a clamp, one with a chipped knuckle.
- **The sphere** r .85 at y 3.1: two crossed glyph bands and a tilted third round a faint core, never a solid ball.
- **The falsifier's housing**: a dark lacquered lid on the palm's edge toward the anchor, three small glyph rings inside. Closed it is one plate of the carapace.
- **Filaments**: twelve a throne, from a crown bud on the finger over her, falling to the crown of her HAIR (a light arc, a hand's breadth clear of the face, never round neck or face).
Bone matte and warm, joints and lids dark lacquer, sinew brown; light only in the sphere, the threads, the floor rings and a seam in each knuckle.

### What every part shows (a part that shows nothing is not drawn)
| part | reads | shows |
|---|---|---|
| sphere, brightness .3 + .5 cons | st.cons | how far they agree |
| sphere, turning .3 + 1.2 sum rad/s; .1 paused | st.sum, st.pause | how far this sum is |
| swell of light outward over the floor rings (up .5 s, down 1.5 s) | st.cnt changing | a sum is finished: the Cantor has it |
| thread seat -> sphere, .6 or .1 | st.mind bit | whose mind is in the ring |
| one thread's beads stuttering (seeded) | st.fal | somebody is counting wrong on purpose; the lock's clue |
| filaments lifted clear of her hair | mind bit off with her there | she is unhooked: the next step is the cuffs |
| fingertips drawn in 4 cm as the sum fills, eased back at the swell | st.sum | the hand closes on an answer |
| power, fault, broken | framework | dim, stutter, still |
At rest and empty the fingers stand open, the sphere is a slow dim scribble.

## 2. The procedure: a chain of causes
1. A Mask or Keeper seats a rested woman; the filaments settle on her hair. mind bit on.
2. Each mind gives thought: g = contribution (1 - .5 resist) (1 - collude) (1 if awake, .4 drifting, 0 lifted or paused). Consensus = the share of the six places thinking true and alike; a doubter lowers it, three who agree on the
   wrong answer raise it: that is the point of collusion.
3. Consensus x the deck's power x the hive's rate fills the sum (one a game hour at full consensus). reckon += .05 a mind-gh of consensus, and fades .2 a game day.
4. A sum finishes: cnt + 1, the swell, she sees what it was (event `sum`), the Cantor reads it. Its words are TRUE readings of the hive's own plan: the town in the launch plan or the least alert known town, reach, charge, the empty road.
5. If the ring's collude sum >= 1.5 the hive cross-checks. Found (p .15 n / 6): the colluders are barred three days, event `check`. Not found: missions_v2.false_sum, the next raid comes home empty and a town sleeps. That is the only
   way six women in a cellar can save people they will never meet, and it costs them a risk each time.
6. Her side: head .1 a gh (cap .4), energy down with the thinking. At .4, .15 or 4 gh she is taken to a niche to sleep. Nothing lasts.
Player's false sum: housing -> rings -> close: same flag, without risk to the women; the hive finds the housing when the mission fails (alarm +.10).

## 3. Verbs
| verb | class, on | what the player sees | later |
|---|---|---|---|
| pause | care, device | the sphere falls to a slow turn, all threads dim | a game hour of rest; the sum waits |
| lift | care, slot | her filaments draw up off her hair, her thread goes slack | no more ache; step one of her release |
| easeseat | care, slot | the seat tips back a little | her session ends now; her end lowered first |
| hum / phrase / tap | care, slot | she turns her head | her words, courage |
| housing (hold 1 s) | sabotage, device | the plate lifts on the palm | opens the lock |
| rings (match, 3 glyphs) | sabotage, device | the small rings turn | wrong: they slip back, noise .1, 3 tries, 30 s |
| closeh | sabotage, device | the plate shuts, the sphere hiccups once | false_sum; found +.10 when the mission fails |
| free | release, slot | the cuff rests open | she stands; freed +.35 |
| override; ov_open, ov_push | release; sabotage, empty only | all nets up at once; sparks and smoke | out of work till a Wright restarts it |
Clue of the lock: the glyph the stuttering thread keeps returning to; with nobody falsifying, the dead glyph on the sphere's equator.
No loot (no reckon row in economy.LOOT; "Copy the sum" is the browser's own).

## 4. Panel (beyond CONTROLS 4.2.9's minimum)
held: slotmap ring6 (name, share, strain, jitter); her thread (wave), her share over the last minutes (spark), head pain with the drop-out mark, energy with its mark, time left, what the ring makes of her (cantor.verdict), seq out, phrases, taps.
machine: ring of the six minds, the sum (gauge), what it is about (readout of true readings), flow minds -> sphere -> Cantor -> flight, spark of consensus, the last five sums (list, with "flown", "came home empty"), odds that a cross-check finds them.
hive: reckon with its fade, what it is worth to a raid and a lure (1 + .5, 1 + .3), towns the hive knows and their watch, charge, serum, next launch. tamper: seq false, the lock, override, overload. looks: sphere hue.

## 5. Her mind (six people who feel each other think)
modes: reckon [work], collude [defiant], strain [sag], drift, despair, plus bargain [plead], jest [talk]. Will flag collude, bg .05; score .5 resist + .4 kind + .35 x neighbours colluding: courage spreads round the ring.
Voices, three each (plain):
- reckon: "Four roads. One's empty at dusk. Don't make me say which." / "I kept a chandler's books. I never thought I'd miss candles." / "It asks, and the answer's there before I've decided to give it."
- collude: "Eastford's watch is doubled. We all agree. Don't we?" / "Say nine. All of us. Nine." / "My brother can't add either. It runs in the family."
- strain: "There's a band round my skull and somebody's tightening it." / "Ask me something small. Ask me two and two." / "It's behind the eyes now. Like the day after harvest."
- drift: "I was in the orchard. I was counting trees, not towns." / "Whose thought was that? I don't own a boat." / "Somebody here can smell bread. It isn't me."
- despair: "That was my road. I gave them my own road." / "They'll go where I pointed. Tonight." / "I used to be good at sums. I was proud of it."
- jest: "Six women and not one can remember where she left her keys." / "If I sneeze, does a town get lucky?" / "I'll have my wages in daylight, thank you."
- bargain: "Ask me about tides. I'll do tides all night. Leave the towns be." / "Take the old woman out and I'll count for two." / "One night's sleep, and you'll have the true number. I swear it."
Events: sum (watch 3 s), check (panic 3 s, fear .25), neighbour's place emptied, a mission home empty after THEIR false sum (hope; the best moment of the device), pause.

## 6. Scenes players should find
- The answer they are proudest of is wrong: three women raise the consensus with a lie, the sphere shines brightest just then. A player who reads only the brightness thinks the hive is winning.
- The town that did not burn: a raid returns empty; in the vault one of six smiles at the floor.
- The dissenter: pull her out and consensus rises; leave her and the hive is blind. Rescue has a price and the panel shows it.
- A woman from the target town in the ring: her share falls to nothing when the sum is about home.

## 7. Open questions, my answers
- Seat radius: 3.1 (see notes.md), not CLIENT's 2.6. - Seat height: SEATS.throne over the floor the model draws; body_at gives that y. - Energy drain: propose .06 a gh, cap .5, in the row's med and exposure.
- Does cons count empty seats? Yes: over the six places, so an emptied seat shows. - Do the filaments need a stand-in point? Yes: dev.slots[s] is live only; for stand-ins they rest at the seat's nominal head height.
