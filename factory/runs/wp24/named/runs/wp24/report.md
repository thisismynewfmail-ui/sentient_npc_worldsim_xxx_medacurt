# WP-24 Captive mind v2: MindSpec, the ambient record, social life - builder's report

Branch `fp/wp24` (worktree `.claude/worktrees/fp-wp24`), base `factory` at `380301b`. Never pushed.
Status: built (`c2d6df8`), verified (FAIL, nine findings), repaired - see section 5, the newest state; sections 0-4 are
the builder's, as of `c2d6df8`.

## 0. Baseline (base tree 380301b, before any change)

| command | rc | notes |
|---|---|---|
| `hrun wp24 light 300 tests/test_hollow_lines.py` | 0 | `073711_31446` |
| `hrun wp24 light 300 tests/test_hollow_words.py` | 0 | `073711_31468`, 4 s |
| `hrun wp24 light 600 tests/test_hollow_captive_mind.py --no-world` | 0 | `073715_31531`, 2 s |
| `hrun wp24 heavy 1800 tests/test_hollow_captive_mind.py` | **1** | `073735_31640`: the routed 30 s check - a crowned Dynamo walker kept `walk` (her mind re-chose it) |
| base `test_hollow_captive_mind.py --no-world` seeds 1-12 (`out/wp24/seeds/voice_seeds.py` run in a `git archive 380301b` copy) | **5 of 12 fail** | `083452_21798`: seeds 1, 5, 7, 11, 12 fail "the plate draws 4 lines out of her ... never two within 2.5 s" (her mind's line 2 s before the Echo plate's forced line) - pre-existing; fixed here (section 1, one voice) |
| base `test_hollow_town_watch.py` (same copy) | 0 | `082854_19665` (for the follower flake below) |

## 1. What was built

Commits (all signed, all on `fp/wp24`):

| commit | what |
|---|---|
| `680656b` | captive_lines: the factory's ambient words, whispered rumours and plans; the klines loader |
| `5f14b6c` | Captive mind v2: MindSpec tables, the ambient record, social life |
| `5760107` | WP-24 tests: test_hollow_minds2.py (M1-M8, R2, D4, D8, a world section); the 30 s mode check; device keys from the dump (with two small code fixes found by the tests: ambient's look-back capped, on_return's memory once) |
| `eebfa6f` | test_hollow_minds2: the world section calls the v2 beat's step 8 until WP-30 wires it; a hive without its economy is heard from its single deck |
| `2baa9bd` | test_hollow_minds2: hold the social and ambient checks to the design's numbers, and prove the kind's scores hook |
| `3ad6490` | Step 8 within its budget near: the ambient scan every 5 s, the social pass gathered; ties and knowing kept to six places |
| `c2d6df8` | test_hollow_minds2: a spectacle kind standing idle leaves the record's sights at the next scan |

Files (exactly the plan's eight; `git diff --stat 380301b..HEAD`: 3770 insertions, 71 deletions). `factory` is still at
`380301b`, so the branch merges onto it without conflict (`git merge-tree --write-tree factory fp/wp24`: clean):

* **`sentient/hollow/captive_mind.py`** (economy_minds.md 7.1-7.4, 7.7; integration G-11; audit D4, D8):
  * MindSpec tables built at import from every KindSpec row with a `mind` field (`load_minds(kinds=None)`,
    `unload_mind(k)`): `KIND_MODES`, per-kind SPEC overlays `KSPEC[(kind, mode)]` (each shown as one of the 32 documented
    `hold.m`; no new `hold.m`), `KCLASS` (resisting / urgent / quiet), `KEVENTS` (before the shared `EVENTS`), `_WILL` and
    `WILL_OF`, `SCORERS`, `BODY_TEXT`, `PAIN_KEY`, `PERSONA_KEY`, `WALKS`, `MINDS`; the ten v1 kinds keep their v1
    branches (their rows say `branch: "v1"` and are checked to agree). `load_klines()` merges each
    `klines/<key>.py`'s `PERSONA` (into `P_DEVICE`), `WORDS`, `PAINS` after validating it.
  * Kind hooks for the wave packages: `scores(c, d, cm, now) -> {mode: score}` (finite numbers only; the rest from the
    drives by hold.m), `feel(H, n, ah, rt, cm, c, now, dt)`, `body_text(n, now)`; ambient `amb(H, hive, dev, rec, now)`.
  * Context v2: `tone` (default 0.8), `hb`, `plt`, `titre`, fever, `med.calls`, the ambient record (`c["amb"]`), the
    social context (ties, what she knows, kin here, neighbours' share standing, door/help, contagion boosts); drives v2
    per 7.3 (`weak += hb + 0.5 plt + 0.6 fever`, `tired += 0.3 hb + 0.2 (1 - tone)`, `resist += 0.2 nres + 0.15 door`,
    `despair -= 0.25` with help or kin here, `numb += 0.5 calls`); one will formula for every kind (v1's), read by devices
    through `kindspec.will(ah, flag, bg)`.
  * The player's phrases and taps (G-11): `ah["phrase_ev"]` / `ah["tap_ev"]` heard on her next tick as event words;
    `PHRASE_FX`, `TAP_FX`, habituation 0.5^n within `HEARD_H` = 4 game hours, the quell softening, the kind's own
    phrase/tap row, help phrases born as a help rumour, a tap passed on as a strike's sign 3 times in 10.
  * The ambient word once a real second (via `ambient.word`), `SOC.held_tick` (whispers), `SOC.loose_tick`, plan
    escapes (`HollowEscape` mode `plan`, Follow the leader), comfort feeding ties, `on_enter` seeding ties,
    `on_release` opening a plan's window, `on_return` -> `ambient.on_return`.
  * D8: `_scar_note` counts only kinds whose row is `distressing`; D4: the Memory Loom's gaps reach her persona only
    through `dev_memory.gaps_now` (never `memgap` raw).
  * One voice (pre-existing red, 5 of 12 seeds on the base): `_voice_hold` keeps her own words back across the Echo
    plate's whole due window (from its earliest to its latest forced line), `may_speak(H, n, now)` for a device to ask.
  * Routed from WP-02 (finding G): in `_candidates`, while her `HollowEscape` for the gate is under way it is offered at no
    less than Brain._captive's away-escape score (`0.95 + 0.8 b + 0.4 frantic`) + `ESC_HOLD` 0.45, so a forced interrupt
    never swaps the plain away-search in for her run.
* **`sentient/hollow/captive_lines.py`**: `amb.*` (8 keys), `soc.*` (6), `plan.form`, `plan.go` lines (4+ pairs, <= 110
  characters each); thoughts `amb.*`, `soc.*`, `plan.*`, `phrase.*`, `tap.*`; `load_klines(package=None, kinds=None)`
  (own-kind keys only - `<key>.`, `<line_kind>.`, `sight.<key>` - pairs <= 110 characters; `ValueError` naming the module).
* **`sentient/hollow/klines/__init__.py`** (new): the package for per-kind text modules, `KINDS = ()`.
* **`sentient/hollow/ambient.py`** (7.5): `update(H, hive, now)` - only when `background.ambient_on(H, hive)` (routed
  item 3) and only for v2 hives: per deck `eco["amb"][d-1]` band / `dark_t` / `light_t` / alarm / `shift_t` / `sights` /
  `disquiet`, keeping foreign keys (the Cantor's `stop_t`) - the devices scanned for the sights and the disquiet every
  `SCAN_S` = 5 clock s and at once when the hive's devices change, the band / alarm / shift / kinds' `amb` hooks every
  beat; `event()`; `record()` (a v1 hive from its single deck);
  `word()` (precedence heart_stop > dark > light > strike > scream > bells > haze > shift > sight; one per `WORD_GAP`
  20 real s; in the world only); `on_return()` (a stopped heart while away, a memory once, not in stasis).
* **`sentient/hollow/social.py`** (7.6; WP-05's stub replaced): ties (cap 12; seeded kin 0.8 / town 0.3; growth
  `w += (1 - w)(1 - exp(-0.02 h))`; fade 0.01 a game day, closed form via `tt`), rumours (cap 32; door, route, help, kin,
  strike, count) and knowing (cap 8, fade 0.05 a day via `kt`), world whispers (`p = 0.05 x openness x (0.5 + tie) x
  (1 - 0.8 quell)` a real second; the line into `Devices.say` at her device), background passes (`q = 1 - exp(-0.6 x
  tie x h)` over device-group adjacencies and pens; `bg` gated by `background.social_mode` - routed item 3), contagion
  (+0.4 x tie for 60 s), plans (cap 8, four women; form at tie 0.5 + both know at 0.6; ripen; window; offered; dissolve),
  v1 hives stepped by their minds every 20 s; a near hive's one-second beats gathered into one pass every `STEP_S` = 5
  clock s (closed form); ties and knowing kept to six places (four lost a near pass's fade). Never writes notes, orders,
  moves or device records (F2).
* **`tests/test_hollow_minds2.py`** (new, ~3 s unit + ~25 s world): a synthetic MindSpec kind "strand" (Kind class with
  scores / feel / body_text hooks, a ring of four seats, its klines module written to a temporary package outside the
  repo) and the v1 kinds on stand-ins; M1-M8, R2, D4, D8, a world section (W).
* **`tests/test_hollow_captive_mind.py`**: the routed 30 s check, fixed without weakening (below); docstring.
* **`tests/test_hollow_lines.py`**: the device keys built from `KS.dump()` (and checked to cover the old v1 table), the
  ambient / social / plan / phrase / tap keys.

## 2. Acceptance

All through `hrun` from the worktree root; logs under `runs/wp24/logs/`.

### The plan's acceptance suites (final HEAD `c2d6df8`)

| command | rc | log / numbers |
|---|---|---|
| `hrun wp24 light 900 tests/test_hollow_minds2.py --no-world` | 0 | `084730_31145`, 4 s |
| `hrun wp24 heavy 1800 tests/test_hollow_minds2.py` | 0 | `084730_31131`, 37 s, ALL OK (details below; earlier `083408_21454` at `2baa9bd`) |
| `hrun wp24 light 900 tests/test_hollow_captive_mind.py --no-world` | 0 | `084734_31173`, 2 s; seeds 1-21 (`out/wp24/seeds/voice_seeds.py 21`): all pass, the one-voice check included (`090425_8559`) |
| `hrun wp24 heavy 1800 tests/test_hollow_captive_mind.py` | 0 | `084807_32132`, 25 s: "every held captive's mind chooses within 30 s (16 awake)", "every held captive changes modes - in 30 s, or within 90 s more ... (16 awake; 1 past 30 s)" - a cocoon's woman kept `endure` by her own choosing and changed 1 s later; 0.0106 ms per held person per tick. Also `081123_10923`, `083433_21721` |
| `hrun wp24 light 900 tests/test_hollow_lines.py` | 0 | `084736_31227` (the dump table: 83 keys over 10 kinds, covering the v1 table) |
| `hrun wp24 light 900 tests/test_hollow_words.py` | 0 | `084736_31250` |

test_hollow_minds2.py, what each item showed (`084730_31131`, seed 777):

* **M1** every mode of the MindSpec kind reached (all 7); its hold.m always documented; the v1 kinds still reach their
  modes with the v2 context and drives (8 sampled).
* **M2** the kind's own events force their modes/feelings/lines/a memory once; a v1 event still forces its v1 mode; a
  phrase heard on the next tick (hope 0.766 -> 0.916); the kind's phrase row; "help is coming" a help rumour (0.8);
  habituation (hope gains 0.084, 0.047, 0.046); hold on eases fear; remember your name lends will (0.05, at most 0.15)
  and fades; a tap passes on as a strike's sign 9 of 40.
* **M3** falter 1.0 vs 0.0 over a game hour: the grade x 0.650 (documented x 0.65); out of the world the row's
  background constant (0.15); the flag written while faltering and eased off after; the v1 devices read theirs (the
  Memory Loom slower when shielded, the Echo when silenced).
* **M4** every hold.m documented (10 kinds); the ten v1 rows agree with their v1 branches; no factory kind live yet; a
  MindSpec kind's tables built from its row; its Kind's scores hook scores its modes (falter 0.360 = 0.7 resist + 0.3 will
  + 0.2 courage - 0.25) and a junk score is not taken; the klines loader merges and refuses (naming the module).
* **M5** far: no record; near: dark_t / light_t written; foreign keys kept; precedence (heart_stop before dark); one word
  per 20 real s (gaps 20.0); the brave watch / the timid panic; nothing out of the world; on_return a memory once, not in
  stasis; sights, and an idle ring out of them at the next scan; a first sight once a hold; a v1 hive's dark and light.
* **M6** tie growth closed form (0.1813 in one step vs 0.1812 in ten; formula 0.1813); fade 0.5 -> 0.4900 in a day-step,
  0.4900 in 24 hour-steps, 0.4899 near over a game day of one-second beats; seeding 0.8 / 0.3; background q: 0.233 of
  300 pairs vs q 0.264 (within 20 %); world rate: 144 passes in 2,000 s vs 130 expected (within 20 %); the whisper log bounded (G-9); nothing out of a whispering mode;
  the caps exactly 32 rumours / 8 known / 12 ties / 8 plans of 12 pairs; a plan forms, ripens to 1.00, waits, opens
  when a member is let out, is offered over her own run (1.85 vs 1.25), dissolves when a member is moved; contagion
  +0.32 (0.4 x tie 0.8), gone a minute later, and beside a stand she stands more often (695 vs 446 of 1200 s); F2:
  30 game hours of rumours, strikes and plans and the notes, orders, moves and device records unchanged.
* **R2** while she runs, hers 2.52 vs the away-escape's 2.07 (+0.45); 0 of 5000 forced decisions swap it in; without
  the hold 4365 of 5000 would (the check has teeth); not yet running, scored as ever (1.63).
* **D4 / D8** a gap told only while it lasts; the lasting harm 0.435 for the frame and three of the hive's own furniture
  = the frame alone, < three procedures 0.555; it fades by half every five game days.
* **M8** 0.0057 ms a held captive a world tick (<= 0.05; 15 held, 600 ticks).
* **W** a world with 2 hives, 16 held: each has her social record; bounded; the minds hear the hive's single-deck record
  (band full); the minds run (10 modes seen); no new errors. (The v2 beat is not wired into the manager yet - WP-30 - so
  the section calls its step 8 each second itself.)
* **M7** 3538 things said/thought/remembered/told in the runs: nothing sexual, no strip, no childbirth (v1 FORBIDDEN +
  STRIP + BIRTH); 407 new strings: no sexual/reproductive, girls, strip, childbirth or wet word; every new line key four
  pairs or more of at most 110 characters (29 keys); every new thought key three or more (25 keys).

### The routed items

1. **test_hollow_captive_mind's 30 s mode check (v2 hives)** - fixed without weakening: every held captive's mind must
   *choose* within 30 s (a new mode, or her mode chosen again when its time is up: `(cm, re)` changes), and every one must
   *change* modes - in the 30 s, or within at most 90 s more only for one whose mode her mind kept choosing (a crowned
   Dynamo walker). Base `073735_31640` rc 1; now rc 0 (`081123_10923`, `083433_21721`, final `084807_32132`).
2. **Brain._captive's away-escape replacing HollowEscape** - fixed in `captive_mind._candidates` (ESC_HOLD), proved by
   R2 (0 of 5000 swaps; 4365 of 5000 without the fix).
3. **Gating** - `ambient.update` returns at once unless `background.ambient_on(H, hive)` (M5 "far away the record is not
   kept"); `social.bg` runs by `background.social_mode(H, hive)` ("full" near, "bg" far, nothing remote; M6's world and
   background checks run near and far).

### Mutations (`out/wp24/mut/run_mut.py`: each on a `git archive HEAD` copy; the suite must fail)

23 of 23 caught. History: the first run (`081740_15392`, 18 mutations) missed six - the M5/M6 expectations read the
modules' own constants and no check exercised the scores hook; the tests were held to the design's numbers and a
scores-hook check added (`2baa9bd`; `083243_20712`: those six and three cap mutations caught). After `3ad6490` all
23 were run (`084508_28354`): 22 caught, #22 missed - nothing checked that the ambient scan repeats -, so `c2d6df8`
added the idle-ring check (`084711_30939`: #22, #21, #3 caught).

| # | mutation | result |
|---|---|---|
| 0 | D8 distressing filter off | caught (lasting harm 0.615) |
| 1 | R2 escape hold off | caught (1.63 vs 2.07) |
| 2 | contagion off | caught |
| 3 | ambient record kept far too | caught |
| 4 | ambient words unspaced (WORD_GAP 0) | caught (gaps [1.0]) |
| 5 | plan window always open | caught |
| 6 | phrase habituation off | caught |
| 7 | D4 raw gaps | caught |
| 8 | social writes a note (F2) | caught |
| 9 | one-voice hold off | caught (test_hollow_captive_mind) |
| 10 | will formula off | caught |
| 11 | tie growth off | caught |
| 12 | background whisper off (Q_BG 0) | caught |
| 13 | world whisper rate doubled | caught (276 vs 130) |
| 14 | knowing cap 80 | caught |
| 15 | MindSpec scores hook ignored | caught |
| 16 | first sight repeats | caught |
| 17 | help rumour not born of the phrase | caught |
| 18 | plan cap 80 | caught |
| 19 | rumour cap 320 | caught |
| 20 | ties cap 120 | caught |
| 21 | fades rounded to four places (the old rounding) | caught (near day 0.5 -> 0.5000) |
| 22 | ambient sights never rescanned | caught (after `c2d6df8`) |

### Regression sweep (the suites that load the captive mind, the beat or the minds' callers)

| command | rc | log / notes |
|---|---|---|
| `hrun wp24 light 900 tests/test_hollow_registry.py` | 0 | `084743_31455` (final HEAD) |
| `hrun wp24 light 900 tests/test_hollow_economy.py` | 0 | `084741_31403` (final HEAD; beat2 runs step 8) |
| `hrun wp24 light 900 tests/test_hollow_background.py` | 0 idle; 1 under load, as the base | see "B6 timings" below |
| `hrun wp24 light tests/test_hollow_panel.py --unit` | 0 | `081427_13513` |
| `hrun wp24 light tests/test_hollow_cantor2.py --pure` | 0 | `081429_13540` |
| `hrun wp24 light tests/test_hollow_safety.py --unit` | 0 | `081431_13571` |
| `hrun wp24 light tests/test_hollow_work_devices.py --unit` | 0 | `081436_13631` |
| `hrun wp24 light tests/test_hollow_logistics.py` | 0 | `081436_13654` |
| `hrun wp24 light tests/test_hollow_panel_math.py` | 0 | `081437_13677` |
| `hrun wp24 light tests/test_hive_v1_pin.py` | 0 | `081439_13711` |
| `hrun wp24 light 900 tests/test_hollow_people.py --no-browser` | 0 | `084745_31618` (final HEAD; the panel's words for every mode = captive_mind.WORDS; 120 checks) |
| `hrun wp24 heavy tests/test_hollow.py` | 0 | `081418_13463`, ALL OK 153 s. A rerun on the final HEAD (`085138_1929`, header only) waited 11 min for a heavy lane behind other packages' heavy suites and was stopped: since `081418` the code it runs changed only in social's rounding of ties and knowing (values no world suite reads) and in step 8, which the manager does not call yet |
| `hrun wp24 heavy tests/test_hollow_holds.py` | 0 | `081711_15088`, 59 s |
| `hrun wp24 heavy tests/test_hollow_creative.py` | 0 | `081810_15522`, 52 s |
| `hrun wp24 heavy tests/test_hollow_safety.py` | 0 | `081902_15903`, 80 s |
| `hrun wp24 heavy tests/test_hollow_body_devices.py` | 0 | `082115_16313`, 29 s |
| `hrun wp24 heavy tests/test_hollow_work_devices.py` | 0 | `082144_16552`, 25 s |
| `hrun wp24 heavy tests/test_hollow_town_watch.py` | 1, then 0 | `082022_16164`: 1 FAIL "the player out of the hive's reach again: ... she follows (42.3 m)" - the known pre-existing follower flake (WP-14 postverdict finding D: 1 in 12 trunk runs, the last 600 ticks not held calm); base `082854_19665` rc 0; rerun on this branch `083243_20721` rc 0 (6.2 m) |
| `hrun wp24 heavy tests/test_hollow_aliens.py 777` | 1 | `083538_22121`, 160 s: 3 fails, all the Keeper's cradle order ("she is in the cradle at the end", "the order is done with", "off the tether once put in") - the known WP-23 residual (section 2), the same three WP-13 recorded at its head and base; nothing else red |

Code timeline: the captive mind has not changed since `5760107` (08:11); `3ad6490` (08:45) changed only `ambient.update`
(beat2's step 8, not wired into the manager yet: no world suite calls it) and social's step 8 gathering and the
precision of ties and knowing (read only by test_hollow_minds2). The light rows marked final HEAD and both acceptance
world suites ran on `c2d6df8`.

### B6 timings (test_hollow_background; the beat budget of economy_minds.md 9.6)

The near beat budget names "ambient 0.2, social 0.3" ms of its 3 ms. Measured in the B6 large stand-in hive (267
devices, 110 held; probe `out/wp24/probe/b6_share.py`): before `3ad6490` ambient.update 0.139 ms and social.bg 0.258 ms
a near beat (`083914_24691`; base 0.001 / 0.001, `083917_24722`) - inside the budget, but under machine load the suite's
three-hive near check (<= 3 ms mean) went over (`083614_22621`, while my aliens run was going). After it: ambient
0.037 ms, social 0.061 ms a near beat (`084158_26008`). Idle back-to-back (`084233_26213` base / `084252_26522` branch,
both rc 0): near 2.42 / 2.45 ms, far 4.72 / 4.70 ms, three hives near 2.48 / 2.62 ms. Under load average 4-4.7 on 4
cores (other packages' heavy suites), base and branch both fail timing checks alternately (`084940_962` base rc 1,
`085001_1124` branch rc 1, `085024_1335` base rc 1, `085045_1556` branch rc 1; also `084902_32765`): those checks
measure the machine, not the change. On the final HEAD the suite ran once, under load: `084902_32765` rc 1 (three-hive
near 3.34 ms, the suite 22.3 s); the idle green runs `084206_26070` and `084252_26522` are of the same step 8 code
before the six-place rounding, which changes no cost.

### Ownership, signatures, tree

* `owncheck.py --base 380301b --head fp/wp24 --allow runs/wp24/allow.txt`: CLEAN (8 files).
* All seven commits carry `gpgsig`.
* `git status --short`: empty (no `.pyc` staged or modified).

## 3. Deviations

1. **`sm["soc"]` carries `tt` and `kt`** (the game time each tie / each knowing was last brought up to date) beside
   `ties` and `know`, so fades are closed form at any beat length; `ties` stays `{nid: float}` as WP-22's Cantor reads it.
2. **v1 hives' social life** is stepped by their minds in the world every 20 clock s (`social.maybe_step`), as there is
   no v2 beat for them; the Memory Loom row-adjacency for v1 comes from a fallback table `social.V1_SOCIAL` (the rows
   themselves are WP-03's).
3. **The v2 beat is not wired into the manager** (WP-30) and real-world v2 hives have no `eco` yet (init_eco at founding
   is WP-30's): the minds2 world section calls `ambient.update` / `social.bg` itself and accepts the single-deck record.
4. **No sanction for failed plans** (the design's "held in berths after two dissolved plans" is left out on purpose:
   F2 - social life never brings a harsher answer on anyone).
5. **The crowned scream breakthrough** is left as `cm["scream_heard"]` for holds.py to read (WP-23's file).
6. **One voice** is enforced on the mind's side (`_voice_hold`), with `captive_mind.may_speak` offered for dev_echo.py
   (WP-21) to ask before the plate's line; dev_echo.py itself is untouched.
7. **The dark word's forced mode** applies only to kinds that have panic/watch modes; others take its feelings only.
8. **Phrase habituation** uses a 4 game-hour window (`HEARD_H`): one game hour (50 real s) is shorter than her
   70 s line spacing and the repetition could never be heard.
9. **The tone default** (0.8) adds 0.04 to every captive's tiredness (the design's formula); M1 shows every mode still
   reached.
10. **Ambient look-back** is capped at 5 real s (+1) per pull, so an old event is never re-freshened into a word long
    after it happened.
11. **Step 8's cadence near**: the design says "each near beat"; `ambient.update` keeps the band, alarm, shift and the
    kinds' hooks per beat but scans the devices (sights, ward disquiet) every 5 clock s (`SCAN_S`, and at once when the
    devices change), and `social.bg` gathers a near hive's one-second beats into a pass every 5 clock s (`STEP_S`) - all
    closed form, so the outcome is the same within those seconds - to keep step 8 well inside the near beat's budget
    (ambient 0.2 / social 0.3 ms: measured 0.037 / 0.061 ms). A door rumour's truth, a plan's window by the power band
    and a plan's dissolving are seen up to 5 clock s later (a plan's window on a member's release is opened at once by
    `on_release`).
12. **Six decimal places** for ties and knowing (the design gives no precision): four places rounded away a near pass's
    fade (0.00004) - apart ties never faded near - and up to a fifth of a second's growth in the world.

## 4. Notes for the verifier and the coordinator

* Kind hook conventions for the wave packages (all optional, named in the MindSpec row): `mind.scores` ->
  `kind.<name>(c, d, cm, now) -> {mode: score}`; `mind.feel` -> `(H, n, ah, rt, cm, c, now, dt)`; `mind.body_text` ->
  `(n, now)`; `amb.adds` -> `kind.amb(H, hive, dev, rec, now)`. Text modules go in `sentient/hollow/klines/<key>.py` and
  are named in `klines/__init__.py`'s `KINDS`; a bad module refuses import with a ValueError naming it.
* The per-tick cost doubled in the world run of test_hollow_captive_mind (0.0068 -> 0.0092-0.0137 ms per held person per
  tick; limit 0.25) and M8 measures 0.0057-0.0080 ms (limit 0.05).
* WP-22's Cantor writes `eco["amb"][d]["stop_t"]` and reads `["disquiet"]`; both kept/written by `ambient.update`
  (`disquiet` refreshed every 5 clock s; the Cantor decides every 30 s).
* test_hollow_background's timing checks (B6, the 20 s suite limit) fail under machine load for the base as for this
  branch (section 2, B6 timings); judge them on an idle machine.
* Known reds not mine (unchanged by this package): test_hollow_aliens 777 sections 2, 5 and 4242 section 8 (WP-23),
  test_hollow_plan_msg sec_place (intermittent), test_display_stand guard/wall checks, test_hollow_capsule_place.py,
  and the town-watch follower flake above.
* doc text: `runs/wp24/doc_delta.md` (docs/hollow.md's captive's mind section and Files list; docs/testing.md rows,
  incl. the new minds2 row for the light and heavy lists).

## 5. Repair round (after the verifier's FAIL, `verdict.md`)

Repair on the same branch from `c2d6df8`. Every finding was first reproduced with the verifier's own probe
(`runs/wp24/verify/p0*.py`, rerun through `hrun wp24 light` on `c2d6df8`: logs `122710_15893` .. `122713_16024` - the
same numbers as the verdict), then fixed at the root with a check that fails on the old code and passes on the new.
Section runner for the before/after proofs: `out/wp24/repair/run_sec.py <seed> <section>` (imports the suite, runs
the named sections).

| # | finding | confirmed | fix | proof (old code -> new code) | commit |
|---|---|---|---|---|---|
| 1 | R2's hold undone with one of the Hollow within 6 m | yes (p01: 652/463/262 of 5000 swaps) | the closeness lowers her run's own score before the ESC_HOLD floor while she runs; a run not yet begun takes the 0.5 as ever | R2 alien cases at 8/5/3 m x three b/frantic: `123737_19219` FAIL (652/463/262 swaps) -> `123731_19174` ok (0 of 5000); not-running penalty kept (1.64 -> 1.14) | `a14e368` |
| 2 | watched pens hardly whisper | yes (p08: 0 of 20 in the world, 20 of 20 out) | `_step` skips only device pairs both held in the world; a pen's pairs go through the pen's own pass watched or not; `loose_tick` no longer grows a tie with her own pen-mates (the pass grows it: never twice); `candidates` hands it her pen | M6 `sec_pens` (150 pairs each way, the real candidates path): `124007_20210` FAIL (watched 0.00 vs 0.49) -> `123956_20128` ok (0.49 / 0.49, q 0.52; tie 0.6157 both, closed form 0.6157); mutation "no pen-mate skip" caught (`124016_20265`: tie 0.6306) | `b14360a` |
| 3 | an event's forced mode outside the kind's modes never forced | yes (p05: phrase -> watch leaves her in `turn`, force None) | `EV_MODES[kind]` built by `load_minds`; `_forceable()` used by `_force` and `_pick_mode`; a mode named as a documented hold.m without a shared SPEC row (sag, engaged, defiant) is shown as itself with that hold.m's signs (was endure); such a mode says no routine line of its own | M2 (voice -> listen, ache -> sag on the synthetic kind): `124221_21361` FAIL (not forced: falter/endure) -> `124208_21232` ok (shown listen/listen, sag/sag; quiet; her own modes after); mutation "no line skip" caught (`124221_21416`) | `676a53b` |
| 4 | a failure or shift that happened far is told as fresh on return | yes (p06: dark_t stamped 48 gh late, "dark" told) | each deck record keeps `kept_t`; a band change takes the economy's own `fail_t` / `lit_t` when it dated it, else is stamped now only if the record was kept within `STALE_RS` (10) real s; an unheard shift is not stamped; the v1 record the same | M5 `sec_ambient_stale`: `124416_22685` FAIL (dark told at 7400 for a 5000 failure; shift stamped; v1 dark told) -> `124410_22611` ok; p06 now tells nothing (`124427_22823`) | `0903d76` |
| 5 | loose and penned captives never hear the ambient record | yes (grep: `_candidates` never read it) | `ambient.word`'s body shared as `_due`/`_look`; new `ambient.loose_word` (heart_stop, dark, light, strike, scream, bells; her deck from her position, her hall from the plan's rooms; one per WORD_GAP); `captive_mind._loose_ambient` applies fear/unease (hope instead for a known strike), hope, a thought - no mode, no line | M5 `sec_loose_ambient` (loose and penned, through candidates): `124644_24261` FAIL (no change) -> `124635_24208` ok (hope +0.047, fear +0.123, nothing said; none without the dark) | `1a2c50b` |
| 6 | a plan's window opens for any loose member by day | yes (p03: `release` by day, no release event) | `on_release` stamps `soc["out_t"]`; by day a loose member opens a ripe plan's window only within `PLAN_OPEN_S` of her release (night with a member loose: any time); `_window`'s `now` defaults to the clock | M6 `sec_plan_window`: `124836_24932` FAIL (long-loose by day -> release) -> `124848_25033` ok (shut / release / night); p03 now `None` (`124848_25005`) | `ee2b47e` |
| 7 | `_heard` uses a "%s.<word>" line key verbatim | yes (p02: "Gods help me." for "%s.phrase") | `_heard` formats it as `_event` does (`key % LINE_KIND`, then the frame's) | M2: `124936_25801` FAIL ("Gods help me.") -> `124936_25773` ok (a strand.phrase line) | `14ec470` |
| 8 | test gaps: remote social tier untested; R2 without an alien | yes (the verifier's mutation a passed the suite) | M6 `sec_remote`: a remote hive's soc and social records unchanged over eight game hours that form a plan far away; R2 alien cases with finding 1 | `125024_26497` ok; the verifier's mutation a (no `"off"` return in `social.bg`) now caught (`125024_26525`) | `a0ae525` |
| 9 | wording: "Mothers and daughters, both held" (and "Someone's mother") | yes (decisions.md: adults only, nothing of offspring) | "Sisters and cousins, both held"; "someone's sister" | M7 generation scan over the package's new strings: `125137_27215` FAIL (the old lines) -> `125127_27160` ok; test_hollow_lines / test_hollow_words rc 0 | `a9f7230` |

### 5.2 The rest of the repair (Dec 23-24, resumed twice)

Review of the first fixes found that four of them stopped half-way; completed on the same branch:

| finding | what was still missing | commit |
|---|---|---|
| 1 | keeping with the one who went first (`HollowStayWith`) holds against the away-escape the same way (`_hold_over`) | `fc45794` |
| 2 | a pen's whispers are aloud, heard (a thought, help's hope once), never told to a woman asleep; hours slept beside each other are made up for (`hive["social"]["slept"]`) | `abcfabf`, `f8b7fbb` |
| 3 | a kind's text module may name words for a mode only its events force | `50199c4` |
| 6 | a plan's whole life: every cause of a window and its rank, who leads, a failed start leaves no leader (the verifier's design note), the way found shut, caught again, moved, all out | `6718c19` |
| 9 | the scan covers every captive line and memory, not only this package's strings | `f4f1b46` |

Found on the way, in the same behaviour, fixed at the root:

* The others of a plan were brought along by the game's own `Follow`, which sets a body down beside the one it follows. They
  now go on their own feet, along the way they saw her go, and force a door shut between them (`fc45794`, `bd35bba`).
* A door was read by one block of it: one leaf open, unlocked or fallen is a way out; a door the sap no longer holds gives to
  her weight; a pen whose door is gone or open is no pen, and clear of it she is loose on record (`2e4f9fe`, `cc837af`).
* On a factory's stairs she planned her way anew every step and stood still (`81d5b2d`).
* The memory of the open cage pushed out a memory of her own life when her memory was full (`a7c0b1d`; red without the fix).

Dec 24, after merging factory-next `3076f61` (merge `5e9d236`, signed, no conflict):

* `test_hollow_minds2 --no-world` went red on the merged head ("every door shut again before the second is through": knows
  [1, 2]). Two causes. The newest main walks a little quicker up a landing, so the second slipped through beside the first and
  the check no longer set up its own situation: it now shuts each door once behind the first, whatever their speed. And a real
  gap it had hidden: when a door gave under both women's weight only the first through learned that it gives. Both know now
  (`AtDoor` / `_left_door`); checked in "as their own minds have it", red without the fix, green with it (`0e08161`).
* Seed 1's "a tap passes on about 30%" failed by chance alone (7 of 40, band 8-20): counted over 200 taps now, seeds 1-20
  inside the band (`f93bd56`). The game's own chance is unchanged.

