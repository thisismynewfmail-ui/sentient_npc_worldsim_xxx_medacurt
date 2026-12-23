# WP-21a repair, resumed (Dec 23) - my checklist

- [x] read coordinator_notes, resume_note, plan WP-21 / 0 / 4 / 5 / 9, decisions, verdict, builder report, report.md
- [ ] review commits 9d394fb, 5db55a6, c5b1c1b, 45707e2 against each finding
- [ ] fuzz S4: AttributeError economy._fail (the economy closer renamed it) - the suite is RED on the branch
- [ ] each finding's proof re-run (mutations F1..F9), seeds spread
- [ ] finding 1: background suite: what stays red without/with the two hand-over patches; the EQ residue
- [ ] scratch merge with factory-next / fp/wp22: which suites change
- [ ] acceptance suites through hrun
- [ ] owncheck --base factory, report.md, doc_delta.md, repair_report.json
