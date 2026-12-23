# WP-11 Panel engine core (PANEL, I-B) - verifier's verdict

**FAIL** - 3 MUST (content boundary 6: the engine's own guards fail open or are weaker than the rule), 1 MUST (plan
4.2: guards the suite does not prove, one of them load-bearing for audit F4), 1 SHOULD bug (loot duplicated when the
monitor undoes an act), 3 SHOULD, 4 NIT. The engine is otherwise well built: every acceptance line reruns green, the
fuzz with new seeds finds nothing, creative mode is silent, the strings are clean.

Verifier worktree: `.claude/worktrees/v-wp11` (detached at `fp/wp11` = `7c8f3a9`, base `factory` = `5444a31`).
Probes: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp11/verify/` (each runs from the worktree root with
`PYTHONDONTWRITEBYTECODE=1 python3 -B <probe>`). Logs: `runs/wp11-v/logs/`.

## What I checked and found right

* **Mechanics.** 14 commits, all signed (`gpgsig` in each), every message ends with exactly the two attribution
  lines. owncheck against `runs/wp11/allow.txt`: CLEAN (4 new files; no existing file edited; no `.pyc`). The
  `factory` tip is still the base `5444a31`: the merge is trivial. Worktree clean after every run.
* **Acceptance rerun** (`hrun wp11-v light`): `tests/test_hollow_panel.py --unit` rc 0, 294 ok, 0 FAIL, 2 s (budget
  10 s). Neighbours: `test_hollow_words.py`, `test_hollow_registry.py`, `test_hollow_panel_math.py`,
  `test_hollow_safety.py --unit` all rc 0. `test_hollow.scan_words()` run alone: 0 hits.
* **With WP-05's economy** (`fp/wp05` `a34f1d5`'s files copied into a scratch tree, `out/wp11-v/merge05`): the whole
  suite passes, `sec_economy` included.
* **sig across processes**: `--sig` under `PYTHONHASHSEED=1` and `987`: identical.
* **Fuzz, new seeds** (`verify/probe_fuzz.py`, seeds 11, 222, 3333, 3,000 messages each: real verbs from the live
  offers, real and junk phases, junk args, slots, finds, cfgs, presets, clock and tick jumps): no exception reported,
  nobody put in, no continuing occupant's exposure up, no dial moved against its way, every result code one of the 15.
* **Creative mode through the act path** (`verify/probe_creative.py`: a lock's three wrong answers, a sabotage with a
  found level, the overload's housing, push and fuse, an override): alarm 0, no minds told, no noise heard, no record,
  no `hollow_overload`/`hollow_hold_noise` fx.
* **A worst-case body** (NaN, inf, floor vitals) and **an out-of-world occupant** (`verify/probe_body.py`): the spec
  stays JSON (no NaN/Infinity), vitals null out of the world, phrases withheld ("beyond your sight").
* **Strings** (`panel_text.all_strings()` read in full, the Looks, results, whys, phrases, taps, lamps, labels, DONE,
  LOG): nothing sexual or reproductive, nothing about clothing, nothing wet; sounds say "(what you hear)"; the glow
  pulse capped at 2 Hz; `LOOKS_COMMON` is audit 2 #4's list exactly, all `cfg`, read by the browser alone.
* **Integration 3.4 / F-14 locations**: `p.` = `dev["p"]`, locks' epochs in `dev["locks"]`, `pr.`/`s.` in
  `dev["proc"]`, `tray.` = `dev["tray"]`, `st.clue` published; alarm door signatures as the plan names them.
* **Budgets measured**: values 0.011-0.075 ms a pass; an act 0.28 ms (Orrery), 0.63 ms (ten-place ward); largest
  spec 10,963 bytes; a live message under 1.5 KB.
* **The builder's 20 mutations** (`runs/wp11/mutations.log`) all go red; of my 28 further ones
  (`out/wp11-v/tools/vmutate.py`, log `runs/wp11-v/logs/021418_31288_vmutate.log`), 19 go red (see finding 4 for
  the 9 that do not).
* Deviations 2 (device-level verbs on place `None`, wave 0's `verb_slot`), 3 (monitor before alarm), 7 (describe from
  the KindSpec rows) and 9 (legacy lists) are sound and documented; 3.7's mass-release alarm formula and `on_freed`
  are WP-21's.

## Findings

### 1. MUST (boundary 6) - the monotone-safety monitor fails open

`panel.py` `exposure()` (around line 3965) drops any non-finite component (`if comp in PM.EXPOSURE and _fin(v)`) and
turns a kind's raising `exposure()` into `{}`; `end_of()` reads a missing or non-finite `end_t` as "no session clock";
`_breaches()` then compares what is left, reading the vanished components as 0 and the vanished clock as `held_s` 0.
So the failures the monitor exists for (a kind's bug) pass as "no rise":

* `verify/probe_monitor.py`: a sabotage whose effect makes the kind's pain exposure `inf`, `nan`, overflowed, or
  makes `exposure()` raise -> `code=ok`, `MONOTONE` 0, the effect kept (pain 0.1 -> inf).
* `verify/probe_endt.py`: an act that pops her `end_t`, sets it to `inf`, `nan` or a string, or rebuilds her hold
  without it -> `code=ok`, `MONOTONE` 0; the monitor even sees `held_s` fall 150 -> 0. A hold with no session clock is
  unbounded (CONTROLS 3.4 (c): no `end_t` increases; F-1: `end_t` only ever lowered).

Fix: fail closed. A component finite before and non-finite after, or a measurement that raises after the act but
not before, is a breach; `end_of` returns `math.inf` for an `end_t` present but not finite, and an end present before
and missing after is "her session end later". Add these rogues to `sec_monitor`.

### 2. MUST (boundary 6) - the break rule is left to each table

CONTROLS 3.5: a break needs the device empty or her circuit safe, "checked at offer and at receipt"; integration 3.9:
`break` - "empty, or after a safe release only; the guard checks". The engine never checks it: `verify/probe_break.py`
compiles `Verb("crack", "sabotage", effect="break")` with no `needs=`, the panel offers it with a woman held
(`en: True`), and the act breaks the device with her inside (`code=ok`, `broken: True`, occ unchanged, `MONOTONE` 0)
- she is left in a broken device until a Wright regrows it.

Fix: `_compile` refuses a verb whose effect is `break` unless `needs` is `"empty"` or `"safe_circuit"`; and the
monitor counts "broken with someone in it" (`dev["broken"]` false before, true after, the device occupied) as a
breach, which also covers a kind's `do_` that breaks it. Test both.

### 3. MUST (boundary 6) - wave 0's harm-name rule dropped for every class but care

Wave 0 (`devices.py` 71-79, `register`): a verb named for harm (`HARM_WORDS`) is never a player's, whatever its class;
CONTROLS 3.1: the hive's levers (`unjam`, `restart`, `retune`, `rekey`) are never offered. `compile_controls` applies
`harm_word` to care verbs only (deviation 5) and derives `Kind.verbs` from the table, which overwrites a demotion.
`verify/probe_harmname.py`: `restart` and `start` (sabotage), `unjam`, `resume`, `tighten`, `put` (release),
`insert`, `more` (loot), `go_faster`, `boost`, `shock` (sabotage) all compile as player verbs. CONTROLS' own names
need only five of the ~35 words: `lock`, `clamp`, `seal` (release) and `drain`, `bleed`, `seal` (sabotage) - every
other name the builder's broad exemption lets through has no use in any CONTROLS table (checked against
`controls.json`).

Fix: `_compile` refuses, for every class, a name `harm_word` flags, except the words CONTROLS' tables use for a device
part (`lock`, `clamp`, `seal`, `drain`, `bleed`) in the classes they use them; always refuse the hive's levers
(`unjam`, `restart`, `retune`, `rekey`, `resume`, `start`) as player verbs. Tell WP-21 to keep `register`'s demotion
for the rest instead of "leaving CONTROLS' sabotage and release names alone".

### 4. MUST (plan 4.2) - guards the suite does not prove

My mutations that leave `test_hollow_panel.py --unit` green (each guard is in the code and right; none has a test
that fails without it):

| guard taken out | why it matters |
|---|---|
| `_breaches`: "her session end later" | load-bearing for goal sessions: `verify/probe_goal_later.py` - with the projected exit before `end_t`, a rogue that moves `end_t` 5 gh later is refused by the real code, accepted (`ok`, `MONOTONE` 0) without the check (`held_s` does not move). Audit F4/F3 territory. |
| `_breaches`: a dial against its way | a kind's `do_` raising a dial is unseen without it |
| `_safe_circuit`'s default (`c.empty`) | a `needs="safe_circuit"` verb on a kind with no hook would be offered occupied |
| `why_not`: a broken device offers only loot and release | |
| the legacy `_act_kept` round a v1 kind's `act` | the `Kind.harsh` lever guard of the 14 v1 kinds |
| the hold record's match in `act` (device, verb, place) | an `up` for another verb would complete it with the first verb's hold (a 1 s `prise` hold completing the 3 s override) |
| `AL.noise`'s creative gate | a noisy hold's whine and a lock's clack in creative mode (F-6, I-ALARM) |
| `on_message`'s 9 m check for cfg / preset / find / focus | (acts re-check it themselves) |

(`cfg()`'s own 32-key check is redundant with `clean_cos` - not a gap.) Fix: a check for each.

### 5. SHOULD (bug) - loot handed over before the monitor's verdict

`_effect` -> `_loot` adds the items to the pack inside the measured effect; when the monitor then finds a breach,
`_restore` puts the device back but not the pack. `verify/probe_loot.py` (1): a loot verb whose `do_` also raises her
exposure -> `refused`, `MONOTONE` 1, the rack restored to 3, and the plate in the pack: a duplicated item. (`_snapshot`
also leaves `hive["census"]`, `hive["ledger"]` and `hive["alarm"]` out, though its docstring says it puts back "the
hive's ledger".) Fix: compute and check the items in the effect, add them to the pack only after the breach check
passes (or snapshot the pack); align the docstring with what is snapshotted.

### 6. SHOULD - the static I-OUT check accepts a dead end

`_compile`'s way-out check only asks that a release sequence on her place end in `free`. `verify/probe_iout.py`: a
sequence whose first step needs the device empty, `free` with a precondition, no override - compiles; with her held,
nothing at all is offered (`offers: []`). The builder reports "I-OUT checked at registration". Fix: refuse a release
sequence on her place (and a `free`) containing a step whose verb needs `"empty"`, is a `trap`, or needs
`"safe_circuit"` without the kind's own hook; WP-21's fuzz stays the dynamic proof.

### 7. SHOULD (D3) - the offer's reserve gate reads `gives=` and `draws=` only

Integration 3.6 writes loot verbs as `take:<item>:<n>` effect keys. `_res_of` ignores `vb.effect`, so
`Verb("tap", "loot", effect="take:lumen_cell:1")` is offered (`en: True`) at the care reserve (`verify/probe_loot.py`
(2)) while the `gives=` twin is not. Nothing is taken (no economy: "nothing"; WP-05's `take_loot` refuses below the
reserve), but CONTROLS 3.8 says "offered only while ... above the reserve". Fix: in `_res_of`, map a `take:<item>:<n>`
effect through `ITEM_RES` (`n` = at least one).

### 8. SHOULD - CONTROLS 2.14's phrase and tap limits are left to each table

2.14: "Each phrase or tap verb: 60 clock s cooldown per device, at most 6 a game hour, she must be in the world". The
engine enforces only the last (`vb.world`). `verify/probe_phrase.py`: a phrase verb without `cd=`/`cap_gh=` accepts
20 phrases 1 clock s apart; with `cd=60` the cooldown is per place, so three women of one device are spoken to in the
same second. Fix: `_compile` gives phrase and tap verbs `cd` 60 (keyed per device for them) and `cap_gh` 6 unless the
table is stricter.

### 9. NIT - the override's clatter is heard when the hold starts

The override's framework verb carries `noise=("clatter", 0.6)`, so the clatter is heard at `down` - a cancelled
override still alerts the Sentinels (`verify/probe_misc.py` (1)), and a completed one clatters twice
(`_do_override` raises it again). CONTROLS 2.8's noisy holds are the crown's prising and the overload's push. Fix: no
`noise` on the override verb.

### 10. NIT - the bones diagram's torso rule is a deny-list

CONTROLS 2.4: `bones` parts are "limb bones and the skull only: never the torso". The check refuses names containing
`torso`, `chest`, `pelvis`, `hip`; `abdomen`, `back`, `neck`, `ribs`, `spine` compile (`verify/probe_misc.py` (2)).
Fix: an allow-list (the body's limb parts and the skull/head).

### 11. NIT - a release the monitor flags answers "Nothing happens." though she is out

A release is rightly never undone, but the player is told `refused` / "Nothing happens." while she has been freed
(`verify/probe_release.py`: a pair kind whose remaining woman's load rises). Fix: answer `ok` (the release stands),
still counting `MONOTONE`, and push the live update.

### 12. NIT - the monitor's own cost

CONTROLS 6.5 gives the monitor 0.1 ms; measured (`verify/probe_time.py`) 0.088 ms for one place, 0.167 ms for three,
0.43 ms for the ten-place ward (the whole act 0.63 ms). The builder disclosed it; list it for WP-Z3.

## Re-verification

Findings 1-4 and 5 go back to the builder; on the fix I rerun `--unit`, the probes above, the mutation sets (the
builder's and `vmutate.py`) and the fuzz with new seeds.
