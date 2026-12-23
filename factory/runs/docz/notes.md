# DOCZ notes (builder)
- Base: factory 3756b6c (fp/docz). Files: docs/hollow.md, docs/testing.md, docs/client.md, docs/README.md only.
- Merged on trunk (apply): wp01 (no delta), 02 (docs already in), 03, 04, 05, 06, 07, 08, 09, 10, 10b, 11, 12, 13(+20), 14 (tracked copy), 15 (scratch copy, with r2), 17(+b), 18, 19, econz.
- NOT merged (deltas must NOT be applied): wp14r2/r3, wp15r3, wp16, wp21a, wp22, wp24, wp25, wp26, wp27, v1img.
- Edit scripts: out/docz/e*.py (ed.py helper: every old text exactly once). Lint: out/docz/lint.py. Commit: out/docz/commit.sh <msgfile> <paths>.
## Checklist (final, 10:20)
- [x] 13 commits on fp/docz, all signed, cff2924 to 31b4939; worktree clean; not pushed
- [x] every delta checked sentence by sentence (out/docz/cover.py, cover2.py); names checked (idents.py, quals.py); named constants (consts.py); vertex table = the biomech suite's print
- [x] the 33 rows of docs/testing.md this branch wrote or changed compared with the suites' prints or code (rows.py): two numbers corrected
- [x] R-9's three conditions hold (r9.py: kinds table = 14 SPECS keys, hold.k covers the poses, 32 modes)
- [x] words rc=0 on 8fdab6e (100124_11021 log); registry on 8fdab6e: only 2 wall-clock reds under load (101113_17983 log)
- [x] owncheck CLEAN (4 files); factory still 3756b6c
- [x] report.md, doc_delta.md, builder_report.json
- Not done: the generated tables (tools/hollow_docs.py is on no branch)
## Repair 1 (13:00)
- [x] both findings of the verdict confirmed in code and measured; fixed in 514c29c; the small notes in dc0a4d6
- [x] after the restart: words, econz, static, page_check --mutate green on dc0a4d6; registry red on its time limits only, base the same (repair/reg_ab.sh); owncheck CLEAN
- [x] report.md, doc_delta.md, repair_report.json
