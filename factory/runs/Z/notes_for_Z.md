# What is routed to the integration wave (coordinator, Dec 23; read with plan.md section 3)

## Z1 economy and Cantor tuning
- `economy.mult` applies a fault's x0.5 INSIDE its 0.6..1.4 clamp: a faulted device makes 60 %, not half. Apply it after the clamp; then test_hollow_growth U2 asserts x0.5 (wp16 verify).
- Decks 1 and 2 relit "through the trunk" an hour after deck 3 stood lit get bank 0.1 out of nowhere: a hive without generation cycles dark -> lit -> dark; let the trunk charge the bank from real supply (wp05 report).
- The lumen cap (40 + 20 a String) is never checked against `care_reserve()` (wp05); a large hive may not fit.
- Residual zero-tick race: a take in the tick of a draw is counted in eco.stats.looted_short (wp15); closes only if draw knows the offer.
- Hoarseness divisor of the Lexicon and the Murmur: CONTROLS 0.06, ECONOMY's rate 0.08: pegged "At the limit" at the hive's own rate; 0.08 reads 1.0 like the Organ (wp04 report). Both languages + parity test.
- A `comfort` field of the KindSpec replaces `economy.COMFORT_KINDS` (wp05).
- O-1 serum, O-2 tune numbers, O-6 bowl/hold/phrase/tap/service cadence, D3's N, D7's fades, F1(2), F1(6), A12 on 47 kinds: plan Z1.
- Each device package's own numbers for tuning: grep "Z1" in runs/d*/ and farm/d*/ (report.md, needs.md).
- (d6-lexicon, d6-mirrorhands, d3-*) studies' decay constants: `kits` chose them: check against 30-day runs.
## Z2 full-world tests
- Known load-sensitive timings: B6's 120 s remote beat (12.96 ms > 12 once under load), test_hollow_registry's R-11: measure in the timed lane, CPU time.
- 777 / 4242 seeds of test_hollow_aliens, the display stand's browser half (memory), test_hollow_capsule_place (main's own).
## Z3 performance
- The settle 0.94 ms against 0.4 (econz deviation 1); B6 on real large v2 hives with 33 kinds live, three hives within 400 blocks, the player inside one (how: runs/wp17/report.md "B6 again later").
- The monitor alone over CONTROLS 6.5's 0.1 ms on multi-place kinds: 0.090 / 0.171 / 0.440 ms for 1 / 3 / 10 places (wp11).
- The ledger window's releases and dark-deck moves do record I/O outside background.io's per-beat cap (econz): accept as a recorded exception or budget it.
- `economy.put` / `cap_of` outside a scope: one O(N) pass (~30 us at 600 devices).
- drover's `Vals` (lazy panel values): a general base class if more kinds need it.
- Halls (WP-33): the busiest hall with its machines, women, units and architecture together: draws, triangles, script ms, the programs <= 32.
## Z4 pictures
- Every kind in its real hall with WP-33's architecture and mood (not in the gallery's empty room), day / low power / dead; the seat pads (`pads`), hands and feet at contact points (`clip`), the v1 kinds beside the new ones (one family).
## Z5 docs
- runs/docz/doc_delta.md (what must change when things are wired, texts for other files, stale words_allow entries), every runs/*/doc_delta.md not applied yet.
- Corrections of the committed designs found by builders: layout.md censer z 37 -> 33; CLIENT frames (6.17 bloom's body yaw against layout's blocks, others: grep "CLIENT" in farm/*/needs.md); CONTROLS 4.1.5 names a tab `hearing` the engine does not have; CLIENT 6.5 strikes every 0.6 s, fx.js sounds every 0.45 s.
- A page for the owner: how to see and test every device in ten minutes each (F6: found a hive, where each kind stands, what to try, what to expect), with pictures; README's kinds count; PAUSED.md removed.
- (farm/d3-tally) CLIENT 6.2: the Tally's drum at z 1.1, r 0.85 stands 0.45 m in the count-room's wall (`tally_room` ends 1.5 m behind the anchor): built at z 0.42.
