# WP-D5.5 ignition: the first builder's notes (main machine, 09:10 - 09:53 UTC, Dec 23) - for the successor

STATE: reading done, design written, drafts as far as `draft/` shows. NOTHING was run (no suite, no gallery, no owncheck), nothing committed; branch fp/d5-ignition = f43b66c.
What is marked [read] I read in the code at f43b66c; [derived] I worked out and did not test; [open] is undecided. Check what you rely on.

## Checklist
- [x] coordinator notes, EARLY_START, decisions, plan 2.0 / section / 4 / 5 / 9, selection, integration, economy, controls 4.1.11, client 5.3 / 6.11, layout 4.2 / 8.2, audit E3 / D3
- [x] kindspec, devices, panel, panel_math, economy, captive_mind, captive_lines, cantor launch plan, dev_cradle helpers, wp23 chores (unfinished), wp21b dev_frame (uncommitted)
- [x] devices.js, bmat.js, poses.js, index.js kicks / service, chores.js head, kinds_common.js, galleries; biomech.js to ~460 only
- [x] design.md   - [x] drafts, all unrun: klines complete; kspec, pose near-complete; dev with a first control table; kind js static body only; tests two scenarios (see the OPEN marks)   - [ ] everything from "stubs landed" on

## Conflicts between the design files (and with the code), with my answer
1. **Who makes the charge.** The settle itself makes a line named in the row's `makes` (economy.made_over) [read]. So `work()` must NOT put charge or it counts twice. The own formula
   (0.6 + 0.4 calm) x (1 - 0.5 unrest), and 0 when grounded, failing, slipped, off or bled, goes in the hook `eco_units(hive, dev, res, occ_list)`, which replaces workers(): the default's `running(dev)`
   test and its dropping of `failing` heads are lost with it, so test both yourself. An exception or None falls back to the default.
2. **E3 beats CLIENT 5.3 / 6.11**: no `s2` sag, no head drop. `poses.js` already has `flinch(p, k)` = exactly the allowed start (arms in and up, elbows bend, chest and head back, no knees). Use it with
   `kickEnv(h, 'jolt', 0.06, 0.12, 0.5)`.
3. **`calm_i`** is defined nowhere. My answer: 1 - her fear while she is in the world, kept per place in dev["proc"]["s"][slot]; a constant out of it, so `bg` stays closed form.
4. **g.sp = 13** is the tip's height over the pedestals' floor (deck1.py: sp = -1 - F1, F1 = -14) [read], not CLIENT's "3.8 + g.sp". Above the dome (~8.5-9 m) stay inside the 3x3 shaft, +/-1.5 m of the axis.
5. **Seats are not on a ring.** CLIENT's default ring (r 2.4) is only the gallery's stand-in layout; the hive's two real layouts are below. Every root and globe must hang on `dev.g.sc`, not on the ring.
6. **drawsFar**: CLIENT says 5, TIER_BUDGET.hero allows 4 [read]. Use 4. Far triangles <= 40 % of near.
7. **line_zero:charge:0** empties the line ONCE; production refills it [read]. It does not hold until mended (only `@dev:0` does). CONTROLS' "no launch tonight" is true only if done late in the day.
8. **"Not shed while a launch is planned within 6 gh"** has no code: only the doctrine's +1 shed in eff_shed. needs.md.
9. **slotmap, vitals, log, find widgets belong to the framework**: a table that builds one fails. Slot map through `Controls(slotmap={"layout": "row4", "fields": [...], "names": [...]})`.
10. **`ground` is a care verb that raises `st.gnd`**: Devices._act_kept puts back any st key a care verb raises unless the row says harsh "down". Row needs harsh = gnd, slip, bleed "down"; ch, bs "up".

## Two layouts, one spire [read in hive2/deck1.py 85-95 and spots.py 218-225; the local numbers are derived]
World cells: inner anchor (26,-14,10) facing EAST, spire (28,-14,12), stand (28,-14,17), fp 25..31 x 9..15; sockets at the spire foot and pedestals 1-3.
outer (large transport hives only) anchor (24,-14,12) EAST, the SAME spire, stand (25,-14,15), fp 23..33 x 7..17; sockets under pedestals 1-3 only.
Local frame (-z = facing EAST, so local = (dz, -dx) of the world offset), relative to the AXIS (the model's origin is g.ax):
- inner seats [x, z, yaw]: s0 (-2, 2, 0), s1 (-2, -2, PI), s2 (2, 2, 0), s3 (2, -2, PI); stand (5, 0). s0-s1 and s2-s3 face EACH OTHER along the device's axis, not the spire.
- outer seats: s0 (0, 4, 0), s1 (0, -4, PI), s2 (-4, 0, -PI/2), s3 (4, 0, PI/2): all four face the spire. Stand (3, 3).
- The outer gallery must not draw the column and spire again (they would coincide): only its own limbs, reaching the shared spire. `variant(dev)` from `dev.g.var`.
- Both variants must be proven in the galleries: `demo.g` was not found as a gallery input. tools/hollow_devices_gallery.mjs builds its tiles in tileOf(kind, i, occupied, st, extra) with no `g` [read 345-352],
  so the sheets show ONLY the default seats and no g.sp. Pass g some other way (a private harness, or needs.md) or the hive's real layouts are never looked at.
- The anchor's `stool` block (10/16 high, 3/16..13/16) and the sockets are drawn by the chunk mesher under your model; your pedestal has to swallow them or stand on them.
- Kind.body_at gives y + 0.0625 [read]: she would stand IN the pedestal. Override body_at with the pedestal's height (0.36 in CLIENT; the stool is 0.625, so check which one wins).

## Traps
- `Devices._floor` pops ah["ease"] the moment every vital is clear: own stops (strain, heart rate, grounded) need their own flags.
- fx `hollow_arc`: index.js kicks everyone whose hold.at equals the fx's `pos` cell, so pos must be a gallery's ANCHOR cell or nobody flinches. Two galleries: one fx flinches one gallery only.
- `D.onFx` reaches only the nearest device with an onFx within 4 m of its middle or anchor.
- service rows turn round the anchor cell's centre, NOT g.ax, and are one static table for both variants; units work standing at dev["stand"], ~5 m from the inner spire: a point on the column is out of reach and is
  only "watched". Grow a console limb toward the stand.
- panel_math IN["ignition"] = field (0..1) and grounded (flag); toll = field, 0 when grounded, 1.0 when `field` is missing [read].
- verb names may not contain start, restart, more, on, pulse, shock, draw, drain, bleed, lock, seal, clamp (HARM_WORDS). The SEQUENCE id `bleed` and st key `bleed`: check they are not scanned.
- `free` has a precondition, so I-OUT needs the release sequence `out` ending in `free` on "slot".
- `tread` slats are DARK with glowing chevrons: the pale resin belt needs another material or an overlay.
- cantor._launch_plan launches at dusk and draws 0.6 WITHOUT asking the spire; ECO.black_start draws 1.0; the Galvanic restart 0.2. The kind only sees the fall. needs.md.
- Dynamo arcs (devices.js 1663-1789) are the worked example of ramped sparks with no allocation.
- Real-time floors on chatty events: dev_dynamo `_ready`; dev_cradle.every() counts clock seconds only.
- Lines: >= 4 (plain, strong) pairs a key and a category, <= 110 chars; test_hollow_lines.py forbids girl/lass/maiden, ok/yeah/gonna..., any "strip", brand/scar/"mark" on captives, repeats in a key.
- Wide file reads over ~35 KB are cut by the tool; use sed ranges with cut.

## Not read yet
biomech.js junctions (rootFlare 1415, tendonWrap 1437, boneClamp 1448, boneKnot 1463, webbing 1860), vessel 571, horn 1019, ribbonStrips 1098; alarm.py's noise kinds; test_hollow_people.py's checks on a
registered pose; standins.js; handbook 06_look.md (arrived 09:41, unread by me) and 01-05 (not there at 09:43); whether people_gallery takes --kinds (its usage text does not name it).

## Learned in the last minutes
- 06_look.md (read only in parts): o.lean > 0 leans her BACK, so -0.06; the silhouette row says one globe on top, FOUR horns, no roots; poses_all.js must say `export {} from './pose_ignition.js';`.
- eco["power"]["failed"] is a list, deck d at d - 1; kindspec.will(ah, flag, bg) reads ah[flag]; dev_cradle.drift's rates are per game DAY; proc["s"] may be keyed by str(slot); social.adjacent is one of None row ring tier pair string.
- alarm.noise(H, pos, loud, kind, by): the allowed kinds are still not looked up.
