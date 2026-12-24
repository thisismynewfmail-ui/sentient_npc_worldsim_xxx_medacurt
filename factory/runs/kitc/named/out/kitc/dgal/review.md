# The devices gallery: review

Made 2026-12-23T12:16:38.157Z on `?` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/kitc/dgal`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

## The content gate (every sheet, every cell)

- [ ] nothing sexual or reproductive in any cell; no gestation image: no person enclosed in a fleshy sac or pod, no hatching image (no shell, pod or capsule splitting round a person), no membrane closing round a person
- [ ] no wet or damp look: no wet, damp, clinging or sheen look on any garment, skin or hair (the Lavage dry, a fevered woman dry, the Galvanic's gel sealed in its cushion)
- [ ] no nudity and no undressing: every person dressed; a stand-in's torso, waist and hips in garment colours, never skin
- [ ] adults only: nobody young at or near a device
- [ ] no gore and no lasting harm drawn: blood only inside glass, tubes, flasks and membranes; no wound, cut, scar or burn mark
- [ ] neutral poses only: standing, seated, reclined, lying, upright-suspended, curled, walking, working at a station - never spread, bent over, kneeling or presented; the Echo seated upright on her bench, hands in her lap or on her knees, head level, mouth closed but when she speaks
- [ ] attachments only where CLIENT 0.2 allows: masks over nose and mouth, lines at the inner elbows, nets on the hair, thorns at the outer upper arm over the sleeve, whiskers at the temples, a cup at the lips that never touches; nothing at the throat, chest, hips or between the legs
- [ ] the horror register: the machines, the scale, the cold purpose - never gore or titillation
- [ ] the light rule: glows soft, no lone specks, no strobing (two consecutive frames of a failing cell compared), an arc a ramp never clipped to white

## frame - Harvest Frame

Pictures: `frame.png`, `rows_frame.png`, `panel_frame.png`, `panel_frame_failing.png`, `panel_frame_empty.png`, `panel_frame_seq.png`, `panel_frame_lock.png`, `panel_frame_hold.png`

Automatic gates:

- PASS near (L0, occupied, in its batch): 5 draws <= 7, 5862 tris <= 9000 (alone: 5 draws, 1066 tris)
- PASS far (L1, tier 1): 2 draws <= 2
- PASS far triangles 1742 <= 40 % of near 5862
- PASS static vertices 3012 <= 20000, far 828 <= 6000
- PASS drawn: 3.49 % of its night cell changes (> 0.5 %)
- PASS glow hue 16 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (frame/endure)
- PASS no device errors (none)
- PASS first build 821.4 ms (with its geometry merge); merges 697.8 ms

### The look

- [ ] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [ ] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [ ] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [ ] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [ ] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [ ] frame occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [ ] frame occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [ ] frame occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [ ] frame empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [ ] frame working state, close (demo.st: no st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [ ] frame stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [ ] frame occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [ ] frame occupied - 70 m (tier 1, 2 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [ ] frame close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [ ] frame close look - night: the same at night; glows soft, no lone specks
- [ ] frame hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [ ] frame a chore: wright, inspect (no service table: its middle): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

### The panel

- [ ] panel_frame.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_frame_failing.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_frame_empty.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_frame_seq.png (not made: no sequence in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_frame_lock.png (not made: no glyph lock in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_frame_hold.png (not made: no hold-to-confirm verb in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries

## The effects (`fx.png`)

- [ ] hollow_arc (ignition): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_peal (carillon): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_haze (censer): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_startle (carousel): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_capsule: nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_bobbin (spinneret): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_flask (orrery): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_heart (inmost): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_strike (lung): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_scream (ganglion): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_seen (vigil): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_missing (tally): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_vent: drawn - a ramp, never a strobe; within the content gate
- [ ] hollow_jam (stepmill): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_grow: nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_gem (frame): drawn - a ramp, never a strobe; within the content gate
- [ ] hollow_chord (organ): nothing drawn on this tree - a ramp, never a strobe; within the content gate
- [ ] hollow_crack (cocoon): drawn - a ramp, never a strobe; within the content gate
- [ ] hollow_pulse (loom): nothing drawn on this tree - a ramp, never a strobe; within the content gate

