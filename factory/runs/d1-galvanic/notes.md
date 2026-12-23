# d1-galvanic builder notes (Galvanic String) - first builder, main machine, written 09:50 UTC Dec 23

State: EARLY_START. Reading done; design.md written; drafts begun under draft/ (nothing run, nothing committed; fp/d1-galvanic = factory-next f43b66c, clean).
Line numbers: factory-next f43b66c. "read" = seen in the code; nothing here was proven by a run.

## Where things are (design documents)
plan.md 956-1018 (definition of done), 1102-1125 (my section), 2112-2176 (audit map B3 D3 E3); audit.md 227-231, 297-317, 400-405; selection.md 424-437; integration.md 632, 692, 748, ~505 (G-8 generic chores), 820-915 (row schema),
960-990 panel protocol, 992-1016 fx, 1111-1133 effect grammar; economy_minds.md 329-405 (power v2, string_output 393), 749, 860, 919 (exit/entry), 965, 1292, 1358-1365 (chores), 1503 (minds row); controls.md 1788-1838; client_arch.md
1937-1974 (6.23), 5.3 pose case; layout.md 6.2.

## Geometry (read)
- deck3.py coil() 56-75: slot k at [x, F3, zs+2k, f]; pile [x, F3, zs+17] (3 m past slot 7); stand (x+2dx, F3, zs+8) = 2 cells in front of slot 4; fp = the seat row and the row in front of it; sockets under seats 1..7 AND under the pile.
  One free cell behind each seat, then the wall. Hall 9 m high (vault).
- devices.js _place: model origin = anchor centre + g.ax (centroid of sc) - rotated K.origin. With `origin: [0, 0, 0]`-like y handling my local frame is: slot k x = s(2k-7), pile x = s*10, stand (s, 0, -2); s = +1 facing EAST, -1 WEST.
  `variant(dev)`: '' when no g.sc (the galleries give NO g and f:0: only KIND.seats place people there).
- The only galvanic spec of the runner's specs.json: a [76,-36,17], f 3 (WEST), pile [76,-36,34], stand [74,-36,25].
- Anchor block `stool` and `hollow_socket` are 0.625 m high, x/z 3/16..13/16: SEAT AT 0.64, not SEATS.stool.h 0.48 (needs.md 2). Her feet then hang to .35-.42 over the floor: foot rail there.
- body_at default is floor + 0.0625 (devices.py 1318-1326): override (0.64, yaw_of(f)); same number in `seats`, tile.g.sc is the floor cell.

## Server traps (read)
- `string_output` maker row: needs_power False, shed None, draw 0, idle 0; eats salt .02 water .1 a running string, charge .2 a restart. `Kind.eco_power(hive, dev, occ_list)` -> pu, or `eco_units`; must return 0 itself for not
  running/failing/eased (it replaces workers()); exceptions are swallowed = "makes nothing".
- occ entries carry `ah` None out of the world: use mind.bg constants (share .15, open .03) there; `body.*`/`mind.*` clauses are False out of the world (write them as designed, alloc is being fixed).
- The settle charges the pile's lumen (economy._strings); my kind only shows st.pile. Player loot only above the care reserve (`care_reserve`, refusal "reserve").
- `dev["on"]` False / jam / broken / `st["on"]` False -> `economy.running` False. The player's `open` = effect `stop` -> `st.on` False: needs the hive's `restart` (chore job restart: band >= dim, w 1.25, 4 s, charge .2, hive's hand only).
  A woman opening her own plate is NOT a stop: st.open 1 and cur 0 while ah["open"] > .5.
- st values that rise because of a CARE verb are put back unless the row's `harsh` calls the key "down" (LESSONS 1). bridge raises `br`: declare harsh {"br": "down", ...} or the act is undone.
- `free` needs a precondition (bridged): it must be the last step of a release Seq (I-OUT) or have an override.
- panel_math: GALVANIC_CELL .075, galvanic_q(stamina, strain), galvanic_power(cells), load inputs {"drain": (1,0,1), "warm": (34,34,38), "bridged": flag}, proj {trough: warm}.
- HARM_WORDS forbid "restart/start/on/lock/seal/clamp/pump" in PLAYER verb names; declare hive hands in `hive_verbs`.
- cantor.note key for a held-open plate: "open" (cantor.py 1895: strike open collude ...).
- social: a rumour passes only in modes talk/whisper/knock/sing/comfort/tap that are ALSO the kind's own modes: give the kind an own mode `whisper` (hm talk); range >= 2.2 (seats 2.0 m apart).
- kinds' roster: alloc.py 171, 205 `"open": {"kinds": ("galvanic",), "fit": .35, "max": 2}`, 2668: the Cantor may seat strikers here.

## Client traps (read)
- parts() is merged with position/normal/uv only: SKIN/SWAY/BREATHE/GROW geometry is built in build() with mergeX.
- Program budget: only forms in bmat.PROGRAM_FORMS (1080-1088); membranes have BREATHE only; vein beads <= .4 m wide and <= 2/s are clamped in the shader.
- glow moves <= .2 a frame (glowStep); a broken/growing device gets no frame() call.
- hero limits: 14 near draws, 30k tris, 32k static verts; far 4 draws, 40 % tris, 6k verts; frame() <= .05 ms; 0 allocation.
- beacons/pick are constants for all variants: one at each end, `src` 0 on the wrong side.
- fx: `hollow_arc` moves women whose hold.at is the fx's cell -> send it at the ANCHOR; onFx only within 4 m of dev.mid or the anchor.
- pose: `web/js/hollow/pose_galvanic.js` imports only ./poses.js; `poses_all.js` must read `export {} from './pose_galvanic.js'` (a bare import breaks the people suite's copier).
- check_pose.py (devkit/demo/look) sweeps G9 for my pose with --hx '{"drn":[0,1]}'.

## Checklist
- [x] read: devices.py, kindspec.py, panel.py, dynamo/loom, minds, lines, client library, tests, 06_look.md, wp31r's library
- [x] design.md
- [ ] drafts of the seven files (draft/): see which exist
- [ ] stubs landed -> ff-only factory-next, lay drafts over
- [ ] kspec row + st keys, procedure + bg + eco hooks, panel, mind + lines, tests, model, pose, pictures, page, live=True, suites, owncheck, report
