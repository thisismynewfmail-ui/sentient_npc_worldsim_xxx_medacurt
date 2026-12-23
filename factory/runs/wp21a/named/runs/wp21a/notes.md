# WP-21a repair, resumed (Dec 23) - my checklist

- [x] read coordinator_notes, resume_note, plan WP-21 / 0 / 4 / 5 / 9, decisions, verdict, builder report, report.md
- [x] review commits 9d394fb, 5db55a6, c5b1c1b, 45707e2 against each finding (right; two gaps found and closed, below)
- [x] 41e370a fuzz S4: a deck darkened through the ledger's own window (economy._fail moved); needs by true peak + climb
- [x] 6baad63 the release / verb guard covers her condition too (hunger, thirst, nausea, energy, stamina); C1-C5 red
- [x] ac41147 the panel's two cost checks on the thread's CPU clock (wall clock = the other agents' load); T1 red
- [x] each finding's proof re-run: 39 mutations red (F1a-d, F2a-d, F3a-c, F4, F5a, F7a-k, F8a, F9; none skipped), the
      verifier's probes p01b p02 p04 p05 p06 p07 p08 p09 on the tip (out/wp21a/reprobe)
- [x] S4 over 6 hash seeds x 6 fuzz seeds, default and --full: 12 of 12 rc 0
- [x] finding 1: the EQ residue found - the ledger's vine multiplier read at the beat's end while the heat falls:
      runs/wp21a/economy_heat_over_beat.patch (economy.py + a Z8 check in test_hollow_econz.py)
- [x] scratch merge with factory-next (f43b66c + tip): clean; the background suite there: plain 5 functional FAIL (B2, EQ
      x2, B4, D6), with the three patches 0 functional FAIL (B6 timing and the 20 s limit under load only)
- [x] 936dd25 the fuzz's S4: the twins share their luck (a real false failure at FUZZ_SEED=22), the hive's answer judged by
      audit F1(2) with its own proof; a FAIL (not PENDING) once the Cantor v2 is in the tree
- [x] 374e2dd the safety suite over 47 registered kinds (WP-31's stubs broke two of its checks on factory-next)
- [x] f1b4417, 80229a9 two merge conflicts with factory-next cleared (the cost check's wording, one docstring)
- [x] the holds suite's "slung behind" flake: holds.py differs from factory only in _alarm, _crown_off, _let_belief_go and
      crown_off_record (out/wp21a/probes/func_diff.py) - none of them on the sling's path: not this branch's
- [x] the five light suites red on their own time limits: the same CPU seconds and the same FAILs on factory (tools/cpu5.sh)
- [x] INTEG has all three hand-over patches (fp/integ e1d6db1); notes left in runs/integ and runs/wp21b
- [x] owncheck --base factory CLEAN (17 files), every commit signed, no .pyc
- [ ] heavy acceptance on the tip, one batch in one lane (tools/batch_heavy.sh tip), the background suite on fp/integ + tip last
- [ ] the merge with factory-next (ee36052): panel, safety, S4, framework2 (tools/bundle2.sh)
- [ ] the judge's and the cost checks' mutations on the committed text (muts_answer_final.json, muts_a3_full.json)
- [ ] report.md, repair_report.json
