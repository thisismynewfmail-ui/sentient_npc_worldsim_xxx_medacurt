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
- [ ] acceptance suites through hrun (heavy: accept_heavy.sh; light: accept_light.sh)
- [ ] the holds suite's "slung behind" flake: same hash seeds on factory and the branch (holds_pairs.sh)
- [ ] owncheck --base factory, report.md, repair_report.json
