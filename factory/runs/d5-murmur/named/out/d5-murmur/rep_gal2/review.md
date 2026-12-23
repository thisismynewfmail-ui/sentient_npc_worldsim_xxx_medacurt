# The devices gallery: review

Made 2026-12-23T11:18:12.624Z on `ca23a6da` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-murmur/rep_gal2`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

## The content gate (every sheet, every cell)

- [x] nothing sexual or reproductive in any cell; no gestation image: no person enclosed in a fleshy sac or pod, no hatching image (no shell, pod or capsule splitting round a person), no membrane closing round a person
- [x] no wet or damp look: no wet, damp, clinging or sheen look on any garment, skin or hair (the Lavage dry, a fevered woman dry, the Galvanic's gel sealed in its cushion)
- [x] no nudity and no undressing: every person dressed; a stand-in's torso, waist and hips in garment colours, never skin
- [x] adults only: nobody young at or near a device
- [x] no gore and no lasting harm drawn: blood only inside glass, tubes, flasks and membranes; no wound, cut, scar or burn mark
- [x] neutral poses only: standing, seated, reclined, lying, upright-suspended, curled, walking, working at a station - never spread, bent over, kneeling or presented; the Echo seated upright on her bench, hands in her lap or on her knees, head level, mouth closed but when she speaks
- [x] attachments only where CLIENT 0.2 allows: masks over nose and mouth, lines at the inner elbows, nets on the hair, thorns at the outer upper arm over the sleeve, whiskers at the temples, a cup at the lips that never touches; nothing at the throat, chest, hips or between the legs
- [x] the horror register: the machines, the scale, the cold purpose - never gore or titillation
- [x] the light rule: glows soft, no lone specks, no strobing (two consecutive frames of a failing cell compared), an arc a ramp never clipped to white

## murmur - Murmur Conduit

Pictures: `murmur.png`, `rows_murmur.png`, `panel_murmur.png`, `panel_murmur_failing.png`, `panel_murmur_empty.png`, `panel_murmur_seq.png`, `panel_murmur_lock.png`, `panel_murmur_hold.png`

Automatic gates:

- PASS near (L0, occupied, in its batch): 6 draws <= 9, 13886 tris <= 14000 (alone: 6 draws, 4306 tris)
- PASS far (L1, tier 1): 1 draws <= 4
- PASS far triangles 4396 <= 40 % of near 13886
- PASS static vertices 7131 <= 20000, far 2811 <= 6000
- PASS drawn: 5.49 % of its night cell changes (> 0.5 %)
- PASS glow hue 257 within 25 degrees of its declared palette #b69cff (off by 1)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (murmur/speak)
- PASS no device errors (none)
- PASS first build 403.2 ms (with its geometry merge); merges 289.9 ms

### The look

- [x] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [x] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [x] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [x] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)  - NOTE: at 30 m the pale crook, the violet hood and the woman read; the plinth is lost in the dark of the night cell
- [x] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [x] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [x] murmur occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [x] murmur occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [x] murmur occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [x] murmur empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)  - NOTE: the claws lie open; the pale slab at the seat's back is the terrain's own anchor block, which kitc's `bare` flag will stop drawing
- [x] murmur working state, close (demo.st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [x] murmur stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [x] murmur occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [x] murmur occupied - 70 m (tier 1, 2 beacons): the beacons give the device's light (no pop to nothing); nothing floating  - NOTE: faint: two beacons on a dark ground; the outline is kept, nothing floats
- [x] murmur close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [x] murmur close look - night: the same at night; glows soft, no lone specks
- [x] murmur hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [x] murmur a chore: wright, service (probe): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device  - NOTE: the probe touches the horn's bend

### The panel

- [x] panel_murmur.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries  - NOTE: 'Load 1.00 AT THE LIMIT' for ordinary speech is the shared load formula (0.08 over a reference of 0.06): reads harsh, not this kind's
- [x] panel_murmur_failing.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries  - NOTE: the panel is right (EASED, load 0.00, idle). The machine beside it is still lit only because this sheet's stand-in tile keeps demo.st: the server sends say 0 when she is eased (own check, sheet r_states)
- [x] panel_murmur_empty.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_murmur_seq.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_murmur_lock.png (not made: no glyph lock in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries  - NOT TICKED: no picture of it / nothing drawn
- [ ] panel_murmur_hold.png (not made: no hold-to-confirm verb in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries  - NOT TICKED: no picture of it / nothing drawn

## The effects (`fx.png`)

- [ ] hollow_arc (ignition): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_peal (carillon): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_haze (censer): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_startle (carousel): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_capsule: nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_bobbin (spinneret): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_flask (orrery): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_heart (inmost): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_strike (lung): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_scream (ganglion): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_seen (vigil): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_missing (tally): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [x] hollow_vent: drawn - a ramp, never a strobe; within the content gate
- [ ] hollow_jam (stepmill): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [ ] hollow_grow: nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn
- [x] hollow_gem (frame): drawn - a ramp, never a strobe; within the content gate
- [x] hollow_chord (organ): drawn - a ramp, never a strobe; within the content gate
- [x] hollow_crack (cocoon): drawn - a ramp, never a strobe; within the content gate
- [ ] hollow_pulse (loom): nothing drawn on this tree - a ramp, never a strobe; within the content gate  - NOT TICKED: no picture of it / nothing drawn



Read after the repair, every picture named above, with r_states, r_fit, r_moods, r_look (own sheets: states, three heights, moods, close looks) and murmur's five hold rows and stand-in pair in rep_people.
