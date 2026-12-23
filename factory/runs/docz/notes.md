# DOCZ notes (builder)
- Base: factory 3756b6c (fp/docz). Files: docs/hollow.md, docs/testing.md, docs/client.md, docs/README.md only.
- Merged on trunk (apply): wp01 (no delta), 02 (docs already in), 03, 04, 05, 06, 07, 08, 09, 10, 10b, 11, 12, 13(+20), 14 (tracked copy), 15 (scratch copy, with r2), 17(+b), 18, 19, econz.
- NOT merged (deltas must NOT be applied): wp14r2/r3, wp15r3, wp16, wp21a, wp22, wp24, wp25, wp26, wp27, v1img.
- Edit scripts: out/docz/e*.py (ed.py helper: every old text exactly once). Lint: out/docz/lint.py. Commit: out/docz/commit.sh <msgfile> <paths>.
## Checklist
- [x] WP-02 checked (all in)
- [x] WP-03, 04, 05+econz, 06, 07, 08, 09, 15, 17+econz: hollow.md, testing.md, client.md -> cff2924 (signed)
- [ ] WP-10, 10b, 11, 12
- [ ] WP-13/20, 14, 18, 19; WP-02's hand-off row (test_hollow_ufo); R-9 table check; README
- [ ] words suite + registry suite through hrun (queued: out/docz/light1.sh, logs/summary1.txt)
- [ ] owncheck, report.md, doc_delta.md, builder_report.json, StructuredOutput
