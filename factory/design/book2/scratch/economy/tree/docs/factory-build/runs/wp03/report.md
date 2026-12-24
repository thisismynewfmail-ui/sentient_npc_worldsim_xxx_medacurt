# WP-03 KindSpec core (REG, I-A) - builder's report (with the repair round after the verifier's FAIL)

Branch `fp/wp03` (worktree `.claude/worktrees/fp-wp03`), base `2ace123`. Third builder: resumed from the WIP commit
`93104c4` (builder 1's kindspec.py, the 14 rows, the test, the R-11 fixture, the id pin, the dump tool); builders 2 and
3 had audited and committed nothing. I reviewed that work line by line against the plan, the integration contract and
today's code, kept it (it was sound), and finished the audit the coordinator asked for: every value the kind-naming
sites use today, compared with the rows.

## Repair round (after the verifier's FAIL, `verdict.md`)

The verifier's six findings were each confirmed before anything was changed: `out/wp03/repair/probe.py` (scratch, run
through hrun from the worktree root) has one or more checks per finding and showed **20 FAIL** on `461a565`
(`logs/003707_23056_probe.log`); after the repair it shows **0 FAIL** (`logs/004505_28605_probe.log`). Every fix is at
the root, on `fp/wp03`, with a check in `tests/test_hollow_registry.py` that fails on the old code and passes on the new
(shown by running the new suite with the old `kindspec.py` stashed: `logs/004119_25821_*`, `004225_26739_*`,
`004314_27289_*`).

| # | finding (verifier) | confirmed by | fix | commit | proof |
|---|---|---|---|---|---|
| 1 | MUST: the Maw's v1 row gave her a painless glyph on her hand; decisions.md and errata D-5 decide a removable band, never a mark | decisions.md "The v1 Maw: a removable band, never a burned mark"; errata D-5 (overrides integration F-13's glyph); WP-08's module bands her in v1 too | the row's describe and touches are WP-08's `dev_basic.Maw`, word for word (`fp/wp08` `6e198b6`: her pockets into the tray, a pale light, a band of black chitin round her left wrist; hands 0.2 / 0.15); no `v2.describe` (both generators band her); the docstring cites the decision; the accessor check shows `field()` on fields that really differ (the loom's part split, the frame's exits) | `611aa02` | the suite with the old row (`461a565`'s maw.py) fails on exactly the Maw's two checks - the decided guard ('glyph', 'pain', no 'band') and the accessor's band (`logs/004919_31337_*`); probe 1: 3 FAIL -> ok |
| 2 | SHOULD: the decided-values guard was weaker than the decisions | `verify/v_mutations.py`: memory head pain 0.2, echo head pain 0.15 and a "seared glyph" Maw all passed | `DECIDED_TOUCH` / `DECIDED_NAMES` / `DECIDED_NEVER`, both generators: every decided touch a `pressure` on the decided parts (echo head <= 0.1; Maw hands <= 0.2; memory head and forearms <= 0.1), at least one; each describe names what was decided (seated + jaw; pockets + band; filaments + hair) and none of 24 removed words (kneel, throat, mouth, feeler, strip, grab, burn, brand, sear, scar, mark, glyph, needle, bleed, pain ...); the echo seated in both. The echo and memory rows now carry WP-08's text and touches word for word too (WP-08's report asks for it; the memory loom's forearms on the rests at 0.1) | `d7b893c` | the verifier's probe: its 3 missed defects caught; probe 2: 19 checks ok (today's 2ace123 text and touches for all three, the old glyph row, a v2-only override, forearm 0.2, hands 0.25, a neck touch, no touch, the echo standing) |
| 3 | SHOULD: `deck_index` raised OverflowError on an infinite deck | `K.test([["hive.pw","<",0.5]], ctx(dev={"deck": inf}))` raised; 75 of the verifier's 60,000 fuzzed rules raised | `except (TypeError, ValueError, OverflowError)`: an infinite deck reads deck 1, as a missing deck, a word or NaN | `fa64227` | a 13-deck check (1-3, out of range, missing, a word, True, NaN, both infinities, an overflowed float; hive.pw, hive.band, hive.line.*; test and compile_rule) and the equality fuzz drawing inf/NaN decks both fail on the old code; `verify/v_dsl_fuzz.py`: 60,000 rules, 0 differ, **0 raised** (75 before) |
| 4 | SHOULD: `check_effect` refused `take:<item>:n` (integration 2.2: the Thorn's and Bellows' vials, the Galvanic's tap) | `verify/v_effects.py`: 86 accepted, 3 refused | `take:<item>:n` = every unit ready, up to the verb's own limit (CONTROLS' `does`); a count stays a whole number >= 1; `N`, 0, -1, 1.5, an empty or upper-case item, a missing or an extra part still refused | `ae581bd` | `EFFECTS_2_2` (every one of the 54 distinct keys of 2.2's last column) all accepted - fails on the old code; 8 malformed take keys refused; `v_effects.py`: **89 accepted, 0 refused** |
| 5 | SHOULD: two inputs not exactly v1, one hidden by a test shim | `crown_order(None)` and `crown_order("")` gave the looms first, v1 the wheel; the show mark read bone 0 as not rested, v1's `float(bone or 1.0)` as whole | `crown_order` reads `float(power or 0.0)` (a hive without a power: v1's `hive.get("power", 1.0)`, not low); `V1["show"]`'s bone clause is `{"any": [bone > 0.8, bone == 0]}` - v1's `or 1.0`, unreachable (bone is 0.6..1) but exact; the shim is gone | `848f74b`, `b540b7c` (docstring wording) | 215 powers (None, False, True, "", numeric words, -0.0, NaN, inf, 200 draws) and 4027 women (`_rand_med` draws bone 0; 27 built at bone 0, 0.0, -0.0, None, False, "") equal the fixture - both fail on the old code |
| 6 | NIT: generator defaults inconsistent; `field()`'s docstring wrong about makes | `kinds_making(res, gen=2)`, `flow_graph(gen=2)` against every other accessor's 1; the beat reads makes.power/reach in v1 and the loom's base makes are v1's shares | `kinds_making(res, gen)` and `flow_graph(tier, *, gen)` have no default (as `field()`); `flow_graph` keeps only the kinds a hive of that generator builds; `field()`'s docstring says what a v1 hive reads of makes (the beat's power and reach, the loom's part shares, the frame's gems and lumen, the cocoon's geodes, the memory loom's knowledge, the echo's voices) and that eats, stores, heat, mult, tray and the rest of makes hold the factory's value | `06b498e` | both calls without a generator raise TypeError (checked); the loom's v1 makes == `dev_loom.PARTS`' shares (checked; unchecked before) |

Re-run after the repair (every command through hrun):
* `tests/test_hollow_registry.py` on `fp/wp03` with seeds 20261214, 7, 99991, 4242, 31337, 1: rc 0, **0 failures, 340
  ok lines, 1.0 s** each (`logs/004553_*` .. `004559_*`).
* Mutations: `out/wp03/repair/mutations2.py` = the builder's 22 defects + 16 new ones for the six findings (the old
  glyph describe, a v2-only mark, five decided-touch defects, a seared describe, the old `deck_index` in the DSL and in
  the fuzz, `check_effect` refusing `:n`, the old `crown_order`, the show mark without the bone clause, `kinds_making`
  defaulting to 2, the loom's v1 makes the v2 split) + 7 baselines: **45 of 45 as expected** (`logs/004543_29020_*`).
  The verifier's `verify/v_mutations.py` (`logs/004005_25284_*`): its three missed decided defects now caught; the four
  it still lists as missed (the berth's temperature band and care flag, the frame's tile step and fit) are fields no v1
  site reads - the v2 allocator's care and fit, CLIENT 6.0b's tile steps, the per-kind band (v1's halls clamp every
  held woman to 35.9-37.7 C with their own constant, which every row's band equals).
* `tools/dump_kindspec.py --out out/wp03/repair/kindspec.json`: rc 0, valid JSON, 14 kinds, 14 live, the Maw's band and
  no `v2.describe`; `--out` in this worktree and in the main checkout: rc 2, nothing written.
* Overlays (plain exports, no worktree): `factory` `e814499` + WP-03: registry (seed 777), `test_hollow_words.py`
  (49 server files, kspec included), `test_hollow_lines.py`, `test_hollow_safety.py --unit` (ALL OK, 100): all rc 0,
  0 FAIL. `factory` + WP-08 `6e198b6` + WP-03: the same four, all rc 0, 0 FAIL, and the three decided rows equal WP-08's
  modules exactly in both generators (`out/wp03/repair/decided_eq.py`: the DECIDED exemption hides nothing once WP-08
  is in). `factory-gen` `6507ec4` + WP-03: registry (seed 2024) rc 0. No file of WP-03 is touched by factory, WP-08 or
  factory-gen; `git merge-tree` into `factory` and with `fp/wp08`: clean.
* `owncheck.py --base 2ace123 --head fp/wp03`: **CLEAN (20 files)**; the worktree clean, no `.pyc`.

## Commits (all signed; `git cat-file -p <sha> | grep gpgsig` checked after each)

| sha | what |
|---|---|
| `93104c4` | WIP: builder 1's files as they stood (kindspec.py ~1500 lines, kspec/ 14 rows, the suite, the fixture, the pin, the tool) |
| `95526e6` | `fallback_for` in a v1 hive is exactly `first_station`'s order (it was condition-aware in gen 1: a v1 behaviour change) |
| `d03cda9` | the rest of the kind-naming sites read from the rows, each proved against a verbatim pure copy in the fixture; ChoreSpec per-caste `score`; JSON-strict `==` |
| `096bf54` | the v1 rows' MindSpec carries `hm` (the hold.m each internal mode shows: captive_mind.SPEC / HM_OVER) |
| `36eed1a` | `dump_kindspec.py` refuses any git working tree (the main checkout above a worktree too); a trailing separator is a directory |
| `23e1eaf` | `field(k, name, gen)`: the generator required (it defaulted to 2, every other accessor to 1) |
| `442dc37` | the module's API list; a `place` / `counts` field refused (counts live in hive2/table.py) |
| `0ccfa8e` | `compile_rule` refuses a malformed rule with a ValueError (was IndexError/TypeError); `kinds_making(res, gen=2)` (made `kinds_making(res, gen)` in `06b498e`) |
| `0e91261` | a v1 row's line keys are in captive_lines' LINES and THOUGHTS both (R-6) |
| `276bb28` | the dump tool's refusals checked in-process; the suite ~1.2 s |
| `461a565` | `flags()` reads `crowned` by generator, like the posture |
| `611aa02` | repair, finding 1: the Sorting Maw bands her in every hive, v1 included (decisions.md, errata D-5) |
| `d7b893c` | repair, finding 2: the decided echo, maw and memory rows checked against the decisions exactly; the echo and memory rows WP-08's text |
| `fa64227` | repair, finding 3: `deck_index` reads an infinite deck as deck 1 instead of raising OverflowError |
| `ae581bd` | repair, finding 4: `check_effect` accepts `take:<item>:n`, as integration 2.2 writes for three loot verbs |
| `848f74b` | repair, finding 5: `crown_order` and the gallery's mark read a falsy value as v1 does; the test shim gone |
| `06b498e` | repair, finding 6: `kinds_making` and `flow_graph` need the hive's generator; `field()` says what a v1 hive reads of makes |
| `b540b7c` | repair: `crown_order`'s docstring wording (no behaviour change) |

## Acceptance (plan WP-03), every command through `hrun` from the worktree root

| check | command | result |
|---|---|---|
| R-3 on the 14 (strict, live), the lenient stub mode | `hrun wp03 light 120 tests/test_hollow_registry.py` | rc 0, **0 failures, 340 ok lines, 1.0 s** (seeds 20261214, 7, 99991, 4242, 31337, 1; after the repair) |
| the validator refuses: unknown field, DSL path, op, resource, verb class outside VERB_CLASSES + ("hive",), unknown effect key, conscious_floor 0.2 / NaN, slots != len(pose), a place/counts field, a v2 override where it may not be, a stub missing st/pose, a live factory kind without its alien name, a chore score for a caste it does not name | (same suite, `validator_refusals`) | all refused, each naming the field |
| `compile_rule(rule)(ctx) == test(rule, ctx)` on 2,000 seeded rules and contexts, the same random draws | (same, `compiled_equals_test`) | 0 differ (777 / 706 / 815 hold for the three seeds; 0.16-0.27 s) |
| the 485-id pin (audit 3.2) | (same, `block_pin`) | ids 0..484 by name unchanged; the 14 anchors 471-484 = the rows' id, label, shape, rgb, light |
| R-12: `tools/dump_kindspec.py --out <scratch>/kindspec.json` round-trips | (same, `dump_roundtrip`) + `hrun wp03 light 60 tools/dump_kindspec.py --out .../out/wp03/kindspec.json` | valid JSON equal to `dump()`; 14 kinds, 14 live |
| the tool refuses a path inside the repository | (same) + by hand `--out /home/user/sentient_npc_worldsim_xxx_medacurt/kindspec_should_not_exist.json` | exit 2, nothing written (the main checkout above the worktree refused too) |
| a clean interpreter imports `kindspec` and loads nothing of the game but `kspec` | (same, `clean_import`) | 18 modules: sentient, sentient.hollow, kindspec, kspec, the 14 rows |
| < 3 s | (same) | 1.0 s |
| ownership | `owncheck.py --repo <wt> --base 2ace123 --head fp/wp03 --allow runs/wp03/allow.txt` | CLEAN (20 files) |
| merges into `factory` | `git merge-tree --write-tree factory fp/wp03` | clean |

Extra evidence (scratch, not in the repository):
* **Mutations** (`out/wp03/mutations.py`, run through hrun; after the repair `out/wp03/repair/mutations2.py`, 45 of 45
  - see the repair round): 22 injected defects, each caught; 3 baselines clean - **25 of
  25 as expected** (frame's mark 0.56, the berth's roll order, the cradle without its hush mark, DOCTRINE_WANTS
  de-duplicated, `<=` compiled as `<`, the waiver ignored, a body clause out of the world, any effect accepted,
  conscious_floor unchecked, the loom's exertion, CROWNED without the dynamo, the berth's recovery prio, the Drone's
  score dropped, `==` loose for bools, fallback_for(gen 1) condition-aware, the berth not a store, the dais a machine,
  the berth seated, the organ's reach 0.2, the frame's restart at power > 0.1, the organ's weep shown as despair, the
  vine without its bowl hook).
* **WP-08 overlay**: this branch with WP-08's WIP files (`fp/wp08` `eecda3b`: dev_basic echo/maw/memory, dev_maw,
  dev_memory, dev_echo, captive_lines, captive_mind, ...) laid over it - the suite **green** (`out/wp03/sim_wp08.log`):
  WP-08's merge will not turn this quick suite red.
* **factory + WP-03** (`factory` = 2ace123 + WP-01 + WP-07, this branch's 20 files laid over): `test_hollow_registry.py`
  green and WP-01's `test_hollow_words.py` **green** over the new rows (`out/wp03/sim_factory.log`, `sim_words.log`).
* The fixture's frozen copies equal today's functions (AST diff, `out/wp03/difffix.py`, `difffix2.py`): `_free_dev`,
  `_orders`, `_stock`, `_staff`, `_rested`, `DOCTRINE_WANTS` identical; `_order`, `first_station`, `_prefill` identical
  modulo `self -> H` and the absolute imports.

No pictures: this package draws nothing.

## The audit: every kind-naming site at 2ace123 against the rows

Each row of this table is a check in `tests/test_hollow_registry.py` against a verbatim copy in
`tests/fixtures/cantor_v1.py` (frozen) or against the live module itself (today's values).

| site (file:line at 2ace123) | what it reads of a kind today | where the registry carries it | check (section) |
|---|---|---|---|
| `manager._prefill` (manager.py:498) | favourites per doctrine | `V1["fav"]`, `prefill_fav(d, 1)` | v1_tables |
| `manager.first_station` (:861-878) | failing -> RECOVERY; hush < 0.3 -> cradle; doctrine lists | `V1["first"]`, `V1["first_hush"] = (("cradle",), 0.3)`, `first_order_v1` | v1_tables (3000 women); the v1 entry gates of every first-station kind are None (ECONOMY 4.5's filter changes nothing) |
| `manager._hive_beat` (:1061-1089) | dynamo: 0.35 a walker on its feet (round(spin/0.25)), jam/broken nothing; organ: reach 0.25 + 0.15 a voice | `kinds_making("power"/"reach", 1)`, `makes.power` 0.35, `makes.reach` 0.15 | other_sites (4000 devices; voices 0-12) |
| `cantor.DOCTRINE_WANTS` (cantor.py:175) | tuples (duplicates kept) | `V1["wants"]`, `doctrine_wants(d, 1)` | v1_tables |
| `cantor._stock` devices (:212-262) | the if/elif chain, the berth's one roll | the 14 rows' `exit` + the failing rule + `resolve_to` | v1_tables (6000 women, same random draws; every branch reached) |
| `cantor._stock` pens (:269) | failing -> ("cradle",); else wants(berth) | `mend_kinds(1)`; `resolve_to(("@wants", "berth"))` | other_sites |
| `cantor._staff` (:274-293) | dynamo when power < 0.95 or lumen < 8; loom when labor or a 0.25 roll | `V1["staff"]`, `staff_v1` | v1_tables (3000 hives, same draws) |
| `cantor._rested` (:296-323) | limits; sources berth, cradle; score berth 0, cradle 1 | `REST_MARKS["staff"]` = the crowned kinds' entry gates; `staff_sources(1)` (stores, then menders) | v1_tables (4000), other_sites |
| `cantor._order` (:116-128) | crowned walks: loom, dynamo, vine | `CROWNED + kinds_with_hook("serve")` | v1_tables |
| `gallery._rested` (gallery.py:100) / `_stock` (:202) | limits; specimens from a berth (or a pen) | `V1["show"]` (bone 0 whole, as v1's `or 1.0`); `store_kinds(1)` | v1_tables (4027), other_sites |
| `holds._work_devs` (holds.py:1353) | looms first, the wheel first under power 0.6 | `crown_order(power)` (v1's `float(power or 0.0)`) | v1_tables (215 powers, falsy and junk ones included) |
| `holds._task_ok/_assign/_serve` (:1391-1460) | the vine task, the vine's serve | `kinds_with_hook("serve")` | other_sites |
| `devices.CROWNED` (devices.py:60), `RECOVERY` (:106) | names | `CROWNED`, `recovery_for(v, 1)` | v1_tables |
| `devices.Devices._update_held` flags (:1447) | sitting: loom, memory; working: loom, wheel | `flags(k)` from `body.posture` + `crowned` | v1_tables (echo excepted: decided seated) |
| `devices.Devices._update_held` faint anim (:1516) | idle in berth, cradle (and the beam) | `flags(k)["lies"]` (lying, curled) | other_sites |
| `devices.Devices._feed` (:1591) | the vine feeds a held woman | `kinds_with_hook("serve")` | other_sites |
| `alien_mind._wright` (alien_mind.py:501-548) | frame restart (st.on is False, occupied, power > 0.15, plasma < 0.5) 1.25; cocoon crack (ripe 0.95) 1.0; loom collect (tray > 0) 0.9; dynamo unjam (st.jam) 1.6; all x (0.6 + 0.6 tend) | the rows' `chores` (`when`, `w`), `chore_score` | other_sites (6000 devices, 641-705 jobs) |
| `alien_mind._skin_jobs` (:562) | 1.1 x (0.6 + 0.6 tend) | skinvat's `skin` chore, w 1.1 | other_sites |
| `alien_mind._drone` (:601-617) | a loom's tray: 0.8 + 0.3 tend | the loom's collect chore `score: {"drone": (0.8, 0.3)}` | other_sites |
| `alien_mind._wright` inspect (:552) | every device but rest, nexus | `V1["not_machines"]`, `machines(1)` | other_sites |
| `alien_actions.HollowTend` (alien_actions.py:2009, 2044) | restart 4, unjam 5, crack 6, collect 4, skin 10 s; the work anim | each v1 chore's `dur`, `anim` | other_sites |
| `alien_actions`/`alien_mind`/`holds` `kind_ext`/`ext` calls | 18 (kind or module, hook) pairs | the rows' `hooks` | other_sites (scanned from the sources: a subset check) |
| `HollowLead._route/_arrive/_maw/_stand` (:1515, 1701, 1735, 1758), `alien_mind._dest_for` (:422), `_bg_orders` (:1084) | `first_station` | `fallback_for(med, order, doctrine, gen=1, failing)` == first_order_v1 | v1_tables (2000 women and orders) |
| `HollowLead._arrive` (:1709) | "choir_store" for a berth | `store_kinds(1)` | other_sites |
| `captive_mind` (KIND_MODES :187, LINE_KIND :200, SPEC :142, HM_OVER :186, PAINS :969, P_DEVICE :1936, `_will` :1233) | modes, line prefix, hold.m, pains, persona, will flags | `mind` (`branch: "v1"`, modes, hm, line_kind, lines, pains, persona, will, readers, bg) | todays_values |
| `captive_lines` keys | `<kind>.<key>` lines and thoughts | `mind.lines` | todays_values (every key in LINES and THOUGHTS; measured: exactly captive_lines' keys) |
| `dev_basic` + `dev_*.py` class attributes | label, noun, describe, slots, pose, free_label, free_s, holds, capacity, draw, passage, verbs, harsh, touches, fed, warmth, exertion, stasis, conscious_floor, recovery, needs_power, med_drift, module, crowned, hooks, st0 keys | the rows | todays_values (+ 26 module constants: SESSION_ML, STOP_LOSS, FAINT_C, HALT_WAIT, LEACH, GROW_H, STRAIN_H, HOARSE_H, COLLAPSE, HUSH_UP, IN_CRADLE, READ_H, VOICE_H, BG_* ...) |
| `blocks.py` | the 14 anchor blocks | `block` | block_pin |
| `captive_mind._scar_note` (:1831) | every held kind counts | `distressing` (the 10 holding kinds True, fixtures False) | accessors (D8) |
| `hive_gen` v1 tables | counts per doctrine x size | **not in KindSpec** (hive2/table.py; `place`/`counts` refused) | validator_refusals |

Not registry data (stay as they are): the order target word `"maw"` (`cantor._orders`, `ufo.py:1352`, `alien_mind`
218/375/423/462/685/1070, `alien_actions` 1452-1534) is the intake protocol (`kinds_with_hook("intake")` names the
Maw); `manager` 398-400/454 read the plan's anchor keys `nexus`, `skinvat`, `rest` (LAYOUT 15); `devices.py:410`
"organ" is a body organ; `stamp.py:36` "vine" is a block shape.

## What I changed in builder 1's work, and why

1. **fallback_for (gen 1)** returned the condition-aware v2 order (the order's `fb`, the recovery kinds for her worst
   need first): an old hive's Keeper would have led a half-drained woman to a cradle instead of v1's first station. Now
   gen 1 returns `first_order_v1` exactly (the order unread); gen 2 keeps ECONOMY 4.5's rule, plus a failing body to the
   recovery kinds for her vital.
2. **The sites builder 1's tables did not cover** (the beat's makers, the pens, `_rested`'s sources, the gallery's and
   the Keeper's store, the feeders, the faint anim, the Wright's inspect, the Drone's score, HollowTend's seconds, the
   hooks) - accessors and checks above.
3. **The DSL's `==`** treated `0 == False` (Python): the frame's restart chore would open for `st.on = 0`, where v1 asks
   `st.get("on") is False`. `== != in "not in"` now compare as JSON (a bool equals only a bool); `is` stays truthiness.
   compile_rule and test agree (2000 seeded rules).
4. **ChoreSpec `score`** (optional, `{caste: (base, a tend)}`): v1's Drone scores a loom's tray 0.8 + 0.3 tend, not
   `w x (0.6 + 0.6 tend)`; `chore_score()` is the one formula for WP-23.
5. **MindSpec `hm` for the v1 rows** (from SPEC and HM_OVER), so the registry alone says which documented hold.m every
   live kind shows.
6. **field()**'s generator required; **kinds_making** by generator (required since the repair, with **flow_graph**'s); **compile_rule** ValueError for junk; the dump
   tool's refusal widened; the suite's speed kept.

## Deviations from the plan (with reasons)

* **The Echo Cistern, the Sorting Maw and the Memory Loom rows carry the decided `describe` and `touches` (and the
  echo's `posture` "seated"), not today's** - since the repair, WP-08's `dev_basic` text and touches word for word
  (`fp/wp08` `6e198b6`): the echo seated upright on a low bone seat with a plate at the side of her jaw (head 0.1); the
  Maw's band of black chitin round her left wrist in every hive, v1 included (hands 0.2 / 0.15); the memory loom's
  contact filaments on her hair (head 0.1, forearms on the rests 0.1). decisions.md (and its errata D-2, D-5, D-6) and
  the audit (A1, A2, D4, D5) forbid today's text (kneeling, a probe at the throat, feelers that "strip", a burned mark,
  glass needles), and the content boundaries override the plan; WP-08 changes the modules, WP-13 syncs (its
  `from_spec` makes the module read the row). The test checks these six fields against the decisions instead of the
  module, in both generators (the words each must and must not name; every touch a pressure on the decided parts, at
  most the decided amount), and the echo's `sitting` flag is the one v1 flag that changes (with WP-08's seat).
  Everything else of the 14 rows is today's, compared exactly.
* **Builder 1's base-row convention** kept and documented in `field()` (corrected in the repair): a row's own field is
  what a v1 hive reads, `v2` what a factory hive reads differently; of the economy's fields a v1 hive reads makes alone,
  and only what its code makes (the beat's power and reach, the loom's part shares, the frame's gems and lumen, the
  cocoon's geodes, the memory loom's knowledge, the echo's voices); eats, stores, heat, mult, tray and the rest of makes
  (the cradle's resin, the dynamo's heat, the vine's gel) hold the factory's value.
* **`kinds_making(res, gen)` and `flow_graph(tier, *, gen)` need the generator** (repair, finding 6): the plan's API
  writes `kinds_making(res)`. Its two callers (the beat in both generators, WP-30; the v2 economy, WP-05) must say which
  hive they read, as `field()`'s callers do - a call in the plan's form raises TypeError at once instead of reading the
  wrong generator.
* **`take:<item>:n`** (repair, finding 4) is accepted by the validator as integration 2.2 writes it: every unit ready,
  up to the verb's own limit. `ECO.take_loot` (WP-05/WP-15) must read it so.
* **`V1["show"]` keeps v1's `float(bone or 1.0)` quirk** (repair, finding 5): a bone of 0 reads as whole for the
  gallery's mark - unreachable (bone is 0.6..1), kept so the v1 gallery decides exactly as before, as the coordinator
  asked. Junk that is not a finite number (NaN, an infinity, a bool, a word) still reads as the path's documented
  default in every DSL comparison, where v1 compared it or raised.
* **Additions beyond the plan's API**: `kinds_with_hook`, `store_kinds`, `mend_kinds`, `staff_sources`, `machines`,
  `chore_score`, `first_order_v1`, `flags()["lies"]`, `V1["not_machines"]`, the ChoreSpec `score` key - each is a value
  a v1 site uses today that the rows did not carry (the coordinator's audit).

## Notes for the verifier

* Re-run `tests/test_hollow_registry.py [seed]` with new seeds; `out/wp03/mutations.py` (scratch) injects 22 defects
  in-process (run it with hrun from the worktree root).
* The rows are plain data importing nothing; `kindspec` imports nothing of the game (the clean-import check).
* The suite reads the live modules for today's values (todays_values, the hook scan): it is the sync test (R-2 for the
  14 in all but name) and goes red if a later package changes a v1 kind's attributes without its row.

## Notes for the coordinator from the repair round

* **The verifier's coordinator notes**, none of them WP-03's to change: (a) the Hush Cradle's "membrane chrysalis
  hanging on fleshy cords" and (b) the Choir Organ's "resonator at her throat" (neck pain 0.3) are today's text, copied
  faithfully into the rows; if WP-08 or the owner rewrites them, the rows must follow (the suite will say so) - they
  are among the 12 rows with no later owner (note 1). (c) The strict live mode refuses integration 3.1's canonical
  Orrery row until it adds `label`, `passage`, `free_label`, `free_s`, `med_drift` and `harsh`: tell the device
  packages (the stub validates). (d) Taken care of here: the memory row is WP-08's text now (note 1a). (e) The Maw's
  v1 line keys (`maw_feelers` ..., WP-08's `maw_search`, `maw_band`, `maw_through`) carry no `maw.` prefix and are not
  in the row's `mind.lines`: WP-24's dump-built `DEVICE_MODES` will not see them. (f) The loom's `tray` `{plates 4,
  silk 4, lumen 4}` allows 12 parts against ECONOMY 2.8's "parts 4 as v1" (in all): the schema has per-resource caps
  only; a closer (or WP-15) should add a total cap or split it.
* **The Galvanic's tap**: integration 2.2 writes `take:lumen_cell:n`, CONTROLS' verb says "a lumen cell" (one). The
  validator accepts both; D1's galvanic package should take CONTROLS' 1 unless the economy wants every cell ready.

## Notes for the coordinator (plan defects and open points)

1. **Ownership of the v1 rows after WP-03.** Appendix A gives `kspec/echo.py` and `kspec/maw.py` to WP-13 and nothing
   else: the other 12 v1 rows have no later owner. (a) `kspec/memory.py`: since the repair the row holds WP-08's
   Memory Loom text and touches word for word (`6e198b6`: "fine contact filaments", head 0.1 + both forearms 0.1), as
   the echo and maw rows do; if WP-08 changes them again before it merges, the DECIDED exemption hides the difference
   and WP-13's `from_spec` would make the module follow the row - give WP-13 `kspec/memory.py` too, so its sync covers
   all three. (b) WP-20 (F-14's st/proc split, CLIENT 6.0b tile keys) and WP-21 (v1 kinds' verbs,
   CONTROLS 4.4) will change v1 kinds' `st` and `verbs`; the rows must follow (the suite will say so): add the v1
   `kspec/<key>.py` files they touch to those packages' lists, or route those values through `compile_controls` /
   `from_spec`.
2. **The frame's v2 `collect` (integration 2.3: "collect (gems, the v1 belt)")** read as the v1 belt path (ECONOMY R2:
   its tray *is* the belt; R6's collect is for kinds with a tray): no tray and no collect chore in the frame's row.
   If WP-15 decides the frame needs a gem tray in v2, `kspec/frame.py` must be given to it (see 1).
3. `tests/test_hollow_lines.py`'s hand list `DEVICE_MODES` misses `organ.endure` (present in LINES and THOUGHTS, and in
   the organ's row): WP-24's switch to the dump closes it.
4. The dynamo's `resist` will flag is written by `captive_mind._will` but read by nothing in `dev_dynamo` (v1 as it
   is); the row says so (`reads`, no `readers`), so R-5's "every will flag has a reader" needs an exception or a reader
   (WP-24).
5. In the DSL a `body.*` clause is False out of the world (ECONOMY 4.3), so a v2 entry gate on `body.energy` (the
   loom's and dynamo's v2 rows) refuses every out-of-world woman unless the allocator passes her index's body summary
   as `ctx["body"]` (the getters read a dict body too) - for WP-06/WP-22.
