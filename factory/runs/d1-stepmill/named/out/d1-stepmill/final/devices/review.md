# The devices gallery: review

Made 2026-12-23T11:32:23.977Z on `da838690` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-stepmill/final/devices`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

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

## stepmill - Endless Stair

Pictures: `stepmill.png`, `panel_stepmill.png`, `panel_stepmill_failing.png`, `panel_stepmill_empty.png`, `panel_stepmill_seq.png`, `panel_stepmill_lock.png`, `panel_stepmill_hold.png`

Automatic gates:

- PASS near (L0, occupied): 11 draws <= 12, 29754 tris <= 30000 (alone: 11 draws, 29754 tris)
- PASS far (L1, tier 2): 0 draws <= 4
- PASS far triangles 0 <= 40 % of near 29754
- PASS static vertices 14386 <= 32000, far 1030 <= 6000
- PASS drawn: 5.50 % of its night cell changes (> 0.5 %)
- PASS glow hue 116 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 6 crowd figures for 6 occupied places
- PASS occupants posed by their kind's hold (stepmill/walk, stepmill/walk, stepmill/walk, stepmill/walk, stepmill/walk, stepmill/walk)
- PASS no device errors (none)
- PASS first build 497.9 ms (with its geometry merge); merges 412.2 ms

### The look

- [x] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [x] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [-] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery - no seat: they stand
- [x] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed - NOT TICKED: check_fit measures 4 to 6 cm of leg in the steps' edges, and a long skirt passes through the steps in front of her (people/review.md)
- [x] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [x] stepmill occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [x] stepmill occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [x] stepmill occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [x] stepmill empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [x] stepmill working state, close (demo.st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [x] stepmill stand-ins at night (6/6 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [x] stepmill occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [x] stepmill occupied - 70 m (tier 2, 1 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [x] stepmill close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [x] stepmill close look - night: the same at night; glows soft, no lone specks
- [x] stepmill hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [x] stepmill a chore: wright, unjam (lever): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device - read in `chore_four_sides.png`: this cell's own camera does not show the Wright (it stands on the far side); from two other sides its hand is at the brake, nothing of it through the device

### The panel

- [x] panel_stepmill.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_stepmill_failing.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_stepmill_empty.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_stepmill_seq.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_stepmill_lock.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [-] panel_stepmill_hold.png (not made: no hold-to-confirm verb in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries - not mine, or no such verb: not judged

## The effects (`fx.png`)

- [-] hollow_arc (ignition): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_peal (carillon): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_haze (censer): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_startle (carousel): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_capsule: nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_bobbin (spinneret): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_flask (orrery): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_heart (inmost): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_strike (lung): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_scream (ganglion): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_seen (vigil): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_missing (tally): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_vent: drawn - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [x] hollow_jam (stepmill): nothing drawn on this tree - a ramp, never a strobe; within the content gate - read in `fx_jam_works_side.png` (scratch copy of the tool, from the works side; taken before the drum's last rebuild, the sparks' place unchanged). In `fx.png` nothing shows: the tool looks from the other side, later than the sparks live
- [-] hollow_grow: nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_gem (frame): drawn - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_chord (organ): drawn - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_crack (cocoon): drawn - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged
- [-] hollow_pulse (loom): nothing drawn on this tree - a ramp, never a strobe; within the content gate - not mine, or no such verb: not judged



## States the sheet does not show

- [x] states_jam_off_nopower.png (scratch copies of the kind and the tool): wedged and switched off, the step grooves go dark and the drum rests; without power the whole machine is dark
- [x] sketch.png (devkit's look tool, women of 1.50, 1.67, 1.92 m)

The sheets were made at da838690. The one later commit, e693668a, changes a service row only, no geometry and no light.
