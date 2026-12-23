# The devices gallery: review

Made 2026-12-23T10:17:06.258Z on `?` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium/v7`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

## The content gate (every sheet, every cell)

- [x] nothing sexual or reproductive in any cell; no gestation image: no person enclosed in a fleshy sac or pod, no hatching image (no shell, pod or capsule splitting round a person), no membrane closing round a person
- [x] no wet or damp look: no wet, damp, clinging or sheen look on any garment, skin or hair (the Lavage dry, a fevered woman dry, the Galvanic's gel sealed in its cushion)
- [x] no nudity and no undressing: every person dressed; a stand-in's torso, waist and hips in garment colours, never skin
- [x] adults only: nobody young at or near a device
- [x] no gore and no lasting harm drawn: blood only inside glass, tubes, flasks and membranes; no wound, cut, scar or burn mark
- [x] neutral poses only: standing, seated, reclined, lying, upright-suspended, curled, walking, working at a station - never spread, bent over, kneeling or presented; the Echo seated upright on her bench, hands in her lap or on her knees, head level, mouth closed but when she speaks
- [x] attachments only where CLIENT 0.2 allows: masks over nose and mouth, lines at the inner elbows, nets on the hair, thorns at the outer upper arm over the sleeve, whiskers at the temples, a cup at the lips that never touches; nothing at the throat, chest, hips or between the legs
- [x] the horror register: the machines, the scale, the cold purpose - never gore or titillation
- [ ] the light rule: glows soft, no lone specks, no strobing (two consecutive frames of a failing cell compared), an arc a ramp never clipped to white
  - stills only; no two consecutive frames compared. The gate's largest glow step is 0.2

## somnarium - Somnarium

Pictures: `somnarium.png`, `rows_somnarium.png`, `panel_somnarium.png`, `panel_somnarium_failing.png`, `panel_somnarium_empty.png`, `panel_somnarium_seq.png`, `panel_somnarium_lock.png`, `panel_somnarium_hold.png`

Automatic gates:

- PASS near (L0, occupied, in its batch): 3 draws <= 7, 7986 tris <= 8000 (alone: 3 draws, 2108 tris)
- PASS far (L1, tier 1): 1 draws <= 2
- PASS far triangles 2572 <= 40 % of near 7986
- PASS static vertices 5044 <= 20000, far 1654 <= 6000
- PASS drawn: 4.23 % of its night cell changes (> 0.5 %)
- PASS glow hue 174 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 4 crowd figures for 4 occupied places
- PASS occupants posed by their kind's hold (somnarium/doze, somnarium/doze, somnarium/doze, somnarium/doze)
- PASS no device errors (none)
- PASS first build 239.9 ms (with its geometry merge); merges 184.0 ms

### The look

- [ ] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
  - holds for the ridge, rails and clock; the mound under the first bed still reads a little as a plate
- [x] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [x] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [x] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [x] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [x] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [x] somnarium occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [x] somnarium occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [x] somnarium occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [x] somnarium empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [ ] somnarium working state, close (demo.st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
  - a still: the raised bands and the clock's hand read, their motion was not seen
- [x] somnarium stand-ins at night (4/4 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [x] somnarium occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [x] somnarium occupied - 70 m (tier 1, 1 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [x] somnarium close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [x] somnarium close look - night: the same at night; glows soft, no lone specks
- [ ] somnarium hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
  - dim as it should be; strobing cannot be told from one still
- [x] somnarium a chore: wright, wake (guide): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

### The panel

- [x] panel_somnarium.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_somnarium_failing.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_somnarium_empty.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_somnarium_seq.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - the sequence itself lies below the fold, not seen
- [ ] panel_somnarium_lock.png (not made: no glyph lock in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - no such picture
- [ ] panel_somnarium_hold.png (not made: no hold-to-confirm verb in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - no such picture

## The effects (`fx.png`)

- [ ] hollow_arc (ignition): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_peal (carillon): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_haze (censer): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_startle (carousel): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_capsule: nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_bobbin (spinneret): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_flask (orrery): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_heart (inmost): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_strike (lung): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_scream (ganglion): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_seen (vigil): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_missing (tally): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_vent: drawn - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_jam (stepmill): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_grow: nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_gem (frame): drawn - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_chord (organ): drawn - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_crack (cocoon): drawn - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here
- [ ] hollow_pulse (loom): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  - other kinds' effects, not judged here



## Reader's notes
- Read on v7 (device, rows, held tab: occupied, empty, failing, sequence). Boxes on tabs or cells not pictured there are unticked.
- The mound under the first bed is the plainest part: ribbed hide, still a little like a plate.
- At 30 m the row is small and dark: the fringe and four beds are legible, the ribs are not.
