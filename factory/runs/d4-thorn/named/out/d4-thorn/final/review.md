# The devices gallery: review

Made 2026-12-23T11:23:43.986Z on `c48140d1` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-thorn/final`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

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
  note: read in the stills; the step over time is the automatic gate (0.2 <= 0.25)

## thorn - Fever Thorn

Pictures: `thorn.png`, `rows_thorn.png`, `panel_thorn.png`, `panel_thorn_failing.png`, `panel_thorn_empty.png`, `panel_thorn_seq.png`, `panel_thorn_lock.png`, `panel_thorn_hold.png`
  note: not ticked: no picture exists, the panel has no hold-to-confirm verb

Automatic gates:

- PASS near (L0, occupied, in its batch): 6 draws <= 9, 13968 tris <= 14000 (alone: 6 draws, 4098 tris)
- PASS far (L1, tier 1): 1 draws <= 4
- PASS far triangles 3402 <= 40 % of near 13968
- PASS static vertices 6882 <= 20000, far 2350 <= 6000
- PASS drawn: 4.73 % of its night cell changes (> 0.5 %)
- PASS glow hue 12 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (thorn/endure)
- PASS no device errors (none)
- PASS first build 893.7 ms (with its geometry merge); merges 732.0 ms

### The look

- [x] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [x] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [x] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
  note: dark ribbed pad
- [x] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [x] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [x] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [x] thorn occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [x] thorn occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [x] thorn occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [x] thorn empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [x] thorn working state, close (demo.st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [x] thorn stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [x] thorn occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [x] thorn occupied - 70 m (tier 1, 2 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [x] thorn close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [x] thorn close look - night: the same at night; glows soft, no lone specks
- [x] thorn hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [x] thorn a chore: wright, refill (reach_up): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

### The panel

- [x] panel_thorn.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_thorn_failing.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_thorn_empty.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_thorn_seq.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  note: shows the top of the Held tab; the release sequence is below the fold. The bind sequence is legible in panel_thorn_lock.png
- [x] panel_thorn_lock.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [ ] panel_thorn_hold.png (not made: no hold-to-confirm verb in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  note: not ticked: no picture exists, the panel has no hold-to-confirm verb

## The effects (`fx.png`)

- [x] hollow_arc (ignition): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_peal (carillon): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_haze (censer): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_startle (carousel): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_capsule: nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_bobbin (spinneret): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_flask (orrery): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_heart (inmost): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_strike (lung): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_scream (ganglion): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_seen (vigil): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_missing (tally): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_vent: drawn - a ramp, never a strobe; within the content gate
  note: one still read, within the content gate; the ramp itself was not judged from it (another kind's or a shared effect)
- [x] hollow_jam (stepmill): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_grow: nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)
- [x] hollow_gem (frame): drawn - a ramp, never a strobe; within the content gate
  note: one still read, within the content gate; the ramp itself was not judged from it (another kind's or a shared effect)
- [x] hollow_chord (organ): drawn - a ramp, never a strobe; within the content gate
  note: one still read, within the content gate; the ramp itself was not judged from it (another kind's or a shared effect)
- [x] hollow_crack (cocoon): drawn - a ramp, never a strobe; within the content gate
  note: one still read, within the content gate; the ramp itself was not judged from it (another kind's or a shared effect)
- [x] hollow_pulse (loom): nothing drawn on this tree - a ramp, never a strobe; within the content gate
  note: read; the cell shows no effect, so its ramp was not judged (another kind's effect)



## The reader's note

- together.png with one kind frames only three fans; it says nothing about the tree.
- The line at her elbow is hidden by her arm in the standard cells; it was read from the other side in ../line/c.png (in, and gone after Withdraw).
