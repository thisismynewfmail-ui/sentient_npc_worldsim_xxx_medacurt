# kitc: what the 33 builders still need from you (router, Dec 23, 12:15 UTC)
Read at factory-next **f5147f2** (12:06; your 5bfa4dd is in it) and at your own 198c908 (12:06, NOT merged yet). All line numbers: f5147f2. Sources: `F/farm/<package>/needs.md`.
Settled by you, nothing more to do: bare anchor blocks and sockets (ead6726), `st.on` false sinks the glow (5bfa4dd: mirrorhands `_power`, yoke 13, somnarium, stepmill 6), `D.wave` (murmur 3), `f.rt` (mimic 8, vigil 9, drover).
Settled on fp/kitc only, they reach the builders with your next merge: `shut` for the live face (lung 7), a stand-in walks at the machine's pace (stepmill).

## SAFETY
None of yours is open. (Browser parts that touch a boundary: BUG 3 below shows a woman who should not be seen; it harms nobody.)

## BUG
1. **The galleries place tiles without the server's `g`** (you: "written, waits for the extraction"; it is the one most packages wait for)
   - inmost, lung, orchard, somnarium 1, palate 7, arbour, ignition 8 (+ `runs` 3)
   - tools/hollow_devices_gallery.mjs 337-343 (`tileOf`: no `g`), used at 349, 370, 388, 407
   - See: `g.ax` is the mean of the server's body frames, HEIGHT INCLUDED. A kind of several seated places without `origin: [0, <seat height>, 0]` hangs that much over the floor in a real hive; no gallery shows it, only `test_hollow_factory_client.py` "N-5b ... moved" does (and only once the row is live).
   - Cure: every tile carries `Devices.geometry`'s own answer for its layout variant (`sc`, `ax`, `h`, `con`, `hub`, `spire`). Two more wishes that belong in the same change: `KIND.demo.g` is honoured where a kind gives one (inmost: Heart's cube, console and Wright stand at the hub without it); a service point given in the anchor's frame is then right, too (lung).
   - palate 7 asks the same for its own `ax` (your note says: written).
2. **The devices gallery never calls `initSprites`**: every item picture is a blue lump, `hand_spool` magenta (you: written)
   - lexicon, mirrorhands; tools/hollow_devices_gallery.mjs (0 hits for `initSprites`); web/js/sprites.js:9; the game calls it at web/js/main.js:44
   - Cure: `initSprites(reg, tex)` after `setReg`.
3. **A woman in a capsule is seen sitting in the bare cradle by a browser that joined during her ride** (throatway 8, new today)
   - web/js/hollow/conduits.js 1194-1225 (`_capsule`: `inTransit` is filled only by the `hollow_capsule` effect), 1550 (`riding`), web/js/entities.js 700
   - See: reload the page between the capsule's start and its arrival; until she docks her model stands in the open cradle. The station's own tile knows it: `st.dock` 0 and `st.who` 1.
   - Cure: `riding(nid)` also says true when the device that holds her is a `throatway` whose tile says `dock: 0, who: 1`.
4. **Strokes of a peal sound on after the striker is wedged** (carillon, last block)
   - web/js/hollow/fx.js 607-612: all strokes (at most 12, one every 0.45 s) are handed to `au.hollowPeal` with their delays when the effect arrives
   - See: wedge the arm during a peal: up to 5 s of strokes go on while the arm stands still.
   - Cure (carillon's): stop the ones not yet sounded when the nearest carillon's `st.wedge` is set or `st.still` is 1 (a list of the pending sources, cut off with a short fade, not a hard stop).
5. **Eased `uFlow` makes a liquid jump** (LESSON 139; the coordinator gave you this at 12:00; reported by galley and orrery)
   - web/js/hollow/devices.js 403 (`v.coreDv.uFlow = sm.flow`, read at bmat.js 523-525 as `uTime * sp`), web/js/hollow/conduits.js 1407 (`tk.dv.uFlow = 0.12 + ...`, read at bmat.js 685, 687, 689)
   - See (orrery): its rings change by 5 pixels in half a second when the machine is BROKEN: the kind gets no `frame()` and the pattern goes on with the clock.
   - Cure: a phase that is summed up (`uTide`) and used in place of `uTime * uFlow`; a broken or dormant device's phase stands still. The guard you were asked for (no pattern point moves by more than speed x dt between two frames) then catches it in all 33 kinds.
6. **`v.dark` is the framework's, but nothing says so: a kind that has a `v.dark` of its own fails every frame** (bellows 14)
   - web/js/hollow/devices.js 3575, 3586, 3603, 3632 (`v` is the object the kind's `build` returned)
   - Cure: keep the list on `dev` (or a WeakMap), not on the kind's object. At the least one line in the handbook with every name the framework writes there.
7. **`_power` moves `u.uGlowI` for every kind, `ownGlow` or not** (bellows 15, yoke 5)
   - web/js/hollow/devices.js 3563-3564 (at most 0.2 a frame) beside the kind's own step (at most 0.25 by the light rule): together 0.28 was seen (bellows), 0.400 (yoke, before it set `ownGlow`; that one was `glowK` stepped twice)
   - Cure: say in the handbook that `uGlowI` is the manager's and a kind moves only its own parts; or leave `uGlowI` alone when `dev.kog` (then look at the three kinds with `ownGlow` at 266, 899, 2134, which count on it today).

## SPEED
8. **`ribbonStrips.set` and `pulseStep` box numbers every frame** (ignition: 8 KB a frame in its scene)
   - web/js/hollow/biomech.js 1117-1138 (`Math.hypot`, the `let` numbers merged from branches), web/js/hollow/kinds_common.js 98-101 (`hz` and the product passed through a call)
   - How to see: the devkit's heap sampling (`check.mjs`, after 1,200 frames) on a kind that draws ribbons.
   - Cure: work in a `Float64Array` on the strip; `pulseStep` written out where a kind calls it every frame, or its rate read from an object. (vigil 8 adds: V8 stops inlining `glowStep` in a very long `frame()`: split the function.)
9. **`_lamps` writes `o.want`, 16 B a frame** (vigil 8): web/js/hollow/devices.js 4209-4211 (`o.want = 0`, then a number from the kind): a `Float64Array(1)` or two fields kept as doubles.

## WISH
10. **The glow shader reads no vertex colour** (galvanic 13): `ribbonStrips`' per-strip strength `k` (written into `color`, biomech.js 1135) does nothing under `S.m.glow`. Either let `glow` multiply by the vertex colour or say so at `ribbonStrips`; the String uses one InstancedMesh with instance colours meanwhile.
11. **The seat's block under the String is a solid cube of 0.625 m** (galvanic 26; web/js/shapes.js `stool`, blocks.py's row): it is no longer drawn (yours, ead6726), but a hull over it can still not be clear of a long skirt when it is measured against the bare cube (351 cm2 at the side, 118 cm2 at the back at 1.50 m). A `carpet`-high block for the String would allow a stalk with a waist. Only if you touch the blocks' shapes again.

## Not yours, only so that you know
- "The gallery's camera / cells" (yoke 19, vigil 3, ignition 8, stepmill 8, somnarium's hue gate and `--help`): wp27's file.
- yoke 4, 6 and vigil 8's first half are advice for builders, no change asked.
