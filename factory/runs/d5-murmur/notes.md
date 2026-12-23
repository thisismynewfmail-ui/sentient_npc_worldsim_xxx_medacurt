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

## Settled in the last minutes (read in the code)
- Frame, devices.js:2754-2784: `yaw = -f * PI/2`, world x = ox + lx cos + lz sin, world z = oz - lx sin + lz cos. Facing WEST (f 3): local -z = world -x, local +x = world -z. So the alcove's second cell IS local x = -1, her left; the geometry above holds.
- `economy.sabotage(..., arg)`: arg is the deck 1..3 (`_deck_arg`, economy.py:3604); the hold it appends has `deck` 0..2, `line`, `dev`, `eff`, `until` None until `mend`. The calm line is `hive["eco"]["line"]["calm"]`, a list of three.
- Panel sources: `line.calm` or `line.calm@deck` (the device's OWN deck) only (panel.py:~859). Three bars, one a deck, need `fn:` sources from `vals()` (calm1, calm2, calm3).
- `body_at` default = anchor + (0.5, 0.0625, 0.5), facing f: a seated kind overrides it; `seats` in the kind's JS is the same point in the local frame (v1's loom 0.625, memory 0.5). CLIENT's row says [0, 0.46, 0.05, 0].

## The drafts, exactly how far each got (09:51)
- `draft/sentient/hollow/kspec/murmur.py`: passes kindspec's `_K` as a stub AND with live=True (strict): `work/check_row.py`. That checks form, not sense. Mind numbers (gaps, emotions) and the modes `listen`, `rest` are mine, not the design's.
- `draft/sentient/hollow/dev_murmur.py`: loads in memory against the package; `table()` builds and `panel.compile_controls` accepts it (`work/try_draft.py`): verbs cowl cut free ov_open ov_push rest water. It is not attached yet: `Murmur.controls = table()`.
  The phrase clock alone was run: 1200 one-second steps = one 1200 s step (150 phrases), gaps 6.1-9.6 s.
  NOT RUN AT ALL: tick, bg, work, reconcile, every do_*, vals, exposure, scores. No bed, no world, no panel was driven.
  Missing or false on purpose: `heard()` always returns False (listeners get nothing yet: fear, hope, `calm_b`, rumours); `held_s` is 0.0; `hope` log never written; no exit_t, amb, body_at. CONTROLS' panel is far richer than this table: it is the skeleton, not the vast panel.
  Unsure: how her passing state is fetched (`CM._cm(n)`), the keys of `scores`' context c, `sm["thirst"]`, CALM_WANT .35 (a guess).
- `draft/sentient/hollow/klines/murmur.py`: 17 keys, 71 pairs; `work/check_lines.py` (my own copy of the rules) finds no fault. The real loaders were NOT run on it, nor the DONE/LOG key forms.
- `draft/web/js/hollow/pose_murmur.js`: from the handbook's rules; never imported or run (`check_pose.py` is the first thing to do).
- Not begun: tests/kinds/murmur.py, kind_murmur.js, docs page.
- `work/show_stub.py`, `check_row.py <worktree> <row>`, `check_lines.py <klines>`, `try_draft.py <worktree> <draft root>`: read-only helpers, in memory.
