# WP-03 KindSpec core - verifier's verdict

**FAIL**: one MUST and five smaller findings, all cheap to fix on `fp/wp03`. The core work is sound: the v1 reproduction,
the DSL, the dump tool, ownership and signatures all check out. The MUST is a content decision the Maw row gets wrong.

Verified on a fresh detached worktree `.claude/worktrees/v-wp03` at `fp/wp03` = `461a565` (base `2ace123`). Every run
went through `hrun wp03-v ...`; logs are in `runs/wp03-v/logs/`. My probes are in `runs/wp03/verify/`.

## What I checked, and what is right

* **Commits.** I read all 11 in full (`93104c4` .. `461a565`). Each has a `gpgsig` header and ends with the two
  attribution lines. Every file any commit touched is in `allow.txt`, intermediate commits included.
* **Ownership.** `owncheck.py --base 2ace123 --head HEAD`: CLEAN (20 files, the plan's list exactly). No `.pyc` was in
  the diff or written by my runs. Both worktrees are clean.
* **Acceptance suite.** `test_hollow_registry.py` passed with seeds 20261214, 4242, 31337, 1, 777, 99 and 2024: rc 0,
  0 FAIL, 326 ok lines, 1.0-1.6 s. That held on the branch, on `factory` + WP-03 (a scratch `merge --no-commit`), on
  `factory` + the current WP-08 tip `48b9cd1` + WP-03, and on `factory-gen` `d48859c` + WP-03.
* **Other suites on `factory` + WP-03.**
  * `test_hollow_words.py`: green. It scans `sentient/hollow/**`, kspec included: 49 files.
  * `test_hollow_lines.py`: green.
  * `test_hollow_safety.py --unit`: ALL OK, 100 ok lines. Its `os.walk` body-part scan covers kindspec and kspec.
  * `test_hollow.py`'s FORBIDDEN list, replayed on the kindspec and kspec strings: no hit.
  * The branch merges cleanly into `factory`.
* **The frozen fixture.** An AST comparison with 2ace123 (`verify/v_frozen.py`) shows `_free_dev`, `_orders`, `_stock`,
  `_staff`, `_rested`, `DOCTRINE_WANTS` and `_prefill` identical. `_order` and `first_station` differ only in
  `from . import` versus an absolute import, and in `DEV.RECOVERY` being frozen to `RECOVERY`.
  * I also read every pure function against its live site: `stock_choice`, `staff_want`, `rested_staff`,
    `rested_show`, `first_order`, `prefill_fav`, `work_order`, `held_flags`, `held_idle`, `beat_power`, `beat_reach`,
    `pen_choice`, `wright_jobs`, `drone_jobs`, and the TEND, FEEDERS, STORE and NOT_MACHINES tables. Each matches its
    site, apart from the two unreachable inputs in finding 5.
* **The kind-naming sites.** I re-grepped all of `sentient/` independently: every `"<kind>"` literal, every read of
  `KINDS`, `CROWNED` and `RECOVERY`, and every `first_station` caller. The builder's audit table covers every site. The
  rest are not kind data: a body organ, a block shape, plan anchor keys, and the `"maw"` order target.
  * The row lines equal captive_lines' keys per prefix, both ways (`verify/v_minds.py`).
  * The touches never name an intimate part.
* **The DSL.** I fuzzed `compile_rule == test` on 60,000 rules over every declared path and op (`verify/v_dsl_fuzz.py`).
  The contexts included Body-like objects, junk values and waivers. There were 0 disagreements and the random draws
  were the same. 75 cases raise in both paths; see finding 3.
* **The id pin.** The JSON equals the live 485-block registry by name. `factory-gen` does not touch `blocks.py`.
* **The dump tool.** It writes valid JSON for 14 kinds to scratch. It refuses the worktree and the main checkout above
  it (rc 2, nothing written).
* **The builder's mutation script.** I re-ran it: 25 of 25 behave as expected.
* **The plan.** The API list is complete. There is no `place` and no counts. All 14 rows are `live=True`.
* **The design tables.** The v2 values match ECONOMY R2 and R3 and integration 2.1-2.3 for the old kinds: `makes`,
  `eats`, `heat`, `mult`, `shed`, `care`, decks, halls, the shift exits and entries, and the chores.

## Findings

1. **MUST (boundary): the Sorting Maw's v1 row gives her a glyph on her hand; decisions.md gives the v1 Maw a band.**
   * *Files.* `sentient/hollow/kspec/maw.py`: the describe at line 10, the docstring at line 5, and the `v2` override.
     `tests/test_hollow_registry.py:781-782`.
   * *Evidence.* `field('maw', 'describe', 1)` reads "...and a painless glyph glows on the back of her hand while she is
     the hive's."
     * decisions.md (binding) says: "**The v1 Maw:** a removable band, never a burned mark". That decision supersedes
       integration F-13's glyph, which the row's docstring cites.
     * WP-08's module (`fp/wp08` `48b9cd1`, dev_basic.Maw and dev_maw) bands her in v1 too: "The Maw marks nobody".
     * The test encodes the superseded split. Line 781 asserts that the v1 and v2 describes differ, as "a v2 hive's Maw
       closes a band".
   * *Fix.*
     * Make the v1 describe the removable band, with no mark or glyph on her skin, for example WP-08's text.
     * Drop the maw's `v2.describe` override, since both generators band her.
     * Correct the docstring.
     * Exercise `field()` in the accessor test on a field that really differs, such as the frame's exit or the loom's
       session.

2. **SHOULD (boundary guard): the check of the decided echo, maw and memory values is weaker than the decisions.**
   * *File.* `tests/test_hollow_registry.py:462-471`.
   * *Evidence.*
     * The per-field "decided value" check is only truthiness.
     * The touch check looks at the part and caps it at 0.2, never at the touch kind.
     * In my mutation probe (`verify/v_mutations.py`, run with the raw-row equality section excluded), three cases
       passed every semantic check:
       * the memory loom with `("head", "pain", 0.2)`, although D4 and the ownership amendment say no needle and no
         head pain;
       * the echo with `("head", "pain", 0.15)`, although A1 allows at most head pressure 0.1;
       * a maw describe of "a glyph seared into her hand".
     * The word list misses sear, brand and mark, and nothing requires the band.
   * *Fix.*
     * Assert that the decided touches are exactly `pressure`: head 0.1 or less for the echo and the memory loom,
       hands 0.2 or less for the maw.
     * Assert that the maw's describe names the band and names no mark or glyph on her.
     * Widen the word list.

3. **SHOULD (bug, junk): `deck_index` raises `OverflowError` on an infinite deck.**
   * *File.* `sentient/hollow/kindspec.py:195-201`.
   * *Evidence.* `deck_index({'deck': inf})` raises `OverflowError`, and `json.loads` accepts `Infinity` from a save.
     * Any clause on `hive.pw`, `hive.band` or a per-deck `hive.line.*` then raises, in `test()` and in the compiled
       closure alike (75 of 60,000 fuzzed rules).
     * The module promises that junk reads as the documented default.
   * *Fix.* Catch `OverflowError` too, or pass the value through `_fin` before `int()`.

4. **SHOULD (minor): `check_effect` refuses three effect keys that integration 2.2 writes.**
   * *File.* `sentient/hollow/kindspec.py:701-703`.
   * *Evidence.* `verify/v_effects.py` runs every effect in 2.2's table through `check_effect`: 86 accepted, 3
     refused. The refused keys:
     * `thorn` `vials: take:serum_vial:n`
     * `bellows` `vials: take:ichor_vial:n`
     * `galvanic` `tap: take:lumen_cell:n`

     `int("n")` fails. These would be refused once those kinds' effects are compiled, at D1 for the galvanic.
   * *Fix.* Accept `take:<item>:n` (every unit ready), or have the errata give those three a number or `take:tray`.
     Settle it before D1.

5. **SHOULD (minor): two inputs where the registry is not exactly v1, one hidden by a test shim.**
   * *Evidence.*
     * `crown_order(None)` gives `('loom', 'dynamo')`. `holds._work_devs` reads `float(power or 0.0)`, which gives
       `('dynamo', 'loom')`. The test at line 637 feeds `p if p is not None else 0.0` to `crown_order`, so the difference
       never shows.
     * `gallery._rested`'s `float(med.get("bone", 1.0) or 1.0)` reads bone 0 as 1.0 (rested), while `REST_MARKS["show"]`
       reads it as 0 (not rested).
     * Both inputs are unreachable today: the hive's power is always a float, and the cocoon's floor is bone 0.6. The
       coordinator nevertheless asked for exact reproduction and proof of it.
   * *Fix.* Make `crown_order` read `float(power or 0.0)` and drop the shim. Note the bone 0 quirk in `V1["show"]`, or
     let `_rand_med` draw bone 0 and record the accepted difference.

6. **NIT (minor): generator defaults are inconsistent, and the convention is misstated.**
   * *Files.* `sentient/hollow/kindspec.py:1404` (`kinds_making(res, gen=2)`), `:1567` (`flow_graph(gen=2)`) and
     `field()`'s docstring at line 1229.
   * *Evidence.*
     * `field()` was made default-less so that no caller reads a v1 hive's kind as a factory's (`23e1eaf`). Yet
       `kinds_making` defaults to the factory generator, and its commit message (`0ccfa8e`) claims "like every other
       accessor". Every other accessor defaults to 1.
     * `field()`'s docstring says a v1 hive reads nothing of `makes`. But `kinds_making(res, 1)` and the beat check
       read `makes.power` and `makes.reach` for v1, and the loom's base `makes` is v1's shares.
   * *Fix.* Require `gen` in `kinds_making`, or default it to 1. Correct the docstring.

## Notes for the coordinator (not WP-03 defects; nothing here for the builder to change)

* **The Hush Cradle's text** (today's, copied faithfully) reads "A membrane chrysalis hanging on fleshy cords"; she
  lies curled in it. This sits close to 4.4's content gate ("no person enclosed in a fleshy sac or pod, no membrane
  closing round a person"). The audit did not flag it.
* **The Choir Organ's text** keeps "a resonator at her throat" with neck pain 0.3 and neck pressure 0.45. That is the
  choking reading A1 removed from the echo, and the audit did not flag it either.

  Both are pre-existing and owned by WP-08 and the owner, not WP-03.
* **Strict mode and the canonical example.** The strict mode refuses integration 3.1's canonical Orrery row as live
  until it declares `label`, `passage`, `free_label`, `free_s`, `med_drift` and `harsh`. It validates as a stub. Tell
  the device packages.
* **The builder's coordinator notes 1-5 are confirmed.** In particular, `kspec/memory.py` has no later owner. WP-08's
  memory touches add forearm pressure 0.1, which the row lacks, and the registry test's DECIDED exemption hides the
  difference for good.
* **The maw's v1 line keys** (`maw_feelers`, `maw_mark`, `maw_through`; WP-08: `maw_search`, `maw_band`, ...) have no
  `<kind>.` prefix and are not in the row's `mind.lines`, so WP-24's dump-built `DEVICE_MODES` will not see them.
* **The loom's `tray`** `{"plates": 4, "silk": 4, "lumen": 4}` allows 12 parts in all, while v1's `TRAY_MAX` is 4 in
  all. This matters for v2 only; it is for a closer.

## Tests I ran

| run | result |
|---|---|
| `test_hollow_registry.py` (seeds 20261214, 4242, 31337, 1) on `fp/wp03` | rc 0, 0 FAIL each (326 ok, 1.0-1.6 s) |
| `test_hollow_registry.py 777`, `test_hollow_words.py`, `test_hollow_lines.py`, `test_hollow_safety.py --unit` on `factory` + WP-03 | all rc 0, 0 FAIL |
| `test_hollow_registry.py` on `factory` + WP-08 `48b9cd1` + WP-03 (seed 99), on `factory-gen` `d48859c` + WP-03 (seed 2024) | rc 0, 0 FAIL |
| `tools/dump_kindspec.py --out out/wp03-v/kindspec.json`; `--out` inside the worktree; `--out` in the main checkout | rc 0 (14 kinds); rc 2; rc 2 (nothing written) |
| `verify/v_frozen.py` (AST: fixture vs 2ace123) | identical modulo imports and the frozen RECOVERY |
| `verify/v_dsl_fuzz.py` (60,000 rules) | 0 disagreements; 75 OverflowError in both paths (finding 3) |
| `verify/v_minds.py` | row lines equal captive_lines' keys for all 10 holding kinds |
| `verify/v_effects.py` | 86 accepted, 3 refused (finding 4) |
| `verify/v_orrery.py` (integration 3.1's example) | accepted as a stub; as live only with the 6 extra fields |
| `verify/v_mutations.py` (19 defects) | the v1-value mutations caught; decided-touch kind, echo pain and a "seared" describe MISSED (finding 2) |
| the builder's `out/wp03/mutations.py` | 25 of 25 as expected |
| `owncheck.py` | CLEAN (20 files) |
