
### Deck 2 - The Sanguine Works

#### 6.13 `orrery` - Haem Orrery (standard, rows)

*Silhouette.* Over a reclined woman three concentric rings of dark green glass tube counter-rotate like an armillary
sphere; her blood circles in them and parts into a red outer band and a straw-gold inner one; a ribbed bulb of packed
cells throbs on the spindle at her heart's pace; chitin petals take a frosted flask and drop it down a chute.

*Static `base` (batched).* bone: the couch frame (`S('couch')`, hinged at the hip line) and its foot rest; the spindle
(a `spar` rising behind her head at z 0.7 to y 2.4 and arching forward over her to the rings' centre `C = [0, 1.55, -0.1]`);
chitin: the petal flower's stalk at x 0.85 (y 0..1.2) and the chute (`ribTube` from the flower down into the floor); glow:
seams on the couch. Part `back` (the couch's back, tilting about the hip line): the back's ribs and head rest (bone).

*Living.* Rings: one InstancedMesh of `ringTube(1, 0.042)` (fluid `uMode 1`, `blood`) with 3 instances scaled 0.78 / 0.98 /
1.18 (tube radius 0.033 / 0.041 / 0.05: acceptable), each turned about its own tilted axis (axes 20, 90 and 55 deg from
vertical, seeded azimuths); angular speeds `(0.5, -1.1, 1.8) * (0.3 + 0.7 * sp)` rad/s (counter-rotating), integrated.
The fluid's `uSep = smoothstep(0.2, 0.8, sp)` (the bands part as the rings speed up: red outer, gold inner), `uFlow = 0.6
* sp`. Spokes: 6 thin `spar`s (bone, instanced) from the spindle's tip to the rings, flexing with them. Bowl: a `sac`
(r 0.16, ribbed by `pinch`es) at `C`, fluid `uMode 2` `haem`, its scale `1 + 0.03 * sin(2 PI bpm/60 t)` (her pulse from the
live occupant's `vit`-less snapshot: use 72 bpm, faster `78 + 20 * bowl` - motion only), fill `uLevel = bowl`. Lines: 2
flex tubes (fluid `blood`, `uMode 1`, flow toward the rings while `on`, back when `on = 0`) from the couch arms' ports to
her inner elbows (`B(0).point('elbowL', [0, -0.6, -(armD/2 + 0.1)])` and R). Petals: a skinned 5-petal flower (chitin) that
closes round a frosted canister (`vessel`, `haem`) and opens over the chute on an `fl` increase (2 s), the canister
dropping down the chute (0.8 s, scaled into it).

*Rhythms.* The couch tilt: `rc = 0.17 + 0.44 * tilt` eased over 4 s (a session start tilts her from 10 to 35 deg): the
`back` part turns by `rc`, and `hx.rc` reclines her with it. Her eyes follow the outer band: `hx.gz = [0.6 sin(a_outer -
yawToHer), 0.35]`. `cw = 1`: the rings brake to a stop over 2 s with a shriek (8.3) and hang crooked (+8 deg on ring 0's
axis), their fluid drained (`uLevel 0`, `uSep 0`).

*hx.* `rc`, `gz`, `drn = bowl`. *Stand-in.* `{on: 'endure', off: 'doze', mix: [['watch', .2], ['sag', .15]]}`;
`sa = 0.5 * bowl`. *Beacons.* `[0, 1.55, -0.1, 1.2, 'blood']`. *Sound.* a glassy hum whose pitch follows the ring speed
(two detuned sines), a soft liquid swirl; the petals' click.

#### 6.14 `spinneret` - Clot Spinneret (standard, facing rows)

*Silhouette.* A tall bone frame like a spinning wheel before a standing woman: two great chitin spindles whirl, flyers
orbiting at the ends of their spars; a pink-gold thread rises from a glass trough to a bobbin and visibly tightens as it
sets; a gland above her pulses and drips; fine bone fingers twist the strand; full bobbins roll into a rack.

*Static `base` (batched).* bone: the board behind her (`sweep` curved panel 0.6 x 1.9 at z 0.35, resin pad over it - resin),
the spars (two `spar`s from the board at hip height angled 25 deg out and down: her forearms rest on them), the frame's two
uprights (x +/-0.7, z -0.9, 2.4 tall) and cross-beams; chitin: the bobbin rack at x 0.95 (a vertical rack of 6 pegs);
glass: the trough (a `vessel` half-pipe 0.8 m along x at y 1.0, z -0.6; fluid `silk`, `uMode 0`, `uLevel 0.6`);
glow: seams. Part `rotor` (one geometry, two instances): a chitin spindle (axis x, `ribTube` r 0.05, 0.9 long) with a
U-shaped flyer (r 0.25) and hooks.

*Living.* Rotors at y 2.1 and 1.5 spinning at `(6 + 2 * sp)` rad/s (opposite senses: motion only) while `on` (flyers
orbit). Bobbin: a small `lathe` spool on the lower rotor whose wound thread thickens with `bob` (scale of a `silk`-coloured
glow cylinder 0.02 -> 0.07 r). Thread: one flex tube (fluid `silk`, glowing `uI 0.5`) from the trough's centre up to the
bobbin; its sag `0.12 * (1 - ten)` (it tightens as it sets). Twisting fingers: 4 skinned bone fingers on a small arm at the
trough's end that rotate in turn (0.8 Hz). Gland: a `gland` (r 0.18, `memb` + BREATHE, `uAmp 0.012`, its pulse at
`0.5 + 0.5 * drip` Hz) on the board's top at `[0, 2.15, 0.25]` with a duct to the trough; drips (2 glow drops, instanced)
falling every `1.6 / (0.2 + drip)` s. Lines: 2 flex tubes (fluid `blood`, `uMode 1`) from her inner elbows to the trough.
Bobbin off (`hollow_bobbin` fx or `rk` increase): a hook lifts the full bobbin and it rolls along a bone gutter into the
rack (1.5 s); `rk` sets how many rack pegs carry a bobbin.

*States.* `seal`: the gland's skin darkens and stops; `snarl`: the thread loops in a tangle (flex sag 0.35, a knot sphere);
`rest`: the spars lowered 0.2 m (her arms rest: `hx.rest`). *hx.* `rest`. *Stand-in.* `{on: 'endure', off: 'watch',
mix: [['talk', .2], ['sag', .1]]}`. *Beacons.* `[0, 1.6, -0.6, 1.0, 'silk']`. *Sound.* the spindles' whirr (bandpassed
noise at `400 + 300 * sp` Hz), a faint gland drip plink.

#### 6.15 `thorn` - Fever Thorn and its Root-Press (standard, a grove)

*Silhouette.* A tree with a trunk of black chitin twisted like a spine; bone branches lower like a slow claw to tap
amber-tipped glass thorns into the upper arms of the reclined woman in its chair; membrane leaves fan as her fever climbs;
the root-veins in the floor pulse ember-orange with her warmth; in a glass bole coral fronds turn from grey to gold.

*Static `base` (batched).* chitin: the trunk (`sweep` from the floor to y 3.6, r 0.32 -> 0.12, `twist 1.6` rad/m,
`RIBBED(8, 0.15)`, knot every 0.3 m), the chair grown from it (`S('couch')` at the anchor, its back fused to the trunk at
z 0.6); bone: 3 crown boughs and 4 roots arching over the floor out to r 2.2 (`sweep`, the root ends sinking into the
floor), the vial rack wheel's axle at x -0.55; glass: the bole (a `vessel` window 0.5 x 0.7 in the trunk's side at
x 0.45, y 1.1..1.8, facing +x/-z); glow: ember veins along the roots (`vein` cores, colour #ff5a1a, `uI` from `tmp`).

*Living.* Canopy: 60 membrane leaves (one InstancedMesh of a curved leaf quad, `memb` + `SWAY`), fanning at
`uSw = 0.02 + 0.06 * fan`, `uPh` rate `1 + 3 * max(0, tmp - 0.66)` rad/s (they fan faster above 38.0 C). Branches: 2 skinned
claw boughs (bone, 3 bones + a glass thorn each; the thorns' amber tips `glow`): idle they hang high and sway; on a
`dose` change each lowers over 10 s until its thorn touches her upper arm's outer side over the sleeve
(`B(0).point('shoulderL', [-(armW/2 + 0.4), -3, 0])` and R), holds 2 s, rises over 6 s. Galls: 3 `memb` bulbs on the
trunk, their scale `0.7 + 0.5 * gall`. Bole: 12 coral fronds (`coral`, `uGrow = 1`, colour from grey #8a8a88 to gold
#e8c060 by `fr`, swaying `SWAY` with the press's strokes at 0.5 Hz while `press`); a fluid column behind them (`plasma`,
`uMode 0`, `uLevel 0.3 + 0.6 * fr`). Vial rack: 6 small `vessel` vials (serum: black with amber) on a wheel that ticks
round one step a vial (`vi`). Root veins: `uI = 0.2 + 0.6 * tmp` with a 0.4 Hz +/-15 % pulse (her warmth). A press line
(flex, `plasma`) from her inner elbow to the bole while `press`.

*States.* `bind`: a bone pin and a glyph band lock the boughs high (they cannot lower; the band glows); `fan` with no
occupant: still. *hx.* `tmp`. *Stand-in.* `{on: 'endure', off: 'doze', mix: [['drift', .2], ['haze', .1]]}`, `tmp` from
the tile. *Beacons.* `[0, 0.1, 0.8, 2.2, '#ff5a1a', tmp]`, `[0, 3.0, 0.6, 1.6, 'glow']`. *Sound.* leaves rustling (filtered
noise, louder with `fan`), the roots' faint crackle with `tmp`, the press's slow wet stroke at 0.5 Hz.

#### 6.16 `bellows` - Ichor Bellows (row: beds head to head)

*Silhouette.* An open ribbed bed; segmented sleeves of dark membrane over bone hoops - like ribbed caterpillars - lie
over her arms and lower legs, over her clothes, breathing in slow waves from wrist to shoulder and ankle to knee;
glinting droplets race up hair-fine capillaries into a crown of faintly green flasks at the bed's head; a bladder heaves
beneath.

*Static `base` (batched).* bone: the bed (`S('bed')` with a bolster under the knees, 2.1 x 0.8, top at y 0.62, its ribs
open at the sides); chitin: the flask crown's frame at the head (z 1.2, y 0.9..1.6: a ring of 5 sockets); glass: 5 flasks
(`vessel`, one InstancedMesh: fluid `ichor`, `uMode 0`); glow: seams.

*Living.* Sleeves: 4 sleeves (both arms shoulder->wrist, both shins knee->ankle) x 6 segments = 24 instances of a short
membrane tube segment (`ribTube` piece with 2 bone hoops; `memb` + `BREATHE`: `uK = 6` (the wave along each segment), the
instance colour's `r` channel carrying the segment's index along its sleeve so the wave travels limb-long: `uPh - aT * uK -
iCol.r * 2.0`), placed each frame along her limbs from `B(0)` (segments spaced along shoulder->elbow->wrist and
knee->ankle, radius `(max(armW, armD)/2 + 0.9) * s`, over the sleeve); the wave rate `0.25 * (0.4 + 0.6 * wv)` Hz
(slow: 4 s a wave at `wv` 1), amplitude `uAmp = 0.008 + 0.012 * pr` (capped: the sleeves press gently). Hoops: the bone
rings in the same instances (a second, bone InstancedMesh sharing matrices). Capillaries: 5 thin `vein` threads (one merged
flex geometry, fluid `ichor` with beads) from the line at her inner elbow up along the bed's frame to each flask, beads
racing at 1.2 m/s, one every 0.8 m (1.5 a second past any point), while `on`. Flasks fill `uLevel = fl`. Bladder: a `sac` under the bed (`memb` + BREATHE, its period the
same as the sleeves). A drip line at her lips: a thin bone tube ending 0.06 m from her mouth (`B(0).point('head', [0.8,
0.9, -4.6])`), a water bead forming every 8 s - never touching her.

*States.* `punct`: one flask cracked, its level falling to 0 over 20 s into a drain grate under the bed (no pool on the
floor); `back`: all flasks dark and empty (burst only with the line withdrawn: the panel's rule). *hx.* `drn = fl`.
*Stand-in.* `{on: 'doze', off: 'doze', mix: [['endure', .25], ['watch', .15]]}`. *Beacons.* `[0, 1.25, 1.2, 0.9, 'ichor']`.
*Sound.* a slow wet wheeze per wave (filtered noise swell, 4 s), the bladder's low gurgle; capillaries silent.

#### 6.17 `bloom` - Root Bloom (standard)

*Silhouette.* She lies in a trough-bed of bone ribs like an opened ribcage; over her, five flasks of living glass veined
red and green hang from a canopy of fused vertebrae, white coral branching inside them; a separator bulb spins and throbs
at the bed's foot; pulses run up the lines.

*Static `base`.* bone: the trough (`ribCage` axis z, h 2.2, w 0.9, d 0.5, n 8, open PI (the cage opened upward), flare
0.35), the canopy (`vertebralArch` along an arch over the bed from z -1.2 to z 1.2 at y 2.6, with 5 hooks); chitin: the
separator's housing at the foot (z -1.4); glow: seams.

*Living.* Flasks: 5 `vessel`s (r 0.15, 0.4 tall) hanging from the hooks (fluid `bloom`, `uMode 2`), each with a `coral`
inside revealed by `uGrow = fl[i]`; their scale `0.7 + 0.3 * fl[i]`; a ripe flask (`fl >= 0.95`) sags 0.08 m lower and
weeps a bead of light down its outside every 6 s. Separator: a `sac` bulb (r 0.2, `memb`) on a rotor turning at
`4 * sep` rad/s, throbbing (scale +/-0.04 at 1 Hz). Lines: 2 flex tubes (fluid `blood`, beads up toward the separator at
`0.5 * col` m/s) from her inner elbows to the separator. `chill`: the flasks frost over (their glass `uMist 0.8`, white)
and the corals stop; `wth` index: that flask's coral greyed (`uGrow` held, colour c1 grey) and drooping.

*hx.* `ach = mob` (the bone ache while mobilising). *Stand-in.* `{on: 'endure', off: 'doze', mix: [['watch', .2],
['despair', .1]]}`. *Beacons.* `[0, 2.2, 0, 1.4, 'bloom']`. *Sound.* the separator's hum (`200 + 120 * sep` Hz), a glassy
creak as flasks swell.

#### 6.18 `orchard` - Replenishment Orchard (hero)

*Silhouette.* A tree of twisted vertebrae arches over six reclined couches in a ring; from each branch hangs a swollen
translucent fruit of grey broth with an amber sediment, dripping through a glass chamber into a fine line in a woman's
forearm; a peristaltic swell climbs the trunk; heat-veins glow dull orange in the couches' ribs.

*Static `base`.* bone: the trunk (`vertebralArch` along a twisted vertical path to y 4.3, pitch 0.22, scale 2.2 -> 1.2)
with six boughs (`vertebralArch` arching out to r 1.3, y 2.4); chitin: six couches (`S('couch')`, rc 0.52, radius 1.9,
facing in), cuff rests; flesh: the trunk's inner gel conduit (a `ribTube` inside the vertebrae, `LIT+PERI`: a swell every
30 s climbing in 8 s, `uBA 0.05`); glow: ember heat-veins inside the couch ribs (`glow`, #ff7a3a, `uI 0.25 + 0.5 * warm`).

*Living.* Fruits: 6 `sac`s (r [0.2, 0.28, 0.2]) hanging under the boughs (fluid `broth`, `uMode 0` with its bands
reversed: amber sediment at the bottom), their scale `0.85 + 0.2 * fr` and a slow slackening as they drip; on a transfusion
(bit of `tx`) that couch's fruit is a dark-red `haem` instead. Drip chambers: 6 small `vessel`s (glassF) under the fruits,
a drop of light falling inside each every `2 / (0.25 + dr[k])` s. Lines: 6 flex tubes (fluid `gel`) from each chamber to
her left inner forearm (`B(k).point('elbowL', [0, -lowerArm * 0.55, -(armD/2 + 0.15)])`). Cuffs at both wrists.

*hx.* none (the hand-to-the-line fidget is in the pose). *Stand-in.* `{on: 'doze', off: 'doze', mix: [['talk', .25],
['watch', .15], ['endure', .1]]}`. *Beacons.* `[0, 2.3, 0, 2.4, 'broth']`. *Sound.* soft drips (pitch per couch), the
trunk's low swallow when the swell climbs.

#### 6.19 `arbour` - Mending Arbour (standard)

*Silhouette.* An arbour grown from a ribcage arches over a sloped board; five jointed fingers of bone hang from it on
tendons - a surgeon's hands made of finger-bones - setting a break and closing an amber splint cage of glowing callus
resin over the hurt limb; a captive healer stands at the board's side.

*Static `base`.* bone: the arbour (`ribArch` span 1.8, rise 2.4, depth 2.2 along z: 4 ribs over the board), the board
(`S('board')`, raised 20 deg at the head, z from -1.1 to 1.0); sinew: the tendons' anchors on the arbour's spine; glow:
seams; sap tubes (`vein` cores, pale gold #ffd890) along two ribs.

*Living.* Fingers: 5 skinned fingers (bone, 3 phalanges each = 15 bones) hanging from the spine on tendons (sinew flex
tubes), their tips IK-ing to points round the hurt limb (`lim`: 1 L forearm, 2 R forearm, 3 L shin, 4 R shin; the limb's
axis from `B(0)`: elbow->wrist or knee->ankle), moving in small, precise, unhurried motions (each tip a slow figure-of-eight
of 1.5 cm at 0.3 Hz, seeded) while `fing > 0`, folding back up when 0. Cage: a ribbed `resin` cylinder (resinB/F, 6 rings)
around the limb's axis between its joints, its rings closing from open (scale 1.8) to snug (1.0) by `cg`, its inner glow
`uI = 0.2 + 0.6 * knit * pulseWave(0.3 Hz)` (brightening as the bone knits). Dressings: a pale band (clot-silk, pink-gold,
`fluid silk` flat) round the limb when `dress`.

*hx.* `lim`, `u = knit`. *The healer* (slot 1): the `healer` pose at `[0.85, 0, 0.1, PI/2]`; when present the fingers slow
to half and two of them pause over her hands (they watch her work). *Stand-in.* patient `{on: 'endure', off: 'doze', mix:
[['sag', .2]]}`; healer `{on: 'work', off: 'watch'}`. *Beacons.* `[0, 1.0, 0, 0.9, '#ffb04a', knit]`. *Sound.* soft creaks of
tendons, a resin's faint crackle as it sets.

#### 6.20 `inmost` - Inmost Heart (hero, the column's middle)

*Silhouette.* In the middle of the Vital Column hangs a heart of glistening red-black flesh 6 m wide and 7 high, bound in
chitin bands and veined with green arteries; it contracts with a woman's pulse, bulges racing out along its great vessels;
through a window of membrane in its wall a woman lies in a hammock in its inner chamber, the chamber walls pulsing round her.

*Static `base`.* flesh: the heart body (`sac` with lobes: two atria above, a ventricle mass below, r [3.0, 3.4, 2.5] at
y -3.6; `LIT+BREATHE` so the beat deforms it: `uK = 0`, `uPh = PI/2` so the wave term is 1, and `uAmp` set per frame from the beat); chitin: 6 bands (`plates` along ellipses round
the body); cart: the great vessels (4 `ribTube`s r 0.4 - 0.6 leaving the top and bottom into the column's wall, toward the
plan's heat and haem runs); glow: the green arteries (`vein` cores along 14 seeded paths over the surface, colour #6dff9a,
beads 0.5 m/s, front on each beat), the chamber window's rim.

*Living.* The window: a `memb` oval (B/F, 1.8 x 1.4) in the wall facing -z at `[0, -3.2, -2.3]` (`g.win` rotates it to the
landing's side). The chamber: an inner `sac` (flesh, inverted normals, `BREATHE`) round the hammock. The hammock: a
`memb` sling (B/F) between two ribs at `[0, -3.4, -0.9]`, rising and falling 0.02 m with each beat.

*Rhythms.* The beat: period `60 / bpm` s; each beat a double contraction (lub at 0, dub at 0.18 of the period): the body's
`uAmp = -0.06 * fl * pulse(t)` with `pulse` a sharp rise (0.08 s) and a slow release (0.35 s) for each of lub and dub; `sig.beat` fires the conduits' fronts and the
world's `uHiveLive.y`. Fear (low `fl`, high `tp`) makes it flutter: the period jitters +/-20 % (seeded), the amplitude
falls to 0.6. The arteries' light: `uI = 0.35 + 0.25 * fl`, its pulse `pulseWave` at the beat rate **only while the rate is
<= 1.8 Hz** (above it the light holds steady: the light rule; the flesh still beats). `ho` (a handover): the heart idles on
its own slow beat (40 bpm) for its duration, the window dims. `stop` (cut down without one, or `hollow_heart {what:
'stop'}`): the beat stops, the arteries fade to 0.1 over 3 s, the hub's `sig.shock` dims every device's `pwK` by 25 % for
4 s (eased) - the hive's stumble seen everywhere; a restart (`what: 'restart'`) builds back over 6 beats. `bleed`: a
froth of pale bubbles at the vessels' joints (`fluid` bubbles on the vessels' cores), `fl` low.

*Carried.* `slotFrame`: the seat plus `0.02 * beatPulse` in y. *hx.* none. *Stand-in.* `{on: 'calm', off: 'calm',
mix: [['endure', .2]]}` - she is the best-kept woman in the factory. *Beacons.* `[0, -3.6, 0, 4.5, '#6dff9a', fl]`.
*Sound.* the Heart is the factory's landmark (8.4): its beat heard on every deck, louder toward the column.

#### 6.21 `lattice` - Reckoning Lattice (hero)

*Silhouette.* Six women on tall bone thrones in a ring, the thrones' backs curving up and inward overhead like the
fingers of a closing hand; between the fingertips a sphere of light-glyphs turns through the hive's sums; threads of light
run from each woman's fine filament net to the sphere; rings of glyphs light the floor.

*Static `base`.* bone: six thrones (`S('throne')`, radius 2.6, facing in) whose backs continue as long finger-bones (3
phalanges, `spar`s with knuckles) curving up and in to tips at radius 0.9, y 4.3; chitin: the cuff rests and the dais
ring; glow: seams in the knuckles.

*Living.* The sphere: a `glyphBand`-mapped sphere (r 0.85 at y 3.1; glyph, `uI = 0.3 + 0.5 * cons`), turning at
`0.3 + 1.2 * sum` rad/s while it computes and slowing to 0.1 on a pause; on a `cnt` change (consensus) a ring of light
swells outward over the floor rings (`glyph` flat bands r 0.6..2.0, strength ramped up over 0.5 s and down over 1.5 s - a
swell, never a flash). Threads: 6 `vein` threads (one flex geometry) from each net to the sphere, `uI` per mind (bit of
`mind`: 0.6, else 0.1); a falsifier's jitter (`fal`) is a thread whose beads stutter (seeded). Nets: on each occupant's
hair a frost-fine filament net (`filaments`: 12 arcs over the crown from `B(k).point('head', [4 cos a, 8.1, 4 sin a])`,
glow `uI 0.3`), resting on the hair, never at the face.

*hx.* none. *Stand-in.* `{on: 'engaged', off: 'watch', mix: [['talk', .15], ['sag', .1]]}`. *Beacons.* `[0, 3.1, 0, 1.8,
'glow']`. *Sound.* a whispering of many soft voices without words (filtered noise with formants, very low), a glassy tone
at each consensus.

#### 6.22 `murmur` - Murmur Conduit (standard)

*Silhouette.* In a narrow alcove a woman sits in a speaking cowl of thin ribbed membrane open at her face, a bone horn
before her mouth; pale violet speaking-veins run from the alcove into the walls.

*Static.* bone: the chair (`S('chair')`), the horn (`horn`, its bell 0.2 m before her mouth, curving down and back into the
alcove wall where the veins start); chitin: the alcove's ribs; glow: the veins' first metres (`vein` cores #b69cff, the
plan's `speak` runs continue them through the halls).

*Living.* The cowl: a `memb` hood (B/F, a `sac` opened at the front: r [0.33, 0.42, 0.33]) round her head and shoulders,
fixed to the chair's back (it does not follow her head; it is large enough that her head moves inside it); its veins'
`uInner` breathe with her voice (0.1 + 0.3 * talk). The horn's bell glows on each phrase (`ph` change: a swell up over
0.3 s, down over 1.2 s) and launches a front along the speaking veins (`hollow` hub: `conduits.front('speak', alcove
point, 3 m/s)`), coloured warm gold instead of violet when `hope >= 0.5` (her hope slipped into the script: the player can
read it in the light; the hive's mind cannot). `cut` bits: the veins to those halls dark from the alcove on.

*hx.* none. *Stand-in.* `{on: 'speak', off: 'silence', mix: [['silence', .2]]}`. *Sound.* her own voice is the server's
speech (lines); the device adds only a faint breath in the horn.
