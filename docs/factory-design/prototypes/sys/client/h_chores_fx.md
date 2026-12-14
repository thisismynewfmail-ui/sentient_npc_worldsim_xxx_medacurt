
---------------------------------------------------------------------------------------------------------------------

## 7. The Hollow at work: chore animations (`chores.js`, `person.js`, `entities.js`)

Today a Hollow unit at work sends `anim: 'work'` and person.js (wave 0) plays one generic "hands busy in front" motion
whatever the job. The factory needs the castes visibly *doing* things: a Wright's tendril fingers threading a spinneret,
hauling a valve wheel round, cutting a ripe flask down from the Bloom's canopy; a Drone lifting a canister of serum from
the Thorn's rack; a Keeper easing a woman onto a cradle-plate; the Cantor reading the Lattice's sphere.

### 7.1 The interface [I-7]

While a chore runs (`HollowTend` or any action that tends a device), the alien's snapshot carries `tend: {k, j, at}` -
the device's kind, the job's name, the device's anchor cell - and `anim: 'work'` as today. Nothing else is needed: the
browser knows each kind's service points and the device's facing (from its tile).

* `hub.serviceTarget(tend, e, out)`: looks up `KIND[k].service[j]` (else the kind's default `service._` , else a point at
  the device's `at`), turns its local point into world space by the device's frame, then into the alien's own frame
  (`out.fwd`, `out.up` from its feet, `out.side` metres) and returns the style and prop; null when the device is unknown.
* `entities._step`: for an alien with `s.tend` it sets `s.tendT = hub.serviceTarget(...)` (a reused object on the entity).
* `person.js` `update`: in the activity switch, `case 'work'`: if `s.tendT` -> `chorePose(this, p, s, s.tendT, dt, this._co)`
  (returns `{lean, prop}`); else today's generic work. `alienPosture` is applied after, as for every true form.
* Props: `this.setHeld(prop)` for an item key (person.js already builds a held item from `itemmesh.js`: `haem_flask`,
  `clot_silk`, `ichor_vial`, `serum_vial`, `bloom_flask`, `hush_resin`, `drip_flask`, `chitin_plate`, `neural_silk`,
  `lumen_cell`, `thrall_crown`, food items) or `this.setTool(name)` for an alien tool: `wand` (a bone rod 0.35 m with a
  glowing tip), `hook` (a curved bone hook), `scraper` (a flat chitin blade), `canister` (a ribbed chitin canister 0.25 m)
  - small meshes built once per name in person.js (shared geometry), attached to the right grip as held items are.
* Device reactions: `DeviceVisuals._indexTend()` lists the aliens whose `tend.at` is each anchor; `f.tend` (a reused
  array) reaches the kind's `frame`, which animates its side (7.4). Every tended service point also shows a soft glow ring
  (`glowSoft`, the device's glow colour, `uI` up to 0.4) while the alien works there.

### 7.2 The styles (`chores.js`: import-free, `CHORE_STYLES`, `chorePose(m, p, s, T, dt, out)`)

`T = {style, fwd, up, side, prop}` (metres in the alien's frame); `t = m.t`, `ph = seedPhase(app)`. The reach pitch for a
target: `R(up, fwd) = clamp(PI/2 + atan2(up - 0.82 * H, max(0.25, fwd - 0.15)), 0.2, 2.8)` (H the model's height). All
styles keep the legs together and the hands on the work; the hunch of the caste is added after by `alienPosture`.

| style | joints (L/R mirrored unless said) | motion | lean |
|---|---|---|---|
| `tend` | today's `work` | today's | 0.1 |
| `valve` | shX `R`, shY in 0.22, el 0.6 | hand over hand round a wheel: shY +/-0.2 sin(2PI 0.5 t), el +/-0.15 in anti-phase | 0.12 |
| `lever` | R: shX `R + 0.6` -> `R - 0.6`, el 0.3; L braced forward shX 0.8, el 0.9 | a pull every 2.5 s (eased 0.8 s down, 1.7 s back) | 0.1 |
| `thread` | shX 0.9, shY in 0.25, el 1.4 | fine work: el +/-0.06 at 1.4 Hz alternating hands; headX 0.45 | 0.18 |
| `reach_up` | shX 2.5, el 0.35, shZ out 0.1 | small adjustments +/-0.05 at 0.6 Hz; headX -0.35 | -0.05 |
| `low` | hipX 1.65, kn -2.2, an 0.55; shX 1.3, el 0.4 | the hands working at the floor (el +/-0.1 at 0.8 Hz) | 0.45 |
| `lift` | a 3 s cycle: bend (shX 1.4, el 0.3, lean 0.45) -> rise holding (shX 0.6, el 1.4, lean 0.05) -> turn and set down (chestY 0.5) | as said | as said |
| `carry` | shX 0.7, shY in 0.3, el 1.5 | holding before the chest (walks if it moves) | 0.05 |
| `tap` | R: shX `R`, el 0.9; L: shX 0.3, el 0.6 | R el +0.05 abs(sin(2PI 0.8 t)) (taps <= 1.6 a second); headX 0.2 | 0.08 |
| `probe` | R: shX `R`, el 0.25, holding the wand | a slow scan: shRY 0.2 sin(2PI 0.3 t) | 0.1 |
| `crank` | R: shX `R` + 0.15 sin(w t), el 1.0 + 0.2 cos(w t), w = 2PI 0.7 | a hand circling a handle | 0.12 |
| `scrape` | R: shX `R + 0.4` -> `R - 0.3`, el 0.5; L braced | strokes down at 0.5 Hz (eased) | 0.15 |
| `pour` | shX 0.9, el 1.3, holding the canister | tilt over 2 s (shX +0.25, chestX -0.1), hold 1 s, back | 0.1 |
| `brace` | shX 1.35, el 0.35 | pushing: lean +/-0.05 at 0.4 Hz | 0.3 |
| `guide` | R: shX 0.9, shZ 0.15, el 0.35 (toward a captive's forearm or shoulder - never her torso) | still, a slow settle | 0.08 |
| `read` | shX 1.0, shY in 0.3, el 1.6 (hands raised, palms to the glyphs) | sway 0.2 Hz; headX -0.15 | 0.0 |
| `watch` | stand_guard; headY toward the target | slow | 0.0 |

### 7.3 Which job looks like what (the `service` tables)

Job names are the economy/minds design's; these are proposals matching the selection's "tended by" and the kinds' panel
verbs. An unknown job falls back to `service._` (or `tend` at the device's middle). Points are the kind's local metres.

| kind | job (caste) -> style @ point, prop; device reaction |
|---|---|
| carousel | `load`/`receive` (Keeper) -> guide @ [0, 0, -2.9]; `crank` (Keeper, torque < 0.3) -> crank @ the capstan [0.9, 1.0, 0], the wheel creeps with each turn; `lancet` (Wright) -> thread @ [0.4, 1.0, -2.6], arm 1 lowered to it; `retest` (Wright) -> probe @ a plate's head height, wand; `unjam` (Wright) -> lever @ the pawl [0.75, 0.6, 0], the pawl lifts on each pull |
| tally | `read` (Keeper, Cantor) -> read @ [0, 1.4, 0.4]; `untangle` (Wright) -> reach_up @ [0, 2.2, 1.0], hook, the drum jerks free |
| shelfward | `round` (Keeper) -> guide @ a niche's grille [i, 1.0, -0.8]; `grille` (Keeper) -> tap @ the lintel [i, 1.9, -0.6], the tumblers turn; `spouts` (Drone) -> low @ [9.7, 0.2, 0.2], canister, the feed tube's bulge starts |
| censer | `refill` (Wright) -> pour @ the console's port [0, 1.0, -0.35], hush_resin, the reservoir's level rises; `breath` (Keeper) -> lever @ the chain pull [0.3, 1.2, -0.3] |
| carillon | `free` (Wright) -> lever @ the console's linkage [0.4, 1.1, -0.4], the striker frees; `tune` (Wright) -> tap @ the drum [0, 1.0, -0.5]; `score` (Cantor) -> read @ [0, 1.4, -0.6], the drum's pins glow |
| lavage | `lines` (Keeper) -> guide @ [0, 0, 0.8]; `arch` (Wright) -> reach_up @ a nozzle [0.9, 1.9, -1 - 2k], wand; `floor` (Wright) -> low @ [0, 0.2, 0.6], the scales stop; `drains` (Drone) -> low @ [-0.9, 0.1, -8], scraper |
| drover | `clutch` (Wright) -> lever @ [0.5, 1.2, -2.7] (the clutch's pull rod), the arm re-engages; `round` (Keeper) -> guide @ the track's gate [0, 0, -3.2] |
| consoler | `seat` (Keeper) -> guide @ [0.4, 1.0, -0.7] (toward her shoulder) |
| mimic | `reel` (Wright) -> crank @ [0.5, 1.0, -1.6]; a Mask sitting behind the glass: anim `sit` on the Mask's stool [0, 0, -2.2] (no tend) |
| lexicon | `tend` (Wright) -> tap @ [0.5, 1.0, -0.8]; `listen` (Mask) -> watch @ the horn |
| ignition | `belt` (Wright) -> crank @ the lower drum [0.6, 0.5, -0.75], the belt re-threads; `ground` (Wright) -> low @ a rod's plate; `launch` (Pilot) -> tap @ the column's glyph panel [0, 1.3, -0.85] |
| lung | `free` (Wright) -> valve @ the landing's hose valves [R - 0.6, land + 1.0, 0] (in the device frame by the nearest throne), the hoses refill; `pacer` (Keeper) -> guide @ a throne |
| orrery | `rebalance` (Wright) -> brace @ the counterweight [0, 1.2, 0.85], the rings creep back level; `restart` (Wright) -> tap @ [0.6, 0.9, 0.3]; `flask` (Drone) -> lift @ the petals [0.85, 1.1, 0], haem_flask |
| spinneret | `thread` (Wright) -> thread @ the trough [0, 1.05, -0.7], the strand re-forms; `regrow` (Wright) -> reach_up @ the gland [0, 2.0, 0.1], canister, the gland swells back; `bobbin` (Drone) -> lift @ the rack [0.95, 1.0, -0.4], clot_silk |
| thorn | `refill` (Wright) -> reach_up @ a bough [0.5, 2.4, 0.3], canister; `elute` (Wright) -> tap @ the bole [0.75, 1.4, 0.1], the fronds pale; `vial` (Drone) / `dose` (Seeker, Reaper, Pilot, Mask) -> lift @ the rack [-0.75, 1.2, 0.4], serum_vial |
| bellows | `flask` (Drone) -> lift @ the crown [0, 1.3, 1.45], ichor_vial, a flask's level drops |
| bloom | `cut` (Wright) -> reach_up @ a ripe flask [0, 2.3, z_i], hook, then bloom_flask; the flask lifts off its hook |
| orchard | `refill` (Drone) -> pour @ the trunk's port [0.45, 0.6, 0], canister, the trunk's swell climbs at once |
| arbour | `resin` (Wright) -> pour @ [0.75, 1.9, 0], canister; `dress` (Drone) -> lift @ [0.8, 0.9, -0.6], clot_silk |
| inmost | `bleed` (Wright) -> valve @ the air cock on the landing's rail (the window's side, 1.0 high); `restart` (Wright) -> brace @ the window's rim, the beat returns over 6 beats |
| lattice | `read` (Cantor) -> read @ [0, 1.4, 1.7] facing the sphere; `tend` (Wright) -> tap @ a throne's back |
| murmur | `water` (Keeper) -> guide @ [0.35, 1.1, -0.6], drip_flask |
| galvanic | `bridge` (Wright) -> lift @ a trough [i, 0.7, -0.75], chitin_plate, the bridge appears; `restart` (Wright) -> lever @ the knife-switch [8.6, 1.1, -0.55]; `pile` (Wright) -> tap @ [8.0, 1.2, -0.6], lumen_cell |
| stepmill | `unjam` (Wright) -> lever @ the gear box [-0.8, 0.9, -0.65], the wedge comes out |
| galley | `valve` (Wright) -> valve @ the relief valve [0.45, 0.9, -2.6]; `crank` (Wright) -> brace @ the coupling [0, 0.8, 2.7] |
| yoke | `valve` (Wright) -> low @ the check valve [0.6, 0.2, -1.6]; `water` (Drone) -> carry @ the trough [1.0, 0.7, 0.4], canister |
| palate | `feed` (Drone) -> pour @ the gut's mouth (the chute fold), a food item; `tend` (Wright) -> tap @ the crop [0.35, 1.5, -0.5] |
| somnarium | `wake` (Keeper) -> guide @ a bed's head [1.05 i, 1.0, 1.4] |
| mindseye | `apply` (Wright) -> tap @ the slab [0, 1.5, -1.25], design_slate; `tools` (Drone) -> lift @ the shelf [0.95, 1.0, -0.5] |
| mirrorhands | `install` (Wright) -> crank @ the reel [0.6, 1.0, -1.0], hand_spool |
| throatway | `send` (Keeper) -> tap @ the switchboard [-1.1, 1.2, 0]; `meet` (Keeper) -> guide @ the cradle [0, 0, -0.7]; `unstick` (Wright) -> valve @ the wheels [1.1, 1.0, 0]; `goods` (Drone) -> lift @ the cradle, a crate |
| vigil | `glass` (Wright) -> scrape @ [0, 1.4, -0.65], scraper; `stalk` (Wright) -> reach_up @ the hood [0, 2.2, -0.45], wand; `shift` (Keeper) -> guide @ [0, 0, -0.8] |
| ganglion | `ground` (Wright) -> reach_up @ the cap [0, 2.6, 0.8], wand; `shift` (Keeper) -> guide @ [0, 0, -0.8] |
| the 14 | frame `restart` -> tap @ the gland's port; dynamo `unjam` -> lever @ the stator; cocoon `crack` -> scrape @ the shell, scraper; loom `collect` -> lift @ the tray (its part item); skinvat `skin` -> pour @ the vat; any `inspect` -> probe, wand; `study` -> read |

### 7.4 Device reactions in `frame` (from `f.tend`)

Each kind reads `f.tend` (the aliens at it, with their job) and animates the part the job touches, at the pace of the
chore's own cycle (so the pull of a lever and the lift of a pawl coincide): the carousel's pawl lifts per `lever` pull and
its wheel creeps 1/36 turn per `crank` turn; the spinneret's strand re-forms over 4 s of `thread`; the orrery's rings creep
toward level over a `rebalance`; the vigil's glass clears a band per `scrape` stroke; the bloom's ripe flask lifts off its
hook in the `cut`'s last second; the galvanic bridge plate appears when the `lift` sets down; the heart's beat returns over
six beats after a `restart` brace. The server's own effect of the chore still comes through `st` (the visuals never
pretend a repair the server has not made: the reaction is only the motion of the part while the chore runs).

---------------------------------------------------------------------------------------------------------------------

## 8. Effects and sound per kind (`fx.js`, `audio.js`, `devices.js` `SOUNDING`)

### 8.1 Rules

* Device-bound events are drawn by the device (`DeviceVisuals.onFx(m)`: the hub already calls `onFx` on every part that
  has one, `index.js`): the kind's `fx(D, dev, v, m)` hook. Person-bound or free events stay in `fx.js`.
* Every effect obeys the light rule (0.2): flashes are ramps, strikes are swells; nothing is drawn above the F6 cut or on a
  deck the camera cannot see (heard instead, -9 dB per deck boundary between the event and the camera).
* Sound: the nearest 3 sounding devices within their kind's radius (`sound.r`, default 18, big machines 26) as today, plus
  at most 2 landmark graphs (8.4); one-shots go through `audio.js` helpers scaled by `vol.effects`; no device makes a human
  voice (the women's voices are the server's lines; the devices hum, breathe, creak, ring, hiss).

### 8.2 The new effects [I-8]

| fx kind | fields | drawn (device or fx.js) | sound helper | HEAR m |
|---|---|---|---|---|
| `hollow_arc` | pos | ignition: the bolt up the spire (ramped), corona collapse, globes dim, `jolt` kicks | `hollowArc(loud)` | 80 |
| `hollow_peal` | pos, seq [tube...], pat | carillon: the striker's sequence, tube swings and bands; the hushed in hearing get a `bell` kick | `hollowPeal(loud, tube)` per strike (scheduled with delays) | 120 |
| `hollow_haze` | pos, on | censer: ribs contract, haze born/thinned | `hollowExhale(loud)` | 30 |
| `hollow_startle` | pos, slot | carousel: the bell struck behind her, `start` kick | `hollowBell(loud, 0.8)` | 30 |
| `hollow_capsule` | id, from, to, dur, cargo, nid | conduits: the capsule's trip; both stations' irises | `hollowWhoosh(loud, dur)` at each end, `hollowIris(loud)` | 40 |
| `hollow_bobbin` | pos | spinneret: the bobbin lifts and rolls to the rack | `hollowClink(loud, true)` (exists) | 16 |
| `hollow_flask` | pos, k | orrery canister drop, bloom flask cut, bellows flask taken, thorn vial | `hollowGlass(loud)` | 16 |
| `hollow_heart` | pos, what: stop / shock / restart / handover | inmost: beat stops or resumes, arteries fade, the hive's `sig.shock` dimming | `hollowBeat` stops; on stop a low falling tone `hollowSink(loud)` | 200 |
| `hollow_strike` | pos | lung: the sacs shudder, the ceilings' breath falters (smooth), `stutter` kicks | `hollowGasp(loud)` (a broken breath of the sacs, not a human gasp) | 60 |
| `hollow_scream` | pos, deck | ganglion: knot flare, the nerve shock-wave on its deck, crown cables spark | `hollowShriek(loud)` (electrical, rising, never a human voice) | 90 |
| `hollow_seen` | pos | vigil: glass ripple, a bead up the optic stalk to the dais | `hollowChime(loud, 1.4)` | 20 |
| `hollow_missing` | pos | tally: one vial dims, the swarm swells | `hollowChime(loud, 0.7)` | 25 |
| `hollow_vent` | pos, k: sap / pneuma / heat / air | the kind's vent: a coloured puff of vapour (`haze`, amber, clear, ember, pale) | `hollowHiss(loud, 1.5)` | 40 |
| `hollow_jam` | pos | stepmill, drover, carousel, lavage: the grinding stop (dust puff) | `hollowGrind(loud)` | 40 |
| `hollow_grow` | pos, kind | a device finishing its growth: the caul splits and falls away | `hollowCreak(loud)` | 30 |

Unknown `hollow_*` kinds are ignored (as today); the test feeds every kind above with junk fields and asserts nothing throws.

### 8.3 New `audio.js` helpers (procedural, on the existing `_burst`, `_tone`, `_sweep`, `_voice` primitives)

| helper | recipe |
|---|---|
| `hollowBeat(loud, strength)` | lub: `_tone(55, 0.11, g)` + `_burst(120, 0.08, g*0.5, 2, 'lowpass')`; dub 0.18 s later: `_tone(46, 0.14, g*0.8)`; g = 0.12 * loud * strength |
| `hollowBreath(loud, inhale, dur)` | a persistent graph (8.4): noise -> bandpass 520 Hz Q 0.7 -> gain following the breath envelope (`setTargetAtTime`), pitch of the band rising 10 % on the inhale |
| `hollowPeal(loud, i)` | a tubular bell: partials f x [1, 2.76, 5.40, 8.93] with gains [1, .5, .25, .12], decays [3.0, 2.0, 1.2, 0.8] s, f = 196 x 2^(i/12 x 0.9) (an alien scale); a soft strike noise |
| `hollowRatchet(loud)` | `_burst(1400, 0.03, .08, 5)` + `_burst(300, 0.06, .06, 2, 'lowpass', 0.01)` |
| `hollowArc(loud)` | `_sweep(4200, 600, 0.35, .2, 1.5)` + `_burst(180, 0.6, .18, 0.7, 'lowpass')` + a fizz `_burst(6000, 0.9, .03, 0.5, 'highpass', 0.2)` |
| `hollowWhoosh(loud, dur)` | `_sweep(300, 1200, min(1.2, dur/4), .08, 1.2)` then `_sweep(1200, 200, 0.8, .05, 1.2, dur - 0.8)` |
| `hollowIris(loud)` | nine `_burst(2200, 0.025, .03, 6)` 0.15 s apart |
| `hollowGulp(loud)` | `_sweep(180, 60, 0.25, .1, 3, 'lowpass')` + `_burst(400, 0.12, .04, 2)` |
| `hollowDrum(loud)` | `_tone(72, 0.35, .14, 'sine', 0.55)` + `_burst(140, 0.25, .06, 1, 'lowpass')` |
| `hollowHiss(loud, dur)` | `_burst(5200, dur, .04, 0.6, 'highpass')` (dry: no splash component) |
| `hollowChime(loud, p)` | `_tone(1320 p, 1.2, .03, 'sine')` + `_tone(1980 p, 0.9, .015, 'triangle')` |
| `hollowCrackle(loud)` | three `_burst(3000 + r 2000, 0.02, .03, 4)` within 0.1 s (r: Math.random for a position-like jitter of pitch, allowed: sound, not light) |
| `hollowShriek(loud)` | `_voice(220, 1.8, .06, {type: 'sawtooth', formant: 2400, q: 3, slide: 2.2})` + crackles; no vowel formants (not a human voice) |
| `hollowGlass(loud)` | `_tone(2400, 0.5, .03)` + `_burst(3500, 0.08, .02, 3)` |
| `hollowGrind(loud)` | `_burst(800, 0.9, .07, 0.8)` with a falling `_sweep(500, 120, 0.9, .04)` |
| `hollowExhale(loud)` | `_burst(700, 2.2, .05, 0.6)` shaped by a slow attack (0.4 s) |
| `hollowBell(loud, p)` | `hollowPeal`'s first two partials at 880 p, short (1.2 s) |
| `hollowSink(loud)` | `_tone(60, 2.5, .12, 'sine', 0.5)` |
| `hollowGasp(loud)` | `_burst(450, 0.25, .06, 1.2)` twice, 0.3 s apart |
| `hollowCreak(loud)` | as the cocoon's creak, longer (1.2 s) |

`tests/test_hollow_ufo_client.py`'s helper list gains all of these (each must exist on `Audio.prototype`, play with a
sound card and be silent without).

### 8.4 Landmarks (heard on every deck)

Two persistent graphs owned by the hub, independent of the nearest-3 rule, for the nearest v2 hive within 220 m:

* **The Heart**: one-shot `hollowBeat` per beat (the Inmost Heart device's beat; if its visuals are not built, its tile's
  `bpm` and the hub's own clock), loudness `0.9 * clamp(1 - d / 90) * 0.5^n` (d = the distance to the column's axis box,
  n = deck boundaries between the camera and the heart's deck), so the heartbeat is heard everywhere and grows toward the
  centre: the player always knows where the column is. Stopped (`stop`): silence - its absence is the alarm.
* **The Lung**: `hollowBreath` following the Lung's phase, loudness `0.5 * clamp(1 - d / 60) * 0.5^n`.
* The Carillon's peals are one-shots with `HEAR 120` (the Fold) and the deck attenuation elsewhere.

### 8.5 Ambient sounds (`SOUNDING` entries; the nearest 3 within `sound.r`)

| kind | r | sound |
|---|---|---|
| carousel | 22 | ratchet clacks during a swing (one a tooth), a low groan when hand-turned |
| tally | 14 | glassy ticks as vials pass (0.3 Hz) |
| shelfward | 16 | spring ticks when anyone moves (stand-ins too: from their sub-pose changes), grille rattle on changes, knocking at high disquiet |
| censer | 18 | chain creak at the swing's ends; the ember's faint hiss |
| lavage | 22 | a dry continuous hiss under the vapour arches, scale clicks, a warm hum in the drying arches |
| drover | 22 | the hub's creak each quarter turn, cords' faint whistle |
| consoler | 10 | the reed hum (formant 600 Hz, no words), its pitch the kept voice's register when `vc` |
| mimic, lexicon, murmur | 10 | the veil's shimmer; the horn's breath; a breath in the horn |
| ignition | 26 | the belt's hum rising with `bs` and `ch`, corona hiss |
| lung | 18 (+ landmark) | the hoses' rasp near the thrones |
| orrery | 16 | a glassy hum whose pitch follows the rings, a liquid swirl |
| spinneret | 16 | the spindles' whirr |
| thorn | 16 | leaves rustling (louder with `fan`), the roots' crackle, the press's slow stroke |
| bellows | 14 | the sleeves' slow wheeze per wave, the bladder's gurgle |
| bloom | 14 | the separator's hum, a glassy creak as flasks swell |
| orchard | 14 | drips (a pitch per couch), the trunk's swallow |
| arbour | 12 | tendon creaks, the resin's crackle as it sets |
| inmost | (landmark) | the beat |
| lattice | 16 | a wordless whisper texture, a glassy tone at consensus |
| galvanic | 22 | the electric buzz (50/101 Hz), arc crackle at the pile, the switch's clunk |
| stepmill | 26 | paddle clunks, the line shaft's rumble |
| galley | 26 | the drum's boom per stroke, oar creak, pump heave, the sap's rush |
| yoke | 22 | the piston's gulp, the beam's creak |
| palate | 18 | the gut's gurgle and swallow, the cup arm's click |
| somnarium | 10 | a soft glass chime every 20-40 s |
| mindseye | 12 | dry scratching while lines creep, the slab's hum |
| mirrorhands | 10 | a glassy hum with her motion |
| throatway | 18 | the iris's clicks, the tube's breath of pressure, whooshes |
| vigil | 10 | a faint glass ring when her light steps, the lens's click |
| ganglion | 16 | the trunk's hum, spark crackles |
