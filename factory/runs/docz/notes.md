# DOCZ notes (builder)
- Base: factory 3756b6c (fp/docz). Files: docs/hollow.md, docs/testing.md, docs/client.md, docs/README.md only.
- Merged on trunk (apply): wp01 (no delta), 02 (docs already in), 03, 04, 05, 06, 07, 08, 09, 10, 10b, 11, 12, 13(+20), 14 (tracked copy), 15 (scratch copy, with r2), 17(+b), 18, 19, econz.
- NOT merged (deltas must NOT be applied): wp14r2/r3, wp15r3, wp16, wp21a, wp22, wp24, wp25, wp26, wp27, v1img.
- Edit scripts: out/docz/e*.py (ed.py helper: every old text exactly once). Lint: out/docz/lint.py. Commit: out/docz/commit.sh <msgfile> <paths>.
## Checklist (updated 09:55)
- [x] commits, all signed: cff2924, ed66190, d9b3b77, 08d3878, 1b267d3, 17a9ecc (6) on fp/docz; worktree clean
- [x] every delta checked sentence by sentence (out/docz/cover.py, cover2.py); names checked (idents.py, quals.py); vertex table = the biomech suite's print
- [x] R-9's three conditions hold (kinds table = 14 SPECS keys, hold.k covers the poses, 32 modes)
- [x] words rc=0 (094108 log), registry only 2 wall-clock reds under load (094131 log; everyone's runs at that time the same)
- [x] owncheck CLEAN (4 files); factory still 3756b6c
- [ ] light2.sh (quick suites whose rows I wrote): out/docz/light2.out, logs in runs/docz/logs - check the rows' numbers against their prints
- [ ] report.md, doc_delta.md, builder_report.json, then StructuredOutput ONCE
