# WP-08 verdict (adversarial verifier, fresh round after the container restart at ~00:59)

**FAIL - two MINOR findings (SHOULD); no BLOCKER, no MUST, no boundary weakened.** Final, 01:50 UTC, 2026-12-18.
Worktree: .claude/worktrees/v-wp08 (detached at fp/wp08 = 6e198b6). Base: factory 5444a31 (merge-base 2ace123).
Every run below went through hrun as wp08-v (logs: runs/wp08-v/logs/); probes and chains: runs/wp08/verify/v2_*.

## Findings

1. MINOR (SHOULD) - test coverage: the Echo Cistern's server describe and touches (audit A1, a BLOCKER) are guarded by
   no test, on fp/wp08 or after the merge. Evidence (mutation): in a scratch copy of factory+fp/wp08
   (tmp/wp08-v/r2/mut_echo) dev_basic.Echo put back to 2ace123's values ("A bell of dark glass over a kneeling woman, a
   probe at her throat..."; touches neck pain 0.45, neck pressure 0.4, l/r_shin pressure 0.3): test_hollow_lines,
   test_hollow_registry (its DECIDED attributes are exempt from the module comparison and its touch caps read the KindSpec
   rows, not the module), test_hollow_words, test_hollow_captive_mind --no-world, test_hollow_work_devices --unit and
   test_hollow_safety --unit all stay rc 0 (wp08-v/logs/012358_* .. 012404_*). The Maw (test_maw) and the Memory Loom
   (test_memory) got kind-level checks; for the Echo only the persona, PAINS and lines are checked. A merge or a later
   edit of dev_basic.py can bring the kneel and the throat back unseen. Fix (a WP-08 file): in
   tests/test_hollow_captive_mind.py sec_v1_fixes check D.KINDS["echo"].describe (a seat, "resonator plate", "jaw"; no
   kneel/knee/probe/throat/"mouth open") and that D.KINDS["echo"].touches is exactly one ("head", "pressure", x) with
   x <= 0.1; show it red with the mutation above.

2. MINOR (SHOULD; needs a coordinator ruling) - E2's scope is wider than decisions.md's "Display Stand with a Hollow
   captive". sim/display.py hive_of() answers "hive" for ANY stand within a hive's bounds + 2 m (H.inside is x/z only on
   v1; room boxes after MG1) and "gallery" for a hive's stand, whoever is in it, so the player's own companion (no captive)
   on the player's own stand there gets only the Field keys and a clamped pose - the builder's test asserts exactly that
   ("... is the hive's study whoever is in it", test_display_stand.py sec_hollow_stands). decisions.md: "The owner's own
   Display Stand feature is unchanged for everyone else" (this round's coordinator note: "the Display Stand clamp for
   Hollow captives only"); audit E2 / plan WP-08: "or any stand inside a hive's extent". The deviation is not in report.md,
   whose summary says "The owner's own stands are untouched" (display.py / display_cfg.py say the same of "the owner's
   own stands, with anyone else in them"). Fix: get the ruling; (a) captives only - hive_of gives "hive"/"gallery" only
   for an empty stand or a taken occupant (_take already clamps a taken occupant at the put) and the test's "whoever is
   in it" case flips; or (b) the audit's reading stands - list it as deviation 9 in report.md and say "a stand in a hive's
   extent" in those sentences. Either way the notice "The hive keeps her pose" then fits (today it is also shown for a
   man in such a stand, or an empty one).

## Notes (no change asked of WP-08)
- test_hollow_lines' BIRTH misses "give/gives/given birth" and "bore him a son"; the words suite's BIRTH on factory
  (tests/test_hollow_words.py:66) catches those tenses in every server string, so nothing is unguarded after the merge.
- Residue outside WP-08's files, as the builder listed: manager.escaped writes "scar" and keeps med.band (routed to
  WP-14); founding and intake_record set glyphs; alien_actions._maw's no-Maw fallback sets a painless glyph;
  alien_lines' three mark lines; devices.py:632 "needles" comment; devices._update_held still flags the echo not sitting
  (the registry's "the one flag that changes"); person.js/fx.js; captive_mind's pen kneel animations (WP-24/owner);
  displaymenu.js does not grey the refused sliders (no package owns it; the server sends the held settings back).
- Flaky checks seen this round, none in WP-08's code: test_display_stand "a guard who sees them goes for the captor"
  (failed on 2ace123 Dec 14: runs/wp08/logs/064354_10123:289; 2ace123 today ok); test_hollow_creative "a doorway by the
  gate" (2ace123 today FAIL, fp/wp08 ok); test_hollow_holds "prised off ... dazed (flee)" (holds.py; the same commit ok
  at 00:54); r2/mg test_hollow's WP-02 deck-3 escape (one FAIL, then ok on rerun 013050_13069, and ok on factory+
  factory-gen alone 012139_9568).

## Checked OK
- 5 commits (eecda3b 14a51c0 48b9cd1 ac76283 6e198b6): one gpgsig header each; both attribution lines end each message;
  no model names in the diff, report or doc delta; no .pyc in the diff; the worktree clean after every run.
- owncheck (base 2ace123 and base factory): CLEAN, 15 files. test_hollow_work_devices.py: only its Memory Loom and Maw
  checks changed (+ its docstring sentences, test_maw added to main's list) - the coordinator's amendment kept.
- fp/wp08 (6e198b6): light test_hollow_lines, test_hollow_work_devices --unit, test_hollow_captive_mind --no-world,
  test_hollow_safety --unit rc 0; heavy test_hollow (81 ok, the Maw and minors lines live), test_hollow_captive_mind,
  test_hollow_work_devices, test_hollow_body_devices, test_hollow_safety, test_hollow_town_watch, test_hollow_aliens,
  test_hollow_creative, test_hollow_ufo, test_hive_gen, smoke_server rc 0; test_display_stand --no-browser 345 ok + the
  flaky guard check (its "Hollow's stands" section all ok); test_hollow_holds 1 flaky (above).
- merge into factory 5444a31 (r2/mf): automatic; test_hollow_registry, test_hollow_words, test_hollow_lines rc 0. Doc
  delta: check_delta 26 ok / 0 bad on 5444a31; applied (r2/mfd) the words suite stays rc 0 (3 stale [pending] entries).
- merge after MG1 (r2/mg = factory + factory-gen 69ec8d4 + fp/wp08): automatic, no conflict (captive_mind.py,
  test_hollow.py auto-merged); test_hollow_registry, test_hollow_words, test_hollow_lines, test_hive_v1_pin,
  test_hollow_town_watch, test_hollow_captive_mind, test_hollow_work_devices rc 0; test_hollow rc 0 on rerun (87 ok) with
  every WP-08 Maw and minors check ok on the v2 hive.
- probes: verify/v2_probe_units.py (world-free) all ok - hive_clamp/field_only on junk (NaN, inf, strings, lists),
  mark_glows/band_on/gaps_now tables, the snapshot never sends mark 2, minor_add/hive_near/_adult (fight, follow,
  investigate in the margin and at its edge, a non-list pos, the watch, shelter, curfew).
  verify/v2_probe_world.py on fp/wp08 (v1 hive) and on r2/mg (after MG1): every captive's snapshot mark<=1, band<=1; a
  real gallery placement by a Wright; the player's panel there (30 wide settings over the rate, every built-in preset, a
  wide custom preset, reset) takes no pose and no motion - 51/52 display_states, all in the envelope, all with `hive`;
  40 Wright studies never past the envelope; Release frees her; a Hollow captive put by the player on their own far stand
  with a wide cfg is clamped from the first state; after her escape the stand is the owner's again; the Maw refuses a
  17.9-year-old (no hold, band or mark); the real brain offers a 17.9-year-old no rescue and no search into the hive
  (a grown-up both).
- the plan's greps: no BLEED_ML and no neck grab in sentient/; "tickle" only in the base game's body.py docstring; no
  kneel/knee/probe/throat in the echo's describe, docstring, persona, PAINS, lines, thoughts or WORDS (but "never at the
  throat").
- every new string read against the boundaries: lines, thoughts, persona, PAINS, EVENTS, WORDS, the hive log, the
  stand's notice, docstrings, report and doc delta - nothing sexual or reproductive, no clothing taken (H.strip keeps
  cloth:), adults only, no lasting mark or harm, neutral poses, no player verb that starts or raises harm.

- test_display_stand.py with the browser (hrun wp08-v browser, 540 s, wp08-v/logs/013406_14179): parts 1-3 green but one
  server check that passed on the same commit three times ("a wall opened: they get out ..." - the base game's locked-in
  scope, flaky under load); part 4: 10 FAILs, every one also failing on 2ace123 (Dec 14, runs/wp08/logs/064354_10123):
  rotation, red colour, arm spread, ankle cuffs, the flinch, the wrist cuff, right-click, the sliders, the page's last
  evaluate (a null slider here, "Target crashed" there), the screenshots; the base's two menu FAILs passed here. Part 4's
  stage is the player's own stands far from any hive (hive_of None): no WP-08 regression.

## Evidence kept
- verify/v2_probe_units.py, verify/v2_probe_world.py, verify/v2_chain_*.sh and their .txt outputs.
- scratch clones (all --shared, nothing written to the repository): tmp/wp08-v/r2/mf (factory + fp/wp08), r2/mfd (+ the
  doc delta), r2/mg (factory + factory-gen + fp/wp08), r2/mg0 (factory + factory-gen), r2/base (2ace123), r2/mut_echo
  (finding 1's mutation).
