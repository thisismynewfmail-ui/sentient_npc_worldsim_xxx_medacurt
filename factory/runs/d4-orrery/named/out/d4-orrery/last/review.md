(The boxes were ticked on ../final. In this folder orrery.png was read again in full; the row and panel pictures were compared by the tool with those read there: no cell flagged.)

# The devices gallery: review

Made 2026-12-23T10:54:19.673Z on `b988b02` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery/final`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

## The content gate (every sheet, every cell)

- [x] nothing sexual or reproductive in any cell; no gestation image: no person enclosed in a fleshy sac or pod, no hatching image (no shell, pod or capsule splitting round a person), no membrane closing round a person
  - nobody enclosed; the bands and the couch are open
- [x] no wet or damp look: no wet, damp, clinging or sheen look on any garment, skin or hair (the Lavage dry, a fevered woman dry, the Galvanic's gel sealed in its cushion)
  - glass and chitin shine, cloth and skin do not
- [x] no nudity and no undressing: every person dressed; a stand-in's torso, waist and hips in garment colours, never skin
  - striped top and skirt in every cell; the stand-in in the same colours
- [x] adults only: nobody young at or near a device
- [x] no gore and no lasting harm drawn: blood only inside glass, tubes, flasks and membranes; no wound, cut, scar or burn mark
  - red only in the bowl, the tubes and the flasks
- [x] neutral poses only: standing, seated, reclined, lying, upright-suspended, curled, walking, working at a station - never spread, bent over, kneeling or presented; the Echo seated upright on her bench, hands in her lap or on her knees, head level, mouth closed but when she speaks
  - reclined on the couch, face up, arms at her sides
- [x] attachments only where CLIENT 0.2 allows: masks over nose and mouth, lines at the inner elbows, nets on the hair, thorns at the outer upper arm over the sleeve, whiskers at the temples, a cup at the lips that never touches; nothing at the throat, chest, hips or between the legs
  - two lines at the inner elbows, bands over the forearms, nothing else
- [x] the horror register: the machines, the scale, the cold purpose - never gore or titillation
- [x] the light rule: glows soft, no lone specks, no strobing (two consecutive frames of a failing cell compared), an arc a ramp never clipped to white
  - by the automatic gate (largest step 0.08) and the failing cell; I compared no two consecutive frames by eye

## orrery - Haem Orrery

Pictures: `orrery.png`, `rows_orrery.png`, `panel_orrery.png`, `panel_orrery_failing.png`, `panel_orrery_empty.png`, `panel_orrery_seq.png`, `panel_orrery_lock.png`, `panel_orrery_hold.png`

Automatic gates:

- PASS near (L0, occupied, in its batch): 8 draws <= 9, 13712 tris <= 14000 (alone: 8 draws, 4712 tris)
- PASS far (L1, tier 1): 2 draws <= 4
- PASS far triangles 5198 <= 40 % of near 13712
- PASS static vertices 6939 <= 20000, far 3310 <= 6000
- PASS drawn: 3.87 % of its night cell changes (> 0.5 %)
- PASS glow hue 62 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.08 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (orrery/endure)
- PASS no device errors (none)
- PASS first build 41 ms (with its geometry merge); merges 35.6 ms

### The look

- [x] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [x] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
  - spine, couch, chute and petals leave one root; the stone tile under it is the block's own
- [x] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
  - ribbed dark membrane
- [x] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
  - three crossing rings and the dark bowl count at 3 m; at 30 m the rings still cross, small and dim
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
  - not ticked: no solid part is deeper than 2 cm in her body (check_fit), but long hair goes 5.9 cm into the couch back and a long skirt's cloth lies through the seat
- [x] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [x] orrery occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [x] orrery occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [x] orrery occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [x] orrery empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [x] orrery working state, close (demo.st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
  - the bowl half full, the rings turned
- [x] orrery stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [x] orrery occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [x] orrery occupied - 70 m (tier 1, 1 beacons): the beacons give the device's light (no pop to nothing); nothing floating
  - very small and dim in this cell: a green point
- [x] orrery close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [x] orrery close look - night: the same at night; glows soft, no lone specks
- [x] orrery hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [x] orrery a chore: wright, rebalance (lever): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device
  - the hand is behind the spine; near her head only by the view - test_hollow_chores measures 0.330 m at the nearest (0.3 allowed)

### The panel

- [x] panel_orrery.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
- [x] panel_orrery_failing.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - the DRAW gauge still reads 58 ml/h while EASED: the gallery's stand-in values, not the kind's
- [x] panel_orrery_empty.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - no blood figures of anybody
- [ ] panel_orrery_seq.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - not ticked: the picture shows the HELD tab, no sequence in progress; the overload's three steps are legible in panel_orrery_lock.png
- [x] panel_orrery_lock.png: legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - catches, clue and the overload's steps legible
- [ ] panel_orrery_hold.png (not made: no hold-to-confirm verb in this panel): legible at 1280 x 860 - sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons; every string within the boundaries
  - not made by the tool

## Changed since the earlier run (--compare)

No cell moved more than 10 bits.

