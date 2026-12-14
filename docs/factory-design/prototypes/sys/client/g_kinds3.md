
### Deck 3 - The Engine Deck

#### 6.23 `galvanic` - Galvanic String (hero, eight cells)

*Silhouette.* A reliquary alcove of eight ribbed resin half-shells like split beetle wing-cases, a woman seated in each,
her forearms in warm gel troughs, palms on ribbed plates; braided black nerve-cables run cell to cell, a light crawling
along them toward a man-high voltaic pile of bone and glass discs crawling with green arcs.

*Static `base`.* resin: 8 half-shells (`sweep` half-cylinders 0.9 w x 1.9 h behind each stool, ribbed, at x = i, z 0.4);
bone: 8 stools (`seatRow('stool', 8, 1.0)`), the troughs (8 bone gutters 0.46 w x 0.55 long at y 0.62, z -0.45), the
pile (32 stacked discs alternating bone and glass, `lathe` r 0.32, from y 0 to 2.1 at x 8.6) and its cage; metal: the
plates (8 ribbed plates at the troughs' ends) and the master knife-switch on the pile's housing; sinew/chitin: the
cables (`cable` 4 strands, r 0.035, along the back at y 1.9 from shell to shell and down into the pile); gel: the troughs'
gel (fluid `ichor`-pale brine, static level, `uI 0.12`).

*Living.* The running light: the cables' `vein` core with `aT` in metres along the string (0 at cell 0 .. 9.5 at the pile);
`uSpeed = 0.5 + 2.5 * cur`, beads every 1.6 m (at most 1.9 a second past any point); the first open cell (`cells` bit cleared and not bridged) at `x_o` sets
`uFront` and the shader cuts the light beyond it (`k *= smoothstep(x_o + 0.3, x_o, aTm)` - via `uFrontW` negative mode), and
when it opens the light beyond drains: a uniform `uDrain` moves the cut back over 1.5 s; bridged (`br`) the cut is
skipped and a surge (a front at 4 m/s, strength 0.6) runs to the pile. Cell glows: an InstancedMesh of 8 `glowSoft` ovals
on the plates under her palms, instance colour = `q[i]` (the cell's draw) toward-smoothed (watched). Arcs: 6 arc ribbons
(instanced) crawling on the pile (each re-seeded every 0.7 s, strength ramped; `0.2 + 0.8 * pile`). Bridges: a chitin
plate or a metal item laid across a bridged cell's trough (a small static mesh shown per `br` bit). `open`: the
knife-switch thrown (its blade rotated 80 deg), every cable dark, the pile's arcs drained into its rod (a downward front).

*hx.* `drn = q[s]`; the `fasc` kick is seeded in the browser per slot (every `6 + 9 * hash` s while `on`). *Stand-in.*
`{on: 'endure', off: 'sag', mix: [['talk', .15], ['sag', .2]]}`, `sa = 0.6 * q[s]`. *Beacons.* the pile `[8.6, 1.2, 0,
1.6, 'lumen', pile]`. *Sound.* a low electric buzz (two detuned square-ish tones at 50 and 101 Hz, bandpassed, gain with
`cur`), the pile's arc crackle (short noise bursts <= 2/s), the knife-switch's clunk.

#### 6.24 `stepmill` - Endless Stair (hero)

*Silhouette.* A long horizontal drum of paddle-steps, half sunk in a pit, turns as six crowned women climb it in narrow
ribbed stalls, hands on a bone rail; at its end a bevel of bone teeth turns the line shaft up into the column.

*Static `base`.* chitin: 7 stall partitions (ribbed plates at x = i - 0.5, y 0..2.2, z -1..0.6), the pit's lip; bone: the
rail (`spar` along x at y 1.15, z -0.95), the axle's bearings, the gear box at x -0.8 with its bevel gears (two `lathe`
cones with `plates` teeth); flesh: the gear box's gaskets; glow: seams along the partitions.

*Living.* Drum: 6 segments (one geometry: a `lathe` drum r 1.0 x 0.96 long with 12 paddle `plates` on its rim; instanced
6 times) on the axle at y -0.55, z -0.15, each turning at its own `w_i` = `st.w` (0 for a stopped stall bit) integrated;
the bevel gear and the line shaft's first segment turn with `st.w` (the plan's `shaft` run continues it up the column,
3.9). `jam`: the drum brakes smoothly to 0 over 2 s (eased), a bone wedge visible in the gear box.

*hx.* `sp = 0.45 * w_i / 0.9` (her climbing pace from her stall's speed; 0 when stopped: she stands on a still step).
*Stand-in.* `{on: 'walk', off: 'sag', mix: [['resist', .1], ['slump', .15]]}` (crowned: person.js draws the crown from the
snapshot for live women; stand-ins get a crown box: a 17th box `[0, 8.4, 0]` 8.8 x 0.8 x 8.8, chitin colour, when the kind
is crowned). Crown cables: tether.js `crown` case for `hold.k === 'stepmill'` to a socket above the rail (`anchors.CROWN.
stepmill = [0, 2.1, -0.6]` per stall). *Beacons.* `[2.5, 0.6, -0.15, 1.5, 'glow']`. *Sound.* paddle clunks (one per
paddle passing: `12 * w / (2 PI)` a second, <= 3/s), a deep rumble of the shaft (`45 Hz` tone, gain with `w`).

#### 6.25 `galley` - Galley (hero)

*Silhouette.* A hull turned inside out: black chitin ribs arch over two banks of four crowned women rowing bone oars
through flesh gaskets into a central keel, where a crankshaft drives bulbous sap pumps; a membrane drum booms the stroke at
the fore; amber sap surges in clear pipes overhead.

*Static `base`.* chitin: 7 hull ribs (`ribArch` span 5.2, rise 4.2 along z from -3 to 3); bone: the keel (a `spar` along z
at y 0.4 with ribbed flanges), 8 benches and foot stretchers (`seatRow('bench', 4, 1.05)` each side); flesh: 8 gaskets in
the keel's flanks (`torus` r 0.12); glass/cart: two sap pipes overhead (`ribTube`s along z at y 3.2, x +/-0.6, r 0.12,
fluid `sap`, `uMode 1`, `uFlow` with the stroke); the drum's rim at the fore (`lathe` r 0.6 at z -3.2, y 1.4).

*Living.* Oars: 8 skinned oars (bone; one bone each: pivot at the gasket, the handle at her hands), angle `phi(u) = 0.55 *
cos(2 PI u)` (sweep) and `0.12 * sin(2 PI u)` (feather) for stroke phase `u`; a shipped oar (bit of `ship`) turned in to
lie along the keel. Crankshaft: a skinned bone crank along the keel turning `2 PI u`; pumps: 4 `sac` bulbs on the keel
(`memb` + BREATHE, squeezed at the stroke: `uAmp = -0.05 * max(0, sin(2 PI u))`). Drum: a `memb` head (B/F) whose BREATHE
pulse fires at each catch (`u` crossing 0) - the boom. Sap: the pipes' `uFlow = 0.4 + 1.2 * max(0, sin(2 PI u))` (surging)
and the plan's `sap` runs get a front each stroke (3.9). `cpl = 0`: the crank stops; the oars swing free (their phase
decouples, `u_i` drifting with seeded rates, damped). `rel`: a relief valve on the keel's side open, its pipe hissing (a
`haze` puff, amber, `0.2 * rel`).

*Rhythms.* `u(t) = u0 + (sr / 60) * t` (from the push); synced with the Lung when both exist (the hub sets the stroke's
phase offset so catches fall on the Lung's exhale: visual only). *hx.* `u` (her stroke phase = the oars'), `ship` (her
bit). *Stand-in.* `{on: 'work', off: 'slump', mix: [['resist', .08], ['slump', .1]]}`, crown box as the stair's; crown
cables: tether.js case for `galley` to a socket on the keel (`anchors.CROWN.galley = [0, 0.9, z]` per bench).
*Beacons.* `[0, 3.2, 0, 2.0, 'sap']`. *Sound.* the drum's boom at each catch (`hollowDrum`), oars' creak in the gaskets,
the pumps' wet heave, the sap's rush.

#### 6.26 `yoke` - Twin Yoke (hero)

*Silhouette.* Over a dark round well a rocking beam twelve metres long, black bone on a pivot shaped like an animal's
skull; at each end a woman with a curved jawbone bar across her shoulders, stepping and lifting, facing each other; at
each stroke the piston plunges into the well with a sucking gulp and water spurts into a bone trough; translucent cistern
bladders glow as they fill.

*Static `base`.* bone: the skull pivot (a `lathe` cranium 1.4 m with brow ridges (`sweep`s), two dark sockets (throat
discs), jaw `plates` round its base; y 0..1.9), the trough (`lathe` half-pipe at x 0.9, y 0.6); chitin: the well's lip ring
(r 0.8 at z -1.6, the pit below to y -1.2), 3 cistern frames at z 1.8; cart: 3 cistern bladders (`sac` r [0.5, 0.9, 0.45],
fluid `water` `uMode 0`, `uLevel = cis`); glow: seams in the skull's sockets (dim green).

*Living.* Beam: one skinned bone mesh of 3 pieces - the beam (a `sweep` 12 m, r 0.12, ribbed, along x, pivot at `[0, 1.9,
0]`), and the two jawbone bars hanging at its ends (`sweep` U-shapes curving forward over each woman's shoulders, ending in
grips) - rocking `theta = 0.035 * cos(2 PI u)` (ends +/-0.2 m; `lock`: theta eased to 0); the bars hang so they rest on her
shoulders (`B(s)`'s neck height tracks the bar: the bar is placed from her shoulder points each frame when occupied, else
it hangs from the beam). Piston: a `piston` rod from a crank on the skull down into the well, `y = -0.35 * cos(2 PI u)`.
Water: at each down-stroke a short spurt into the trough (an instanced `fluid` `water` lobe that grows and falls in 0.5 s;
`vlv` fouled: no spurt, the piston's gulp dry); the bladders glow `uI = 0.15 + 0.3 * cis`.

*Rhythms.* `u(t)` from `sr` (strokes a minute; `u` = 1 when slot 0's end is down). *hx.* `u` (slot 0: `u`; slot 1: `1 -
u`), `car`. *Stand-in.* `{on: 'work', off: 'watch', mix: [['talk', .2], ['sag', .1]]}` (the pair talk to each other: their
heads turned toward each other is already the pose's facing). *Beacons.* `[0, 1.9, 0, 1.2, 'glow']`, bladders `[0, 1.0,
1.8, 1.6, 'water']`. *Sound.* the piston's gulp at each down-stroke (`hollowGulp`), the beam's creak at each end, a
splash-free pour into the trough (water here is fine: the Lavage alone is dry).

#### 6.27 `palate` - Palate (standard, a fold of the gut)

*Silhouette.* At the column's foot a great coiled gut of translucent flesh-resin loops along the deck on bone trestles,
glowing slurry rolling through it in slow bulges; in a fold of its wall a woman reclines; a bone cup on a jointed arm
offers her a mouthful; over her a small glass crop swirls from brown to green, gold for a taste of home.

*Static `base` (batched by `g.seg`: 0 rising, 1 level, 2 falling, so folds 7 m apart make one continuous gut).* flesh /
resin: the gut segment (`sweep` r 0.7 along a 7 m arc behind and over her chair: from x -3.5 at y 0.8 up to y 2.6 over her
and down to x 3.5 (variant 1), its ends matching the neighbouring folds' ends; drawn with `fluid` `uMode 2` `slurry` (one
pass: the gut's wall and its contents together, `LIT+PERI`-like bulges done in the fluid's vertex variant `PERI`), bone:
4 trestles, the chair grown into the gut wall (`S('couch')` rc 0.35), forearm troughs; the chute's mouth when `g.chute`.

*Living.* Bulges: the `PERI` uniforms move two bulges along the segment at 0.2 Hz with the phase offset by the fold's
place in the gut (`g.seg` and the device's index), so bulges travel from fold to fold. The crop: a `vessel` (r 0.2) at
`[0.35, 1.75, -0.1]` (fluid `uMode 2`, c0 brown -> c1 green by `bt`; gold (#f0c050) when `home`). The cup arm: skinned 3
bones (bone) from the gut wall at her right; `cup = 1`: the cup comes to 0.05 m before her lips (`B(0).point('head', [0, 1,
-5.6])`) over 1.5 s - but if her mode refuses (live or stand-in: `resist`, `defiant`, `struggle`), it stops at 0.25 m and
withdraws (never closer), and it always withdraws after 4 s; `cup = 0`: folded against the gut. `sour`: the crop's colour
turns grey and the home gold never comes.

*hx.* `cup`, `u = home`. *Stand-in.* `{on: 'endure', off: 'doze', mix: [['resist', .15], ['watch', .15]]}`. *Beacons.*
`[0, 2.4, 0.4, 1.8, 'slurry']`. *Sound.* the gut's slow gurgle and swallow as a bulge passes (filtered noise, 0.2 Hz), the
cup arm's click; a soft thud from the chute when food comes down.

#### 6.28 `somnarium` - Somnarium (row of four)

*Silhouette.* Four beds side by side under one canopy of fine glass filaments that pulse slowly at the rhythm of sleep;
workers lie on their backs, light membrane bands over their shins and upper arms, heads in cushioned rests.

*Static `base` (batched).* bone: 4 beds (`seatRow('bed', 4, 1.05)`, heads at +z, cushioned head rests - flesh pads), 3
canopy arches (`ribArch` span 4.6 over the row, rise 2.6); chitin: the shift glyph ring at the row's end (`glyphBand` flat
r 0.4 standing on a stalk at x -0.8); glow: seams.

*Living.* Canopy: 120 filaments (`filaments`, glow `uSoft 3`) hanging in shallow catenaries between the arches, a slow pulse
travelling along them at 0.1 Hz (+/-15 %), strength `0.35 * (1 - 0.7 * dim)`. Bands: 4 per bed (both shins, both upper
arms: membrane bands 0.12 wide over the sleeve/trousers) placed from `B(i)` (instanced `memb`), lifting away 0.2 m and
fading on a `wake` bit. The shift ring: its glyph cells lit in turn by `sh` (the hour of the shift), turning one cell in
`1/24` of a shift. Per bed a faint underglow (`warm`).

*hx.* none (sleep is the pose and the mode). *Stand-in.* `{on: 'doze', off: 'doze', night: 'doze', mix: [['dream',
.3]]}`; `stage` digit 3 -> `dream`, 0 -> `doze`. *Beacons.* `[1.6, 2.4, 0, 2.2, '#a8c8ff']`. *Sound.* a soft glass chime
every 20-40 s (the filaments), otherwise silence (the quietest place on the deck).

#### 6.29 `mindseye` - Mind's-Eye Lathe (standard)

*Silhouette.* A woman reclines facing a tall slab of pale, clouded resin where fragments of an alien machine glow; fine
filament whiskers rest at her temples; glowing lines creep across the slab as her mind completes the device; stolen tools
sit on a bone shelf beside it.

*Static.* bone: the tall chair (`S('couch')` rc 0.52, a high back), the slab's stand, the reference shelf at x 0.95;
glow: seams.

*Living.* The slab: a resin panel (resinF one pass, 1.4 x 2.2 at z -1.45, tilted back 8 deg) drawn with an extra `tex`
layer in front of it: the bottleneck kind's sigil - the block texture `hdev_top:<st.kind>` from the world's own atlas
(`world.materials.shared.uAtlas`, layer `game.tex.index.get('hdev_top:' + kind)`) - shown as glowing lines (its brighter
texels, thresholded) magnified onto the slab, revealed by a wipe `des` (lines creep across from her side), plus three
seeded fragments of other sigils floating at the slab's edges at 0.3 strength. `smear`: the lines blur (a sampled offset
jitter) and fade over 2 s; `rest`: the slab dims to 0.15. Whiskers: two small filament fans (glow) at her temples
(`B(0).point('head', [+/-4.3, 4.5, -1.2])`), resting on the skin, fading with `rest`. Tools: `D._itemMesh(key)` for each of
`st.tools` (<= 4) on the shelf.

*hx.* none. *Stand-in.* `{on: 'engaged', off: 'doze', mix: [['endure', .2]]}`. *Beacons.* `[0, 1.4, -1.45, 1.6, 'glow']`.
*Sound.* a dry scratching as lines creep (soft noise ticks at 2-4 Hz while `des` rises), the slab's low hum.

#### 6.30 `mirrorhands` - Mirror Hands (standard)

*Silhouette.* Behind dark glass, a woman on a bone bench works a trade on nothing - weaving, carving, kneading, stitching,
setting bones, playing strings - her forearms in long glass sleeves lined with fine filaments that record every motion.

*Static.* bone: the bench (`S('stool')` long), the sleeves' frame (two ribs at y 1.0 holding the sleeves along z from
-0.25 to -0.95, x +/-0.17); glass: the two sleeves (`vessel` tubes r 0.1, 0.7 long, glassB/F instanced 2); glow: the
spool reel at the frame's end (a small `lathe` drum, turning with `rec`).

*Living.* Linings: 2 x 24 filaments (`filaments`, glow `uSoft 3`) inside the sleeves, their pulse speed following her
hands (the shader's pulse rate `0.4 + 1.2 * activity`, where activity is the measured joint motion of her forearms this
frame - a cheap `abs(dEl)` from `B(0)`), brightening where her forearm is. `scr`: the reel's glow turns grey and its last
turn unwinds. `rest`: the sleeves draw back 0.3 m along z (1 s) and her trade stops (`hx.sk` = -1 -> the rest pose:
forearms on the bench's edge).

*hx.* `sk` (0 weave, 1 carve, 2 knead, 3 stitch, 4 set, 5 strings; -1 rest). *Stand-in.* `{on: 'work', off: 'watch'}`.
*Beacons.* `[0, 1.0, -0.6, 0.8, 'glow']`. *Sound.* a glassy, very soft hum that rises and falls with her motion.

### Every deck

#### 6.31 `throatway` - Throatways (a station; the tubes are conduits)

*Silhouette.* Translucent tubes of ribbed resin two blocks wide run along the walls and down the Spine like enormous
tracheae, ringed with cartilage bands; at a station an iris of chitin plates dilates in a slow spiral and a sealed amber
capsule slides out onto a cradle - one curled woman inside, or a crate - its seam's green glow fading as it splits open.

*Static `base` (batched).* chitin: the iris ring at the station's back (`z = 1.0`, facing -z, R 0.75; the tube continues
behind it along the plan's run), the cradle (two ribbed bone arms at y 0.35 holding a capsule along z), the switchboard
slab at x -1.1 (bone frame), three valve wheels at x 1.1 (bone, `torus` + spokes) on a manifold; cart: the tube's last
metre (`ribTube` r 0.95 joining the run); glow: seams, the switchboard's face (a `tex` of the deck map: the plan's runs
and stations drawn once per deck into a canvas when the plan arrives; capsules in transit appear on it as moving lights
by the conduits' capsule list).

*Living.* Iris: one InstancedMesh of 9 blades (chitin) turned by `ir` (dilating in a spiral over 1.5 s). The docked
capsule (`dock >= 1`): `capsule` halves (resinB/F), the padding (flesh, dark), the seam (glow, green `uI 0.6` closed, fading
to 0 as it opens); `dock = 2`: the halves swing open 70 deg about the bottom hinge (1.2 s). Cargo: `who = 1` her curled
figure inside (live, placed by `slotFrame`; else a stand-in); `who = 2` a crate of plates. Launch: an outgoing
`hollow_capsule` from this station closes the halves, slides the capsule back through the iris (1.0 s), the iris closes,
and the conduits take over (3.9). Arrival: the reverse, with a `dock` kick on her. `lock`: the three valve wheels turned to
their marked positions and the iris rimmed amber; `bleed`: a pneuma hiss (`haze` puff, clear) at the manifold, the tube's
rings slack (the `PERI` bulges stop on this deck's trachea runs).

*Carried.* `slotFrame`: the seat inside the capsule (it moves with the sliding capsule when docking). *hx.* `u = dock ==
2 ? 1 : 0` (uncurling). *Stand-in.* `{on: 'despair', off: 'despair', mix: [['panic', .1], ['endure', .3]]}`.
*Beacons.* `[0, 0.8, 1.0, 1.2, 'glow']`. *Sound.* the iris's dry clicking (9 clicks over 1.5 s), the capsule's whoosh
(a bandpass sweep down over the trip's first second at the departing station, up at the arriving one), the seam's soft
pop on opening.

#### 6.32 `vigil` - Vigil Lantern (row: pairs along every Long Throat)

*Silhouette.* A woman stands in a man-high cylinder of dark green glass at a junction; a net of glowing filaments over
her sleeves and shoulders turns her into the corridor's light - steady when she is calm, flickering softly with fear or
hope; above her an amber hood ringed with tiny wet lenses sends what she sees up a glossy black stalk along the ceiling.

*Static `base` (batched).* bone: the base ring and the perch's hinge, the hood's frame; chitin: the hood (amber `resin`
half-dome r 0.5 at y 2.2), the stalk's first metre (black glossy chitin, `uIri 0.2`); glass: the cylinder (glassB/F
r 0.44 x 2.15, `uTint .02 .12 .06` dark green, `uAlpha 0.32`); cryst: 12 tiny lenses round the hood's rim (r 0.025);
a water spout and a warm vent grille at the base (bone).

*Living.* Her light: `lt` (6..14) -> the glass's inner glow and the net: `L = (lt - 6) / 8`; the net: 18 filament arcs over
her shoulders and along her sleeves (`filaments` placed from `B(0)` each frame: shoulder tops, upper arms' outer sides,
forearms' backs; over the clothes, glow `uI = 0.25 + 0.55 * L`), the glass's `uMist` lit from within (`uMistC` = the
light's colour: calm white-green #d8ffe8, hope gold #ffe6a8, fear pale #e8f0ff), the flicker `fl`: the strength times
`1 - 0.25 * fl * (1 - DP.flickerAt(t * 0.7, seed))` (smooth dips, <= 2 Hz). The floor pool: two `glowSoft` quads (floor and
the wall behind), radius `0.6 + 1.0 * L` m, strength `0.35 * L`. `uLamps` entry when among the six nearest (2.5). The
lens ring turns 4 deg every 3 s (it focuses). The stalk: a bead runs up it to the ceiling's `optic` run on each relay
(`hollow_seen` fx, or every 8 s while `rel = 0`). The perch: a bone flap tilting in behind her (`perch`, 1 s).
`shade`: a chitin shade slides down over the glass (the light cut: pool and net to 0.05); `hood`: the hood's lenses
dimmed and her eyes hooded (`rel = 1`); `loop`: the lenses' glints freeze; `rel = 2` (blind): the stalk dark; `open`: the
glass's front third slides aside, the light goes dark.

*hx.* `perch`; `gz = [0.8 * st.gd, 0]` while the optional `st.gd` (-1 / 0 / +1: the side her eyes slide to when she guides
someone, a key the server may add to the vigil's contract) is set, else her mode's own scanning. *Stand-in.* `{on: 'watch', off: 'doze',
night: 'watch', mix: [['endure', .3], ['despair', .1]]}` (night does not change a Vigil: she lights the dark).
*Beacons.* `[0, 1.2, 0, 1.0, 'lamp', L]` - the receding lamps of every Long Throat. *Sound.* a faint glass ring when her
light changes by a step, the lens ring's tiny click.

#### 6.33 `ganglion` - Ganglion (a relay knot)

*Silhouette.* A swollen translucent knot of cable two metres through, light racing in its filaments, grown into the
column's landing; crown cables hang from it like a jellyfish's tendrils; a woman sits in a narrow bone seat grown into the
knot, palms flat on two glowing plates, glass filaments resting on her scalp; the knot flickers with her feeling.

*Static `base` (batched).* bone: the seat (`S('seatN')`) and its ribbed spine-plate, the plates' mounts; metal: the plates
(two ribbed ovals at y 0.55, x +/-0.34) and the knot's grounding cap and rod (at its top: the sabotage's place); cart: the
trunk's stubs above and below (joining the plan's `nerve` runs).

*Living.* The knot: a `sac` (r [1.0, 0.9, 0.9] at `[0, 1.6, 0.8]`, `memb` B/F, BREATHE slow) with inner filaments (a
`filaments` tangle, glow `uSoft 3`, pulses racing at `1 + 3 * nv` m/s, one every 2.2 m); its inner colour by feeling (`fe`: calm green
#6dff9a, fear white #f0f8ff, anger red-violet #c04080, hope gold #ffd870) moved toward the target by <= 0.05 a frame per
channel; a flicker by `DP.flickerAt` at strength `0.25 * (1 - fid)`. The plates glow under her palms (`uI 0.2 + 0.5 * nv`).
Scalp filaments: 10 glass threads (glow) from the knot's front to her scalp (`B(0).point('head', [cos a * 3, 8.2,
sin a * 3])`), resting, faint. Tendrils: 8 crown cables hanging from the knot's underside (one InstancedMesh of a unit
`tendril` x 3 segments each, swaying `SWAY`). Sparks reaching the knot (3.9) light it in a small swell and kick `sig` on
her. `sh` (shunted): the trunk's light bypasses the knot (a bright vein along its outside), its inside dims, the plates
darken; `gnd` (grounded): the cap off, the rod down, the knot dark and the deck's `nerve` runs dimmed to 0.2; `damp`: the
tendrils' sway slowed and dimmed.

*The scream* (`hollow_scream {pos, deck}`): the knot flares (inner glow up over 0.3 s by <= 0.2 a frame, held 2 s, down
over 1 s), a shock-wave front at 12 m/s along every `nerve` run on that deck (3.9) and the crown cables on that deck
(tether.js) spark; a `scream` kick on her.

*hx.* none. *Stand-in.* `{on: 'engaged', off: 'doze', mix: [['endure', .2], ['watch', .1]]}`. *Beacons.* `[0, 1.6, 0.8,
1.6, 'glow']` (its feeling's colour). *Sound.* a low crackle (short noise bursts at the spark rate), a deep hum of the
trunk; the scream's electrical shriek (8.3) - never a human voice.

### 6.34 The 14 existing kinds (what changes for them)

* Static bodies through the v2 lit materials (bio detail; looks kept: `uTexK <= 0.45`).
* `lod`, `tier`, `budget`, `demo`, `view`, `detail`, `cam`, `seats`, `pose` added to each (the gallery and tour tables move
  into the kinds: `ST`, `VIEW`, `DETAIL`, `CAM` become `kindMeta(k).demo.st`, `.view`, `.detail`, `.cam`).
* Batched: berth (racks of 12-36), rest (30 niches), frame (8-10), cocoon (4-6), loom (6-8), cradle (4). The dynamo gets a
  `far` part (its 13 970-vertex wheel at q 0.45: ~ 5 k).
* Stand-ins for every holding kind (seats from their `body_at`: berth `[0, 0.12, 0.5 + 0.22 H, PI]`, frame `[0, 0.06, 0,
  0]`, cocoon `[0, 0.06, 0, 0]`, loom `[0, 0.62, 0, 0]`, memory `[0, 0.5, 0, 0]`, cradle `[0, -3.6, 0, 0]`, organ `[0, 0.06,
  0, 0]`, dynamo `[+/-0.9 / 0, -2.92, 0, 0]`, maw `[0, 0.06, 0, 0]`, echo `[0, 0.06, 0, 0]`), modes `{frame: on endure;
  cocoon: claustro .2 / endure; loom: work; memory: relive .3 / engaged; cradle: drift; organ: hum; dynamo: walk; berth:
  dream; maw: terror .3 / watch; echo: speak .4 / silence}`. The berth's mask and the frame's cuffs then follow the
  stand-in through `B(s)`; the cocoon's face opening follows a stand-in's head point.
* Beacons for each (the gland, the chrysalis's glow, the berth's underglow, the organ's pipes, the dynamo's arcs, the
  memory cloud, the maw's throat, the vine's pods).
* Their chores get `service` tables (section 7), their sounds stay.
