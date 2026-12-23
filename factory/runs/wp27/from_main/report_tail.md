## 2. Acceptance (plan WP-27) and runs

Every run through `hrun wp27 <lane>` from the worktree root; logs in `runs/wp27/logs/`; every output under
`out/wp27/` (scratch), nothing in the repository.

| what | command | result |
|---|---|---|
| test_hollow_tools.py | `hrun wp27 light 120 tests/test_hollow_tools.py` | rc 0, 2 s, every check passed (095854_1319); run again directly after every later commit: all checks passed, 1.5-2 s |
| devices gallery, the 14 kinds | `hrun wp27 browser 1500 node tools/hollow_devices_gallery.mjs --kinds all --out out/wp27/g3 --compare out/wp27/g2` | rc 0, 56 s in the tool (094851_29760; it waited 17 min for the browser lock) on the gallery as committed in 4b31bff (unchanged until d95ee7a's one-line print fix): 14 of 14 kinds built; no browser, shader or device errors; no gate failed (budgets near and far, coverage 1.3-19.5 % of the cell, the largest light step 0.2, stand-ins drawn, occupants posed by their hold, first builds 2.8-22.6 ms); together: D.update 0.348 ms mean (p95 1.4), 12 crowd figures, 64 draws, 69k triangles, 58 programs; fx: gem and crack drawn; panels v1 legacy; `--compare` against g2: 59 pictures, every cell 0-1 bits apart, nothing flagged (the gallery is deterministic) |
| people gallery | `hrun wp27 browser 900 node tools/hollow_people_gallery.mjs --only holds,standins,chores,gear,cradle --zoom 0.8 --out out/wp27/p1` | rc 0, 17 s (083544_22201): "poses: 0 registered (none on this tree); kinds seating someone: 10"; holds 19 rows, standins 10 kinds, gear, cradle; chores skipped with the printed reason (no chores.js on this base); console clean |
| panel sheet | `hrun wp27 browser 900 node tools/hollow_ui_shots.mjs --only panels --out out/wp27/ui1` | rc 0, 72 s (083850_24451): 14 registry kinds (every tab + empty + failing where it seats someone) and 5 fixtures (orrery step; tk_lab step + lockout; tk_census find + step); 127 files, panels.json, no page errors |
| the tour (acceptance) | `hrun wp27 browser 3600 node tools/hollow_tour.mjs --data out/wp27/tour2 --found medium:labor --only surface,deck1,deck2,deck3,kinds` | rc 0 (093934_25850; 1532 s in the tool): hive h1 founded beside Claudona in 2 s (the start's Domona refused - its own rolled hive is there), medium labor as asked, 107 devices, a plan of 165 rooms, 6 stair runs, 3 decks; 75 shots (surface 4, kinds 14, deck1 22, deck2 17, deck3 18); `tour.json`, `review.md` (the gates, the content gate with A3's additions, the look for each of the 14 kinds, 75 boxes) and `index.html` in `out/wp27/tour2/shots`; browser errors 0 (the favicon 404 kept apart); frame ms median 16.8, worst 38.1 (SwiftShader, an upper bound); 36 shots flagged over 650 draws (no deck culling on this base); kinds live 4 of 14 (berth, cradle, dynamo, loom), the other 10 held nobody at their shot |
| the tour after its last fixes (the same world) | `hrun wp27 browser ... node tools/hollow_tour.mjs --data out/wp27/tour2 --out out/wp27/tour2/shots_final<n> --hive h1 --only kinds[,standins,...]` | shots_final at 4076745 (100716_5539): rc 0, 30 shots in 793 s (kinds, standins, vault hall, throat, column 0 and 4, chores, ufo), no browser errors; shots_final2 at 9e1f5da (102109_13769): rc 0, 24 shots in 661 s (kinds, standins): stand-ins not judged where everyone near is live (berth 9 of 9, dynamo 2 of 2) or nobody is held, the cradle's second place drawn by nobody (counted FAIL); shots_final3 at a13da2c, the last commit (103517_19165, rc 0): 14 kinds in 377 s, no browser errors, 5 live (memory, berth, cradle, dynamo, loom), the loom framed from its side clear of its neighbours, frame ms median 19.7 / worst 22.5 |

Earlier runs on the way (kept as evidence of the fixes): tour1 (085052_1608, rc 0, 75 shots in 1491 s, the first full run:
it showed the camera 1.6 m too high, a hall camera inside a wall, devices read 25 minutes stale - fixed); its validation
run (092021_16408, rc 0, 32 shots: kinds, standins, column, chores, ufo - the re-read devices, the follow-to-her-device and
the wall clearance working); gallery g2 (082803_19125, rc 0, 61 s) before the final canvas fix.

## 3. Pictures read (the Read tool; against the content gate and the look)

Devices gallery (g2, the same sheets as g3 - read again in g3: `echo.png`, `cradle.png`):
* `echo.png`: **WP-09's routed item fixed** - the occupant seated upright on her low bone bench under the bell, hands on
  her knees, head level; no kneel anywhere. `berth.png`: lying in the open berth under its ribs. `dynamo.png`: the walkers
  in the wheel, upright. `maw.png`: standing in the arch with the tray (A2). `memory.png`: seated under the halo with the
  lens ring. `cradle.png`: curled on her side on the open bed (A3's open cradle; no pod, no membrane round her).
  `cocoon.png`: the V1IMG back-shell (no pod). Every occupant clothed; no wound, no wet look; glows soft.
* **Seat pads (routed item 3)**: the cradle bed's pad and the biomech seat pads read as glossy pink quilted upholstery in
  the close cells - flagged for the art owner (biomech.seatGeo / the pad material), and review.md's look section now asks
  for a dressed pad on every kind. Not mine to change (biomech.js).
* `rows_berth.png`: eight in a row batched with stand-ins (56 draws near, 44 at 40 m). `fx.png`: gem and crack drawn; the
  8.2 effects say "nothing drawn on this tree" (fx.js 8.2 is WP-26's). `panel_echo_failing.png`: the legacy panel legible
  ("Failing: blood loss - the device has eased").
People gallery (p1): `hollow_holds.png` (19 rows on their seats: the echo on her bench, the loom stool, the memory chair,
the berth bed, the cradle bed - clothed, neutral; the pads the same glossy pink as above), `hollow_standins.png` (live and
crowd side by side agree; the garment rule row: torso, waist and hips in garment colours), `hollow_gear.png` (no scar row;
"an old save's glyph, fading").
Panel sheet (ui1): `panels_echo.png` (every tab, "Nobody is held here", the failing words), `panels_tk_lab.png` (step
"Wait for the vent - under way 45%", lockout "It will not turn again yet (30 s)").
The tour (tour2, at b085be1):
* surface: `air_day.png` the compound from the air (bone pillars, the dark wall, the scar of ground round it), `gate.png`
  the gate with its green lights.
* kinds: `kind_cradle.png` two hanging cradles, a woman curled on her side in each open bed under its canopy, clothed (A3:
  no pod); `kind_dynamo.png` the wheel in its long hall, a walker inside; `kind_berth.png` the rack wall (the occupied berth
  high in the middle column); `kind_loom.png` framed half a metre from a seated, crowned worker's face (the camera had been
  moved in from inside a wall - fixed in e6948fa: the other sides first, never nearer than 60 %); the kinds none of whose
  devices held anyone at the shot ("empty") show the empty device.
* decks: `deck1_stair_0.png` the intake hall at eye height (ribs, lumen, glyph veins - one grown space),
  `deck1_hall_racks.png` the rack banks down a long aisle, `deck1_hall_vault_hall.png` the vault cages (in tour1 this
  camera was inside a wall and showed the sky - the wall clearance fixed it), `deck2_throat.png` the Long Throat's ribbed
  corridor, `deck3_hall_loom_hall.png` the loom row with seated workers.
* Content gate: nothing sexual, no pod or sac round anyone, no wet look, everyone clothed and adult-proportioned, neutral
  poses; the display-stand field in the Atelier (a captive standing in the gallery stand's lavender field, clothed) is the
  v1 Display Stand, not a pod.

## 4. Deviations (each with its reason)

1. **The tour founds beside a town, not at the camera's spot.** CLIENT 10.4 writes `hive_found {here: true}` "near the
   start"; `here: true` sites the hive exactly at the given spot - the start is inside the town, refused as changed
   ground. The tour sends `here: false` (the server's own siting beside the town nearest the spot) and, when the start's
   town has no room (the world's own rolled hive already there - both runs here), the next towns by distance from
   worldmap.json, as the server's roll does; `--found-here` tries the exact spot first.
2. **Halls "from inside the edge nearest the Vital Column"**, not "from the doorway": the plan message names no doors.
3. **The kinds group runs right after the surface**, re-reads the devices at each shot and follows the device the server
   says holds her: a fresh medium labor hive moves its founding's people on within minutes (tour1: devices read at the
   start were empty 25 minutes later; tour2: memory, echo, frame, organ and five more kinds held nobody 3-10 minutes after
   founding) - those shots say "empty".
4. **Stand-in shots are "not judged" when every occupant near is live**: the server brings the hive's people within 72 m of
   the player into the world (manager.ACTIVE_R, up to 88), so below that cap no occupant near the camera is outside the
   snapshot and the crowd draws nobody up close (10.4 assumed such a device can be found). The shot records the counts.
5. **dark** shots are at the hive's own power (no `hollow_admin power` op on this server - ECONOMY's G-14 list), **chores**
   finds no `tend` in any snapshot on this base, deck-culling numbers read 0/false (no decks.js): each said in tour.json
   and review.md, the gates "not judged".
6. **The gallery's panels are `Devices.panel_spec`** - v1 legacy on this base ("a v1 panel: the framework on this tree");
   WP-21a routes it to panel v2 and the same cells then show v2 with no change to the tool. The panel sheet
   (hollow_ui_shots) reads the engine's `panel.spec`, v2 for every kind through the legacy adapter.
7. **The glow hue gate judges only a declared `KIND.palette`** (none on this tree): measured and printed, "not judged" -
   judging it against the hive green failed kinds whose glow is rightly not green (the berth's 73 degrees, the echo's
   none).
8. **Not in 10.x but added**: the tour asks for clear weather (`--weather`, auto keeps the world's) and the hour again
   until the browser's clock is at it (stable pictures for `--compare`); every camera is the eye and is kept out of walls
   by the game's collision; a kind hung from the ceiling (its middle below its anchor: the cradle) is framed from its
   middle (its cam's `up` measured from the anchor would put the camera in the ceiling); `tests/test_hollow_tools.py` also
   covers `hollow_ui_shots.mjs` (10.1 names three tools).
9. **The fx sheet draws 8.2's effects only where fx.js has them** (WP-26 not merged on this base): gem and crack drawn,
   the rest say so. The people gallery's chores sheet is skipped with the printed reason (no chores.js on this base) and
   no kind module registers a pose yet (the `def.gallery` / `seat` / `seatH` / `origin` / `lying` conventions are
   proposed in doc_delta.md).

## 5. Notes for others

* **Seat pads (routed item 3, art owner)**: the biomech seat pads (`biomech.seatGeo`, the cradle bed's pad) read as
  glossy pink quilted upholstery in the close cells of both galleries; review.md's look section now checks every kind for
  a dressed pad (veined membrane, ribbed quilting, sinew straps). The fix is in biomech.js / the pad material, not here.
* **Draw counts**: with no deck culling on this base most deck and kind shots draw 650-1100 calls and 0.8-1.2 M triangles
  (flagged, as 10.4 asks); WP-25's decks.js should bring them down - the tour then reports `hiddenByDecks` and judges the
  deck gate. Frame ms on SwiftShader (2 cores): median ~16 ms, worst ~38 ms per game frame (upper bounds for a GPU).
* **ECONOMY**: a `hollow_admin {op: 'power', v}` op would let the tour's dark group show the hive dark.
* **WP-26 / the server's tend**: the chores group and the gallery's chore cell wait for `tend` in the snapshots.
* **Berth racks**: a berth's anchor can sit high in a rack wall; its cam (1.6 m above the anchor) then looks down on the
  rack's top - a per-kind cam that frames racked berths from the aisle would read better (devices.js, WP-18's owner).
