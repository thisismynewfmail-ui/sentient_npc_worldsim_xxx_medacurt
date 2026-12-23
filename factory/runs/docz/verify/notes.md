# DOCZ verifier notes (docz-v)
- owncheck CLEAN, 13/13 signed, attribution lines right, 4 files.
- registry suite: rc=1, only R-11 9.41 s (limit 1.5) and suite 21.57 s (limit 3) at load 41. Base run pending.
## Findings (running)
F1 (bug) docs/hollow.md ledger "Lines": says heat (and temper) read their target as the beat ends; economy.py lines_settle/_Window: heat is closed form within the window, target read again at every landing; econz delta said "the OTHER instantaneous lines (torque, rhythm, flow, nerve, calm)". Contradicts the page's own power bullet.
- words suite on fp/docz (hrun docz-v light): rc=0, 0 failures, 47.2 s; 4 stale allow entries (347, 349, 353, 355), 1 pending residue dev_berth.py:6.
- second worktree v-docz-base (detached at factory) created for base runs: REMOVE at the end.
- registry suite on BASE 3756b6c (timed lane): rc=1, the same two lines: R-11 8.35 s, suite 18.48 s. So pre-existing/wall clock, no regression.
- R-9 by my own script (verify/r9.py): kinds table 14 rows = SPECS keys, no dup; hold.k covers all 10 poses; 32 modes. Holds.
- Deltas read against page + code now: wp06, wp07, wp08, wp09, wp10, wp10b, wp11, wp12, wp14, wp15, wp18, wp19: no lost content found so far; plan message, growth, consoles, minors' rule, logistics, alloc sections agree with code.
- test_hollow.py's time: page ~125 s (trunk 133 s) already newer than WP-08's 65 s. fine.
- cantor2 row 7 rounds: confirmed (test_hollow_cantor2.py:24). economy row "within an hour": suite asserts <= 1 gh. fine.
- portrait field list equals panels.js:651 (no band). fine. sigil 'eye under a halo of needles' = textures.js:4295 today. fine.
- RESOLVED skin mark: decisions.md:22 (no permanent marks), :123 ("a removable band, never a burned mark; every existing mark fades within 3 game days of release"). Page: band painless; glyph (no Maw) painless, gone <= 3 game days. Code alien_actions._maw 1813-1833 sets med.mark only, no pain; mark_glows fades. Page matches decision and code: NOT a finding (residue is code's, builder reported it).
- hollow_maw: nothing in web/js handles it ("the browser plays what it knows and ignores the rest" - true). Words = dev_maw.py docstring ("the ribs close round her"). NOT a finding.
- hollow_capsule: near_player 128 m, fields id/from/to/dur/cargo/nid: page right; browser index.js:279 only when nid not null -> "does not draw them yet" right.
- tools API, set_marker/_wild_target: page right.
- background constants (NEAR_PAD 60, FAR_R 1000, EVERY 1/20/120, CANTOR_AT 30/40/120, CURSOR_FULL 20, TURNS_MAX 12, SUB_MAX 3, IO 4/4, IO_MOVES 6, MOVES_MAX 64, MOVES_R 72): page right.
- testing.md rows: 33 '+|' / 13 '-|' = 20 new rows (19 scripts + tools/hollow_economy.py): report right.
- tools/hollow_docs.py: on no ref (279 refs, trees searched). Only tests reading docs: registry (R-9 modes), words (hollow.md, hollow-kinds, factory-design), panel (controls.json).
- client "not wired yet": all true (poses_all none, 4 kinds_* empty collect({}), uFloorY/stepTone/stepSheen/pickDevice/decks no caller, free_panel never sent, TILE_V2 False).
- test_hollow_biomech.py on fp/docz: rc=0, 41 ok (log 103236_2356). Vertex table: all printed pairs in the table, the 2 extra pairs are the pinned v1 shapes. EXACT.
- PROGRAM_FORMS 31, BIO_LAYERS 21, SURF_STEP 0.05, crowd 256 / 16+1 boxes, HYST 2, 6 builds / 3 ms, IMP 1024 / 0.25 s / 18 m, lamps 6, sounds 3+2, LOD_MIN 0.6 at 22 ms: page right.
- links/anchors/table cells (raw GFM too)/fences/tabs/trailing ws: clean on all 4 pages; vendor words in testing.md are old text (3 = base).
- "every hollow_* effect" in client.md's ships bullet: old sentence kept (hold/free/gulp/maw/tether/crown have no handler); hollow.md says the browser ignores what it does not know. Note at most.
- F1 evidence: docs/hollow.md:953-955. economy.py:2389-2399 (lines_settle docstring), 2499-2505 (win branch), 1662-1697 (_hsum/_rewant re-read), 1973-1975 (_advance). tests/test_hollow_econz.py Z2 (heat_case) asserts "the heat target read at her ETA, never from the beat's start" at 1/20/120 s beats.
- F2 candidate (minor): docs/hollow.md:1006-1007 "A dropped hive's table is let go with it" - econz delta [repair 2] adds "a hive beat2 has beaten is held by background's I/O queue and budget until the world's unload clears them"; economy.py:545-547, 561-565 same; left out, report says "econz: applied". Probe probe_drop.py queued (task bj8n4www0).
- people row etc fine; words suite's scanner over client/testing/README: only statements of what is banned + old text. OK.
- commits 13 read (messages + stats): scoped, clear.
