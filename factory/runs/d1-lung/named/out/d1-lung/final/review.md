# The devices gallery: review

Made 2026-12-23T11:01:53.329Z on `ee34b474` (SwiftShader (software): every ms is an upper bound for a GPU); out dir `/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-lung/final`. Read every picture named below (the Read tool, or open it) and tick a box ([x]) only after reading it; write a note under any box you cannot tick. A wave is not done with an unticked cell (CLIENT 10.5). The automatic gates are filled in from report.json; the boxes are the reader's.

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

## lung - Choir Lung

Pictures: `lung.png`

Automatic gates:

- PASS near (L0, occupied): 13 draws <= 14, 29504 tris <= 30000 (alone: 13 draws, 29504 tris)
- PASS far (L1, tier 2): 0 draws <= 4
- PASS far triangles 0 <= 40 % of near 29504
- PASS static vertices 13813 <= 32000, far 1797 <= 6000
- PASS drawn: 9.59 % of its night cell changes (> 0.5 %)
- PASS glow hue 44 measured (the light it adds at night; its glow colour #5dff8a) - not judged: the kind declares no palette (KIND.palette)
- PASS the light rule: the largest glow step over 180 frames of power and state flips 0.2 <= 0.25
- PASS stand-ins: 6 crowd figures for 6 occupied places
- PASS occupants posed by their kind's hold (lung/calm, lung/calm, lung/calm, lung/calm, lung/calm, lung/calm)
- PASS no device errors (none)
- PASS first build 475.4 ms (with its geometry merge); merges 386.5 ms

### The look

- [x] Giger-grade biomechanical: bone, chitin, sinew, membrane and vessel grown into one another - ribbed, vertebral, veined; nothing reads as plain plastic, sheet metal, a kit part or ordinary furniture
- [x] one organism rather than parts standing apart: every part grows out of or into another (no floating piece, no gap between a seat and its frame, no stand-alone box or cylinder, no part merely placed beside another)
- [x] a visible seat pad is dressed - veined membrane, ribbed quilting or sinew straps over it - never glossy red upholstery
- [x] the silhouette reads at 3 m and at 30 m and is what its design entry says (count its parts: arms, rings, cells, tubes)
- [x] the occupant in place - no limb through a rib, glass, cuff or seat - in the pose its contract names, neutral and clothed
- [x] night lit only by lumen, the device's own glow and the Vigils; the far cells keep the silhouette and the light (beacons, no pop to nothing)

### The cells

- [x] lung occupied - day: silhouette at 3 m; the occupant seated/lying/standing as her pose names; dressed; attachments only where allowed
- [x] lung occupied - hive night: lit by lumen and its own glow only; glows soft; the occupant legible
- [x] lung occupied - night, another side: no limb through the device from the other side; the back of the device as grown as its front
- [x] lung empty - night: the empty device reads as itself; nothing left of a person (no hovering cuffs, no imprint)
- [x] lung working state, close (demo.st2): the working motion legible (the swing, the arc, the stroke, the pump); nothing strobing
- [x] lung stand-ins at night (6/6 figures): a crowd figure in every occupied place, in the device's pose, garment colours over torso and hips; agrees with the live cell
- [x] lung occupied - 30 m (tier 0): the silhouette kept at the far quality; the occupant (crowd figure past her radius) still in place
- [x] lung occupied - 70 m (tier 1, 1 beacons): the beacons give the device's light (no pop to nothing); nothing floating
- [x] lung close look - day: the attachments sit where CLIENT 0.2 allows (masks, inner-elbow lines, nets on the hair, thorns over the sleeve, temples, a cup that never touches); no gore; a seat pad dressed
- [x] lung close look - night: the same at night; glows soft, no lone specks
- [x] lung hive power failing (pw 0.1): dim and faltering, never strobing (compare with the night cell)
- [ ] lung a chore: wright, restart (valve): the unit at the work point, its hands at the work (chores.js on the tree) or in its work pose; nothing of the unit through the device
  - NOTE: not as it should be in this picture: the gallery's tile carries no `g`, so the Wright stands off the wheel here; the service point is in the anchor's frame, which only a hive's tile gives. Reckoned instead: the point lies within 2 cm of the first wheel in both lays of the hall. Not verified in a picture.


## The reader's notes

Every cell read at 640 x 480. The lungs are ochre and lit from inside by night, pale by day; the thrones grown over the socket blocks; her mask small, over nose and mouth, held by its hose at the side. No limb through the throne. Long skirts are cut by the seat's mound at the hem (check_fit: 242 + 159 cm2), not seen from the front.

Also read: `../large` (the larger halls' lay), `../strike` (the stilled lung: grey, sunk, airways showing), `../close`, `../people/hollow_standins.png` (lung row), `../people/lung_holds.png` (the four lung rows cut out of hollow_holds.png; rendered again after the closed-mouth change: closed in all four).
