# WAYS4: the other movers and the loading arms in the browser

## Read first
1. `F/design/transport.md` (F = /tmp/claude-0/s/700943689241/scratchpad/factory): the binding design of the whole transport system ("the Ways"). There is no section in plan.md for it: that file is your plan section. The
   owner asked for it in capitals on Dec 23; read the quotation at its head and measure your work by it.
2. `F/design/decisions.md` (content boundaries: they override everything), `F/runs/devkit/LESSONS.md` (what sixty builders found out; the numbers after 128 say what is new in factory-next).
3. The parts of `F/design/layout.md`, `economy_minds.md` 2.8, `client_arch.md` 3 and 8 that your part touches.
Where the design and the code disagree on a detail, find the best solution yourself, say so in your report and in `F/runs/<your id>/interface.md`; do not stop to ask. The exact field and function names of design section 3 and
10 are a contract between five packages that are built at the same time: keep them; when you must change one, write it at the TOP of your `interface.md` the same minute (the others read it).
Base: `factory-next` (edca05b or newer; NOT 4d83f02, b7de72e, f8acb99). Run owncheck with --base factory-next. Commit early, signed. `F/runs/<your id>/READY.md`: one line per finished, green, signed commit that may be merged.

## Your job: design section 2 (W5 raised belts, W6 small throats, W8 bucket ropes, W9 screws, W11 pumps on the mains, W12 the Drones' back-racks) and the loading arms at the end of section 8
Files yours: `web/js/hollow/ways_movers.js` (new; used by ways.js's hub part, which calls `makeMovers(hub, env)` fail-soft; until ways3 has it, your own small hub hunk), `web/js/hollow/ways_arms.js` (new: the arms and the `OUT` / `IN` table), hunks in `chores.js` (the back-rack of a Drone that hauls), `conduits.js` (one door for the pumps), sounds in fx.js (hunk),
`tests/hollow_movers_client.mjs` + wrapper, a gallery page in tools/hollow_ways_gallery.mjs (ways3 owns the file: give it your scenes by an import `tools/ways_scenes_movers.mjs`).
- Vessels and rack parts come from ways3's `vessels.js` (branch fp/ways3; until it is there a plain stand-in of your own behind the same names, see its interface.md), path maths from `ways_math.js`.
- **The arms are the heart**: at every station of a machine a jointed limb takes the product where the machine really puts it (read each finished model: branches fp/d1-* ... fp/d6-*, their KIND's tray or product mesh; the table names every producing and eating kind of the kindspec rows) and hangs it on the passing slot (message `ways`: `ride`), and brings empties, salt, resin,
  gel the other way. Four builds: claw, hook on a line, chute, pump nozzle. A move is 2-3 s, timed so the slot is there. An arm never enters the space of the person in the machine (prove it with the poses' reach boxes), flinches back when anybody is within 1.2 m.
- Everything living, driven by the real state (torque turns belts, ropes and screws; pneuma the small throats; flow the pumps): it slows, stops, sags when the state does.
- Budgets: with ways3 together inside design section 8's numbers; yours: at most 8 draws and 60 k triangles in the busiest view, 0.5 ms a frame, no allocation.
- Pictures and a film strip of an arm loading a rack at the Orrery, the Loom, the Spinneret, the Palate; the bucket rope over the Coil Hall; screws and small throats near and far. READ them, iterate.
