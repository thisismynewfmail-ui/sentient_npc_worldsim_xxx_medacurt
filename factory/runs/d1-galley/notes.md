# WP-D1.5 `galley` - builder's notes (checklist, findings, traps)

State at 09:40 UTC, Dec 23: only reading done. Nothing is committed on fp/d1-galley (at f43b66c). No suite, tool or gallery has been run by this builder: nothing below is "tested", it is READ from the code or the design
at f43b66c unless it says "derived" (worked out by hand, prove it) or "leaning" (my opinion, not decided).

## Checklist
- [x] coordinator_notes, EARLY_START, COMMON, LESSONS (2 entries), plan (section, 2.0, wave, 0-0.4, 4, 5, 8-10, App. A-D), decisions.md
- [x] integration rows, CONTROLS 4.3.3, ECONOMY sap + minds, CLIENT 6.25 + 5.3, LAYOUT Galley Hall, runs/wp31r/interface.md, runs/halls/brief.md
- [x] server code: kindspec, devices, dev_dynamo, dev_loom, deck3 galley_well, tubes, economy (sap), alloc, panel, panel_text, panel_math, captive_mind (kind side), holds (crown), social (learn, plans)
- [x] client code: biomech, bmat, kinds_common, kinds_engine, anchors, devices.js (KIND contract), poses, poses_all, standins 1-470, the devices gallery
- [ ] still to read: entities.js _composeHold (~782), standins.js 470+, tether.js (crown sockets), chores.js (service table), fx.js (hollow_vent), alarm.py, dev_cradle.fx/drift/shown, dev_vine.serve,
      tests/hollowstand.py, test_hollow_factory_client.py, test_hollow_people.py, registry47_model.json's galley row, captive_mind ~3780-3870 (doors forced by an escapee)
- [ ] design.md  - [ ] drafts  - [ ] stubs in, drafts laid over, commits  - [ ] own checks  - [ ] model, pose, pictures  - [ ] live=True, gates, owncheck  - [ ] report, doc_delta, needs, builder_report.json

## 1. Where to read (anchors in F/design)
plan.md 1048, 1147-1164, 1754 | selection.md 450, 605, 609 | controls.md 1866-1935, 3018 (+ controls.json kinds[24]) | economy_minds.md 175, 432-439, 531, 751, 807, 862, 921, 967, 1014, 1199, 1439, 1505, 1538, 1572,
1591, 1602, 1909 | integration.md 133, 457, 634, 694, 750, 805, 852 (row template), 1055, 1119 | client_arch.md 251, 422, 634, 938, 1112, 1216, 1288, 1334, 1986-2012, 2313, 2434, 2614, 2721 | layout.md 505-517, 616, 782,
894, 909 | audit.md 243, 411, 419.

## 2. Where the machine really stands (hive2/deck3.py galley_well: re-read, sure; the frames below are derived by hand)
- Slots are INTERLEAVED: `for x in bxs: sc += [x,F3,kz-2,WEST],[x,F3,kz+2,WEST]`, so slot s sits at pair s>>1, bank s&1. Real neighbours fore and aft are s-2 and s+2, never s-1/s+1 (s^1 is the woman across the keel).
  Everyone faces WEST = the device's own forward (local -z), toward the drum.
- Bench pitch 2 m, the two banks 4 m apart. CLIENT 6.25's 1.05 m / +-1.3 m sketch is superseded (integration N-5b: seats come from the tile's g.sc / g.ax; KIND.seats is only the gallery's default). 
- Model frame (origin = hull centre, derived): benches at x +2 (even slots) / -2 (odd), z -3, -1, +1, +3; keel sockets x 0, z -4..+7 (medium/large) or -4..+5 (small: NO tile field tells the size, `var` is the hull index); drum cell
  (0, 2..3, -5); stand (3, 0, 5); footprint x +-2.5, height 4 m (F3..F3+3); the hall is 8-9 m high; the sap conduit starts under the ceiling about (0, 7.5, +9) (small +3).
- `g.ax` = centroid of sc = at the BODIES' height, and devices.js puts the model's origin at ax minus KIND.origin: so `origin: [0, <body_at's height over the floor>, 0]` keeps the model's y 0 on the floor.
- Default Kind.body_at is the cell's floor centre + 0.0625: the galley needs its own (a bench). `hollow_socket` is a STOOL block (0.375 wide box 10/16 high in the server's collision; seat about 0.56-0.62 as drawn). The Loom sits her at anchor
  y + 0.625. SEATS.bench is 0.46: lower than the block's top, so either sit her at 0.625 or make the bench swallow the block. Decide before the model.
- `devices.TILE_V2` is False at f43b66c: chunk tiles carry no lk/g until a patch; `Devices.state()` gives the full tile.

## 3. Traps (each cost time to find)
1. `ship` is a CARE verb that raises `st.ship`: panel._act_kept refuses a care verb that raises any st value unless the row's `harsh` declares the key "down". Row needs `harsh={"on":"up","ship":"down","sr":"up","cpl":"up",...}`.
2. Never use holds.crown_off "prised" from the panel (it convulses her: I-RX). `do_crown` = crown_off(H, n, "released", by, conn) (gentle; the item goes to the pack through _drop_crown; so the verb has no `gives=`). Out of the world:
   crown_off_record on her loaded record.
3. The crown can come off by itself while she sits there ("power", "cantor"): a crownless rower exists. Leaning: her oar rests and the bench gives nothing.
4. Sap is made in the economy's SETTLE (row rate x workers x rate), not in tick/work. The kind can answer itself with `eco_units(hive, dev, res, occ_list)`: the place to weigh stroke dial, shipped oar, resist x0.4, tone, grip per rower.
5. `line_zero:sap:1` adds an eco["hold"] (floor 0.2, 1 game hour) and `ECO.mend` / `ECO.resume` lift hold and stop: `st.rel` and `st.cpl` must follow those, or the model shows an open valve on a mended line.
6. compile_controls WRITES the row's verbs and effects from the Controls table: the row's own must agree with it.
7. A sequence's member verb that is not placed alone is judged by the sequence's states: `free` with a `when` needs a release sequence ending in free, or an override (I-OUT).
8. Nothing yet births the low-sap `door` rumour: this kind must (sap < 0.25 for 1 gh), with `at` = the cell of a real sap seal-door (`hive["a"]["doors"]`, entry with sap True): with at=None no escape plan can use it and it never turns false.
9. `hive["doors"][id]["slack"]` is only written by growth._unseal at f43b66c (WP-23, WP-30 are building beside us): prove the slack doors from what exists; needs.md if it is still missing.
10. social: neighbours come from c["fel"] within the kind's range with <=; benches are exactly 2.0 m apart: use 2.2. To check: social._groups pairs by `social.adjacent` ("row") as slot +-1, which is WRONG for interleaved slots.
11. Events: panel "strain 0.55: her shift ends" (selection, CONTROLS) against the Cantor's exit rule 0.6 (integration): open question, see design.md.
12. No alarm is ever raised by economy.py itself: the panel's Alarm row does it.
13. Client: only the program forms in bmat.PROGRAM_FORMS compile (31 of 32): never make another form. No allocation per frame; pose helpers from rare cases box numbers. `merge` (biomech.js:117) against `mergeX`: check that custom
    attributes aT/aW/aR/aK survive before relying on SKIN pieces.
14. fx `hollow_vent {k:'sap'}` finds the nearest device with onFx within 4 m of its mid or anchor.

## 4. Numbers and rows (design; all to be proven)
- Economy: draw 0.005, idle 0, shed 4, care no; makes sap +0.055 a rower x tone_f (0.7+0.3 tone) x grip_f (0.85+0.15 nerve[deck]), waste heat 0.04; eats crowns (one a rower); mult rhythm (0.85+0.25 rhythm), tone, grip; no tray.
  Sap: leak 0.025, rams 0.0004 a held captive, +0.02 while alarm >= 0.4, seal-door 0.003, grille 0.002, iris 0.001; < 0.5 doors unlock slowly (2 s); < 0.25 a seal-door can be forced (6 s), grilles cannot lift for a call, irises stick.
- Shift 8 gh; exit strain >= 0.6 or energy < 0.12 -> somnarium "spent"; entry strain < 0.25, energy > 0.7; fit stamina x tone.
- Body an hour: strain +0.065, energy -0.055, forearm ache 0.08 + 0.4 strain; at energy 0.08 she slumps and the oar unships itself; an uncoupled crank is never pulled.
- st: sr 0..30 (1), sap 0..1 (0.05), ship 8 bits, cpl 0/1, rel 0..1 (0.25; CONTROLS calls it valve).
- Verbs: ship care | crack, openv, uncouple sabotage | crown, free release | dial stroke (0.4..1, only down) | framework override, ov_open, ov_push. seq relief = crack > (wait 6 clock s) > openv; out = ship > crown > free.
  Effects: crack (step); openv line_zero:sap:1; uncouple stop. Found: relief 0.15 (panel +0.10 while sap stays < 0.25), uncouple 0.1. Service points: `service` -> valve, `restart` -> brace at the coupling.
- PM.IN.galley = {stroke, rate, shipped}; load = 0 if shipped else stroke x rate.
- Mind: row [work], resist, slump, whisper [talk], despair; will resist -> stroke x0.4 and a crown pulse (Loom's rule: 8 clock s and 4 real s apart); bg 0.15; events pulse, stroke (stroke has no mode).
- Client: hero, bounds -3..3 / 0..4 / -4..4 (check against the real hull), 9 near / 4 far draws, 20k tris (class cap 14 / 30k; static 32k verts; far <= 6000 verts); beacon [0,3.2,0,2.0,'sap'].
- Lines: every key >= 4 unique (plain, strong) pairs, <= 110 chars; crowned, so she can only whisper (short, lower-case, in ellipses). THOUGHTS >= 3 a key; WORDS[mode] <= 80; PERSONA <= 1200, no rating rule.

## 5. Rowing geometry (derived; prove with the pose's own check)
- s = height/32 per skin pixel (1.65 m: 0.0516). Shoulder about 0.54 m over the hips joint, at x +-0.27; reach shoulder to grip about 0.474 m (4.5 px to the elbow + 4.7 px).
- With hip 1.35 / knee -1.15 the soles hang about 0.27 m under the seat's surface and 0.36 m ahead: with a 0.46 m seat the foot stretcher belongs near y 0.19, not biomech's 0.12.
- CLIENT 5.3's pose numbers give a hand travel near 0.48 m (z about -0.70 at the catch to -0.22 at the finish, relative to her seat, y about 0.9). An oar pivoting at x +-1.05..1.1 then swings about +-0.27 rad (not CLIENT's 0.55).
- Person joints ease at 12/s (about 0.08 s late): ease the oar the same way, or its loom leaves her hands.
- Pose bounds: hipLZ/hipRZ within +-0.08; shLZ -0.7..0.2, shRZ -0.2..0.7; spineX+chestX+lean >= -0.75; knees -2.45..0.05.

## 6. Leanings for the model (not decided)
One organism: a vertebral keel along z rooted by rootFlares, seven pairs of ribs growing out of it round both banks to an overhead ridge (inside x +-2.6, under 4 m), open sides so the rowers read from 30 m, chitin strakes low; each oar's
loom lies along x in front of its rower, passes a bone rowlock, its inner end on the crank's rods; crank, rods, oars, pump squeeze as one or two `bone+SKIN` / `flesh+SKIN` draws (24 bones at most, picked by aK); pumps as strapped, ribbed
bellows in rib cages (never egg, pod or breast-like); the drum at (0, ~2.5, -5) facing aft; two clear sap mains overhead rising at the stern toward the hall's conduit; relief valve and coupling as service points at arm's length from
any rower; amber haze from the open valve.
