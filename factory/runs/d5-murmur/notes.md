# WP-D5.3 murmur - what the first builder found out (main machine, stopped ~09:53 UTC Dec 23)

STATE: nothing committed, worktree clean, no repo file changed. No suite, render or tool was run. Everything below was READ in the code at factory-next f43b66c (line numbers from there), not proven by a run,
unless it says so. `design.md` = the design and open questions; `needs.md` = faults in shared code; `draft/` = UNTESTED drafts (see the first line of each).
The client side is only half read: biomech.js in full; NOT read: bmat.js, kinds_common.js, devices.js (KIND v2), conduits.js, poses.js, standins.js, fx.js, kinds_works.js, the galleries.

## Where the package's rules are
plan.md WP-D5.3 + 2.0 | integration.md 2.1 row 22, 2.2, 2.3 | controls.md 4.2.10 (1757-1795) | client_arch.md 6.22 (1916-1936), pose 1003-1006, row 1285 | economy_minds.md R1-R4 (forearms line 964), 7.2, 7.5, 5.11 |
selection.md 4 | registry47_model.json 2445-2560 | runs/devkit/06_look.md 6.6 row "murmur": "a hood and one tall horn bent into the wall: a shepherd's crook; rings run up the horn with each phrase; violet #b69cff, hope gold".
Integration beats controls: `st.says` became `pr.says`; the `water` CHORE is dropped (the care verb stays).

## Conflicts between the design files, and my answer
- Entry: the model JSON's `mind.fear < 0.4 and med.hoarse < 0.3` can never hold out of the world (mind.* is False there). Planned:
  `[{"any": [[["mind.fear","<",0.4]], [["ah.t","==",0.0],["med.grade.nerve",">=",0.5],["held_h",">=",24.0]]]}, ["med.hoarse","<",0.3]]` - check with `kindspec.check_rule`.
- Hope: "calm x (1 - 0.6 hope)" (minds) against "-0.25 x hope of 0.4" (economy) = x (1 - 0.625 hope). One number: 0.625 (inside 5 % of both). Say it in `mind.reads` in the same form.
- "Halls restless -> replaced" cannot be an exit rule (no proc in the Cantor's snapshot): call `cantor.note(hive, nid, "restless_h", 1.0)` once per FULL game hour. Any `restless_h` note at once sets `ask = "replaced"`, so never note a fraction.
- Body warmth: 0.9 in ECONOMY R4 (line 964), 1.0 in the model JSON. Open; I would take the JSON (the tests read it).
- The horn: CLIENT 6.22 "a bone horn before her mouth" + the look handbook "one tall horn bent into the wall, a crook". Answer in design.md: one horn, bell 0.35-0.45 m before her, its neck to her left into the trunk, up and over into the wall.

## Geometry (hive2/deck2.py:269-274)
Alcove box (mx, z)-(mx+2, z+1), 3 high; anchor (mx+2, F2, z) facing WEST; stand (mx, F2, z); footprint [mx+1, F2, z, mx+2, F2+2, z+1]; `murmur` is in table.ALCOVE_KINDS.
Derived, VERIFY in devices.js: local -z = world -x, local +x = world -z, so the second cell is local x = -1 (her LEFT). Room: x -1.5..0.5, y 0..3, z -1.5..0.5; stand cell z = -2. Wall 0.5 m behind her and 0.5 m to her right.
Against the look handbook's room table (2.5): long hair reaches z +.35...46 behind her, a long skirt +.28...36, upper arms x +-.47...62: the 0.5 m to the right wall and to the back wall is TIGHT at 1.92 m.
Consider seating her a little forward/left (then `body_at`, `seats` and the pose must be one number), or keep every part of the cowl above y .38 behind her and beyond x +-.62.
Feet hang .20-.35 m on a .46 seat: a foot rail. The anchor block is a `stool`: cover it with the grown seat.

## Clock and determinism
GAME_HOUR 50 clock s, GAME_DAY 1200. Real s = `H.s.tick_n * 0.05`. `end_t` only through `devices.lower_end`. U8: one 1200 s step must equal 1200 one-second steps within 0.01 on med, st, proc numbers: hence the closed-form phrase clock (design.md).

## Server traps
- `st` keys are exactly ph, hope, cut (U1). Snapshot's own hold fields k m sg sa ey at f s: never reuse. The framework does NOT enforce the row's `stops`: the kind must.
- `eco_units` must itself return 0 when resting / hoarse >= 0.6 / failing / not running. `eco_reach`: always return [1, 2, 3] (`[]` means her own deck); the held-off decks are skipped by lines_settle (smoothed over 60 s).
- `Kind.do_<verb>(H, hive, dev, place, arg, by, conn)` runs BEFORE the effect. None/True/Done = done, False = nothing changed, str = why. For `on="device"` verbs `slot` is None and `c.nid` None in `when`: use `c.dev["occ"][0]`.
- `_act_kept`: a care verb may not RAISE any `st` value; info/cosmetic may change nothing in `st`. The monotone monitor refuses any act that raises an exposure, starts a procedure flag, delays end_t or worsens her body.
- `free` needs a `when` and a per-slot release Seq that ends in `free`. A `procedure` needs exposure keys. Presets: only the kind's own cosmetic keys. Labels <= 40, tips <= 140, spec <= 16384 B, live <= 1536 B.
- `panel_math.IN["murmur"] = {"hoarse_rate": (0.08, 0.0, 0.5), "resting": FLAG}` (load = rate/0.06, x0 resting; no projection): inputs by name from `toll={}` or `vals()`. Never copy the formula.
- Generic chore `service` (wright; p_low, sab, or svc_h >= 48) exists because there is a sabotage verb. In fp/wp23 `_service` calls the kind's own `service(self, H, hive, dev, by, now)` first (args by name), then `ALARM.found`, `ECO.mend`.
- `amb.adds` runs `Kind.amb(...)` only for the device's own deck; for the others use `ambient.record(H, hive, deck=d)`. `murmur` is a KEEP key: clear it yourself when she stops.
- Will flags only through `kindspec.will(ah, flag, bg)`, one call site a flag (ah None out of the world gives the constant: 0.1 and 0.1).
- Give the `speak` and `hope` mode rows a line gap of None if the kind says the words itself, or the mind adds a second line over them.
- A "..." line counts as silence only in a mode named exactly `silence`. `calm_b` boosts only modes whose hold.m is `calm`.
- `social.learn(H, hive, nid, "help", ..., src=her)`: same k and cell refreshes one rumour; `_heard` itself gives +0.1 hope once and a thought.
- voice_q must read 1.0 for the runner's `rested` woman (no grade reads 0.5; fear 0.25; hoarse 0) or U-E's rate check (2 %) fails.
- Line rules: keys only `murmur.*` / `sight.murmur`; >= 4 unique (plain, strong) pairs a key, <= 110 chars; >= 3 thoughts; PERSONA one paragraph <= 1200; WORDS only for its own modes, <= 80; PAINS <= 110. Fields name rel full first town
  captor kin device job. Banned: intimate, lover(s), egg(s), womb, caul, breed-, fertil-, larva-, girl/lass/maiden, any "strip", childbirth phrases, wet/damp/soaked/dripping/clinging/sheen, daughter/son/child/baby/infant/offspring/mother.
- Best worked examples: `tests/test_hollow_minds2.py:76-233` (a whole mind + Kind), `dev_echo.py` (a kind that speaks for her), runs/devkit/demo/{economy,mind,panel,client,look}.
- `test_hollow_factory_client.py:138` expects ("murmur","stool","works","standard",1); budget 6 / 2 / 6k (client_arch.md:1285).
