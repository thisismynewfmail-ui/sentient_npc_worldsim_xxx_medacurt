# handbook-client: writes the handbook for the browser side of a machine (runs/devkit/)

Worktree: no branch: runs/devkit/ (the handbook) and the trial worktree devkit-client. The first instruction, word for word:

You write ONE section of the device builders' handbook for the Hollow factory (a Python voxel NPC world-sim: server `sentient/`, three.js client `web/js/`; the "Hollow" are aliens with underground hives, biomechanical bone-and-chitin architecture in the spirit of H. R. Giger; all content is non-sexual and non-gory). Read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/COMMON.md` first and follow it exactly.

Your section: **the model: `kind_<key>.js`**. Write it to `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/05_client.md`; runnable demo in `runs/devkit/demo/client/`, scratch in `runs/devkit/scratch/client/` (you may make your own detached worktree as COMMON.md says, to load a `demo` kind through the aggregators and render it).

Cover, as the code on the preview really has it (`web/js/hollow/devices.js`, `kinds_common.js`, `kinds_*.js`, `biomech.js`, `bmat.js`, `fx.js`, `chores.js`, `decks.js`, `anchors.js`, `conduits.js`, `standins.js`, `index.js`, `web/js/audio.js`'s hollow parts; design in `client_arch.md` 0.4, 1-3, 6.0-6.33, 8):
- the KIND v2 contract: every field (`at`, `low`, `parts(q)`, `build`, `frame`, `tier`, `lod`, `far`, `batch`, `beacons`, `atOf`, `variant`, `span`, `seats`, `slotFrame`/`carried`, `pose`, `hx`, `standin`, `service`, `pick`, `sound`, `crown`, `onFx`, `demo`, `reads`, `view`, `detail`, `cam`, `budget`, `checks`), with type, meaning, when it is called, what is passed in, what it may allocate, the defaults, and what happens on an error (fail soft);
- `biomech.js`: every exported generator and assembly with its signature, parameters and units, the triangles it costs, what it looks like and what it is good for; the junction generators (`rootFlare`, `boneKnot`, `tendonWrap`, `webbing`, `boneClamp`) that make a kind ONE grown organism; the vertex channels for animation in the shader (pulse, sway, breathe ...);
- `bmat.js`: every material, its keys, how glow and looks work, the light rule (the exact per-frame steps for `uI`, `uGlowI`, `uSheen`, `uTone` ...), textures, the program budget;
- budgets: draw calls and triangles near, far and batched, the build budget, LOD radii, no allocation a frame (what allocates by accident in V8: boxed numbers, closures, spreads), how each is measured;
- moving parts that show the machine's real state (`st`, `st2`, power, `tend`, faults, sabotage, asleep, no power), fx (`hollow_*` events and `fx.js` helpers), sound (`SOUNDING` entries, audio helpers), picking of tall/hanging devices, lock clues, looks;
- a complete `demo` kind that is a small but genuinely beautiful biomechanical organism, built only from the library, passing the client suites: its code is the pattern 33 people will copy, so make it exemplary and explain each choice;
- the gates and exact commands for one kind: `tests/test_hollow_factory_client.py --kind`, `test_hollow_shaders.py --kinds`, `test_hollow_devices.py`, `test_hollow_biomech.py`, and how long they take;
- the traps found by the verifiers of WP-09, 10, 10b, 18, 25, 26 (`runs/wp09`, `wp10`, `wp10b`, `wp18`, `wp25`, `wp26`: verdict.md, repair_report.json, doc_delta.md).

Return only a short summary: the file path, what surprised you (design vs code), and anything you found that looks like a bug (with file:line and a reproduction) so the coordinator can route it.
