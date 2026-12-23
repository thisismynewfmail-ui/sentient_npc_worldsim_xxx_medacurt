!! 11:16 UTC, COORDINATOR, FIRST: factory-next holds my 1c08bc5, whose hunks git had laid on wrong lines: web/js/hollow/devices.js there DOES NOT PARSE (f8acb99 and later). Merge fp/kitc at fa8aa03 at once: it repairs exactly that (devices.js, tests/test_hollow_devices.py; nothing else in it).

# READY (kitc): what a device builder can rely on, item by item (branch fp/kitc; each its own signed commit)

- **C. haze gone is silent** `cb62450` - send `hollow_haze` with `on: 0` when the haze is gone: nothing is heard; the exhale plays only for a haze that comes.
- **3. one effect, two galleries** `4218d62` - any `hollow_*` fx may carry `also: [[x, y, z], ...]`, further anchors beside `pos` (world coordinates like `pos`, at most 7 more, junk dropped). The bolt and its sound play once, at `pos`; the
  nearest device with an `onFx` within 4 m of EACH place hears it (each device once) and everybody held there flinches, the crowd's figures too. Example: `broadcast({"t": "fx", "kind": "hollow_arc", "pos": inner, "also": [outer]})`.
- **2 / A. service points in the model's own frame** `9dfea54` - a row of `service` is `[style, [x, y, z], prop]`, metres in the MODEL's frame, exactly like `pick` and `beacons`: x across, y up, -z the way the device faces, from where the model is
  drawn (the anchor cell's floor centre for one place; for a kind with several places the middle of its row or ring, `g.ax`). It is right at every facing and for every layout that only moves or turns the model. A 4th field `'a'`
  puts a point in the ANCHOR cell's frame instead: a console, a jar or a valve beside the unit's stand.
  - One place (the Murmur, the Thorn ...): `service: { tend: ['tap', [0.35, 1.15, -0.3], null], _: ['tend', [0, 1.1, -0.45], null] }`.
  - Several places (`g.sc`; the Galvanic Coil's eight shells in a row): the same table from the row's middle: `service: { stoke: ['tap', [-7, 1.1, -0.6], null], tune: ['tend', [0.6, 1.2, -0.3], null, 'a'] }` - the first is a shell 7 m
    along the row, the second a console beside the stand.
  - **Reach**: the unit stands at the device's `stand` and does not walk along it. A row's point more than 0.4 m beyond its arm is watched, not worked (chores.js), so give every chore a point near the stand: measured from the stand, not
    from the machine's middle. In a long row that is the end the stand is at - which end can differ between layouts: then use `layoutOf`, or `'a'`.
- **4 / B. what follows the layout** `9dfea54` - one hook for pick boxes, beacons and service points, read once when the device is placed (never every frame; so no `beaconAt`):
  `layoutOf(dev, at) { const h = at(dev.g.h ? [0, dev.g.h, 0] : [0, 6, 0]); return { pick: [[h[0] - .6, h[1] - .4, h[2] - .6, h[0] + .6, h[1] + .5, h[2] + .6]], beacons: [[h[0], h[1], h[2], 1.2, 'glow']], service: { ... } }; }`
  Give any of the three, each in the kind's own form; what you leave out is the kind's. `at([x, y, z])` turns a place as `tile.g` gives it (metres from the anchor cell's floor centre, the WORLD's axes) into the model's frame; `dev.g` and `dev.f`
  are there. A hook that throws or gives another form falls back to the kind's own (and says so once in the console).
- **the layout stays** `9dfea54` - a push that brings an equal `g` no longer places the device again, one without `g` takes nothing away. `dev.g` is the same object until the hive moves the device: a kind may keep things made from it.
- **the belts' gullet is an intake** `92d3b5f` (coordinator 10:20, wp10b finding 2) - the block `hollow_gullet` is drawn as a dry iris: a collar of old bone on four braces, eighteen toothed spokes, under them nine blades of black chitin turning on pins. No flesh, no throat, no glow, nothing
  that changes its size; shut and still until a thing rides toward it, and what the server takes (`hollow_gulp`) goes on over the rim and down through the open blades instead of vanishing. `test_hollow_devices.py` holds all of that. Pictures: `F/out/kitc/gullet/gullet_new3.png`.
  For **throatway** and **halls**: use the same language where a thing leaves the floor (bone collar, chitin blades on pins, a dry dark shaft); no flesh torus, no ring that squeezes. The shapes are module functions of devices.js (`intakeCollar`, `intakeBlade`, `intakeSet`) - say so in your needs.md if you want them exported.
- **three checks the stubs broke** `b64ab58` + merge `a5717fa` - `test_hollow_people.py` runs again, the Arbour's two poses compare equal (hot1 and wp31s had repaired both meanwhile: factory-next's version is kept), and a kind that goes live no longer turns the N-5b check of `test_hollow_factory_client.py` red
  (`server_geometry` leaves the factory's kinds out; kitm item 12 may replace that by the true rule).
