# WP-15 Logistics v2 - verifier verdict: FAIL (1 boundary, 1 bug, 5 minor)

Verifier worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp15 (detached at fp/wp15 604632a;
base f66bdc4). Base worktree for comparisons: .claude/worktrees/v-wp15-base (f66bdc4). Both removed after the run;
fp/wp15 untouched (still 604632a). Structured verdict: runs/wp15/verdict.json. Probes and extra mutations:
/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp15/verify/. Logs: runs/wp15-v/logs/ (base: runs/wp15-vbase/logs/).

## What was checked (all rerun by the verifier through hrun as wp15-v)

* The post-pause reruns first, on 604632a: tests/test_hollow.py rc 0, ALL OK, 105 checks, 130 s; tests/test_hollow_creative.py
  rc 0, 85 checks, 35 s.
* 12 commits (ca5c4ed..604632a) read in full: 12/12 signed (gpgsig), 12/12 end with the two attribution lines;
  owncheck --base f66bdc4: CLEAN (2 files, both in allow.txt); git merge-tree with factory 5cd005b: clean (tree 6637c93).
* v1 paths: every removed line of the base file is replaced only by a v2 branch or WP-02's hand-off (watch_r, sweeps);
  a v1 hive has no "r" -> watch radius 96 and the 60 m sweep as before. No real hive is v2 yet (nobody calls
  economy.init_eco outside the stand-ins), so the world suites run the v1 paths with the hand-off geometry.
* Light suites on 604632a: test_hollow_logistics rc 0 (86 ok, 0.35 s), test_hollow_economy, hivetwin --self-test,
  test_hollow_words, test_hollow_registry - all rc 0. The same five on the would-be merged tree (6637c93): all rc 0.
* tests/test_hive_v1_pin.py rc 0 (34 pinned digests); E11 (v1 beat) inside test_hollow_economy rc 0; tools/hollow_economy.py
  --size small --doctrine labor --days 1 on the merged tree rc 0.
* World suites on 604632a: test_hollow_body_devices rc 0 (25 s); test_hollow_aliens: see the end.
* The builder's 19 mutations rerun: 19/19 caught. The verifier's 18 more (verify/vmutate.py): 10 caught, 8 not.
* Probes: the D3 gate (probe_d3.py, probe_d3_full.py), stale offers (probe_mirror.py P-C), reconcile by identity and the
  router race (P-A, P-B: correct), far-away writes (P-D: none, correct), the capsule burst (P-G), junk saves
  (probe_junk.py), a save and reload mid-session (probe_reload.py: capsules land once, nothing booked twice, no alarm).
* Content: every new string read (docstrings, the log line "Goods are missing from the vaults of %s.", stat keys, the
  doc delta). "strips" names manager.strip (carried items, never clothes); nothing sexual, reproductive, wet or harmful.

## Findings

1. BOUNDARY (audit D3, MUST; decisions boundary 6) - a vault take can loot the lumen care reserve.
   logistics.py `_debit()` falls back to `ECO.draw(hive, res, more, care=True)` for whatever is not above the reserve,
   and the chest the player holds open is never rewritten (or any chest between two 5-s passes), so cells offered above
   the reserve can be taken after a dark deck's care has drawn the battery under it. Evidence:
   verify/probe_d3_full.py - reserve 7.20 cells, chest 1 showed 32 cells (a full lumen_cell stack), held open while care
   drew the battery to 6.70, every shown cell taken -> battery 0.00 (the whole reserve looted, no debt booked);
   probe_d3.py - 3 shown, open: 6.70 -> 3.70; not open, a care draw inside the 5-s window: 0.5 cell of the reserve.
   The suite's D3 check ("every shown cell taken: the battery never goes under the care reserve") covers only the static
   case. D3 requires: only care may draw on the reserve; lumen loot only above it. Builder's deviation 12 accepts this.
   Fix: for every stock with a reserve (lumen, salt, haem, gel, water) never debit under `reserve_of` on a reconcile
   (a non-care draw only; count what could not be debited, e.g. eco["stats"]["looted_short"]); and stop stale offers:
   when a chest (the open one included: close it for the player or rewrite it and resend the container) shows more of
   a stock than is free, take the excess back at the next pass - or drop lumen from VAULT_LAYOUT (2.8's layout has no
   lumen; integration 3.6 lists no vault as a lumen_cell source). Add a check: chest open + care drains under the
   reserve + every shown cell taken -> battery >= min(before, reserve).

2. BUG (conservation) - the same stale offer duplicates goods of stocks without a reserve. verify/probe_mirror.py P-C:
   chest 1 open showing 10 plates, the hive draws 9 meanwhile (repairs, growth), the player takes all 10 -> the stock is
   debited 1: 9 plates made from nothing. Repeatable (close, reopen, wait), up to a stack per stock key (gems, plates,
   silk ...) per open session - "nothing teleports or is faked" is broken for the player's loot.
   Fix: as in 1 - a chest never keeps offering more than the stock holds (rewrite or close the open chest when it does);
   a test that holds a chest open across a consumer draw.

3. MINOR (test gaps; the code is right today) - verify/vmutate.py mutations the suite does not catch: V1 reconcile debits
   the hoard by key instead of identity; V8 no `_unroute` (router-moved goods taken twice); V13 a product taken from a
   hoard chest debits its stock; V15 the mirror runs far from the Vault Hall (the "then nothing" assertion cannot fail:
   no stock changes while far); V18 the open chest not reconciled; also V11 (a healing poison as medicine), V14 (kept
   stacks free for the router), V17 (a care debt on stones). Probes P-A, P-B, P-D show the current code right on V1, V8,
   V15. Fix: one check each for V1, V8, V13, V15 (change a stock while far, step the passes, expect 0 writes), V18.

4. MINOR (junk save robustness, against the report's claim "absurd counts clamped") - `_clean` does not bound
   eco.logi.gems_q / geodes_q; `_mix` trims one stone per loop: gems_q {gem_ruby: 1e7} costs 2.1 s, 1e300 never ends
   (stock_items, mirror, take: the game thread hangs). `hoard_add` with a huge n appends one stack at a time before the
   Q_MAX trim (n = 1e9: hang and memory). verify/probe_junk.py. Fix: clamp mix counts to UNITS_MAX in `_clean`, trim
   `_mix` by subtraction, clamp n in hoard_add (and append at most Q_MAX stacks).

5. MINOR (design deviation not listed) - a gem taken from a person (owner/from identity) is classed "product" and banked
   into S["gems"]; ECONOMY 2.8 lists gems with the valuables the hoard keeps as the Masks' bait (O-4: the bait leaves
   with its identity). Deviation 7 names only "the hive's own products". Fix: a gem that carries an owner/from identity
   is bait; one without is the hive's product (or list the choice as a deviation for WP-22).

6. MINOR (visible transport) - after a pneuma outage the backlog leaves in one beat: 200 crates and 200 simultaneous
   hollow_capsule fx from one Spine station (P-G). One Throatway carries one capsule a trip (5-20 s); suggest at most
   one capsule (fx) per station per TRIP_S, the rest waiting at the gullet (they are in the pipeline).

7. MINOR (performance) - for a gen-2 hive (with or without a ledger) Logistics.step runs ents.near once per belt line and
   once per gullet every tick (5 full scans and sorts of every item entity, plus sweeps() recomputing each line's box):
   verify/probe_steptime.py, 300 item entities: 0.624 ms a step vs 0.173 ms on the base (v1 hive unchanged: 0.185 vs
   0.201). Fix: compute the sweeps once per hive (they are static), and collect candidates in one pass over the item
   entities (a cheap AABB test per sweep, no sort).

## test_hollow_aliens.py (not this package's reds)
| run | FAILs |
|---|---|
| 604632a, random hash seed | section 2 x3 (a Keeper's order: cradle, order done, tether), section 10 x1 (a Keeper fed the pen) |
| 604632a, PYTHONHASHSEED=11 | section 2 x3, section 10 x2 (she is held again; a Keeper fed the pen) |
| 604632a, PYTHONHASHSEED=23 | section 2 x3, section 5 x3 (a screech, a Sentinel fights, strikes at the player) |
| f66bdc4 base, PYTHONHASHSEED=11 | section 2 x3 |
| f66bdc4 base, PYTHONHASHSEED=23 | section 2 x3 |

Section 2 fails on the base too (pre-existing). Section 5 is the coordinator's known red (seed 777 section 5, WP-23).
Section 10's two checks fail without WP-15's code in earlier logs ("FAIL a Keeper fed the pen": runs/wp02, wp08-v, wp13;
"FAIL and she is held again": wp02, wp13). The suite is not deterministic under a fixed hash seed (the founding pool,
wall-clock budgets). No hive in that world is v2 (no ledger), so logistics runs only its v1 paths there; the hand-off
geometry moves only item entities lying on belt or gullet blocks, nowhere near the pens, the Sentinels or the order's
route. Not attributed to WP-15. One plausible indirect effect is timing: finding 7 (the step costs ~0.45 ms more a tick
for a gen-2 hive). Recommend the wave gate compare this suite on the merged tip over a few seeds after finding 7.

## Not this package's / noted
* Watched hives: TRAY_H, the Drones' stairs and sort run only out of sight until WP-23's chores (deviation 5, handed off).
* economy.needs counts only trays (pipeline() handed to the closer/Z1); beat2-driven tools must call H.logi.beat (WP-29).
