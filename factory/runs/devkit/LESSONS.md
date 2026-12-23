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
