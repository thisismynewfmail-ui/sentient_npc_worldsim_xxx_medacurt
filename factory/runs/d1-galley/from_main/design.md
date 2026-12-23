# The Galley - design (WP-D1.5), Dec 23, 09:50 UTC, first builder

What the plan and the design sections fix is marked [fixed]; the rest are my decisions, with the reason. Frames and numbers are in notes.md sections 2 and 5. Nothing here has been built or tested yet.

## 1. The machine: one organism
**In one sentence:** a spine twelve vertebrae long lies in the hall, and eight of its floating ribs were never allowed to fuse: eight women sit at them and row the beast's own ribs, and every stroke squeezes amber pressure up into the hive.

**Silhouette at 30 m:** a long low ribcage lying keel down, open at the sides and along the crest; seven pairs of black frames leaning aft like a hull in the yard; eight pale oar-ribs sweeping as one; at the prow a great laced
drum, higher than all the rest; two amber lines overhead that jump with each stroke; eight thin cables rising from eight heads to the ridge. The hall is a hull too (halls: keel, frames, strakes, amber): so ours stays LOW and OPEN
(under 4 m, no strakes above the bench) and reads by its moving bones, not by its walls.

The mechanism is a real linkage, so everything that moves moves for a reason:
women -> oar-ribs (pivot in a joint on the keel) -> tendons -> **the cord**, one long tendon-wrapped rod sliding in the groove along the top of the keel -> it squeezes the bellows, turns the stern crank and pulls the drum's beater -> the
drum gives the beat they row by. The cord is what makes eight strokes one. CLIENT 6.25 has a crankshaft turning along the keel; its throws would move across the hull while the oars sweep along it, so I make the crank stand ACROSS at the
stern, driven by the cord (deviation, for the mechanism's sake; `uncouple` then has a place one can see: the joint between cord and crank).

| part | made of (biomech / bmat) | what it shows |
|---|---|---|
| keel | `spineColumn`, one vertebra a cell (1 m pitch, 0.75 high, 0.7 wide: each swallows one `hollow_socket` stool), `rootFlare` at prow, stern and under the frames | the body everything grows from |
| frames, 7 pairs at z -4, -2, 0, 2, 4 + prow and stern | `ribBand`/`ribArch` out of the keel under the benches, up the outside at x 2.4, in over the heads to the ridge at y 3.5; feet joined by `boneKnot`, `tendonWrap` | each pair of rowers sits framed in its own bay |
| oar-ribs, 8 | `longBone` with a costal neck; they turn in a gasket ring at the end of the vertebra's transverse process (x +-1.05); grip wrapped in sinew | her stroke: phase = the crew's + her own lag, sweep = her will |
| tendons, 8 | short straps from oar end to cord | slack on the late one, taut on the early one: the lag is visible at 2 m |
| the cord | `longBone` lengths, `tendonWrap` | slides with the stroke; uncoupled it drops and lies still |
| bellows, 4, between the pairs | `ribBellows` strapped, each in a small rib cage (never a bulb, pod or egg) | squeeze depth = how much of the crew is really pulling |
| risers and two mains | clear tube, `fluid` sap uMode 1, one front a stroke; they rise at the stern to the hall's conduit | level = the hive's sap; the surge = the stroke |
| the drum | taut membrane laced with 12 sinews to a chitin hoop hung in the prow frame, bone beater on a tendon from the cord | booms at each catch; when the cord is uncoupled there is no drum: silence is the first sign |
| the helm (stern quarter by the stand) | relief valve with a horn wheel; clutch lever | `rel`: wheel turned, hiss, amber haze; `cpl` 0: lever over, jaws of the coupling apart |
| benches | saddle grown over the stool block (seat at 0.625), narrow vertebral back-post, stretcher at y ~0.36 with foot loops, wrist loops on the grip | empty: loops open, oar shipped along the keel |

Human traces, found only close up: tally strokes scratched in fives into one stretcher; one grip worn thin; one frame splinted with clamps; one gasket newer and paler than the rest. Light: amber only in the sap and a thin line round
the drum; the bones stay matte and must read by silhouette in dim light of any hue (halls).

**Crown cables go up to the ridge** (one follow-z socket at about [0, 3.4, z]), not to the keel at y 0.9 as CLIENT says: from the keel they would cross her oar, her hands and her shoulder in every stroke; from above they read from
30 m as eight strings on eight heads. Deviation, to be judged in the pictures.

**Service points must be reachable from the stand cell** (model (3, 0, 5)): units walk to `dev["stand"]`, and a point more than about 1.2 m off is only watched, not worked. So both points sit at the helm: relief valve about
(2.2, 1.0, 4.8) style `valve`, clutch lever about (2.2, 1.1, 5.4) style `brace`, both outside every rower's space.

## 2. The rhythm: one stroke, eight women
- `sr` = 24 a minute x stroke dial x (0.6 + 0.4 rhythm); 0 when uncoupled or nobody pulls. With the Lung well: 24; with the Lung failing the crew finds a slower stroke of its own. (No number for the base exists in the design; 24 keeps
  the drum at 0.4 Hz and `sr` inside its 0..30.)
- Her **lag** (a fraction of a stroke, + late), worked out on the server from what is true of her: tired and slack-muscled late, frightened early, holding herself back late, a small constant of her own from her seed; the crown's grip pulls
  it all toward the beat; two neighbours who whisper drift toward each other. Clamped to +-0.12. Sent as one coarse number (0.01), so it costs a push only when it changes.
- The phase `u` itself lives only in the browser. TRAP: `_composeHold` lets the snapshot's fields win over the kind's `hx`, so a `u` sent by the server would freeze her between snapshots. Server sends `ship` and `lag`; `hx` gives `u` (with her
  lag) and the sweep.
- The oar and the hands use one shared formula (hand path from phase and sweep; the arms solved to it in the pose, per body size), or the hands leave the grip. Sweep at the hands about 0.33 m: reachable by a 1.50 m woman with a lean of at
  most -0.55, and it gives the inner end about +-0.15 m, the cord's travel.
- The spread of the eight lags is a reading on the panel ("in time"), never a cost: strain and yield follow the rows exactly.

## 3. The procedure, as a chain of causes
crown on (the framework) -> her oar goes in -> each second: her sweep = 0 if shipped, slumped or uncoupled, else 1, x0.4 at full resistance -> load = stroke dial x sweep -> strain +0.065/gh x load, energy -0.055/gh x load, forearm ache
0.08 + 0.4 strain [fixed] -> the settle turns the crew into sap: 0.055 x tone_f x grip_f x load each, through `eco_units` [fixed rate] -> doors, grilles, irises.
- Energy 0.08: she slumps and the oar unships itself [fixed]; log `unship`; it goes back in only when she has risen to 0.35 (the Dynamo's hysteresis). Never while eased.
- The player's `ship` holds until her shift ends or she is freed; the next woman starts with her oar in the water. (An hour's rest would be 50 real seconds: too short to be care.)
- Resistance: the crown pulses, at most every 8 clock s and 4 real s (the Loom's rule); never a new harm.
- A crownless rower (the crown slack or taken): her oar rests, she makes nothing.
- Uncoupled: nobody pulls anything, no strain, no sap; the hive sends a Wright to `restart`.
- Out of the world `bg` does the same arithmetic in one step; `work` only keeps `st` true (sr, sap, ship bits, rel and cpl after the economy's hold and stop).

## 4. What the player can do, what it does, how one notices
| verb | effect | the clue |
|---|---|---|
| Ship her oar (care) | she rests until her shift ends; that share of sap is gone | her oar lies along the keel, the drum plays on without her, she says something |
| Stroke rate, only down to 0.4 (care) | less strain, less energy lost, less sap for all eight | the drum slows |
| Crack the relief valve | a hiss (step) | a thread of amber haze at the helm |
| Open it fully (after the hiss has steadied, 6 clock s) | sap held at 0.2 for a game hour: every sap seal-door can be forced, no grille lifts for a call, irises stick | the mains fall dull, the doors sigh, a rower feels "nothing pushing back" |
| Uncouple the crank | the works stop until a Wright couples it | the drum stops. Heads come up |
| Ship > Prise the crown off > Slip the loops | she is out, the crown is yours, inert | - |
Said plainly where a player looks: tab note "The seal-doors hold by this main and nothing else. Under a quarter, a shoulder is enough."; tip of `openv` "Every seal-door in the hive goes slack while it lasts."; a rower: "...when the stroke
goes light the doors sigh. I've heard it. twice...". 

Panel: header gauge Sap (0.5 doors hold, 0.25 can be forced). Held: benches as `rows2x4`, strain with the 0.55 mark, the crown's grip, forearms, in time. Machine: stroke readout with its source, a wave of the stroke, the sap main as a flow
(crew -> bellows -> main -> doors / grilles / irises), each bellows' squeeze, dial. Tamper: valve meter, `relief` sequence, coupling lamp, clue note. All labels, tips and marks of CONTROLS 4.3.3 kept word for word.

## 5. Her mind (she is crowned: she can only whisper)
| mode | wins when | she does | three voices |
|---|---|---|---|
| row [work] | quell, grip, tiredness | keeps the stroke, eyes on the drum | counting "...four hundred... four hundred and one... don't lose it..." / dry "...my father wanted a boat. he should see me now..." / numb "...pull. breathe. pull. that's all there is of me..." |
| resist | drive to resist, less with grip | locks her elbows; sweep x0.4; the crown answers | "...no. row it yourself..." / "...not one more. not one..." / "...I'll break this oar before..." |
| slump | tired, strain | hangs over the oar | "...can't feel my hands..." / "...a minute. one minute..." / "...mam used to rub my arms when..." |
| whisper [talk] | a neighbour fore or aft (2 m), kind or outgoing | talks under the drum, their strokes drift together | "...{first}... are you still there?..." / "...breathe on the pull. it helps..." / "...the doors, {first}. listen to the doors..." |
| despair | hopeless | rows without looking up | "...it never gets anywhere. it isn't a boat..." / "...who's feeding the hens..." / "...tell me something. anything..." |
Events: `pulse` (the crown), `stroke` (the drum; no mode), plus lines on being put in, on the oar being shipped for her, on the drum stopping. Persona: a named adult with a trade and people; under the crown her words come in pieces between
strokes. Real neighbours are the woman ahead and the woman behind on her own bank (slots s-2, s+2).

## 6. Scenes a player can find (all from causes, none scripted)
1. **The silence.** Uncouple the crank: drum, cord and bellows stop. Sap only leaks (0.025 an hour), so nothing opens yet: a slow sabotage. The whispers become audible. A Wright comes to the helm.
2. **The hour of the doors.** Open the valve. A rower feels the stroke go light; after an hour of it she knows: a `door` rumour, about a real door on her deck. It passes bench to bench, leaves with her when her shift ends, and becomes a plan
   in another hall; the next time the sap falls the women run for that door, and it gives.
3. **The kind captain.** Stroke at 0.4: the crew lasts its whole shift and nobody is carried out spent; the sap sinks below its mark and the hive takes more women off other work to fill the benches. Mercy here is a cost there.
4. **Out of time.** Ground the Ganglion: the grip goes, eight strokes come apart, tendons slap. The crew is eight women again.
5. **The empty bench.** One slumps, her oar ships itself; the one behind her whispers to her.

## 7. Open questions, my answers
1. Shift end at strain 0.55 (selection, panel mark) or 0.6 (integration's exit row, the registry model)? The row keeps 0.6 exactly as the model row does (loom and dynamo have it too). At 0.55 the KIND ships her oar (her strain can rise no further), so her
   shift is over in every sense she feels, and the mark on the panel is true. To check: that nothing then keeps her at 0.55 to the clock's end without a request to be moved.
2. Keel length differs by size (small ends at z +5, else +7) and no tile field says so: read the two sternmost keel cells' blocks from the client's world at build time; show the tail piece only where they are `hollow_socket`.
3. The `door` rumour's place: the nearest seal-door with `sap` true on the rower's deck, by its first cell. Never `at=None`.
4. Background neighbours: `social._groups` has no pairing for interleaved banks. Row says "string" for now (about as many pairs as are true); proposed fix in needs.md.
5. `body_at`: the slot's cell, floor + 0.625, facing the slot's own f.

## 8. Own checks to write (tests/kinds/galley.py)
sap +0.055 a rower x tone_f x grip_f (one rower, eight, a weak one, grip 0); the dial scales strain, energy and sap alike; resist x0.4 within 5 % and one pulse per 8 s; energy 0.08 unships, 0.35 returns; shipped by the player stays shipped;
uncoupled: no strain, no sap, a Wright's `restart` restores it; relief: crack, wait, open -> sap 0.2 for one hour, then mended, `rel` back to 0; doors forcible / no grille for a call / Keepers lead by hand (against what the base offers); the
rumour born after one hour with a real door and turned false when the sap returns; crown off on release, in the world and out of it, item once; a crownless rower makes nothing; lag bounded, and smaller with grip; `u` never in a snapshot;
real benches: on a v2 plan every seat faces the drum and lies on its own socket.
