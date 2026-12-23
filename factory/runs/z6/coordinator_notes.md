# WP-Z6 Layout variants (coordinator's notes, Dec 23; binding)

Your plan section is "### WP-Z6" in plan.md. You start early, from the integration preview `factory-next` (= the trunk + the packages in their last checks). It ships only if every proof holds; nothing waits for you.

## The goal
Two hives of one size and doctrine are cell for cell the same factory today (layout.md 10.5: "the seed varies dressing only"). The owner asked for a vast underground factory "ALL WELL LAID OUT AND NAVIGABLE ORGANICALLY" and for
"clean generation into the world map". Give the generator a set of PROVED variants, so that the second hive a player finds is a different place: they must learn it anew, and still never be lost.

## What to vary (choose what can be proved; big moves first)
1. **Sector permutations** on decks 2 and 3: which hall stands in which sector (rotations of the whole deck round the column keep every device's handedness; the client's models are not mirrored, so NEVER mirror a device, its
   parts or its footprint). The skeleton (column, stair towers, spokes, Long Throat, extents) stays.
2. **Two or three proved forms per hall** where the plan has room: the side a gallery or catwalk runs on, a hall split by an arcade, niches against bays, where the side rooms open.
3. **The Long Throat**: one segment that meanders inside its band instead of running straight.
4. Deck 1 only where the surface's shafts, ramp and stairs leave freedom.
Not a goal: random corridors. Every variant must keep the designed sightlines (layout.md 10.3), the flow of goods and people (intake -> Fold -> Works -> Engine, belts to gullets to capsules), the hall names, and signs of care in its composition.

## How
- `build_hive2(seed, doctrine, size, ...)`: the variant is a pure function of the seed (a salted hash), variant 0 = today's plan, byte for byte; an argument `variant=` for tests and tools. The plan carries `variant` (meta). No plan schema
  change: rooms, devices, alcoves, stations, tubes, tanks, decks keep their shapes, so siting, routing, stamping, logistics, growth, the plan message, conduits and maps work unchanged. No server code outside `hive2/*` and
  `hive_gen2.py` changes; if a reader assumes today's coordinates, that is a finding: write it into runs/z6/needs.md.
- No hive of generation 2 has been saved by any player yet (the generator is not live on the pushed branch): the mapping seed -> variant may be chosen freely now, and never changes after the release.
- Pins and fixtures of other suites use seeds 1234 and 77 (test_hive_gen2's counts, test data, hollowstand, the twin harness, tours): keep these two seeds on variant 0 so nothing else moves (say so in the code), and prove your
  variants with `variant=`.
- Proofs: every check a..l of layout.md 21.2 for every variant x size (a doctrine that changes the halls' counts as well: at least harvest and labor for every variant, all five for variant 0), the route graph
  (tests/test_hollow_route.py), siting's cover contract, one world test per size on a non-zero variant. The quick form of tests/test_hive_gen2.py must stay within its time (print it): variant 0 in full and a rotating sample of the
  others, `--variants all` for the nightly matrix.
- WP-31 (stubs) edits hive_gen2.py's `live` gates and tests/test_hive_gen2.py's counts right now (fp/wp31s): keep your hunks away from the count tables; when it is in factory-next, merge factory-next into your branch.
- WP-33 `halls` (new; runs/halls/brief.md) draws the halls' architecture from the plan message and the real voxels: your variants must not break it; nothing to do for you but keep the plan message's hall boxes exact.
- Machine time is scarce and yours is the lowest priority: hrun light lane, sections, one size at a time; build ASCII plans (layout.md Appendix A shows the form) and READ them for every variant: you are the architect.

## Files
sentient/hollow/hive2/*.py, sentient/hollow/hive_gen2.py, tests/test_hive_gen2.py, tests/test_hollow_route.py (a variant loop only); docs through runs/z6/doc_delta.md (docs/hollow.md; layout.md 10.5 and a section on the variants with their ASCII plans).
