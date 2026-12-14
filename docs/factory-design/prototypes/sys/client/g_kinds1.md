
### Deck 1 - The Fold

#### 6.1 `carousel` - Grading Carousel (hero)

*Silhouette.* A 5 m turntable of black chitin scales round a column of stacked vertebrae, six upright ribbed cradle-plates
on its rim, each holding a standing woman who faces outward; above, a chitin crown hangs from the dome with six folded
bone arms, each ending in an instrument; a ring of yellowed ratchet teeth round the column's foot, a curved pawl biting it.

*Static `base`.* bone: the column (`vertebralArch` vertical y 0..5.2, pitch 0.2, scale 1.6), the ratchet ring (36 teeth,
`plates` round a circle r 0.62 at y 0.55, curl 0.6), a capstan bar through the column at y 1.0 (two `spar`s, 0.9 m each
way: the Keepers' hand-turn); chitin: the crown (`sweep` circle r 2.3 at y 5.2, r 0.09, `RIBBED(6, 0.2)`), six arm roots,
the floor collar ring (r 2.6, y 0.05); glow: a seam along the collar and six keystone glyph dots on the crown. Part
`wheel` (turns about y): chitin the deck disc (`lathe` r 2.5, 0.28 thick, 36 radial `plates` on top), six spokes (`spar`
hub to rim); bone six cradle-plates (each a curved ribbed panel 0.7 x 1.9 m: 7 horizontal `ribTube` ribs between two
`spar` uprights, standing at r 2.15 with its back to the hub), six weighing discs (r 0.3) at their feet, the cuff struts.

*Living.* Skinned arms (bone, chitin; 6 arms x 3 bones + 6 instrument pieces + the pawl + the bell pendulum = 26 > 24:
the pawl and pendulum go in a second palette - two skinned meshes per material are still 4 draws, so use 2 meshes of 13
bones: arms 0-2 and arms 3-5 each with their instruments; the pawl rides with arm 0's palette, the pendulum with arm 3's).
Instruments: 0 calipers (two curved bone jaws) and the weighing disc's glow; 1 the lancet cup with five glass threads
(fluid, `vessel` threads 0.6 m, `uMode 0`, `blood`); 2 the breath horn (`horn`, its bell before her face) and grip bulb
(`gland`); 3 the startle bell (a bone bell on a pendulum, behind her at the hub side); 4 the lantern pane (glass 0.5 x 0.7
in a bone frame; its face a `tex` drawing of a schematic - bones, vessels, a heart, two lungs, never her outline or
surface - from a 128 x 192 canvas made once, the heart mark pulsing 1.1 Hz +/-20 %); 5 the bander (a chitin ring clamp).
Cuffs: 12 (two a plate) on short struts at her hips.

*Rhythms.* Wheel angle `A`: on a change of `st.k` from k0 to k1 (forward, mod 6) a swing of `(k1 - k0) * 60 deg` over
`T = tq >= 0.3 ? 1.2 : 3.6` s with `ease = 1 - (1 - u)^3`, then a settle `2 deg * exp(-4 tau) * sin(2 PI 1.6 tau)` for
0.8 s; the pawl lifts and drops over each tooth (`0.25 * abs(sin(6 PI u_step))`), one ratchet clack a tooth (<= 10/s).
Station `i` is at `phi_i = i * 60 deg`; the slot at it is `s = (i - k) mod 6`. Arm `i` unfolds (IK over 2 s, `D._ik`) when
bit `i` of `st.act` is set, to its target in that slot's frame: 0 calipers over her head (`[0, 2.0, 0.25]` from her seat,
her local frame) and the disc's glow; 1 the cup at her right hand (`[0.25, 0.95, -0.2]`); 2 the horn's bell 0.2 m before her
mouth, the bulb at her left hand; 3 the bell 0.6 m behind her head; 4 the pane at her left, turned to her (`[-0.55, 1.4,
-0.1]`); 5 the clamp at her right wrist. Folded arms breathe +/-2 deg at 0.12 Hz (seeded). Threads fill `uLevel` 0 -> 1 over
8 s while arm 1 is at work (reset when its slot changes). The bulb swells with her breath (0.3 Hz, scale 1 +/- 0.06). The
pendulum swings 0.5 Hz, +/-25 deg; a `hollow_startle {pos, slot}` fx strikes it and kicks `start` on that slot's woman.

*States.* Empty plate: cuffs open and hanging, disc dark. `jam`: the pawl wedged at 0.5, an amber ember at the tooth, no
swing. `lock` (a release step): the pawl locked, an amber ring round the column. `mute`: the clapper bound with sinew,
the bell does not swing. Power under 0.3: arms sag toward folded at 0.1 rad a second; under 0.05 the wheel cannot turn.

*hx.* `st` = the station index of slot `s` (`(s + k) mod 6`). *Stand-in.* `{on: 'endure', off: 'watch', night: 'doze',
mix: [['talk', .15], ['despair', .1], ['watch', .2]]}`. *Carried.* `slotFrame`: `f = A + s * 60 deg`, position `(2.15 sin
f, 0.32, -2.15 cos f)` in the device frame, yaw `-f` (facing out). *Beacons.* `[0, 5.2, 0, 1.4, 'glow']`, `[0, 0.6, 0,
1.0, 'glow']`. *Band.* After station 5 she wears the band: person.js `setBand(on)` (a chitin bracelet with a green seam
over her right sleeve) from the snapshot's `band: 1` [I-13, optional].

#### 6.2 `tally` - Tally Spindle (fixture)

*Silhouette.* In a high niche, a tall drum of hundreds of small glass vials turns slowly on a bone spindle; each vial glows
its wearer's state; glyph swarms crawl over it when the Cantor re-sorts.

*Static.* bone: the spindle (`spar` y 0.2..4.2, r 0.06, knobs 5), two bearing collars; chitin: the drum's frame (two
rings r 0.85 at y 0.9 and 3.5, 24 vertical staves `ribTube` r 0.015); the console plinth at the anchor (a chitin lectern
0.9 high with a glyph strip - glow). Part `drum` (turns): 240 vial sockets (merged small `cyl` cups, chitin).

*Living.* Vials: one InstancedMesh of 240 small `vessel` glasses (glassF, one pass) + one InstancedMesh of 240 inner
glows (`glowSoft` discs, additive, instance colour): the vial colours come from `st.c` (fractions green / amber / red /
violet / dim) distributed over the 240 vials by a seeded permutation (the same vials keep their colour while the counts
hold; a count change re-colours the fewest vials). Each vial's colour moves toward its target by <= 0.2 a frame (watched:
additive instance colours). Glyph swarm: a `glyphBand` (r 0.9, h 2.6, glyph, `uI` 0) brought up to 0.6 for 6 s whenever
`st.sort` changes, scrolling at 0.3 cells a second, then down.

*Rhythms.* Drum 0.05 rad/s (stopped when `tg`); a `hollow_missing {pos}` (or `dimv` change) fades one vial to dim over
2 s and swells the swarm. *Beacons.* `[0, 2.2, 1.1, 1.6, 'glow']`. *Sound.* glassy ticking as vials pass the console
(0.3 Hz), a chime on `hollow_missing`.

#### 6.3 `shelfward` - Shelf Ward (row; one tier of ten niches)

*Silhouette.* A tier of ten niches cut into ribbed bone, each 1 wide, 2 high, 2 deep, shut by a black ribbed grille; a
tendon feed-tube ripples along the tier's top, dripping into a small basin in each niche; a lintel glyph over each niche
with three bone tumblers; dull ember floor lamps under the tier's lip. Tier above tier, hundreds of faces at grilles.

*Static `base` (batched).* bone: 11 rib partitions (`ribCage`-style vertical ribs, 0.06 thick, at x = i - 0.5, y 0..2,
z -0.45..1.5), the lintel beam (`spar` along x at y 2.0) with ten blank bone plaques, 30 tumblers (small `cyl` drums,
three a niche, beside the lintel); chitin: the back wall plate (z 1.5), the grille rails (two `sweep`s
along x at y 0.05 and 2.0, z -0.47); flesh: the treadle plates (ten 0.9 x 1.9 plates at y 0.06, ribbed); glow: the floor
lamps (ten soft ovals under the lip, `lamp` colour ember #ff8a3a) and a seam under each grille rail.

*Living (per device).* Lintel glyphs (L0 only): one InstancedMesh of 30 small `glyph` quads on the plaques, three a niche,
the glyph index of each in its instance colour's red channel (`lockGlyphs(dev id + ':' + i, 3)`: the pattern a player
reads here and matches in the panel's lock). Grilles: one InstancedMesh of 10 grille panels (chitin, a geometry of 7 vertical ribbed bars and 3
cross-ribs, 0.95 x 1.95) sliding up by `1.9 * open_i` m (eased over 1.5 s; `open_i` from bit i of `st.g`); a jammed
grille (`jam` bit) stays up and leans 4 deg. Feed tube: one `ribTube` along x at y 1.85, z 1.2 (cart, `PERI`: a bulge every
20 s travelling the 10 m in 6 s, `uBA 0.03`), ten drip spouts (in the static part). Drips: one InstancedMesh of 10 small
`glowSoft` drops falling from each spout into its basin every `4 + seed % 3` s while `st.sp`. Treadles: their bob is in
the crowd (her own movement) - the plates are static.

*Rhythms.* Floor lamps `uI = 0.25 + 0.5 * lamp` with a 0.15 Hz +/-10 % breathing; the mainspring: a coil of chitin at the
tier's right end (static) with a glow band whose length shows `st.w`; `bled`: the coil's glow dark and sagging.

*hx.* none. *Stand-in.* The Shelf Wards are the factory's image of scale and almost all their women are stand-ins:
`{on: 'watch', off: 'watch', night: 'doze', mix: [['despair', .12], ['talk', .12], ['call', .04], ['endure', .2],
['listen', .1]]}` - so at any moment about half sit hugging their knees, a quarter lie, a fifth stand at the grille, a few
knock or reach toward the next niche; at night most lie. Disquiet (`st.dq`) shifts the mix toward `call`, `struggle`,
`talk` (`dq > 0.5`: x2). *Beacons.* `[4.5, 0.15, -0.3, 3.0, '#ff8a3a', lamp]`, `[4.5, 1.9, 1.2, 2.0, 'glow']`.
*Sound.* soft ticking of springs (when anyone moves), a grille rattle and sap hiss on `g` changes; with `dq > 0.6` a
faint knocking (hollow wood taps) at 1-2 Hz.

#### 6.4 `censer` - Lull Censer (fixture, hanging)

*Silhouette.* High over a ward a tall thurible-organ of black chitin and smoked glass swings slowly on a chain of
vertebrae; a crown of bone tines quivers; ribs contract and a pale violet-amber haze billows from gill-slits and sinks.

*Static (at the console).* chitin: the floor console (a lectern 1.0 high with a chain-pull handle: a `spar` lever and a
bone ring); glow: its glyph seam. Part `body` (swings, at `g.h`): bone the chain (`vertebralArch` 1.6 m down from `g.h`,
pitch 0.13); chitin the thurible (a `lathe` of an elongated urn 2.4 m tall, r up to 0.45, clad in `plates`), its ribs
(8 `ribTube`s down its sides); glass the reservoir window (`vessel`, the hush resin level `st.ch`, fluid `uMode 0`, colour
c0 .45 .3 .6 / c1 .7 .55 .35); gills: 6 vertical slits (dark throat material); 12 tines on the crown (bone, `SWAY`).
Ember: an inner `glowSoft` core seen through the gills.

*Living.* The body's pivot swings a pendulum `theta = 6 deg * sin(2 PI t / 8 + seed)` (stopped when `cap`); tines tremble
with disquiet (`SWAY` `uSw = 0.004 + 0.02 * dq`, `uPh += 2 PI * 7 dt`: a fine quiver of geometry, not of light); the ember
breathes at 0.2 Hz (`uI = (0.3 + 0.4 * ch) * pulseWave`). On a breath (`st.br` change, or `hollow_haze {pos, on: 1}`) the
ribs contract over 2 s (group scale x/z 1 -> 0.9 -> 1) and the haze starts: 12 `haze` quads (instanced) born at the gills,
drifting down and out over 120 s to a radius of 10 m and 1-2 m above the floor (each quad's path seeded), their strength
`uI` up toward `0.35 * hz` and down as `hz` falls (never above 0.35; tint `cfg.tint` or violet-amber #b48cff -> #e6a861).
`cap`: a chitin cap slid over the gills, the pendulum braked; `crack`: a dark crack across the reservoir glass, its level
sinking to 0 over 30 s (the resin drains into the console's grate).

*Beacons.* `[g.h + (0,-2.6,0), 1.0, '#e6a861', ember]`. *Sound.* chain creak at the swing's ends (0.25 Hz), a long gill
exhalation (filtered noise, 2 s) on a breath; with `dq` a faint rattling of tines.

#### 6.5 `carillon` - Calling Carillon (fixture, in the Bell-Well)

*Silhouette.* In a round light-well a peal of sixteen hollow bone tubes hangs from a ring of vertebrae; a knuckled chitin
striker sweeps round like a clock hand; at the balcony a pinned score-drum turns its pins; each struck tube swings and
its glyph band glows.

*Static.* bone: the ring (`vertebralArch` circle r 1.7 at `g.c`, pitch 0.18), the striker's hub; chitin: the console at
the anchor (the score-drum's cradle: two bone uprights and a chitin trough). Part `drum` (turns about x): a bone cylinder
1.2 m long, r 0.22, with 16 x 12 pins (small cones; the pattern seeded per device). 16 tubes: one InstancedMesh of a unit
`ribTube` (bone, r 0.07, lengths 1.5 .. 4.0 by index, instance scale) hanging from the ring at angles `i * 22.5 deg`; their
glyph bands: one InstancedMesh of `glyphBand` (glyph, additive, instance colour). Striker: a skinned 3-bone knuckled arm
from the hub reaching to the ring (chitin).

*Rhythms.* Idle: tubes sway in the draught (+/-1 deg, 0.1 Hz, seeded). A `hollow_peal {pos, seq:[tube...], pat}` plays:
the striker sweeps to each tube in turn (0.6 s each, eased), on contact the tube swings as a damped pendulum (4 deg,
`exp(-1.5 tau)`, 1 s) and shivers (2 mm at 18 Hz for 0.4 s - geometry), its band's colour rises to 1 and fades over 2 s
(watched); the drum turns 1/16 per strike, a pin clicking. `wedge`: the striker jammed against the ring, a bone wedge
visible, nothing plays. `muf` bit i: tube i wrapped in a dark sinew muffle (a second instance colour = dark, no glow).
`scr`: the drum's pins shown scattered (a different seeded pin set). *Beacons.* the ring's bands `[g.c, 2.0, 'glow']`.
*Sound.* section 8: each strike `hollowPeal(loud, i)` (tubular-bell partials), heard through the Fold, muffled on other
decks.

#### 6.6 `lavage` - Lavage Colonnade (hero) - entirely dry

*Silhouette.* A lane of eight ribcage arches over a moving floor of overlapping black scales; five arches breathe a faint,
dry, warm antiseptic vapour from round lamprey-mouth nozzles ringed with small chitin teeth; the last three glow dull
orange with warm air; the ribs flex in a slow wave from entry to exit; four wrist loops glide on an overhead bone rail.

*Static `base`.* bone: eight `ribArch`es (span 2.4, rise 3.0, depth 0.5) at `z = -1 - 2k`, the rail (`spar` along z at
y 2.7, x 0.25) on hangers from each keystone; chitin: the lane's kerbs (two `sweep`s along z), the drain grates' frames;
flesh: the nozzles - two per vapour arch (k 0..4) at shoulder height on the ribs, each a short tube ending in a ring of
16 small `cyl` teeth round a dark throat disc (throat material); glow: an orange core in each of the three drying arches'
ribs (`glow`, colour #ff7a2a) and a seam along the kerbs. Floor: one quad strip 2 x 16 m with the `tread` shader made
overlapping scales (`tread` gains `uScale = 1`: chevrons replaced by scale crescents sampled from `bio_scale`), `uScroll`
integrated from `st.v` (one metre of scales = one metre the walkers move).

*Living.* The arches' ribs flex as a wave: the static arches are a `LIT+PERI` variant with `aT = z / 16` and
`uBA = 0.04`, `uBT` moving 0 -> 1 every 4 s (ribs swell outward by 4 cm as the wave passes). Nozzles open and close with
the vapour: the throat discs' scale 0.6 <-> 1.0 at 0.25 Hz. Vapour: 20 `haze` quads (instanced) - pale, faintly warm
(#e8e0d0), strength `0.12 * vap` (never more), each born at a nozzle, drifting across the lane and rising 0.8 m while
fading over 2.5 s - a warm, dry shimmer that is gone before it settles; nothing condenses, nothing drips, nothing falls on
anyone, and no surface of hers is ever tinted, darkened or given a sheen by it. Drying arches: their cores `uI = 0.3 +
0.5 * ht` with a 0.2 Hz +/-15 % glow. Loops: 4 small chitin rings on the rail (instanced) at each walker's z; cords (flex,
sinew) from each loop to her right wrist (`B(s).point('elbowR', [0, -lowerArm + 1.6, 0])`), sagging 0.1 m.

*Rhythms and moving slots.* Floor distance `d(t) = d0 + v * (t - t0)` from the push (`st.d`, `st.v`), corrected toward a
new push over 1 s; walker `s` is at `p_s = clamp(d - 2 s, 0, 16)` metres from the entry: `slotFrame` gives `(-0.2, 0.06,
-p_s)`, yaw 0, `u = p_s / 16`; `hx`: `u`, `sp = v`. `jam` or `v = 0`: the scales stop, the wave stops, the loops hang.

*Stand-in.* `{on: 'walk', off: 'watch', mix: [['endure', .25], ['talk', .1]]}` (hushed or not, they keep walking).
*Beacons.* `[0, 2.4, -13, 2.0, '#ff7a2a']`, `[0, 2.4, -5, 2.0, 'glow']`. *Sound.* a soft continuous dry hiss under the
vapour arches (`hollowHiss`, no splash), the floor's scales clicking at their pace (1 click per 0.25 m), a low warm hum in
the drying arches.

#### 6.7 `drover` - Drover's Ring (hero)

*Silhouette.* Under the hive's only daylight, a great bone ball-and-socket hub hangs at the light-shaft's foot and swings
six long ribbed chitin arms like a spider's legs; each trails a soft cord to a walking woman's wrist round a worn track;
dust motes turn in the shaft of light.

*Static `base`.* bone: three struts (`spar`, r 0.08) from the hub at y 4.0 up and out to r 2.6, y 7.2 (to the shaft rim);
the socket cup (a `lathe` cup r 0.6); chitin: the track's kerb (a ring r 2.0 of `plates` on the floor, worn smooth:
`uTexK` low); glow: the hub's seam ring. Part `arms` (turns about y at the hub): the ball (a `sac` r 0.5, bone), six arms,
each two ribbed chitin segments (`ribTube` 1.6 m + 1.3 m, r 0.07 -> 0.04) bent at a knuckle - skinned (6 x 2 = 12 bones)
so the knuckles flex with the stride; the supported arm's padded bar (a `sweep` bar 0.7 m with a flesh pad) hangs from
arm `i` when bit `i` of `st.sup` is set (shown/hidden in the skinned mesh by collapsing its bone).

*Living.* Cords: 6 flex tubes (sinew, r 0.012) from each arm's tip (r 2.05, y 2.3) to her right wrist, swaying (the flex
sag point lags the arm by `0.15 * w` rad). The light shaft: a soft additive column (`glowSoft` crossed quads, 2 x 6 m,
pale #fff6e0, `uI 0.35 * daylight`) and 48 motes (`pts`, a slow swirl, `_stepCloud`) within it, only by day
(`uDaylight > 0.3`). The knuckles flex `+/-0.08` rad at the walkers' step rate.

*Rhythms and moving slots.* Boom angle `A(t) = a0 + w * (t - t0)`, corrected toward each push over 1 s; slot `s` at `f =
A + s * 60 deg`: `slotFrame` position `(2.0 sin f, 0.03, -2.0 cos f)`, yaw `-f - PI/2` (walking the tangent), `hx`:
`sp = w * 2.0` (<= 1.1 m/s), `sup`, `sat` from the bitmasks. A `hollow_jam` or `slip` change: the slipping arm jerks back
5 deg (spring, 0.6 s) and its walker gets a `tug` kick; the whole round slows over 1 s. `jam`: the arms stop; the ball's
seam goes amber.

*Stand-in.* `{on: 'walk', off: 'watch', mix: [['talk', .2], ['watch', .1]]}`; `sat` bits: the sitting pose.
*Beacons.* `[0, 4.0, 0, 1.2, 'glow']`, the shaft `[0, 5.5, 0, 2.5, '#fff6e0', daylight]`. *Sound.* the hub's slow creak
(a low bone groan every quarter turn), cords' soft whistle, footsteps carried by the crowd's own walk sounds (none added).

#### 6.8 `consoler` - Consoler (standard, alcove)

*Silhouette.* In a 2 x 2 alcove a faceless effigy of warm cloudy resin sits on a bench grown from the wall, amber light
moving inside it like blood; its over-long jointed fingers rest over her hand; its throat-reeds hum.

*Static `base` (batched).* bone: the bench (`S('chair')`, two seats wide) and its ribbed back grown into the alcove wall;
chitin: the alcove's lip (an arch of `plates`); glow: a seam under the bench.

*Living.* The effigy (seated at `[-0.9, 0.46, 0.2]`): its body is a stand-in-like figure but its own geometry - a smooth
featureless resin mannequin: torso a plain `lathe` (no chest shaping), head an ovoid without features, a ribbed spine visible
through it (`vertebralArch` inside, bone), arms as `sweep`s; drawn `resinB/F` with `uI` driving an inner glow and a slow
inner flow (the resin shader's veins moving at 0.05 m/s: `uGrow` repurposed as phase); skinned near arm (shoulder,
elbow, wrist + 6 finger bones of 3 joints = 2 + 18 = 20 bones; one skinned bone mesh for the fingers) whose hand IKs onto
her left wrist (`B(0).point('elbowL', [0, -lowerArm + 1.2, -0.6])`) when `hand = 1`, and lifts 0.25 m above it when
`hand = 0`; its head turns toward her over 4 s (yaw toward her head, clamp 0.6). Reeds: a cluster of 7 thin glass reeds at
its throat (`glow` instanced, `uI = 0.15 + 0.5 * hum * pulseWave(1.2 Hz)`) - brighter while `vc = 1` (the kept voice) and
a violet tint on `ph` changes (a fixed phrase spoken through it). The effigy breathes (scale 1 +/- 0.015 at 0.2 Hz).

*Rhythms.* If her mode is `struggle`, `resist` or `defiant` (live, or the stand-in's), the hand lifts away and returns
after 10 s, patiently, if she has settled. *Stand-in.* `{on: 'endure', off: 'watch', mix: [['calm', .2], ['despair', .15],
['defiant', .1]]}`. *Beacons.* `[-0.9, 1.0, 0.2, 0.8, '#ffb060']`. *Sound.* a soft reed hum (formant, no words), its pitch
the kept voice's register when `vc = 1`.

#### 6.9 `mimic` - Mimic Glass (standard, booth)

*Silhouette.* A seated woman before a tall oval of dark glass; a veil of fine glowing filaments hangs a hand's breadth
from her face, never touching it; behind the glass a resin drum turns, inscribing spirals; a Mask may sit beyond the
glass, its face dimly mirroring hers.

*Static.* bone: her chair (`S('chair')` with cuff rests), the oval's frame (a `ribTube` ellipse 1.2 x 2.0 at z -0.9);
chitin: the booth's side panels and the drum's cradle at z -1.6; part `drum` (turns about x): a resin cylinder r 0.25,
0.8 long with a `tex` spiral band (the recorded reel). Glass: the oval pane (glassB/F, `uTint .02 .03 .03`, `uAlpha 0.55`:
dark but see-through: a Mask seated behind is seen dimly).

*Living.* The veil: 40 filaments (`filaments`, glow, `uSoft 3`) in a curved sheet 0.3 x 0.4 m placed 0.11 m before her face
(`B(0).point('head', [0, 3.6, -6.2])` and the head's quaternion, scale `m.s / 0.053`), shimmering (`uI = 0.25 + 0.25 *
pulseWave(0.8 Hz)` while `on`) - never closer than 0.08 m to the head's front (asserted, 11.1). The drum turns at
`0.4 * rec` rad/s while on; `spoil = 1`: its spiral band breaks into scattered dashes. `cov`: a chitin shutter slides over
the glass (1 s). `dim`: the booth's light lowered (its glow seams x 0.3).

*Stand-in.* `{on: 'talk', off: 'watch', mix: [['silence', .15], ['listen', .2]]}`. *Sound.* a faint high shimmer of the
veil (very soft), the drum's ticking.

#### 6.10 `lexicon` - Lexicon Well (standard)

*Silhouette.* A seated woman at a lectern under a bone chute from the vault above; slender tendrils set one stolen
thing at a time on a chitin tray before her; a bone horn before her mouth listens; then the tray tilts and the thing
slides into one of five small gullets.

*Static.* bone: the lectern-chair (`S('chair')`), the chute (`ribTube` from the tray up to the ceiling at y 3.2, r 0.18),
the horn (`horn`: bell 0.18 m before her mouth at seat height + 0.8, curling down into the floor); chitin: the five gullet
mouths in an arc at z -1.1 (small `lathe` lips, throat discs) with glyph plaques for food, tools, medicine, coins,
valuables (no words: the glyphs); part `tray` (tilts about its x axis): a chitin tray 0.5 x 0.35 at y 0.78, z -0.5.

*Living.* Tendrils: 3 skinned tendrils (4 bones each) from the chute's mouth that IK to the tray. The item on the tray:
`D._itemMesh(st.it)` - the item's own mesh from `itemmesh.js` `makeItemMesh({k})`, cached per key in a 16-entry LRU on
`D` (made when a new key first appears - an event, never per frame), placed on the tray. On a new `it`: the tendrils reach
up into the chute and bring it down (1.5 s). On `rt >= 0`: the tray tilts 25 deg toward gullet `rt` (0.8 s), the item
slides off along the tray and into the gullet mouth (0.6 s, scaled down), the tendrils retract. Horn: its bell's inner
glow `uI = 0.15 + 0.35 * talk` (her mouth working, from her live face or the stand-in's mode). `salt`: the horn's glow
turns grey-white for 60 s.

*Stand-in.* `{on: 'speak', off: 'watch', mix: [['silence', .2], ['talk', .2]]}`. *Sound.* the horn's breathy hum while she
speaks; a soft clatter as an item is routed; the chute's thump when one arrives.

#### 6.11 `ignition` - Spark Gallery (hero)

*Silhouette.* Four women stand on insulated resin pedestals round a twisted spire of bone and glass, their hands on
waist-high glass globes; a pale resin belt loops humming up the spire's column; corona crawls on a crown of chitin horns;
their hair lifts strand by strand; at the arc a bolt climbs the spire into the dark above.

*Static `base`.* bone: the spire (two `sweep` strands in a helix r 0.35, 0.25 m thick, from y 3.8 to y `3.8 + g.sp`
(default 6), round a glass core rod - glassF), the base column (a ribbed `lathe` r 0.7, y 0..3.6) with two windows; chitin:
8 horns (`horn`-like curved spikes 1.2 m, radiating from the column top at y 3.6), 4 pedestals (`lathe` resin r 0.35,
0.36 high, resin material) at radius 2.4, the ground rods' brackets; glow: seams. Globes: 4 `vessel` spheres r 0.28 on
bone stems at radius 1.8, y 0.95 (glassB/F one pair of InstancedMeshes) with inner `glowSoft` cores (instanced).

*Living.* The belt: a quad loop strip (0.6 wide) up the column's front between drums at y 0.5 and y 3.4, `tread` shader
with pale resin colour, `uScroll` at `bs * 1.6` m/s; the drums turn. Globe cores `uI` (per instance colour, watched) =
`0.15 + 0.75 * ch * field_k` where `field_k` = 1 if pedestal k is occupied and not grounded. Corona: 8 additive strips
along the horns (`glow`, `uSoft 2`: noisy streaks), strength `0.6 * ch^2`. Sparks: an InstancedMesh of 8 small arc
ribbons (2 per occupied pedestal) from her fingertips (`B(k).point('elbowL'/'elbowR', [0, -lowerArm - 0.6, -0.5])`) to the
globe's surface, each living 0.12 s, spawned at <= 2 a second per hand while `ch > 0.3` (positions random, strengths
ramped). Hair: per occupied pedestal an InstancedMesh of 14 thin quads (`wisps`) rooted on a ring at the crown of her head
(`B(k).point('head', [4 cos a, 8, 4 sin a])`), coloured her hair colour (from the look or the app), lifting outward and up
by `0.35 * ch` rad each with its own phase and a slow waver: her hair rising strand by strand. Ground rods: 4 chains
(`vertebralArch` small) hanging from the horns to plates beside the pedestals, lowered (touching) when bit k of `gnd`.

*The arc* (`hollow_arc {pos}`, or `ch` falling from >= 0.6 by >= 0.5): a bolt of 5 segments (an `arc` ribbon as fx.js's,
with smooth wander) from the column top to the spire's tip, its strength ramped up over 8 frames (0.13 a frame) and down
over 1.2 s; the spire's glass core glows to 0.9 and down over 1.5 s; corona collapses; the globes dim; every occupant
gets a `jolt` kick. Never a flash: nothing jumps more than 0.2 a frame, the bolt's light is a ramp.

*States.* `slip`: the belt hangs slack (its strip drooped 0.3 m at the bottom), no scroll, no charge; `bleed`: the charge's
glows fall over 4 s with a soft fizz at the rods. *hx.* none (the arc is a kick). *Stand-in.* `{on: 'endure', off: 'watch',
mix: [['watch', .2], ['despair', .1]]}`. *Beacons.* the spire `[0, 4 + g.sp / 2, 0, 1.5, '#b8e8ff', charge]`, the globes.
*Sound.* the belt's rising hum (pitch with `bs`, loudness with `ch`), corona hiss, the arc's crack and roll (8.3).

#### 6.12 `lung` - Choir Lung (hero, the column's head)

*Silhouette.* In the Vital Column hang two huge sacs of veined grey membrane in a cage of black ribs, rising and falling;
a ribbed trachea climbs from them into the dark; from their foot six ribbed hoses run out to six deep thrones on the
landing, where six women recline, masks over their noses and mouths, breathing with it.

*Static `base`.* bone: the cage (`ribCage` axis y, h 7.8, w 4.8, d 4.0, n 9, open 0, r0 0.11 -> r1 0.05, a `vertebralArch`
spine at its back), the trachea's rings (inside the `ribTube` trachea from y -0.8 up to 0, r 0.45, cart); chitin: the
bronchial manifold at y -8.0 (a `lathe` hub with six ports), the six thrones (`S('deep')`, tall ribbed backs, at radius R
on the landing, facing the axis), the cuff rests; flesh: the vine-bed exhaust pipes (three `ribTube`s from the manifold down
to y `land + 0.3`, flesh, `PERI` with each exhalation); glow: seams on the thrones.

*Living.* Sacs: two `sac`s (r [1.1, 2.6, 1.0] at x +/-1.1, y -4.2, veins 10) drawn `memb` + `BREATHE` (B/F), scaled by the
breath: `b(phase)` = inhale 0..0.4 of the cycle (`smoothstep`), hold to 0.5, exhale to 1.0 (`1 - smoothstep`): group scale
`0.86 + 0.22 * b` (sideways), `0.94 + 0.08 * b` (height), and the membrane's `uAmp = 0.03` ripple travelling down
(`uK 3`). Period `per` (default 10 s; `ease`: x1.3; `still`: the sacs collapse to 0.82 and stop). The trachea's `PERI`
bulge rises on each inhale. Hoses: 6 flex tubes (cart, ribbed by the shader's `uRib`, r 0.05) from the manifold's ports to
each mask, sagging 0.4 m, swelling slightly (`r * (1 + 0.15 * b)`); masks: one InstancedMesh of `S.g.mask` (chitin) on the
occupants' faces as the berth places its mask (`B(k).point('head', [0, 1.5, -4.05])`, the head's quaternion), only when
bit k of `st.mask`; a mask that is lifted (`mask` bit off) hangs from its hose at the throne's arm. Pulse-cuffs: cuffs at
both wrists. Inner glow: a `glowSoft` core inside each sac, `uI = (0.2 + 0.4 * rh) * (0.8 + 0.2 * b)`.

*Rhythms.* The breath phase `ph(t)` integrates `1 / per` from the push's `ph`; `sig.breath = b` (the hub feeds the
conduits and the world's lamps: 3.9). A `stut` change (or `hollow_strike` fx): the sacs shudder (scale +/-0.03 at 3 Hz
for 0.6 s - geometry), the inner glows falter via `flickerAt` for 2 s, every occupant gets a `stutter` kick. `rh` low:
the cycle wanders (the period jitters +/-15 % per breath, seeded).

*hx.* `bp` = the breath phase mapped to her chest (`b`). *Stand-in.* `{on: 'calm', off: 'doze', mix: [['endure', .2],
['listen', .1]]}`. *Beacons.* `[0, -4.2, 0, 3.5, '#d8d0c8', breath]`. *Sound.* the Lung is a landmark (8.4): a deep slow
breath heard on every deck near the column, its inhale and exhale on the phase; the hoses' soft rasp near the thrones.
