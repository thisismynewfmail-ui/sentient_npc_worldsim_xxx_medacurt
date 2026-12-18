# WP-11 Panel engine core, server, new files (PANEL, I-B) - builder's report (repaired after round 1)

Branch `fp/wp11`, worktree `.claude/worktrees/fp-wp11`, base `factory` at `5444a31`. Built at `7c8f3a9` (14 signed
commits); repaired after the verifier's FAIL (`runs/wp11/verdict.md`) in 10 more signed commits, head `075853f`.
New files only: `sentient/hollow/panel.py` (4,802 lines), `sentient/hollow/panel_text.py` (438),
`sentient/hollow/alarm.py` (180), `tests/test_hollow_panel.py` (3,140+). No existing file edited. No pictures: a
server library and its unit suite (nothing drawn).

## Repair round 1: the verifier's findings, each confirmed, fixed at the root and proved

Every finding was first reproduced with the verifier's own probe (`runs/wp11/verify/`) on `7c8f3a9`; each fix came
with checks run red on the unfixed code and green after (logs `runs/wp11/logs/`, the "before" copies in
`out/wp11/`). All twelve were real; none was left.

| # | finding | confirmed by | the fix (commit) | proved by |
|---|---|---|---|---|
| 1 MUST | the monitor failed open: a non-finite exposure component dropped, a raising `exposure()` read as `{}`, a removed or non-finite `end_t` read as "no clock" | probe_monitor: pain 0.1 -> inf kept, ok, MONOTONE 0; probe_endt: held_s 150 -> 0, ok | `exposure()`: a known component that is no finite number is `math.inf`; a raising or non-dict `exposure()` gives `UNMEASURED` = inf; an infinite end holds her a game day. `end_of()`: None only with no `end_t` at all, `inf` for one that is no time. `_breaches()`: a non-finite reading after the act is a breach; an end present before and missing after is "later". `_run()`: a measurement that raises before refuses, after undoes (it crashed out with the effect kept) (`b2e4f53`, `075853f`) | `sec_monitor`: rogues inf, nan, huge, raises, listy, end_pop, end_inf, end_nan, end_str, end_new, inf_before, raises_before, occ_junk, each undone, refused, counted, her hold unchanged; the measurement's own cases (19 red before) |
| 2 MUST | the break rule left to each table | probe_break: a `break` with no `needs` compiled, offered occupied, broke the device round her | `_compile` refuses a `break` effect without `needs="empty"` or `"safe_circuit"`; the monitor reads `dev["broken"]`: broken after the act with someone in it and her circuit not safe (the kind's `safe_circuit`, default empty) is a breach - a kind's own `do_` included (`e78c263`) | two refused tables; rogue `breaks`; `sec_break` (two presses: not offered occupied, done empty, judged again at receipt, a safe-circuit break standing with her inside) (3 red before) |
| 3 MUST | wave 0's harm-name rule kept for care verbs only | probe_harmname: restart, start, unjam, resume, tighten, put, insert, more, go_faster, boost, shock compiled as player verbs | `panel.harm_name(v, cls)`: the hive's levers (`HIVE_LEVERS`: restart, unjam, retune, rekey, rebalance, rethread, unbind, regrow, refill, resume, start) never; a `harm_word` name never, but for CONTROLS' five device parts in their classes (`PART_WORDS`: lock, clamp, seal release; seal, drain, bleed sabotage - every one of `controls.json`'s 258 verb rows passes); `_compile` applies it to every class; the legacy adapter offers no v1 verb wave 0 calls harm (`d52e032`) | 21 names in the classes a table could give them refused (19 compiled before); the five parts compile; the controls.json check; `bad()` now fails a case refused for a harm name it was not about |
| 4 MUST | nine guards survived the verifier's mutations | `vmutate.py`: 9 green | a check that fails without each: rogues goal_later and dial_up; `sec_break` (safe_circuit's default, a broken device's offers); an `up` for another verb than its `down`; creative-mode noisy hold and lock clack; cfg / preset / focus from 20 m; a v1 press whose halt also opens its harsh lever (wave 0's `_act_kept`) (`b428c98`, `b2e4f53`) | the mutation run below: every one of the eight now red; `cfg32_off` stays the equivalent mutant the verifier named |
| 5 SHOULD | loot handed into the pack inside the measured effect: an undone act duplicated the item; the snapshot's docstring promised the ledger | probe_loot (1): refused, the rack back at 3, the plate in the pack | `_loot` builds and room-checks the items; `_run` hands them over (`_give`) only after the monitor passed the act. `_snapshot(c, vb)` adds the alarm level always, and for sabotage / loot / row verbs the census, ledger and hoard (two-level copies: 0.04 ms where deep copies cost 1.3 ms); the docstring says what is restored (`fe3e531`) | `sec_items`: a loot that also hurts her (a plate, a ruby from the hoard) and a sabotage that also dims a census row, clouds the ledger, raises the alarm - refused, the pack untouched, everything as it was (red before) |
| 6 SHOULD | the static I-OUT check accepted a dead end | probe_iout: compiled; with her held, no offer at all | `_compile` refuses a free, or a step of a release sequence on her place, that needs the device empty, is a trap stop, or needs a safe circuit with no `safe_circuit` hook (`d6a723b`) | four refused tables naming the step; a safe-circuit step with the kind's hook compiles (4 red before) |
| 7 SHOULD | the reserve gate read `gives=` and `draws=` only | probe_loot (2): `take:lumen_cell:1` offered at the reserve | `_take_of` parses `take:<item>:<n>` (`n` counts as one at least); `_res_of` maps the item named either way through `ITEM_RES` (`ac41aa5`) | `sec_items`: two key-only lumen loots not offered at the reserve, offered above it (red before) |
| 8 SHOULD | phrase and tap limits left to each table, the cooldown per place | probe_phrase: 20 phrases 1 s apart; three women spoken to in one second | every phrase / tap verb gets `cd` >= 60 clock s and `cap_gh` <= 6 (a table may only be stricter); their cooldown keyed per device (`_cd_key`) (`9427237`) | `sec_phrases`: the neighbour in the same second -> cooldown; the tap's framework cooldown; the compiled limits; the hourly cap proved on a care verb of its own (red before) |
| 9 NIT | the override's clatter heard at its `down` | probe_misc (1) | the override verb carries no noise; `_do_override` raises the clatter once, when the restraints spring (`a00af0a`) | `sec_overload`: an override let go is heard by no one; a completed one clatters once (3 before) |
| 10 NIT | the bones widget's torso rule a deny-list | probe_misc (2) | `BONE_PARTS`, an allow-list: skull or head, whole limbs, the body's limb parts (`a00af0a`) | nine torso and trunk parts refused; a limbs-and-skull lantern compiles (6 red before) |
| 11 NIT | a release the monitor flags answered "refused" / "Nothing happens." | probe_release | a release that happened stands, is counted in MONOTONE, and is answered as done (alarm, tile, live update); one that did not happen is undone and refused as before (`a00af0a`) | `sec_monitor`: a pair kind's flagged free -> ok with its text, counted, an hdev_live (red before) |
| 12 NIT | the monitor alone over CONTROLS 6.5's 0.1 ms on multi-place kinds | probe_time: 0.090 / 0.171 / 0.440 ms for 1 / 3 / 10 places (the verifier: 0.088 / 0.167 / 0.43) | listed for WP-Z3, as the verdict asks: the ten-place cost is wave 0's body checks (`body_mark` + `hold_marks`, ~0.023 ms a place) and the occupants' deep copies (0.07 ms); this repair added nothing measurable; the act end to end stays inside its budget (0.26 ms median in the suite, 0.64 ms for the ten-place ward's dial) | - |

**A choice made beyond the verdict's letter (finding 1).** The verdict asked for a breach when a reading is finite
before and non-finite after. The monitor here passes only an act whose result it can measure: a non-finite reading
after the act is a breach whatever it was before. So a kind whose `exposure()` is already broken has every non-release
act refused and counted (its releases stand), and its bug shows as a MONOTONE count, which the tests and WP-21's fuzz
fail on, instead of passing silently ("in a player's game it can only ever make a lever do less", CONTROLS 3.10). An
end that is no time before and after is not a breach (nothing can make it later); one present before and gone or no
time after is.

**A choice made beyond the verdict's letter (finding 2).** The verdict's fix reads "broken with someone in it is a
breach". CONTROLS 3.5 allows a break "after a safe release: no circuit of hers open" (`needs="safe_circuit"`), so the
monitor counts a break with her inside as a breach unless the kind's own `safe_circuit` says her circuit is closed
(the default - the device empty - never does with her in it). `sec_break` proves both sides.

**For the verifier's probes:** finding 3's rule now refuses the probes' own verb name `go_wrong` ("go" is one of
`HARM_WORDS`): probe_monitor, probe_endt, probe_goal_later, probe_break and probe_harmname need another name (the
suite's rogues now use `misstep`). Run before that rename, they all answered as fixed: refused, MONOTONE 1, every
`end_t` back at 5150, the break refused at registration, the duplicate gone, one phrase in twenty, the neighbour's
phrase a cooldown, the clatter silent, every trunk bone refused, the release answered ok.

## What was built

* **`panel.py`** - CONTROLS 2.1-2.16 and 3.1-3.6, 3.8-3.10 as a library the device framework routes to (WP-21):
  * declarations (CONTROLS 3.2 / 6.1): `Wd` (all 30 widget types, plus placeholders `Wd.dial/seq/lock`), `Dial`,
    `Verb`, `Step`, `Seq`, `Lock`, `Cos`, `Alarm`, `ArgSpec` (+ `keys`), `ArgOffer`, `Offer`, `Done`, `Controls`;
  * `compile_controls(cls)`: checks a table at registration and raises `TableError` naming the kind and field (ids,
    classes, info/cosmetic never verbs, a care verb never named for harm, every widget/step/lock verb declared, dial
    limits on the safe side, holds 0.5-5 s, string lengths, the light rule for pulses, sounds "(what you hear)",
    presets the fields take, never an overload on a care kind, a procedure needs exposure keys, I-OUT statically);
    derives `Kind.verbs`, the effect keys (written into the KindSpec row), the procedure; builds the structure;
  * the structure cached per (kind, places, variant) and its `sig` (CRC-32 of the canonical JSON); the framework's
    widgets (h.state, h.power, h.who, slots, vit, toll, mode, lines, alarm, log, find) and the placement rules of
    CONTROLS 4.0; `LOOKS_COMMON` (audit 2 #4);
  * value sources of integration 3.4 compiled to functions (`st. pr. s. p. tray. med. vit. ah. line.[@deck] stock.
    study. ledger. census hive. fn: pm:` + `dev.`, `now`, `rt`, literals); `values()`, quantised and JSON-safe;
  * `offer()` (exactly the enabled verbs in view), `act()` (the ten steps of 3.3: refusals 1-5 counted in
    `devices.REFUSED` and never reaching the kind; precondition, items, cooldown, lock, effect), holds timed on the
    server, dials judged twice, sequences as state, five lock types from the hive's seed, find, cosmetics and presets,
    override, the overload's fuse, mass release, phrases and taps, loot, the care reserve, logs and spark rings,
    live diffs (`tick_live`, `on_push`), `send_open`, `close`, `on_message` (all seven panel messages);
  * the monitor: every act's effect measured before and after over every occupied place (exposure components,
    `held_s` to the projected exit, `held_after`, occupancy, procedure flags, the switch, session ends, dials, her
    vitals through wave 0's `hold_marks`); a breach is undone, refused and counted in `panel.MONOTONE`;
  * `legacy_controls(k)`: a v2 table from a v1 kind's hooks (CONTROLS 2.16), with wave 0's `_act_mark/_act_kept`
    kept round the kind's own `act`.
* **`panel_text.py`** - every player-facing string the engine sends (results, whys, item needs, phrases, taps, tabs,
  lamps, framework labels, the Looks, overload/override labels, DONE and LOG with `"*"` framework lines), the
  template renderer (plain `{name}` fields only), game time in words, `describe/label/alien` from the KindSpec rows,
  and `load_klines()` (plan 0.3: merges `klines/<key>.py` DONE and LOG, validated; nothing until klines exists).
* **`alarm.py`** - the one alarm door (CONTROLS 3.9, integration F-5/F-6): `raise_alarm`, `noise`, `record` (the
  sabotage record with its attribution and effect window), `found`; nothing raised, heard or recorded for a hidden
  (creative) player.

## Audit findings mapped to WP-11 (plan section 9), applied

| finding | applied | proved by |
|---|---|---|
| D3 (lumen in the care reserve) | `CARE_RESERVE` = gel, water, salt, haem, **lumen**; a verb that draws on them (`draws=`) or loots an item that takes from them (`ITEM_RES`, integration 3.6: lumen_cell, haem_flask, hollow_gel, salt, drip_flask, home_gel) is offered only while the stock stays at or above the reserve with no care debt - the economy's word when it exists (`reserve_ok`, else `reserve_of`/`stock_of`, else `view`), else the record's; when nothing says what the reserve is: never | `sec_items` (no reserve known / above / at / with a debt), `sec_economy` (WP-05's economy in a scratch tree) |
| F1(1) (attribution) | every sabotage (and every loot or lock with a found level, and the override's stop) writes `dev["sab"][verb] = {t, by, lv, fx, until, lk}`: who, the effect key, the clock time its window ends (`window()`: line_zero/nerve_zero/freeze/lockout hours; None = until the hive undoes it) and the locks forced; never in creative mode | `sec_alarm`, `sec_monitor`, `sec_locks`, `sec_overload`, `sec_economy` (with the economy's own tags) |
| F3 (`held_after`) | an exposure component no verb may raise: the kind's own projection of her time held past her session's end when it gives one (a mover reserved, a capsule's wait), else what the framework's bound (`HELD_BOUND` 0.5 gh, enforced by WP-21) leaves | `sec_monitor`: a quiet sabotage of the movers refused, undone, unrecorded; a harmless one passes |
| F4 (projected exit) | `held_s` runs to the projected exit (`Kind.exit_t`: a goal session's finish, when sooner than end_t), not one hour ahead; `horizon_s()` / `exit_of()` give kinds the same span for their own components | `sec_monitor`: a slower pace on a goal session refused unless the kind lowers end_t to the finish at the hive's rate; `horizon_s` beyond one game hour |
| 2 #4 (Looks) | `LOOKS_COMMON`: light hue, light intensity, glow pulse rate (<= 2 Hz), haze density, membrane translucency, vein colour, spark density, "Machine sound (what you hear)", hall lights from its console - first in every kind's `cos` (legacy kinds too), per-kind defaults by `Controls(looks=)` | `sec_looks` (every spec; I-QUIET deep compare; the pulse cap; > 32 keys dropped), `sec_decl` (pulse and sound refusals) |

## Commands and results (all from the worktree root)

Repair round 1 (head `075853f`):

| command | result |
|---|---|
| `hrun wp11 light 300 tests/test_hollow_panel.py --unit` | rc 0, **395 checks, 0 failed, 2 s** (budget 10 s) - log `runs/wp11/logs/025133_16435_test_hollow_panel.log` |
| `hrun wp11 light 300 tests/test_hollow_words.py`, `test_hollow_registry.py`, `test_hollow_panel_math.py`, `test_hollow_safety.py --unit` | rc 0 each (logs `025135_16473`, `025138_16500`, `025139_16525`, `025141_16558`) |
| `hrun wp11 heavy 1500 out/wp11/tools/mutate2.py <wt> out/wp11/mut3` | 77 mutants (the builder's 20 and the verifier's 28, retargeted to the repaired code, and 29 for the repair's own guards): **76 red**; the 77th `cfg32_off`, the verifier's equivalent mutant - `runs/wp11/mutations2.log` |
| `FUZZ_SEED=4242 / 90210 / 777777 hrun wp11 heavy 600 runs/wp11/verify/probe_fuzz.py` | rc 0 each: 4,000 messages, no exception reported, no breach of the probe's invariants (logs `024824_13844`, `024826_13885`, `024829_13923`) |
| `hrun wp11 light 120 out/wp11/eco05/tests/test_hollow_panel.py --unit` (a scratch tree with `fp/wp05`'s `economy.py` at `a076d4a`) | rc 0, all checks, `sec_economy` included (log `024810_13749`) |
| `--sig` under `PYTHONHASHSEED=1` and `987` | identical |
| the verifier's probes, before and after each fix | as in the table above |
| `owncheck.py --repo <wt> --base 5444a31 --head fp/wp11 --allow runs/wp11/allow.txt` | **CLEAN (4 files)**; the worktree clean, no `.pyc` |

The build (head `7c8f3a9`):

| command | result |
|---|---|
| `hrun wp11 light 120 tests/test_hollow_panel.py --unit` | rc 0, **294 checks, 0 failed, 1.8 s** (budget 10 s) - log `runs/wp11/logs/020105_24434_test_hollow_panel.log` |
| `hrun wp11 light 120 tests/test_hollow_words.py` | rc 0 (my three modules scanned: no hit) |
| `hrun wp11 light 120 tests/test_hollow_registry.py` | rc 0 |
| `hrun wp11 light 120 tests/test_hollow_panel_math.py` | rc 0 |
| `hrun wp11 light 300 tests/test_hollow_safety.py --unit` | rc 0 (it first failed once: its one-door scan read the text `".parts"` in a check message of mine as a body-part access - reworded, `305b0f5`) |
| `test_hollow.scan_words()` (test_hollow.py's string scan, run alone) | no hit in panel.py, panel_text.py, alarm.py |
| `hrun wp11 light 1200 out/wp11/tools/mutate.py <wt> out/wp11/mut` | 20 mutations in scratch copies, each red (19 at first; the 20th, a junk tab resetting the view, got its check in `7c8f3a9`): `runs/wp11/mutations.log` |
| scratch tree with WP-05's `economy.py` (`a34f1d5`, read-only copy) | the whole suite passes there too, `sec_economy` included |
| `owncheck.py --repo <wt> --base 5444a31 --head fp/wp11 --allow runs/wp11/allow.txt` | CLEAN (4 files) |

Numbers (from the suite): the largest spec with every place occupied **10,963 bytes** (the laboratory's Tamper tab;
budget 16 KB); a values pass **0.013-0.089 ms** (budget 0.3 ms; the ten-place ward's Held tab is the slowest); a dial
act end to end (guard, effect, monitor, result, live update) median **0.30 ms** (budget 1 ms + 0.1); a live message
with every place of the ward changed **1,100 bytes** (budget 1.5 KB); offers equal the enabled verbs in **85 views**;
**1,627** player-facing strings through the content scans; **2,500** junk messages reach nothing. Measured beside the
suite: the monitor alone 0.06 ms for one place, 0.33 ms for ten (wave 0's body marks dominate - over CONTROLS 6.5's
0.1 ms for a ten-place kind, inside the act's total); a spec build 0.23 ms (budget 2 ms).

Mutations (each a guard taken out in a scratch copy; failing checks): monitor off 8, the kind's held_after ignored 1,
exit_t ignored 1, step 1 off 11, arg_check off 35, the reserve off 4, an unknown reserve allowing 1, the creative gate
off 3, records in creative 2, the trap rule off 1, dials not judged 4, no lockout 3, hold timing off 2, sequence order
off 4, the focused place ignored 26, a cosmetic leaking into st 1, harm-word care verbs allowed 1, static I-OUT off 1,
restore off 8, a junk tab resetting the view 2.

## The acceptance (plan WP-11), check by check

* I-DECL: `sec_decl` - the stand-in tables compile (two presses added for the break rule), derived classes, effect
  keys of integration 3.1's example; 23 bad tables refused by kind and field at the build, 59 since repair round 1
  (the break rule, 21 harm and lever names, the I-OUT dead ends, the trunk bones), each refused for its own reason (a
  harm name cannot mask another fault); every verb row of `controls.json` passes the name rule.
* I-WORDS: `sec_words` (the three owning suites' lists, childbirth, caul/womb, `strip` in player text).
* sig stable across calls and processes: `sec_sig` (values, cosmetics, an act and an empty device; a second Python
  with another hash seed through `--sig`).
* specs <= 16 KB fully occupied, values <= 0.3 ms: `sec_budget`.
* offers equal the enabled verbs in view: `sec_offers`.
* the refusal-order table: `sec_refusals` (31 messages; a spy proves no step 1-5 refusal reached the kind).
* holds (short, long, cancel, walked off, withdrawn mid-hold): `sec_holds` (+ busy, the network margin, a noisy hold).
* sequences: `sec_sequences` (CONTROLS 2.15's states exactly, the release end to end, a step undone relocks, nothing
  stored, an automatic wait).
* locks (patterns equal panel_math's; three wrong -> 30 s out): `sec_locks` (all five types, re-key on found, sigil).
* find: `sec_find`; presets: `sec_presets`; the legacy adapter: `sec_legacy` (all 14 v1 kinds);
  `held_after` refusal: `sec_monitor` (22 rogue kinds since repair round 1); the Looks fields: `sec_looks`.
* Besides: `sec_sources`, `sec_dials`, `sec_alarm`, `sec_overload`, `sec_items`, `sec_phrases`, `sec_klines`,
  `sec_live`, `sec_text`, `sec_junk`, `sec_reload`, `sec_economy` (skipped by name when WP-05 is not in the tree).

## Deviations from the plan and CONTROLS (with reasons)

1. **Size**: ~4,600 lines of engine (plan ~2,000): the whole of 6.1's function list, the legacy adapter, the monitor
   and its snapshot, the economy-optional reads; docstrings throughout.
2. **A device-level verb acts on place `None`, not slot 0** (CONTROLS 2.15's abridged example writes `("dial", 0)`):
   wave 0's `verb_slot` rule ("a device-level verb is its own place, never slot 0's", tested by test_hollow_safety) is
   kept. Every verb-bearing widget carries `scope`: `device` -> the browser sends `slot: null`; `slot` -> the focused
   place. (WP-12 must follow this.)
3. **The monitor runs before the alarm** (3.3 lists alarm, then monitor): an act the monitor undoes raises nothing.
4. **Every sabotage leaves a record** (3.9 says those with a `found` level): audit F1(1)'s "every effect a player's
   verb causes carries by and an expiry", and a sequence abandoned halfway is a partial state the service can find;
   `lv` is the declared found level (0 when none: popped silently). The override's stop is recorded too.
5. **Verb names** (replaced in repair round 1, verdict 3): `compile_controls` refuses `info`/`cosmetic` verbs
   (CONTROLS 0: values, not verbs) and, in **every** class, a verb named for harm (`panel.harm_name`: wave 0's
   `HARM_WORDS`, the whole name or any word of it) or for one of the hive's levers (`HIVE_LEVERS`), with one
   exemption: the five device parts CONTROLS' own tables name with those words, in the classes that use them
   (`PART_WORDS`: `lock`, `clamp`, `seal` release; `seal`, `drain`, `bleed` sabotage - every verb row of
   `controls.json` passes). WP-21's `register()` must demote a table's verbs by `panel.harm_name`, not the bare
   `harm_word` (see notes).
6. **Hooks and fields beyond 6.1's signatures** (all optional, with safe defaults in the engine): Kind `exit_t` (F4),
   `scale_session` (a scale_session dial's yield - the engine cannot know a kind's yield field), `safe_circuit`
   (default: the device empty), `pins` (a pins lock's rows), `lamp` (h.state); Verb `effect`, `fx` (free, free_all,
   phrase, tap), `tab`, `confirm`, `noise`, `draws`, `trap`, `cap_gh`, `tip`, `opens`, `world`; Lock `pins`, `rows`,
   `cols`, `found`, `tab`; Cos `tip`, `unit`; Controls `toll`, `vit`, `looks`, `state`, `slotmap`, `states`.
7. **Describe lines, labels and alien names are read from the KindSpec rows** (WP-03's decided texts), not copied
   from devpanel.js `DESC` into panel_text (one truth; DESC still carries v1 residue the boundary fixes replace).
8. **Value extensions** (all within the schema's shapes): the toll's value is `{"v", "x"}` (x: the kind's load inputs,
   so the browser previews `panel_math.proj(kind, x)` - WP-04's note asked for it); logs and sparks are `{"all": [...]}`
   then `{"add": [...]}` (entries carry `n`; sparks carry `n`, the samples taken); tray rows carry `en` and the why in
   `note`; `h.who` and `vit` carry `failing` (words); find rows may carry `note` ("kin of Mara Holt"); every section
   carries `g` (its label's glyph word).
9. **The legacy adapter** shows st and the kind's vitals as `list` widgets (static structure, rows as values) rather
   than readouts with one row a key, so a v1 device's sig does not change whenever its st keys do.
10. **`h.power`** is a lamp of the deck's band (the number itself is in the Hive tab's lines), the schema's lamp having
    no number slot.
11. **The care reserve when nothing says what it is**: never offered (D3's safe default), including v1 hives until
    the economy speaks for them.
12. **Find** answers `hdev_found` and an `hdev_result` (`Found N.`); its rate limit (4 a second) counts junk finds too.
13. **The open governor housing** is recorded with a found level of 0.05 (`OV_FOUND`, CONTROLS' quiet range 0.03-0.10:
    the number is mine).
14. `--world` prints a skip line: the live-hive sections are WP-21's (plan).

## Notes for the verifier

* The suite runs the engine through `panel.on_message` with the real `devices.Devices` and real people (life/npc.py)
  on stand-in hives; the stand-in kinds are registered into `devices.KINDS` in the test process only (never through
  `devices.register`, whose harm-word rule would demote the Orrery's `clamp`).
* `sec_sources`, `sec_items`, `sec_offers`, `sec_live` run with the economy held out (`no_economy`): they check the
  engine's own reading of hand-made records, and mean the same before and after WP-05 merges; `sec_economy` covers
  the composition when the economy is in the tree (it was, in a scratch copy with WP-05's `economy.py`).
* The one `[hollow] a panel predicate failed (x.free)` line in the output is `sec_sequences` checking that a failing
  predicate never enables anything (errors.note, once).
* Mutation tools and their scratch copies: `out/wp11/tools/mutate.py` (the build's 20) and
  `out/wp11/tools/mutate2.py` (repair round 1: 77, retargeted; `python3 -B mutate2.py <wt> <out> [names]`) - each
  copies `sentient/`, `tests/` and `controls.json` to scratch and never writes in the worktree.
* The kind hooks the repair reads: `safe_circuit` now also decides whether a break may stand with her inside and
  whether a safe-circuit step counts as a way out at registration (no hook: the device empty, never while she is
  held).

## Notes for the coordinator (WP-21's wiring, WP-12's renderer, the economy)

* **WP-21**: route `Devices.on_message`'s seven panel types to `panel.on_message(D, conn, msg)`; `send_panel` ->
  `panel.send_open`; `step` -> `panel.tick_live(D)` (it paces itself to 0.5 s and runs the fuses and the spark rings);
  `push` -> `panel.on_push(D, dev)` - and **not** wave 0's `send_panel` re-send, which would overwrite the v2 `Offer`
  with a tuple and a v1 spec. Re-export `MONOTONE`, `raise_alarm`, `found`, `log` (= `panel.log`) from devices.
  `register()` should call `panel.compile_controls(cls)` (which refuses a table with a harm-named or lever-named verb
  in any class) and keep its demotion for everything else - by `panel.harm_name(v, cls)` for a kind with a table (the
  bare `harm_word` would take CONTROLS' `clamp`, `drain`, `bleed` and `seal` from the release and sabotage verbs that
  need them), by `harm_word` for a v1 kind without one (5. above; repair round 1).
  Kind defaults to add: `exposure` {}, `vals` {}, `exit_t` None, `emergency` (give_back), `safe_circuit` (empty),
  `find` (None -> the census), `scale_session`, `pins`, `lamp`. `tile()` publishes `st.clue` (`panel.clue_st` /
  `ensure_clues`). The service chore calls `panel.retune(H, hive, dev, by)` and `alarm.found(H, hive, dev, None,
  by_unit)` (raises, pops, re-keys); `dev["p_low"]` marks a dial off the hive's setting. `sim/player.py` saves
  `hdev_presets` and loads them through `panel.clean_hdev_presets`. A mass release today raises 0.35 per woman through
  wave 0's `on_freed`; CONTROLS' `0.35 + 0.10 (n - 1)` follows once `on_freed` goes through `raise_alarm` (F-5).
  WP-16's regrow/repair should clear `dev["ov"]`.
* **WP-12**: the protocol is CONTROLS 2.1-2.16 with the conventions of 2. and 8. above (the place rule above all).
  Message and value shapes are in the module's docstrings and `doc_delta.md`.
* **WP-05**: the engine calls `economy.power_at`, `band`, `level`, `view`, `reserve_ok` or `reserve_of` + `stock_of`,
  `draw(care=False)`, `sabotage`, `take_loot(..., dry=True)` - all present in `fp/wp05` at `a34f1d5` with matching
  signatures; the economy raises no alarm (F-5) and the panel raises it through `alarm.raise_alarm`.
