# The coordinator's focus for the re-check of WP-10b Art pass on the part library (CLIENT/ART, I-B extra)

There is no plan section for WP-10b: an art pass on WP-10's part library (biomech.js, bmat.js, textures.js) for a Giger-grade biomechanical look, API-compatible with WP-10; read runs/wp10b/report.md and its repair section. (1) The content gate on every sheet you render (re-render the final sheets into scratch and READ them): no phallic, yonic, genital or breast forms, no human skulls or faces, no person in a fleshy sac or pod, no gore, nothing wet that reads sexual. (2) WP-10's shapes reachable exactly through the documented options; budgets no heavier than WP-10's; the light-rule steppers stepSheen/stepTone; the env level per material. (3) The look: honestly, is it Giger-grade biomechanical - say what still reads cheap; seat pads that read as glossy upholstery are a known coordinator note. COORDINATOR UPDATE (pause 3): factory now also holds the economy closer fp/econz (e5e65e2), WP-15's post-merge fix (3756b6c) and the Dec 19 decisions (decisions.md: the Throatway car, growth buds, where a unit's hand goes, no pregnancy/birth) - re-verify on factory as it is now.

## For the FIX after the re-check (coordinator, 10:20 UTC, Dec 23): decisions, and the order
33 device builders on eight machines draw with this library right now, so ORDER and SPEED matter: commit each item as soon as its own checks are green and write one line per item into `runs/wp10b/POST_READY.md`
(`<finding> <commit> <what changes for somebody who calls the library>`); the coordinator merges your branch into the preview step by step while you go on.
1. **Finding 3 first (longBone's head)**: two real condyles with a proper groove, no folded triangles, the outline check in the suite; spar and the lamp stalk: no free smooth dome either (a small boneKnot-like end by default, `end: 'plain'` for a buried end
   if a caller needs the old form). A free shaft with a round head is a content-gate matter: the library must not be able to draw one by default.
2. **Finding 2 (dry flesh)**: yes, as the re-verifier tried it (uGloss about .4, SURF.flesh about [.02, .55, 1, .3]); then look at it by day and in hall light. Matte, veined, fibrous; nothing wet. The belts' gullet in devices.js is NOT yours: `kitc` redraws it.
3. **Finding 8 (2) cartilage** ribbed and matte (roughness ~.7), **8 (1)** a second, larger, shifted sample against the repeating scales, **8 (3)** bellows folds as membrane between horn ribs instead of plastic saucers, **8 (4)** break the floor's repeated seam,
   **8 (5)** a bone ferrule over the flask's cap. (8 (6) belongs to the kinds.)
4. **Finding 4**: the B-spline height lookup, blended back to the single fetch where the painting is not magnified; say what it costs in the software renderer.
5. **Findings 5, 6, 7** as the re-verifier proposes (guards that hold; true sentences; junk in secondary options).
- Finding 1 (seat pads) is `pads`' (branch fp/pads: d40d627 and later, from factory-next): do NOT touch seatGeo's pads or the `vec3 N =` line it edits; read its diff before you change bmat.js (`git diff f43b66c fp/pads -- web/js/hollow/bmat.js web/js/hollow/biomech.js`)
  and keep your hunks apart.
- Every signature, option and default a caller uses today keeps working: shapes may get better, never move their anchor points, their size or their cost.
