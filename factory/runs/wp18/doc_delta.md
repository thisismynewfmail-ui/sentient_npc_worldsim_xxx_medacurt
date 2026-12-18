# WP-18 doc delta (for the closer: text to put in the shared docs; nothing here was edited in the repo)

## docs/client.md - replace the **Devices** bullet

* **Devices** (`hollow/devices.js` `DeviceVisuals`, the renderer manager v2, CLIENT 3; `hollow/devpanel.js`): every
  device kind from its anchor's `hdev` tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile). Each
  kind is a KIND v2 entry (tier hero/standard/row/fixture, LOD radii, budget, seats, pose, stand-in modes, demo state and
  views, beacons, pick boxes, sound, `reads`, `onFx`, `lamp`, `slotFrame`), read by others through `kindMeta(kind)` (a
  copy) and `kindDef(kind)` (the live entry). One device record of one shape per device (what a frame reads of its kind,
  its visuals and its generic state is kept on it); every frame: distance and tier with 2 m of hysteresis (L0 near, L1
  the far model at 0.45 quality, its frame every third frame, L2 beacons only, L3 nothing; freed 3 s beyond `free` or
  20 s hidden by the deck culler), builds nearest first within 6 a frame and 3 ms (a kind not merged yet only as a
  frame's first build; one kind merged ahead of need on a fast frame), cross-device batches (one InstancedMesh per
  material per part per deck once two devices share it; a lone device draws itself), the impostor beacons (one Points,
  1024 at most, every 0.25 s, coming up over 18 m inside `any`), the six nearest lamps, the nearest three sounds and two
  landmarks, `onFx` to the kind nearest the effect's place, `pickDevice(ray)` on pick boxes in the device's frame, the
  Looks (`lk_*`), and the fallback LOD step (hero radii down to 60 % while frames take over 22 ms). Nothing is made in a
  frame: the counting three, typed-array counters and the heap measure prove it (test_hollow_factory_client). The kinds
  of the 33 new devices come in through `kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`, `kinds_every.js`
  (empty until their waves; `kinds_common.js` has `stubKind(key, meta)`, the tier tables and the frame helpers).

Add to **Checks**: `tests/test_hollow_factory_client.py` (Node: the manager v2 on the 14 kinds, the 33 stubs and
synthetic kinds).

## docs/hollow.md

* Replace the **cradle** line (the "grey-green membrane chrysalis" sentence) with:
  **cradle** (Hush Cradle): an open cradle hung from the ceiling on three fleshy cords - a ribbed bone frame round a
  padded bed moulded under her (a centimetre below every woman of 1.50-1.92 m in the cradle pose), a canopy of ribs and
  a lavender-lit membrane over the head end only, its rim above her, the sides open: she rests curled on her side in
  full view, and the cradle rocks with her (holdGroup's turn). Lit from within the canopy at `pulse` (a slow 0.22 Hz
  swell); a faint vapour under the canopy while it sedates. (Audit A3: no person enclosed in a sac or pod.)
* Memory Loom: "the halo is sized and placed from her head (6.85 of her head's skin pixels round, 8.7 above its base:
  clear of the head and hair of every woman of 1.50-1.92 m, upright or tilted), eased to it over 0.4 s; at rest 0.3 m
  over the empty chair. `DeviceVisuals.haloOf(at)` gives its world centre, radius and axis."
* In the files table: `kinds_common.js` (tiers, LOD/budget tables, `stubKind`, `glowStep`/`glowTo`, `pulseStep`,
  seat helpers, `collect`), `kinds_fold.js` / `kinds_works.js` / `kinds_engine.js` / `kinds_every.js` (the new kinds by
  deck, merged into the 14 of today: a v1 kind is never replaced).

## docs/testing.md

* New row: `python tests/test_hollow_factory_client.py` | ~3 s | (Node, the browser's own code, two runs side by side)
  the renderer manager v2 (CLIENT 11.1 #1, #3-#5, #7, #8, #12) on the 14 kinds, the 33 new kinds as stubs and three
  synthetic kinds: registry sync (every hdev_ block has a kind, poses and seats match KindSpec, budgets within their
  class, every published st key read and every key read published, the word scan of the renderer's files); every kind
  built and run occupied, empty, broken, growing, dormant, faulty, failing, near, far and in the beacon tier, within its
  draws and triangles near and far (far <= 40 % of near) and its static vertices, frame() <= 0.05 ms a device warm; no
  THREE object or typed array made in 600 frames of all kinds flipping power, state and Looks, and the JS heap's new
  space growing <= 256 bytes a frame in the steady state (measured on the plain three, V8 tiering early and in step:
  224 B); the light rule over every glow, batch column, lamp and beacon; tiers at each kind's radii with 2 m hysteresis
  and the fallback LOD step; 188 devices appearing at once built nearest first, <= 6 a frame, in <= 40 frames; one
  InstancedMesh per material per deck through random adds and removes; every hollow_* effect and junk through onFx;
  sound to the nearest three and two landmarks; the Hush Cradle open (audit A3) and the Memory Loom's halo clear of the
  head at every height.
* `test_hollow_devices.py` row: add "the kinds laid on a grid by their footprints, each kind's demo state and seats from
  kindMeta, the LOD check at the kind's own radii".

## Notes for the coordinator (seams and flags; not edited: other owners' files)

1. **tether.js (WP-19's)**: the memory needles still hang from a fixed ring (`c.y + 1.62`, radius 0.3 m). The halo now
   follows her head: hang them from `game.hub.devices.haloOf(hold.at)` - `{c, r, up}` (world centre, radius in metres,
   the ring's axis): `top = c + o * r` with `o` the unit direction from `c` to the needle's scalp point projected off
   `up`. Until then the needles' tops can sit off the ring for women far from 1.67 m.
2. **Cradle wording elsewhere** (the redesign: an open cradle, no chrysalis, no membrane round her): `sentient/hollow/
   dev_basic.py` Cradle.describe, `dev_cradle.py` docstring, `web/js/hollow/devpanel.js` DESC ("A chrysalis that sedates
   and mends."), `web/js/hollow/textures.js` cradle icon comment, `web/js/hollow/anchors.js` comment over CHRYS (the
   constant is no longer used by devices.js), docs/hollow.md (above).
3. **tools/hollow_devices_gallery.mjs** is stale for v2: hardcoded ST/VIEW/DETAIL and stock poses (the cradle's "curl"
   stand-in rotates her 90 degrees by hand). It should read `kindMeta(k).demo.st / view / detail / cam`, list only
   `kindMeta(k).v1` kinds (or all, stubs included) and pose occupants with `hold` (person.js holdPose), as WP-18's scratch
   copy did (`out/wp18/tools/gallery18.mjs`).
4. **WP-10b (biomech.js)**: `flexTubes().set` allocates every call (Vector3 methods whose numbers V8 boxes when not
   inlined); devices.js now lays flex tubes with its own allocation-free setter on biomech's geometry (class Flex). A
   scalar `set` in biomech would let the hub go back to it. `setHex` makes three substrings a call (the hub reads hex by
   hand where it runs in play). bmat's `stepLamp` takes the lamp's place and strength as numbers (the hub steps lit
   lamps itself, `_lampStep`, the same steps).
5. **WP-25 (decks)**: the hook is `D.decks = { update(cam), visible(dev) -> bool, deckOf(dev) -> int, wellOf(dev) }`;
   a device's batch key includes its deck.
6. **WP-19 (stand-ins)**: `D.standins = { device(D, dev, f), hide(D, dev), flush(D) }` is called per built device, on
   hide and once a frame; `kindDef(kind)` gives the live KIND entry (seats, pose, standin modes).
7. **WP-31 (the 33 kinds)**: add each kind to its deck's aggregator (`kinds_<deck>.js`: `collect({ key: module })`, a
   module's default export its KIND entry, its `sound` export its SOUNDING entry). In a frame: `pulseStep(dev, hz, f)`
   (hz a constant), `dv.uI += glowStep(want - dv.uI)`, vector components written one by one (`p.x = ...`), never a
   number handed to three's `set`/`lerp` or a helper that may not be inlined, never map/filter/spread/closures/template
   strings (CLIENT 3.11); the factory test's heap check holds every kind to it.
