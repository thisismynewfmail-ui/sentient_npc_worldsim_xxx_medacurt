# d2-yoke: working notes (the builder's own; kept current)

## State
- [x] read coordinator notes, EARLY_START, plan (0, 2.0, D2, 4, 5, 9, A, C), decisions, integration, CONTROLS 4.3.4, CLIENT 6.26/5.3, ECONOMY R1-R8/5.7/7.2, LAYOUT 6.4
- [x] read code: kindspec, kspec rows, devices.py (most), panel.py, dev_cradle, wp21b's dev_frame, economy, alloc/cantor (pairs), captive_mind, social, poses, biomech, bmat, kinds_common, devices.js (manager), standins 1-260
- [ ] remaining reads: person.js shoulder joints, fx.js names, chores service points, hollowstand, gallery tools, klines loader rules, controls.md 1908-1945 again
- [ ] design.md
- [ ] drafts (stubs not landed yet; signal F/runs/wp31s/STUBS_READY, then factory-next:sentient/hollow/dev_yoke.py)
- [ ] stubs landed -> ff-merge -> lay over -> commit steps
- [ ] suites, galleries (read every picture), live=True, acceptance, owncheck, report.md, doc_delta.md, needs.md, builder_report.json

## Findings (check what you rely on)
### Conflicts between the designs and how they are settled
- Seats: tile.g.sc = the generator's cells (x -6 facing +x, x +6 facing -x); CLIENT's +-5.6 is wrong. The model must stay inside LAYOUT's fp: local x -6..6, y 0..3, z -1..1 cells
  (CLIENT 6.26 draws bladders at z 1.8 and the valve at z -1.6: pull them in). Stand at local (0,0,-2). They stand 12 m apart: the row's social range must be 13.0 or the pair never hears each other.
- foul: CONTROLS' alarm (found +0.05) wins over ECONOMY's 0.1. The CLIENT service point `valve` = the row's chore `restart`; the `water` Drone chore is dropped.
- tone is INSIDE the output formula (Kind.eco_units): never in `mult` (mult = ("rhythm",) only). eco_units returns the units, the settle makes the water; the kind must not put it itself.
### The pair
- alloc.PAIR_KINDS has "yoke": pairs() by bond x mean tone, entry tie >= 0.5 or kin; paired_ok refuses defy_with pairs.
- report defiance as dev["proc"]["defy"] = {"pair": [a, b], "s": clock seconds, "shift": alloc.shift_n(now)}; when s >= GAME_HOUR (50 clock s) in the current shift the Cantor notes both ways,
  asks "parted" for both and sets defy["parted"] = now. Alternative: cantor.parted(H, hive, a, b, now).
- Kind.scores() gets no device and no partner: stash the partner's state in cm from Kind.feel (runs before scores; the first mode is picked before any feel).
### Framework
- a kind's row needs harsh = {"lock": "down", ...}: _act_kept puts back any st key a CARE verb raises unless declared; `level` raises lock.
- `free` with a precondition (the beam level) needs a per-slot release Seq ending in `free` (I-OUT).
- monitor: freeing one must leave the partner at a level beam (no exposure of ANY occupied place may rise by a player's act).
- U8: bg + work in one 1200 s step = 1200 one-second steps within 0.01 on med, st, proc numbers, trays, made: all easing in closed form.
- cd is in clock seconds (60 clock s = 1.2 game hours; 1 gh = 50 clock s).
- P.span_s, P.logged, P.first_name exist only in fp/wp21b (not in factory-next yet): guard or use own helpers.
### Browser
- parts() geometry is merged with `merge` (position/normal/uv only: aT/aW/aK are dropped); SKIN/BREATHE/fluid geometry must be made in build() with mergeX.
- hero budget 14 draws near / 4 far / 30k tris; the plan's row says 8 near / 3 far / 14k; FAR_TRIS 0.4.
- figure: chest top ~1.24 m for a woman of 1.65 m; her body sinks only a few cm with bent knees while the beam's end travels +-0.2 m: the bar on her shoulders needs an articulated link to the beam.
