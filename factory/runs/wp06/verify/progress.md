# WP-06 verifier progress (survives container restarts)
- worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp06 (detached at fp/wp06 06c5c3b)
- step 1 (reading plan/decisions/audit/integration/economy 5.x): done
- step 2: commits all signed (7/7 gpgsig), trailers ok, owncheck CLEAN (3 files), merges clean into factory 2fd10a5
- step 3: read alloc.py fully. Suspicions to probe:
  S1 tagged swap appointment by kind -> incoming placed at a FREE place, outgoing not moved (F1(2) hole?)
  S2 rosters(): shift_targets(snap) ignores rosters' now arg (tags/cap/day computed at snap['now'] or 0)
  S3 rosters(): moves get via=None when budget spent (contract: None = stays where she is)
  S4 reading() ignores ledger confidence c (F-10 for ledger.* readings e.g. hb/titre)
  S5 place_one 'returned' -> doctrine's own kinds (capacity kinds may be work/draw kinds) - F2?
  S6 re-assignment ignores stops / gate
  S7 A12 worst case with rosters cut (shift kinds wanted) + relaxation
  S8 appointment swap nid==swap (self renew while tagged)
- step 4: suites green via hrun wp06-v (cantor2 --pure x6 seeds 0 FAIL, A12 CPU med 2.11-2.29 ms; registry 0 FAIL; words 0 FAIL)
- step 5: probes.py run (log runs/wp06-v/logs/032344_1050_probes.log). CONFIRMED:
  P1 place_one 'returned'/'freed' -> stepmill (crowned) in labor, orrery in harvest (F2!) - docstring says niche
  P2 tagged swap appt by kind -> incoming to FREE place, outgoing stays (F1(2)); swap==self -> new session
  P3 rosters(now=T) w/ snapshot lacking now -> targets uncapped (3 vs last 1) while tagged (F1(2))
  P4 rosters budget spent -> via None on to sleep/to work moves (contract)
  P5 F-10: ledger readings (hb/titre...) ignore confidence c; uncertain reading wins the orrery draw
  P6 re-assignment ignores stops (minor)
  P7 minor in niche w/o dev id not let go (minor)
- step 6: A12 probes (a12_probe.py): builder case 2.05-2.95 ms (one round 3.07); builder_rested (same snapshot, weighed women pass gates) 3.05-3.17 ms OVER;
  harsh (all 60 pass, no somnarium) 4.1-4.3 ms OVER even at budget 12; harsh+somnarium b24 3.7-3.8 OVER. Profile: base_fits/apt_value/hist dominate.
- step 7: probes2/3: Q1 appointment moves woman out of active session before min_h; Q2 appointment pulls roster worker mid-shift;
  Q3 renewal in place of finished Lung (design-sanctioned stay; note); Q4 F2 live-registry test vacuous; Q6 view short docstring;
  Q7 junk raises: allocate(None) l.1574, ask=3 l.1491, roster group None l.1951, unhashable nid l.999, appt kind list l.1613
- step 8: own mutations (mutate_v.py, out/wp06-v/mut): SURVIVED v06 apt floor in base_fits, v07 shift kinds via needs while rosters run,
  v09 stay factor, v13 exits skip full gate, v14 appointments skip full gate, v15 rosters working group not rested-checked,
  v17 renewal at a stopped device (only A12 timing flake caught), v18 move cost, v19 reserve initial check. (v16, v20 equivalent)
- step 9: builder's 23 mutations re-run in my scratch (out/wp06-v/mutb): all CAUGHT. Merged tree (factory 8214747 + wp06, --no-commit): cantor2, registry, words, economy all rc=0. Scratch merged worktree removed.
- step 10: writing verdict.md / verdict.json (FAIL)
- step 11: probes4 R1/R2/R3: _done_to applies the first exit's destinations without its condition -> memory/echo/cradle done -> doctrine work kinds (draw in harvest, galvanic/stepmill shift+crowned in labor outside rosters), no want/threshold/reserve; tagged -> no rest fallback (stays past end_t). log 033759_7765_probes4.log
- step 12: verdict.md written (15 findings: 3 boundary, 4 bug, 8 minor); next verdict.json + StructuredOutput, then remove v-wp06 worktree
- step 13: verdict.json written; v-wp06 worktree removed; fp/wp06 untouched (06c5c3b)
