# WP-24 verdict - Captive mind v2: MindSpec, the ambient record, social life

Verifier: adversarial, fresh detached worktree `.claude/worktrees/v-wp24` at `fp/wp24` = `c2d6df8` (base `factory` =
`380301b`). Runs through `hrun wp24-v ...`; logs under `runs/wp24-v/logs/`; probes and their logs under
`runs/wp24/verify/` (index: `runs/wp24/verify/README.md`).

**Verdict: FAIL** - three bugs (the routed R2 fix has a hole near an alien; watched pens whisper only through a comfort; an
event's forced mode outside the kind's modes is dropped), five minor items, one wording item against the content boundaries.
The package is otherwise solid: every acceptance suite and every regression suite I ran is green, the one-voice
pre-existing red is really fixed, the 30 s check is fixed without losing its proof, F2/D4/D8 hold, and the strings
are clean apart from finding 9.

## 1. Mechanical gates

* 7 commits `680656b..c2d6df8`, each carries `gpgsig` (1 each) and ends with the two attribution lines.
* `owncheck.py --base factory --head HEAD --allow runs/wp24/allow.txt`: CLEAN (8 files, exactly the plan's list).
* `git merge-tree --write-tree factory HEAD`: clean (factory is still the base).
* Worktree clean, no `.pyc`.

## 2. Acceptance, rerun by me (final HEAD `c2d6df8`)

| command | rc | notes |
|---|---|---|
| `hrun wp24-v light 900 tests/test_hollow_minds2.py --no-world` | 0 | `104418_23654`; also seeds 1-12 by hand: all rc 0 |
| `hrun wp24-v heavy 1800 tests/test_hollow_minds2.py` (777) | 0 | `104433_23818`, ALL OK 24 s: M8 0.0065 ms, world 2 hives / 16 held, 3546 texts + 407 new strings clean |
| `hrun wp24-v heavy 1800 tests/test_hollow_minds2.py 4242` | 0 | `111631_11559`, ALL OK 28 s: M8 0.0059 ms, world 3 hives, no new errors |
| `hrun wp24-v light 900 tests/test_hollow_captive_mind.py --no-world` | 0 | `104422_23706`; seeds 1,5,7,11-25 by hand all rc 0; the base (`git archive factory`) fails seeds 1 and 5 on the one-voice check - the fix is real |
| `hrun wp24-v heavy 1800 tests/test_hollow_captive_mind.py` | 0 | `104534_25174`: every mind chooses in 30 s, every captive changes modes (0 past 30 s), 0.0095 ms per held person per tick |
| `hrun wp24-v heavy 1800 tests/test_hollow_captive_mind.py 4242` | 0 | `112242_13770`: 18 awake, 0 past 30 s, 0.0099 ms per held person per tick |
| `hrun wp24-v light 900 tests/test_hollow_lines.py` | 0 | `104424_23739` |
| `hrun wp24-v light 900 tests/test_hollow_words.py` | 0 | `104424_23761` |

## 3. Regression sweep (final HEAD)

Light, all rc 0: `test_hollow_registry`, `test_hollow_economy`, `test_hive_v1_pin`, `test_hollow_people --no-browser`,
`test_hollow_panel --unit`, `test_hollow_cantor2 --pure`, `test_hollow_safety --unit`, `test_hollow_work_devices --unit`,
`test_hollow_logistics`, `test_hollow_background` (B6 near 2.37 ms mean / three hives 2.69 ms; the base back to back
2.47 / 2.85 ms; suite 18 s).

Heavy, one at a time, all rc 0 with no FAIL: `test_hollow.py` 148 s (`105221_28859`; the builder's final rerun of it had
been stopped), `test_hollow_holds` 118 s, `test_hollow_creative` 45 s, `test_hollow_saves` 152 s (save/reload and the
old-save fixture with the new keys), `test_hollow_town_watch` 393 s, `test_hollow_safety` 226 s, `test_hollow_aliens 777`
300 s (85 ok, none of the known reds this time).

## 4. Findings

### 1 (bug) - R2's hold is undone when one of the Hollow is within 6 m: the away-escape swaps in again

`captive_mind._candidates` (lines 3187-3199): while her gate run is under way the score is raised to
`max(sc, 0.95 + 0.8 b + 0.4 frantic + ESC_HOLD)`, and only then `add(sc - (0.5 if al and al[1] < 6.0 else 0.0), ...)`.
With an alien within 6 m the 0.5 is taken off the held score, leaving it 0.05 *below* Brain._captive's away-escape -
exactly when interrupts come (its screech, a blow, a chase). Probe `verify/p01_esc_hold_alien.py` (the R2 test's own
forced-decision model): no alien or one at 8 m: 0 of 5000 swaps; alien at 5 m or 3 m: hers 2.02 vs the away-escape 2.07
-> **652 / 463 / 262 of 5000** forced decisions swap the plain search in (b .95/.8/.6). The ordinary decide has the same
0.25 margin, so a run past an alien is lost within a few decisions. R2 tests no alien; the doc delta says "never swaps".
**Fix:** take the alien-near penalty before the hold while her run is under way (`sc = max(sc - pen, generic +
ESC_HOLD)`, the penalty unchanged for a run not yet begun), and add R2 cases with an alien at 3-5 m (0 of 5000 swaps).

### 2 (bug) - watched pens hardly whisper: the background skips pairs "their minds do", but a loose mind never whispers

`social._step` (line 835): in mode "full" every pair whose two women are both in the world is skipped ("their minds
whisper"); the builder added pens to the background (`_pen_pairs`), but in the world only a *held* woman in a whispering
mode passes rumours (`held_tick`) - `loose_tick` grows ties and nothing else. Probe `verify/p08_pen_whisper.py`: two
women in one pen, one knowing a door rumour, two game hours of their minds' ticks: **in the world 0 of 20 runs** pass it;
out of the world 20 of 20. Watched, a pen passes a rumour only through a comfort at the bars (`HollowComfort`: a
frightened or grieving neighbour, at most once a minute); unwatched, every pair passes it at q - rumours (and so plans)
spread in a pen mainly while the player is away, against ECONOMY 9.1 ("the tiers change cost, not outcomes") and the
module's own docstring. **Fix:** in `_step` skip only pairs that are both *held* in the
world (their `held_tick` does the whispering) - keep pen pairs in the pass - or give `loose_tick` the world whisper
(`p_whisper` a real second to a pen-mate within `PEN_RANGE`, with the `Devices.say`-free line); add an M6 check that a
watched pen passes a rumour at the same rate as an unwatched one.

### 3 (bug, latent for the waves) - an event's forced mode that is not one of the kind's modes is never forced

KindSpec admits event modes outside `modes` (`_mind`: `hm`/`spec`/`class`/`words` keys of `ev_modes`) and
`load_minds` builds their SPEC rows (line 430), but `_force` (line 1292) forces only `m in _modes(kd)`. ECONOMY 7.2's
rows do exactly this: the Consoler's `phrase` -> watch (G-11), the Drover's `daylight` -> watch, the Thorn's `reaction`
-> panic and `fever` -> sag. Probe `verify/p05_event_mode.py` (a stand-in Consoler): `voice` -> listen is forced; `phrase`
-> watch leaves her in `turn`, `force None`, although `KSPEC[(kind, "watch")]` exists. M2 only tests events whose mode
the kind has. **Fix:** let `_force` accept a MindSpec kind's event mode it built a row for (`(kd, m) in KSPEC` or `m` in
the kind's event modes), shown by its documented hold.m for the event's seconds - or map it to the kind's own mode with
that hold.m and say so in the docs; add an M2 case.

### 4 (minor) - a failure (or a shift) that happened while the hive was far is told as fresh when the player returns

`ambient.update` (lines 141-153) stamps `dark_t` / `light_t` / `shift_t` = now whenever it first sees a change, and far
it does not run. Probe `verify/p06_stale_dark.py`: deck 1 fails, two game days pass far, the player comes back: `dark_t`
is stamped 48 game hours after the failure and a held woman is told `dark` now (forced panic, "The lights - they're going
out!"). **Fix:** keep the record's last update time; when the gap since it is longer than a few near beats, set
`band`/`shift_n` without stamping the event times (or stamp an unknown time `_fresh` refuses).

### 5 (minor) - loose and penned captives do not hear the ambient record

ECONOMY 7.5: "Loose and penned captives read the same record through `captive_mind.candidates` (v1 path) for hope and
fear only." `_candidates` never reads `ambient` (grep: the only uses are `_context`, `_ambient`, `on_return`), and the
deviations do not mention it - so a power failure (the plans' own window) moves no loose woman's hope. **Fix:** read
`ambient.record` for her deck in `_candidates` and apply the hope/fear part of heart_stop, dark, light, strike, scream
and bells (no forced mode, no line), spaced by `WORD_GAP`; or declare the deviation.

### 6 (minor) - a plan's window opens for any loose member by day

`social._window` (line 946) returns `"release"` whenever a member is loose, at any hour. ECONOMY 7.6 and the builder's own
doc delta: "a member let out ... night with a member loose". Probe `verify/p03_window_roundtrip.py`: a ripe plan whose
member has been loose a while by day (no release) opens with `trig "release"`. **Fix:** by day open only at the release
itself (`on_release` already does) or for a member released within a short while; keep "night with a member loose".

### 7 (minor) - `_heard` does not format a MindSpec row's "%s.<word>" line key as `_event` does

`_heard` (line 1606) says `_line(H, lkey, ...)` verbatim; `_event` formats `"%s"` with `LINE_KIND`. A phrase/tap row in
ECONOMY 7.1's own pattern (`"%s.bell"`) speaks a generic fallback: probe `verify/p02_heard_pattern.py` - `bell` via
`_event` says the kind's line, `phrase` with `"%s.phrase"` says "Gods help me.". **Fix:** format the key the same way.

### 8 (minor) - test gaps on the routed items

* The remote tier of `social.bg` (routed item 3: `social_mode` "off", rumours and plans frozen) is untested: the
  mutation that drops `if mode == "off": return None` (`out/wp24-v/mut/a`) passes `test_hollow_minds2` (mutations b, c
  - the help phrase's rumour, `on_release` - are caught). **Fix:** an M6 check that a remote hive's ties, knowing,
  rumours and plans do not move.
* R2 has no case with one of the Hollow near (finding 1).

### 9 (boundary, wording) - "Mothers and daughters, both held"

`captive_lines.LINES["soc.kin"]` pair 2 (lines 1106-1107): "Mothers and daughters, both held. They keep families apart
here." In a human farm this reads as generations of women kept together - offspring held beside their mothers - which
decisions.md bars ("Nothing in any text ... refers to pregnancy, birth or offspring"; adults only, never a child near a
device: "daughters" invites a child). **Fix:** name kin without a parent-child generation among the held, e.g. "Sisters,
cousins - one family, held apart here." (and, for the same reason, "Someone's mother" in pair 3 could be "someone's
sister").

## 5. Checked and sound

* MindSpec tables at import (`load_minds`), v1 rows agree (M4), KindSpec validates mind rows; the klines loaders refuse
  bad modules naming them; persona test still iterates `KIND_MODES`.
* Context/drives v2 numbers as 7.3; one will formula; `kindspec.will` read with its bg constant (M3: x0.650 vs 0.65).
* `PHRASE_FX` / `TAP_FX` = CONTROLS 2.14; habituation, the will boost and its fade, help phrases a help rumour, taps a
  strike's sign 3 in 10 (seeds 1-12: 8-15 of 40); the event is consumed (and lost, as it should be, when she is out cold).
* D8: `_scar_note` counts only `distressing` rows (default False in KindSpec), fade stated (half every 5 game days); D4:
  no raw `memgap` read anywhere in the package's files.
* F2: social.py and ambient.py write no notes, orders, moves or device records (grep), only `Devices.say` (deque of 8);
  the dissolved-plan sanction is left out.
* Routed 1: the 30 s check now proves a mind chooses in 30 s and every captive changes modes within 120 s - a frozen mind
  still fails; the base red (`073735_31640`) and the branch green are reproduced.
* Routed 3: `ambient.update` gated by `ambient_on`, `social.bg` by `social_mode` (near "full", far "bg").
* Social: ties/knowing closed form (one step = many), caps exact, rumours keyed and refound after a JSON round trip
  (`verify/p03`), v1 loom rows give background pairs (`verify/p07`), bg uses its own seeded RNG.
* Ambient: precedence, one word per 20 real s, nothing out of the world, `on_return` once and not in stasis.
* Performance: M8 0.0065 ms; world 0.0095 ms per held per tick; B6 unchanged against the base.
* Strings: every new line/thought read - no sexual, reproductive, wet, strip, "girls" or childbirth word; strong variants
  in the v1 register; only finding 9's wording.

## 6. Notes for the coordinator

* Contagion and the door rumour raise `resist`, and the v1 Labor Loom answers a resisting worker with its crown pulse
  (head pain 0.5): social life makes neighbours resist (and be pulsed) more. ECONOMY 7.4 lists the crown's v1 pulse
  among the allowed answers, so this is the design's choice, not a WP-24 defect - but it is the one place where social
  life feeds a harm, worth the owner's eye when the Stair and the Galley (crown pulses too) come.
* The ESC_HOLD score also outranks cowering from an alien 6-10 m off and hailing the player while she runs; with
  finding 1 fixed that holds within 6 m too. Brain._captive's own away-escape already outranks the cower there, so this
  is no new behaviour, only a note.
* `_plan_started` marks her the plan's leader before her route is planned; if the start fails she stays `lead` and the
  open window never closes (`PLAN_OPEN_S` closes only without a lead). Rare (the route falls back to the nearest door).
* The verifier's worktree `.claude/worktrees/v-wp24` was clean and has been removed; `fp/wp24` is untouched (`c2d6df8`).
