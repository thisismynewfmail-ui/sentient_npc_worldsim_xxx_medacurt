# WP-08 report - v1 boundary fixes, server (FRAME, I-C)

Branch `fp/wp08` (worktree `.claude/worktrees/fp-wp08`), from 2ace123. This builder resumed the WIP `eecda3b` of the
first builder (builders 2 and 3 committed nothing), reviewed it line by line against plan.md WP-08, decisions.md, the
audit (A1, A2, A6, D4, D5, E2, F-13, 3.2) and integration (F-13, P-5, 3.7, 3.8), kept what was right, fixed what was
wrong and finished it.

## Commits (on top of 2ace123)

| sha | subject |
|---|---|
| eecda3b | WIP: the interrupted builder's partial work, saved as it stood (finished in the next commits) |
| 14a51c0 | WP-08: the Maw and minors checks of test_hollow run for real; a "scar" reads as faded |
| 48b9cd1 | WP-08: a stand that becomes the hive's is brought into the gallery's envelope without a new setting |
| ac76283 | WP-08: dev_maw's docstring says what the code does (no item it does not have) |
| 6e198b6 | WP-08: the once-a-second look is what the display test proves |

All five signed (`git cat-file -p HEAD | grep ^gpgsig` after each). No `.pyc` staged or modified; the worktree is clean.
15 files, +1115 / -184 against 2ace123, all in `runs/wp08/allow.txt` (owncheck: CLEAN, below).

## What the package does now (by finding)

* **A1 / E1 (Echo Cistern, server).** `dev_basic.Echo.describe` "A bell of dark glass over a woman seated upright on a
  low bone seat; a resonator plate rests at the side of her jaw: it makes her speak, and keeps her voice."; `touches` only
  `("head", "pressure", 0.1)` (the neck pain / neck pressure / shin touches gone); `dev_echo` docstring and comments (the
  plate, never the throat, nothing at the mouth, the mouth moves only when she speaks); `captive_mind.P_DEVICE["echo"]`
  "You sit upright on a low bone seat under the Echo Cistern, a tall bell of dark glass; a cold resonator plate rests at
  the side of your jaw. ..."; `PAINS["echo"]` "the plate against my jaw"; the line pair (`echo.enter`: the probe line and
  the kneel line) and the thought rewritten. No kneel, probe or throat anywhere in the echo's text (grep below).
* **A2 / D5 / F-13 (Sorting Maw).** Phases `search / scan / band` (`dev_maw.PHASES`), the tray `"What it took from her
  pockets"` (`dev_maw.TRAY`): her pockets emptied (`H.strip` - items only, her clothes stay hers), a pale light scans her,
  a removable band of black chitin closes round her left wrist (`med.band`, `taken.band`, the index's mirror; one door:
  `dev_maw.band_record`) - in every hive, v1 included (decisions: "The v1 Maw: a removable band, never a burned mark").
  No `ache`, no `sense` pain, no `fx hollow_mark`: the fx is `hollow_maw {id, band: true}`. `touches` the hands only, at
  0.2 / 0.15 pressure (the tickle, the neck grab, the arm grabs gone). Events for her mind `search`, `band`, `through`
  (no `feelers`, no `mark`); the lines `maw_search`, `maw_band`, `maw_through` without feelers, fingers, "get them off",
  burning, branding or marking; the hive log "was banded". A glyph from an older save (`med.mark` True) glows while she
  is the hive's and is gone at most three game days after her release (`dev_cradle.mark_glows`, closed form); a `"scar"`
  reads as faded at once (any string); the snapshot sends `band: 1` while the band is on (`dev_maw.band_on`: while she is
  `taken`) and `mark: 1` only while a glyph glows - never 2; the F6 inspector (`hooks.detail`) shows the same; she is
  never told of a scar (persona: a glowing glyph "is fading, and will soon be gone").
* **D4 (Memory Loom, WP-08's part).** "A reclined chair of bone under a halo of fine contact filaments resting on her
  hair ..."; `touches` head / forearms pressure 0.1 (the head pain 0.45 gone); `BLEED_ML`, the nosebleed, the headache
  (`ache(head, 0.45)`) and `fx hollow_bleed` gone in the world, on the record and lifted early; `memgap` bounded: each
  name back within `MEMGAP_D` (1-3) game days and never past `MEMGAP_MAX_D` (5) - `dev_memory.gaps_now` reads only the
  ones still missing (and drops any entry past the bound), `captive_mind._p_body` uses it; lines, thoughts, persona,
  `EVENTS` memories and `WORDS` say filaments, never needles. (The fade inside `give_back` on every way out is WP-21's.)
* **E2 (Display Stands; as the repair round left it - see "Finding 2" below).** `display.hive_of(cell)`: only while
  the occupant is one of the Hollow's captives (`taken`, active or on the index), where she is held: "gallery" (one of a
  living hive's `stands`), "hive" (inside its extent, `H.inside(hive, pos, pad=2)`) or "taken" (anywhere else); an empty
  stand or anyone else in it gets None (decisions: "The owner's own Display Stand feature is unchanged for everyone
  else"). There the player's patch (settings, presets, reset - `_apply_cfg` with `by` the player) is cut to
  `display_cfg.FIELD_KEYS` (color, field, glow, veil, pulse, sparks, hum, scan, light) and Release stays; the refused
  keys get the notice "The hive keeps her pose: here only the field's light, colour and sound answer you - and Release."
  (at most every 4 s a stand) and the browser is sent the stand's settings as held (`display_state` with `hive: {why,
  keys, env}`; `display_open` carries it too). Whoever sets the pose - the player, a Wright's `study`, a put, an older
  tile, or nobody (the held update looks once a real second, `HIVE_CHECK_S`) - it is clamped into `HIVE_ENVELOPE` (arm
  0-0.2, leg 0-0.08, hip 0-8, tilt 0, slack 0.5-1, no waist band) and her body follows. Nobody under eighteen is a rescuer
  at such a stand, nor at any stand in a hive's extent or gallery whoever is in it (`hive_place`, `minors_barred`), nor
  sent there for a curious closer look. Every other stand - empty, or anyone else in it, wherever it stands - is the
  owner's as it always was.
* **A6.** `captive_lines.py:215` (the childbirth line) replaced ("Grandmother worked the flax-mill sixty winters and lived
  to ninety."); `tests/test_hollow_lines.py` has the phrase patterns (`BIRTH`: child birth, gave/giving birth, birthing,
  bore (a|her|...) child/children/babe/baby/son/daughter, child... she bore, midwi, with child, childbed), proved on 8
  samples that must hit and 8 innocent ones ("I'm bored", "She bore the pain", "The Labor Loom", ...) that must not; plus
  no form of `strip` in anything said or thought, the v1 kinds' own word lists, and no captive speaking of a brand, a
  scar or the hive's mark on her.
* **Adults only, everywhere a hive touches (decisions; WP-08's share).** `hooks.human` hands the town watch, for anyone
  under `ADULT`, `hooks.minor_add(H, ctx, n, add)`: a rescue at a device (`hollow_free`) never; nothing whose place - its
  `pos`, a search's last-seen place, where the one it is about is now - lies within a hive's reach (`H.reach_of` when the
  manager has it, else `hive["r"]`, else `HIVE_R`) and `MINOR_PAD` (24 m) past it (`hooks.hive_near`); sheltering,
  fleeing, keeping clear, hurrying home before the curfew and a cry go on anywhere (`ALWAYS_MINOR`: none leads into a
  hive - siting keeps towns out of every extent). Routes and activation are WP-02's (C1(b)), intents and followers
  WP-14's.

## The WIP, reviewed: kept and fixed

Kept as written (checked line by line and by the suites): the Echo, the Maw, the Memory Loom rewrites in `dev_basic`,
`dev_echo`, `dev_maw`, `dev_memory`, `captive_lines`, `captive_mind`; `hooks.snapshot` / `detail`; the whole E2 guard in
`display.py` / `display_cfg.py`; the minors filter; and the new checks in the five test files.

Fixed:
1. **Two new test sections never ran.** In `tests/test_hollow.py` `check()` returns nothing, so the WIP's
   `if not check(...): return` returned after the first check of `maw_bands` and of `minors_kept_out`: the Sorting Maw end
   to end and the minors' candidates were dead code and the earlier "ALL OK" proved nothing about them. They run now (and
   pass - the log lines are below); the Maw section puts the player back where they stood and takes a non-berth captive
   first, so the later sections (the power failure's pods, the reload) see what they expect.
2. **A "scar" glowed again.** The WIP read an old `"scar"` as the glyph after her release, glowing until three days after
   `was_taken.back` - an older save's pale scar could come back as a green glyph. Audit 3.2, integration F-13 and the plan
   say an existing scar "reads as faded": `mark_glows` now returns False for any string; a glyph (True) still glows while
   she is the hive's and at most three game days after her release. Tests changed with it (the in-world table of
   test_hollow, the unit table of test_hollow_captive_mind, one more case in test_hollow_work_devices' `test_maw`).
3. **Lines.** `maw_band` "... get it off (me)!" (the audit removed "get them off" from the Maw), `memory.plead` "my head is
   splitting" (the headache D4 took away) and `freed_shaken` "their band's gone" (wrong: freed from a device she is still
   the hive's and the band is on) rewritten.
4. **A stand that becomes the hive's kept the owner's spread** until someone touched a setting (the WIP clamped only on
   a settings version change). The held update now also looks once a real second; tested.
5. **A youth's curfew walk home** would have been refused where home lay in the 24 m margin past a hive's reach: the
   always-allowed set (`ALWAYS_MINOR`) makes the docstring's "sheltering goes on anywhere" true; tested (a curfew home in
   the margin offered, an errand to the same spot refused).
6. `dev_maw.band_record` (one door for banding a record; used by the arch and its background intake) and the docstring's
   reference to a "hive_band item" that does not exist on this branch removed.

## Commands and results

Every run through `hrun` from the worktree root (or a scratch tree's root, for the overlays and mutations); logs under
`runs/wp08/logs/`. "Final" is HEAD ac76283 for every suite but test_display_stand (the last commit, 6e198b6, changes
only `tests/test_display_stand.py`, which was run again at 6e198b6).

| command | result |
|---|---|
| `hrun wp08 light 300 tests/test_hollow_lines.py` | rc 0, 0 fails, <1 s (final, HEAD ac76283) |
| `hrun wp08 light 300 tests/test_hollow_work_devices.py --unit` | rc 0, 0 fails, <1 s (final) |
| `hrun wp08 light 300 tests/test_hollow_captive_mind.py --no-world` | rc 0, 0 fails, 2 s (final) |
| `hrun wp08 light 300 tests/test_hollow_safety.py --unit` | rc 0, 0 fails, 4 s (final) |
| `hrun wp08 heavy 1500 tests/test_hollow.py` | rc 0, 0 fails, 62 s (final, ac76283; 81 checks, the Maw and minors sections live - 12 checks; first green with them at 14a51c0, 64 s) |
| `hrun wp08 heavy 1500 tests/test_hollow_captive_mind.py` | rc 0, 0 fails, 33 s (final) |
| `hrun wp08 heavy 1500 tests/test_hollow_work_devices.py` | rc 0, 0 fails, 29 s (final) |
| `hrun wp08 heavy 1500 tests/test_hollow_body_devices.py` | rc 0, 0 fails, 46 s (final) |
| `hrun wp08 heavy 1500 tests/test_hollow_safety.py` | rc 0, 0 fails, 100 s (final) |
| `hrun wp08 browser 3600 tests/test_display_stand.py` (at 48b9cd1) | rc 1, 590 s: parts 1-3 green (Node pose maths; every server section incl. "the Hollow's stands": 19 checks ok; save and reload); 12 FAILs, all in part 4 (the browser) - see "the browser part" below |
| `hrun wp08 heavy 3000 tests/test_display_stand.py --no-browser` (final, 6e198b6) | run 1: rc 1, 213 s, 1 FAIL - "a guard who sees them goes for the captor - never for the held person" (the witnesses section, the player's own stand; it failed on 2ace123 on Dec 14 too and passed in the 48b9cd1 run and today's 2ace123 run: flaky, not WP-08's); run 2: rc 0, ALL OK, 346 checks, 233 s (the Hollow's stands: 19 checks) |
| `hrun wp08 browser 3600 tests/test_display_stand.py` on a 2ace123 tree (`tmp/wp08/base2_2ace123`, baseline, today) | rc 1, 476 s: parts 1-3 green; part 4 crashed at once ("the world ... reach the browser" FAIL, "Target crashed", the kernel killed a process for memory); on Dec 14 the same baseline had the 12 browser FAILs of my run (+1 flaky server check) |
| `test_hollow_words.py` on factory e814499 + WP-08's 15 files + the doc delta applied (scratch tree `tmp/wp08/words_ovl`, `hrun wp08 light`) | rc 0, 0 fails; notes: 3 `[pending]` allow-list entries of WP-08's now match nothing (remove them: `tests/data/words_allow.txt` lines 339, 341, 347 - captive_lines.py "child she bore", dev_basic.py "strip", docs/hollow.md "strip her") |
| greps (plan acceptance) | `grep -rn BLEED_ML sentient/` none; `grep -rni tickl sentient/hollow` none (the base game's `life/body.py:162` lists "tickle" among stimulus kinds - not the Hollow); no `("neck", "grab"` anywhere; no `kneel`/`probe`/`throat` in the echo's describe, docstring, lines, thoughts, persona, PAINS, WORDS |
| `owncheck.py --repo <worktree> --base 2ace123 --head fp/wp08 --allow runs/wp08/allow.txt` | CLEAN (15 files) |
| merge probes (a `--shared` clone in scratch) | `fp/wp08` into `factory` (e814499): automatic, no conflict; into `factory-gen` (a6b9a74): automatic, no conflict (captive_mind.py and tests/test_hollow.py auto-merged) |

The Maw and minors lines of the live test_hollow run (14a51c0, log `000136_6061_test_hollow.log`):
```
ok   the Maw: her pockets emptied, a band round her left wrist (h1/n1456) - never a mark, nothing that hurts (hand pain 0.00 -> 0.00)
ok   the snapshot: band 1 while she is the hive's, no mark ({'band': 1, 'mark': None})
ok   an older save's glyph glows while she is theirs (mark 1)
ok   released: the band is off her wrist, and no scar on her hand ({'band': None, 'mark': None})
ok   after her release a glyph glows at most three game days and a 'scar' reads as faded - never a scar shown (... ('True', 0.5, 1), ('True', 2.9, 1), ('True', 3.1, None), ('True', 30.0, None), ('scar', 0.5, None) ... ('scar', 30.0, None))
ok   an old record's 'scar' reads as faded: no mark in the snapshot (None) nor in the F6 inspector
ok   someone of 17.9: no rescue at a device, no search or errand inside the hive or its margin - a search in town, home before the curfew and shelter (['hollow_search', 'hollow_curfew', 'shelter'])
ok   a grown-up of 18: every one of them (['hollow_free', 'hollow_search', 'hollow_search', 'investigate', 'investigate', 'hollow_curfew', 'shelter'])
ok   the hive's reach and its margin: inside and the margin yes, the town no
```

### The browser part of test_display_stand

The 12 FAILs of part 4 on 48b9cd1 are the same checks that failed on 2ace123 on Dec 14 (rotation 0 rad/s, the red colour
not seen, the arm spread and ankle cuffs not reached, the cuffs' flinch and the wrist cuff, the NPC menu portrait, the
held menu, right-click opening the panel, the panel's sliders, the screenshots) - the page's software GL on this loaded
machine; the last line differs only in how the page died ("Target crashed" then, a null slider now, after the panel did
not open). Today's 2ace123 rerun crashed before the first browser check (OOM). Part 4's stage is three of the player's
own stands far from any hive, which WP-08's code leaves exactly as they were (`hive_of` is None there: no `hive` field,
no clamp); the server side of the same panel is proved in part 2 (`display_open` received for the owner's stand, every
setting taken). Not chased further, per the coordinator's note.

## Mutation checks (plan 4.2: each guard taken out in a scratch copy, its test must go red)

| mutation (scratch tree `tmp/wp08/mut/<name>`) | suite | result |
|---|---|---|
| m3: the childbirth line back, a feeler line back in `maw_search` | test_hollow_lines | red: 2 FAILs (the childbirth phrase; the Maw's word list) |
| m4: a "scar" read as the glyph after release again (the WIP's reading) | test_hollow_captive_mind --no-world | red: 1 FAIL (the fresh scar) |
| m5: the old burn back in the band phase (ache, pain 0.6, fx hollow_mark, med.mark) | test_hollow_work_devices --unit | red: 2 FAILs (no mark; nothing burns, hand pain 0.00 -> 0.60) |
| m2: `hooks.human` hands the minor the plain `add` | test_hollow | red: 1 FAIL (the 17.9-year-old offered all seven) |
| m0: none (the harness alone: `out/wp08/tools/hollow_stands_only.py`, the section by itself) | sec_hollow_stands | green: 0 FAILs (the clamp's tile version 3 -> 4) |
| m1: the E2 guard out of `_apply_cfg` (no field_only, no hive_clamp) | sec_hollow_stands | red: 7 FAILs (Motion taken: arm 1.00, leg 1.00, hip 45, tilt -20, slack 0; no word why; the presets and reset move the pose; the Wright's pose unclamped; the stand in a hive's extent and gallery) |
| m6: the once-a-second look out (clamp on a version change only) | sec_hollow_stands | red: 1 FAIL (arm 0.90, leg 0.60, hip 30, version 3 -> 3) - after 6e198b6; before it the section passed with the look taken out, which is what that commit fixed |
| m7: the stand's minors rules out (rescue, curious look) | sec_hollow_stands | red: 2 FAILs (the youth a rescuer; the youth sent for a closer look) |

(`runs/wp08/chain_mut.txt` holds a first try of m0/m1/m6/m7 that is not evidence: the harness had not yet switched
creative mode on, so the capsule's J failed before the section began; `chain_mut3.txt` and the two later logs
`002950_*` (m0) and `003003_*` (m6) are the valid runs.)

## Pictures read

None: a server package. The echo, maw and memory sheets are WP-09's (the client half, built at the same time).

## Deviations from the plan (with reasons)

1. **The glyph's fade is reckoned in closed form, not "in the drift".** Plan: "`dev_cradle.py` (the mark's fade in the
   drift)". `drift()` runs only while the hive holds her (the manager's captive loop, the body kinds); the glyph fades
   after her release, when nothing drifts her med. `dev_cradle.mark_glows(d, now)` reckons it from `was_taken.back`, and
   every reader (snapshot, F6 inspector, persona) asks it.
2. **The v1 Maw bands too** (not "a band in v2, a fading glyph in v1"): the coordinator's decision ("The v1 Maw: a
   removable band, never a burned mark; every existing mark fades within 3 game days of release") is later and binding.
   test_hollow therefore checks a band in the (v1) hive of this branch; the fading glyph is checked for an older save's
   glyph. After MG1 the same `dev_maw` code runs in v2 hives.
3. **`"scar"` is still written** - by `manager.escaped` (manager.py:911-912 at 2ace123), which is not WP-08's file
   (Appendix A: WP-02 -> WP-14 -> WP-21 -> WP-30). Every reader reads it as faded; the line should go (residue below).
4. **The envelope is a little tighter than the audit's list**: besides arm <= 0.2, leg <= 0.08, hip <= 8, tilt 0, it keeps
   hip >= 0 (no backward offset), slack >= 0.5 (the cuffs never drawn tight) and no waist band - the decision's "upright,
   arms low, legs together, no strain"; the gallery's own taste already lies inside it (arm 0.08-0.2, leg 0.02-0.08, hip
   2-8, slack 0.5-0.8, waist off).
5. **"The panel shows the clamp" is server-side**: the clamped settings sent back (the sliders return to them), the notice,
   and `hive: {why, keys, env}` in `display_open` / `display_state`. Greying the Motion and Restraint sliders needs
   `web/js/displaymenu.js`, in no package's list (a later client package can read `hive`).
6. **The Echo's seat is "a low bone seat"** everywhere (describe, persona, lines, docs delta) - the plan says "stool", the
   decision "bench"; one word, shared with WP-09.
7. **Ownership amendment used** (decisions, runs/wp08/COORDINATOR.md): `tests/test_hollow_work_devices.py` edited in its
   Memory Loom and Maw checks only - the headache / 30 ml nosebleed / fx hollow_bleed checks rewritten to assert none
   (blood and head pain unchanged, no fx), the burn checks (med.mark, l_hand pain, fx hollow_mark) rewritten to assert
   the band, no mark, no pain, no fx; a unit `test_maw` added (the Maw's checks: phases, tray, touches, band in the
   world and out of it, the fade table); the smoke's Maw walk asserts the band; the module docstring's two Maw/Memory
   sentences. No other check touched.
8. **Minors**: WP-08's share is the town watch's candidates (`hooks.minor_add`) and the Display Stand's rescue and
   curious-look rules; routes and activation (WP-02, C1(b)) and intents/followers (WP-14) are not here.
9. **E2 keys on the occupant, not the place (repair round, verifier finding 2).** Audit E2 and plan WP-08 say "for a stand
   whose occupant is `taken`, or any stand inside a hive's extent"; the coordinator's later binding decision (decisions.md,
   "Display Stand with a Hollow captive": "when the occupant is held by the Hollow ... The owner's own Display Stand
   feature is unchanged for everyone else"; this round's note: "the Display Stand clamp for Hollow captives only") rules
   the place out. So the Field-keys-only panel and the clamp apply to a stand holding one of the Hollow's captives,
   wherever it stands (gallery, extent or elsewhere); an empty stand or anyone else's, inside a hive's extent or not, is
   the owner's. Nothing a captive meets changes: she is clamped from the put on any stand, and the once-a-second look
   catches a stand whose occupant becomes the hive's. The minors rules keep the place (`hive_place`): nobody under
   eighteen is sent to a stand in a hive's halls or gallery, whoever is in it (decisions: adults only, everywhere a hive
   touches). If the coordinator wants the audit's reading instead, it is `hive_of` returning `hive_place(cell)` before
   the occupant test (and the test's owner case flipped back).

## Residue outside WP-08's files (for the coordinator; none blocks this package)

| where (2ace123 lines) | what | proposed |
|---|---|---|
| `sentient/hollow/manager.py:911-912` (`escaped`) | writes `med["mark"] = "scar"` at her release (F-13: never written) | drop the two lines; also `med.pop("band", None)` there (the band comes off with her release - WP-08 reads it as off already) |
| `manager.py:843-851` (`intake_record`, the out-of-world intake) | sets a glyph (`med.mark`, `taken.mark`) - "through the Maw (marked, scanned)" | `from .dev_maw import band_record; band_record(hive, rec, nid)` instead |
| `manager.py:522-524` (the founding's seeded captives) | `taken.mark` / `med.mark` True: every seeded captive shows a glowing glyph while held | `band_record(hive, d, nid)` (and `sm["med"]` after it) |
| `sentient/hollow/alien_actions.py:1716-1735` (`_maw`, no Maw free) | sets `med.mark`, `taken.mark` and sends `fx hollow_mark` | `band_record(hive, her.d, her.id)` (+ the index), the band's fx or none |
| `sentient/hollow/alien_lines.py:257, 274, 307` (no package lists the file) | "what did they do to your hand? That mark-", "She has a mark on her hand that glows at night.", "Mark her hand. The Maw is waiting." | "what did they do to you? Your wrist-" / "One came back. She keeps rubbing her wrist where their band was." / "Band her wrist. The Maw is waiting." |
| `sentient/hollow/devices.py:632` (comment) | "the halo's needles at her scalp" | "the halo's filaments on her hair" (WP-13/WP-20) |
| `tests/data/words_allow.txt` lines 339, 341, 347 | WP-08's three `[pending]` entries now stale | remove (the docs one together with doc delta item 8) |
| `web/js/person.js` `setMark` (WP-26), `web/js/hollow/fx.js` `hollow_mark` | draws mark 2 as a scar; no band drawn | draw `band: 1` at the left wrist; mark 2 is never sent |
| `captive_mind.py:2611/2646` (`HollowEatGel`: "kneeling over the bowl on the floor", anim `kneel`), `:2900` (`HollowGrieve`: "down on her knees") | kneeling outside the devices (pens), not the Echo - not in the audit's list | for WP-24 / the owner to judge against boundary 5 |

## Notes for the verifier

* test_hollow's new sections are live now: look for the nine lines above in its log; a mutation of the minors guard
  (m2) turns it red.
* The words suite is not on this branch (WP-01's, on factory): run it on factory + this branch's 15 files (the merge is
  clean) - `out/wp08/tools/apply_delta.py <tree> runs/wp08/doc_delta.md` applies the doc delta to such a scratch tree,
  `check_delta.py <repo> factory runs/wp08/doc_delta.md` proves every old text occurs exactly once.
* `out/wp08/tools/hollow_stands_only.py <tree>` runs the section of the Hollow's stands alone (about a minute) - handy for
  the E2 mutations.
* A v2 hive does not exist on this branch (MG1): after the merge, rerun test_hollow on the merged tip - its Maw section
  takes the first hive, whatever its generation, and `hooks._reach` reads `H.reach_of` (factory-gen has it).

## Notes for the coordinator

* Merges cleanly into factory e814499 and into factory-gen a6b9a74 (probed in a scratch clone).
* WP-09 should take its strings and fields from `runs/wp08/doc_delta.md`, last section.
* WP-09's client strings (fp/wp09 `devpanel.js` DESC) already say what the server says (filaments on her hair; pockets,
  tray, scan and band; a low bone seat and a plate at the jaw).
* WP-03's KindSpec rows (fp/wp03 `kspec/echo.py`, `maw.py`, `memory.py`) were written from the decisions before this
  package and differ from the modules in small things: the echo's describe ("over a seated woman" - the module: "over a
  woman seated upright on a low bone seat"), the Memory Loom's ("fine filaments" - the module: "fine contact filaments";
  touches head 0.1 - the module adds the forearms on the chair's rests at 0.1), the Maw's v1 describe (a painless glyph
  - the module bands in every hive, the decision's v1 band; its touches r_hand 0.2 - the module 0.15). WP-13's row sync
  (or WP-03's own repair of its finding 1) should take the module's values; the exact strings are in the doc delta's
  last section.
* `out/wp08/tools/` and `tmp/wp08/mut/*`, `tmp/wp08/words_ovl`, `tmp/wp08/base2_2ace123`, `tmp/wp08/mergeprobe` are
  scratch evidence only (the probe clone is `--shared`: it borrows the repository's objects and writes nothing into it).
* The browser part of test_display_stand cannot be judged on this machine while other agents load it (software GL, the
  kernel's OOM killer): the same 12 checks failed on 2ace123 on Dec 14, and today's 2ace123 run crashed earlier still.
  Worth one quiet run before the I-C push.

## Repair round (after the verifier's FAIL of 2026-12-18 01:50)

On fp/wp08 from 6e198b6, 01:46-02:15 UTC. Both findings were confirmed and fixed; three signed commits:

| sha | subject |
|---|---|
| 6c13e85 | WP-08: the Echo Cistern's describe and touches are tested (verifier finding 1) |
| dfb217d | WP-08: the Display Stand clamp is for the Hollow's captives only (verifier finding 2) |
| a6b5f08 | WP-08: the stand's minors rule is minors_barred; hive_of reads only a string occupant |

Files this round: `tests/test_hollow_captive_mind.py`, `sentient/sim/display.py`, `sentient/sim/display_cfg.py`,
`tests/test_display_stand.py` (all in allow.txt); the doc delta's E2 sentences (scratch, `doc_delta.md`). Each fix has
a check that is red before and green after (below). Left as the verifier asked (no change): the notes on
test_hollow_lines' BIRTH tenses (the words suite on factory catches them) and the residue in other packages' files.

### Finding 1 (the Echo's describe and touches untested) - confirmed, fixed in 6c13e85

Confirmed: on 6e198b6 no test reads `KINDS["echo"].describe` or `.touches` (the persona, PAINS and lines are checked;
the Maw and the Memory Loom have kind-level checks in test_hollow_work_devices' `test_maw` / `test_memory`, which WP-08
may not extend to the Echo). `tests/test_hollow_captive_mind.py` `sec_v1_fixes` now checks the registered full kind
(`dev_echo.Echo`): its describe names a seat, "resonator plate" and the jaw, with no kneel, knee, probe, throat or open
mouth; its touches are exactly one, `("head", "pressure", x)` with 0 < x <= 0.1.

| run | result |
|---|---|
| `hrun wp08 light 300 tests/test_hollow_captive_mind.py --no-world` on 6c13e85 | rc 0, ALL OK (log 014722_18460) |
| the same in `tmp/wp08/repair/mut_echo` (a `--shared` clone at 6c13e85, dev_basic.Echo's describe and touches put back to 2ace123's) | rc 1, 2 FAILED: the describe ("over a kneeling woman, a probe at her throat") and the touches (neck pain 0.45, neck pressure 0.4, the shins) (log 014745_18603) |

### Finding 2 (the E2 clamp reached past the Hollow's captives) - confirmed, fixed in dfb217d and a6b5f08

Confirmed: on 6e198b6 `display.hive_of` answered "gallery" for any of a hive's stands and "hive" for any stand within its
extent + 2 m before it looked at the occupant, so the player's own companion there got only the Field keys and a clamped
pose, and "The hive keeps her pose" was said for a man or an empty stand; the test asserted it ("whoever is in it").

The ruling taken: decisions.md, "Coordinator decisions on plan.md section 10 and the audit (binding)": "**Display Stand
with a Hollow captive:** when the occupant is held by the Hollow ... The owner's own Display Stand feature is unchanged
for everyone else", and this round's coordinator note "the Display Stand clamp for Hollow captives only". The
coordinator's decision on the audit is later than audit E2 / plan WP-08's "or any stand inside a hive's extent" and
binding, so the verifier's option (a) applies, taken strictly: the rule keys on the occupant.

* `hive_of(cell, tile)`: a reason only while the occupant is one of the Hollow's captives (`taken`, active or on the
  index) - where she is held: "gallery", "hive" or "taken". An empty stand, or anyone else in it, is the owner's,
  wherever it stands. (An empty gallery stand needs no claim: the clamp at the put (`_take`) and the once-a-second
  look bring a captive into the envelope from the moment she is on any stand, whatever was set before.)
* `hive_place(cell)`: the place alone ("gallery" / "hive" / None). `minors_barred(cell, tile)` = place or captive: the
  rescue and curious-look rules keep anyone under eighteen from a stand in a hive's halls or gallery whoever is in it
  (decisions: "Adults only, everywhere a hive touches"), and from a stand holding a Hollow captive anywhere.
* Docstrings (display.py, display_cfg.py, test_display_stand.py) say "every other stand - empty, or with anyone else in
  it, wherever it stands - is the owner's"; the doc delta's E2 sentences are reworded the same way (items 1, 14, 16, 17, 22; `check_delta.py` against factory
  5444a31: 26 ok, 0 bad - no Old text changed).
* `sec_hollow_stands`: the "whoever is in it" case is flipped - someone of the player's own in a stand inside a hive's
  extent and in its gallery has every setting taken and no word of the hive (`hive_of` None, `hive_place` "hive" /
  "gallery", an empty tile None); the same stand with a Hollow captive in it is the hive's study (field look taken,
  motion refused, the pose in the envelope, the notice, `display_open.hive.why` = "hive" / "gallery"). The minors
  check now has three cases: the owner's far stand with someone of the player's own (the base game's rules: the youth
  of 17.5 may help and look), a stand inside a hive's extent with no captive (the youth neither), a Hollow captive's
  stand far from any hive (the youth neither); the grown man everywhere.

| run (`hrun wp08 heavy 400 out/wp08/tools/hollow_stands_only.py <tree>`) | result |
|---|---|
| fp/wp08 at dfb217d (log 015220_20476), at a6b5f08 (015434_21423) | rc 0, 0 FAILED (24 ok) |
| before: `tmp/wp08/repair/pre_f2` = dfb217d with display.py / display_cfg.py of 6c13e85 (+ a `hive_place` shim the new test reads; the old `hive_of` untouched) | rc 1, 2 FAILED: the owner's stand in the extent / gallery claimed (`[None, 'hive', 'hive', 'gallery', 'gallery', None]`, own `[False, False]`), and its knock-on (the owner's rot refused) (015258_20827) |
| mutation `mut_minors`: the two minors call sites on `hive_of` (no place rule) | rc 1, 1 FAILED: the youth a rescuer and sent to look at a stand inside the extent (015317_20991) |
| mutation `mut_guard`: field_only / hive_clamp out of `_apply_cfg` | rc 1, 7 FAILED (015340_21174) |
| mutation `mut_taken`: `hive_of` without its "taken" answer (place only) | rc 1, 12 FAILED (015353_21269) |

### Repair round: acceptance (HEAD a6b5f08)

| run | result |
|---|---|
| `owncheck.py --base 2ace123 --head fp/wp08`, and `--base factory` at the end (02:14) | CLEAN (15 files, all in allow.txt; no .pyc); the worktree clean |
| merge into factory 5444a31 (`tmp/wp08/repair/mf`, a `--shared` clone; automatic, no conflict): `hrun wp08 light` test_hollow_registry / test_hollow_words / test_hollow_lines / test_hollow_captive_mind --no-world | rc 0 / rc 0 / rc 0 / rc 0 (logs 015625_22396, 015626_22420, 015629_22442, 015629_22464) |
| the same tree with the repaired doc delta applied (`apply_delta.py`: 30 changes in 4 docs), test_hollow_words | rc 0 (015639_22560) |
| `check_delta.py <repo> factory doc_delta.md` | 26 ok, 0 bad |
| `hrun wp08 light` test_hollow_lines / test_hollow_captive_mind --no-world / test_hollow_work_devices --unit / test_hollow_safety --unit (fp/wp08 a6b5f08) | rc 0 / rc 0 / rc 0 / rc 0 (015614_22231, 015614_22254, 015615_22276, 015615_22298) |
| `hrun wp08 heavy 1500 tests/test_hollow_captive_mind.py` | rc 0, ALL OK in 31 s (the run 228 s with the lane wait), the two new Echo checks ok (015619_22341) |
| `hrun wp08 heavy 1500 tests/test_hollow.py` | rc 0, ALL OK, 81 ok in 55 s; the Maw and minors checks ok (020006_23923) |
| `hrun wp08 heavy 3000 tests/test_display_stand.py --no-browser` | rc 1, 346 ok, 1 FAIL "no attraction source (the mechanism needs a prior attraction, and there was none)" - the base game's modesty section (part 2, the player's own stand S4 near the town, no Hollow); "the Hollow's stands" all 20 ok and save/reload ok (015609_22153). Not WP-08's: that check passed in all ten earlier runs of this suite (2ace123 Dec 14, the builder's and the verifier's), and for a stand with no Hollow captive and no hive near, `hive_of` / `minors_barred` give None exactly as `hive_of` did before; the world is wall-clock-dependent (`npcs._populate_step` spends a 6 ms real-time budget per step, `natural_water` caches by `time.monotonic`), so under this load the onlooker `adults(k=18)[0]` can be someone with a prior attraction. The rerun with the browser part (below) repeats it. |
| merge after MG1 (`tmp/wp08/repair/mg` = factory 5444a31 + factory-gen 3f92fb7 + fp/wp08 a6b5f08; both merges automatic - factory-gen touches none of this round's four files): `hrun wp08 light` test_hollow_captive_mind --no-world / test_hollow_lines / test_hollow_registry / test_hollow_words / test_hive_v1_pin | rc 0 / rc 0 / rc 0 / rc 0 / rc 0 (020329_25112, 020330_25145, 020331_25167, 020332_25198, 020336_25237) |
| `hrun wp08 heavy 3000 tests/test_display_stand.py --no-browser` again (fp/wp08 a6b5f08) | rc 0, ALL OK, 347 checks in 235 s (021006_29656): the attraction check ok - the first run's FAIL was the flake |
| `hrun wp08 browser 3600 tests/test_display_stand.py` (fp/wp08 a6b5f08) | rc 1, 351 ok, 4 FAILs (020104_24413): parts 1-3 - "the Hollow's stands" all ok; the attraction check of the run above ok this time (flaky, as said); one FAIL "a guard who sees them goes for the captor - never for the held person", the known flaky witnesses check (it failed on 2ace123 on Dec 14 at the same line, 064354_10123:289). Part 4: Chromium died at once under memory pressure (the kernel killed a process during the run) - "the world ... reach the browser", "page.evaluate: Target crashed", "the screenshots": exactly the three FAILs of today's 2ace123 baseline (001332_11676:396-403, the same crash). Part 4's stage is the player's own stands far from any hive, where `hive_of` is None before and after this round. No WP-08 regression. |
| `hrun wp08 heavy 1500` test_hollow_work_devices / test_hollow_body_devices / test_hollow_safety (fp/wp08 a6b5f08) | rc 0 / rc 0 / rc 0 (020007_23958 - its gallery section places a real Hollow captive on a hive stand through `enter_active`: held with the hive's variation, the Wright's study never the pose, all ok; 020710_27884; 020753_28425) |
| the verifier's world probe `hrun wp08 heavy 1800 runs/wp08/verify/v2_probe_world.py <fp/wp08> 991` (a real v1 hive) | rc 0, 0 FAILED (020927_29199): the real gallery stand is the hive's ("gallery") with a captive placed by the hive; the player's panel there takes no pose or motion, 52 display_states all in the envelope and all with `hive`; Release frees her; the player's own far stand with a Hollow captive put in with a wide pose is clamped from the start, and the owner's again once she got away; the Maw refuses a 17.9-year-old; the real brain offers a youth no rescue or search into the hive |
