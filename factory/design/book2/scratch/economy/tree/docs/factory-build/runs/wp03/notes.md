# WP-03 builder notes (third builder, resumed 2026-12-17) - for the next builder if this one is cut off

State at start: fp/wp03 = 93104c4 (WIP of builder 1: kindspec.py, kspec/*, test, fixture, pin, dump tool), the suite
green (0 fails, ~1 s). Builders 2 and 3 audited and committed nothing.

## The audit of the ~15 kind-naming sites at 2ace123 (what each uses today -> where the rows carry it)

| site | value today | row / accessor | checked by |
|---|---|---|---|
| manager._prefill fav | hard tuple per doctrine | V1["fav"], prefill_fav(d, 1) | v1_tables |
| manager.first_station | hush<0.3 cradle; doctrine lists; failing RECOVERY | V1["first"], first_order_v1 | v1_tables |
| manager._hive_beat | dynamo 0.35/walker; organ 0.25+0.15/voice | makes power/reach; kinds_making | NEW: beat check vs fixture |
| cantor.DOCTRINE_WANTS | tuples | V1["wants"] | v1_tables |
| cantor._stock (devices) | if/elif chain | exit rows | v1_tables (6000 women) |
| cantor._stock (pens) | failing -> (cradle,), else wants(berth) | NEW mend_kinds | NEW |
| cantor._staff | dynamo/loom wants | V1["staff"] | v1_tables |
| cantor._rested | limits; sources berth, cradle; berth first | REST_MARKS["staff"]; NEW store_kinds + mend_kinds | NEW |
| gallery._rested / _stock | limits; source berth (or pen) | V1["show"]; NEW store_kinds | NEW |
| cantor._order | (loom, dynamo, vine) | CROWNED + feeders | v1_tables |
| holds._work_devs | wheel first under 0.6 | crown_order | v1_tables |
| holds._task_ok/_assign/_serve | vine task, hunger/thirst > 0.6 | NEW kinds_with_hook("serve") | NEW |
| devices CROWNED, RECOVERY, update_held flags | names | CROWNED, recovery_for, flags | v1_tables |
| devices unconscious anim | pose in (berth, cradle, beam) -> idle | NEW flags()["lies"] | NEW |
| devices vine feeding | kind == vine | kinds_with_hook("serve") | NEW |
| alien_mind._wright jobs | frame restart / cocoon crack / loom collect / dynamo unjam, weights | chores (when, w, dur) | NEW vs fixture |
| alien_mind._drone collect | 0.8 + 0.3 tend | NEW ChoreSpec "score" per caste | NEW |
| alien_mind._wright inspect | all but rest, nexus | NEW V1["inspect_skip"] | NEW |
| alien_actions HollowTend | durations, anim, hooks | chores dur/anim/fn, hooks | NEW hook scan |
| HollowLead/_bg_orders fallback | first_station | fallback_for(gen=1) == first_order_v1 (FIX: was condition-aware in gen 1) | NEW |
| captive_mind tables | KIND_MODES, LINE_KIND, PAINS, P_DEVICE, _will, SPEC hold.m | mind rows (+ NEW hm) | todays_values |
| captive_lines keys | | mind.lines | todays_values |
| blocks | ids 471-484 | block rows, pin | block_pin |

Decided values (not today's; boundaries override): echo/maw/memory describe+touches, echo posture seated (flags sitting).

## Steps (commit each)
1. fallback_for gen 1 exact; first-station gate no-op test.
2. accessors for the uncovered sites + fixture pure functions + tests.
3. ChoreSpec score per caste; wright/drone v1 jobs vs fixture.
4. MindSpec hm for v1 rows vs SPEC/HM_OVER.
5. dump tool: refuse any git working tree; trailing slash.
6. report.md, doc_delta.md, owncheck.

## Progress (third builder)
* 95526e6 fallback_for gen 1 exact (+ tests). d03cda9 the other sites' accessors + fixture pure functions + tests
  (incl. ChoreSpec score, JSON-strict ==). 096bf54 v1 hm. 36eed1a dump tool refuses any git tree. (next) field() gen
  required.
* Mutations: scratch out/wp03/mutations.py, 25 of 25 as expected.
* Simulations: the suite green with WP-08's WIP files overlaid (out/wp03/sim_wp08) and on factory + WP-03
  (out/wp03/sim_factory; the words suite green too). git merge-tree: merges cleanly into factory.
* Interpretations to report: frame's v2 'collect (gems, the v1 belt)' = the v1 belt path (no tray/chore added);
  kspec/memory.py has no later owner (WP-13 syncs only echo, maw) - the row holds the decided values.
* Remaining: docstring API list, report.md, doc_delta.md, final owncheck.

## DONE (third builder, 2026-12-18)
All steps committed and signed (93104c4 .. 461a565, 11 commits); suite green (0 failures, ~1.2-1.6 s, seeds 20261214,
7, 99991); mutations 25/25; owncheck CLEAN (20 files); merge-tree clean into factory; report.md and doc_delta.md
written. Nothing left for a next builder but the verifier's findings.

## REPAIR ROUND (after the verifier's FAIL, verdict.md; started 2026-12-18 00:35)
Probe of every finding: out/wp03/repair/probe.py (run with hrun from the worktree root; 20 FAIL before the repair).
* 611aa02 finding 1 (MUST): maw row = WP-08's band text and touches (fp/wp08 6e198b6 dev_basic.Maw), no v2 describe;
  test accessors: field() on the loom's makes / frame's exits, the Maw's band in both gens, field() needs gen.
* next: finding 2 (echo/memory rows = WP-08's text too; the decided guard exact), 3 (deck_index OverflowError),
  4 (take:<item>:n), 5 (crown_order falsy power; gallery bone 0 as v1's `or 1.0`), 6 (kinds_making/flow_graph gen;
  field() docstring), then the suite, mutations, owncheck, report.md.
* d7b893c finding 2: the decided guard exact (DECIDED_TOUCH / NAMES / NEVER, both gens); echo + memory rows = WP-08's
  text and touches (memory: + forearms 0.1). The verifier's v_mutations.py: its 3 missed decided defects now caught.
* fa64227 finding 3: deck_index catches OverflowError (+ 13-deck check, fuzz draws inf/nan decks); v_dsl_fuzz 0/0.
* ae581bd finding 4: take:<item>:n accepted (every unit ready); EFFECTS_2_2 (54 keys) all accepted; v_effects 89/0.
* next: finding 5 (crown_order `or 0.0`; V1["show"] bone 0 = v1's `or 1.0`), 6 (gen defaults, field() docstring).
* 848f74b finding 5: crown_order float(power or 0.0); V1["show"] bone clause {"any": bone > 0.8, bone == 0} (v1's
  `or 1.0`), shim gone, _rand_med draws bone 0.
* 06b498e finding 6: kinds_making(res, gen) / flow_graph(tier, *, gen) required; field() docstring; loom makes == PARTS.
* probe: 0 FAIL (20 before). Next: full acceptance (seeds), mutations.py, dump tool, clean import, overlays (factory,
  WP-08 6e198b6), words suite, owncheck, report.md.
* b540b7c crown_order docstring wording.
## REPAIR DONE (2026-12-18 00:50)
7 signed commits 611aa02..b540b7c on top of 461a565; probe 0 FAIL (20 before); suite 340 ok / 0 FAIL / 1.0 s on six
seeds; mutations2 45/45; v_dsl_fuzz 60,000 / 0 differ / 0 raised; v_effects 89/0; dump tool ok + refusals; overlays
factory, factory+WP-08 6e198b6 (decided rows == modules), factory-gen 6507ec4 all green (registry, words, lines, safety
--unit); merge-tree clean; owncheck CLEAN (20). report.md has the repair-round table; doc_delta.md row 1 updated.
