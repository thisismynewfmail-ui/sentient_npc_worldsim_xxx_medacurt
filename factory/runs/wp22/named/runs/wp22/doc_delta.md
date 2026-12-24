# WP-22 doc delta (plan 4.6) - for the I-D closer; nothing here is applied by the builder (updated by the repair)

Branch `fp/wp22`. Targets: `docs/hollow.md` (the Files table row of `cantor.py`, a subsection after WP-06's allocator
subsection) and `docs/testing.md` (the row of `tests/test_hollow_cantor2.py`). Apply after WP-05's and WP-06's deltas
(their subsections are the anchors; the fallback anchors are given).

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, the row for `cantor.py`)

Old row text (the cantor.py row as it stands), replace its description with:

```
| `cantor.py` | the hive's will: v1 hives' stock rotation, staffing and missions (frozen, R-11), and the Cantor v2 for factory hives - the snapshot, the special allocations, orders v2, pending moves through the background, missions v2, the hive's notes on each woman, the Heart's stop and handover, the view and the verdict (economy_minds.md 5) |
```

### 1b. A new subsection (anchor: under `## Server internals`, after WP-06's `### The Cantor v2's allocator (alloc.py) - v2 hives`; fallback: after `### The Cantor and missions (cantor.py)`)

```
### The Cantor v2 (cantor.py) - v2 hives

`cantor.decide` dispatches on the generator: a factory hive with its ledger (generator 2, `hive["eco"]`) is decided by
the Cantor v2; every other hive - v1 hives, and a generator-2 hive founded before its ledger exists - keeps the v1
decisions above, unchanged. A decision every 30 clock s near (40 s at the far and remote cadences; beat2):

1. Housekeeping: the hive's notes, the Cantor's own record (`eco["cantor"]`: the moves it made, the asks waiting, the
   prep seats' next devices, the Hearts, each woman's last draw, the shift's waiting moves, the last view) and the
   orders for Keepers are kept honest - stale after a game day, or 2 game hours at prio 2 and above, unless a Keeper is
   on it; a woman docked in a capsule past 1 game hour has her decision re-opened (audit F3).  A move standing for her
   (an order for a Keeper, a pending move) is kept: only a strictly higher priority replaces it - the same move is never
   made again at the next decision.
2. The snapshot alloc.py reads: every woman the hive holds in a device or a pen (never a loose one, the gallery's or
   one in transit), her med, live body and feelings in the world, ledger, notes, ties; her session's end (the
   framework's `end_t`, else her put time plus the kind's `cap_h`); her draw clock (`med.draw_t`, or the Cantor's own
   record of her last draw - a move into or out of a draw kind and every decision that sees her in one - kept apart
   from its other moves and dropped only when she leaves the hive, whichever is later); the move standing for her (its
   priority and device); the time since the last decision (a row's roll is a chance a 30-s step, scaled to that time:
   the same chance a game hour at 30, 40 or 120 s); the devices' free places (the background's reservations count; none on a
   dark deck); the need vector - the ledger's own (`economy.needs`) with the goods in transit (`logistics.pipeline`:
   trays, belts, gullets, capsules) and the sessions scheduled (a primed woman's titre x 3 serum, a mobilising woman's
   bloom) lowering a stock's need, a planned launch raising the charge's; the movers (free Keepers in the world, the
   Carillon's call, the background's `io_moves`); the attribution tags and the hive's own droughts.
   Also the pens with room on a lit deck, the exits already due, and - out of the world - how far it looks ahead: a
   session that ends before the next decision or shortly after it counts as over, and her move lands at its end.
3. The shift change (rosters, while a Somnarium runs the clock): the new roster's moves join one waiting list
   (`eco["cantor"]["shq"]`), served at this and every later decision behind the exits and the appointments and before
   the needs, each woman read again as she is by then.  A worker who finds her seat still taken waits for it; a pair
   goes together or not at all; "to sleep" entries outlive the shift.  Then the special allocations as appointments:
   * the Heart - 1 game hour before its woman's cap (or when she is failing, eased or done) the next heart is chosen,
     best nerve x calm x rested, through the Heart's one gate (`alloc.heart_fit`: the full gate of audit F1(3) - rested,
     fed, warm, a known nerve of 0.5, held two game days - and the Heart row's own entry; never relaxed, never by the
     one-by-one allocation, never an exit's destination), kept and carried out by the same gate; out of the world,
     where her body is unseen, the row's body clauses give way to the full gate's out-of-world reading (her strain, not
     failing, a place that feeds and warms her) - so an unwatched hive's Heart is refilled too. She sits a Consoler's
     prep seat first (its own gate: the Consoler's entry is for the frantic), then the handover: one in for one out,
     the outgoing woman to rest - out of the world in turn, the next heart's move once the Heart is empty - the
     handover's time stamped on the Heart's own record (`proc.handover_t`), where the economy's flow reads its 0.25 idle
     for 60 clock s; a handover under way is never planned again. Nobody through the gate: the Heart stays empty, its
     flow idles at 0.1, the heat it delivers falls and the heat main's consumers run on the comfort lamps (economy.py,
     2.6);
   * a heart cut down without the Cantor's order (the player's release, a rescue, the floor's hard mark): every unit in
     the world freezes 3 s, the Cantor decides x1.2 slower for 1 game hour, the Heart idles at flow 0.1 until a new
     heart beats (`heart_flow`), a Sentinel is posted at the column when the alarm is at 0.6 - and the new heart is
     chosen at the next decision, through the same gate. A departure the Cantor ordered itself - the handover, her
     row's exit, the floor's soft ask, her session's end - is never a stop;
   * the Twin Yoke's pairs from ties (a tie of 0.5 or kin, never a parted pair, by bond x mean tone; both at one beam
     or neither); a pair defiant together 1 game hour of a shift is parted for good (noted both ways, both to rest);
   * the Fever Thorn's press at her titre's peak +- 12 game hours; the Root Bloom's tonic plan (the best marrow grade
     among the eligible, while fewer women mobilise than the bed cycles of the next 3 days) and the collection 48 game
     hours after; the Consoler's frantic (fear 0.6 in the world near an alcove; back to her device after); the
     Grading Carousel's newcomers, then the stalest ledgers.
4. `alloc.allocate` - an appointment defers the woman's exits rather than dropping them: when it cannot be carried
   out her exit takes her, so a booking never holds her past her session; a prep seat's next device that would refuse
   her lapses - and the moves carried out: in the world an order for a Keeper (`hive["orders"]`: prio - a higher one
   replaces a lower one -, `fb` the fallback kinds of her exit, `after` a prep seat's next device, `call` for a hushed
   woman the Carillon calls); out of the world a pending move through the background (`background.move`: an ETA from
   her legs, the slot reserved) - never an instant put.  Every exit leads somewhere: its own destinations, the places of
   recovery for what wore her out, rest, any holding kind, and when all are full a pen on a lit deck (never for a
   failing woman), under a player's tag too (audit F1(2)).  An exit that came due stays due until she has been moved,
   the longest due first; a mover is kept back for every finished session.  The Heart hands over only when the hive
   itself leads her out: the player's release, a rescue or a power cut is a stop, whatever order stands.
5. Missions v2: the v1 choices (seekers, the nearest quiet town, a night's raid, a Mask's lure) rolled per unit of
   time; the takings gap x (0.5 + 0.5 x fill), x0.7 while a roster has been short a game day, + a game day while a
   care debt is older than a day; a unit leaves with a serum dose when the stock holds one, else waits for the press up
   to a game day - or goes undosed when the mission's need is 0.6 and comes home blighted (mending x0.5); a launch is
   planned at noon for dusk and spends 0.6 of the spire's charge (none without it); a lure takes a valuable from the
   hoard as bait, with its identity, and 2-6 coins (the town records nothing; a lure that never leaves gives both
   back); a false sum fails the next taking.

The hive's notes on each woman (`hive["notes"][nid]`, 5.11's twelve keys) only lower her fit for a kind, bar a kind
for days, part a pair or send her to rest - never a harsher kind, a longer session or a crown (audit F2); they go when
she leaves the hive. `cantor.note(hive, nid, key)` is how the devices report what the hive learns (the Lung's stutter
log, the String opened, a relay's scream, a lie found, a flaw traced); `cantor.cross_check` is the Lattice's check of a
sum (found: the colluders barred 3 game days; unfound: the next mission fails); `cantor.verdict(hive, nid)` is the
hive's verdict in fixed phrases (CONTROLS' "Read her"). `cantor.view(hive)` is the last decision's view for the Nexus,
Tally and Somnarium panels. `cantor.mend_rate(hive, unit)` / `cantor.mend(H, hive, unit, secs)` are how fast a wounded
unit mends and what it draws: x1.6 only on ichor the hive has no use for (above the level where it would want more -
its target or 90 % of its cap, whichever is lower, and its own ichor maker's identity floor; none while care is owed
ichor), x1.0 when it is short, nothing drawn then (x0.5 blighted) - so
wounds never raise the ichor need or the Bellows' want, and the ichor target never rises with wounds (audit F1(6),
PD-2's default).

The daily draw budget (audit D6): every draw kind's gate holds one draw a game day on `med.draw_t`, whatever its own
entry says - the frame, the Orrery, the Thorn's press, the Spinneret, the Bellows and the Bloom share one clock; until
the draw kinds stamp it, the Cantor's own draw record of her is that clock.
```

## 2. `docs/testing.md`

### 2a. The suite table (anchor: the row for `tests/test_hollow_cantor2.py`, WP-06's)

Replace its description with:

```
| `tests/test_hollow_cantor2.py` | light, ~3 s | the Cantor v2: alloc.py's pure sections (A1-A7, A11, A12 on the 47-kind model and the live registry, F-10, F1(2), F1(4), F2, audit 3.4, determinism), the special allocations (A8), bookings that defer exits, the Heart's one gate, rolls per unit of time, standing moves kept, the daily draw budget's chain (D6), the notes and the verdict; A12 times the decision as decide_v2 runs it (the special allocations and the allocation); then in a stand-in hive the dispatch, pending moves within io_moves, the heart stop and handover (no stop for a departure the Cantor ordered; out of the world in turn), orders v2 (A9), F3, missions v2 (A10), F1(6) (mending only on spare ichor), D6's draw record, the shift's waiting moves, a dropped lure's refund, a prep seat's plan spent. `--pure` runs the world-free sections only; `A12_SKIP=1` skips the timing (mutation runs only) |
```
