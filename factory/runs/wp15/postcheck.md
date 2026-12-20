# WP-15 Logistics v2 - check of the post-merge fix (fp/wp15-r2): FAIL (0 boundary, 0 bug, 4 minor)

Checker (not the builder, verifier, repairer, re-verifier or fixer). Branch `fp/wp15-r2` at 283076d (7 commits on the
trunk's 380301b), checked in a fresh detached worktree `.claude/worktrees/cf-wp15`; a detached worktree at 380301b
(`cf-wp15-base`) for before/after comparisons; a scratch merge of fp/wp15-r2 into the moved trunk tip 1a6ce4f
(`cf-wp15-mx`, never committed). All three removed at the end. Every run through `hrun wp15-cf` (logs
`runs/wp15-cf/logs/`); probes, mutation harnesses and notes under `out/wp15-rv/check/`.

**Bottom line.** Every one of the re-verifier's five findings is fixed, and at the root where WP-15's two files allow:
A (a risen care reserve) is caught at the next tick for the chest the player holds open and at the first tick of one
just opened; B (the one-tick race) is closed for every stock inside logistics.py by a deferred debit (owed, paid out of
free goods before the stock is offered again) - nothing made from nothing under my own 300-seed fuzz, with a ledger
check at every full mirror, not only at the end; C sends the window only to joined connections and to the opener once
interact records it (the rest is interact.py's, which no package owns - handed off); D's two guards are now tested;
E's junk records never wedge the mirror and are not banked twice. D3 holds as a hard boundary under every attack I
made (0 violations in 900 fuzzed seeds across three fuzzes). Acceptance is green on the branch and on the merged tree.
What fails is smaller and new: the fix's own accumulation guard for what is owed is untested (its regression makes
goods from nothing again), the offer-based marks re-run the mirror every tick when a chest cannot be written
(a regression against the trunk in an edge case), the documented hoard-identity residual is wider than the docstring
and the report say and after_beat does not close all of it, and the owed junk-save filter lets a save drain the
hive's reach and faces. No content boundary is touched.

## 1. Mechanical gates

* `git log factory..fp/wp15-r2`: 8ec02f3 (E), 10a9456 (D), 292e519 (A), 6764f5c (B), 42a5aaa (C), 47a2816 (mix check),
  283076d (suite header) - every commit read in full (messages and diffs). Merge base 380301b.
* Signatures: every commit carries an SSH `gpgsig`. `ssh-keygen` is not on this machine (git shows N/B for every commit,
  the merged ones included), so I verified the Ed25519 signatures directly (`out/wp15-rv/check/tools/sshsig_verify.py`,
  namespace git): all 7 valid, all by the same key as the merged repair 4390672 and the merge 683a3f2.
* Attribution: both lines (Co-Authored-By, Claude-Session) end every message.
* owncheck (`--base factory --head fp/wp15-r2 --allow runs/wp15/allow.txt`): CLEAN, 2 files
  (`sentient/hollow/logistics.py` +230/-61, `tests/test_hollow_logistics.py` +366/-5); no `.pyc`; worktree clean after
  every run.
* Merge into the current trunk tip 1a6ce4f (econz merged after the fix branched): `git merge --no-commit --no-ff`
  clean, only the two files.
* Tests not weakened: the only removed test lines are the `Interact` stub's (clients were bare strings `"conn"`, now
  `{"id", "player"}` dicts as `app.connect` makes them; `ia.sent == ["conn"]` became `ia.sent == [1]`) - equivalent.
  `check(` call sites 110 -> 127; the suite runs 126 checks (was 109).

## 2. The re-verifier's findings, one by one

| # | finding | its probe re-run on 283076d | attacked from another side | verdict |
|---|---|---|---|---|
| A | a risen care reserve leaves chest 1 offering cells under it for up to 5 s | rv1 (log 111941_12563): open chest - after the rise 0 cells offered at 1, 10, 90 ticks, conserved (trunk: 5 offered, 0.80 debited, 4.20 short). Its closed rows unchanged by design (a take from a chest never held open at a tick is booked at the pass): pf_rv1_closed (112134_13376) - 0.80 debited, 4.2 owed, paid +2/+2/+0.2 as cells charge above the reserve, battery never under it | my fuzz cf2 adds a salt reserve (a stand-in care kind eating salt), reserves that FALL (a woman taken out, a care device broken) as well as rise (one mended, more women), a fractional battery: after every tick with a vault held open no stock chest offers more than floor(_free) at the current reserve - 0 stale offers in 300 x 400 ops (log 113020_19036); same on the merged tree (econz's device table: occupancy read live) | **fixed at the root** |
| B | the one-tick race repeatable by a scripted client, owned by nobody | rv9 (112053_12989): 12.4 plates outran (was 259.3); pf_rv9_owed (112132_13354): made from nothing 0.0 in all four set-ups, looted_short 12.4 = looted_paid 12.4, with after_beat nothing outran | cf2: the race in the game's tick order (a non-care or care draw, or a reserve rise, then takes from the open chest before the next step) at random, plus closed-chest batch takes, gifts, JSON save/restore with a fresh Logistics mid-offer, beats with the clock moving and set back, after_beat at random - at every explicit full mirror: player's net take == what logistics took out + what is owed (- gifts spilled), 0 gaps; after a production tail everything owed is paid except salt held by its cap 10 against a reserve of 9-12 (never offered meanwhile, so bounded); the most owed at once never above one chest's stack; rv2 (re-verifier, 300 seeds): nothing short (was 5.07 lumen). Residuals: findings 1 and 3 below | **fixed** (stronger than asked: closed inside logistics.py; after_beat + the WP-30 world-test hand-off written) |
| C | _show_open sends the window to every client | rv3 itself crashes now (its `T.Interact` stub records ids); my full port cf3 (113107_19479): unnamed -> tab A and tab B, the menu socket skipped; p.open naming tab A -> tab A alone. pf_rv3_show_open agrees | real app: `app.connect` makes `{"ws","id","joined","player": None}`, `session._m_join` sets `conn["player"] = player.id` - a single joined tab gets the refresh as before. Still open by design: a second joined tab and a rewrite racing the player's own close (needs interact.py to record the opener; no plan package lists interact.py - grep plan.md) | **fixed as far as WP-15's files reach**, hand-off precise |
| D | two repair guards untested (RM1, RM10) | rv7 (112057_13190): RM1, RM10 red (and RM5-RM8); RM2/3/4/9 lines moved - ported by the fixer, red | the fixer's 28 (pf_mutate: PE1-5, PD1-2, PA1-3, PB1-8, PC1-3, PX-*) 28/28 red (113625_21870); the repair's mutate2 46/46 applicable red (113701_22048) | **fixed** |
| E | a junk tile record wedges the mirror (pre-existing) | rv5 (111942_12609): every case "mirror ok; record fixed; chest 1 shows 15 plates" | pf_e_unwritten confirms the fixer's deviation (a record read as never written banks the chest's goods twice: 10 -> 20); `_sig_item` requires the canonical form, so a junk sig cannot be booked as an item (sec_junk_tile's 19 cases) | **fixed** (deviation justified) |

## 3. The coordinator's focus

1. **D3 - holds as a hard boundary.** Every take path debits through `ECO.draw(..., care=False)` bounded by `_free`
   (above the current reserve, nothing in a care debt, net of what is owed); what is owed is paid by the same non-care
   draw (`_settle`), so never under a reserve and never in a debt. Attacked with chests held open, closed and reopened,
   closed-chest batch takes, takes in the tick of a care draw and of a reserve rise, care debts standing, reserves
   falling and rising, a salt reserve beside lumen's, after_beat at random, JSON save/restore with a fresh Logistics
   mid-offer: rv2 300 seeds, cf2 300 seeds lure off + 300 lure on, 50 seeds on the merged tree - **0 D3 violations,
   no care debt grew in a logistics op**. Several connections act on the one player and one p.open: no new path.
2. **Conservation.** For stocks the residual is closed inside logistics.py as an eventual invariant: a race is
   still possible (the beat's draw after the step, a closed-chest batch take booked at the pass), but what it outran is
   owed and paid out of free goods before the stock is offered again, so a scripted client gains at most one chest's
   offer per stock at a time, repaid from production (never from a reserve). Repeatable exploitation: no - cf2's
   ledger balances at every full mirror. What is not closed: hoard things by identity (finding 3) and one untested
   guard the closure rests on (finding 1).
3. **_show_open**: right now for one tab; a menu socket no longer gets a window; a second joined tab still does until
   interact.py records the opener (hand-off, which logistics already honours).
4. **The goods post's closed form and the backlog cap**: untouched by the fix; rv4 (112055_13126) and rv8
   (111942_12636) unchanged - no overlapping rides, no early arrival, at most one fx a deck a beat (8/60/400-s watched
   beats: 1/1/0 fx), <= 200 crates a beat, reload and clock-back safe; the new sec_post check guards it.

## 4. Findings

**1. MINOR (test gap in the fix's own guards) - that what is owed accumulates is untested.** `_debit` adds a second
shortfall to what a stock already owes (`ow[res] = round(min(UNITS_MAX, _fin(ow.get(res)) + short), 6)`, logistics.py
488). That path is live: one booking debits each item sig separately, so a race on two gem keys in chest 0 (or a late-
booked closed-chest take while a race is owed, or `_unroute` beside a stock take) makes two shortfalls on one stock.
Mutation MC10 (overwrite instead of add) leaves `tests/test_hollow_logistics.py` green, and it makes goods from
nothing again: cf7 (log 113506_21459) - a race on two gem keys: taken 10, debited 2, owed 5 instead of 8 -> 3 stones
from nothing; a scripted client on chest 0: 1 from nothing (fixed code: 0 and 0). Lesser gaps of the same kind, the
code right today: MC14 (`_settle` stops at the first stock it cannot pay - lumen stuck under its reserve then blocks
plates' repayment), MC4 (after_beat with the cheap form - a reserve rise in the beat not caught before the next
tick's takes), MC11 (marks only chests 0-1 - chest 3's salt never caught at once). Mutation run cf6 (113314_20263):
14 new mutations, 5 red; MC2/MC3/MC5/MC9 are equivalent or benign, MC6 a pre-existing guard with no caller. Fix: a
check that a race on two gem keys booked in one pass owes the sum (8) and nothing is made from nothing; a check with
two stocks owed, one stuck under its reserve, the other paid; an after_beat check after a reserve rise.

**2. MINOR (regression against the trunk, edge case: robustness and step cost) - the at-once mirror re-runs every
tick when a chest cannot be written over.** `_mark` (1694-1704) counts the offer of every stock chest from
`lg["shown"][i]`, also a chest the mirror could not read this pass (its chunk not loaded: `mirror` skips it and keeps
its old record; a junk plan's `None` vault cell). When the stock then falls under that stale offer, `_dropped` stays
true and the mirror runs every tick near the Vault Hall without being able to change anything. cf4 (logs
114202_24019 / 114202_24041): 101 mirror runs in 100 ticks, 0.25-0.37 ms a step on the branch (0.11-0.14 ms on the
merged tree), against 2 runs and 0.01-0.02 ms on the trunk 380301b (its marks were levels, re-marked at each run).
Reach: the session keeps at least 10 chunks round the player (`unload_far(..., max(10, view + 4))`) and MIRROR_R is
96, so in play only transiently (chunks still loading after a load or fast travel) or with a junk plan. Fix: mark only
chests read in this pass (skip a None cell and an unloaded chunk) - or drop an unread chest's offer from the marks.

**3. MINOR (documented residual understated; dormant) - the hoard-identity double has a window up to the next 5-s
pass, and after_beat does not close it.** The docstring (logistics.py 55-58) and the post-fix report say a hoard thing
by identity is gone twice only when another hand takes it "in the tick a chest still offers it" and that after_beat
closes it for the beat's takes. A take from a chest never held open at a tick (open, take, shut within one batch of
messages - a scripted client) is not read until the next pass (`_open_changed` reads only the held / last-held chest),
so a lure's `take(hive, "bait")` (or a beat's) of the same thing any time before the pass hands it out twice, after_beat
or not. cf5 (log 113040_19164): interactive - a duplicate without after_beat, none with it (as claimed); scripted batch
- a duplicate for a lure 0, 1, 20, 60 and 98 ticks later, with and without after_beat; only a 5-s pass before the lure
prevents it. cf2 with the lure on (300 seeds): 224 lure takes of a thing a chest still showed, the hoard's identity
ledger off at 1101 check points, the stock ledger untouched; with the lure off, 0. No caller of `take("bait")` / `take(<item>)` exists on the merged trunk (grep), so nothing is
duplicated today. Fix: say so in the docstring, report and hand-off (the interact hook that books vault takes at take
time closes both; after_beat alone closes only the held-chest case); an in-file option is reading every vault chest
against its record each tick near the hall (measured 0.26 ms a tick for 8 chests, 114 stacks) or every few ticks.

**4. MINOR (junk-save robustness, new with `owed`) - the owed filter admits counters logistics never owes.** `_clean`
keeps `owed` for any `K.STOCKS` key (logistics.py 240-241), which includes `faces`, `reach`, `crowns`, `hoard` and
`towndust`; `_debit` only ever owes the shown stocks, the products' stocks, money, food, tools and medicine. A junk or
hand-edited save's `eco.logi.owed = {"reach": 0.5, "faces": 3}` is paid at the next logistics beat out of the hive's
own counters: reach 0.8 -> 0.3, faces 5 -> 2, the crowns' stock too (cf8, log 114347_25190; `_settle` -> `ECO.draw` ->
`_take` on HIVE_COUNTERS).
The suite's junk-owed check covers NaN, negative, huge, unknown and string values only. Fix: keep owed only for keys a
take can owe (the PRODUCT stocks plus gems, geodes, money, food, tools, medicine) and add `reach`/`faces` to the
junk-save check.

## 5. Suites (hrun wp15-cf)

| suite | where | result |
|---|---|---|
| tests/test_hollow_logistics.py x4 (default, PYTHONHASHSEED 1, 77, 4242) | branch | rc 0, ALL OK, 126 checks each (111904_12157, 111905_12179, 111906_12208, 111907_12232) |
| tests/test_hollow.py (heavy) | branch | rc 0, ALL OK, 105 checks, 162 s (111917_12301) |
| tests/test_hollow_creative.py (heavy) | branch | rc 0, all checks passed, 85 checks, 46 s (112558_15371) |
| test_hollow_economy, test_hollow_words, test_hollow_registry, test_hive_v1_pin, hivetwin --self-test, tools/hollow_economy.py --size small --doctrine labor --days 1 | branch | rc 0 each: 112, 19, 360, 1 (34 digests), 11 ok; the harness ran (113855..113929) |
| test_hollow_background | branch | first run 1 FAIL - B6's remote-tier mean 6.33 ms over its 6 ms guard while other agents' heavy suites ran; background.py is untouched and does not use logistics; rerun ALL OK (113955_23126); trunk base ALL OK (114012_23216) - a timing flake, not this package's |
| test_hollow_logistics, test_hollow_economy, test_hollow_words, test_hollow_econz | merged (1a6ce4f + fp/wp15-r2) | rc 0 each: 126, 112, 19, 41 ok (113156..113204) |
| tests/test_hollow.py, tests/test_hollow_creative.py (heavy) | merged | rc 0: test_hollow ALL OK 105 checks (156 s), creative all checks passed 85 checks (38 s) (log 114044_23556) |

Probes: rv1, rv4, rv5, rv7, rv8, rv9, rv10 (rv10: 0.161 ms mean, p99 0.97 ms with a vault held open); pf_rv1_closed,
pf_rv3_show_open, pf_rv9_owed, pf_e_unwritten, pf_step_cost (branch 0.111/0.150 ms closed/held at 79 devices,
0.115/0.272 at 316; trunk 0.141/0.104 and 0.166/0.112; merged 0.122/0.117 and 0.111/0.130); my cf2 (fuzz), cf3
(_show_open), cf4 (unreadable chest), cf5 (hoard window), cf6 (14 mutations), cf7 (gem owed guards), cf8 (junk owed).

## 6. Content boundaries

The fix adds no player-facing text (docstrings, a stat key `looted_paid`, test messages); a scan of every added line
finds nothing sexual or reproductive, nothing about pregnancy, birth or offspring, no clothing, nothing wet, no gore,
no harm; test_hollow_words green on the branch and the merged tree. No player verb is added; vault takes and the
repayment of what is owed never reach a care reserve (above).
