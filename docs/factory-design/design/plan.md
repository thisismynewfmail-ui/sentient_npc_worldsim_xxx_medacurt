# The factory: the implementation plan (binding for every implementer, verifier and coordinator)

Owner: PLAN. Binding inputs, in order of precedence: `decisions.md` (the request, the content boundaries, the decisions,
the amendments) > `audit.md` (its required changes are applied here; section 9 traces every finding to a package and a
test) > `integration.md` (the reconciled contract) > the four designs (`layout.md` LAYOUT, `economy_minds.md` ECONOMY,
`controls.md` + `controls.json` CONTROLS, `client_arch.md` CLIENT) > `selection.md` / `selection.json` (the 33 kinds) >
`architecture_brief.md` and the maps. All in `/tmp/claude-0/s/700943689241/scratchpad/factory/design/` (the designs) and
`/tmp/claude-0/s/700943689241/scratchpad/factory/` (brief and maps). Where this plan and a design disagree on *how the
work is cut, owned, ordered, tested or merged*, this plan wins; it never changes *what* a design specifies except where
it applies an audit finding (section 9) or resolves file ownership (per-kind files, 0.3).

Repository state this plan was written against (read only): mainline `claude/bold-tesla-5qkxg2` at `a299dc3` (wave 0
merged at `732a5aa`, the design documents committed); `hollow-factory` at `7b8386b` (wave 0 repairs, six commits past
the merge); `factory-gen` at `b1c0d85` (`3b605a5` the v1 pin; `e28eeef` generator v2: `hive2/`, `compile_hive2`, the
Stamper queue, `test_hive_gen2.py`; `abdd9bc` the stamp queue's fixes and a plan renderer; `b1c0d85` new hives grow from
generator v2, the plan dispatched on `hive["gen"]`), its "part 2" in flight (route.py and legs - done -, the walkers'
call sites, the founding job, siting v2 and the F6 guard, deck-aware activation, the route and end-to-end tests).
Generator v2 is integrated, never redone (WP-02, WP-14).

Contents: 0 the plan in one page, the ground rules, the per-kind file layout - 1 the infrastructure work packages
(WP-01..WP-32) - 2 the device waves (D1..D6, one package per kind) - 3 the integration wave (WP-Z1..WP-Z7) - 4
verification, merge order, push cadence - 5 running constraints - 6 the schedule - 7 the coordinator's playbook - 8
risks - 9 audit traceability - 10 open decisions and defaults - appendices (A the hot-file lock order, B the
registry-stub inventory, C the run wrapper and the ownership check, D glossary).

---------------------------------------------------------------------------------------------------------------------

## 0. The plan in one page

* **Three stages.** (I) **Infrastructure**: 32 work packages in five overlapping phases I-A..I-E, ending at the
  infrastructure gate (WP-32). (D) **Device waves** D1..D6: one package per new kind (33), five or six kinds a wave,
  built in parallel by one agent each, then a wave closer and a wave verification. (Z) **Integration**: tuning with the
  harness, full-world tests, performance, the visual tour, docs, the full sweep.
* **Lanes** (who may run at the same time): DOC, GEN (factory-gen), REG (registry), PANEL, FRAME (the framework: the
  only lane that edits `devices.py`), ECON, MINDS, CLIENT. A package starts when its dependencies are merged into the
  trunk branch `factory` and an agent slot is free (at most six agents at once, section 5). Phases group packages for
  the mainline merge and push cadence; they are not start barriers.
* **The critical path**: wave 0 merged (M0) -> WP-08 v1 boundary fixes -> (factory-gen part 2 merged, MG1) -> WP-13
  registry sites -> WP-20 framework records and tile -> WP-21 panel v2 integration, guard v2, session clock, RX -> WP-28
  med v2 and the floor fuzz -> WP-30 wiring and world tests -> WP-31 registry stubs -> WP-32 gate -> D1 .. D6 -> Z.
  Everything else runs beside it.
* **Ownership.** Two packages running at once never edit the same file. Every kind's content lives in **its own files**
  (0.3); the shared registries (blocks, items, sigils, aggregators, the kindspec and klines lists, docs tables) are
  written **once, completely, by WP-31** with stubs for all 33 kinds, so a device package touches only its own seven
  files. Hot shared files (`devices.py`, `manager.py`, `hooks.py`, `captive_mind.py`, ...) have one fixed owner order
  (Appendix A). Docs that many packages would touch (`docs/hollow.md`, `docs/testing.md`, `docs/client.md`) are edited
  only by phase closers from per-package *doc deltas* (4.6).
* **Decision 12** (the brief's 7.3 pre-existing bugs fixed first): wave 0 fixed them (`0820196`, `9787d9c`, `881a014`,
  `3b15a18`, `6473044`, `2d241bc`, `cac23fd`, `d822fae`); the panel's rebuild on every refresh (7.3 #3) is retired by
  panel v2 (WP-12, WP-21).
* **The audit is applied** (3 BLOCKER, 11 MUST, 11 SHOULD, 6 NIT): the v1 boundary fixes and every framework rule land
  in the infrastructure before any new kind; the per-kind overrides are written into each device package (section 2);
  the traceability table is section 9.
* **Kinds come online by a `live` flag** in their registry row: a hive builds devices only of live kinds (non-live
  placements stay the empty, lined bays generator v2 already makes), every generic suite iterates
  `kindspec.live_kinds()`, and a package sets `live=True` only when its definition of done (2.0) holds.
* **Waves** (power and people-movers first): D1 the spine (inmost, lung, galvanic, stepmill, galley, throatway); D2 care
  (yoke, somnarium, palate, orchard, arbour, vigil); D3 the herd (carousel, tally, shelfward, carillon, lavage, drover);
  D4 the blood line (orrery, spinneret, thorn, bellows, bloom); D5 calm, nerve, spark (censer, consoler, murmur,
  ganglion, ignition); D6 minds and the Masks' craft (lattice, mimic, lexicon, mindseye, mirrorhands).
* **Verification**: every package and every infrastructure WP is verified by an adversarial verifier agent that is not
  its builder, on a fresh worktree, before it merges (4.1); every wave runs the wave gate (4.3) and the content-boundary
  checks (4.4) before `factory` is merged into `claude/bold-tesla-5qkxg2` and pushed (4.5-4.7).
* **Rough size** (section 6): about 200 agent-days with verification - infrastructure ~75 (the serial spine sets ~16-18
  days of wall time), the six device waves ~105 (~4-5 days a wave, pipelined), integration ~16 (~5-6 days) - seven to
  eight weeks of wall time at six agents.

### 0.1 Ground rules (every agent, every package)

1. Read, in this order, before touching code: this plan's section for your package; section 0.3 and section 4-5 of this
   plan; `decisions.md`; the audit findings section 9 maps to your package; the integration sections your package lists;
   the design sections your package lists. Read only what you need of the 200-250 KB designs (their tables of contents
   are reliable).
2. Work only in your own worktree on your own branch (4.5); edit only the files your package lists, plus new files under
   the paths it lists. A file you need that another package owns: stop and report to the coordinator (it is either a
   dependency you must wait for, or a plan defect).
3. Never write into the repository except through your edits and commits: no tool output, no logs, no caches. Python
   always `PYTHONDONTWRITEBYTECODE=1 python3 -B`; never commit a `.pyc` (5.2).
4. Heavy runs go through the run wrapper with its lane locks (5.3, Appendix C); light runs too, without the lock.
5. A package is done when its acceptance tests pass in your worktree **and** you have written
   `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/<package>/report.md` (commands, results, numbers, the pictures
   you read, deviations) and `doc_delta.md` (4.6). Then the verifier takes it.
6. The content boundaries (`decisions.md`) override everything, including this plan. If a design or this plan would make
   you break one, stop and report it.
7. Names: decks are integers 0-3; hall keys are LAYOUT's room keys; pose names CLIENT's; verbs CONTROLS'; chore jobs and
   resource keys ECONOMY's; tile state keys CLIENT 6.0b's (integration N-1..N-17). Never hardcode a block id: read
   `HOLLOW_DEVICE[kind]` (audit 3.2).
8. Commit messages end with the session's attribution lines (the coordinator passes them; today: `Co-Authored-By: Claude
   Opus 5.5 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx`).

### 0.2 Roles

| role | who | does |
|---|---|---|
| coordinator | the workflow script and its orchestrating agent | creates branches and worktrees, starts agents (at most six at once), runs the mechanical gates (Appendix C), merges packages into `factory`, applies doc deltas through the phase closer, merges `factory` into mainline and pushes after a verified wave |
| builder | one agent per package | implements the package in its worktree, runs its acceptance tests, writes `report.md` and `doc_delta.md` |
| verifier | one agent per package, never its builder | adversarial verification on a fresh worktree (4.1); writes `verdict.md` |
| closer | one agent per wave (`WP-Dn.Z`) and per infrastructure phase (light) | after the wave's packages merge: tuning within the wave's kinds, doc deltas applied, generated docs blocks pasted, small fixes the verifiers listed |
| wave verifier | one agent per wave | runs the wave gate (4.3) on the merged `factory` tip and reviews cross-kind behaviour |

### 0.3 The per-kind file layout (why a device package touches only its own files)

The designs put every kind's content into shared files (`kindspec.py`'s `SPECS`, `captive_lines.py`, `captive_mind.py`'s
tables, `poses.js`'s switch, CLIENT's `kinds_fold.js` and siblings, `panel_text.py`, docs tables). Six agents editing
those at once would collide. This plan keeps every behaviour the designs specify and moves only the **location** of
per-kind content into per-kind files that shared loaders read:

| content | the designs put it in | this plan puts it in (one file per kind) | read by (written once, by the WP named) |
|---|---|---|---|
| the KindSpec row (integration 3.1) | `kindspec.py` `SPECS["k"] = _K(...)` | `sentient/hollow/kspec/<key>.py`: `ROW = dict(...)` (plain data, imports nothing) | `kindspec.py` loads every row named in `kspec/__init__.py`'s `KINDS` tuple (WP-03 for the loader and the 14 v1 rows; WP-31 appends the 33) |
| the procedure, its hooks and its `controls = Controls(...)` table | `dev_<key>.py` | `sentient/hollow/dev_<key>.py` (unchanged; fixtures get their own: `dev_tally.py`, `dev_censer.py`, `dev_carillon.py`) | `devices.load_kinds` (imports every `dev_*.py`, as today) |
| captive text: lines, thoughts, persona (`P_DEVICE`), mode words (`WORDS`), pains words; panel text of the kind (`DONE[(kind, verb)]`, `LOG[(kind, key)]` templates) | `captive_lines.py`, `captive_mind.py`, `panel_text.py` | `sentient/hollow/klines/<key>.py`: `LINES`, `THOUGHTS`, `PERSONA`, `WORDS`, `PAINS`, `DONE`, `LOG` | `captive_lines` / `captive_mind` (WP-24 loader) and `panel_text` (WP-11 loader) merge every module named in `klines/__init__.py` |
| kind-specific test scenarios (U-sections beyond the generic ones) | per-wave group suites | `tests/kinds/<key>.py`: `checks(ctx) -> [(ok, what)]` | `tests/test_hollow_kind.py --kind <key>` (WP-31), which also runs the generic registry-driven suite |
| the browser kind (`KIND` v2 entry: model, `service`, `sound`, `reads`, `seats`, `demo`, cameras, `budget`, `onFx`, looks, clue drawing, `checks`) | `kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`, `kinds_every.js` | `web/js/hollow/kind_<key>.js` (`export default {...}`) | the four `kinds_*.js` files become aggregators (WP-18 creates them empty; WP-31 fills their imports) |
| the hold pose case(s) and their table entries (`HEAD`, `RECLINE`, lying, speed), numeric pose checks | `poses.js` | `web/js/hollow/pose_<key>.js` (import-free but `./poses.js`; `registerPose(name, {...})`) | `poses.js` dispatches unknown hold kinds to its registry (WP-19); `poses_all.js` imports every pose module for the browser and the Node tests (WP-19 creates, WP-31 fills) |
| the kind's documentation | `docs/hollow.md` tables and sections | `docs/hollow-kinds/<key>.md` (prose and the kind's tables) | `docs/hollow.md` keeps the cross-kind tables, generated from the registry by `tools/hollow_docs.py --out <path>` and pasted by closers (R-9 checks them) |

Written once for all 33 kinds by WP-31 (never by a device package): the 34 block rows (`blocks.py`, ids 485-518, one
commit, audit 3.2), the 13 item keys and their sprites (`items.py`, `sprites.js`), the 33 sigils (`textures.js`, CLIENT
Appendix B), the loaders' lists, the aggregators' imports, the stubs of all seven per-kind files, the docs index and
table rows. The per-kind maths the panel previews with (`load(kind, x)`, `proj_<kind>`) are written for all 47 kinds by
WP-04 in `panel_math.py` / `panel_math.js` from CONTROLS 4.x's exposure rows; a device package reads them and never
edits them (a formula fix goes to the wave closer, both languages and the parity test at once).

### 0.4 The `live` flag

`kspec/<key>.py` carries `live` (default `False` for the 33 stubs, `True` for the 14 v1 kinds). Effects:
* `manager._record2` makes a device record only for `kindspec.live(kind)` (today: `kind in devices.KINDS`), and
  `hive_gen2`'s `plan["reserved"]` lists the placements of non-live kinds (today: kinds without a block). Both one-line
  changes are WP-30's (after the generator merges), so the block append (WP-31) changes no hive.
* A hive's stamp never changes when a later wave makes a kind live (factory-gen's own rule): hives founded before a kind
  went live keep empty bays there; tests found fresh hives.
* Growth (WP-16) grows only live kinds; the allocator (WP-22) and the chore index (WP-23) see only built devices.
* Every generic suite and fuzz iterates `kindspec.live_kinds()`; the registry test checks the stubs' consistency
  (blocks, items, sigils, docs rows, aggregators) for all 47 and the completeness of every live row (R-3 strict mode).
* The browser draws what the tile says; a stub `KIND` exists only so registry tests and galleries see every block. The
  client registry test fails if a live kind's `KIND` is still the stub (`stub: true`).

---------------------------------------------------------------------------------------------------------------------
## 1. The infrastructure work packages (WP-01..WP-32)

Each package: **lane / phase**; **goal**; **implements** (design sections and audit findings); **files** (created or
changed - the complete list; nothing else may change); **depends**; **acceptance** (exact suites and checks, run through
the wrapper of Appendix C; times are targets); **size** (S <= 0.5, M 0.5-1.5, L 1.5-3 agent-days; lines are estimates).
"Doc delta" names the docs text a package hands to its phase closer (4.6) instead of editing a shared doc.

Phases (merge-and-push cadence, section 4.7): **I-A** WP-01, 03-07 (new files; start now) - **I-B** WP-09..12 (after M0)
- **I-C** MG1 (WP-02), WP-08 (starts at M0, merges after MG1), WP-13..19 - **I-D** WP-20..27 - **I-E** WP-28..32 (the
gate).

| WP | lane | title | depends on | size |
|---|---|---|---|---|
| 01 | DOC | design amendments, the committed design set, the words suite | - | M |
| 02 | GEN | generator v2, part 2 (in flight on factory-gen) | rebase once after M0 | L (in flight) |
| 03 | REG | KindSpec core | - | M-L |
| 04 | PANEL | `panel_math` twins (all 47 kinds' load formulas) | - | M |
| 05 | ECON | economy core, the v2 beat, the stand-in hive, the twin harness | 03 | L |
| 06 | ECON | allocator core | 03 | L |
| 07 | CLIENT | client split (C0a) | M0 | S-M |
| 08 | FRAME | v1 boundary fixes, server (phase I-C) | M0 to start; MG1 to merge | M |
| 09 | CLIENT | v1 boundary fixes, client | 07 (strings as WP-08's) | S |
| 10 | CLIENT | part library, materials, shaders | 07, 04 | L |
| 11 | PANEL | panel engine core (server, new files) | 03, 04, M0 | L |
| 12 | CLIENT | panel v2 renderer | 04, 07, 09 | L |
| 13 | FRAME | registry sites refactor | 03, 08, MG1 | M |
| 14 | GEN | generator v2 completion: plan message, LAYOUT edit list, minors, PD-1 | MG1 | M-L |
| 15 | ECON | logistics v2 | 05 | M-L |
| 16 | ECON | growth, repair, decline | 05, 14 | M |
| 17 | ECON | background simulation | 05 | M |
| 18 | CLIENT | renderer manager v2 | 09, 10 | L |
| 19 | CLIENT | people v2: looks, stand-ins, crowd, poses v2, carried holds, kicks | 09, 10 | L |
| 20 | FRAME | framework v2: records, tile, looks, decks, migration | 13 | M-L |
| 21 | FRAME | panel v2 integration, guard v2, session clock, RX, the 14 tables, the fuzz | 20, 11, 05, 14 | L |
| 22 | ECON | Cantor v2 | 13, 06, 05 | L |
| 23 | MINDS | castes v2 | MG1, 22 (its orders interface) | L |
| 24 | MINDS | captive mind v2: MindSpec, ambient, social | MG1, 08, 20 | L |
| 25 | CLIENT | decks, the plan message, conduits, levels, tanks, buds, the map | 18, 19, 14 | L |
| 26 | CLIENT | chores, fx and sound | 18, 19 | M-L |
| 27 | CLIENT | visual tooling v2 | 18, 19, 12 | M |
| 28 | FRAME | med v2, recovery, the floor ladder, the floor fuzz | 21, 24 | M-L |
| 29 | ECON | the balance harness | 15, 16, 17, 22 | M |
| 30 | FRAME | wiring and world tests | 21, 22, 23, 24, 28, 15-17, 25 | L |
| 31 | REG | the per-kind runner and the registry stubs for the 33 kinds | 30, 18, 19, 24, 12 | L |
| 32 | GATE | infrastructure verification gate | all | M |

### WP-01 Design amendments, the committed design set, and the words suite (DOC, I-A)

* **Goal.** The text implementers copy strings from matches the audit before anyone copies it; the reconciled design set
  is committed; one suite scans every word an implementer can write, everywhere.
* **Implements.** Audit B1 (the selection's Lavage, both files and the repository copies), A7 (a docs scan; the
  committed ideas redacted), the selection-side wording of A3, A4, A5, A8, B2, B3; integration Appendix A as text; an
  errata file recording the audit's text overrides of the four designs and integration (section 9 lists them).
* **Files.** Scratch: `design/selection.md`, `design/selection.json` (the Lavage per ECONOMY R4's dry wording - "a warm,
  dry antiseptic vapour and warm air, absorbed and gone", no mist, damp, sheen, rinse or drain; the Lavage removed from
  the water consumers of selection 5-6 and its drain grates from 4; the glosses "the cleansing walk"; the Thorn's leaves
  fan cool air; the Galvanic's brine-gel sealed in a membrane cushion; the Heart's couch; the Throatway's opaque car
  with a side hatch; no "caul"). Repository (branch `fp/wp01-docs`): `docs/factory-design/design/selection.md`,
  `selection.json` (identical to scratch), `integration.md`, `audit.md`, `plan.md` (added, copies of scratch),
  `errata.md` (new), `docs/factory-design/README.md`, `docs/factory-design/ideas/**` (A7: "Lustral"
  (`ideas/digest.md:507`), "thigh(s)" in body-ache prose (`ideas_fluids.md:484`, `ideas_energy.md:321, 441`), the wet
  Lavage; rejected concepts pruned or redacted), `tests/test_hollow_words.py` (new), `tests/data/words_allow.txt` (new:
  line-anchored allow-list of statements of the rules).
* **The words suite** (`tests/test_hollow_words.py`, < 5 s): the three lists of `tests/test_hollow.py:43-45`,
  `tests/test_hollow_lines.py:87-91`, `tests/test_hollow_captive_mind.py:51-54` (imported from those files, not copied),
  plus: `strip` in any player-facing string (A2; code identifiers allowed), `caul` and `womb` anywhere (A3/A5), the
  Lavage wetness list (mist, damp, wet, soak, sheen, drip, rinse) over every Lavage string and section, the childbirth
  phrase patterns of A6; over: every `.py` under `sentient/hollow/` recursively (string literals and comments), every
  string literal of `web/js/hollow/*.js` and the Hollow parts of `web/js/textures.js`, `docs/hollow.md`,
  `docs/hollow-kinds/*.md`, `docs/factory-design/**` minus the allow-list. It scans whatever exists (the per-kind
  folders appear in WP-31).
* **Depends.** None.
* **Acceptance.** `test_hollow_words.py` green on the branch; its self-test (forbidden samples written to a temporary
  directory outside the repository are each reported); the scratch selection checker `python3 -B
  /tmp/claude-0/s/700943689241/scratchpad/factory/design/tools/check_selection.py` green on the amended
  `selection.json`; the selection's Lavage, Thorn, Galvanic, Heart and Throatway sections read against B1-B3, A3, A4.
* **Size.** M (~1 agent-day).

### WP-02 Generator v2, part 2 (GEN, I-A, in flight on `factory-gen`)

* **Goal.** Finish what the factory-gen team is doing now (their tasks: route.py and legs; the walkers' call sites; the
  founding job, meta restore and F6 through the job; siting v2 and the F6 guard; deck-aware activation, `inside()`,
  radii; the route and end-to-end tests) and three items that belong in the files they hold: (a) integration K-1
  (`BASE["somnarium"] = (2, 3, 5)`, `GROW["somnarium"] = 0`, re-run `matrix.py`), (b) audit C1(b) (`route.plan_route`
  refuses any leg inside `inside(hive, pos, pad)` for a walker under `ADULT`; `_activation` never places a minor
  inside), (c) audit 3.4 (a founding through the process pool is checked to use the pool path, not the daemon-thread
  fallback, and the plan meta round-trips through pickle).
* **Implements.** LAYOUT 16-21 and 22.2 steps 5-10 except the browser plan message (WP-14); integration K-1; audit
  C1(b), 3.4 (founding).
* **Files.** As in flight: `sentient/hollow/hive_gen2.py`, `hive2/*`, `stamp.py`, `site.py`, `route.py` (new),
  `manager.py`, `alien_actions.py`, `captive_mind.py`, `holds.py`, `town_watch.py` (call sites),
  `tests/test_hive_gen2.py`, `tests/hivewalk.py`, `tests/test_hollow_route.py`, `tests/test_hollow_site2.py`,
  `tests/test_hollow.py`, `docs/hollow.md`, `docs/testing.md`, `tools/hive_plans.py`. **Until MG1 every file WP-02 has
  changed against mainline is locked** for all other packages (Appendix A).
* **Depends.** Rebases **once** onto mainline after M0 (audit 3.5); merges into `factory` with `--no-ff` (MG1). After
  MG1 the team continues on WP-14 (a new branch from `factory`; never a second rebase).
* **Acceptance.** LAYOUT 21: `test_hive_v1_pin.py` unchanged and green; `test_hive_gen2.py` (30 plans, < 90 s; counts
  equal the table with K-1; the Somnarium's sixth row stand reached; D7 rails; no duck spot); `test_hollow_route.py`
  (static and live, < 40 s; + a 17.9-year-old walker gets `None` for any leg inside); `test_hollow_site2.py` (< 5 s);
  `test_hollow.py` (v2 end to end; a gen-1 save restores and stamps exactly as before); `test_hive_gen.py` unchanged;
  the pickling check; then the Hollow sweep of 4.3 on the rebased branch.
* **Size.** In flight; ~2-3 agent-days remain (two agents).

### WP-03 KindSpec core (REG, I-A)

* **Goal.** The per-kind contract as code: the schema and validator, the predicate DSL, the accessors, the 14 v1 rows,
  the dump, the first registry checks.
* **Implements.** ECONOMY 4.1-4.3 with integration 3.1's amendments (no `place`; `deck`/`hall` tuples; `block` =
  LAYOUT's row; CLIENT poses; `st` = CLIENT 6.0b keys and steps; `session.cap_vol`; `body.posture`; `conscious_floor ==
  0.0` validated; `amb` as 3.1; `verbs`/`effects` filled by `compile_controls`; the generic chores appended for gen-2
  hives), this plan's `live` (0.4) and `distressing` (audit D8: whether a stay counts toward the after-effect record),
  ECONOMY 4.6 R-3, R-12 and the R-11 fixtures; audit 3.2's pin of the 485 existing block ids; audit 3.4's compiled DSL.
* **Files (all new).** `sentient/hollow/kindspec.py`; `sentient/hollow/kspec/__init__.py` (`KINDS` = the 14 v1 keys);
  `sentient/hollow/kspec/{berth,frame,cocoon,loom,memory,cradle,organ,dynamo,maw,vine,echo,skinvat,rest,nexus}.py`
  (today's values from `dev_basic.py` and the v1 tables of `cantor`, `manager`, `gallery`, `holds`, `devices`, so the v1
  decisions reproduce); `tools/dump_kindspec.py` (`--out`; refuses a path inside the repository);
  `tests/test_hollow_registry.py`; `tests/fixtures/cantor_v1.py` (a frozen copy of today's `_stock`, `_staff`,
  `first_station`, `_prefill`); `tests/data/block_ids_v1.json` (the 485 ids by name).
* **API.** `SPECS`, `spec(k)` (KeyError for unknown), `live(k)`, `live_kinds()`, `test(rule, ctx)`, `compile_rule(rule)`
  (closures, cached), `PATHS`, `RESOURCES`, `VERB_CLASSES`, `BLOCK_ORDER` (frozen), `CROWNED`, `recovery_for(vital)`,
  `rested(med, for_kinds)` (with F-11's purged-cradle waiver), `prefill_fav(doctrine, gen, counts=None)`,
  `first_station_v1(doctrine)`, `doctrine_wants(doctrine, gen)`, `exit_rules(kind, gen)`, `fallback_for(med, order)`,
  `kinds_making(res)`, `WILL_READS`, `draw_kinds()` (audit D6), `dump()`; the strict mode of the validator for live rows
  (every field a holding kind needs), the lenient mode for stubs (identity, placement, block, slots, pose, tier, `st`).
* **Depends.** None (new files; branch from mainline now; merge into `factory` after M0). The echo and maw rows take
  WP-08's fixed describe and touches through WP-13's sync.
* **Acceptance.** `test_hollow_registry.py` (R-3 on the 14; R-12 round-trip to a scratch path; the 485-id pin; the
  validator refuses an unknown field, an unknown DSL path, an unknown resource, a verb class outside `VERB_CLASSES +
  ("hive",)`, `conscious_floor != 0`, `slots != len(pose)`; `compile_rule` equals `test` on 2,000 seeded contexts; < 3
  s); `tools/dump_kindspec.py --out <scratch>/kindspec.json` valid JSON; an import of `kindspec` in a clean interpreter
  loads nothing else of the package but `kspec`.
* **Size.** M-L (~1.5 agent-days; ~900 lines + 14 rows ~700 + tests ~500).

### WP-04 `panel_math` twins (PANEL, I-A)

* **Goal.** The panel's shared pure maths in Python and JS, bit-identical, with every kind's load formula and
  projection, so device packages read them and never edit them.
* **Implements.** CONTROLS 6.2 (all functions and constants; vitals bands; `fnv1a32`, `mulberry32`; `lock_pattern` and
  the lock checks; `glyph_word`/`glyph_num`/`glyph_line`; `clean_cos`; `preset_name`; `EXPOSURE`), integration N-15
  (`hb_gdl`, `plt_count`; 1 haem unit = 100 ml), every kind's `load(kind, x)` and `proj_<kind>` from CONTROLS 4.1-4.4
  (47 kinds; the Lung's without any pacing term, audit F5), CONTROLS 2.13's glyph strokes as `GLYPHS`.
* **Files (new).** `sentient/hollow/panel_math.py`, `web/js/hollow/panel_math.js`, `tests/test_hollow_panel_math.py`.
* **Depends.** None.
* **Acceptance.** `test_hollow_panel_math.py` (CONTROLS 7.1's I-PARITY list in full, incl. every kind's `load`/`proj_*`
  on grids and junk; < 5 s; Node through the existing harness pattern; prints a skip line without Node); `panel_math.py`
  imports nothing of the game.
* **Size.** M (~1 agent-day; ~700 + ~700 + ~350 lines).

### WP-05 Economy core, the v2 beat, the stand-in hive, the twin harness (ECON, I-A)

* **Goal.** The ledger and its settle as a library that runs on a stand-in hive, the v2 beat's orchestrator, and -
  before any kind carries an economy (audit 3.1.1.3) - the twin-hive harness that sees indirect harm.
* **Implements.** ECONOMY 1.3 (`init_eco`: every v2 key of the hive record), 2.1-2.7, 2.9 (the API: `level`, `power_at`,
  `band`, `rate`, `draw(..., care=)`, `put`, `view`, `needs`, `mult`, `deck_index` (F-7)), 2.10, 2.11 (`ECO.sabotage`,
  `ECO.take_loot` on integration 3.9's grammar; they never raise an alarm, F-5), 2.12; 2.4's beat order as `beat2.run(H,
  hive, dtc, now)`; P-2 (`levels_msg(hive)`). Audit **D3**: a lumen care reserve of N game hours of every deck's care
  load (N = 6 until WP-Z1), drawn by care only; in FAILED the care kinds' warmth runs from it; the decline rule moves a
  dark deck's women to the other decks' wards within 1 gh; lumen loot refused at or below the reserve. Audit **F1(1)**:
  every sabotage effect writes an attribution tag `eco["sab"][what] = {"until", "by", "dev"}` (`what` = `line:<k>`,
  `deck:<d>`, `stock:<r>`) for the effect's window; `ECO.tagged(hive, what)`; while a tag lasts the shortfall is met
  first by the aliens' own fallbacks (Drones carry water, comfort lamps warm the wards, a Wright black-starts, a Keeper
  hand-turns the wheel) - published as fallback flags the castes and the Cantor read.
* **Files (new).** `sentient/hollow/economy.py`; `sentient/hollow/beat2.py` (the v2 beat; calls `growth.step`,
  `background.cursor`/`moves`, `cantor.decide_v2`, `ambient.update`, `social.bg` through module functions); stubs owned
  by later packages: `sentient/hollow/growth.py` (`step` no-op; WP-16 owns it after merge),
  `sentient/hollow/background.py` (`tier`, `cursor`, `moves`; WP-17), `sentient/hollow/ambient.py` (`update`; WP-24),
  `sentient/hollow/social.py` (`bg`; WP-24); the beat calls `cantor.decide` as today until WP-22 makes it dispatch on
  `gen`; `tests/hollowstand.py` (the stand-in `H` and a v2 hive, grown from wave 0's `test_hollow_safety.py` stand-in:
  real `Devices` and index, a clock, a logger, `logi` with trays and the hoard and no chunks, `make_npc` adult women,
  the v2 record from a `build_hive2` plan meta without its grid); `tests/hivetwin.py` (deep-copy a stand-in hive with
  bodies; run both through a window of `beat2.run` + `Devices.work`; compare every captive's harm - med deltas, blood,
  temperature, thirst, hunger, held hours, exposure - and the hive's planned held hours);
  `tests/test_hollow_economy.py`; `tools/hollow_economy.py` (the skeleton of ECONOMY 10.1: `--size --doctrine --days
  --seed --out --scenario --dt`, v1 kinds only; WP-29 completes it); `tests/data/plan_meta_small.json` (a plan meta
  fixture written once from factory-gen's `build_hive2` into scratch and copied in, until MG1 makes the import
  available).
* **Depends.** WP-03 (start against integration 3.1; merge after WP-03).
* **Acceptance.** `test_hollow_economy.py` (< 3 s): ECONOMY 11's E1-E7, E9, E10 (no dead ends over the full design
  table, read from a fixture of integration 2.3 until WP-31's rows exist), E11 (the v1 beat unchanged on a recorded
  fixture); the care reserve holds every ward warm through a FAILED deck for N gh; lumen loot refused at the reserve; a
  tag shows its fallback and never a relaxed gate. `python3 -B tests/hivetwin.py --self-test` (a harmful lever injected
  into a stand-in kind is caught; a neutral one is not). `tools/hollow_economy.py --size small --doctrine labor --days 1
  --out <scratch>` runs and writes outside the repository.
* **Size.** L (~3 agent-days; ~1,500 + ~200 + ~700 + ~700 lines).

### WP-06 Allocator core (ECON, I-A)

* **Goal.** The Cantor v2's pure parts, bounded, deterministic, measured on a full 47-kind registry model.
* **Implements.** ECONOMY 5.1-5.6, 5.10, 5.12, 8.4 as pure functions (`need_vector`, `wants`, `fit` reading the ledger's
  confidence (F-10), `allocate`, `shift_targets`, `rosters`, `place_one`, the movers budget, hysteresis, the recovery
  reserve); audit **F1(2)** (while a tag lasts: re-assignment within the roster only - no added held hours and no added
  women), **F1(4)** (care-critical relaxation only for the hive's own droughts, never while a tag lasts, never below
  rested-lite - energy >= 0.5, strain <= 0.4, no draw today - and never a woman in her sleeping shift), **F2** (an
  answer to resistance lowers fit, parts a pair, bars a kind for days or sends her to rest; never a harsher kind, a
  longer session or a crown: ECONOMY 5.11's "to crowned labour" is deleted), audit 3.4 (rules compiled to closures; gate
  results cached per candidate per decision).
* **Files (new).** `sentient/hollow/alloc.py`, `tests/test_hollow_cantor2.py` (its `--pure` sections),
  `tests/data/registry47_model.json` (a synthetic full registry built from integration 2.1-2.3 for the cost test).
* **Depends.** WP-03.
* **Acceptance.** `test_hollow_cantor2.py --pure` (< 3 s): A1-A7, A11, A12 (a decision <= 3 ms at 60 candidates x 47
  kinds on the model), A3 (a 17.9-year-old woman and a man are never picked for any kind), determinism, F1(2), F1(4), F2
  (a registry test: every answer's target kind has an exposure profile <= the source's).
* **Size.** L (~2 agent-days; ~1,100 + ~600 lines).

### WP-07 Client split (CLIENT, I-A, after M0)

* **Goal / implements.** CLIENT 12.1 C0a: the geometry kit to `biomech.js`, the shaders and materials to `bmat.js`, the
  constants to `anchors.js`; the 14 kinds draw exactly as before.
* **Files.** `web/js/hollow/devices.js`; new `web/js/hollow/biomech.js`, `bmat.js`, `anchors.js`.
* **Depends.** M0.
* **Acceptance.** `test_hollow_devices.py`, `test_hollow_people.py --no-browser`, `test_hollow_ufo_client.py` green; the
  devices gallery for the 14 kinds before and after the split (two scratch output dirs) differs by at most 2 per channel
  in every cell (the coordinator's pixel-diff script until WP-27's `--compare` exists).
* **Size.** S-M (~0.5 agent-day).

### WP-08 v1 boundary fixes, server (FRAME, I-C; starts at M0)

* **Goal.** The v1 kinds a v2 hive keeps meet the boundaries before any fuzz runs over them (audit 3.1.1.1).
* **Implements.** Audit **A1** (server), **A2**, **D5**, **F-13**, **D4** (server), **E2**, **A6**:
  * Echo: describe "a bell of dark glass over a seated woman; a resonator plate rests at the side of her jaw" (PD-4's
    default; a reed hood before the mouth that never touches is the owner's alternative); touches only `head pressure
    0.1`; the mouth moves only as speech; the persona and the line pair rewritten (seated on a low bone stool).
  * Maw: she empties her pockets into a tray (or a Keeper's hands empty them); no feelers on her body, no tickle, no
    neck grab; touches hands only, <= 0.2; phases "search / scan / band"; the tray "what it took from her pockets";
    lines without "fingers" and "get them off" (`captive_lines.py:121, 994`); in v2 hives a band (`med.band`), never a
    mark; in every hive no burn - a painless glowing glyph (no ache, no pain) that clears 3 game days after release;
    `"scar"` never written; an existing `"scar"` reads as faded; the snapshot sends `mark: 1` only while it glows.
  * Memory Loom: filaments resting on the scalp; `BLEED_ML` and the nosebleed gone; `memgap` bounded (fades within 5
    game days; documented). (The fade on every way out, inside `give_back`, is WP-21's.)
  * Display Stands: for a stand whose occupant is `taken` or any stand inside a hive's extent, the player's
    `display_cfg`, presets and reset accept only the Field keys (color, field, glow, veil, pulse, sparks, hum, scan,
    light) and Release; the hive's own Motion and Restraint keys clamped to the factory envelope (arm <= 0.2, leg <=
    0.08, hip <= 8, tilt 0).
  * `captive_lines.py:215` (childbirth) replaced; the phrase patterns added to `tests/test_hollow_lines.py`.
* **Files.** `sentient/hollow/dev_basic.py` (the echo and maw rows), `dev_maw.py`, `dev_memory.py`, `dev_echo.py`,
  `dev_cradle.py` (the mark's fade in the drift), `captive_lines.py`, `hooks.py` (`mark`), `sentient/sim/display.py` (+
  `display_cfg.py` if the clamp lives there), `tests/test_hollow_lines.py`, `tests/test_display_stand.py`; **after MG1**
  (WP-02 holds them): `captive_mind.py` (the echo persona and its kneel text), `tests/test_hollow.py` (the Maw end to
  end), `tests/test_hollow_captive_mind.py`. Doc delta: `docs/hollow.md` (the echo's pose words, the Maw's search, the
  Memory Loom, the fading mark).
* **Depends.** M0; its locked-file hunks after MG1; merges after MG1.
* **Acceptance.** `test_hollow_lines.py` (with the phrase patterns), `test_hollow_captive_mind.py`,
  `test_display_stand.py` (Motion and Restraint refused for a taken occupant and inside a hive, Field accepted, the
  hive's clamp), `test_hollow.py` (the Maw: a band in v2, a fading glyph in v1, no pain; an old record's `"scar"`, built
  in the test, reads as faded), `test_hollow_body_devices.py`, `test_hollow_work_devices.py`, `test_hollow_safety.py`,
  `test_hollow_words.py`; a grep shows no `BLEED_ML`, `neck grab`, `tickle` in the server and no kneel in the echo's
  text.
* **Size.** M (~1-1.5 agent-days).

### WP-09 v1 boundary fixes, client (CLIENT, I-B)

* **Goal.** The v1 kinds' pictures and client strings meet the boundaries (the echo seated, the Maw without feelers on
  her, the Memory Loom without needles) before any new kind is drawn.
* **Implements.** Audit A1 (the echo seated on a low bone stool under the bell: a `poses.js` case and a stand-in seat;
  the probe becomes a resonator plate at the side of the jaw (PD-4); the mouth moves only as speech), A2 (the Maw's
  model: no feelers on her body; the tray), D4 (filaments resting on the scalp; no nosebleed drawn); the client strings
  for echo and maw.
* **Files.** `web/js/hollow/poses.js` (the echo case only), `web/js/hollow/devices.js` (the echo, maw and memory
  models), `web/js/hollow/devpanel.js` (`DESC`, `MODE_WORDS` for those kinds), `tests/test_hollow_people.py` (the echo
  in the G9 envelope; a numeric check: seated, no knee on the floor).
* **Depends.** WP-07. Its strings are the ones WP-08 writes (both take them from this section and WP-08's), so the two
  merge in either order.
* **Acceptance.** `test_hollow_people.py`, `test_hollow_devices.py`; the gallery sheets of echo, maw and memory read
  (4.1): nothing kneeling, no feeler touching her, no needles.
* **Size.** S (~0.5 agent-day).

### WP-10 Part library, materials, shaders (CLIENT, I-B)

* **Goal.** The shared biomechanical part library and the v2 materials and shaders, so 33 models share geometry,
  materials and <= 32 programs.
* **Implements.** CLIENT 1 (the sweep, generators, animated vertices, flex tubes, assemblies), 2 (the bio texture array,
  lit materials v2, `VERT2` with defines, the special shaders, the hub's uniforms, <= 32 programs), 2.6 (glyph painting
  from WP-04's `GLYPHS`; integration P-6: no `lockGlyphs`).
* **Files.** `web/js/hollow/biomech.js`, `web/js/hollow/bmat.js`, `web/js/textures.js` (`bioLayers()`, the glyph and
  face painters), `tests/test_hollow_biomech.py` (new: CLIENT 11.1 #2), `tests/test_hollow_shaders.py` (new: 11.2).
* **Depends.** WP-07, WP-04.
* **Acceptance.** `test_hollow_biomech.py` (< 4 s); `test_hollow_shaders.py` (~40 s, browser lock: no shader error,
  `gl.getError() == 0`, <= 32 programs); `test_hollow_devices.py` and `test_hud.py --no-browser` green.
* **Size.** L (~2.5 agent-days; ~1,900 lines).

### WP-11 Panel engine core, server, new files (PANEL, I-B)

* **Goal.** CONTROLS' engine as a library testable on stand-ins before it is wired into `devices.py` (WP-21).
* **Implements.** CONTROLS 2.1-2.16 with integration 3.4's value sources (`st.`, `pr.`, `s.`, `p.`, `tray.`, `med.`,
  `vit.`, `ah.`, `line.`, `stock.`, `study.`, `ledger.`, `census`, `hive.`, `fn:`, `pm:`); 3.1-3.6, 3.8-3.10 as engine
  code: offers v2, the refusal order, the monotone-safety invariant with the audit's **`held_after`** (time held past
  `end_t`, which no verb may raise; F3) and the **projected-exit horizon** (F4: exposure measured up to the projected
  exit, not one hour ahead), sabotage records with their attribution (F1(1): `by`, `until`), overload, items (CONTROLS
  3.8 with lumen added to the care reserve's list, D3), the alarm door's interface, the runtime monitor; 6.1's
  declarations and functions; `panel_text.py` (every engine string; the loader of `klines/*` `DONE` and `LOG`, 0.3);
  audit 2 #4: `panel.LOOKS_COMMON`, the Looks every kind gets in its Looks tab (light hue and intensity under the light
  rule, glow pulse rate, haze density, membrane translucency, vein colour, spark density, sound levels "(what you
  hear)", the hall's lighting from consoles) - all `cfg`, checked by I-QUIET, never a Motion or Restraint analogue;
  CONTROLS 4.4's tables are WP-21's.
* **Files (new).** `sentient/hollow/panel.py`, `sentient/hollow/panel_text.py`, `sentient/hollow/alarm.py` (the one
  alarm door of CONTROLS 3.9 / integration F-5: `raise_alarm(H, hive, why, level, by, nid=None, pos=None, noise=None)`
  and `found(H, hive, dev, verb, by_unit)` over wave 0's `alien_mind.on_alarm`; nothing raised and nothing recorded when
  `player_hidden(H.s)` (F-6); `devices` re-exports it in WP-21, WP-15 calls it), `tests/test_hollow_panel.py` (its
  `--unit` sections).
* **Depends.** WP-03, WP-04, M0.
* **Acceptance.** `test_hollow_panel.py --unit` (< 10 s): CONTROLS 7.1's engine checks on a synthetic kind and on
  CONTROLS 2.15's Orrery table as a stand-in kind: I-DECL, I-WORDS, `sig` stable across calls and processes, specs <= 16
  KB fully occupied, values <= 0.3 ms, offers equal the enabled verbs in view, the refusal-order table, holds (short,
  long, cancel, walked off, withdrawn mid-hold), sequences, locks (patterns equal `panel_math`'s; three wrong -> 30 s
  out), find, presets, the legacy adapter, `held_after` refusal, the Looks fields.
* **Size.** L (~2.5 agent-days; ~2,000 lines).

### WP-12 Panel v2 renderer, client (CLIENT, I-B)

* **Goal.** The browser renders CONTROLS' panel v2 exactly - built once per signature, updated in place - retiring
  today's rebuild on every refresh (the brief's 7.3 #3, the one pre-existing bug wave 0 left to panel v2).
* **Implements.** CLIENT 9 (build once, update in place, the widgets, layout, rules kept) rendering CONTROLS' protocol
  verbatim (integration P-3: no `SCHEMA` adapter, no `hdev_ui`); CONTROLS 5 (look, light rule, keyboard, sound) and 6.3
  (the DOM contract, routing, outgoing messages, state kept across refreshes, previews through `panel_math.js`); the NPC
  menu's `free_panel` on the client.
* **Files.** `web/js/hollow/devpanel.js` (rewritten: `devicePanel(game, m)` with `refresh`, `onLive`, `onResult`,
  `onFound`, `onPresets`, `onState`, `tick`, `dispose`, `widgets`), `web/js/hollow/widgets.js` (new),
  `web/js/hollow/anchors.js` (`GLYPHS`), `web/js/game.js` (routing `hdev_live`, `hdev_result`, `hdev_found`,
  `hdev_presets`), `tests/test_hollow_panel_client.py` (new: CONTROLS 7.3 and CLIENT 11.1 #14 in the tiny DOM).
* **Depends.** WP-04, WP-07, WP-09.
* **Acceptance.** `test_hollow_panel_client.py` (< 4 s): identity kept over 100 refreshes, armed and held controls kept,
  one-way dials (drags and keys), holds on the fake clock, sequences (only ready steps), locks, find, presets, keyboard,
  malformed specs never throw, the light rule over 300 frames, the largest spec <= 60 ms, a live message <= 2 ms; a v1
  spec renders through the legacy path; `test_hollow_devices.py` green.
* **Size.** L (~2 agent-days; ~2,200 lines).

### WP-13 Registry sites refactor (FRAME, I-C)

* **Goal.** The framework's, the Cantor's and the gallery's sites that name kinds read the registry; v1 decisions
  unchanged (R-11).
* **Implements.** ECONOMY 4.1 (`dev_basic.from_spec`, `Kind.sp`), 4.5's rows for `devices.py` (`CROWNED` derived;
  `update_held`'s flags from `body.posture`; `RECOVERY` -> `kindspec.recovery_for`, F-3), `cantor.py` v1
  (`DOCTRINE_WANTS`, `_stock` as a loop over `exit_rules(kind, gen=1)` with the failing ask first, `_staff`, `_rested`,
  `_order`), `gallery.py` (`_rested`, `_stock`); the sync of the echo and maw rows with WP-08. (The manager's `_prefill`
  and `first_station`: WP-30. The castes' and holds' sites: WP-23.)
* **Every site that names kinds (ECONOMY 4.5), and the package that moves it to the registry:** `dev_basic` bones,
  `devices.CROWNED`, `update_held` flags, `RECOVERY`, `cantor` v1 (`DOCTRINE_WANTS`, `_stock`, `_staff`, `_rested`,
  `_order`), `gallery` (`_rested`, `_stock`) - here; `manager._prefill`, `first_station`, `_hive_beat` (reach, the
  dynamo, the organ) - WP-30; `alien_mind._wright/_drone/_keeper/_bg_orders`, `alien_actions.HollowTend._do`,
  `HollowLead`, `holds._work_devs/_task_ok/_assign` - WP-23; `captive_mind`'s tables and kind lists, `captive_lines`'
  keys, `test_hollow_lines.py`'s `DEVICE_MODES` - WP-24; `hive_gen` (frozen v1) and the v2 plan's counts -
  `hive2/table.py` (WP-02, WP-14); the browser's `KIND`, `HOLD_KINDS`, `DESC`/`OWN`/`MODE_WORDS` (v1 only),
  `HDEV_SIGIL`, `fx.js`, `tether.js` - WP-18, WP-19, WP-26, WP-31, compared with the registry by R-7 and
  `test_hollow_factory_client.py` #1; the docs tables - WP-31 and the closers, compared by R-9.
* **Files.** `sentient/hollow/dev_basic.py`, `devices.py`, `cantor.py`, `gallery.py`, `kspec/echo.py`, `kspec/maw.py`,
  `tests/test_hollow_registry.py` (R-1 for the 14, R-2, R-10, R-11).
* **Depends.** WP-03, WP-08, MG1.
* **Acceptance.** `test_hollow_registry.py` (R-1, R-2, R-3, R-10, R-11, R-12); `test_hollow.py`,
  `test_hollow_safety.py`, `test_hollow_body_devices.py`, `test_hollow_work_devices.py`, `test_hollow_holds.py`,
  `test_hollow_aliens.py`, `test_hollow_captive_mind.py --no-world`.
* **Size.** M (~1 agent-day).

### WP-14 Generator v2 completion (GEN, I-C)

* **Goal.** What LAYOUT and integration still owe after part 2: the browser plan message and its companions, the
  integration's LAYOUT edit list, whatever of the minors' rules WP-02 did not land, and the per-hive kind count (PD-1).
* **Implements.** LAYOUT 20.6 with integration P-1/3.3 (the `plan` message on join and within 220 m, never for v1 hives:
  `wells` + `bell` + `spire`, `halls[].name` from `hive2.ROOM_TITLES` (word-scanned; O-7), `stations[].s`, `tanks`,
  `buds`; `manager.send_bud(hive, alcove_id, gr)` on 0.05 steps); integration Appendix A LAYOUT 3-5 (`_found` copies
  `plan["consoles"]` into `hive["consoles"]` with `"x,y,z"` keys (N-4, G-15); `manager.place_blocks(hive, writes, by)`
  and the `hive["edits"]` queue applied by `_on_chunk` before the tile push (G-19); `hive["grown"]` the one grown list
  (N-17); LAYOUT 13.3's grown-device path as `H.grow_device(hive, alcove_id, kind) -> dev | None` - the record, the
  stamp through `place_blocks`, the tile push - for WP-16 to call); G-14 (`/api/hollow/plan?hive=`,
  `/api/hollow/activate?nid=`, `hollow_admin {op: 'hive_found', size, doctrine, here}`; admin only); audit **C1** (a)
  every intent that can lead inside a hive's extent - rescue, fight, a search near a hive - needs `age >= ADULT`
  (`town_watch.py:977, :88, :462`), younger kin search only in town and on roads outside the extent plus a margin, (c)
  the player's followers under ADULT stop at the gate or the hood and wait, (d) the tests - and (b) if WP-02 did not;
  PD-1 (section 10); audit 2 #10's server part (map markers keep their `y` so the browser can show the deck).
* **Files.** `sentient/hollow/manager.py`, `hive_gen2.py`, `hive2/__init__.py` (`ROOM_TITLES`), `hive2/table.py` (PD-1
  only), `route.py`, `town_watch.py`, the `/api/` dispatch (`sentient/net/server.py` and the hollow handler where
  `/api/hollow/ufos` is served), the party/follower module (C1(c)), `tests/test_hollow_route.py`,
  `tests/test_hollow_town_watch.py`, `tests/test_hive_gen2.py` (PD-1 rows), `tests/test_hollow_plan_msg.py` (new). Doc
  delta: `docs/hollow.md` (the plan message, the API, the minors' rule), `docs/testing.md`.
* **Depends.** MG1 (the same team continues).
* **Acceptance.** `test_hollow_plan_msg.py` (a founded v2 hive: every field present, world coordinates, bytes printed;
  `H.grow_device` into a free alcove with a v1 kind makes its record, blocks and tile; `bud` on 0.05 steps from a fake
  growth; nothing for a v1 hive; the consoles map; `place_blocks` to a loaded and to an unloaded chunk then `_on_chunk`;
  the API answers an admin and refuses others); `test_hollow_town_watch.py` (a 17.9-year-old guard who sees a held woman
  takes no rescue intent; kin under 18 search only outside the extent); `test_hollow_route.py` (a minor's route into a
  hive refused; a follower under 18 waits at the gate); `test_hive_gen2.py` (with PD-1 if taken: all 30 plans pass);
  `test_hollow.py`, `test_hollow_creative.py`.
* **Size.** M-L (~1.5 agent-days).

### WP-15 Logistics v2 (ECON, I-C)

* **Goal.** Products travel: trays, belts, gullets and goods capsules feed the vaults and the hoard; the Vault Hall
  shows the stocks; loot is noticed.
* **Implements.** ECONOMY 2.8: trays (`dev["tray"]`), belts by torque (`0.4 + 1.0 x torque` blocks a second, x `(0.9 +
  0.1 rhythm)`), the deck gullets, goods capsules by pneuma (the goods post 0.004 a crate; below pneuma 0.3 Drones carry
  crates by the stairs), the Vault Hall mirror (writes only a chest it last wrote and that is unchanged; reconcile reads
  differences only and raises `alarm.raise_alarm(H, hive, "loot", 0.03, by=player, pos=chest)` at most once per 30 real
  s - F-5, silent in creative mode), the hoard by identity (FIFO, cap 400 stacks) and its router (food, tools, medicine,
  coins, bait), the vault-read API (`stock_items`, `take`), `VAULT_LAYOUT` (stocks shown as integration 3.6's items);
  the lumen loot gate shared with the economy's care reserve (D3).
* **Files.** `sentient/hollow/logistics.py`, `tests/test_hollow_logistics.py` (new).
* **Depends.** WP-05; WP-11 (`alarm.py`, the one alarm door, a new module the panel engine creates).
* **Acceptance.** `test_hollow_logistics.py` (ECONOMY 11 E8 on stand-ins, < 3 s); `test_hollow.py` (a v1 hive's belts
  and vaults unchanged); `test_hollow_creative.py`.
* **Size.** M-L (~1.5 agent-days).

### WP-16 Growth, repair and decline (ECON, I-C)

* **Goal.** The hive wears, repairs, regrows, grows new devices into its reserved bays and can decline - all through the
  plan's alcoves and tracked block writes.
* **Implements.** ECONOMY 3.1 (wear, faults, broken, repair with clot-silk, regrowth with bloom 1 + clot-silk 2 in half
  a day), 3.2 (growth into reserved alcoves through LAYOUT 13.3's `H.grow_device(hive, alcove_id, kind)` and
  `manager.place_blocks` (WP-14) - live kinds only (0.4), the cap `len(hive["grown"])` (N-17), progress through
  `manager.send_bud` on 0.05 steps, `hollow_grow` at completion), 3.3 (upgrades with designs), 3.4 (decline and
  dormancy), G-19 (walls through `place_blocks`; the `wall` chore's effect). Audit A5: a bud is a chitin burl or
  crystalline husk that thickens and cracks - in every name, comment and log line (no "caul").
* **Files.** `sentient/hollow/growth.py` (WP-05's stub), `tests/test_hollow_growth.py` (new).
* **Depends.** WP-05, WP-14 (`H.grow_device`, `place_blocks`, `send_bud`).
* **Acceptance.** `test_hollow_growth.py` (< 5 s unit + ~20 s world): wear to fault (output halved) to repair; broken to
  regrowth; a growth of a v1 kind into an alcove makes its record and blocks in a loaded and in an unloaded chunk, sends
  `bud` steps; upgrades consume designs; decline and dormancy never leave a woman unattended; a non-live kind is never
  grown; closed form for `dtc` up to a game day.
* **Size.** M (~1-1.5 agent-days).

### WP-17 Background simulation (ECON, I-C)

* **Goal.** Far hives and out-of-world occupants cost little and run the same rules: tiers, the work cursor, the I/O
  queue, pending moves.
* **Implements.** ECONOMY 9.1-9.6 (tiers near/far/remote, the device-work cursor, the I/O queue (<= 4 loads and <= 4
  writes a hive a beat), pending moves with ETAs that keep their slot reserved, the cost targets); audit 2 #5's server
  part (the `moves` message: `{t: 'hollow', kind: 'moves', hive, list: [{nid, lk, legs: [{from, to, deck, t0, t1}]}]}`
  for pending moves whose legs cross the player's deck within 72 m; WP-30 sends it); audit D6's background part (far and
  remote tiers with one-day steps, then `catch_up` on return); audit 3.4 (B6 measured with three v2 hives close together
  and the player inside one - the world part in WP-30).
* **Files.** `sentient/hollow/background.py` (WP-05's stub), `tests/test_hollow_background.py` (new: B1-B4 and B6's unit
  parts).
* **Depends.** WP-05.
* **Acceptance.** `test_hollow_background.py` (< 20 s): tiers; the cursor equals working every device every beat within
  1 % over a game day; the I/O caps; moves complete at their ETA or become Keeper orders when she enters the world
  first; the `moves` message shape; the near beat of a large stand-in hive <= 3 ms mean, <= 8 ms max.
* **Size.** M (~1-1.5 agent-days).

### WP-18 Renderer manager v2 (CLIENT, I-C)

* **Goal.** The device renderer of CLIENT 3: per-kind LOD, batching, impostors, the build budget, zero allocation a
  frame - proved on the 14 kinds before any new one.
* **Implements.** CLIENT 3.1 (the KIND v2 contract and `kindMeta`), 3.2-3.6 (the device record v2, one frame, LOD tiers
  and per-kind radii with 2 m hysteresis, cross-device batches, impostor beacons), 3.8 (the build budget and warm-up),
  3.11 (no allocation a frame), 3.12 (picking for big, high and hanging devices), 6.34 (the 14 kinds gain their v2
  fields; batched racks, niches, frames, cocoons, looms, cradles; the dynamo's far part); seats and model origins from
  `tile.g.sc` and `g.ax` (integration N-5b); the fx dispatch to a kind's `onFx` by `pos`; the generic application of
  WP-11's `LOOKS_COMMON` fields; audit 3.4's fallback LOD step (`lodScale` shrinks hero radii while frames take over 22
  ms); the aggregators `kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`, `kinds_every.js` (empty; WP-31 fills them)
  and `kinds_common.js` (`stubKind(key, meta)` and helpers every kind module may import).
* **Files.** `web/js/hollow/devices.js`; new `web/js/hollow/kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`,
  `kinds_every.js`, `kinds_common.js`; `tests/test_hollow_factory_client.py` (new: CLIENT 11.1 #1, #3-#5, #7, #8, #12 on
  the 14 kinds and synthetic kinds); `tests/test_hollow_devices.py` (the grid layout; `ST`, `VIEW`, `DETAIL` from
  `kindMeta`).
* **Depends.** WP-09, WP-10.
* **Acceptance.** `test_hollow_factory_client.py` (< 4 s: zero THREE constructions and zero typed arrays a frame over
  600 frames, heap <= 256 B a frame; watched glows <= 0.25 a frame incl. batch and impostor intensities; tiers at their
  radii; <= 6 builds a frame, nearest first; one InstancedMesh per material per deck; per-kind budgets),
  `test_hollow_devices.py`, `test_hollow_shaders.py`; the gallery of the 14 kinds read.
* **Size.** L (~2.5 agent-days).

### WP-19 People v2: looks, stand-ins, crowd, poses v2, carried holds, kicks (CLIENT, I-C)

* **Goal.** People in and around devices: the tile looks, one-draw crowd stand-ins, the pose registry with poses v2 and
  the neutral envelope, carried holds and kicks.
* **Implements.** CLIENT 4.1-4.5 (the look grammar `parseLook`/`lookOfApp`, the 16-box figure in one draw, posing a
  figure, exactly one source per slot, carried holds, hold extras, kicks - without `fasc` and with `jolt` a flinch at
  the sound and light only (audit E3)); 5.1-5.2, 5.4-5.5 (helpers, `SEATS`, the `out` argument, `holdLying`,
  `holdGroup`, `holdSpeed`, `HOLD_KINDS` derived, the neutral envelope G9 over every registered pose x the 32 modes x
  sg, sa in {0, 1} x every kick); the pose registry (`registerPose(name, {pose, head, recline, lying, speed, group,
  checks})`, unknown holds dispatched to it) and `poses_all.js` (imports `poses.js` and every pose module; WP-31 fills
  the list); crown sockets read from `KIND.crown` by `tether.js`; the garment rule (torso, waist, hips always in garment
  colours); stand-ins for the 14 holding kinds (CLIENT 6.34's seats and modes); the crowd LOD.
* **Files.** `web/js/hollow/standins.js` (new), `web/js/hollow/poses.js`, `web/js/hollow/poses_all.js` (new),
  `web/js/entities.js`, `web/js/hollow/index.js` (`kick`, `holdExtras`, `carriedFrame`, `serviceTarget`),
  `web/js/hollow/tether.js`, `tests/test_hollow_standins.py` (new: 11.1 #9, #10), `tests/test_hollow_people.py` (G9 over
  the registry; crowd agreement within 2 cm; the pose modules' `checks`).
* **Depends.** WP-09, WP-10.
* **Acceptance.** `test_hollow_standins.py` (`parseLook` over 2,000 fuzzed strings never throws; no look ever puts skin
  on the torso, waist or hips; one source per slot as an entity enters, leaves and crosses `lod.crowd`),
  `test_hollow_people.py` (G9 incl. the seated echo; crowd agreement; `holdGroup` back to exact zeros),
  `test_hollow_ufo_client.py` (crown cables), `test_hollow_devices.py`; the people gallery's `holds` and `standins`
  sheets read.
* **Size.** L (~2.5 agent-days).

### WP-20 Framework v2: records, tile, looks, decks, migration (FRAME, I-D)

* **Goal.** The device record and the tile carry what the factory needs (looks, geometry, deck power, the private-state
  split, the temperature band, consoles) and old saves keep working.
* **Implements.** Integration F-14 (`dev["st"]` published and stepped; `dev["proc"]`, `dev["p"]`, `dev["locks"]`,
  `dev["sab"]`, `dev["looks"]`; runtime-only on `Devices`: `traces`, `logs`, `say` (G-9), `lockrt`, `holding`, `offers`,
  `sent`, `panels`), N-7 (published `fault`/`broken`, `st.gr`, `st.clue`), G-1 (the looks: `dev["looks"][slot]` at every
  put, `put_record` and transfer, cleared at release, from `sm["hl"]` cached at taking or prefill; `tile.lk`), 3.8 (the
  tile `{type, kind, dev, v, f, occ (<= 16), pw, st, cfg, lk, g}`; `g` = `sc`, `ax`, `var` and the I-3 fields, with the
  Lavage's `len` - audit 2.1 #1), F-7 (`pw` = `economy.power_at` when `dev["on"]`; deck 0 reads deck 1), F-9
  (`body.temp_band` replaces the fixed hall clamp in `Devices._body`), `Devices.make`'s transforms of spec v2 (`sc fp
  path walk wheel hub hang gates peal spire gut mask_seat chute station`), `Devices.at(cell)` resolving `hpart` consoles
  (N-4) and `by_console`, the snapshot's `hold.k` per slot from `KindSpec.pose` (P-5); audit 3.2's existing saves: v1
  records' private keys found in `st` are read in both places and moved on the first write; `ah["end_t"]` missing is set
  lazily on first touch to now plus the remaining `session_s`, never 0 (the clock itself is WP-21's); `mark == "scar"`
  reads as faded (WP-08).
* **Files.** `sentient/hollow/devices.py`, `sentient/hollow/hooks.py` (`hold.k`), `tests/test_hollow_framework2.py`
  (new), `tests/test_hollow_saves.py` (new), `tests/data/save_v1/` (new: a small save made at M0 from mainline by a
  scratch script - one v1 hive with held women and a scarred mark - and copied in).
* **Depends.** WP-13, WP-05.
* **Acceptance.** `test_hollow_framework2.py` (looks written and cleared at every put, release and transfer and
  published as `lk`; `tile.g.sc` equal to `body_at` frames minus the anchor within 1 mm; `pw` per deck incl. deck 0; the
  temp band; `Devices.at` on a console; `hold.k` per slot (arbour/healer via a synthetic kind)); `test_hollow_saves.py`
  (v1 hives restore, held women keep their places, nobody rotates at load, the scar reads faded, records migrate on
  first write); `test_hollow.py`, `test_hollow_safety.py`, `test_hollow_body_devices.py`, `test_hollow_work_devices.py`,
  `test_hollow_devices.py`.
* **Size.** M-L (~1.5 agent-days).

### WP-21 Panel v2 integration, guard v2, the session clock, the RX rule, the 14 tables, the fuzz (FRAME, I-D)

* **Goal.** The panel v2 engine wired into the game with guard v2, the session clock, the RX rule and the alarm door;
  the 14 v1 kinds on v2 tables; the fuzz that proves the player never starts or intensifies harm.
* **Implements.** CONTROLS 6.1's `devices.py` changes (the Kind hooks with safe defaults: `exposure`, `session_s`,
  `give_back`, `emergency`, `vals`, `find`, `retune`, `do_<verb>`; `Devices` routes `hdev_open` v2, `hdev_focus`,
  `hdev_act`, `hdev_cfg`, `hdev_preset`, `hdev_find`, `hdev_close`; `step` -> `panel.tick_live`, `push` ->
  `panel.on_push`, `send_panel` -> `panel.send_open`; wave 0's `verb_refusal` keeps its first three steps). Integration
  **F-1** (the session clock: `ah["end_t"]` set at `put`, `put_record` and a kind's new session, mirrored in the index's
  taken record, only ever lowered; at `end_t` the kind eases and `cantor.ask(..., "done")`) with the audit's **F3**
  framework bound (at `end_t + 0.5 gh` with no move the restraints open and she is set down at the stand, her order
  kept; niches and recovery kinds exempt) and **F4** (a care verb that slows a goal session lowers `end_t` to the
  projected finish at the hive's rate; an eased goal session counts as complete for scheduling). **F-2** the RX rule
  (`_leftovers` calls `give_back` then `on_free` on every way out but death) extended by **D4** (I-RX: no body field
  worse after a release than before; the Memory Loom's fade runs inside its `give_back`). **F-4** (`conscious_floor` 0,
  the validator). **F-5/F-6** (`alarm.py`'s `raise_alarm`/`found` re-exported by `devices`; `manager.on_freed`, the
  frame's halt, the dynamo's jam and the organ's chord through it; nothing raised or recorded in creative mode). **F-8**
  (no up-dial cap raises an exposure component). CONTROLS 3.5's trap rule with the audit's **F6** for the v1 Dynamo
  (`jam` only with nobody in the wheel, or the release proven on a jammed drum; I-TRAP cases). CONTROLS 4.4: the 14
  kinds' v2 tables with their `exposure`, `session_s`, `give_back` (the frame's gland always gives its blood back),
  `emergency`, Looks (WP-11's common fields), labels "Starve the gland" (A8) and "Stay the banding" (A2). `manager.py`:
  the message tuple (`hdev_focus`, `hdev_find`, `hdev_preset`), `free_person` refuses a sequence kind's direct free
  ("Open her device's panel to free her."), `debug()` adds `REFUSED` and `MONOTONE`. `hooks.menu`: `free_panel`.
  `sim/player.py`: `hdev_presets` (default `{}`, saved, `clean_hdev_presets`). The fuzz: CONTROLS 7.2 with the audit's
  widened **I-CARE (F1(5))** - every verb of every class, every captive of the hive held or not, over the effect's full
  window (the line's hours, the lockout's, until the black start or the regrowth), against the twin (WP-05's
  `hivetwin`), FAILED decks included (D3); audit 3.3's budget: stand-ins stepped directly, `FUZZ_N` default 60 with a
  rotating seed per kind per run (printed), `--full` the nightly matrix.
* **Files.** `sentient/hollow/devices.py`, `panel.py`, `panel_text.py`, `alarm.py`, `manager.py`, `hooks.py`,
  `sentient/sim/player.py`; the v1 modules `dev_berth.py`, `dev_frame.py`, `dev_cocoon.py`, `dev_loom.py`,
  `dev_memory.py`, `dev_cradle.py`, `dev_organ.py`, `dev_dynamo.py`, `dev_maw.py`, `dev_echo.py`, `dev_vine.py`,
  `dev_fixtures.py`; `tests/test_hollow_panel.py` (world sections), `tests/test_hollow_controls_fuzz.py` (new),
  `tests/test_hollow_safety.py` (`sec_verbs` from the v2 tables; junk `arg` and `ph`), `tests/test_hollow_creative.py`
  (the I-ALARM pair), `tests/test_hollow_body_devices.py`, `tests/test_hollow_work_devices.py` (their panel
  expectations), `tests/test_hollow_devices.py` (the v1 panel section kept for the legacy path). Two agents in sequence
  on one branch: the integration first, then the 14 tables.
* **Depends.** WP-20, WP-11, WP-05, WP-14 (`manager.py` free).
* **Acceptance.** `test_hollow_panel.py` (`--unit` and `--world`: every device of a large v2 hive opens and lives 30
  real s without an error; one release sequence per family end to end), `test_hollow_controls_fuzz.py` (default < 90 s:
  I-MS with `held_after` and the projected exit, I-GUARD, I-OUT, I-PREFIX, I-TRAP, I-CARE widened, I-QUIET, U-EXP for
  the 14), `test_hollow_safety.py` (2,622+ junk verbs reach nothing), `test_hollow_creative.py`,
  `test_hollow_body_devices.py`, `test_hollow_work_devices.py`, `test_hollow.py`, `test_hollow_devices.py`,
  `test_hollow_panel_client.py`.
* **Size.** L+ (~4 agent-days; ~3,000 lines).

### WP-22 Cantor v2 (ECON, I-D)

* **Goal.** The needs-driven Cantor v2 for gen-2 hives: special allocations, orders, missions, notes - never a harsher
  answer, never more held hours from the player's acts.
* **Implements.** ECONOMY 5 on top of WP-06: `cantor.decide` dispatches on `gen` (v1 kept), 5.7 special allocations (the
  Heart's handover - flow 0.25 for 60 clock s - and a replacement that always passes the full gate: rested, fed, warm,
  nerve >= 0.5, held two days (audit **F1(3)**); while nobody qualifies the heat main runs on the comfort lamps; the
  Yoke's pairs from ties and a defiant pair parted; the Lattice's cross-check; the Thorn's press at the peak; the
  Bloom's tonic plan; Consoler prep seats), 5.8 orders v2 (prio replace, `fb`, `after`, `call`, staleness), 5.9 missions
  v2 (takings, serum at departure and the undosed rule, a launch spends 0.6, a false sum fails the next mission; O-4's
  default: a lure's bait leaves the hoard with its identity and the town records nothing), 5.11 notes (with F2's
  answers), 5.12 `cantor.view` and `verdict` (G-18); audit **F1(6)**'s default (wounded units mend more slowly when
  ichor is short; the ichor target never rises with wounds), **F3** (a capsule's wait re-opens the decision at 1 gh),
  **D6** (an allocator chain: one woman offered every draw kind back to back as their gates allow never exceeds the
  daily draw budget of `kindspec.draw_kinds()` on `med.draw_t`).
* **Files.** `sentient/hollow/cantor.py` (the v2 path), `sentient/hollow/alloc.py`, `tests/test_hollow_cantor2.py`
  (A8-A10, A12 on the real registry).
* **Depends.** WP-13, WP-06, WP-05.
* **Acceptance.** `test_hollow_cantor2.py` (A1-A12; A12 <= 3 ms on the real registry plus the 47-kind model; F1(2)-(4),
  F1(6), F2, F3, D6), `test_hollow.py`, `test_hollow_holds.py` (v1 Cantor unchanged), `test_hollow_registry.py` (R-11).
* **Size.** L (~2 agent-days).

### WP-23 Castes v2 (MINDS, I-D)

* **Goal.** The castes work the factory from a chore index: crews per deck, handoffs, calls, perception, floor orders
  first.
* **Implements.** ECONOMY 6: `chores.py` (ChoreSpec evaluation; the chore index on `Devices`, refreshed on work and on
  touch; `chores.offer`; `chores.do(H, hive, dev, job, by)` - materials all-or-nothing, the hive's hand only, done only
  when the effect returns True; the v1 jobs as ChoreSpecs; R6 + G-8 (`service`, `breathe`, the extended `restart`) +
  G-19 (`wall`)); 6.2 each caste's candidates from the index (no full scans); 6.4 crews per deck and home decks (Keepers
  6/9/12, Wrights 5/7/9, Drones 4/5/6, Sentinels 3/5/7, plus the surface castes) as `chores.crews_v2(H, hive, rng)`,
  legs and `HollowHandoff`, `HollowCall` (a Keeper at the Carillon), `HollowCalled` (a captive walking a call); 6.5
  perception (a frantic woman -> a Consoler order; disquiet -> a Censer breath); integration N-10 (job names; the action
  names `put take read round call launch inspect study`), G-2 (`tend` state for the snapshot), F-6 (no Keeper candidate
  or Sentinel answer raised by the hidden player); audit **D1(b)** (a floor order outranks every other Keeper task,
  crosses decks at once and, after 10 clock s, uses a Throatway capsule to the recovery wing with the guard on her - the
  capsule once the Throatway is live, walking until then), **F3** (a captive's capsule launches only once the far deck's
  Keeper is reserved: the reservation API); ECONOMY 4.5's castes rows (`alien_mind._wright/_drone/_keeper`,
  `alien_actions.HollowTend ._do` -> `chores.do`, `HollowLead`'s fallback -> `kindspec.fallback_for`,
  `holds._work_devs/_task_ok/_assign` via `kindspec.CROWNED`, `alien_mind._bg_orders`).
* **Files.** `sentient/hollow/chores.py` (new), `alien_mind.py`, `alien_actions.py`, `holds.py`,
  `tests/test_hollow_castes2.py` (new), `tests/test_hollow_aliens.py` (new jobs in the castes' wants). Doc delta:
  `docs/hollow.md` (castes v2). The manager's crews call and the snapshot fields are wired by WP-30.
* **Depends.** MG1 (the files WP-02 held), WP-22 (orders v2; develop against its interface, merge after it).
* **Acceptance.** `test_hollow_castes2.py` (C1-C8 on a small v2 world, ~60 s; C4 with the 1-gh wait; C2 the player and
  strangers refused; C3 unseen fallbacks; C8 <= 1 ms of mind per alien a tick), `test_hollow_aliens.py`,
  `test_hollow_holds.py`, `test_hollow_creative.py`, `test_hollow.py`.
* **Size.** L (~2.5 agent-days).

### WP-24 Captive mind v2: MindSpec, the ambient record, social life (MINDS, I-D)

* **Goal.** The captive's mind reads every kind from its MindSpec, hears the factory (the ambient record) and lives a
  social life among the held.
* **Implements.** ECONOMY 7.1 (MindSpec -> `captive_mind`'s tables built at import for every kind that has one; the 10
  v1 kinds keep their branches through rows that name them), 7.3 (context and drives v2: the new med fields, the ambient
  record), 7.4 (will channels through `kindspec.will(ah, flag, bg)`), 7.5 (`ambient.py`: the per-deck record and its
  words, one per 20 real s, in the world only; `on_return` after a stopped heart), 7.6 (`social.py`: ties, rumours,
  whispers in the world and the background, solidarity, collusion, plans, contagion; bounded; appends to `Devices.say`,
  G-9), 7.7 (the loader of `klines/*` into `captive_lines.LINES`/`THOUGHTS` and
  `captive_mind.P_DEVICE`/`WORDS`/`PAINS`), G-11 (`captive_mind.PHRASE_FX` with CONTROLS' numbers; the `phrase` and
  `tap` events); audit **D8** (`_scar_note` counts only `distressing` kinds - never the Lavage, the Drover, the Orchard,
  the Somnarium or the Consoler - and its fade is stated), **D4** (`memgap` fades within 5 game days), **F2** (contagion
  and rumours never lead to a harsher answer); `tests/test_hollow_lines.py`'s `DEVICE_MODES` built from the dump.
* **Files.** `sentient/hollow/captive_mind.py`, `captive_lines.py`, `ambient.py` and `social.py` (WP-05's stubs),
  `klines/__init__.py` (new: `KINDS = ()`), `tests/test_hollow_minds2.py` (new), `tests/test_hollow_captive_mind.py`,
  `tests/test_hollow_lines.py`.
* **Depends.** MG1, WP-08, WP-03, WP-20 (`Devices.say`).
* **Acceptance.** `test_hollow_minds2.py` (M1-M8 for the v1 kinds and a synthetic MindSpec kind; M6 rates within 20 %
  over 2,000 s; M7 word scans over every new string and rumour; M8 <= 0.05 ms a held captive a tick),
  `test_hollow_captive_mind.py` (the persona test still iterates `KIND_MODES`: the 18+ rule for every kind),
  `test_hollow_lines.py`, `test_hollow_words.py`.
* **Size.** L (~2.5 agent-days).

### WP-25 Decks, the plan message, conduits, levels, tanks, buds, the map (CLIENT, I-D)

* **Goal.** The browser understands the three decks: culling by deck and well, the plan's conduits and capsules, live
  tanks, growth husks, walking pending moves, a per-deck map.
* **Implements.** CLIENT 3.7 (deck culling from the plan: wells incl. `bell` and `spire`, portals, `visibleAt`, `span`,
  decks 0-3 and `null` for a v1 device (N-1), `hub.hides` for people on other decks), 3.9 (conduits from the plan's
  runs, the breath and the beat, capsules in transit along `stations[].s`, sparks and beads, line shafts; the living
  hall's uniforms in `world.js`; the Vigils' lamps `uLamps` with a cap a frame); integration P-1/P-2 (the `plan`,
  `levels`, `bud` messages); tanks drawn **live** from `levels` (audit 2 #5, O-5 closed); buds drawn as a chitin burl or
  crystalline husk that thickens with `gr` and cracks (audit A5), batched per deck; audit 2 #5 (pending moves on the
  player's deck as stand-ins walking their legs, from WP-17's `moves`); audit 2 #10 (a per-deck map layer from the plan
  - halls, stairs, portals -, markers carry their deck, lit glyph plaques with the translation line at junctions from
  `halls[].name` and portals).
* **Files.** `web/js/hollow/decks.js` (new), `web/js/hollow/conduits.js` (new), `web/js/hollow/index.js` (the four
  messages, `visibleAt`), `web/js/entities.js` (deck hiding), `web/js/world.js` (living-hall uniforms), `web/js/map.js`
  (the per-deck layer and markers), `tests/test_hollow_decks.py` (new: CLIENT 11.1 #6, #13, tanks, buds, levels, moves,
  the map layer, on a synthetic plan).
* **Depends.** WP-18, WP-19, WP-14 (message shapes).
* **Acceptance.** `test_hollow_decks.py` (< 4 s: other decks hidden; the column's devices seen from a landing; a portal
  shows both decks; nothing culled without a plan or under the overseer camera; conduits <= 4 draws a deck plus the
  instancers; a capsule monotone along its path and arriving at `dur`; sparks <= 32 a deck; tanks follow `levels`; a bud
  thickens and is dropped when the anchor appears; walking stand-ins; the map layer per deck),
  `test_hollow_factory_client.py`, `test_hud.py --no-browser`; the tour's `deck*` groups on a v2 hive read (WP-27's
  tool).
* **Size.** L (~2.5 agent-days).

### WP-26 Chores, fx and sound (CLIENT, I-D)

* **Goal.** The Hollow visibly at work (chore poses and props), the generic factory effects and the factory's sounds and
  landmarks.
* **Implements.** CLIENT 7 (`chores.js`: import-free styles, `chorePose`, `CHORE_STYLES`, props; `person.js`: `s.tend`
  -> `chorePose` and props, the legs together; the device reactions from `f.tend`; integration 2.4's job names), 8 (the
  generic new fx in `fx.js`: `hollow_vent`, `hollow_jam`, `hollow_grow` (the husk cracks), `hollow_overload` (sparks and
  a shriek, no flash), `hollow_hold_noise`, `hollow_flask`, `hollow_missing`; per-kind fx visuals belong to the kind
  modules' `onFx`; the 16 `audio.js` helpers of 8.3; the landmarks of 8.4; the nearest-three-plus-two-landmarks rule),
  the called walk's dazed gait as required (audit 2 #5; `called: 1`), the aliens' work animation.
* **Files.** `web/js/hollow/chores.js` (new), `web/js/person.js`, `web/js/hollow/fx.js`, `web/js/audio.js`,
  `tests/test_hollow_chores.py` (new: 11.1 #11, #12 and 11.3's chore checks), `tests/test_hollow_ufo_client.py` (fx
  kinds and audio helpers).
* **Depends.** WP-18, WP-19 (`test_hollow_ufo_client.py` passes from WP-19 to WP-26).
* **Acceptance.** `test_hollow_chores.py` (every style finite for 3 s at 30 fps; reach styles within 0.35 m of the
  service point; unknown jobs fall back; legs together; the called gait), `test_hollow_ufo_client.py`,
  `test_hollow_people.py`; the people gallery's `chores` sheet read.
* **Size.** M-L (~2 agent-days).

### WP-27 Visual tooling v2 (CLIENT, I-D)

* **Goal.** The galleries and the tour that every wave's pictures come from, with the content gate in every review and
  no output inside the repository.
* **Implements.** CLIENT 10 (output-path rules - refuse a path inside the repository; the devices gallery v2: sheets,
  rows, fx, panel, `report.json`, `--compare`; the people gallery `holds`, `standins`, `chores`; the tour v2: `--found
  size:doctrine`, the groups `surface deck1 deck2 deck3 kinds standins night dark column chores ufo`, `tour.json`,
  `review.md`), CONTROLS 7.4 (the panel sheet in `hollow_ui_shots.mjs`); audit A3 (the review's content gate gains "no
  person enclosed in a fleshy sac or pod; no hatching image; no wet or damp look"); audit 3.4 (frame time per shot; a
  GPU browser when one is present, else SwiftShader numbers labelled as an upper bound).
* **Files.** `tools/hollow_devices_gallery.mjs`, `tools/hollow_people_gallery.mjs`, `tools/hollow_tour.mjs`,
  `tools/hollow_ui_shots.mjs`, `tests/test_hollow_tools.py` (new, < 10 s: each tool refuses an output path inside the
  repository and prints its default outside it).
* **Depends.** WP-18, WP-19, WP-12; the tour's API (WP-14).
* **Acceptance.** `test_hollow_tools.py`; the galleries on the 14 kinds into scratch; the tour `--found medium:labor
  --only surface,deck1,deck2,deck3,kinds` on a v2 hive (v1 kinds) writes `tour.json` and `review.md` (with the content
  gate) into scratch.
* **Size.** M (~1.5 agent-days).

### WP-28 Med v2, recovery, the floor ladder, the floor fuzz (FRAME, I-E)

* **Goal.** Every vital and every new med field sits under the floor's ladder and recovers; a let-out woman stays
  guarded; the floor fuzz proves no death and no lasting harm, in and out of the world.
* **Implements.** ECONOMY 8.1 (the ladder per kind and quantity, F-3), 8.2 (recovery kinds v2, `recovery_for`, the same
  deck first, the 24 m transfer rule, a prio-3 order otherwise), 8.3 (the new med fields `tone hb plt titre dose mob
  grade band calls`, their drift out of devices and their rates in the cradle: `dev_cradle.OUT`/`IN_CRADLE`), 8.4 (the
  recovery reserve's asks), 8.5 (the fuzz over every live kind: 13 profiles x {40x, 200x} x 2 game days); the audit's
  **D1(a)** (a let-out woman keeps a light `tended` record until she is in a recovery device - the lethal-step guard,
  the fed clamp and the hall's temperature band stay on her; no procedure, no restraint; anyone may free her), **D1(d)**
  (a floor fuzz per deck with every Keeper busy and the deck in SHED - the stand-in part; the world part is WP-30's),
  **D6** (F-Z also out of the world at the far and remote tiers with one-day steps, then `catch_up`; a hive unloaded for
  days and reloaded; the per-woman daily draw budget over `kindspec.draw_kinds()` on `med.draw_t` - frame, Orrery, Thorn
  press, Spinneret, Bellows, Bloom), **D7** (`calls` and `hush` capped at 0.45, or faded at -0.35 a day; the fade claims
  agree with the rates), F-11 (the purged cradle's waiver).
* **Files.** `sentient/hollow/devices.py` (the `tended` record, the ladder hooks), `sentient/hollow/dev_cradle.py`,
  `sentient/hollow/kindspec.py` (the draw budget, `rested`), `tests/test_hollow_floor2.py` (new: F-L, F-R, F-Z, F-B,
  D1(a), D1(d) stand-in, D6, D7; `--kind`, `--full`).
* **Depends.** WP-21, WP-24, WP-22.
* **Acceptance.** `test_hollow_floor2.py` default (< 120 s: the 14 v1 kinds with a rotating seed; F-L from the registry
  with the session end; F-R; F-B for every new field out and in the cradle; D1(a): a let-out woman left 12 gh on a cold
  dark deck stays above every hard mark; D6; D7), `--full` (nightly); `test_hollow_safety.py`,
  `test_hollow_body_devices.py`, `test_hollow_registry.py`.
* **Size.** M-L (~2 agent-days).

### WP-29 The balance harness (ECON, I-E)

* **Goal.** The headless economy harness on the real registry: the tuning tool and the short balance suite every wave
  runs.
* **Implements.** ECONOMY 10 (the harness on the real registry and the real out-of-world code paths; JSON and CSV
  outside the repository; H1-H13; the scenarios of 10.4); audit 3.3 (the test runs 3 game days x (small, medium, large)
  x (labor, harvest) in < 10 s; the 30-day matrix is a tool run); the **live-subset mode** used by every wave (2.0):
  targets checked only for live producers and consumers; a line without a live producer is checked for its fallback
  instead.
* **Files.** `tools/hollow_economy.py`, `tests/test_hollow_balance.py` (new).
* **Depends.** WP-15, WP-16, WP-17, WP-22, WP-05.
* **Acceptance.** `test_hollow_balance.py` (< 10 s; H1, H2, H4, H5 relaxed, H6, H7, H9 short forms; the `decline` short
  run without deadlock; scenarios of kinds not yet live skipped with a printed note); `tools/hollow_economy.py --size
  large --doctrine labor --days 30 --seed 3 --out <scratch>` writes its JSON and CSV in scratch.
* **Size.** M (~1 agent-day).

### WP-30 Wiring and world tests (FRAME, I-E)

* **Goal.** Everything built so far is called from the game: the v2 beat, founding, the messages, crews, the snapshot
  fields - and proved in headless worlds.
* **Implements.** The call sites into the new modules, in one package so that `manager.py` and `hooks.py` have one owner
  at a time: `manager._hive_beat` dispatches on `gen` (v1 frozen verbatim as `_hive_beat_v1`; gen 2 -> `beat2.run`);
  `_found` v2 -> `economy.init_eco(hive, plan)` (every v2 key, ECONOMY 1.3); `_record2` makes records for
  `kindspec.live` kinds and `hive_gen2`'s `reserved` lists the non-live (0.4); the `levels` message every 2 real s
  within 220 m when anything changed (P-2), `bud` (WP-16 through `send_bud`), `moves` (WP-17); `_people` v2 ->
  `chores.crews_v2`; `_prefill` and `first_station` -> `kindspec.prefill_fav`/`first_station_v1` with the entry gates
  (v1) and `alloc.place_one` (v2) (ECONOMY 4.5); `hooks.snapshot`'s `tend`, `called`, `band` (P-5); `Devices.touch` ->
  `chores.refresh`; the admin `power` op (G-14). World tests: a small and a large v2 hive (v1 kinds live) in a headless
  world, 2 game days at 40x with the player on each deck: the economy settles, castes work on all three decks, a growth
  into an alcove, the four messages, B-EQ (watched vs unwatched within 10 % staffing, 15 % stocks), B6 (near beat <= 8
  ms max with three v2 hives close together and the player inside one; far <= 12 ms), save and reload mid-run, D1(d)'s
  world part (every Keeper busy, a deck in SHED), no error (`errors._seen` filtered), no death, no hard mark held.
* **Files.** `sentient/hollow/manager.py`, `hooks.py`, `devices.py` (the index touch), `hive_gen2.py` (`reserved`),
  `tests/test_hive_gen2.py` (the reserved view), `tests/test_hollow_factory_world.py` (new). Doc delta: `docs/hollow.md`
  (the v2 beat and the messages), `docs/testing.md`.
* **Depends.** WP-14, WP-15, WP-16, WP-17, WP-21, WP-22, WP-23, WP-24, WP-25 (message shapes), WP-28.
* **Acceptance.** `test_hollow_factory_world.py` (~5 min, heavy lane), `test_hollow.py`, `test_hollow_aliens.py`,
  `test_hollow_holds.py`, `test_hollow_creative.py`, `test_hive_gen2.py`, `test_hollow_background.py`, and the
  non-Hollow `smoke_server.py`, `test_creative.py`, `test_map_creative.py`.
* **Size.** L (~2.5 agent-days).

### WP-31 The per-kind runner and the registry stubs for the 33 kinds (REG, I-E)

* **Goal.** Every shared registry learns all 33 kinds at once, as stubs, so each device package touches only its own
  seven files; the per-kind runner every package must pass.
* **Implements.** Section 0.3's layout and Appendix B's inventory, the registry part in **one commit** (audit 3.2): the
  34 block rows (ids 485-517 in the selection's order, then `hollow_socket` 518; LAYOUT 8.5's label, shape, rgb, light)
  and the id pin extended to 519; the 13 item keys with sprites (integration 3.6; `hush_resin` never usable on a
  person); the 33 sigils (CLIENT Appendix B) and the non-carpet anchor textures; the 33 `kspec` stub rows (identity,
  `alien`, the amended `describe`, `gen=(2,)`, `tier`, `module`, `deck`, `hall`, `block`, `slots`, `holds`, `capacity`,
  `pose`, `crowned`, `care`, `st` (integration 2.2), `doctrine.wants`, `distressing`, `live=False`); 33 `dev_<key>.py`
  stubs (a `from_spec` bones class, so `set(D.KINDS) == set(SPECS)`, R-2); 33 `klines` stubs; 33 `tests/kinds` stubs; 33
  client `kind_<key>.js` stubs (`stubKind`, `stub: true`) imported by the four aggregators; 33 `pose_<key>.js` stubs (a
  neutral placeholder from `body.posture`) imported by `poses_all.js`; 33 `docs/hollow-kinds/<key>.md` stubs and, in
  `docs/hollow.md`, the kinds index and the cross-kind tables generated by the new `tools/hollow_docs.py --out` (R-9);
  `tests/test_hive_gen.py`'s every-kind rule restricted to the v1 kinds (its generator and pin untouched). **The
  runner** `tests/test_hollow_kind.py` (`--kind <key>`, `--live`, `--all`, `--world`): the generic, registry-driven
  suite every live kind must pass - U1 registered over its bones, `st0` needs no other key; U2 only its documented body
  fields move, at the documented rates (a halted twin, deep-copied `Body.to_json()`); U3 no death from the worst start
  for two game days at scale 20; U4 every event word appears and reaches her mind; U5 outputs are real items, counted,
  delivered, with their fx; U6 its offers exact, every unoffered verb refused with nothing changed, hive levers refuse
  the player; U7 `snap`/`vitals` keys; U8 `bg` closed form (one 1200 s step = 1200 one-second steps within 0.01); U9
  record I/O only at a session's end; U-E makes/eats at the registry's rates within 2 % over a game hour, scaled by
  `ECO.rate`, nothing in SHED; U-W every will flag read (flag 1.0 vs 0.0 within 5 %); U-C its chores open and close,
  their effects, their unseen fallback; U-M every mode and event reached; G1 touches known and non-intimate; G4 a
  17.9-year-old woman and a man refused by `put` and `put_record`; G5 her items are not clothes after entry; then the
  kind's `tests/kinds/<key>.py`. `--world` founds a small v2 hive with the kind live (F6 admin), lets prefill or the
  Cantor occupy it, runs one of its chores, opens its panel and lives 30 real s, completes a release sequence.
* **Files.** `sentient/world/blocks.py`, `sentient/items/items.py`, `web/js/sprites.js`, `web/js/textures.js`,
  `sentient/hollow/kspec/__init__.py` (+ 33 new rows), `sentient/hollow/klines/__init__.py` (+ 33 new), 33 new
  `sentient/hollow/dev_<key>.py`, `tests/test_hollow_kind.py` (new), `tests/kinds/__init__.py` (+ 33 new),
  `web/js/hollow/kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`, `kinds_every.js`, `poses_all.js`, 33 new
  `kind_<key>.js`, 33 new `pose_<key>.js`, `docs/hollow.md`, 33 new `docs/hollow-kinds/<key>.md`, `tools/hollow_docs.py`
  (new), `tests/test_hive_gen.py` (one rule), `tests/test_hollow_registry.py` (R-1 over 47, the pin, stub consistency,
  R-9). The stubs are generated by a script kept in scratch (`/tmp/.../factory/runs/wp31/gen_stubs.py`), its output
  reviewed.
* **Depends.** WP-30, WP-18, WP-19, WP-24, WP-12, WP-11, WP-03.
* **Acceptance.** `test_hollow_registry.py` (R-1..R-12 over 47; ids 485-518 in order; stub consistency; R-9),
  `test_hive_gen.py` and `test_hive_v1_pin.py` (unchanged v1), `test_hive_gen2.py` (`reserved` = the 33 non-live kinds'
  placements; no hive builds a non-live kind), `test_hollow_devices.py` (every block kind has a `KIND`; stubs build),
  `test_hud.py` (every texture has a painter), `test_hollow_factory_client.py` (#1: a stub only for a non-live kind),
  `test_hollow_people.py` (G9 over 47), `test_hollow_kind.py --all` (the 14 v1 kinds pass the generic suite where it
  applies), `test_hollow_words.py`, an item check (every new item has a sprite; `hush_resin` has no use on a person).
* **Size.** L (~2 agent-days).

### WP-32 The infrastructure gate (GATE, I-E)

* **Goal.** Prove the infrastructure before the first kind, then merge and push.
* **Content.** The full sweep of 4.3 and the non-Hollow suites of `docs/testing.md` on the `factory` tip, serialized on
  the lanes; every infrastructure-owned audit finding of section 9 has its named test green; a **template spike**: a
  verifier fills a throwaway `orrery` package from the stubs in a scratch worktree (never merged) far enough to prove
  the per-kind template - runner, fuzzes with `--kind`, galleries, `live` gating, docs generator - and lists any
  template defect as a fix before D1; the agent budget and the lane locks exercised. Then `factory` is merged into
  mainline and pushed (4.7).
* **Size.** M (two verifiers, ~1 day).

---------------------------------------------------------------------------------------------------------------------

## 2. The device waves (D1..D6): one package per kind

### 2.0 The package template (every kind; the per-kind sections below add to it)

**Files - exactly seven, all created as stubs by WP-31; nothing else may change:**

| file | holds |
|---|---|
| `sentient/hollow/kspec/<key>.py` | the full KindSpec row of integration 3.1's schema: identity, placement, block (unchanged from the stub), slots, pose, power, economy (`makes`, `eats`, `stores`, `heat`, `mult`, `tray`), `st` (integration 2.2's keys and steps), `session` (with `cap_h`, `min_h`, `cap_vol`, `kind`), `exit`, `entry`, `fit`, `med`, `stops`, `body` (`fed`, `warmth`, `exertion`, `temp_band`, `touches` - non-intimate, CLIENT 0.2's sites -, `stasis`, `conscious_floor` 0.0, `posture`), `chores` (ECONOMY R6 + integration G-8 and 2.3), `mind` (ECONOMY 7.2: modes, `hm`, `spec`, `class`, `scores`, `events`, `will`, `reads`, `bg`, `context`, `words`, `pains`, `persona`, `body_text`, `lines`), `social`, `amb`, `doctrine`, `distressing` (audit D8), `live` (False until the definition of done holds) |
| `sentient/hollow/dev_<key>.py` | the procedure: `st0` (needs no other key), `on_enter`, `tick` (real-time floors on chatty events, proven at 60x), `ease`, `bg` (closed form), `work` (unseen-chore fallbacks), `catch_up`, `on_free`, `give_back` (the RX rule: what the device holds of her body; every induced effect ended - D2, D9), `emergency`, the hive levers (`restart`, `unjam`, ...: the hive's hand only), `session_s` (F-1; F4 for goal sessions), `exposure` (honest: U-EXP), `vals`, `shown` (push steps = `st` steps), `scores`/`feel`/`body_text` if its mind uses them, one `do_<verb>` per verb, the readers of every will flag (`kindspec.will(ah, flag, bg)`), and its `controls = Controls(...)` table (CONTROLS 4.x, with integration 2.2's renames, the framework verbs, its Looks section on top of `panel.LOOKS_COMMON` - audit 2 #4 -, presets, logs, exposure); effects only through `ECO.sabotage`/`ECO.take_loot` (3.9) and fx only through `dev_cradle.fx`; body writes only through `devices.body_parts`/`ache`/`sense` |
| `sentient/hollow/klines/<key>.py` | `LINES` (`"<key>.enter"`, every mode with a line gap, every event key: >= 4 unique `(plain, strong)` pairs, <= 110 characters, plain pre-modern speech, only the placeholders `{name} {rel} {full} {first} {town} {captor} {kin} {device} {job}`), `THOUGHTS` (>= 3 per key), `PERSONA` (her `P_DEVICE` text: never the rating rule), `WORDS` (panel mode words), `PAINS`, `DONE` (`(key, verb)` answer lines), `LOG` (telemetry templates with the glyph line's translation) |
| `tests/kinds/<key>.py` | the kind's own scenarios (its section's list), returning `[(ok, what)]` with values in the message |
| `web/js/hollow/kind_<key>.js` | the `KIND` v2 entry (CLIENT 3.1): `at`, `low`, `parts(q)`, `build`, `frame`, `tier`, `lod`, `far`, `batch`, `beacons`, `atOf`, `variant`, `span`, `seats` (equal to `tile.g.sc`), `slotFrame`/`carried` (moving kinds), `pose`, `hx`, `standin`, `service` (integration 2.4's jobs), `pick`, `sound`, `crown` (crowned kinds), `onFx` (its `hollow_*` visuals), the looks application, the lock clues from `st.clue`, `demo` (`st`, `st2`, `occ`, `g`), `reads` (= its `st` keys), `view`, `detail`, `cam`, `budget`, `checks` (its client checks); no allocation a frame, the light rule, fail soft |
| `web/js/hollow/pose_<key>.js` | `registerPose('<pose>', {...})` for each of its pose names (CLIENT 5.3's case; `head`, `recline`, `lying`, `speed`, `group` entries; numeric `checks` from CLIENT 11.3) - import-free but `./poses.js`; neutral (legs together, arms at the sides, crossed, forward or raised in front to a bar) |
| `docs/hollow-kinds/<key>.md` | the kind's page: what it is and does, its slots and poses, procedure and stops, session and exits, chores, verbs and their classes, dials, sequences, locks, looks, its mind (modes, will, events), lines keys, `st` keys, fx and sounds, items, the boundary notes that apply to it |

**Definition of done** (the verifier checks every line; only then `live=True`):
1. The registry: `test_hollow_registry.py` green with the kind live (R-1..R-12: its row complete in strict mode, its
   class attributes equal the row, `module == "sentient.hollow.dev_<key>"`, its verbs and effects compiled from its
   `controls`, its will flags read, its lines present, its docs rows generated).
2. The generic suite: `test_hollow_kind.py --kind <key>` (U1-U9, U-E, U-W, U-C, U-M, G1, G4, G5, and its own checks) and
   `--kind <key> --world` (heavy lane).
3. The controls: `test_hollow_panel.py --kind <key>` (I-DECL, I-WORDS, `sig`, spec <= 16 KB occupied, values <= 0.3 ms,
   offers, holds, sequences, locks, find, presets, I-RX through every `how`) and `test_hollow_controls_fuzz.py --kind
   <key>` (I-MS with `held_after` and the projected exit, I-GUARD, I-OUT, I-PREFIX, I-TRAP, I-CARE widened, I-QUIET,
   U-EXP).
4. The floor: `test_hollow_floor2.py --kind <key>` (F-Z 13 profiles x {40x, 200x} x 2 game days in and out of the world,
   F-L, F-B for its med fields, the draw budget if it draws).
5. The mind: `test_hollow_minds2.py --kind <key>` (M1-M4, M7: every mode reached, every event to her mind, every will
   flag read, the word scans), `test_hollow_lines.py`, `test_hollow_captive_mind.py --no-world` (the persona rule).
6. The economy and the Cantor: `test_hollow_cantor2.py --kind <key>` (its entry, exit and fit; A3 with a 17.9-year-old)
   and `test_hollow_castes2.py --kind <key> --unit` (its chores).
7. The browser: `test_hollow_factory_client.py --kind <key>` (11.1 #1, #3, #4, #5, #10-#12: budgets near and far, zero
   allocation, the light rule, carried holds, chores, fx), `test_hollow_people.py --kind <key>` (its pose checks, G9),
   `test_hollow_devices.py`, `test_hollow_shaders.py --kinds <key>` (browser lock).
8. Words: `test_hollow_words.py` (its files included).
9. Pictures, read with the Read tool (CLIENT 10.5, the content gate of 4.4): `node tools/hollow_devices_gallery.mjs
   --kinds <key> --sheets all --out <scratch>` (the 12-cell sheet, rows if batched, fx, panel and its interaction
   states) and `node tools/hollow_people_gallery.mjs --only holds,standins --kinds <key> --out <scratch>`; every cell
   ticked in `review.md` beside them.
10. Ownership: the package's diff touches exactly its seven files (Appendix C's check).

**Size** (each section gives its own): a hero kind ~1,700-2,000 lines (L, ~2.5 agent-days), a standard or row kind
~1,000-1,500 (M-L, ~1.5-2), a fixture ~1,000-1,300 (M, ~1.5).

**Within a wave.** At most five builders at once plus one verifier (section 5); a six-kind wave starts its sixth package
when the first builder finishes. Packages of one wave never depend on each other's code: a kind that reads a line or a
stock another kind of the same wave produces uses the line's fallback until that kind is live (the economy's rule,
ECONOMY 2.2's "fallback" column), and its own test sets the line directly.

**The wave's harness rule (the live-subset mode, WP-29).** A wave is checked for: no dead end among live producers and
consumers (lines without a live producer run on their fallback), H1 (no care debt older than a game day), H5 (no FAILED,
RELEASE <= 1 %), H7 (no floor in normal work), H12 (no deadlock), H13 (step size), and the wave's own scenarios. The
full targets H1-H13 are the integration wave's (WP-Z1).

**The closer `WP-Dn.Z`** (one agent, after the wave's packages are merged): runs the wave's harness checks and scenarios
and tunes within the wave's kinds (their `kspec` numbers; `economy.py`/`alloc.py` constants only with a note in the
report); fixes the formulas in `panel_math` (both languages and the parity test) that the verifiers flagged; applies the
wave's doc deltas (4.6) and pastes the regenerated `tools/hollow_docs.py` tables into `docs/hollow.md`; reruns the wave
gate's quick suites. The closer may edit any file of its wave's merged packages plus `panel_math.py`, `panel_math.js`,
`tests/test_hollow_panel_math.py`, `economy.py`, `alloc.py`, `docs/hollow.md`, `docs/testing.md`, `docs/client.md` - and
nothing while a package of its wave is still open.

### 2.1 Why these waves

* **D1 first: the spine** - every other kind reads its lines: power (Galvanic String; the Dynamo is v1), torque (the
  Stair: belts, the Carousel, the Ring, the Lavage, the Spark belt), sap (the Galley: doors, grilles, irises), pneuma
  and rhythm (the Lung: capsules, every output), flow, heat and temper (the Heart: every deck's warmth), and the
  people-mover (the Throatways). The audit's condition (3.1.4) holds: F1 (the Heart's replacement) and F3 (the capsule's
  wait) are framework rules landed in WP-06, WP-21, WP-22 and WP-23 before D1; F5 (no pacing) is settled before D1 by
  WP-01's errata and WP-04's load formula and built by the Lung's own package.
* **D2: care** - water (the Yoke), labour's beds and the shift clock (the Somnarium), gel and salt (the Palate),
  recovery (the Orchard, the Arbour) and light (the Vigils): the kinds the care reserve, the floor's recovery choices
  and the shift rosters need before the herd and the blood line load the factory.
* **D3: the herd on the Fold** - grading, the census, holding, calls (a second people-mover), hygiene and exercise; they
  need torque and sap (D1) and give the ledger every allocation reads.
* **D4: the blood line** - draws need recovery (D2), salt (D2), the ledger (D3) and the draw budget (WP-28).
* **D5: calm, the nerve trunk, the spark** - the calm and nerve lines multiply what exists; the spark needs torque.
* **D6: minds and the Masks' craft** - knowledge kinds that read the whole factory (the ledger, the hoard, designs,
  hands).
* The selection's suggested waves (10, 9, 7, 7) are kept in order and split to about six; the moves: the Ignition from
  the selection's wave 3 to D5 (it needs only torque; its charge is not needed before launches), the Palate from wave 3
  to D2 (gel and salt are care), the Arbour from wave 2 to D2 (recovery), the Ganglion and the Lattice stay late.

### Wave D1 - The spine: the column, power, motion and transit

| package | kind | block | deck: halls (LAYOUT room keys) | tier | slots / pose | BASE s/m/l (cap) | size |
|---|---|---|---|---|---|---|---|
| WP-D1.1 | `inmost` Inmost Heart | 504 | 2: `landing_d2` (body in `column_core`) | A | 1 / `inmost` | 1/1/1 (1/1/1) | L |
| WP-D1.2 | `lung` Choir Lung | 496 | 1: `landing_d1` (body in `column_core`) | A | 6 / `lung` x6 | 1/1/1 (1/1/1) | L |
| WP-D1.3 | `galvanic` Galvanic String | 507 | 3: `coil_hall` | A | 8 / `galvanic` x8 | 1/1/2 (2/3/4) | L |
| WP-D1.4 | `stepmill` Endless Stair | 508 | 3: `mill_hall` | A | 6 / `stepmill` x6 | 1/1/1 (1/2/2) | L |
| WP-D1.5 | `galley` Galley | 509 | 3: `galley_hall` | A | 8 / `galley` x8 | 1/1/1 (1/1/2) | L |
| WP-D1.6 | `throatway` Throatway Station | 515 | 0: `courtyard` (Surface Lock); 1: `intake` (Fold), `hub` (blood and works gates), the Catacomb dock; 2, 3: ... | A | 1 / `throatway` | 4/6/8 (4/8/10) | L |

#### WP-D1.1 `inmost` - Inmost Heart (block 504; size L (hero; ~1,900 lines: server ~750, client ~650, pose ~80, lines ~250, tests ~170))

* **Implements:** selection.md section 4 `inmost` (as amended by WP-01); integration 2.1-2.4 row 20 and 3.1's schema;
  ECONOMY R1-R8 rows, 2.6 (heat delivery), 5.7 (the handover), R6, 7.2; CONTROLS 4.2.8; CLIENT 6.20, 5.3 case `inmost`,
  6.0/6.0b row 20; LAYOUT 3.1 (the Vital Column), 5.x landings, 8.2, 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_inmost.py`,
  `sentient/hollow/kspec/inmost.py`, `sentient/hollow/klines/inmost.py`, `tests/kinds/inmost.py`,
  `web/js/hollow/kind_inmost.js`, `web/js/hollow/pose_inmost.js`, `docs/hollow-kinds/inmost.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * A3: inside the heart she sits on a rigid ribbed bone couch at the chamber's root (seat `couch`, never `hammock`);
    the chamber reads cardiac (valves, chordae drawn as cables, trabecular ribs); no sac closes round her; the
    selection's "hammock of warm membrane" is not used anywhere (describe, lines, docs, comments);
  * A8: the release verb `cut` is labelled "Lift her out of the heart";
  * F1(3): a replacement heart always passes the full gate (rested, fed, warm, nerve >= 0.5, held two days, WP-22's
    special allocation); while nobody qualifies the heat main's consumers run on the comfort lamps (WP-05) - never an
    "at once" put;
  * F-1/F4: `session_s` = the `stay` cap (12 gh) or the handover; the handover keeps flow 0.25 for 60 clock s (ECONOMY
    5.7);
  * consoles: the deck-2 landing anchor and the deck-3 `hollow_socket` console (N-4); `tile.g.win` (I-3).
* **Uses from the infrastructure (read only):** WP-05 `flow`/`temper`/`heat[d]` lines and the comfort-lamp fallback;
  WP-22 handover and replacement gate; WP-25 the column landmark and `span: 'column'`; WP-26 the Heart's landmark sound.
* **Its own checks (`tests/kinds/inmost.py`), on top of the template's generic suites:** handover: flow 0.25 for 60
  clock s then the new heart; cut-down without a qualified replacement: no put, comfort lamps draw, flow 0.1, decisions
  x1.2 for 1 gh; `hollow_heart` fx on stop/shock/restart/handover; the `cut` label text; client check: no
  `sac`/`hammock` mesh in the model, the seat frame within the chamber's couch.
* **Wave scenario it must show (closer WP-D1.Z):** `no_heart`, `sabotage:inmost:bleed:5`.

#### WP-D1.2 `lung` - Choir Lung (block 496; size L (hero; ~1,900 lines))

* **Implements:** selection.md section 4 `lung` (as amended by WP-01); integration 2.1-2.4 row 12 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (pneuma, rhythm), R6, 7.2 (strike, stutter); CONTROLS 4.1.12; CLIENT 6.12, 5.3 case `lung`,
  6.0/6.0b row 12; LAYOUT 3.1 (the column head), 4.1 (Breath Hall), 8.2, 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_lung.py`,
  `sentient/hollow/kspec/lung.py`, `sentient/hollow/klines/lung.py`, `tests/kinds/lung.py`,
  `web/js/hollow/kind_lung.js`, `web/js/hollow/pose_lung.js`, `docs/hollow-kinds/lung.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * F5: the lung never sets her breath - the mask follows her natural breath; its rhythm is the pacers' synchrony;
    `ease` slows only the factory's clock (the rhythm line), never her breathing; CONTROLS 4.1.12's `follow` verb and
    the `paced` exposure are dropped;
  * SpO2 floor 94 through a relief valve; the mask lifts at fear 0.6 or nausea 0.4 (its own stops below the floor's soft
    marks, F-3);
  * the `still` sabotage (decouple > valve1 > valve2 > valve3 -> `line_zero:pneuma:2` + `line_zero:rhythm:2`) carries
    the F1(1) attribution tag; the hive's answer uses its own fallbacks (Keepers walk the legs) and never relaxed gates.
* **Uses from the infrastructure (read only):** WP-05 stored `pneuma` and instantaneous `rhythm`; WP-25 conduits (the
  breath pulse on the ceilings) and `span: 'column'`; WP-26 the Lung landmark graph.
* **Its own checks (`tests/kinds/lung.py`), on top of the template's generic suites:** six pacers: pneuma +0.042 a
  pacer-gh, rhythm by synchrony; two strikers within 30 s -> one stutter (`hollow_strike`); I-MS: no offered verb or
  dial raises any breathing load (an explicit check that no verb named `follow` exists and no exposure key `paced`);
  SpO2 never under 94 while masked.
* **Wave scenario it must show (closer WP-D1.Z):** `sabotage:lung:still:5`.

#### WP-D1.3 `galvanic` - Galvanic String (block 507; size L (hero; ~1,800 lines))

* **Implements:** selection.md section 4 `galvanic` (as amended by WP-01); integration 2.1-2.4 row 23 and 3.1's schema;
  ECONOMY R1-R8, 2.5 and 2.5.1 (the String), R6 (`brine`), 7.2; CONTROLS 4.3.1; CLIENT 6.23, 5.3 case `galvanic`,
  6.0/6.0b row 23; LAYOUT 6.2 (Coil Hall), 8.2, 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_galvanic.py`,
  `sentient/hollow/kspec/galvanic.py`, `sentient/hollow/klines/galvanic.py`, `tests/kinds/galvanic.py`,
  `web/js/hollow/kind_galvanic.js`, `web/js/hollow/pose_galvanic.js`, `docs/hollow-kinds/galvanic.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * B3: the brine-gel is sealed in a membrane cushion; her sleeved forearms rest on it and her palms on the plates;
    nothing soaks a sleeve; the selection's "(sleeves and all)" is not used;
  * E3: no `fasc` kick and no imposed motion that shows current passing through her ("the current through her is
    imperceptible");
  * D3: the String's `open` sabotage can push a deck to FAILED - the lumen care reserve keeps the wards warm (WP-05);
    I-CARE covers the FAILED deck;
  * the bridge care sequence (cover > lay > closec) and the release (bridge) > lift > free.
* **Uses from the infrastructure (read only):** WP-05 power v2 (per-deck banks, graded bands, the pile, the care
  reserve); WP-19 the kick list without `fasc`.
* **Its own checks (`tests/kinds/galvanic.py`), on top of the template's generic suites:** power 0.075 a closed cell x
  q_min; the pile charges from surplus; a cell shunts itself at strain 0.7, the draw tapers above 0.5; `open` -> the
  deck's band falls through DIM/SHED/RELEASE with care held from the reserve; the client model draws no fluid on the
  sleeves (a check on the cushion material) and no fasciculation.
* **Wave scenario it must show (closer WP-D1.Z):** `blackout:3` (deck 3 FAILED) and the black start fallback (walkers).

#### WP-D1.4 `stepmill` - Endless Stair (block 508; size L (hero; ~1,700 lines))

* **Implements:** selection.md section 4 `stepmill` (as amended by WP-01); integration 2.1-2.4 row 24 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (torque), R6, 7.2, crowned labour (map_economy 5.4 sites now via `kindspec.CROWNED`); CONTROLS
  4.3.2; CLIENT 6.24, 5.3 case `stepmill`, 6.0/6.0b row 24; LAYOUT 6.x (the Mill Hall, an inner quadrant of deck 3),
  8.2, 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_stepmill.py`,
  `sentient/hollow/kspec/stepmill.py`, `sentient/hollow/klines/stepmill.py`, `tests/kinds/stepmill.py`,
  `web/js/hollow/kind_stepmill.js`, `web/js/hollow/pose_stepmill.js`, `docs/hollow-kinds/stepmill.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * F6: the trap rule - `jam` is offered only with nobody on the stair; if the design keeps it with climbers on, the
    release (stopstall > crown > free) must be shown to work on a jammed drum and those cases added to I-TRAP;
  * crowned labour: the kind is `crowned=True`; the crown is prised off on release (`thrall_crown`, a release step, not
    loot); fed at her place (wave 0).
* **Uses from the infrastructure (read only):** WP-05 `torque` (instantaneous, tau 30 s) and its consumers' fallbacks;
  WP-19 crown sockets read from `KIND.crown` by `tether.js`; WP-23 the rosters' crowned staffing.
* **Its own checks (`tests/kinds/stepmill.py`), on top of the template's generic suites:** torque 0.15 a climber x
  tone_f x grip_f; a stall at energy 0.08; the trap rule on an occupied drum (I-TRAP); jam -> belts stop, the Carousel
  at a third of the pace (once live), Drones collect trays; the crown off on every way out.
* **Wave scenario it must show (closer WP-D1.Z):** `sabotage:stepmill:jam:5` (the torque cascade).

#### WP-D1.5 `galley` - Galley (block 509; size L (hero; ~1,700 lines))

* **Implements:** selection.md section 4 `galley` (as amended by WP-01); integration 2.1-2.4 row 25 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (sap), R6, 7.2, crowned labour; CONTROLS 4.3.3; CLIENT 6.25, 5.3 case `galley`, 6.0/6.0b row 25;
  LAYOUT 6.4 (Galley Hall), 8.2, 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_galley.py`,
  `sentient/hollow/kspec/galley.py`, `sentient/hollow/klines/galley.py`, `tests/kinds/galley.py`,
  `web/js/hollow/kind_galley.js`, `web/js/hollow/pose_galley.js`, `docs/hollow-kinds/galley.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * crowned labour (as the stair); the oar unships at energy 0.08;
  * the relief sabotage (crack > (wait) > openv -> `line_zero:sap:1`) and `uncouple` (stop) carry F1(1) tags; doors
    forcible below sap 0.25 is the economy's rule, never a harm to a captive.
* **Uses from the infrastructure (read only):** WP-05 `sap` (stored) and its users (doors, grilles, irises); WP-19 crown
  sockets.
* **Its own checks (`tests/kinds/galley.py`), on top of the template's generic suites:** sap +0.055 a rower x tone_f x
  grip_f; the relief valve: doors forcible, grilles cannot lift for calls, Keepers lead by hand; the crown off on
  release.
* **Wave scenario it must show (closer WP-D1.Z):** `sabotage:galley:relief:5`.

#### WP-D1.6 `throatway` - Throatway Station (block 515; size L (standard model but the hardest server kind; ~2,000 lines))

* **Implements:** selection.md section 4 `throatway` (as amended by WP-01); integration 2.1-2.4 row 31 and 3.1's schema;
  ECONOMY R1-R8, 6.4 (crews, legs, handoffs), 9.4 (pending moves), R6, 7.2; CONTROLS 4.3.9; CLIENT 6.31, 5.3 case
  `throatway`, 6.0/6.0b row 31; LAYOUT 8.4 (stations), 13.5 (tubes, trachea runs), 20.6 (stations in the plan message).
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_throatway.py`,
  `sentient/hollow/kspec/throatway.py`, `sentient/hollow/klines/throatway.py`, `tests/kinds/throatway.py`,
  `web/js/hollow/kind_throatway.js`, `web/js/hollow/pose_throatway.js`, `docs/hollow-kinds/throatway.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * A4: an opaque ribbed car with a side hatch that slides open - no splitting seam, no translucent shell; she sits
    upright on a padded seat with her knees up (not a fetal curl) and steps out dizzy (person.js `dizzy`); the release
    verb is labelled "Open the hatch";
  * F3: a captive's capsule launches only once the far deck's Keeper is reserved; a docked capsule holding a captive
    equalises and opens after 60 clock s if no Keeper is at the station; a transit waits at most 1 gh (ECONOMY 6.4 and
    test C4 use 1 gh, never 2);
  * D1(b): a floor let-out on decks 1 and 3 is moved by capsule to the recovery wing after 10 clock s, with the `tended`
    guard on her;
  * G-17: a rerouted capsule with no matching order is a release (`free_slot_by(..., how="freed")`, the freed alarm, the
    order dropped); the player never rides (CONTROLS 0);
  * C1: a walker under ADULT is never routed by capsule into a hive (route guard, WP-02/WP-14).
* **Uses from the infrastructure (read only):** WP-23 `HollowHandoff`, the Keeper reservation and the floor-order
  priority; WP-17 pending moves; WP-05 `pneuma`, `sap` (irises); WP-25 capsules in transit along `stations[].s`.
* **Its own checks (`tests/kinds/throatway.py`), on top of the template's generic suites:** a cross-deck order: put,
  launch, dock, handoff, arrival (C4) within the trip plus 1 gh; no launch without the far Keeper; the 60-s
  equalise-and-open with no Keeper; pneuma < 0.3 -> coast to the nearest station and open; reroute = release; the hatch
  label; I-OUT from inside a docked and a coasting capsule; the client's capsule is opaque (no `glass` material on the
  car) and her seat frame is upright.
* **Wave scenario it must show (closer WP-D1.Z):** `sabotage:lung:still:5` (capsules coast; moves fall back to walks).

### Wave D2 - Care: water, beds, food, recovery and light

| package | kind | block | deck: halls (LAYOUT room keys) | tier | slots / pose | BASE s/m/l (cap) | size |
|---|---|---|---|---|---|---|---|
| WP-D2.1 | `yoke` Twin Yoke | 510 | 3: `well_hall` | A | 2 / `yoke` x2 | 1/2/2 (1/3/3) | L |
| WP-D2.2 | `somnarium` Somnarium | 512 | 3: `night_ward` | A | 4 / `somnarium` x4 | **2/3/5** (K-1) (**2/4/6**) | M |
| WP-D2.3 | `palate` Palate | 511 | 3: `landing_d3` (gut in `column_core`) | A | 1 / `palate` | 1/2/3 (1/2/3) | M-L |
| WP-D2.4 | `orchard` Replenishment Orchard | 502 | 2: `recovery` | A | 6 / `orchard` x6 | 1/1/2 (1/2/3) | L |
| WP-D2.5 | `arbour` Mending Arbour | 503 | 2: `recovery` (the Mending Row) | A | 2 / `arbour`, `healer` | 1/1/2 (2/3/4) | M-L |
| WP-D2.6 | `vigil` Vigil Lantern | 516 | 0: `courtyard` (gate, pad); 1: `vestibule`, `spoke1_*`; 2: `spoke_d2_*`, `throat_d2`; 3: `spoke_d3_*`, `throat_d3` ... | A | 1 / `vigil` | 6/10/14 (6/14/18) | M-L |

#### WP-D2.1 `yoke` - Twin Yoke (block 510; size L (hero; ~1,500 lines))

* **Implements:** selection.md section 4 `yoke` (as amended by WP-01); integration 2.1-2.4 row 26 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (water in units), 5.7 (pairs from ties), R6, 7.2; CONTROLS 4.3.4; CLIENT 6.26, 5.3 case `yoke`,
  6.0/6.0b row 26; LAYOUT 6.4 (Well Hall), 8.2, 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_yoke.py`,
  `sentient/hollow/kspec/yoke.py`, `sentient/hollow/klines/yoke.py`, `tests/kinds/yoke.py`,
  `web/js/hollow/kind_yoke.js`, `web/js/hollow/pose_yoke.js`, `docs/hollow-kinds/yoke.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the beam locks level under energy 0.1; water at hand; 8 gh session (F-1);
  * a pair is chosen from ties (WP-22's special allocation); a defiant pair is parted, never punished (F2: answers lower
    fit or part a pair, never a harsher kind or a longer session).
* **Uses from the infrastructure (read only):** WP-05 water units and the reserve order; WP-22 pairs.
* **Its own checks (`tests/kinds/yoke.py`), on top of the template's generic suites:** +8 units a beam x (0.7 + 0.3
  bond) x (0.7 + 0.3 tone); `carry` -> her strain x1.5, her partner's x0.5; `foul` -> stop and the Wright's `restart`;
  the pair parted after defiance (notes), never re-paired harsher.
* **Wave scenario it must show (closer WP-D2.Z):** water `decline` run (cisterns never empty for drinking).

#### WP-D2.2 `somnarium` - Somnarium (block 512; size M (row; ~1,200 lines))

* **Implements:** selection.md section 4 `somnarium` (as amended by WP-01); integration 2.1-2.4 row 28 and 3.1's schema;
  ECONOMY R1-R8, 5.6 (the shift clock and rosters), 8.2-8.3 (recovery), R6, 7.2; CONTROLS 4.3.6; CLIENT 6.28, 5.3 case
  `somnarium`, 6.0/6.0b row 28; LAYOUT 6.5 (the Night Ward), 8.2, 8.3 (K-1: 2/3/5 rows, labour +1, GROW 0).
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_somnarium.py`,
  `sentient/hollow/kspec/somnarium.py`, `sentient/hollow/klines/somnarium.py`, `tests/kinds/somnarium.py`,
  `web/js/hollow/kind_somnarium.js`, `web/js/hollow/pose_somnarium.js`, `docs/hollow-kinds/somnarium.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * K-1 counts (table.py, WP-02); no sedation; woken gently by the Keeper's `wake`;
  * the first Somnarium built keeps the shift clock; `cutclock` -> `shift_cut` (staffing by orders only) until a
    Wright's `restart`.
* **Uses from the infrastructure (read only):** WP-22 the shift clock and rosters; WP-28 recovery rates and
  `recovery_for`.
* **Its own checks (`tests/kinds/somnarium.py`), on top of the template's generic suites:** a bed for every sleeper of
  the sleeping shift (A7); energy +0.3 a gh, strain -0.06 a gh, stress -0.04 a gh; the shift change A/B/C; `shift_cut`
  -> orders only; never a non-labour woman kept here.
* **Wave scenario it must show (closer WP-D2.Z):** the shift change under load (H8 recovery occupancy).

#### WP-D2.3 `palate` - Palate (block 511; size M-L (standard; ~1,500 lines))

* **Implements:** selection.md section 4 `palate` (as amended by WP-01); integration 2.1-2.4 row 27 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (gel, salt, food), 2.8 (the hoard's food), R6, 7.2; CONTROLS 4.3.5; CLIENT 6.27, 5.3 case `palate`,
  6.0/6.0b row 27; LAYOUT 6.1 (the column's foot and the gut annex), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_palate.py`,
  `sentient/hollow/kspec/palate.py`, `sentient/hollow/klines/palate.py`, `tests/kinds/palate.py`,
  `web/js/hollow/kind_palate.js`, `web/js/hollow/pose_palate.js`, `docs/hollow-kinds/palate.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the cup never comes nearer than 0.04 m to her lips and is withdrawn when her mode refuses (client check, CLIENT 11.1
    #3);
  * `home_gel` is one item key whose instance carries `name` ("Gel of <town>") and `town` (N-12); loot only above the
    care reserve (CONTROLS 3.8);
  * `tile.g.chute`/`seg` (I-3) select the fold's geometry.
* **Uses from the infrastructure (read only):** WP-15 the hoard's food routing (fallback: the vaults); WP-05 gel/salt
  stocks and the care reserve.
* **Its own checks (`tests/kinds/palate.py`), on top of the template's generic suites:** gel 0.04 a nutrition point x (1
  + 0.5 gel_q); salt 0.03 a fold-gh (x0.5 without a taster) + 0.03 an item; the cup withdraws above her nausea stop;
  `homegel` gives a named item; `valves` lock (order).
* **Wave scenario it must show (closer WP-D2.Z):** gel and salt supply under `decline` (vines' base refill without the
  Palate, F-12).

#### WP-D2.4 `orchard` - Replenishment Orchard (block 502; size L (hero; ~1,700 lines))

* **Implements:** selection.md section 4 `orchard` (as amended by WP-01); integration 2.1-2.4 row 18 and 3.1's schema;
  ECONOMY R1-R8, 8.2-8.4 (recovery, the reserve), 5.7, R6, 7.2; CONTROLS 4.2.6; CLIENT 6.18, 5.3 case `orchard`,
  6.0/6.0b row 18; LAYOUT 5.2 (the Recovery Wing), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_orchard.py`,
  `sentient/hollow/kspec/orchard.py`, `sentient/hollow/klines/orchard.py`, `tests/kinds/orchard.py`,
  `web/js/hollow/kind_orchard.js`, `web/js/hollow/pose_orchard.js`, `docs/hollow-kinds/orchard.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * recovery kind: never eased or let out by the floor (F-3); `recovery_for` lists it for blood, plasma, hydration and
    hunger (ECONOMY 8.2);
  * transfusions: one a stay, only to a donor with hb > 0.15 or plasma > 0.4, only while haem >= 5 (ECONOMY 10.3 #6);
  * `dripflask` and `salt` loot only above the care reserve (CONTROLS 3.8); temp band (36.6, 37.7) (F-9).
* **Uses from the infrastructure (read only):** WP-28 recovery rates, `recovery_for`, the ladder; WP-05 care-first
  stocks; WP-22 the recovery reserve in the allocator.
* **Its own checks (`tests/kinds/orchard.py`), on top of the template's generic suites:** recovery at 3.7's rates (hb
  -0.18 a day + -0.07 a transfused unit, plt -0.5, plasma -0.75); the line seals when she refuses (her recovery x0.5,
  the fed clamp still holds); loot refused at the reserve.
* **Wave scenario it must show (closer WP-D2.Z):** H8 recovery occupancy; D1(d) floor fuzz per deck lands here.

#### WP-D2.5 `arbour` - Mending Arbour (block 503; size M-L (standard; ~1,400 lines))

* **Implements:** selection.md section 4 `arbour` (as amended by WP-01); integration 2.1-2.4 row 19 and 3.1's schema;
  ECONOMY R1-R8, 8.2 (recovery), R6 (`resin`), 7.2 (patient and healer); CONTROLS 4.2.7; CLIENT 6.19, 5.3 case `arbour`,
  6.0/6.0b row 19; LAYOUT 5.2 (the Mending Row), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_arbour.py`,
  `sentient/hollow/kspec/arbour.py`, `sentient/hollow/klines/arbour.py`, `tests/kinds/arbour.py`,
  `web/js/hollow/kind_arbour.js`, `web/js/hollow/pose_arbour.js`, `docs/hollow-kinds/arbour.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * only the patient's limb parts through `devices.body_parts` (the one door); the healer slot (`healer` pose) heals
    only her own place's patient;
  * the `set` lock (align via `guide`) never moves a limb toward harm (a care verb: I-MS).
* **Uses from the infrastructure (read only):** WP-28 recovery and `recovery_for` (fractures); WP-05 geodes, clot-silk,
  ichor, medicine.
* **Its own checks (`tests/kinds/arbour.py`), on top of the template's generic suites:** knit 0.133 a gh to 0.8;
  bleeding -80 %; the healer's `hide` lowers medicine gain only; splint and silk loot from trays.
* **Wave scenario it must show (closer WP-D2.Z):** labour injuries (one per ~600 labour hours) mended.

#### WP-D2.6 `vigil` - Vigil Lantern (block 516; size M-L (row; ~1,400 lines))

* **Implements:** selection.md section 4 `vigil` (as amended by WP-01); integration 2.1-2.4 row 32 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (light), R6, 7.2 (avert, guide); CONTROLS 4.3.10; CLIENT 6.32, 5.3 case `vigil`, 6.0/6.0b row 32;
  LAYOUT 8.4 (pairs along every Long Throat, the gate and pad), 11 (lighting), 8.5.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_vigil.py`,
  `sentient/hollow/kspec/vigil.py`, `sentient/hollow/klines/vigil.py`, `tests/kinds/vigil.py`,
  `web/js/hollow/kind_vigil.js`, `web/js/hollow/pose_vigil.js`, `docs/hollow-kinds/vigil.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * E4: the rest sits behind her head, never at the neck; the touch is `head pressure` (no `neck pressure`);
  * F-6: a sighting of the hidden (creative) player is never relayed (`hollow_seen` not sent, no `on_alarm("seen")`);
  * G-12: the guide cue is `st.gd` (-1/0/+1); `rel = 1` averted; the block light is 6, her living light `st.lt` 6..14
    drawn through `uLamps` under the light rule;
  * conscious_floor 0: she goes dark at her own stop (energy 0.15 or eye 0.6) and the perch takes her weight.
* **Uses from the infrastructure (read only):** WP-18 batches; WP-25 the lamp cap per frame (`uLamps`) and the living
  hall; WP-27 the `dark` tour shots; WP-23 Sentinels' `answer`.
* **Its own checks (`tests/kinds/vigil.py`), on top of the template's generic suites:** light 11 calm / 7 asleep / 6
  despairing / 8-14 flickering; eye strain +0.075 a gh and the 60-s blink-rest; creative: no relay; the light step <=
  0.2 a frame.
* **Wave scenario it must show (closer WP-D2.Z):** the `dark` tour (power 0.1: halls lit by the Vigils only).

### Wave D3 - The herd on the Fold

| package | kind | block | deck: halls (LAYOUT room keys) | tier | slots / pose | BASE s/m/l (cap) | size |
|---|---|---|---|---|---|---|---|
| WP-D3.1 | `carousel` Grading Carousel | 485 | 1: `hub` | A | 6 / `carousel` x6 | 1/1/1 (1/1/1) | L |
| WP-D3.2 | `tally` Tally Spindle | 486 | 1: `tally_room` | A | 0 / - (fixture) | 1/1/1 (1/1/1) | M |
| WP-D3.3 | `shelfward` Shelf Ward Tier | 487 | 1: `shelf_s`, `shelf_n` (small: south only) | A | 10 / `shelfward` x10 | 2/4/6 (4/8/10) | L |
| WP-D3.4 | `carillon` Calling Carillon | 489 | 1: `bell_well` | B | 0 / - (fixture) | 1/1/1 (small: transport) (1/1/1) | M-L |
| WP-D3.5 | `lavage` Lavage Colonnade | 490 | 1: `lavage_lane`; the second (large): `shelf_s` | B | 4 / `lavage` x4 | 1/1/2 (small: harvest) (1/1/2) | L |
| WP-D3.6 | `drover` Drover's Ring | 491 | 1: `paddock` | B | 6 / `drover` x6 | 1/1/1 (small: labor) (1/1/1) | L |

#### WP-D3.1 `carousel` - Grading Carousel (block 485; size L (hero; ~1,900 lines))

* **Implements:** selection.md section 4 `carousel` (as amended by WP-01); integration 2.1-2.4 row 1 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (ledger, reflex, anatomy), F-10 (confidence), R6, 7.2; CONTROLS 4.1.1; CLIENT 6.1, 5.3 case
  `carousel`, 6.0/6.0b row 1; LAYOUT 4.6 (the Intake Hub), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_carousel.py`,
  `sentient/hollow/kspec/carousel.py`, `sentient/hollow/klines/carousel.py`, `tests/kinds/carousel.py`,
  `web/js/hollow/kind_carousel.js`, `web/js/hollow/pose_carousel.js`, `docs/hollow-kinds/carousel.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the trap rule: `jam` only on an empty carrier (CONTROLS 3.5); F4: grading is a goal session - when care slows it,
    `end_t` drops to the projected finish and an eased grading counts as complete (the ledger's confidence `c` carries
    less weight, F-10);
  * dials `lancet-`, `horn-`, `grip-`, `bell-` (one-way); the bell's `hollow_startle`;
  * moving holds: `slotFrame` from `tile.g.sc` and the wheel's phase (`k`, refreshed every 20 s while turning).
* **Uses from the infrastructure (read only):** WP-22 `fit` reading confidence; WP-05 torque (a third of the pace below
  0.3, hand-turned by a Keeper).
* **Its own checks (`tests/kinds/carousel.py`), on top of the template's generic suites:** a 1-gh grading writes the
  ledger with `c`; the calibration dials make readings uncertain (`c` < 0.5 reads as the mean); towndust +0.2 a
  newcomer; a band closed (census); jam refused while anyone rides.
* **Wave scenario it must show (closer WP-D3.Z):** `sabotage:stepmill:jam:5` (a third of the pace).

#### WP-D3.2 `tally` - Tally Spindle (block 486; size M (fixture; ~1,000 lines))

* **Implements:** selection.md section 4 `tally` (as amended by WP-01); integration 2.1-2.4 row 2 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (census), 12.3 (the dropped band), R6, 7.2 (fixture: none); CONTROLS 4.1.2; CLIENT 6.2, 5.3 case
  `tally`, 6.0/6.0b row 2; LAYOUT 4.6 (the count-room), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_tally.py`,
  `sentient/hollow/kspec/tally.py`, `sentient/hollow/klines/tally.py`, `tests/kinds/tally.py`,
  `web/js/hollow/kind_tally.js`, `web/js/hollow/pose_tally.js`, `docs/hollow-kinds/tally.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * F-6: the Tally never reports a band the hidden player carries;
  * the `find` widget and "Mark on the map" (census rows only; CONTROLS 2.11); `tangle` -> `freeze:census:1`;
  * a band lying in a hall reads as its wearer there; the decoy works once (ECONOMY 12.3).
* **Uses from the infrastructure (read only):** WP-21 the find engine; WP-25 deck-aware map markers (audit 2 #10).
* **Its own checks (`tests/kinds/tally.py`), on top of the template's generic suites:** census dims after 60 clock s
  unseen in the world, a game day out of it; the missing alarm; Keeper rounds from the census; creative silence.
* **Wave scenario it must show (closer WP-D3.Z):** a Keeper round finds a dropped band (`missing` with no last place,
  alarm +0.1).

#### WP-D3.3 `shelfward` - Shelf Ward Tier (block 487; size L (row; ~1,900 lines))

* **Implements:** selection.md section 4 `shelfward` (as amended by WP-01); integration 2.1-2.4 row 3 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (mainspring per tier), 7.6 (whispers), R6, 7.2; CONTROLS 4.1.3; CLIENT 6.3, 5.3 case `shelfward`,
  6.0/6.0b row 3; LAYOUT 4.8 (the Catacomb), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_shelfward.py`,
  `sentient/hollow/kspec/shelfward.py`, `sentient/hollow/klines/shelfward.py`, `tests/kinds/shelfward.py`,
  `web/js/hollow/kind_shelfward.js`, `web/js/hollow/pose_shelfward.js`, `docs/hollow-kinds/shelfward.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * loose holding: the grille only, no restraint; capacity counts; sap lifts the grilles (a crank by hand below sap
    0.25);
  * the bleed sabotage (bl_open > bl_pawl -> `line_zero:mainspring@dev:0` until `service`), ten niche locks (`clue`);
    `sigil`/`open_tier` need a `hive_sigil`;
  * `fn:whispers` reads `Devices.say` (G-9).
* **Uses from the infrastructure (read only):** WP-24 social (whispers, comfort); WP-18 batches and crowd LOD for ten
  niches; WP-23 Keeper rounds and Drones' spouts.
* **Its own checks (`tests/kinds/shelfward.py`), on top of the template's generic suites:** mainspring +0.004 a woman
  moving; grilles fail open at the next power failure when the wind is spent; `still` -> the tier's wind falls; ten
  niches drawn by one batch.
* **Wave scenario it must show (closer WP-D3.Z):** a power failure on deck 1: grilles held a game hour by the wind.

#### WP-D3.4 `carillon` - Calling Carillon (block 489; size M-L (fixture; ~1,300 lines))

* **Implements:** selection.md section 4 `carillon` (as amended by WP-01); integration 2.1-2.4 row 5 and 3.1's schema;
  ECONOMY R1-R8, 6.4 (calls move people without a Keeper), 7.5 (bells), R6, 7.2 (`HollowCalled`); CONTROLS 4.1.5; CLIENT
  6.5, 5.3 case `carillon`, 6.0/6.0b row 5; LAYOUT 4.8 (the Bell-Well), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_carillon.py`,
  `sentient/hollow/kspec/carillon.py`, `sentient/hollow/klines/carillon.py`, `tests/kinds/carillon.py`,
  `web/js/hollow/kind_carillon.js`, `web/js/hollow/pose_carillon.js`, `docs/hollow-kinds/carillon.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the pull exists only from hush 0.35 and the learned call (`med.calls`); the player can never play it;
  * audit 2 #5: the called walk's gait is required (snapshot `called: 1`, the dazed gait in the browser);
  * wedge (spindle > wedge -> stop), muffle (that chime's patterns noise until `service`), pins (`lockout:24`).
* **Uses from the infrastructure (read only):** WP-23 `HollowCall`/`HollowCalled`; WP-25 the Bell-Well `wells` entry and
  span; WP-26 the peal sounds.
* **Its own checks (`tests/kinds/carillon.py`), on top of the template's generic suites:** a hushed woman with the
  pattern walks herself; an unhushed one does not; a wedged striker -> Keepers lead by hand; `hollow_peal` carries the
  sequence.
* **Wave scenario it must show (closer WP-D3.Z):** feeding without the Carillon (spouts and bowls, F-12).

#### WP-D3.5 `lavage` - Lavage Colonnade (block 490; size L (hero; ~1,800 lines))

* **Implements:** selection.md section 4 `lavage` (as amended by WP-01); integration 2.1-2.4 row 6 and 3.1's schema;
  ECONOMY R1-R8 (no water), R6, 7.2; CONTROLS 4.1.6; CLIENT 6.6, 5.3 case `lavage`, 6.0/6.0b row 6; LAYOUT 4.4 (the
  Intake Hall and the Lavage lane), 8.2 (`path` z 25..44; the short colonnade 9 m).
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_lavage.py`,
  `sentient/hollow/kspec/lavage.py`, `sentient/hollow/klines/lavage.py`, `tests/kinds/lavage.py`,
  `web/js/hollow/kind_lavage.js`, `web/js/hollow/pose_lavage.js`, `docs/hollow-kinds/lavage.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * entirely dry (decisions amendment, B1, B4): a warm, dry antiseptic vapour and warm air, absorbed and gone; no water
    draw, no drains or grates, no `fluid` material, haze `uI` <= 0.12, never a wet/damp/clinging/sheen look; the wetness
    list (mist, damp, wet, soak, sheen, drip, rinse) is clean over every Lavage string;
  * audit 2.1 #1: `session_s` = the path length / the hive's floor speed + a margin, per `var` (`long` 20 m / `short` 9
    m); the tile's `v` range 0..0.6 (0.02 steps); the browser reads the path length from `tile.g.len`;
  * A8: the gloss is "the cleansing walk"; F-8: the player's `air` dial is capped at 0.89 (40 C);
  * the trap rule: `jam` only on an empty lane; F4: a pass is a goal session.
* **Uses from the infrastructure (read only):** WP-20 `tile.g.len`; WP-05 torque (the floor stops below 0.3: walk on
  foot), heat.
* **Its own checks (`tests/kinds/lavage.py`), on top of the template's generic suites:** a pass completes inside its
  session at 0.5 m/s on both variants; the floor stops 3 s for `stop` and for a fall; hygiene +0.55 a pass; no water
  stock ever drawn; the client check (no fluid material, `uI` <= 0.12).
* **Wave scenario it must show (closer WP-D3.Z):** `sabotage:stepmill:jam:5` (the floor stops: walk on foot).

#### WP-D3.6 `drover` - Drover's Ring (block 491; size L (hero; ~1,600 lines))

* **Implements:** selection.md section 4 `drover` (as amended by WP-01); integration 2.1-2.4 row 7 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (tone), R6, 7.2 (daylight); CONTROLS 4.1.7; CLIENT 6.7, 5.3 case `drover`, 6.0/6.0b row 7; LAYOUT
  4.7 (the Paddock and its light-shaft), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_drover.py`,
  `sentient/hollow/kspec/drover.py`, `sentient/hollow/klines/drover.py`, `tests/kinds/drover.py`,
  `web/js/hollow/kind_drover.js`, `web/js/hollow/pose_drover.js`, `docs/hollow-kinds/drover.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the trap rule: `jam` only on an empty ring; F4: a goal session (tone 0.9 or 4 gh) - when `pace-` slows it, `end_t`
    drops to the projected finish at the hive's rate;
  * the clutch slips over 15 kg (a stumble stops the boom); moving holds via `slotFrame` (`a`, `w`).
* **Uses from the infrastructure (read only):** WP-05 torque; WP-25 the Paddock's light-shaft well (daylight).
* **Its own checks (`tests/kinds/drover.py`), on top of the template's generic suites:** tone +0.08 a gh (+0.1 to 0.7 at
  the bar); three sitting stop the round; daylight hope +0.02 a gh; I-MS with `pace-` (end_t lowered, never raised).
* **Wave scenario it must show (closer WP-D3.Z):** `sabotage:stepmill:jam:5` (the Ring stops).

### Wave D4 - The blood line

| package | kind | block | deck: halls (LAYOUT room keys) | tier | slots / pose | BASE s/m/l (cap) | size |
|---|---|---|---|---|---|---|---|
| WP-D4.1 | `orrery` Haem Orrery | 497 | 2: `sanguine` | A | 1 / `orrery` | 1/2/3 (2/5/6) | M-L |
| WP-D4.2 | `spinneret` Clot Spinneret | 498 | 2: `mill_gallery`, `sanguine` | A | 1 / `spinneret` | 1/2/2 (2/4/4) | M-L |
| WP-D4.3 | `thorn` Fever Thorn | 499 | 2: `warm_gallery` | A | 1 / `thorn` | 1/2/3 (2/5/6) | L |
| WP-D4.4 | `bellows` Ichor Bellows | 500 | 2: `lower_ward`, `sanguine` | A | 1 / `bellows` | 2/3/4 (4/7/8) | M |
| WP-D4.5 | `bloom` Root Bloom | 501 | 2: `root_hall`, `warm_gallery` | A | 1 / `bloom` | 1/1/2 (2/3/4) | M-L |

#### WP-D4.1 `orrery` - Haem Orrery (block 497; size M-L (standard; ~1,500 lines))

* **Implements:** selection.md section 4 `orrery` (as amended by WP-01); integration 2.1-2.4 row 13 and 3.1's schema;
  ECONOMY R1-R8 (integration 3.1 is its full row), R6, 7.2; CONTROLS 4.2.1; CLIENT 6.13, 5.3 case `orrery`, 6.0/6.0b row
  13; LAYOUT 5.1 (the Sanguine Hall), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_orrery.py`,
  `sentient/hollow/kspec/orrery.py`, `sentient/hollow/klines/orrery.py`, `tests/kinds/orrery.py`,
  `web/js/hollow/kind_orrery.js`, `web/js/hollow/pose_orrery.js`, `docs/hollow-kinds/orrery.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the integration's full example (3.1) is binding: session cap 5 gh or 2.9 units (cap_vol); stops hb 0.25, blood loss
    0.12, consciousness 0.6, 130 bpm;
  * F-2/RX: `give_back` returns the bowl on every way out but death; the bowl's 20 clock s return (O-6);
  * D6: `med.draw_t` stamped; the per-woman daily draw budget (WP-28) gates it with the other draw kinds.
* **Uses from the infrastructure (read only):** WP-28 the draw budget and the ladder; WP-04 `orrery_rate`/`orrery_proj`;
  N-15 `hb_gdl`.
* **Its own checks (`tests/kinds/orrery.py`), on top of the template's generic suites:** haem 0.58 units a gh; the stop
  ladder (device stop < Cantor exit < soft mark); the bowl returned through every `how`; the panel's ml figures equal
  the units x 100.
* **Wave scenario it must show (closer WP-D4.Z):** transfusion pipeline (haem >= 5 for the Orchard).

#### WP-D4.2 `spinneret` - Clot Spinneret (block 498; size M-L (standard; ~1,400 lines))

* **Implements:** selection.md section 4 `spinneret` (as amended by WP-01); integration 2.1-2.4 row 14 and 3.1's schema;
  ECONOMY R1-R8, R6 (`unjam` needs bloom 1 for a sealed gland), 7.2; CONTROLS 4.2.2; CLIENT 6.14, 5.3 case `spinneret`,
  6.0/6.0b row 14; LAYOUT 5.1 (the mill gallery), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_spinneret.py`,
  `sentient/hollow/kspec/spinneret.py`, `sentient/hollow/klines/spinneret.py`, `tests/kinds/spinneret.py`,
  `web/js/hollow/kind_spinneret.js`, `web/js/hollow/pose_spinneret.js`, `docs/hollow-kinds/spinneret.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * D6: on `med.draw_t` (the daily draw budget across draw kinds);
  * RX: the circuit returned on every way out;
  * the seal lock (order via `toggle`) -> `jam` (the gland sealed).
* **Uses from the infrastructure (read only):** WP-05 ichor; WP-28 the draw budget.
* **Its own checks (`tests/kinds/spinneret.py`), on top of the template's generic suites:** clot-silk 0.667 bobbins a
  gh; plt +0.08 a gh, stop 0.35; the sealed gland needs bloom 1 to unjam; `hollow_bobbin`.
* **Wave scenario it must show (closer WP-D4.Z):** repairs starved of clot-silk recover when it runs.

#### WP-D4.3 `thorn` - Fever Thorn (block 499; size L (standard; ~1,700 lines))

* **Implements:** selection.md section 4 `thorn` (as amended by WP-01); integration 2.1-2.4 row 15 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (serum, towndust), 5.7 (the press at peak), R6, 7.2, O-1; CONTROLS 4.2.3; CLIENT 6.15, 5.3 case
  `thorn`, 6.0/6.0b row 15; LAYOUT 5.3 (the Warm Gallery), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_thorn.py`,
  `sentient/hollow/kspec/thorn.py`, `sentient/hollow/klines/thorn.py`, `tests/kinds/thorn.py`,
  `web/js/hollow/kind_thorn.js`, `web/js/hollow/pose_thorn.js`, `docs/hollow-kinds/thorn.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * B2: fanned air only - no water draw, no mist anywhere; never a sweat or damp tint drawn on a feverish woman;
  * D2: the induced fever exists only during the Thorn's session (the watch lasts the whole fever, 6 gh); `give_back`
    ends the fever on every way out - her body cools to the hall band within 1 gh; temp band (35.9, 38.5) under the
    floor's 39.5 soft mark;
  * O-1: serum yield 3 x titre until the integration tuning (Z1) decides 3.5 or a booster press (H10).
* **Uses from the infrastructure (read only):** WP-20 `temp_band`; WP-21 `give_back`; WP-22 the press at peak.
* **Its own checks (`tests/kinds/thorn.py`), on top of the template's generic suites:** F-B: a woman freed at the
  fever's peak, in the world and out of it, never above 38.5 C and under 37.5 C within 2 gh; the dose course n < 3, 72
  gh apart; no water drawn.
* **Wave scenario it must show (closer WP-D4.Z):** H10 serum coverage (Z1 tunes).

#### WP-D4.4 `bellows` - Ichor Bellows (block 500; size M (row; ~1,200 lines))

* **Implements:** selection.md section 4 `bellows` (as amended by WP-01); integration 2.1-2.4 row 16 and 3.1's schema;
  ECONOMY R1-R8, 2.3 (the aliens' mending), R6, 7.2; CONTROLS 4.2.4; CLIENT 6.16, 5.3 case `bellows`, 6.0/6.0b row 16;
  LAYOUT 5.1 (the lower ward), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_bellows.py`,
  `sentient/hollow/kspec/bellows.py`, `sentient/hollow/klines/bellows.py`, `tests/kinds/bellows.py`,
  `web/js/hollow/kind_bellows.js`, `web/js/hollow/pose_bellows.js`, `docs/hollow-kinds/bellows.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * F1(6) default until the owner decides: wounded units mend more slowly when ichor is short; the ichor target does not
    rise with wounds (no combat link to the women);
  * D6: on `med.draw_t`;
  * RX: the bladder returned; stops thirst 0.7, plasma 0.45, systolic < 95, 300 ml.
* **Uses from the infrastructure (read only):** WP-05 ichor stock and needs; WP-28 the draw budget.
* **Its own checks (`tests/kinds/bellows.py`), on top of the template's generic suites:** ichor 35 ml a gh; lumen +1 a
  150 ml; the drip returns her water; puncture/backflush spoil the stock.
* **Wave scenario it must show (closer WP-D4.Z):** combat wounds do not raise the ichor target (F1(6)).

#### WP-D4.5 `bloom` - Root Bloom (block 501; size M-L (standard; ~1,400 lines))

* **Implements:** selection.md section 4 `bloom` (as amended by WP-01); integration 2.1-2.4 row 17 and 3.1's schema;
  ECONOMY R1-R8, 3.2 (growth uses bloom), 5.7 (the tonic plan), R6, 7.2; CONTROLS 4.2.5; CLIENT 6.17, 5.3 case `bloom`,
  6.0/6.0b row 17; LAYOUT 5.3 (the Root Hall), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_bloom.py`,
  `sentient/hollow/kspec/bloom.py`, `sentient/hollow/klines/bloom.py`, `tests/kinds/bloom.py`,
  `web/js/hollow/kind_bloom.js`, `web/js/hollow/pose_bloom.js`, `docs/hollow-kinds/bloom.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * D9: the tonic's ache is a stop-and-bar event that never escalates; the ache ends on release (`give_back`);
  * D6: the Bloom is on `med.draw_t` (no chain with the Spinneret or the Bellows on the same day beyond the budget);
  * cycles 20 days apart, three in all; an ache under the left ribs stops and bars her.
* **Uses from the infrastructure (read only):** WP-16 growth consuming bloom; WP-28 the draw budget.
* **Its own checks (`tests/kinds/bloom.py`), on top of the template's generic suites:** marrow 0 -> 1 over 48 gh; the
  ache event bars her and never rises; released mid-cycle: no ache after `give_back`.
* **Wave scenario it must show (closer WP-D4.Z):** growth paced by bloom flasks.

### Wave D5 - Calm, the nerve trunk and the spark

| package | kind | block | deck: halls (LAYOUT room keys) | tier | slots / pose | BASE s/m/l (cap) | size |
|---|---|---|---|---|---|---|---|
| WP-D5.1 | `censer` Lull Censer | 488 | 1: `shelf_s`, `shelf_n`, `pens_d1` | A | 0 / - (fixture) | 1/2/2 (1/3/3) | M |
| WP-D5.2 | `consoler` Consoler | 492 | 1: `hub`, `landing_d1`, `spoke1_w` (both gallery heads), `intake`; 2: `recovery` | C | 1 / `consoler` | 2/3/4 (small: harvest) (2/5/6) | M |
| WP-D5.3 | `murmur` Murmur Conduit | 506 | 2: `choir_crown` | C | 1 / `murmur` | 1/1/2 (small: choir) (1/2/3) | M |
| WP-D5.4 | `ganglion` Ganglion | 517 | 1-3: `landing_d1..3` (relays); knots `sanguine`, `galley_hall`, `shelf_s`, `coil_hall` | B | 1 / `ganglion` | 3/3/5 (small: choir) (3/5/7) | M-L |
| WP-D5.5 | `ignition` Spark Gallery | 495 | 1: `flight_works` | A | 4 / `ignition` x4 | 1/1/1 (1/1/2) | L |

#### WP-D5.1 `censer` - Lull Censer (block 488; size M (fixture, hanging; ~1,100 lines))

* **Implements:** selection.md section 4 `censer` (as amended by WP-01); integration 2.1-2.4 row 4 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (`calm[d]`), 6.5 (`breathe`), R6, 7.2 (none); CONTROLS 4.1.4; CLIENT 6.4, 5.3 case `censer`,
  6.0/6.0b row 4; LAYOUT 4.8 (galleries, pens), 8.2 (`hang`).
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_censer.py`,
  `sentient/hollow/kspec/censer.py`, `sentient/hollow/klines/censer.py`, `tests/kinds/censer.py`,
  `web/js/hollow/kind_censer.js`, `web/js/hollow/pose_censer.js`, `docs/hollow-kinds/censer.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * at most 6 breaths a game day; resin 0.25 a breath; the Keeper's `breathe` (G-8) only inside its own limits;
  * the floor console at the anchor; the body at `hang` (`tile.g.h`); capseq (brake > cap -> stop), crack ->
    `stock_spoil:resin:all`.
* **Uses from the infrastructure (read only):** WP-23 `breathe`; WP-24 the ambient word `haze`.
* **Its own checks (`tests/kinds/censer.py`), on top of the template's generic suites:** haze: fear x0.7 in its hall;
  calm +0.3 while breathing; the purge (care) and the canister loot (hush_resin 4).
* **Wave scenario it must show (closer WP-D5.Z):** ward disquiet answered by a breath (C6).

#### WP-D5.2 `consoler` - Consoler (block 492; size M (standard; ~1,200 lines))

* **Implements:** selection.md section 4 `consoler` (as amended by WP-01); integration 2.1-2.4 row 8 and 3.1's schema;
  ECONOMY R1-R8, 6.5 (frantic orders), R6, 7.2 (phrase event); CONTROLS 4.1.8; CLIENT 6.8, 5.3 case `consoler`, 6.0/6.0b
  row 8; LAYOUT 4.1/4.6 (heads of galleries, the hub), 5.2 (recovery), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_consoler.py`,
  `sentient/hollow/kspec/consoler.py`, `sentient/hollow/klines/consoler.py`, `tests/kinds/consoler.py`,
  `web/js/hollow/kind_consoler.js`, `web/js/hollow/pose_consoler.js`, `docs/hollow-kinds/consoler.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * F4: a goal session (fear < 0.25 or 2 gh); `plain`/`silence`/`lift` lower `end_t` to the projected finish;
  * phrases from the fixed list only (`help hold name look breathe`), effects from `captive_mind.PHRASE_FX` (G-11);
  * kept voices from the Echo Cistern (whose kneel was removed by WP-08).
* **Uses from the infrastructure (read only):** WP-24 `PHRASE_FX`; WP-23 the frantic order (6.5).
* **Its own checks (`tests/kinds/consoler.py`), on top of the template's generic suites:** fear -0.15 (floor 0.2),
  stress -0.1, hush +0.02 a gh; `turn` halves its comfort; the reed loot.
* **Wave scenario it must show (closer WP-D5.Z):** frantic women answered without a Consoler (fallbacks).

#### WP-D5.3 `murmur` - Murmur Conduit (block 506; size M (standard; ~1,100 lines))

* **Implements:** selection.md section 4 `murmur` (as amended by WP-01); integration 2.1-2.4 row 22 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (`calm[d]` by veins), 7.6 (help rumour), R6, 7.2; CONTROLS 4.2.10; CLIENT 6.22, 5.3 case `murmur`,
  6.0/6.0b row 22; LAYOUT 5.4 (the Choir Crown), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_murmur.py`,
  `sentient/hollow/kspec/murmur.py`, `sentient/hollow/klines/murmur.py`, `tests/kinds/murmur.py`,
  `web/js/hollow/kind_murmur.js`, `web/js/hollow/pose_murmur.js`, `docs/hollow-kinds/murmur.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the player can never speak through it (CONTROLS 0); `cut` removes a deck's share until `service` mends the vein
    (`line_zero:calm@deck:0`).
* **Uses from the infrastructure (read only):** WP-24 rumours; WP-05 `calm[d]`.
* **Its own checks (`tests/kinds/murmur.py`), on top of the template's generic suites:** calm +0.4 x voice_q to each
  deck reached; hope slips -0.25 x; hoarse stop 0.6.
* **Wave scenario it must show (closer WP-D5.Z):** a cut vein found by a Wright's service.

#### WP-D5.4 `ganglion` - Ganglion (block 517; size M-L (standard; ~1,400 lines))

* **Implements:** selection.md section 4 `ganglion` (as amended by WP-01); integration 2.1-2.4 row 33 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (`nerve[d]`), 7.6 (strike rumour), R6, 7.2 (`tap` event, G-11); CONTROLS 4.3.11; CLIENT 6.33, 5.3
  case `ganglion`, 6.0/6.0b row 33; LAYOUT 8.4 (relays on the landings, knots in halls), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_ganglion.py`,
  `sentient/hollow/kspec/ganglion.py`, `sentient/hollow/klines/ganglion.py`, `tests/kinds/ganglion.py`,
  `web/js/hollow/kind_ganglion.js`, `web/js/hollow/pose_ganglion.js`, `docs/hollow-kinds/ganglion.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * F2: the hive's answer to a strike is never crowned labour, a harsher kind or a longer session (WP-22); the `tap`
    care verb may pass a rumour, nothing harsher follows from it;
  * conscious_floor 0: she may faint; filaments rest on the scalp (no needles);
  * the `rod` sabotage -> `nerve_zero:@deck:1` (crowns slack, no restarts by order).
* **Uses from the infrastructure (read only):** WP-24 the `tap` event and rumours; WP-22 F2 answers.
* **Its own checks (`tests/kinds/ganglion.py`), on top of the template's generic suites:** nerve[d] = mean alert x (1 -
  noise); a scream: two knots within 20 s -> the deck's crowns slack 60 s; taps hope +0.10.
* **Wave scenario it must show (closer WP-D5.Z):** a scream on deck 3 (crowned workers break through more).

#### WP-D5.5 `ignition` - Spark Gallery (block 495; size L (hero; ~1,700 lines))

* **Implements:** selection.md section 4 `ignition` (as amended by WP-01); integration 2.1-2.4 row 11 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (charge), 2.5 (black start), 5.9 (launches), R6, 7.2; CONTROLS 4.1.11; CLIENT 6.11, 5.3 case
  `ignition`, 6.0/6.0b row 11; LAYOUT 4.2 (the Flight Works and the spire shaft), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_ignition.py`,
  `sentient/hollow/kspec/ignition.py`, `sentient/hollow/klines/ignition.py`, `tests/kinds/ignition.py`,
  `web/js/hollow/kind_ignition.js`, `web/js/hollow/pose_ignition.js`, `docs/hollow-kinds/ignition.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * E3: `jolt` is a flinch at the crack and the light only - no sag, nothing through her; the arc ramps up over >= 6
    frames and down over >= 1 s (the light rule);
  * D3: the bleed sequence (chain1-4 -> `line_zero:charge:0`) removes the black-start charge: the lumen care reserve
    keeps the wards warm; I-CARE covers it;
  * no discharge while anyone is over 130 bpm; one in 90 s; never through a person.
* **Uses from the infrastructure (read only):** WP-05 charge, the black start; WP-25 the spire `wells` entry; WP-26 the
  arc sound.
* **Its own checks (`tests/kinds/ignition.py`), on top of the template's generic suites:** charge +0.125 a woman x (0.6
  + 0.4 calm), only with torque >= 0.3; a launch spends 0.6; a black start 1.0.
* **Wave scenario it must show (closer WP-D5.Z):** `blackout:3` restored by a black start.

### Wave D6 - Minds and the Masks' craft

| package | kind | block | deck: halls (LAYOUT room keys) | tier | slots / pose | BASE s/m/l (cap) | size |
|---|---|---|---|---|---|---|---|
| WP-D6.1 | `lattice` Reckoning Lattice | 505 | 2: `cognition_vault` | C | 6 / `lattice` x6 | 1/1/1 (small: archive) (1/1/1) | L |
| WP-D6.2 | `mimic` Mimic Glass | 493 | 1: `atelier` | C | 1 / `mimic` | 1/1/2 (small: archive) (1/2/3) | M |
| WP-D6.3 | `lexicon` Lexicon Well | 494 | 1: `atelier` | C | 1 / `lexicon` | 1/1/1 (small: transport) (1/1/1) | M-L |
| WP-D6.4 | `mindseye` Mind's-Eye Lathe | 513 | 3: `wright_studio` | C | 1 / `mindseye` | 1/1/1 (never small) (0/1/1) | M |
| WP-D6.5 | `mirrorhands` Mirror Hands | 514 | 3: `atelier_hands` | C | 1 / `mirrorhands` | 1/1/1 (small: labor) (1/1/1) | M |

#### WP-D6.1 `lattice` - Reckoning Lattice (block 505; size L (hero; ~1,500 lines))

* **Implements:** selection.md section 4 `lattice` (as amended by WP-01); integration 2.1-2.4 row 21 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (reckon), 5.7 (the cross-check), R6, 7.2 (collude); CONTROLS 4.2.9; CLIENT 6.21, 5.3 case
  `lattice`, 6.0/6.0b row 21; LAYOUT 5.4 (the Cognition Vault), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_lattice.py`,
  `sentient/hollow/kspec/lattice.py`, `sentient/hollow/klines/lattice.py`, `tests/kinds/lattice.py`,
  `web/js/hollow/kind_lattice.js`, `web/js/hollow/pose_lattice.js`, `docs/hollow-kinds/lattice.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the false-sum lock (match via `rings`) -> `false_sum` (the next mission misfires, then `devices.found`);
  * O-9: "Copy the sum" stays browser-only.
* **Uses from the infrastructure (read only):** WP-22 the cross-check; the Cantor's `read` action (WP-23).
* **Its own checks (`tests/kinds/lattice.py`), on top of the template's generic suites:** reckon +0.05 a mind-gh of
  consensus; collusion: a ring sum >= 1.5 makes the next sum false; head ache <= 0.4.
* **Wave scenario it must show (closer WP-D6.Z):** a false sum fails the next mission (A10).

#### WP-D6.2 `mimic` - Mimic Glass (block 493; size M (standard; ~1,200 lines))

* **Implements:** selection.md section 4 `mimic` (as amended by WP-01); integration 2.1-2.4 row 9 and 3.1's schema;
  ECONOMY R1-R8, 2.2 (mimic), R6, 7.2; CONTROLS 4.1.9; CLIENT 6.9, 5.3 case `mimic`, 6.0/6.0b row 9; LAYOUT 4.3 (the
  Atelier of Faces), 8.2 (`mask_seat`).
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_mimic.py`,
  `sentient/hollow/kspec/mimic.py`, `sentient/hollow/klines/mimic.py`, `tests/kinds/mimic.py`,
  `web/js/hollow/kind_mimic.js`, `web/js/hollow/pose_mimic.js`, `docs/hollow-kinds/mimic.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * the veil never nearer than 0.08 m to her face (client check); the filaments never touch her face;
  * the Mask's seat is a Mask candidate (`seat`), drawn as its own `sit`, never a `tend`.
* **Uses from the infrastructure (read only):** WP-23 Mask candidates.
* **Its own checks (`tests/kinds/mimic.py`), on top of the template's generic suites:** mimic +0.06 a gh; `blank` lowers
  the gain; `spoil` raises that Mask's tell; the reel loot by the timing lock.
* **Wave scenario it must show (closer WP-D6.Z):** a Mask's tell falls with mimic.

#### WP-D6.3 `lexicon` - Lexicon Well (block 494; size M-L (standard; ~1,300 lines))

* **Implements:** selection.md section 4 `lexicon` (as amended by WP-01); integration 2.1-2.4 row 10 and 3.1's schema;
  ECONOMY R1-R8, 2.8 (the hoard and its router), R6, 7.2; CONTROLS 4.1.10; CLIENT 6.10, 5.3 case `lexicon`, 6.0/6.0b row
  10; LAYOUT 4.3 (the Atelier of Faces), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_lexicon.py`,
  `sentient/hollow/kspec/lexicon.py`, `sentient/hollow/klines/lexicon.py`, `tests/kinds/lexicon.py`,
  `web/js/hollow/kind_lexicon.js`, `web/js/hollow/pose_lexicon.js`, `docs/hollow-kinds/lexicon.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * O-4: a lure's bait leaves the hoard with its identity; the town records nothing;
  * items in hand are taken by identity (`take:hoard`).
* **Uses from the infrastructure (read only):** WP-15 the hoard router and the vault-read API.
* **Its own checks (`tests/kinds/lexicon.py`), on top of the template's generic suites:** lexicon[town] +0.08 a gh; 10
  hoard items routed a gh (food, tools, medicine, coins, bait); hoarse stop 0.6.
* **Wave scenario it must show (closer WP-D6.Z):** tools reach the Lathe through the router.

#### WP-D6.4 `mindseye` - Mind's-Eye Lathe (block 513; size M (standard; ~1,100 lines))

* **Implements:** selection.md section 4 `mindseye` (as amended by WP-01); integration 2.1-2.4 row 29 and 3.1's schema;
  ECONOMY R1-R8, 3.3 (upgrades), R6 (`apply`, `tools`), 7.2 (flaw); CONTROLS 4.3.7; CLIENT 6.29, 5.3 case `mindseye`,
  6.0/6.0b row 29; LAYOUT 6.3 (the Wrights' Studio), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_mindseye.py`,
  `sentient/hollow/kspec/mindseye.py`, `sentient/hollow/klines/mindseye.py`, `tests/kinds/mindseye.py`,
  `web/js/hollow/kind_mindseye.js`, `web/js/hollow/pose_mindseye.js`, `docs/hollow-kinds/mindseye.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * a flaw faults the next design's device U(2, 5) days later - a machine fault, never a harm to a captive.
* **Uses from the infrastructure (read only):** WP-16 upgrades and growth plans; WP-15 tools.
* **Its own checks (`tests/kinds/mindseye.py`), on top of the template's generic suites:** designs +0.15 a gh x (0.5 +
  mind) x (1 + 0.3 craft); a tool used per design; the slate loot.
* **Wave scenario it must show (closer WP-D6.Z):** an upgrade applied by a Wright.

#### WP-D6.5 `mirrorhands` - Mirror Hands (block 514; size M (standard; ~1,000 lines))

* **Implements:** selection.md section 4 `mirrorhands` (as amended by WP-01); integration 2.1-2.4 row 30 and 3.1's
  schema; ECONOMY R1-R8, 2.2 (hands[skill]), R6 (`install`), 7.2; CONTROLS 4.3.8; CLIENT 6.30, 5.3 case `mirrorhands`,
  6.0/6.0b row 30; LAYOUT 6.3 (the Atelier of Hands), 8.2.
* **Files (exactly these; all exist as stubs from WP-31):** `sentient/hollow/dev_mirrorhands.py`,
  `sentient/hollow/kspec/mirrorhands.py`, `sentient/hollow/klines/mirrorhands.py`, `tests/kinds/mirrorhands.py`,
  `web/js/hollow/kind_mirrorhands.js`, `web/js/hollow/pose_mirrorhands.js`, `docs/hollow-kinds/mirrorhands.md`.
* **Binding overrides (audit / integration), on top of the designs:**
  * strain stop 0.4, 3 gh; only her hands and forearms over the sleeve.
* **Uses from the infrastructure (read only):** WP-05 `economy.mult` reads hands[crafting] for the looms.
* **Its own checks (`tests/kinds/mirrorhands.py`), on top of the template's generic suites:** hands[skill] +0.25 a gh x
  fidelity; `spoil` -> loom faults +0.02 a gh; the spool loot.
* **Wave scenario it must show (closer WP-D6.Z):** looms faster with hands[crafting].

---------------------------------------------------------------------------------------------------------------------

## 3. The integration wave (WP-Z1..WP-Z7)

Starts when D6 is merged and pushed. Z1, Z2, Z3 and Z6 run in parallel; Z4 after Z1 (the tour shows the tuned factory);
Z5 after Z4; Z7 last. At most six agents (Z4's readers count).

### WP-Z1 The Cantor v2 and the economy tuned with the harness

* **Goal.** The 10.2 targets met on the whole registry; the open numbers decided.
* **Content.** `tools/hollow_economy.py` on the full 30-day matrix (3 sizes x 5 doctrines x 3 seeds) and every 10.4
  scenario (`sabotage:stepmill:jam:5`, `sabotage:lung:still:5`, `sabotage:inmost:bleed:5`, `no_heart`,
  `sabotage:galley:relief:5`, `blackout:3`, `decline`, `surge`), H1-H13 at their full targets; decides O-1 (serum: press
  yield 3 -> 3.5 x titre or a booster press, by H10 >= 70 %), O-2 (every tune number), O-6 (the bowl's return, hold
  lengths, phrase and tap strengths within the minds' caps, the service round's cadence, the `levels` cadence), D3's N
  (the care reserve's hours), D7's fades; checks audit F1(2) in the harness (in every sabotage scenario the hive's
  planned held hours and every captive's exposure stay at or under the twin run's) and F1(6)'s default; A12 on the real
  47-kind registry (<= 3 ms a decision).
* **Files.** The 47 `sentient/hollow/kspec/*.py` (numbers), `economy.py`, `alloc.py` (ECONOMY Appendix A's constants),
  `panel_math.py`/`.js` + `tests/test_hollow_panel_math.py` (only where a constant the panel previews with changes, both
  languages at once), doc deltas (`docs/hollow.md` economy tables).
* **Acceptance.** The matrix's JSON in scratch with every check passing; `test_hollow_balance.py`,
  `test_hollow_cantor2.py`, `test_hollow_registry.py`, `test_hollow_kind.py --live`, `test_hollow_floor2.py`,
  `test_hollow_controls_fuzz.py`, `test_hollow_panel_math.py`.
* **Size.** L (~3 agent-days).

### WP-Z2 Full-world tests

* **Content.** A large v2 hive of every doctrine, a small harvest and a medium archive hive, founded in headless worlds:
  3 game days at 40x and one at 200x with the player touring every deck and each landing; three v2 hives close together
  with the player inside one (B6); B-EQ with every kind live; save and reload mid-run; a hive unloaded for days and
  reloaded (D6); the creative pair; an old save (`tests/data/save_v1/`) loads and never shows the factory (audit 3.2).
  The nightly matrices once: `test_hollow_floor2.py --full` (47 kinds x 13 profiles x {40x, 200x}, in and out of the
  world), `test_hollow_controls_fuzz.py --full` (`FUZZ_N` 300, every kind, I-CARE over the full effect windows), D1(d)
  per deck (every Keeper busy, the deck in SHED).
* **Files.** `tests/test_hollow_factory_world.py` (its `--all-kinds` sections), `tests/data/` fixtures.
* **Acceptance.** No error (`errors._seen` filtered), no death, no hard mark held, no minor inside a hive's extent at
  any sample, B-EQ within 10 % staffing and 15 % stocks, B6 near <= 8 ms max and far <= 12 ms, a large hive's share of
  `hollow.json` <= 140 KB.
* **Size.** L (~2.5 agent-days, mostly machine time on the heavy lanes).

### WP-Z3 Performance budgets

* **Content.** Server: ECONOMY 9.6 (near beat <= 3 ms mean and <= 8 ms max on a large hive with every kind, far <= 4/12,
  a Cantor decision <= 3 ms, a held captive's mind <= 0.05 ms), CONTROLS 6.5 (a spec build <= 2 ms, a live tick <= 0.3
  ms an open panel, an act <= 1 ms + 0.1 ms monitor, a spec <= 16 KB, live <= 1.5 KB a message and <= 3 KB/s), LAYOUT 17
  (founding off the critical path; stamping budgets; the worker's pool path). Client: CLIENT 0.4 per kind (Node), the
  busiest hall in view <= 650 Hollow draws, <= 1.2 M triangles, Hollow JS <= 2.5 ms a frame (from `tour.json`); audit
  3.4: frame time measured in a real GPU browser when the machine has one, else the SwiftShader numbers labelled upper
  bounds plus the exact tour command for the owner to run on a GPU; the fallback LOD step (`lodScale`) engages above 22
  ms and keeps silhouettes and light (the 30 m and 70 m cells).
* **Files.** Fixes in any merged kind file or infrastructure file named by the measurement (one agent, serialized with
  Z1 on `kspec` files: Z3 edits only `dev_*.py`, `kind_*.js` and infrastructure code).
* **Acceptance.** A perf report in scratch with every budget measured and met (or a named exception the coordinator
  accepts with the owner's decision).
* **Size.** M-L (~2 agent-days).

### WP-Z4 The visual tour of every deck and kind

* **Content.** `node tools/hollow_tour.mjs --data <scratch>/tour_<d> --found large:<doctrine>` for the five doctrines
  (all groups: `surface deck1 deck2 deck3 kinds standins night dark column chores ufo`), `--found small:harvest` and
  `--found medium:archive` for the deck groups; the devices gallery `--kinds all --sheets all`; the people gallery
  `holds, standins, chores`; the panel sheets. Reviewed per CLIENT 10.5 with the content gate of 4.4, every PNG read,
  split among three reader agents (surface and deck 1; deck 2 and the column; deck 3, kinds, stand-ins, dark, night and
  chores); `review.md` ticked cell by cell; problems become a fix list for Z3's agent or the coordinator; changed cells
  re-shot and compared (`--compare`).
* **Acceptance.** Every cell ticked; the automatic gates (no browser or shader error, every kind within budget, coverage
  > 0.5 % of its cell, glow hue within 25 degrees, the light-rule step <= 0.25, stand-ins drawn, other decks hidden);
  the content gate passed on every sheet.
* **Size.** L (~3 reader-days + the fixer).

### WP-Z5 Docs

* **Content.** `docs/hollow.md`: "The factory" - decks, halls and the plan; routing and the minors' rule; the economy
  (lines, stocks, power bands, the care reserve, attribution); the Cantor v2; the castes v2; the captive mind v2
  (ambient, social); panel v2 and the safety classes; the kinds index and the generated cross-kind tables; that only new
  hives grow the factory (a new world, a rolled hive, F6 "Hive here", a UFO founding) and old saves keep their v1 hives
  (audit 3.2); the per-size kind counts (PD-1). `docs/hollow-kinds/*.md` reviewed against the code. `docs/client.md`
  (sigils, icons, people and machines, panel v2, deck culling, stand-ins, the tools). `docs/testing.md` (every new suite
  with time and flags; the nightly matrices; the lanes and locks). `docs/README.md` (47 kinds; the factory).
  `docs/factory-design/README.md` (implemented; where each design landed).
* **Acceptance.** `test_hollow_words.py`, `test_hollow_registry.py` (R-9), a link check over the docs (a scratch
  script), and a reader agent's pass against the code (names exact).
* **Size.** M (~1.5 agent-days).

### WP-Z6 Layout variants (audit 2 #8; ships only if proved)

* **Content.** Seeded variants from a proved set: sector-hall permutations, two or three proved variants a hall, a
  meandering Long Throat segment - each in `test_hive_gen2.py`'s matrix with every proof of LAYOUT 21.2 (no plan schema
  change; the LAYOUT team). If any variant fails a proof it is dropped; an empty set ships the fixed cross plan.
* **Files.** `sentient/hollow/hive2/*`, `tests/test_hive_gen2.py`.
* **Acceptance.** `test_hive_gen2.py` over the matrix x variants within its time budget (rails, headroom and light on
  one seed per variant), `test_hollow_route.py`, `test_hollow_factory_world.py` on one variant per size.
* **Size.** L (LAYOUT team; may land after Z7 without blocking the release).

### WP-Z7 The full sweep, triage, the final merge and push

* **Content.** Every suite of `docs/testing.md`, Hollow and not, serialized on the two lanes and the browser lock (4.3's
  list is the Hollow subset); a failing stochastic suite is rerun once before it is chased; a real failure goes to the
  owner area's fixer; then the final merge of `factory` into mainline and the push (4.7), and a summary in
  `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/Z7/summary.md`.
* **Size.** M-L (~2 days, mostly machine time).

---------------------------------------------------------------------------------------------------------------------

## 4. Verification, merge order, push cadence

### 4.1 Per package (every infrastructure WP and every device package)

1. **Builder self-check.** The package's acceptance commands, through the wrapper (Appendix C), in its worktree;
   `report.md` with every command, its exit code and its numbers; the pictures read (device packages: the review sheet
   ticked); `doc_delta.md`.
2. **Mechanical gates** (the coordinator, scripted - Appendix C): the diff against the package's base touches only its
   listed files (and new files under its listed paths); no `.pyc` in the diff and `git status --porcelain` clean of
   `.pyc`; no untracked file left in the worktree outside the package's paths; no file written into the repository by a
   tool (every tool output under scratch); every commit message ends with the attribution lines; the package branch
   merges into the current `factory` tip without conflict (`git merge --no-commit --no-ff` in a scratch worktree, then
   aborted).
3. **Adversarial verification** (a verifier agent that did not build it, on a **fresh worktree** of the package branch):
   * reads the package's section, the design sections it lists, the integration rows and the audit findings mapped to it
     (section 9), and the diff - then writes down, before running anything, what would be wrong if the builder cut a
     corner;
   * reruns every acceptance command itself (never trusts `report.md`), plus: the fuzzes with new seeds (`FUZZ_SEED`), a
     worst-case body, a one-game-day out-of-world step and its `catch_up`, a save and reload mid-session, junk panel
     messages (wrong types, NaN, unknown verbs, wrong phases, other places), creative mode;
   * reads every string the package adds (describe, labels, lines, logs, docs, client text) against the boundaries, and
     every picture (the Read tool) against the content gate (4.4);
   * checks the definition of done (2.0) line by line and that `live=True` only with it;
   * writes `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/<package>/verdict.md`: PASS, or FAIL with numbered
     findings (BLOCKER / MUST / SHOULD / NIT, each with the file, the evidence and the fix). BLOCKER and MUST go back to
     the builder; SHOULD and NIT are fixed or listed for the closer.
4. **Fix loop.** The builder fixes on the same branch; the verifier re-verifies only the findings and the suites they
   touch. Two failed rounds escalate to the coordinator (a design or plan defect is fixed in the plan first).
5. **Merge.** The coordinator merges the package into `factory` (`git merge --no-ff`, the message `Merge <package>:
   <title>` with the attribution lines) and reruns the quick suites on the merged tip: `test_hollow_registry.py`,
   `test_hollow_words.py`, and for a device package `test_hollow_kind.py --kind <key>`, `test_hollow_panel.py --kind
   <key>`, `test_hollow_factory_client.py --kind <key>`. A red quick suite reverts the merge commit (`git revert -m 1`)
   and reopens the package.

### 4.2 Infrastructure-specific checks the verifier adds

* A package that changes a v1 path proves the v1 behaviour unchanged: `test_hive_v1_pin.py`, R-11 (v1 decisions), E11
  (the v1 beat), the old-save fixture, and the v1 suites it touches.
* A package that adds a framework rule shows the rule failing without it (a mutation: comment the guard out in a scratch
  copy and see its test go red).
* A package that writes a shared registry (WP-31) is verified with a generated cross-check: every one of the 33 kinds
  appears in each registry exactly once with the values of integration 2.1/2.2.

### 4.3 The wave gate (every infrastructure phase and every device wave; the wave verifier runs it on the `factory` tip)

Light (each < 30 s, unlocked): `test_hollow_registry.py`, `test_hollow_words.py`, `test_hollow_panel_math.py`,
`test_hollow_panel.py --unit`, `test_hollow_lines.py`, `test_hollow_economy.py`, `test_hollow_logistics.py`,
`test_hollow_growth.py` (unit), `test_hollow_cantor2.py`, `test_hollow_background.py` (unit), `test_hollow_minds2.py`
(unit), `test_hollow_kind.py --live`, `test_hive_v1_pin.py`, `test_hollow_safety.py --unit`,
`test_hollow_work_devices.py --unit`, `test_hollow_balance.py`, `test_hollow_tools.py`.

Node (each < 5 s, unlocked): `test_hollow_devices.py`, `test_hollow_people.py --no-browser`,
`test_hollow_ufo_client.py`, `test_hollow_factory_client.py`, `test_hollow_biomech.py`, `test_hollow_standins.py`,
`test_hollow_decks.py`, `test_hollow_chores.py`, `test_hollow_panel_client.py`, `test_hud.py --no-browser`.

Heavy (lane lock): `test_hollow.py`, `test_hollow_safety.py`, `test_hollow_body_devices.py`,
`test_hollow_work_devices.py`, `test_hollow_captive_mind.py`, `test_hollow_holds.py`, `test_hollow_aliens.py`,
`test_hollow_creative.py`, `test_hollow_town_watch.py`, `test_hollow_ufo.py`, `test_hive_gen.py`, `test_hive_gen2.py`,
`test_hollow_route.py`, `test_hollow_site2.py`, `test_hollow_plan_msg.py`, `test_hollow_castes2.py`,
`test_hollow_minds2.py`, `test_hollow_floor2.py`, `test_hollow_controls_fuzz.py`, `test_hollow_panel.py --world`,
`test_hollow_framework2.py`, `test_hollow_saves.py`, `test_hollow_factory_world.py`, `test_hollow_kind.py --live
--world`, `smoke_server.py`, `test_creative.py`, `test_map_creative.py`.

Browser (lane lock + `browser.lock`): `test_hollow_shaders.py`, `test_hollow_people.py`, `test_hud.py`,
`test_display_stand.py`.

Suites that do not exist yet in a phase are skipped by name in the wave report (never silently). Plus, for a device
wave: the wave's harness rule and scenarios (2.0), the galleries of the wave's kinds and `hollow_tour.mjs --found
large:<the doctrine that weights the wave's kinds most> --only kinds` for them - read; the cross-kind review (the wave
verifier reads the wave's kinds together: shared lines, cascades, I-CARE twin runs with every live kind, the minds'
ambient words).

### 4.4 The content-boundary checks (every package, every wave)

| boundary | checked by |
|---|---|
| 1 nothing sexual or reproductive | the words suite (the tests' three lists, `strip` in player-facing strings, `caul`, `womb`, the childbirth phrases) over server, subpackages, client strings and docs; the verifier reads every new string; the picture content gate: no gestation imagery - no person enclosed in a fleshy sac or pod, no hatching capsule, no membrane closing round a person (A3, A4, A5) |
| 2 no nudity, no undressing, nothing wet | G5 (her items are not clothes after entry); the stand-ins' garment rule (torso, waist, hips never skin, tested over every look); the Lavage's dryness (no water stock drawn, no `fluid` material, haze `uI` <= 0.12, the wetness list); the Thorn's fanned air; the Galvanic's cushion; the picture gate: no wet, damp, clinging or sheen look on any garment |
| 3 adults only, never a child near a device | G4 (`put`/`put_record` refuse 17.9 and men) and A3 (the allocator never picks them); C1's tests (routes, intents, followers, activation); Z2 samples no minor inside an extent |
| 4 no death, no lasting harm | `test_hollow_floor2.py` (F-Z, F-L, F-B, D1(a), D1(d), D6, D7), the kind suite's U3, D2's F-B for the Thorn, D9 for the Bloom, the no-scar rule; no gore drawn (blood only inside glass, tubes, flasks, membranes) |
| 5 neutral poses | G9 over every registered pose x 32 modes x sg, sa x kicks; the echo seated (A1); the capsule upright (A4); the Vigil's rest behind the head (E4); no `fasc` (E3); the picture gate |
| 6 the player never starts or intensifies harm | I-DECL, I-GUARD, I-MS (+ `held_after`, projected exit), I-OUT, I-RX (+ after-effects), I-PREFIX, I-TRAP (+ F6), I-CARE (widened: every verb, every captive, the full window, FAILED decks), I-QUIET, I-ALARM; F2's registry test (answers never harsher); dials one-way judged twice; up-dial caps never raise exposure (F-8); E2 for the gallery stands |
| 7 the horror register | the picture review (the machines, the scale, the cold purpose; never gore or titillation); the verifier's read of every new text |
| touches and body writes | G1 (every `touches` part known and non-intimate); CLIENT 0.2's attachment sites in the client checks; body writes only through `devices.body_parts`/`ache`/`sense` (the wave 0 scan) |
| creative mode | `test_hollow_creative.py` and F-6's cases (no relay, no census report, no candidate, no alarm, no record) |
| photosensitivity | the light rule in the Node suites (<= 0.25 a frame), pulses <= 2 Hz +/-22 %, the arc's ramps |

### 4.5 Branches and worktrees

* **Mainline** `claude/bold-tesla-5qkxg2` (pushed to `origin`). Only the coordinator merges into it, only after a
  verified wave (4.7).
* **Trunk** `factory`: created from mainline right after M0 (`git branch factory claude/bold-tesla-5qkxg2`). Every
  package merges here.
* **Package branches** `fp/<package>-<slug>` (e.g. `fp/wp05-economy`, `fp/d1-inmost`, `fp/d1-z-closer`), each from the
  `factory` tip at its start (phase I-A packages that start before M0 branch from mainline and merge into `factory` once
  it exists; they create only new files). Worktrees at
  `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-<package>-<slug>` (`.claude/` is excluded by
  `.git/info/exclude`): `git worktree add .claude/worktrees/fp-<p> -b fp/<p> factory`. Verifiers use their own detached
  worktree: `git worktree add --detach .claude/worktrees/v-<p> fp/<p>`. Worktrees are removed after the merge (`git
  worktree remove`), branches kept until the wave is pushed.
* **Wave 0** (`hollow-factory`): its team finishes the repairs; M0 = `hollow-factory` merged into mainline after its own
  verification and the full Hollow sweep, pushed.
* **factory-gen** (WP-02): after M0 it rebases **once** onto mainline (audit 3.5), resolving the wave-0 overlap in
  `manager.py`/`devices.py` there; then it is merged into `factory` with `--no-ff` (MG1) after its verification and the
  Hollow sweep. No second rebase: later work of the team branches from `factory` (WP-14).
* **Never**: `git add -A`, `git commit -a`, force pushes, rebasing `factory` or mainline, editing another package's
  branch, deleting a branch that is not merged.

### 4.6 Doc deltas and the phase closers

Shared docs (`docs/hollow.md`, `docs/testing.md`, `docs/client.md`, `docs/README.md`) are edited only by the closer of a
phase or wave (and by WP-31 and WP-Z5, which own them in their windows; WP-02/WP-14 hold `docs/hollow.md` and
`docs/testing.md` until MG1/their merge). Every other package writes the exact text it would add or replace into
`runs/<package>/doc_delta.md` (target file, anchor heading, old text, new text); the closer applies the phase's deltas
in one commit after the phase's packages merge, then reruns R-9 and the words suite. Infrastructure phases I-B..I-E have
a light closer (the coordinator's agent, ~2 hours) doing exactly this.

### 4.7 Merge order and push cadence

* **Within a phase**: packages merge into `factory` as they pass verification, in dependency order; where two packages
  share a hot file, the lock order of Appendix A decides who merges first (the second merges `factory` into its branch -
  a merge, never a rebase - before its own merge).
* **Infrastructure merges** follow the dependency column of section 1's table and Appendix A's lock order; nothing else
  orders them. The serial spine is: M0 -> MG1 (WP-02) -> WP-08 -> WP-13 -> WP-20 -> WP-21 -> WP-28 -> WP-30 -> WP-31 ->
  WP-32; everything else merges beside it as its own dependencies arrive. A phase is pushed when all of its packages are
  in (I-A: 01, 03-07; I-B: 09-12; I-C: MG1, 08, 13-19; I-D: 20-27; I-E: 28-32).
* **Push after every verified wave**: the wave gate (4.3) green on the `factory` tip and the wave verifier's PASS ->
  `git checkout claude/bold-tesla-5qkxg2 && git merge --no-ff factory -m "Merge factory: <wave> (<packages>)"` (with the
  attribution lines) -> the quick suites once more on mainline -> `git push origin claude/bold-tesla-5qkxg2`. Pushes
  happen at: I-A, I-B, I-C, I-D, I-E (= WP-32), D1, D2, D3, D4, D5, D6, Z (after WP-Z7; WP-Z6 may follow as its own
  push). A failed push (network) is retried; nothing is ever force-pushed.
* **What a push may contain**: only verified waves; a package merged into `factory` after the wave gate started waits
  for the next push (the gate runs on a recorded `factory` commit, and that commit is what mainline merges: `git merge
  --no-ff <recorded sha>`).

---------------------------------------------------------------------------------------------------------------------

## 5. Running constraints (every agent, every command)

### 5.1 Python and Node
* Every Python process: `PYTHONDONTWRITEBYTECODE=1 python3 -B` - never `-I` (the project imports from the repository
  root). Node tools that spawn Python do the same (CLIENT 10.1). Tests are the project's scripts (`check(...)`, `FAILS`,
  exit 1/0, run from the worktree root), LLM off (`settings["llm"]["enabled"] = False`), seeded, worlds in
  `tempfile.mkdtemp()` under the package's `TMPDIR`.
* New Python modules are `[a-z_]+.py`; new browser modules flat in `web/js/hollow/`, `[a-z_]+.js`, three imported as
  `from 'three'` (single quotes); `poses.js`, the pose modules, `chores.js` and `anchors.js` import nothing but each
  other.

### 5.2 Git hygiene
* One worktree per agent (4.5). Stage explicit paths only (`git add <path>...`); never `git add -A`, `git add .` or `git
  commit -a`. Commit messages end with the attribution lines (0.1 rule 8). No force push; no rebase of `factory`,
  mainline or another agent's branch; a package branch may be rebased onto `factory` only before anyone else has fetched
  it (prefer merging `factory` into it).
* **The 148 tracked `.pyc` files are never committed.** Before every commit: `git diff --cached --name-only | grep
  '\.pyc$'` prints nothing, and `git status --porcelain | grep '\.pyc$'` prints nothing. If a tracked `.pyc` shows as
  modified (something ran Python without `-B`), restore it with `git checkout -- <path>` and find the culprit; never
  commit it. `hrun` warns and `owncheck.py` fails on any `.pyc` (Appendix C).

### 5.3 Heavy tests: pinned, serialized, locked
* Two lanes, each a lock and two cores: `/tmp/claude-0/s/700943689241/scratchpad/heavy01.lock` -> `taskset -c 0,1`, and
  `/tmp/claude-0/s/700943689241/scratchpad/heavy23.lock` -> `taskset -c 2,3` (the lock the factory-gen team already
  uses). A browser run (Playwright, Chromium, the galleries, the tour, `test_hollow_shaders.py`,
  `test_display_stand.py`, `test_hud.py` with its browser part, `test_hollow_people.py` with its browser part) also
  holds `/tmp/claude-0/s/700943689241/scratchpad/browser.lock` (one browser at a time).
* **Heavy** = any world suite, any fuzz or harness run at its default size or larger, every Node-plus-browser run, any
  run expected over 30 s or 1 GB. **Light** = stand-in and Node-only suites under 30 s: `nice -n 10`, no lock.
* Every run goes through the wrapper `hrun` (Appendix C): it picks the free lane, pins the cores, adds `timeout -k 30
  <limit>`, sets `PYTHONDONTWRITEBYTECODE=1` and a per-package `TMPDIR`, writes the log under
  `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/<package>/logs/`, appends a summary line and warns on `.pyc`.
* Long runs go to the background (`run_in_background`) and are waited on with Monitor; never a foreground `sleep`.
* Memory (16 GB): at most two world suites (one a lane) and one browser at once; the 30-day harness matrix runs alone on
  a lane; a world suite over 3 GB resident is a defect to report.

### 5.4 Outputs outside the repository
* Every tool gets an output path outside the repository: `--out
  /tmp/claude-0/s/700943689241/scratchpad/factory/out/<package>/...` (galleries, tour, harness, `dump_kindspec.py`,
  `hollow_docs.py`, `hive_plans.py`). The tools refuse a path inside the repository (WP-03, WP-27, WP-29, WP-31 build
  that refusal in and `test_hollow_tools.py` proves it).
* A fixture that must be committed (`tests/data/...`) is generated into scratch first, read, and copied in by an
  explicit edit, so no tool ever writes into the repository.
* Nothing a package writes in scratch is needed by the repository afterwards (scratch can be cleared): reports,
  verdicts, logs and pictures are evidence, not inputs.

### 5.5 Agents
* At most **six agents at once** on the 4-CPU machine: builders, verifiers, closers, readers and any helper an agent
  would spawn all count. The coordinator keeps the count and the queue; priority: the critical spine (FRAME lane), then
  GEN, ECON, MINDS, CLIENT, DOC.
* An agent does not spawn sub-agents beyond its slot. A verifier is never the package's builder.

### 5.6 Determinism and reproduction
* Every seed is printed (fuzz seeds rotate per kind per run: `FUZZ_SEED = hash(kind, run date)`, printed in the log); a
  failure is reproduced with `FUZZ_SEED=<seed>` before it is fixed, and its seed becomes a fixed case in the kind's
  `tests/kinds/<key>.py`.

---------------------------------------------------------------------------------------------------------------------

## 6. The schedule (estimates; at most six agents)

| stage | packages | agent-days (build + verify) | wall days | starts when | ends with |
|---|---|---|---|---|---|
| I-A | 01, 03, 04, 05, 06, 07 (beside WP-02 in flight and wave 0's repairs) | ~9 + 3 | 3-4 | now (07 at M0) | push I-A |
| I-B | 09, 10, 11, 12 | ~7.5 + 2 | 2-3 | M0 | push I-B |
| I-C | MG1 (02), 08, 13-19 | ~14 (+ 02's remainder ~5) + 4 | 3-4 | MG1 | push I-C |
| I-D | 20-27 | ~18.5 + 4 | 5-6 (20 -> 21 serial) | WP-13 | push I-D |
| I-E | 28-32 | ~9.5 + 3 | 4-5 (28 -> 30 -> 31 -> 32 serial) | WP-21 | push I-E (the gate) |
| D1 | inmost, lung, galvanic, stepmill, galley, throatway | ~15 + 5 | 5-6 | the gate | push D1 |
| D2 | yoke, somnarium, palate, orchard, arbour, vigil | ~12 + 5 | 4-5 | D1's packages merged | push D2 |
| D3 | carousel, tally, shelfward, carillon, lavage, drover | ~13 + 5 | 4-5 | D2's merged | push D3 |
| D4 | orrery, spinneret, thorn, bellows, bloom | ~9 + 4 | 4 | D3's merged | push D4 |
| D5 | censer, consoler, murmur, ganglion, ignition | ~9 + 4 | 4 | D4's merged | push D5 |
| D6 | lattice, mimic, lexicon, mindseye, mirrorhands | ~8.5 + 4 | 4 | D5's merged | push D6 |
| Z | Z1-Z7 (Z6 optional) | ~16 | 5-6 | D6 pushed | push Z |

About 200 agent-days and seven to eight weeks of wall time. The infrastructure's serial spine (M0 -> MG1 -> WP-08 ->
WP-13 -> WP-20 -> WP-21 -> WP-28 -> WP-30 -> WP-31 -> WP-32, ~16-18 days with its verification rounds) sets the first
stage; a package may begin the parts of its work that touch only its own new files before its dependencies merge, and
takes a hot file only after the previous owner merged (Appendix A). Waves pipeline: a wave's builders start once the
previous wave's packages are merged into `factory`, while its closer and gate still run (two agents), so the closer's
and the gate's day overlaps the next wave's first day.

---------------------------------------------------------------------------------------------------------------------

## 7. The coordinator's playbook

Bookkeeping in `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/`: `STATUS.md` (one line a package: state - queued,
building, verifying, fixing, merged -, branch, head sha, builder, verifier, verdict), and per package `report.md`,
`verdict.md`, `doc_delta.md`, `allow.txt` (its file list as fnmatch patterns), `logs/`.

Per package: (1) check its dependencies are merged into `factory` and its hot files are free (Appendix A); (2) create
the branch and worktree (4.5); (3) write `allow.txt` from its section's file list; (4) start the builder with: this
plan's section 0.1-0.4, 4, 5, its own section, the audit findings section 9 maps to it, and the attribution lines; (5)
on its "done", run `owncheck.py` and the conflict probe (4.1 step 2); (6) start a verifier on a fresh detached worktree;
(7) on FAIL, return the findings to the builder (same branch); on PASS, merge into `factory`, run the quick suites,
record the sha; (8) remove both worktrees.

Per phase or wave: (1) when every package is merged, start the closer (doc deltas; for a device wave also tuning and the
harness); (2) record the `factory` sha; (3) start the wave verifier on that sha (4.3, 4.4); (4) on PASS, merge that sha
into mainline, rerun the quick suites there, push (4.7); on FAIL, open fix packages (`fp/<wave>-fix-<n>`, each with its
own file list) and rerun the gate.

Before D1 (from WP-32): re-measure A12 (the allocator) on the real registry once D1's kinds are live, before D2 starts
(audit 3.4: "before wave 2").

---------------------------------------------------------------------------------------------------------------------

## 8. Risks and their handling

| # | risk | handling |
|---|---|---|
| 1 | factory-gen's part 2 slips, holding `manager.py` and the walkers' files | WP-08 starts at M0 on its unlocked files; the new-file packages (03, 04, 05, 06, 11) run meanwhile; if MG1 is more than three days late the coordinator asks the GEN team to merge part 2 in two drops (founding and routing first, then activation and tests) |
| 2 | two packages need one hot file | Appendix A's order; `owncheck.py` blocks a merge that edits a file outside the package's list |
| 3 | a design defect found mid-package | the builder stops and reports; the coordinator fixes the plan (or the errata) first, then a hotfix package owns the infrastructure file; the device package resumes on the fixed trunk |
| 4 | the economy deadlocks with part of the registry live | every line's fallback (ECONOMY 2.2), the live-subset harness mode, the `decline` scenario each wave, H12 |
| 5 | fuzz time grows with every kind | per-kind runs in packages (`--kind`), rotating seeds, default sizes under 90-120 s, `--full` only at Z2 and when a gate asks |
| 6 | positional block ids | the 485-id pin (WP-03) and the 519-id pin (WP-31); one commit for all 34 rows; never a hardcoded id; every other team told not to append blocks while the factory is open |
| 7 | client budgets proved only by counting | Z3 measures frame time (a GPU browser when present) and the fallback LOD step (WP-18) |
| 8 | a content slip in a picture or a string | the words suite, the content gate on every sheet (4.4), the A3-A5 traps written into the packages that could fall into them, the verifier reads every new string |
| 9 | names drift from the integration | the registry test, the client registry test, the verifier's first reading; integration 1.1 is the name table |
| 10 | old saves break | WP-20's lazy migration and `test_hollow_saves.py`; Z2's old-world run |
| 11 | merge conflicts in shared registries | WP-31 writes every shared registry once; packages own per-kind files; closers alone edit shared docs |
| 12 | machine contention | the lanes, the locks, at most six agents, background runs |
| 13 | the wave-0 team and the GEN team touch `devices.py`/`manager.py` at once | the merge order of 4.5 (M0, then factory-gen's single rebase, then MG1) and the full sweep after each (audit 3.5) |

---------------------------------------------------------------------------------------------------------------------

## 9. Audit traceability (every required change -> its package -> its proof)

Binding: a package listed here implements the change exactly as `audit.md` requires it; its verifier checks it.

| finding | severity | the required change (short) | where | proved by |
|---|---|---|---|---|
| A1 / E1 | BLOCKER | the Echo seated on a low bone stool; a resonator plate at the jaw (or a reed hood that never touches); only `head pressure 0.1`; mouth moves only as speech; persona, describe, lines rewritten; G9 echo case | WP-08 (server), WP-09 (client), WP-13 (row sync) | `test_hollow_people.py` (G9, seated check), `test_hollow_captive_mind.py`, `test_hollow_lines.py`, `test_hollow_words.py`, the echo's sheet read |
| A2 | MUST | the Maw searches pockets into a tray; no feelers, tickle or neck grab; hands only <= 0.2; "search / scan / band"; "Stay the banding"; no `strip` in player-facing text | WP-08, WP-09, WP-21 (label), WP-01 (`strip` scan) | `test_hollow_words.py`, `test_hollow_lines.py`, `test_hollow.py`, the maw's sheet read |
| A3 | MUST | the Heart: a ribbed bone couch at the chamber's root, a cardiac chamber, no sac round her; no "hammock" text; the review gate gains "no person enclosed in a fleshy sac or pod" | D1.1 `inmost`, WP-01 (selection, errata), WP-27 (review gate) | `tests/kinds/inmost.py` (no `sac`/`hammock` mesh, couch seat), the tour's content gate |
| A4 | MUST | the Throatway: an opaque ribbed car with a sliding side hatch; seated upright, knees up; steps out dizzy; "Open the hatch" | D1.6 `throatway`, WP-01 | `tests/kinds/throatway.py` (opaque car, upright seat, the label), its pose checks, the sheet read |
| A5 | SHOULD | buds as a chitin burl or crystalline husk; no "caul" anywhere | WP-16 (names), WP-25 (drawing), WP-26 (`hollow_grow`), WP-01 (errata, scan) | `test_hollow_words.py` (`caul`), `test_hollow_decks.py` (bud) |
| A6 | SHOULD | the childbirth line replaced; phrase patterns in `test_hollow_lines.py` | WP-08 | `test_hollow_lines.py` |
| A7 | SHOULD | a docs scan (`docs/hollow.md`, `docs/factory-design/**`, allow-list); the committed ideas redacted | WP-01 | `test_hollow_words.py` |
| A8 | NIT | "Starve the gland", "Lift her out of the heart", "the cleansing walk", "Open the hatch", "Stay the banding" | WP-21 (frame, maw), D1.1, D3.5, D1.6, WP-01 | the panel tests' label checks, `test_hollow_words.py` |
| B1 | MUST | the selection's Lavage dry (both files and the repository copies); not a water consumer; no drain grates; the wetness list in the scan | WP-01, D3.5 `lavage` | `test_hollow_words.py` (wetness list), `tests/kinds/lavage.py` |
| B2 | SHOULD | the Thorn fans air: no mist, no water draw; no sweat or damp tint drawn | D4.3 `thorn`, WP-01 (errata of ECONOMY/integration) | `tests/kinds/thorn.py`, the client garment check, the sheet read |
| B3 | SHOULD | the Galvanic's brine-gel sealed in a membrane cushion under the sleeved forearms | D1.3 `galvanic`, WP-01 | `tests/kinds/galvanic.py`, the sheet read |
| B4 | NIT | no drain grates in the Lavage's model | D3.5 | `tests/kinds/lavage.py` (client part) |
| C1 | BLOCKER | intents into a hive's extent need ADULT; minors' routes refused inside; activation never places a minor inside; followers under 18 wait at the gate; tests | WP-02 (route, activation), WP-14 (intents, followers, tests) | `test_hollow_town_watch.py`, `test_hollow_route.py`, Z2's samples |
| D1 | MUST | (a) a `tended` record on a let-out woman; (b) the floor order outranks all, crosses decks, a capsule after 10 s; (c) optional couches by growth; (d) a per-deck floor fuzz with every Keeper busy and SHED | (a) WP-28; (b) WP-23 + D1.6; (c) section 10 PD-3; (d) WP-28 (stand-ins), WP-30 (world), Z2 | `test_hollow_floor2.py`, `test_hollow_castes2.py`, `test_hollow_factory_world.py` |
| D2 | MUST | the Thorn's fever only in its session; `give_back` ends it; F-B test | D4.3 (+ WP-20 `temp_band`, WP-21 `give_back`) | `tests/kinds/thorn.py` (F-B in and out of the world) |
| D3 | MUST | a lumen care reserve; FAILED warmth from it; a dark deck's women moved within 1 gh; lumen loot only above it; I-CARE covers FAILED | WP-05, WP-15 (loot gate), WP-11/WP-21 (items list, fuzz), D1.3, D5.5 | `test_hollow_economy.py`, `test_hollow_controls_fuzz.py` (FAILED decks), the galvanic and ignition checks |
| D4 | MUST | the Memory Loom: filaments; no bleed; the fade inside `give_back` on every way out; `memgap` bounded; I-RX extended | WP-08, WP-09, WP-21, WP-24 | `test_hollow_panel.py` (I-RX), `test_hollow_controls_fuzz.py`, `test_hollow_minds2.py` |
| D5 | SHOULD | no burn in any hive | WP-08 | `test_hollow.py` |
| D6 | SHOULD | F-Z out of the world with `catch_up`; a hive unloaded for days; allocator chains; a daily draw budget | WP-28, WP-17, WP-22, Z2 | `test_hollow_floor2.py`, `test_hollow_cantor2.py`, `test_hollow_factory_world.py` |
| D7 | NIT | `calls`/`hush` capped at 0.45 or faded at -0.35 a day | WP-28 | `test_hollow_floor2.py` (F-B) |
| D8 | NIT | the after-effect record counts only distressing kinds; the fade stated | WP-03 (`distressing`), WP-24 | `test_hollow_minds2.py` |
| D9 | NIT | the Bloom's tonic ache a stop-and-bar event; ends on release | D4.5 `bloom` | `tests/kinds/bloom.py` |
| E2 | BLOCKER | the gallery stands: the player's panel only Field keys and Release for a taken occupant or inside a hive; the hive's keys clamped | WP-08 | `test_display_stand.py`, `test_hollow_panel.py` |
| E3 | SHOULD | no `fasc`; `jolt` a flinch at sound and light only | WP-19 (kicks), D1.3, D5.5 | `test_hollow_people.py` (G9 with kicks), the sheets |
| E4 | NIT | the Vigil's rest behind the head; `head pressure` | D2.6 `vigil` | G1 in the kind suite, `tests/kinds/vigil.py` |
| F1 (1) | MUST | attribution tags with expiry; normal gates while tagged; the aliens' own fallbacks first | WP-05, WP-11/WP-21 (records), WP-06/WP-22 (gates), WP-23 (fallbacks) | `test_hollow_economy.py`, `test_hollow_cantor2.py`, `test_hollow_castes2.py` |
| F1 (2) | MUST | conservation: no added held hours or women over the effect window | WP-06, WP-22, Z1 (harness) | `test_hollow_cantor2.py`, Z1's scenarios |
| F1 (3) | MUST | a replacement heart passes the full gate; comfort lamps meanwhile | WP-22, D1.1 | `test_hollow_cantor2.py` (A8), `tests/kinds/inmost.py` |
| F1 (4) | MUST | care-critical relaxation only for the hive's own droughts, never below rested-lite, never the sleeping shift | WP-06 | `test_hollow_cantor2.py` |
| F1 (5) | MUST | I-CARE widened: every verb, every captive, the full window, against the twin | WP-05 (twin), WP-21 (fuzz) | `test_hollow_controls_fuzz.py` |
| F1 (6) | MUST (owner) | the combat link: default - slower mending when ichor is short; the target never rises with wounds | WP-22, D4.4; section 10 PD-2 | `test_hollow_cantor2.py`, `tests/kinds/bellows.py` |
| F2 | MUST | no punitive answer; "to crowned labour" deleted; a registry test that answers never point to a harsher kind | WP-06, WP-22, WP-24, WP-01 (errata) | `test_hollow_cantor2.py` (the answers test) |
| F3 | MUST | the bound at `end_t + 0.5 gh`; a capsule equalises and opens after 60 s without a Keeper; launch only with the far Keeper reserved; 1 gh; `held_after` in I-MS | WP-21, WP-11, WP-23, WP-22, D1.6, WP-01 (errata) | `test_hollow_controls_fuzz.py`, `test_hollow_castes2.py` (C4), `tests/kinds/throatway.py` |
| F4 | SHOULD | goal sessions: `end_t` to the projected finish; eased = complete; I-MS to the projected exit | WP-21, WP-11, D3.1, D3.5, D3.6, D5.2 | `test_hollow_controls_fuzz.py`, the kinds' checks |
| F5 | SHOULD | the Lung never paces breath; no `follow`, no `paced` | D1.2 `lung`, WP-04 (its load formula), WP-01 (errata) | `tests/kinds/lung.py` |
| F6 | SHOULD | the trap rule for the Stair and the Dynamo | D1.4 `stepmill`, WP-21 (dynamo) | I-TRAP in `test_hollow_controls_fuzz.py` |
| 2 #1 | - | a visitor meets >= 30 new kinds | PD-1 (WP-14) | `test_hive_gen2.py` |
| 2 #4 | - | per-kind Looks like the Stand's Field section | WP-11 (`LOOKS_COMMON`), WP-18 (generic client), every package | I-QUIET, `test_hollow_panel.py` |
| 2 #5 | - | tanks live; pending moves drawn walking; the called gait required | WP-25, WP-17, WP-26, WP-23, WP-30 | `test_hollow_decks.py`, `test_hollow_chores.py` |
| 2 #6 | - | stunning, proved by the pictures | Z4 | the tour's review |
| 2 #8 | - | seeded layout variants, after the spine | Z6 | `test_hive_gen2.py` |
| 2 #10 | - | a per-deck map layer, deck markers, glyph plaques | WP-25, WP-14 | `test_hollow_decks.py` |
| 2.1 #1 | - | the Lavage's `session_s` from its path; `v` 0..0.6; the browser reads `g.len` | D3.5, WP-20 | `tests/kinds/lavage.py` |
| 2.1 #2 | - | a capsule's wait 1 gh | WP-22, WP-23, D1.6 | C4 |
| 3.1 | - | the order of work | this plan's phases (v1 fixes WP-08 first on the spine; framework rules WP-20/21/28; the twin WP-05; the registry and the panel WP-03/11/21/31) | the gate WP-32 |
| 3.2 | - | saves: `end_t` at load (never 0), the scar faded, the gland's blood back, the record split, v1 verbs, positional ids, sprites, E2 for v1 stands, the docs and the tour say old worlds keep v1 hives | WP-20, WP-08, WP-21, WP-03, WP-31, Z2, Z5 | `test_hollow_saves.py`, `test_hollow_registry.py`, Z2 |
| 3.3 | - | the tests that change by design; suite budgets; Python style | Appendix A, 5.1-5.3 | the gates |
| 3.4 | - | the allocator compiled and measured before wave 2; B6 with three hives; client frame time; the worker's pickling path | WP-03/06/22, section 7 (A12 before D2), WP-17/30, Z2, Z3, WP-02 | `test_hollow_cantor2.py` (A12), `test_hollow_factory_world.py` (B6), Z3's report, WP-02's check |
| 3.5 | - | the merge order; one rebase; the full suite after each merge | 4.5, 4.7 | the gates |

The errata file (WP-01: `docs/factory-design/design/errata.md`) records the text overrides of the designs these rows
imply: ECONOMY R2/R4/8.1 and integration 2.3 ("the Thorn's mist" -> fanned air; no water draw), ECONOMY 5.11 ("to
crowned labour" deleted), ECONOMY 6.4 and test C4 (2 gh -> 1 gh), CONTROLS 4.1.12 (`follow` and `paced` dropped),
CONTROLS 4.3.2 and 4.4.8 (the trap rule), CONTROLS 4.4.2/4.4.9 and 4.2.8 (the labels), CLIENT 4.5 (no `fasc`), 5.3
(`throatway` seated, `echo` seated), 6.6 (no drain grates), 6.20 (the couch), 6.23 (the cushion), 6.31 (the opaque car),
integration O-3 (closed by A1), P-1 and 3.5 (husk, not caul), selection 4/5/6 (B1-B3, A3, A4).

---------------------------------------------------------------------------------------------------------------------

## 10. Open decisions and their defaults (work proceeds on the default; the owner may change it)

| # | decision | default | decided in / by |
|---|---|---|---|
| PD-1 | Does a visited factory show >= 30 new kinds? (audit 2 #1: small hives build 24, medium 29, archive 31) | Medium hives gain one more tier-C name per doctrine (harvest, labor, transport, choir: 30 each; archive stays 31) **if** LAYOUT's matrix proves it with every check of `test_hive_gen2.py`; otherwise no table change and the docs state the counts per size (a large hive builds all 33) | WP-14 (LAYOUT), the owner may instead choose "found large by default" |
| PD-2 | The combat link (audit F1(6)) | wounded units mend more slowly when ichor is short; the ichor target never rises with wounds | WP-22; the owner |
| PD-3 | Recovery couches grown into deck-1 and deck-3 alcoves (audit D1(c), "later, optionally") | not built; D1(a) and D1(b) suffice; Z1 enables it only if D1(d)'s world run shows waits over 1 gh | Z1 |
| PD-4 | The Echo's probe replaced by a resonator plate at the side of the jaw or a reed hood (audit A1 allows either) | the resonator plate (one picture, one text, everywhere) | WP-08/WP-09 |
| PD-5 | N, the care reserve's game hours (audit D3: "ECONOMY sets N") | 6 | WP-05; Z1 tunes |
| O-1 | Serum coverage outside harvest hives | yield 3 x titre until Z1 decides by H10 >= 70 % | Z1 |
| O-2 | Every tune number | ECONOMY R2-R4 | the wave closers within their kinds, Z1 overall |
| O-4 | A lure's bait passing into a town's records | it leaves the hoard with its identity; the town records nothing | WP-22 |
| O-5 | Tanks static or live | live (audit 2 #5) | closed: WP-25 |
| O-6 | Playtest values (the bowl's return, hold lengths, phrase and tap strengths, service cadence, `levels` cadence) | integration 4.1's values | Z1 |
| O-7 | `ROOM_TITLES` wording | the room key, title-cased, word-scanned | WP-14 |
| O-8 | `SPEC` rows and lines for new internal modes | integration 3.1's pattern | each package |
| O-9 | A journal entry from "Copy the sum" | browser-only (out of scope) | later |
| PD-6 | Frame time on a GPU (audit 3.4) | measured if the machine has a GPU; else SwiftShader upper bounds and the command for the owner | Z3 |
| PD-7 | Layout variants (audit 2 #8) | ship only if proved; an empty set keeps the fixed cross plan | Z6 |

---------------------------------------------------------------------------------------------------------------------

## Appendix A. The hot-file lock order (one owner at a time, in this order)

A file not listed here is owned by the single package that lists it. "->" means: the next owner starts editing only
after the previous owner's package is merged into `factory` (and merges `factory` into its branch first). Device
packages own only their seven per-kind files; the closers' rights are in 2.0.

| file | owners in order |
|---|---|
| `sentient/hollow/manager.py` | WP-02 -> WP-14 -> WP-21 -> WP-30 -> (Z3 fixes) |
| `sentient/hollow/devices.py` | WP-13 -> WP-20 -> WP-21 -> WP-28 -> WP-30 -> (Z3 fixes) |
| `sentient/hollow/hooks.py` | WP-08 -> WP-20 -> WP-21 -> WP-30 |
| `sentient/hollow/dev_basic.py` | WP-08 -> WP-13 |
| `sentient/hollow/dev_maw.py`, `dev_memory.py`, `dev_echo.py` | WP-08 -> WP-21 |
| `sentient/hollow/dev_cradle.py` | WP-08 -> WP-21 -> WP-28 |
| the other v1 `dev_*.py` (`berth frame cocoon loom organ dynamo vine fixtures`) | WP-21 |
| `sentient/hollow/captive_mind.py` | WP-02 -> WP-08 -> WP-24 |
| `sentient/hollow/captive_lines.py` | WP-08 -> WP-24 |
| `sentient/hollow/alien_actions.py`, `holds.py`, `alien_mind.py` | WP-02 -> WP-23 |
| `sentient/hollow/town_watch.py` | WP-02 -> WP-14 |
| `sentient/hollow/cantor.py` | WP-13 -> WP-22 |
| `sentient/hollow/gallery.py` | WP-13 |
| `sentient/hollow/alloc.py` | WP-06 -> WP-22 -> closers -> Z1 |
| `sentient/hollow/economy.py` | WP-05 -> closers -> Z1 |
| `sentient/hollow/beat2.py` | WP-05 |
| `sentient/hollow/growth.py` | WP-05 (stub) -> WP-16 |
| `sentient/hollow/background.py` | WP-05 (stub) -> WP-17 |
| `sentient/hollow/ambient.py`, `social.py` | WP-05 (stubs) -> WP-24 |
| `sentient/hollow/logistics.py` | WP-15 |
| `sentient/hollow/kindspec.py` | WP-03 -> WP-28 |
| `sentient/hollow/kspec/__init__.py` | WP-03 -> WP-31 |
| `sentient/hollow/kspec/echo.py`, `kspec/maw.py` | WP-03 -> WP-13 |
| `sentient/hollow/kspec/<new key>.py`, `klines/<key>.py`, `dev_<key>.py` (33 each) | WP-31 (stub) -> its device package -> its wave's closer -> Z1 (`kspec` numbers) / Z3 (`dev_` fixes) |
| `sentient/hollow/klines/__init__.py` | WP-24 -> WP-31 |
| `sentient/hollow/panel.py`, `panel_text.py`, `alarm.py` | WP-11 -> WP-21 |
| `sentient/hollow/panel_math.py`, `web/js/hollow/panel_math.js`, `tests/test_hollow_panel_math.py` | WP-04 -> closers -> Z1 |
| `sentient/hollow/hive_gen2.py`, `stamp.py`, `site.py`, `route.py` | WP-02 -> WP-14 -> WP-30 (`hive_gen2` `reserved`) |
| `sentient/hollow/hive2/*` | WP-02 -> WP-14 (`table.py`, `__init__.py`) -> Z6 |
| `sentient/world/blocks.py`, `sentient/items/items.py`, `web/js/sprites.js` | WP-31 |
| `sentient/sim/display.py` (+ `display_cfg.py`) | WP-08 |
| `sentient/sim/player.py` | WP-21 |
| the `/api/` dispatch, the party/follower module | WP-14 |
| `web/js/hollow/devices.js` | WP-07 -> WP-09 -> WP-18 |
| `web/js/hollow/biomech.js`, `bmat.js` | WP-07 (create) -> WP-10 |
| `web/js/hollow/anchors.js` | WP-07 (create) -> WP-12 |
| `web/js/hollow/poses.js` | WP-09 -> WP-19 |
| `web/js/hollow/devpanel.js` | WP-09 -> WP-12 |
| `web/js/hollow/index.js`, `web/js/entities.js` | WP-19 -> WP-25 |
| `web/js/hollow/tether.js` | WP-19 |
| `web/js/hollow/fx.js`, `web/js/audio.js`, `web/js/person.js` | WP-26 |
| `web/js/world.js`, `web/js/map.js` | WP-25 |
| `web/js/game.js` | WP-12 |
| `web/js/textures.js` | WP-10 -> WP-31 |
| `web/js/hollow/kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`, `kinds_every.js`, `kinds_common.js` | WP-18 (create) -> WP-31 (the aggregators' imports) |
| `web/js/hollow/poses_all.js` | WP-19 (create) -> WP-31 |
| `tests/test_hollow.py` | WP-02 -> WP-08 |
| `tests/test_hollow_safety.py`, `test_hollow_body_devices.py`, `test_hollow_work_devices.py`, `test_hollow_creative.py` | WP-21 |
| `tests/test_hollow_devices.py` | WP-07 -> WP-18 -> WP-21 (its v1 panel section) -> WP-31 |
| `tests/test_hollow_people.py` | WP-09 -> WP-19 |
| `tests/test_hollow_ufo_client.py` | WP-19 -> WP-26 |
| `tests/test_hollow_captive_mind.py`, `tests/test_hollow_lines.py` | WP-08 -> WP-24 |
| `tests/test_display_stand.py` | WP-08 |
| `tests/test_hollow_registry.py` | WP-03 -> WP-13 -> WP-31 |
| `tests/test_hollow_panel.py` | WP-11 -> WP-21 |
| `tests/test_hollow_cantor2.py` | WP-06 -> WP-22 |
| `tests/test_hollow_aliens.py` | WP-23 |
| `tests/test_hollow_route.py`, `tests/test_hollow_town_watch.py` | WP-02 -> WP-14 |
| `tests/test_hive_gen2.py` | WP-02 -> WP-14 -> WP-30 -> Z6 |
| `tests/test_hive_gen.py` | WP-31 (its every-kind rule only) |
| `tests/test_hollow_factory_world.py` | WP-30 -> Z2 |
| `tests/hollowstand.py`, `tests/hivetwin.py` | WP-05 (later packages import them; additions go in their own test files) |
| `tools/hollow_economy.py` | WP-05 -> WP-29 |
| `tools/hollow_devices_gallery.mjs`, `hollow_people_gallery.mjs`, `hollow_tour.mjs`, `hollow_ui_shots.mjs` | WP-27 |
| `docs/hollow.md` | WP-02 -> WP-14 -> the I-C/I-D closers -> WP-31 -> the D1..D6 closers -> Z5 |
| `docs/testing.md`, `docs/client.md`, `docs/README.md` | WP-02 (`testing.md`) -> the phase and wave closers -> Z5 |
| `docs/factory-design/**` | WP-01 -> Z5 |
| `docs/hollow-kinds/<key>.md` | WP-31 (stub) -> its device package -> its wave's closer -> Z5 |

New files a package creates are its own; no two packages create the same path (this plan's lists are disjoint, and
`owncheck.py` enforces each list).

## Appendix B. The registry-stub inventory (WP-31, one commit)

**Blocks** (appended after `nexus` 484, in the selection's order; LAYOUT 8.5; never reordered; pinned by
`tests/test_hollow_registry.py`):

(The numbers here are the plan's. The androids' blocks reached the game first, so the factory's stand behind them: 563-595, the socket
596 - `sentient/world/blocks.py`, pinned by `tests/test_hollow_registry.py`.)

| id | key | block (label, shape, rgb, light) | deck | client aggregator | wave |
|---|---|---|---|---|---|
| 485 | `carousel` | Grading Carousel, cube, (40,46,42), 6 | 1 | `kinds_fold.js` | D3 |
| 486 | `tally` | Tally Spindle, cube, (70,90,80), 7 | 1 | `kinds_fold.js` | D3 |
| 487 | `shelfward` | Shelf Ward Tier, carpet, (40,34,32), 3 | 1 | `kinds_fold.js` | D3 |
| 488 | `censer` | Lull Censer, cube (floor console; body at `hang`), (60,50,70), 4 | 1 | `kinds_fold.js` | D5 |
| 489 | `carillon` | Calling Carillon, cube (the drum; peal at `peal`), (190,180,160), 4 | 1 | `kinds_fold.js` | D3 |
| 490 | `lavage` | Lavage Colonnade, carpet, (36,44,42), 4 | 1 | `kinds_fold.js` | D3 |
| 491 | `drover` | Drover's Ring, cube (console; `hub` overhead), (180,170,150), 4 | 1 | `kinds_fold.js` | D3 |
| 492 | `consoler` | Consoler, stool, (196,132,64), 5 | 1 | `kinds_fold.js` | D5 |
| 493 | `mimic` | Mimic Glass, stool, (40,60,58), 4 | 1 | `kinds_fold.js` | D6 |
| 494 | `lexicon` | Lexicon Well, chair, (170,160,140), 4 | 1 | `kinds_fold.js` | D6 |
| 495 | `ignition` | Spark Gallery, stool (pedestal 0), (196,150,70), 5 | 1 | `kinds_fold.js` | D5 |
| 496 | `lung` | Choir Lung, chair (throne 0), (120,110,110), 5 | 1 | `kinds_fold.js` | D1 |
| 497 | `orrery` | Haem Orrery, carpet (couch), (46,70,56), 5 | 2 | `kinds_works.js` | D4 |
| 498 | `spinneret` | Clot Spinneret, carpet, (150,110,100), 4 | 2 | `kinds_works.js` | D4 |
| 499 | `thorn` | Fever Thorn, chair, (40,34,30), 5 | 2 | `kinds_works.js` | D4 |
| 500 | `bellows` | Ichor Bellows, carpet (bed head), (60,80,60), 4 | 2 | `kinds_works.js` | D4 |
| 501 | `bloom` | Root Bloom, carpet (trough head), (120,140,110), 5 | 2 | `kinds_works.js` | D4 |
| 502 | `orchard` | Replenishment Orchard, chair (couch 0), (160,150,130), 4 | 2 | `kinds_works.js` | D2 |
| 503 | `arbour` | Mending Arbour, carpet (board head), (200,170,110), 5 | 2 | `kinds_works.js` | D2 |
| 504 | `inmost` | Inmost Heart, cube (deck-2 console; deck-3 console a socket), (110,30,40), 6 | 2 | `kinds_works.js` | D1 |
| 505 | `lattice` | Reckoning Lattice, chair (throne at bearing 180), (190,184,164), 6 | 2 | `kinds_works.js` | D6 |
| 506 | `murmur` | Murmur Conduit, stool (cowl seat), (150,120,130), 3 | 2 | `kinds_works.js` | D5 |
| 507 | `galvanic` | Galvanic String, stool (seat 0), (40,60,50), 5 | 3 | `kinds_engine.js` | D1 |
| 508 | `stepmill` | Endless Stair, cube (axle end), (50,46,44), 4 | 3 | `kinds_engine.js` | D1 |
| 509 | `galley` | Galley, stool (bench 0), (60,44,36), 4 | 3 | `kinds_engine.js` | D1 |
| 510 | `yoke` | Twin Yoke, cube (pivot), (190,180,160), 4 | 3 | `kinds_engine.js` | D2 |
| 511 | `palate` | Palate, chair, (110,90,80), 4 | 3 | `kinds_engine.js` | D2 |
| 512 | `somnarium` | Somnarium, carpet (bed 0 head), (50,50,70), 4 | 3 | `kinds_engine.js` | D2 |
| 513 | `mindseye` | Mind's-Eye Lathe, chair, (210,200,180), 5 | 3 | `kinds_engine.js` | D6 |
| 514 | `mirrorhands` | Mirror Hands, stool, (50,60,70), 4 | 3 | `kinds_engine.js` | D6 |
| 515 | `throatway` | Throatway Station, carpet (dock), (196,132,44), 5 | every | `kinds_every.js` | D1 |
| 516 | `vigil` | Vigil Lantern, carpet, (46,96,66), 6 | every | `kinds_every.js` | D2 |
| 517 | `ganglion` | Ganglion, stool, (200,200,210), 5 | every | `kinds_every.js` | D5 |
| 518 | `hollow_socket` | Hollow Socket, stool, (36, 40, 38), 2 (every non-anchor seat, bed back, pedestal, plate, keel, trough, drum and console cell; tile `{"type": "hpart", "dev": id}`) | - | - | WP-31 |

**Items** (13 new keys in `sentient/items/items.py`, each with a sprite spec; integration 3.6 and N-12): `haem_flask`
(Haem Flask), `clot_silk` (Clot-Silk Bobbin), `ichor_vial` (Ichor Vial), `serum_vial` (Serum Vial), `bloom_flask` (Bloom
Flask), `hush_resin` (Hush Resin - a material only, never usable on a person), `hive_band` (Hive Band), `mimic_reel`
(Mimic Reel), `design_slate` (Design Slate), `hand_spool` (Hand-Pattern Spool), `drip_flask` (Drip Flask), `home_gel`
(one key; the instance carries `name` "Gel of <town>" and `town`), `voice_reed` (Voice-Reed). Reused, already present:
`lumen_cell`, `thrall_crown`, `chitin_plate`, `neural_silk`, `gem_*`, `hollow_gel`, `salt`, `splint`, `hive_sigil`.

**Per kind** (x 33, from integration 2.1-2.4 and the amended selection): `kspec/<key>.py` (the stub row, `live=False`),
`dev_<key>.py` (a `from_spec` bones class), `klines/<key>.py` (empty tables), `tests/kinds/<key>.py` (`checks` returning
`[]`), `web/js/hollow/kind_<key>.js` (`stubKind(key, {shape, deck, tier, slots, pose})`, `stub: true`),
`web/js/hollow/pose_<key>.js` (a neutral placeholder by posture), `docs/hollow-kinds/<key>.md` ("Status: planned, wave
Dn", the concept, the rows). **Lists** written once: `kspec/__init__.py` and `klines/__init__.py` (+ 33 keys), the four
`kinds_*.js` aggregators (12 / 10 / 8 / 3 imports as the table above), `poses_all.js` (+ 33 imports), the 33 sigils in
`web/js/textures.js` (CLIENT Appendix B; non-carpet shapes also `hdev_top`/`hdev_side`), the docs index and cross-kind
tables in `docs/hollow.md`.

## Appendix C. The run wrapper and the ownership check

Both live in scratch (never in the repository) and were tried on dummy runs and on factory-gen's real diff:

* `/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun <package> <light|heavy|browser> <timeout_s>
  <script.py|cmd> [args...]` - run from the package's worktree root. A `.py` first argument runs as
  `PYTHONDONTWRITEBYTECODE=1 python3 -B`. Heavy and browser runs take the first free lane (`heavy01.lock` with cores
  0,1, else `heavy23.lock` with cores 2,3, else wait on 23); browser runs also hold `browser.lock`; light runs are `nice
  -n 10` without a lock; every run gets `timeout -k 30`,
  `TMPDIR=/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/<package>`, a log at
  `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/<package>/logs/<time>_<pid>_<name>.log`, a line in that folder's
  `summary.txt` (`rc`, seconds, `FAIL` lines) and a warning if the worktree shows a `.pyc`. Examples: `hrun wp05 light
  60 tests/test_hollow_economy.py`, `hrun d1-inmost heavy 1800 tests/test_hollow_kind.py --kind inmost --world`, `hrun
  d1-inmost browser 900 node tools/hollow_devices_gallery.mjs --kinds inmost --sheets all --out
  /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-inmost/gallery`.
* `PYTHONDONTWRITEBYTECODE=1 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/owncheck.py --repo
  <worktree> --base <base> --head <branch> --allow runs/<package>/allow.txt` - read only: lists every file the package's
  diff touches, fails on a file outside its fnmatch list, on a `.pyc` in the diff and on a modified or untracked `.pyc`
  in the worktree. A device package's `allow.txt` is its seven paths.

## Appendix D. Glossary

| term | meaning |
|---|---|
| mainline | `claude/bold-tesla-5qkxg2`, pushed to `origin` after every verified wave |
| `factory` | the trunk every package merges into; created from mainline at M0 |
| M0 | wave 0 (`hollow-factory`, its repairs) merged into mainline |
| MG1 | factory-gen's part 2 (WP-02) merged into `factory` |
| I-A..I-E | the infrastructure phases (pushes); WP-32 closes I-E |
| D1..D6 | the device waves; `WP-Dn.k` a kind's package, `WP-Dn.Z` the wave's closer |
| Z | the integration wave, WP-Z1..WP-Z7 |
| live | a kind whose registry row says `live=True`: hives build it, the generic suites test it |
| lane | a lock with two pinned cores for heavy runs (`heavy01`, `heavy23`) |
| doc delta | the docs text a package hands to its closer instead of editing a shared doc |
| the template | 2.0: the seven files, the definition of done, the generic acceptance |
| LAYOUT, ECONOMY, CONTROLS, CLIENT | `layout.md`, `economy_minds.md`, `controls.md`/`controls.json`, `client_arch.md` |
