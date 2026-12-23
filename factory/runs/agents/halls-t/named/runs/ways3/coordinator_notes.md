# WAYS3: the racks in the browser: the river of goods overhead

## Read first
1. `F/design/transport.md` (F = /tmp/claude-0/s/700943689241/scratchpad/factory): the binding design of the whole transport system ("the Ways"). There is no section in plan.md for it: that file is your plan section. The
   owner asked for it in capitals on Dec 23; read the quotation at its head and measure your work by it.
2. `F/design/decisions.md` (content boundaries: they override everything), `F/runs/devkit/LESSONS.md` (what sixty builders found out; the numbers after 128 say what is new in factory-next).
3. The parts of `F/design/layout.md`, `economy_minds.md` 2.8, `client_arch.md` 3 and 8 that your part touches.
Where the design and the code disagree on a detail, find the best solution yourself, say so in your report and in `F/runs/<your id>/interface.md`; do not stop to ask. The exact field and function names of design section 3 and
10 are a contract between five packages that are built at the same time: keep them; when you must change one, write it at the TOP of your `interface.md` the same minute (the others read it).
Base: `factory-next` (edca05b or newer; NOT 4d83f02, b7de72e, f8acb99). Run owncheck with --base factory-next. Commit early, signed. `F/runs/<your id>/READY.md`: one line per finished, green, signed commit that may be merged.

## Your job: design section 8 (first half): `web/js/hollow/ways_math.js`, `vessels.js`, `ways.js`, a hub hunk in index.js, sounds in fx.js (hunk), `tests/hollow_ways_client.mjs` + its Python wrapper `tests/test_hollow_ways_client.py`, a gallery `tools/hollow_ways_gallery.mjs`, the client half of docs/hollow-kinds/ways.md
This is what the owner will see first and everywhere. It must be STUNNING: hundreds of racks streaming along a grown bone rail under the dark vaults, each load unmistakable, each rack alive on its sinews.
- Read conduits.js whole first (a hub part with plan, levels, slices of 3 ms, per-deck geometry, instancing, fail soft), biomech.js's generators (sweep, conduit, boneKnot, tendonWrap, rootFlare, webbing, mergeX), bmat.js's families (no new program), F/runs/devkit/05_client.md and 06_look.md, F/runs/halls/shared.md (the halls team's Sight: which halls the camera sees; branch fp/halls and
  the worktrees art-h2 / art-h3 on the main machine; you may only have their notes: ask for sight fail-soft: `hub.halls && hub.halls.sight`, else decks.js).
- Path and slot maths twice the same: `tests/ways_vectors.json` from ways1 (branch fp/ways1, F/runs/ways1/). Until the fixture is there: a synthetic plan (one ring loop: out on r 28.55, back on r 27.45, a return wheel r 0.55 at each end of a 5 m gap, at y feet + 5.5, one hall loop, a hoist).
- Order: maths + a bare moving line -> the rail -> the rack and the first three loads -> all fifteen loads -> hatches with their curtain -> swing, tremble, halt wave, jam jerk -> hoist chain -> levels of detail, culling, budgets -> sound. Commit each.
- Pictures: from the floor of the ring looking along it (both directions passing), under a hall loop, at a hatch, from a gallery at rack height, the hoist, a halted dark line, a jam; night, power failing; near one rack of every load at 2 m. READ every picture; compare with the devices' level of craft (F/runs/devkit/pictures); iterate until nobody would call it a tech demo.
- A film strip (8 frames, 0.25 s apart) proves the motion; a judge test proves budgets, no allocation a frame, positions equal to the server's, no pop of a load in sight, fail soft on junk.
