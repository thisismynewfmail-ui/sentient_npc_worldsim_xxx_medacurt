# Spark Gallery (`ignition`) - design (first builder, main machine; nothing here has been rendered or run)

## The organism
06_look.md's row decides the silhouette: "a twisted spire with a globe on top and four horns round it; bone, glass, metal; charge climbs in bands; the belt runs; blue-white #b8e8ff, brightest thing on deck 1; NOT a tree, no
roots". (CLIENT 6.11's eight horns become four great ones, plus four short ones only near; my first idea of root limbs over the floor is dropped: the pedestals join the column UNDER the deck line by low bone clamps.)
- Spine: two bone strands wound round a core rod of glass, from a ribbed column (r 0.7, to y 3.6) through the dome into the pad's shaft, tip at g.sp = 13. The helix loosens towards the top; one strand is older, cracked and
  bound with tendon (asymmetry). A glass globe held in a bone claw near the tip: the 30 m sign.
- Four chitin horns from the column's top, one over each pedestal, bending DOWN toward it without passing over the woman (stay > 0.6 m from her head). The ground chain hangs from its horn: vertebra links to a plate.
- The belt: a pale resin loop up the column's near face between two drums, visible slack and patches; the lower drum on the shaft from the deck's machinery.
- Pedestals: ribbed resin, 0.36 high, swallowing the socket; a bone stem in front with the glass globe at waist height, two soft straps over the backs of the hands.
- What each part shows: bands climbing the core = `ch` (three marks: launch 0.6, black start 1.0); belt speed = `bs`; hanging slack = `slip`; chain down = `gnd` bit; globe core = her field; hair lift = the same;
  corona on the horns = ch^2; fizz at the plates = `bleed`; dark globes and a still belt = no power; hairline of dust on the belt = idle for long.

## The procedure as a chain
line shaft (torque >= 0.3) -> belt -> her field rises toward 1 with (0.6 + 0.4 calm)(1 - 0.5 unrest) -> the charge line -> bands climb -> a launch, a black start or a restart draws it -> the arc climbs the spire -> crack
and light: she starts, her fear +0.1, so her calm falls, so the next charge builds slower. Her neighbour's calm steadies her (social). The hive that frightens her pays for it in charge.
Other half: frightened hands -> `unrest` -> build halves -> no launch at dusk -> the Pilots wait. Resistance here is quiet: letting your hands grow restless.
Never: discharge through or near anyone; above 130 bpm the spire holds (a lamp says so); one arc in 90 s of clock AND a real-time floor.

## Verbs, effects, clues (CONTROLS 4.1.11)
| verb | effect | the clue |
|---|---|---|
| ground (care, slot) | gnd bit; her field runs down in ~5 clock s; she builds nothing | the chain over her sways; its plate is scorched |
| slip (sabotage) | `stop`, st.slip | the belt's splice is frayed and ticks once a turn |
| chain1..4 (sequence bleed) | gnd bits in turn; the fourth line_zero:charge:0 | the four chains are numbered by notches on the horns |
| out: ground > free (release) | interlock field < 0.05 | the straps' buckles only cool when the globe is dark |
| corona, horn (looks) | colours only | - |

## Her mind: endure, calm, fear, unrest, watch (+ `arc` as a 2 s start)
Voices to write each mode in (three people, never a rating):
- endure: the counter ("Four hundred and six turns since the horn."), the nurse to herself, the tired joker.
- calm: one who hums and knows the machine drinks it and hums anyway; a spinner who respects a good belt; one who has decided to keep her calm for herself.
- fear: the storm-child who hides from thunder; one who watches the woman opposite; one who bargains with the air.
- unrest: the stubborn one who fidgets on purpose; the planner timing the belt; one whispering to the others to breathe fast together.
- watch: the reader of the bands; the one who has seen what flies at dusk; the one looking only at faces.
Moral weight: her calm launches raids on her own town. That is what the talk is about: is it wrong to be calm?

## Scenes players can find
1. All four agree to be restless: by dusk the bands stand under the launch mark and no ship lifts.
2. A deck goes dark; the Wrights keep the gallery calm and warm for the first time, because a black start needs 1.0.
3. The player lowers one chain: that woman's hair falls, she looks at her hands, the opposite one asks what happened.
4. Bleeding the charge late in the day costs the hive the raid; at noon it is made up again by dusk.
5. The arc holds while one heart is above 130: her fear alone delays the ship.

## Answers to the open questions
- `arc` event forces `watch` (documented) for 2 s, not `struggle`: E3 allows a start only, and the kick already plays it.
- calm = 1 - fear while in the world; 0.5 out of it.
- Exit: 4 gh, strain >= 0.4, or a heart rate over 130 twice.
- A free place's gnd bit is cleared by the Wright's `service`, never by a care verb.
- Pose lean: 06_look.md says o.lean > 0 leans BACK in the code, so CLIENT's 0.06 becomes -0.06.
- Two galleries: inner draws the column and spire; outer draws pedestals, globes, chains and its own horns reaching the shared column.
- Fx: one `hollow_arc` at the inner anchor; the event goes to both galleries' women (needs.md 5).
Still open: which height she stands at (0.36 or the socket's 0.625), what the pale belt is made of, alarm noise kinds.
