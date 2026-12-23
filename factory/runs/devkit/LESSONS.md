# Lessons for the 33 device builders and their verifiers (the coordinator's running list; newest last; binding where it says so)

1. (09:20) **The per-kind runner's interface is out**: F/runs/wp31r/interface.md - what `tests/kinds/<key>.py` is written against (the signatures are fixed). Write your scenarios to it now; no need to wait for the runner.
2. (09:20) **The halls get their own architecture and light** (new package `halls`, F/runs/halls/brief.md): vaults, ribs, portals and a mood of coloured light per hall. Your device stands in it: do not build walls, arches or
   lamps for the room; make the machine. Your model's own light must read in dim coloured light of any hue (keep contrast in the silhouette, not only in the hue).

## Build farm: what the first builder left you (09:43 UTC)
Every device package was begun on the main machine for about 45 minutes before it moved to a helper machine. What that first builder found out (notes, shared-code faults in needs.md, a design, drafts) lies in
`runs/<your id>/from_main/` on your machine (refreshed by the machine's loop; the last state arrives at about 10:00 UTC). Read it before you finish your design.md and again before your first commit: it is a colleague's work
to use, correct and go beyond, not a rule. Faults in shared code it lists are already with the coordinator.

## Framework facts every kind trips over (collected 09:50 UTC from the first builders' reading of f43b66c; read in the code by one or more of them, few proven by a run: check what you rely on)
Server
1. **`st`**: `st0` returns exactly the row's `st` keys. `st["on"]` is the hive's SWITCH, never "somebody works here". A CARE verb that raises any published `st` value is put back by `Devices._act_kept` unless the row's
   `harsh` calls that key "down" (`pause`, `rest`, `cov`, `dim`, `lock`, `gnd`, `ship` ...). `ECO.resume` sets `st["on"] = True` even where the row has none (being fixed).
2. **Making and eating** is the settle's (`economy.workers` x the row's rates), never `work()`/`tick()`: a line or stock put there as well counts twice. An own formula goes into `eco_units(hive, dev, res, occ_list)`; it REPLACES workers(),
   so it must itself return 0 for not running, failing, eased, resting; it gets no `now`; an exception there is swallowed and reads as "makes nothing" (being changed to a loud one). Study values (`ECO.learn`) and lines that decay: the settle does
   not decay study (being added centrally: `kits`); reckon and the like are credited by nobody but your `work()`.
3. **Gates**: `body.*` / `mind.*` clauses are False for a woman out of the world, whatever the operator: an entry rule with only those never staffs your kind in a hive nobody is near. Being fixed in alloc.py (WP-30's finding N2: such clauses are
   waived out of the world); write the rule as designed. The Cantor's exit rules see no `proc`: say it with `cantor.note(hive, nid, key, n)` instead, once per full event, never a fraction for the "at once" keys.
4. **Same life near and far (U8)**: one 1200 s step = 1200 one-second steps within 0.01 on med, st, proc numbers and trays: closed forms, no "per call" counts; whole items (a bobbin, a reel) are events. `work()` is not cut at her session's end,
   only `bg` is: stop her part at `end_t` yourself.
5. **Panel**: `fx="tap"` / `"phrase"` verbs never reach `do_<verb>`: read `ah["tap_ev"]` / `["phrase_ev"]` in your `tick`, do not pop them. `free` with a `when` needs a per-slot release Seq that ends in `free`. Slot map, vitals, log and find
   tabs are the framework's: pass `slotmap={...}`, never build those widgets. A device verb's predicate has no focused woman (`c.nid` None): use `c.dev["occ"]`. After a timing or align lock opens, its input verb is shut until the hive re-keys
   (`panel.rekey`): re-key when the next round starts. `end_t` moves only through `devices.lower_end`; easing or pausing never lengthens a session.
6. **Sabotage effects**: `<line>_zero:<deck>` holds the line, it does not stop your machine; `line_zero:<line>:0` empties it once; `...@dev:0` holds until mended. The player's chosen argument is not passed on (being fixed). `ECO.mend` /
   `ECO.resume` lift holds: your own flags (`cut`, `cpl`, `gnd`) must follow. `sabotage(..., "jam")` sends no fx: send `hollow_jam` yourself; no alarm either: the panel raises it.
7. **Stops**: the framework does not enforce the row's `stops`: your tick/bg does. `Devices._floor` clears `ah["ease"]` as soon as every vital is clear: keep your own flag for your own stops.
8. **Where she sits**: the default `body_at` is the cell's floor + 0.0625, i.e. she would stand IN the block. Override it with your seat's height; `tile.g.sc`, `body_at` and the kind's `seats` must be the same numbers. The anchor's block shape
   (stool, chair ...) and `hollow_socket`s are drawn by the chunk mesher under your model: swallow them or sit on them. LAYOUT's cells win over CLIENT's sketches wherever they differ (N-5b).
9. **Social range** is measured between the places: neighbours pair with `<=` your row's range; look at the real distance in hive2/deck*.py (2.0 m benches need 2.2, facing rows 5.5).
Client
10. `parts()` is merged with position/normal/uv only: whatever a shader animates (aT, aW, aR, aK: SWAY, BREATHE, SKIN, fluid) is made once in `build()` with `mergeX`. Only program forms already in `bmat.PROGRAM_FORMS` compile.
11. `service` points turn round the ANCHOR's cell and facing, not `g.ax`; they are one table for all variants and are reached from `dev["stand"]`: give a point near the stand. Beacons and pick boxes cannot follow `g.h`; `atOf` can.
12. An `fx` reaches the nearest device with an `onFx` within 4 m; `hollow_arc` moves the women whose `hold.at` is the fx's cell: send it with an ANCHOR cell.
13. The two galleries give your kind its DEFAULT seats, not the hive's (`g` is not on their tiles): being added (`kitc`: `demo.g`, `demo.variants`). Until then look at the real layout through a private harness (runs/devkit/demo/client/run.py).
14. Nothing allocated in `frame()`; pose helpers called with computed numbers box them; glow only through `glowStep`; broken devices get no `frame()` call.
Words
15. test_hollow_lines.py refuses: egg(s), womb, caul, breed-, fertil-, larva-, intimate, lover(s), any "strip", brand/scar/mark on captives, girl/lass/maiden, daughter/son/child/baby/mother, wet/damp/soaked/dripping/clinging/sheen, ok/yeah/gonna; lines
    <= 110 characters, >= 4 unique (plain, strong) pairs a key, only keys starting with your kind's name (or `sight.<key>`).

## Branch names (09:50 UTC)
`claude/bold-tesla-5qkxg2-wip/wp28` on GitHub is not a package of this build: it holds the owner's own, unrelated work under that name. Never read, merge or build on it. WP-28 (recovery, the floor ladder) is `wp28-b2`; the machines' loop makes
`fp/wp28` point there from now on (thanks to d4-orrery's builder for noticing). Take shared work only from `factory-next`.

## More framework facts (10:00 UTC, from the first builders' needs.md; read in the code, few proven)
16. **Your real place first.** Before you draw, print the 27+ cells round your anchor in the kind's OWN frame (-z facing, +x right): `runs/d5-consoler/scratch/alcoves.py`, `runs/d5-censer/columns.py` (on your machine under runs/<that id>/) do it in one light
    run; change the kind's name. The generator (hive2/deck*.py, spots.py) wins over every number in CLIENT and LAYOUT.
17. **Stool blocks and hollow_sockets are 0.625 m high** as drawn; `SEATS.stool.h` is 0.48: seat her at >= 0.63, the same number in `seats`, `body_at` and the pose (`kitc` settles it once).
18. `KIND.origin` = the local centroid of the seats (the model is placed by `g.ax`). With places on two facing walls read a slot's local x from `dev.g.sc`: one model fits both walls.
19. **Service points** turn about the anchor cell, not `g.ax`: off by metres for kinds whose places come from `sc` (being fixed by `kitc` to the model's frame `dev.ox/oy/oz`): write yours in the MODEL's frame.
20. Never name a mode `talk` (captive_mind reads the name): use `answer` with the same hold.m.
21. The monitor weighs a player's act over ALL occupied places: exposure from the machine's own rate, never from what a neighbour's share takes off her. Freeing one may leave nobody else worse.
22. `eats` takes plain numbers only and is drawn per head-hour: a per-event cost (a geode a fracture) is 0.0 in the row and paid by a chore's `needs` or `ECO.draw`. `chores.do` spends a chore's `needs` itself after your effect returned True: do not draw them again.
23. A new device has NO chore open at birth (the castes' suite checks it): supply trays start stocked.
24. Fluids (haem, ichor, gel) and knowledge (hands, lexicon ...) never ride in a tray: `logistics.put/collect` ignore them; give the chore its own fn. `ECO.learn` writes no statistics.
25. `align` locks never fail, but still go into the alarm's record: `found=0.0`. A care verb's lock too.
26. Exits read `ah.*` as None out of the world: decide exits by `med.*`. In `release_record` only `sm["med"]` survives what `give_back` writes.
27. A lit material's base colour is per material, not per device: "turns from grey to gold" is a second part (GROW) or the crystal material. Membranes have only the BREATHE variant.
28. The fuzz suite takes `--kinds <key>`, the others `--kind <key>`.

## Decisions of the coordinator (binding)
- **State keys**: your own `kspec` row may add `st` keys the stub lacks when the drawing would otherwise lie (drover's `rest`, lavage's `o`): publish only what the browser needs, inside the budget of the live message; name each in doc_delta.md. Never rename or drop a stub's key.
- **Words follow the machine**: where a design text promises what the mechanism does not do (lavage: "the arches keep breathing warm air" on `stop`), make both true or change the text; a player must be able to trust every sentence.
- **`doing it myself`**: a gap listed as "being fixed" here (kits, kitc, wp23, wp28, wp31r) is worked round only where your kind would not run without it; mark the place `# until kits: ...`, and remove the work-round when the fix is in `factory-next`
  (runs/kits/READY.md and runs/kitc/READY.md say what has landed).

## 10:02 UTC
29. **Your own scratch folder.** Several builders share one machine and one session scratchpad: two of them overwrote each other's `tree/` (one deleted it). Everything of yours goes under `<scratchpad>/<your id>/` or `F/out/<your id>/`; never use or delete
    a folder that does not carry your id, however much it looks like yours.
30. **A lock per place (`on="slot"`) at an EMPTY place**: today `lock_state` answers "shut" there while the verb is refused, so I-GUARD goes red for every such kind (the handbook's demo too). `kits` is changing it: an empty place's lock answers "none" and is
    drawn as a dash. Keep the lock where your design has it (per place); do not move it to the device to please the gate. Until the fix lands, that one I-GUARD line is a known red: say so in your report and go on.
31. `devices.lower_end` rounds to 0.1 s, sometimes UP, and then the monitor undoes a care act (MONOTONE): `kits` floors it. Until then pass `math.floor(t * 10) / 10`.
32. A kind with many places: `Kind.vals` runs once a place for the slot map, five times a second: let costly values be worked out when they are read (d3-drover's draft: a dict subclass, `dev_drover.Vals`).
33. `Her.set/pin(hope=...)` in the runner sets her FEELING of hope; a will flag of the same name (murmur, consoler) is being made pinnable (`wp31r`).
34. A button whose argument is chosen live (a flask, a deck, a woman): there is no widget for it yet; `kits` + `kitc` add a `chips` widget (server list of `[value, label]`, the chosen value goes with the verb). Declare the verb with `ArgSpec.pick(...)`.
35. An order's `call` in the Cantor's records is the hall she is in (or "call"), not the name of a pattern: the Carillon's `pattern_of(hive, order)` gives the pattern.
36. The registry stubs of all 33 kinds land in `factory-next` at about 10:10 UTC (block ids 485-517, one row, bones module, words module, kind and pose module, test module and page each). Your loop fast-forwards `factory-next`; merge it into your branch
    (`git merge --no-ff factory-next`, signed) and write your kind INTO the stub files. A later small commit will correct test expectations of the registry suite: merge again before your acceptance run.
