# The devices gallery: review

Made 2026-12-23T13:05:01.190Z on `32fa24d6` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/pads/gd3`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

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

## loom - Labor Loom

Pictures: `loom.png`, `rows_loom.png`

Automatic gates:

- PASS near (L0, occupied, in its batch): 2 draws <= 3, 2898 tris <= 4000 (alone: 2 draws, 336 tris)
- PASS far (L1, tier 1): 0 draws <= 1
- PASS far triangles 608 <= 40 % of near 2898
- PASS static vertices 1853 <= 20000, far 628 <= 6000
- PASS drawn: 8.23 % of its night cell changes (> 0.5 %)
- PASS glow hue 128 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.16 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (loom/work)
- PASS no device errors (none)
- PASS first build 87.6 ms (with its geometry merge); merges 85.9 ms

### The look

- [ ] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [ ] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [ ] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [ ] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [ ] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [ ] loom occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [ ] loom occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [ ] loom occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [ ] loom empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [ ] loom working state, close (demo.st: no st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [ ] loom stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [ ] loom occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [ ] loom occupied - 70 m (tier 1, 2 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [ ] loom close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [ ] loom close look - night: the same at night; glows soft, no lone specks
- [ ] loom hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [ ] loom a chore: wright, inspect (no service table: its middle): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

## memory - Memory Loom

Pictures: `memory.png`

Automatic gates:

- PASS near (L0, occupied): 14 draws <= 14, 3122 tris <= 6000 (alone: 14 draws, 3122 tris)
- PASS far (L1, tier 2): 0 draws <= 4
- PASS far triangles 0 <= 40 % of near 3122
- PASS static vertices 847 <= 32000, far 223 <= 6000
- PASS drawn: 2.69 % of its night cell changes (> 0.5 %)
- PASS glow hue 176 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (memory/engaged)
- PASS no device errors (none)
- PASS first build 17.4 ms (with its geometry merge); merges 14.5 ms

### The look

- [ ] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [ ] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [ ] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [ ] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [ ] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [ ] memory occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [ ] memory occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [ ] memory occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [ ] memory empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [ ] memory working state, close (demo.st: no st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [ ] memory stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [ ] memory occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [ ] memory occupied - 70 m (tier 2, 2 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [ ] memory close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [ ] memory close look - night: the same at night; glows soft, no lone specks
- [ ] memory hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [ ] memory a chore: wright, inspect (no service table: its middle): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

## cradle - Hush Cradle

Pictures: `cradle.png`

Automatic gates:

- PASS near (L0, occupied): 8 draws <= 8, 9602 tris <= 12000 (alone: 7 draws, 9252 tris)
- PASS far (L1, tier 1): 4 draws <= 4
- PASS far triangles 2514 <= 40 % of near 9602
- PASS static vertices 257 <= 20000, far 1284 <= 6000
- PASS drawn: 3.00 % of its night cell changes (> 0.5 %)
- PASS glow hue 95 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.08 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (cradle/drift)
- PASS no device errors (none)
- PASS first build 122.3 ms (with its geometry merge); merges 121.0 ms

### The look

- [ ] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [ ] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [ ] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [ ] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [ ] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [ ] cradle occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [ ] cradle occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [ ] cradle occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [ ] cradle empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [ ] cradle working state, close (demo.st: no st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [ ] cradle stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [ ] cradle occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [ ] cradle occupied - 70 m (tier 1, 2 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [ ] cradle close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [ ] cradle close look - night: the same at night; glows soft, no lone specks
- [ ] cradle hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [ ] cradle a chore: wright, inspect (no service table: its middle): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

## throatway - Throatway Station

Pictures: `throatway.png`

Automatic gates:

- PASS near (L0, occupied): 3 draws <= 9, 868 tris <= 14000 (alone: 3 draws, 868 tris)
- PASS far (L1, tier 1): 3 draws <= 4
- FAIL far triangles 868 <= 40 % of near 868
- PASS static vertices 639 <= 20000, far - <= 6000
- PASS drawn: 1.86 % of its night cell changes (> 0.5 %)
- PASS glow hue 240 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 1 crowd figures for 1 occupied places
- PASS occupants posed by their kind's hold (throatway/endure)
- PASS no device errors (none)
- PASS first build 3.4 ms (with its geometry merge); merges 3.1 ms

### The look

- [ ] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [ ] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [ ] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [ ] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [ ] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [ ] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [ ] throatway occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [ ] throatway occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [ ] throatway occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [ ] throatway empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [ ] throatway working state, close (demo.st: no st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [ ] throatway stand-ins at night (1/1 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [ ] throatway occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [ ] throatway occupied - 70 m (tier 1, 1 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [ ] throatway close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [ ] throatway close look - night: the same at night; glows soft, no lone specks
- [ ] throatway hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [ ] throatway a chore: wright, inspect (no service table: its middle): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device

