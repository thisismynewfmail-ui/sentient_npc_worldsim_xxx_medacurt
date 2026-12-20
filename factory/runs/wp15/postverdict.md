# WP-15 Logistics v2 - post-merge re-verification: FAIL (0 boundary, 0 bug, 5 minor)

Re-verifier (not the builder, verifier or repairer). Trunk `factory` at 380301b (contains the merge 683a3f2 = 5468239 +
fp/wp15 4390672; `sentient/hollow/logistics.py` and `tests/test_hollow_logistics.py` on the trunk are byte-identical
to 4390672, nothing touched them after the merge). Fresh detached worktree
`/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp15` (removed at the end). Every run through
`hrun wp15-rv`; logs under `runs/wp15-rv/logs/`; my probes under `out/wp15-rv/probes/`, notes `out/wp15-rv/notes.md`.

**Bottom line.** Every one of the first verdict's seven findings is fixed as asked: the D3 boundary holds
(no vault take ever debits a care reserve, fuzzed hard), stale offers are taken back (at once when a stock falls), the
test gaps, junk saves, the bait rule, the capsule burst and the step cost are all fixed, and the 50 mutations are all
red on the trunk. What is still wrong is smaller and mostly about the conservation residual the coordinator asked me
to judge: the repair says the only window for goods made from nothing is "one tick", but a care-reserve **rise**
leaves a stale lumen offer for up to 5 s (closable inside logistics.py); the one-tick race itself can be hit
repeatedly by a scripted client under the wiring the game will have, and nobody owns closing it; `_show_open`
broadcasts the container window to every connection; two of the repair's own guards are untested; a junk tile record
wedges the mirror (pre-existing). No content boundary is touched.

## 1. Mechanical gates

* Repair commits d9e9d1f and 4390672 read in full: only the two allowed files; both carry a `gpgsig` header and end
  with the two attribution lines. Merge 683a3f2: only the two files (2988+/16-), no `.pyc`, attribution lines.
* The trunk worktree stays clean after every run (no `.pyc`, no tool output).
* Test diff 604632a..4390672: 23 lines removed, all rewritten for the new behaviour (one capsule of 3 crates instead
  of 3 capsules, the deck-3 fx 13 s for its remaining ride, the ruby now bait); no coverage dropped, 23 checks added.

## 2. The first verdict's findings, one by one (re-run on the trunk)

| # | first finding | re-run of the verifier's probe / the repairer's proof on 380301b | attacked from another side | verdict |
|---|---|---|---|---|
| 1 | BOUNDARY D3: a vault take loots the care reserve | probe_d3_full: battery 6.70 -> 6.70 (was 0.00); probe_d3: 0.00 cells from the reserve in all three cases; suite's D3 race + ticked checks green | **RV2 fuzz**: 300 seeds x 400 random ops - care draws (into debts), non-care draws, banking, more women in care kinds (reserve rises), chests opened / closed / reopened, takes, gifts, take-and-shut in one tick, open-another-and-take in one tick, JSON save/restore of hive and tiles with a fresh `Logistics` mid-offer, 5-s passes. Invariant per logistics step: every reserved stock (lumen, salt, haem, gel, water) after >= min(before, reserve), no care debt grows: **0 violations** (log 100724_5752). Code read: every take path (`_book` -> `_debit`, `_unroute`, `take()`, a broken vault) goes through `economy.draw(..., care=False)`, which never reaches under `reserve_of` and gives nothing while a debt stands. | **fixed at the root** |
| 2 | BUG: stale offers duplicate goods | P-C still prints "9 made from nothing" (zero-tick model, counted short); the suite's ticked P-C, fallen stock, gift-once, take-and-shut checks green; probe_gift_twice "ok" | stock falls are caught the next tick (fuzz: no short from a draw except in the very tick); **but a reserve rise is not** - see finding A; the one-tick race is repeatable by a client - see finding B | fixed as asked (taken back at the next pass, falls at once); residual wider than claimed (A, B) |
| 3 | MINOR: 8 of 18 verifier mutations not caught | repair/mutate2.py on the trunk: **50 of 50 red** (log 095945_2160); sections.py 0 FAIL | my 10 new mutations (rv7_mutate.py): 5 red, 5 not; two of the five are the repair's own guards - finding D | the 8 gaps fixed; new gaps in the repair's guards (D) |
| 4 | MINOR: junk saves hang | probe_junk: every case 0.000 s; `_level` closed form = the old loop on 30000 random mixes with ties (my rv6, log 101412_9107) | a junk **tile** record (`tile["mir"]`, saved with the world) still wedges the mirror - finding E (pre-existing) | fixed for eco.logi and the hoard |
| 5 | MINOR: a person's gem banked as a product | `klass({gem_ruby, owner, from})` == "bait"; router keeps the raid's ruby | hive-made stones (frame, cocoon, loom) carry no owner/from, so they stay products (sec_journey green); the "from"-only half of the rule is untested - finding D | fixed |
| 6 | MINOR: 200 capsules + 200 fx in one beat | P-G: 1 capsule, 1 fx | **RV4/RV8**: beats of 1, 10, 60, 600, 1200 s and a game day, watched and not: no two rides of a deck overlap, no arrival before its eta, at most one fx a deck a beat (a watched 400-s beat sends 0: nothing still riding), crates a beat <= 200, a JSON reload mid-ride and a clock set back cause no burst | fixed (one observation below) |
| 7 | MINOR: gen-2 step x3.6 | probe_steptime: gen-2 0.047 ms, v1 0.162 ms | **RV10**: a v2 hive at the Vault Hall with a chest open, a full hoard (400 stacks), 300 entities and a shown stock drawn every second (the at-once mirror each second): mean 0.104 ms, p99 0.80 ms | fixed |

## 3. The coordinator's focus

1. **D3 as a hard boundary - holds.** Chests held open, closed and reopened, takes in the tick of a care draw, a
   care debt standing, a save/restore mid-offer (the in-memory marks gone: the first tick near the hall re-runs the
   mirror), several connections (they all act on the one player and the one `p.open`; every take is booked by the
   mirror's diff) - nothing reaches a reserve. A take that outruns the offer is counted in `looted_short`, never
   debited from care.
2. **Conservation - the residual is real, wider than the repair says, and repeatable under the coming wiring.**
   * *The one-tick race* (a draw after `logi.step`, a take in the next tick's inbox) cannot be closed cleanly inside
     logistics.py: logistics runs before the manager's beat in the tick and the inbox runs before both; the only
     in-file options are taking the excess back out of the player's pocket or registering a post-beat hook into
     `session.subsystems` - both hacks. It closes cleanly by the tick order (WP-30, which wires the v2 beat: settle
     the economy before `logi.step`, or call the at-once check right after the beat). Repeatable? **Yes, by an
     automated client**: RV9 (open-take-shut every tick, the beat's draw landing after `logi.step` on the 5-s pass
     tick, consumption above production) made **259 plates from nothing in 105 races over 600 s**; with the phases
     apart, or a human taking now and then, none. Future panel loot verbs that draw the same stocks
     (`economy.take_loot`, D-waves) race a vault take inside one inbox batch, which no tick order closes. No package
     owns any of this - finding B.
   * *A care-reserve rise* (a woman put into a care kind, a care device repaired or grown) is not the one-tick race
     and IS closable in logistics.py - finding A.
3. **`_show_open` - right for one player in the steady state, wrong otherwise** (finding C): it sends the window to
   every websocket client; a second in-game tab that never opened the chest pops a ContainerWindow (game.js:254), and
   closing it sends `close`, which clears the one server-side `p.open` behind the first tab (its window goes inert);
   a rewrite racing the player's own `close` re-pops the window just closed.
4. **The goods post's closed form and the backlog cap - correct in time** (no overlapping rides, no early
   arrivals, fx only for a capsule still riding, <= 200 crates a beat, reload and clock-back safe). Observation, not
   a finding: on a long beat (fast travel, a load) the post draws pneuma for all its launches at the beat's end
   value and deck 2 goes first, so deck 2's catch-up takes the line's whole headroom (176 crates from 1.0 to 0.3)
   and deck 3 gets no capsule in that beat (out of sight its crates fall to the Drones' stairs); launches are also
   back-dated to the beat's start for goods that waited for pneuma. Goods are delayed a beat, never lost or made.

## 4. Findings

**A. MINOR (conservation; the repair's claim) - a care-reserve rise leaves a stale lumen offer for up to 5 s.**
`_dropped()` watches only stock levels and new debts; `_mark()` records stock levels, not what a non-care hand may
take. When the reserve rises (`economy.care_reserve` follows occupancy and devices) without a draw, chest 1 - the
open one included - goes on offering cells that are now under the reserve until the next 5-second pass. A take then
is debited only above the new reserve (D3 holds) and the rest is counted in `looted_short`: goods made from nothing.
Evidence: `out/wp15-rv/probes/rv1_reserve_rise.py` (log 100338_4210): reserve 2.40 -> 7.20 (four more women in
berths/cradles), battery 8.00 untouched; the open chest still shows 5 cells after 1, 10 and 90 ticks; the 5 taken ->
debited 0.80, looted_short 4.20. RV2's fuzz: every goods-from-nothing it found (5.07 cells over 300 seeds) came from
this window and none from anything else. The repair's report/docstrings ("the window is one tick", "no chest ever
offers what the hive no longer holds") are wrong for every shown stock with a reserve (lumen today - on the
trunk's kinds only lumen and water have a non-zero reserve, and water is not shown; salt and haem the same way once
care kinds draw them). Fix (logistics.py only): mark and compare `_free(hive, r)` (stock above its reserve, 0 under a
debt) instead of the bare level - or the reserve beside it - and run the mirror when it falls (care_reserve is
O(devices), 0.08 ms for 79: compute it once a tick or on the manager's beat); a check: a reserve rise with chest 1
open -> written over at the next tick, the take debited in full, `looted_short` 0; correct the docstrings.

**B. MINOR (hand-off missing) - the one-tick race is repeatable by a scripted client and has no owner.** See 3.2.
Evidence: `out/wp15-rv/probes/rv9_spam_race.py` (log 101612_10934): 259 plates from nothing in 105 races / 600 s
(aligned phase, consumption above production), 0 when misaligned or for a human cadence. The repair's note points at
economy.py (WP-05, closed); report.md's hand-off list and doc_delta.md name no one. Fix: a hand-off to WP-30 (run
the v2 economy beat before `logi.step` in `HollowManager.step`, or call the at-once check - e.g. a
`Logistics.after_beat(hive)` wrapping `_dropped`/`mirror` - right after `_hive_beat`), and to the D-waves whose loot
verbs draw a stock a vault chest shows (show that stock net of what the panel can take, or book vault takes at take
time through an interact hook for hive containers - WP-30); a test that fails while the beat runs after
`logi.step`.

**C. MINOR (UI, multi-connection) - `_show_open` sends the container window to every client.** Evidence:
`out/wp15-rv/probes/rv3_show_open.py` (log 100935_6950): the window went to `tabA`, to a joined `tabB` that never
opened the chest and to a menu tab, and again while tab A's `close` was still in the inbox; game.js:254 opens a new
ContainerWindow when none is open; interact's own refreshes (`inv_op`) go to the acting connection only. Fix: send to
the connection that holds the window - interact has to remember it (`p.open` carries no connection: a hand-off to
interact.py's owner); inside logistics at least skip connections that have not joined (`conn["player"]`).

**D. MINOR (test gaps in the repair's own guards).** `out/wp15-rv/probes/rv7_mutate.py` (log 101451_9320), not
caught: RM1 `if eta > now` -> `if True` in `_post` (an fx for every capsule of a long beat - finding 6's burst comes
back on a watched long beat and nothing fails; the code is right today, RV8: 1/1/0 fx for 8/60/400-s beats); RM10 a
stone with only a `from` is a product again (half of finding 5's rule untested: every check gives the stone an
owner too). Also not caught, no action needed: RM2 (the new-debt branch of `_dropped` is redundant with the level
fall), RM3 (the gem mix trimmed by what was taken rather than debited), RM6 (`_show_open` to one client: the stub has
one). Fix: a watched long-beat check (at most one fx a deck, `dur` = the rest of the ride) and a from-only stone check.

**E. MINOR (robustness, pre-existing - the builder's `_mir_of` / `_unsig`, which the repair did not touch).** A
vault tile's own record
`tile["mir"]` (saved with the world) holding an entry whose sig is not JSON, or is JSON but not a dict (`[1, 2]`,
`"str"`, `null`), makes `mirror()` raise every time (`_unsig` -> JSONDecodeError / TypeError); the record is never
repaired, `_mark` never runs, so `_dropped` stays true and the mirror is retried (and fails) every tick near the
Vault Hall: no chest is written again and takes from the chests after it are never booked. Evidence:
`out/wp15-rv/probes/rv5_junk_tile.py` (log 101334_8920). Fix: `_mir_of` keeps only entries whose sig parses to a
dict with a string `k` (a bad record is treated as not written: its contents become the hive's), and `_book`
guards `_unsig`.

## 5. Suites on the trunk (hrun wp15-rv)

| suite | result |
|---|---|
| tests/test_hollow_logistics.py | rc 0, ALL OK, 109 checks, 0.47-0.57 s - 4 runs (default, PYTHONHASHSEED 1, 77, 4242) |
| tests/test_hollow.py (heavy) | rc 0, ALL OK, 105 checks, 192 s (log 095901_1674) |
| tests/test_hollow_creative.py (heavy) | rc 0, all checks passed, 85 checks, 41 s (log 100218_3488) |
| test_hollow_economy, test_hollow_words, test_hollow_registry, test_hive_v1_pin, test_hollow_background, hivetwin --self-test, tools/hollow_economy.py --size small --doctrine labor --days 1 | rc 0 each |
| repair/mutate2.py (50 guard mutations) | 50 of 50 red |
| tests/test_hollow_aliens.py (heavy, PYTHONHASHSEED 11; not in the acceptance - compared with the known reds) | rc 1: 82 ok, 3 FAIL, all section 2 (the Keeper's cradle order: "she is in the cradle at the end", "the order is done with", "off the tether once put in") - the three reds the first verifier saw on the pre-WP-15 base f66bdc4 and that wp21a-v, wp24 and wp14-r2 logs show on the trunk today; no logistics path is involved (no hive in that world has a ledger). Not this package's (log 101808_12163) |

## 6. Content boundaries

Nothing in the package concerns people. Every string read (docstrings, the log line, stat keys, doc_delta): nothing
sexual or reproductive, nothing about pregnancy, birth or offspring (the new Dec 19 rule), no clothing (manager.strip
keeps `cloth:` items out of the hoard), nothing wet, no gore, no harm; the goods capsule carries crates (`nid` None).
No player verb is added; vault takes never reach a care reserve (above).
