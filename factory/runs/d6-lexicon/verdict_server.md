# d6-lexicon: verdict of the server and mind verifier

**FAIL** at 61e7a3fc

FAIL: 7 bugs, 4 minor, no boundary finding. Shared code, not this package's: on the trial merge test_hollow_registry's clean-import check fails because kindspec.py:958 (_event) imports life.mind while it loads a live row with events; plain factory-next with no such row loads none of it. The branch's own claims hold where I re-ran them. Two things nothing proves yet: the real-session form (--world) and the floor suite. My slip: I called the fuzz suite with --help, which it ignores, so it ran about 80 s outside hrun's lanes. Base = 46b0af4b (the merge base); trial merge = factory-next 4d83f02a + 61e7a3fc, never committed. Probes and suite summaries: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/verify; logs: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon-v, d6-lexicon-v-base, d6-lexicon-v-merged.

## Findings

### 1. [bug] Salt the record can be repeated every second: each press takes 0.08 from EVERY town's lexicon, so one minute of clicking wipes everything the hive ever learned. The design and the button say 'the last game hour's words spoil', once.

Evidence: verify/probe3.py: two towns at 0.9, `salt` accepted 40 times in 40 s, lexicon {'a': 0.0, 't1': 0.0016}. verify/probe1.py P3: the second press, 2 s after the first, answers ok 'An hour of words is mud'. Cause: do_salt sets pr['rec']=0, but `fresh` in vals() is true again after the next work turn (rec > 0), while the effect stale:lexicon always takes a full 0.08. The own check misses it: it presses the second time with no time passed.

Fix: Offer salt only when a full game hour has passed since the last salting (pr['salted_t']) and something was recorded since. Add a check that presses again after 5 s and after GH/2 (refused), and after a full hour (accepted). Keep the per-town question of needs.md 4 separate.

### 2. [bug] An unconscious woman goes on answering the horn: the lexicon grows at full pace, things are named in her name, her hoarseness rises and the panel says the horn is listening.

Evidence: verify/probe1.py P1 (consciousness 0.05, body.unconscious True, mode 'limp'), 20 s: lexicon 0.008 -> 0.04, hoarse 0.008 -> 0.04, named 1 -> 5, panel '10 an hour', lamp 'listening', 'It has set a bread before her and wants its name.' Only _speak looks at unconscious; work/_learn/_turn, tick/on_her and vals do not.

Fix: One helper 'can she answer' (conscious, not eased, below the cap), read by _spans/_learn/_turn, on_her, exposure, snap and vals. The horn waits while she is out; the panel says so. Add an own check.

### 3. [bug] Give her water is offered and done for an unconscious woman (LESSONS 120).

Evidence: verify/probe1.py P1: consciousness 0.05, act('water') -> ok 'She drinks it slowly, and nods.', thirst 0.40 -> 0.10.

Fix: In the verb's `when` (and in do_water) refuse while she is unconscious, with a reason in words; check it.

### 4. [bug] A woman who says nothing is still shown as naming every thing. 'What she named', the log and Devices.say carry words she never said, so silence, one of her two will flags, cannot be seen on the panel; the page tells the player to read lies out of this same list.

Evidence: verify/probe5.py: silence pinned 1.0 for 30 s -> 6 answers listed, log "Subject Ada names the ruby: 'glass-eye'. Kept." _send() appends an answer with a word for every thing and never reads silence.

Fix: Let each thing be answered or not by her silence (the deterministic draw already used for `lie`). An unanswered thing is listed with no word ('nothing'), logged as such, not sent to say_at and never spoken; the tray still tips. Add an own check with silence 1.0 and 0.0.

### 5. [bug] The hive's own products are shown and counted as going to the wrong place. Salt (a plain kitchen item), gel, serum, silk and so on read 'vault, as bait' in the queue and the log, count under 'Valuables, back as bait' and publish rt 4, while the router puts them into their stocks.

Evidence: verify/probe2.py P4: all 12 product items say 'vault, as bait'; really bloom, plates, clotsilk, designs, haem, gel, resin, ichor, lumen, silk, salt, serum. verify/probe5.py: salt -> tot {'bait': 1}, log 'salt routed to the vault, as bait.', salt stock 6 -> 7, the salt gone from the hoard. Cause: route_of() maps klass 'product' to 'bait'.

Fix: Give 'product' its own destination in WHERE/tot and a named gullet choice, or take the destination from hoard_route's returned record. Own check: for every klass the shown destination equals the record's `to`.

### 6. [bug] What she says aloud, and the panel's sentence, are broken English for many things.

Evidence: verify/probe1.py P5, over all routable items x 12 towns: "A bandage. At home that's a an ease.", "A apple. At home that's a vittles.", "A ale. ...", "A Sunday things. The baker calls it worse." 1296 lines of 15768 with 'a' before a vowel, 2432 with 'a' before a plural or mass word, 108 with 'a an'. Panel: 'It has set a bread before her and wants its name.'

Fix: Keep the article with each word (or mark plural and mass words), use one article helper for thing and word in NAMING, _article and _word, and check every item x word x template by pattern.

### 7. [bug] PERSONA puts the horn 'before your mouth, a hand's breadth off', but it was deliberately built at her left cheek and 'never before her face'. Her mind, and any free talk made from the persona, describes the arrangement the package rejected (LESSONS 125).

Evidence: klines/lexicon.py PERSONA against docs/hollow-kinds/lexicon.md 'What is drawn' ('The ear stands at her left cheek, never before her face') and report.md, Deviations.

Fix: Reword PERSONA to the ear of bone beside her left cheek.

### 8. [minor] Junk in a save is not healed: every work turn or tick raises instead (LESSONS 74).

Evidence: verify/probe1.py P9: eco['lexicon_lie'] = [] or 'x' and eco['lexicon_by'] = [] or 7 raise in _learn; proc.ans of a wrong type or with non-dict entries raises in _speak; proc.halt_t None, text, list or dict raises in _mend; proc.acc 1e308 raises in _send. All other proc keys tried healed.

Fix: Type-check these where they are read and replace a bad value with its default; add the table to the own checks.

### 9. [minor] Every finished session is noted as the kind she yielded BEST in, even one in which she said nothing or only lied, and that raises her fit for the Well x1.15.

Evidence: verify/probe2.py, last scene: silence 1.0 and lie 1.0 for the whole session -> notes {'w0': {'best': 'lexicon'}}. economy_minds.md 5.11: `best` = 'the kind where she yielded best (rolling)'. session_done notes it unconditionally.

Fix: Note 'best' only for a session that really gave (for example her kept, true share over a threshold); check both cases.

### 10. [minor] The log of a taken thing reads "Owner of record: a stranger's.": a possessive where a name belongs. The water log claims 'Voice improves by a hair', but water does not change hoarse.

Evidence: verify/probe5.py: "One iron knife absent from the tray. Owner of record: a stranger's."; do_water changes only thirst.

Fix: Pass a plain name ('a stranger', 'nobody') to `taken`, and drop the claim about her voice.

### 11. [minor] factory-next has moved on, and on a trial merge with it (4d83f02a) the per-kind panel gate is red for this kind.

Evidence: runs/d6-lexicon-v-merged/logs/111727_5085_test_hollow_panel.log: 'FAIL loot take never offered' (the same command passes on the branch). The new tests/test_hollow_panel_kind.py drives a fuzz world; its set-up lays nothing on the tray, probably because its hoard is empty (not proven).

Fix: Merge factory-next (signed) and re-run. If the empty hoard is the cause, write it into needs.md for the owner of test_hollow_panel_kind.py; do not weaken the verb's `when`.

## Tests

- test_hollow_kind.py --kind lexicon: PASS; also with FUZZ_SEED 991 and 424242, and on the trial merge with 4d83f02a
- test_hollow_kind.py --world: NOT RUN: the option does not exist on the branch nor on the trial merge (rc 2)
- test_hollow_panel.py --kind lexicon: PASS on the branch; FAIL on the trial merge (take never offered)
- test_hollow_registry.py: PASS on the branch; on the trial merge 1 FAIL in shared code (see notes)
- test_hollow_lines.py, test_hollow_words.py, captive_mind --no-world, check_mind.py: PASS (check_mind 1 note)
- test_hollow_minds2.py: 1 FAIL, 'no factory kind is live yet' (expects no live kind); base passes; passes on the trial merge
- test_hollow_controls_fuzz.py --kinds lexicon: RED: 5 FAIL lines, all of them checks that found nothing to run on for this kind or the suite's missing economy._fail. A full run over 15 kinds, started by mistake, walked the Well 60 x 30 steps: no harm started or intensified; it was cut off in the I-PREFIX section
- test_hollow_chores.py: 1 FAIL (hub fallback, 3 named); base passes; it appears with a live kind that has service rows, as needs.md says
- test_hollow_cantor2.py: 2 FAIL, timing only (3.36 ms, 3.35 s); base also fails both (3.51 ms, 3.09 s)
- test_hollow_safety.py: 5 FAIL; 3 also on base. The 'lexicon' line: I printed the difference, only st.clue from the panel engine; act() reached 0 times. The REFUSED count line I did not trace myself
- test_hollow_logistics.py: 5 FAIL, the same 5 on base
- test_hollow_framework2.py: 1 FAIL, the same on base
- test_hollow_economy.py: timing FAIL under load (5.73 s); PASS in the timed lane (2.43 s; base 2.40 s)
- test_hollow_creative.py: first run 1 FAIL (a Sentinel runs to footsteps), rerun PASS, base PASS: intermittent
- test_hollow_saves.py: PASS
- test_hollow_floor2.py: NOT RUN: the suite does not exist on the branch
- test_hollow_castes2.py --unit: NOT RUN by me: it is on fp/wp23 only
- test_hollow_growth.py: NOT RUN by me
- own probes verify/probe1.py to probe5.py: findings above; the rest in checked_ok

## Checked and right

- owncheck CLEAN, 7 files; all 15 commits signed, with the attribution lines
- numbers of the plan: +0.08 a game hour, 10 things routed an hour to their sinks, stop at hoarse 0.6
- 2 game hours watched at 1x and 20x give the same lexicon, things and hoarseness; far in 1, 10 or 100 steps the same, also with a rest inside the span
- eased: work() learns and names nothing
- power: full 1.0, dim 0.75, shed and below 0, for lexicon and hoarseness alike
- at her stop (0.6) salt, take, rest, water, swap and wedge never move her hoarseness
- the pace dial goes down only (0.4 floor), and exposure follows it
- take: junk indexes refused, whole stacks leave by identity with the owner's name, nothing duplicated
- creative mode: salt, take, plug, wedge, swap and free raise no alarm and leave no record, also 30 s later
- no content-boundary fault found in the row, the procedure, the panel's words, her lines and thoughts or the page (texts read; pictures are the other verifier's)
