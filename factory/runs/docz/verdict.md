# DOCZ - the docs closer of phases I-A to I-C - verdict

**FAIL**: 1 bug and 1 minor finding, both single sentences in the ledger section of `docs/hollow.md`. Everything else
I checked holds.

Checked: `fp/docz` at 31b4939 (13 commits) on `factory` 3756b6c, in a fresh detached worktree, with a second one at
the base for comparison. Scripts and notes: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz/verify/`. Run
logs: `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz-v/logs/`.

## Findings

### 1. [bug] The page gives heat the wrong rule

* **Problem.** docs/hollow.md lines 953-955 (the ledger, bullet "Lines") say that each deck's heat, like torque,
  rhythm, flow, temper, nerve and calm, reads its target as the beat ends and moves toward it from the beat's start.
  For heat that is wrong: its target is read again inside the beat, at the moment a woman arrives at or leaves a
  device that makes heat or needs it. The page also contradicts itself: line 957 and the power bullet (lines 917-919)
  say that heat moves in closed form within the beat and that a woman counts in the heat target from her arrival.
* **Evidence.** Code: sentient/hollow/economy.py _hsum and _rewant (1658-1690) read the target again at every arrival,
  release and dark-deck move; _advance (1970-1975) moves each deck's heat between those moments; lines_settle
  (2502-2504) takes that heat, and its docstring (2395) says only "the other instantaneous lines" read their targets
  as the beat ends. The economy closer's delta says the same (runs/econz/doc_delta.md 79-81: "The other instantaneous
  lines (torque, rhythm, flow, nerve, calm) read their targets as the beat ends"). Numbers: tests/test_hollow_econz.py
  Z2 asserts "the heat target read at her ETA, never from the beat's start" and is green in the builder's own log
  (runs/docz/logs/092303_7224_test_hollow_econz.log, lines 18-19): 120 s on, the deck's heat is 0.82194 when she
  arrives 30 s in and 0.39879 when she leaves, at beats of 1, 20 and 120 s alike. The page's rule would give 0.92642
  and 0.29430 in one 120 s beat (I recomputed all four). The sentence came in with commit cff2924.
* **Fix.** In docs/hollow.md replace "Instantaneous (torque, rhythm, flow, temper, nerve, calm and heat per deck)
  follow who works now: they read their targets as the beat ends and move toward them from its start, a transient
  within their own time constants (20-60 s; temper and heat 120 s)." with "Instantaneous (torque, rhythm, flow,
  temper, nerve, calm and heat per deck) follow who works now. All but heat read their targets as the beat ends and
  move toward them from its start, a transient within their own time constants (20-60 s; temper 120 s). Heat (120 s)
  reads its target again inside the beat, whenever someone comes to or goes from a device that makes heat or needs
  it."

### 2. [minor] A dropped hive is not always let go

* **Problem.** docs/hollow.md lines 1006-1008 say "A dropped hive's table is let go with it". That is not so for a
  hive beat2 has run on: the background's I/O queue and budget still hold its record, so the hive and its table stay
  in memory. The economy closer's delta says this in its second repair; the sentence was left out, and report.md gives
  that delta only as "applied" (line 123) and says that every sentence not found word for word is a rewording, was
  replaced, or belongs in another file (line 75).
* **Evidence.** runs/econz/doc_delta.md 107-108: "a hive beat2 has beaten is held by background's I/O queue and budget
  until the world's unload clears them with `economy.forget()`". The code's own docstrings say it too (economy.py
  _prune, 538-547, and forget, 561-565); background.py keeps the record in _IOQ and _BUD (132-135, 745-763). My probe
  runs/docz/verify/probe_drop.py (log runs/docz-v/logs/103938_6577_probe_drop.log, rc=0): a hive never beaten is gone
  from the kept tables after the drop (['h2']); one beaten three times by beat2 is still there (['h1', 'h2']) and in
  _IOQ and _BUD; economy.forget() empties the tables but leaves h1 in both. Nothing in sentient/ clears those two or
  calls economy.forget() yet. The running game is not affected today, because nothing in it calls beat2.
* **Fix.** In docs/hollow.md add after "... lets every kept table go (a world unloaded).": "A hive `beat2` has run on
  is the exception: the background's I/O queue and budget still hold its record after it is dropped, and so its table
  stays, until a world's unload clears them (nothing does yet)." In report.md's econz row name the sentence that had
  been left out.

## What holds

* Ownership: owncheck.py is CLEAN; the branch touches docs/hollow.md, docs/testing.md, docs/client.md and
  docs/README.md only (1,070 insertions, 134 deletions). fp/docz is 31b4939 on factory 3756b6c, so the merge is a
  fast-forward.
* Commits: all 13 read in full; 13 of 13 signed, one parent each, both attribution lines present.
* Deltas: every merged package's doc_delta.md read against the pages and the code (WP-02 to WP-15, WP-17 with 17b,
  WP-18, WP-19, WP-20 and the economy closer). Where two packages wrote the same text the later one stands. Only the
  two findings came out of it.
* Unmerged packages: none of wp14-r2, wp14r3, wp15r3, wp16, wp21a, wp22, wp24, wp25, wp26, wp27 and v1img left a name
  in the pages that the trunk's code does not have.
* Removed text: every removed line of hollow.md, client.md and README.md has a replacement that says the same or the
  newer thing; nothing was lost.
* R-9, all three conditions by my own script: the kinds table's 14 rows are the 14 SPECS keys with no duplicate, the
  hold.k table covers all 10 poses, and all 32 modes are listed.
* tools/hollow_docs.py is on no ref (279 searched), as the builder said, so there were no generated tables to insert.
* Every "not wired into the game yet" sentence of hollow.md and client.md is true on this trunk (the v2 beat, ledger
  and Cantor, the panel engine, poses_all, the four empty kinds files, pickDevice, uFloorY, stepTone and stepSheen,
  free_panel, tile look version 2).
* Numbers: the ledger's and the background's constants, and those of the materials, the crowd, the device limits and
  the sounds in client.md agree with the code. The vertex table is exact.
* Names: every identifier quoted on a new line exists in the code; of 122 module.name pairs 117 are defined where the
  page says and the other 5 are row fields, live objects and a CSS class; client.md credits each function to the right
  file.
* Rendering: links, anchors, table cells, fences, code spans, bold and brackets are clean on all four pages.
* docs/testing.md: 20 new rows and 13 replaced ones, as reported; the rows and run times I compared agree with the
  suites' headers and the trunk's logs; every test script has a row but the four the builder named.
* Content boundaries: the words suite is green, and its scanner run over the other three pages, plus a wider word list
  of mine over the new lines, finds only statements of what is forbidden and old text. The Echo Cistern seats her
  upright, the Memory Loom's filaments rest on her hair, the Sorting Maw closes a removable band.
* The hard rule "No lasting mark on her skin" matches decisions.md (lines 22 and 123) and the code: where no Maw
  stands, the Keepers' painless glyph fades within three game days of her release.

## Runs

| run | result |
|---|---|
| owncheck.py (base factory, head fp/docz, runs/docz/allow.txt) | CLEAN, 4 files, rc=0 |
| tests/test_hollow_words.py on fp/docz (light lane) | rc=0, 0 failures, 47 s; the 4 stale allow-list entries the builder named (log 101931_19090) |
| tests/test_hollow_registry.py on fp/docz (timed lane) | rc=1: 358 ok, 2 failures, both run-time limits at a load average of about 41 (R-11 9.41 s of 1.5 s, the suite 21.57 s of 3 s); R-9's check is green (log 101932_19389) |
| tests/test_hollow_registry.py on the base, factory 3756b6c (timed lane) | rc=1: the same two lines (8.35 s and 18.48 s), so not a regression (log 102445_12746) |
| tests/test_hollow_biomech.py on fp/docz (light lane) | rc=0, 41 ok, 25 s (log 103236_2356) |
| verify/r9.py (R-9's two table checks and the modes) | all three hold |
| verify/verts.py (client.md's vertex table against the biomech suite's print) | exact; the two pairs the suite does not print are the pinned v1 shapes |
| verify/links.py and verify/spans.py (links, anchors, tables, fences, code spans) | clean on all four pages |
| verify/idents.py, verify/dotted.py and verify/jsnames.py (quoted names) | no name missing from the code; no function credited to the wrong file |
| verify/scan.py (the words suite's scanner over client.md, testing.md and README.md) | no boundary problem |
| verify/probe_drop.py (light lane): is a dropped hive's table let go? | rc=0: yes for a hive never beaten, no for one beat2 has run on; confirms finding 2 (log 103938_6577) |

## Notes

Two sentences of docs/hollow.md and one row of report.md are all there is to change; the fix text above can be pasted
in, and tests/test_hollow_words.py should run once more afterwards.

Not run by me: the browser suites and the heavy suites, because the change is documentation only. I compared their
rows with the suites' headers and with existing logs instead. tests/test_hollow_shaders.py was not run by the builder
either, as the report says.

Small things that need no change to pass: report.md writes tools/hivetwin.py for tests/hivetwin.py. docs/testing.md
line 126 says that suites share tests/hivewalk.py, which only test_hive_gen2.py imports. The test_hollow_econz.py row
leaves out one check of its delta (a Cocoon keeps its woman while the ward beside it lets go). An old sentence of
client.md says the browser plays every hollow_* effect with its sounds, but it has no handler for several of them;
hollow.md already says that it ignores what it does not know. There are 13 commits where the brief says one or a few;
the report explains why.

In code, reported by the builder and not this package's: nothing in the browser draws the snapshot's band yet, and
tether.js does not ask haloOf where the Memory Loom's halo is.

I changed nothing in the repository and committed nothing. My two detached worktrees (v-docz, v-docz-base) are
removed; my scripts and notes are in runs/docz/verify/, my run logs in runs/docz-v/logs/.
