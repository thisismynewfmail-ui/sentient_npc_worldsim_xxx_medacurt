# WP-06 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

Branch `fp/wp06` (repaired after the verification; the text below describes the repaired behaviour). Two targets: `docs/hollow.md` (the Files table, a subsection after WP-05's ledger
subsection) and `docs/testing.md` (one row of the suite table). Apply after WP-05's delta (its rows and subsection are
this delta's anchors; if WP-05's delta is not applied yet, use the fallback anchors given).

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, after WP-05's row for `beat2.py`; fallback: after the row for `logistics.py`)

New row:

```
| `alloc.py` | the Cantor v2's pure parts for v2 hives: the need vector, the wants, a woman's fit, the bounded allocation, the shift rosters, the first place, the movers' budget, the Cantor's view, the hive's answers to resistance (economy_minds.md 5) |
```

### 1b. A new subsection (anchor: under `## Server internals`, after WP-05's `### The factory's ledger (economy.py, beat2.py) - v2 hives`; fallback: after `### The Cantor and missions (cantor.py)`)

```
### The Cantor v2's allocator (alloc.py) - v2 hives

The Cantor of a v2 hive decides from a snapshot: its women (med, live body in the world, feelings, ledger and notes,
where they are and what they are doing), its devices and their free places, the hive's levels (or the need vector), the
attribution tags and the hive's own care-critical droughts (economy.py), the shift clock and rosters, the movers it has.
alloc.py is pure - no world, no clock, no global random: the same snapshot and the Cantor's seeded rng give the same
moves, in whatever order the snapshot lists them. Kinds come from the registry (kindspec, their gen-2 fields).

* The need vector (`need_vector`) - stocks against their targets with what is in the pipeline, a debt 1.0; power per
  deck and its anticipation; torque by day; sap, water (doubled under 0.25), pneuma, rhythm, flow (1.0 with an empty
  heart), charge, heat, nerve and calm per deck, light, reach, and the knowledge the hive lacks.
* The wants (`wants`) - a kind wants what it makes at the need (a by-product at 0.6), times its doctrine weight; the
  doctrine's own kinds keep 0.3 while their product is under 90 % of its cap. Labour on a shift is the rosters' while a
  Somnarium runs the clock; recovery, holding, fixtures, transit and the Maw are never wanted.
* A woman's fit (`fit`) - gate x aptitude x history x stay x move. The gate: an adult woman (target_ok, checked at
  every pick), the kind's entry rule, her body past none of its own stops, no bar, no roster (the off group may take a
  light pass: a grading, a wash, a walk - never a draw), no appointment, not moved for a need within 2 game hours, not
  in a session. Aptitudes come from the ledger: a grade or a reading (a blood deficit, a titre, a marrow) whose entry's
  confidence is under 0.5 (the Carousel's calibration dials lower it), or an entry older than 3 game days (2 in an
  archive hive), reads as the population mean - an uncertain reading never routes her anywhere. The kind's history and the hive's answers (below) lower
  it; her best kind raises it x1.15; her own finished session's kind x1.15 (she is renewed where she is rather than
  moved for a small gain); the walk costs 0.05 to another hall, 0.12 to another deck (0.25 while the capsules coast).
* One decision (`allocate`, every 30 clock s) - the floor's asks first (prio 3: the recovery kinds treating the failing
  vital, her deck first, whatever the movers have left), then the exit rules (a working destination only if she passes
  its full gate, never a shift kind while the rosters run, and rest last: an exit always has somewhere to go), the
  appointments (the full gate; never out of a session before its minimum; a roster's woman only for an off-shift light
  pass; a swap is one in for one out - she takes the outgoing woman's own place and the outgoing woman goes to rest in
  the same decision), a woman out of a stopped device to another of its kind (her session's end kept; past one of the
  kind's own stops, or barred from it, she goes to rest instead), then the needs: the best want x fit pair first, a
  kind's want x0.85 after each woman, nothing under 0.08, within the movers' budget (a free Keeper a move, a Carillon
  call for up to six hushed women, six moves out of the world). Before a new draw the free recovery places must cover
  the draws ending within 4 game hours, or the draws' wants are x0.3. A finished session no need takes goes to rest
  (a niche or a bed no harsher than her kind) - never on to work.
* Care-critical droughts (water under 0.25, a deck in RELEASE or FAILED, a care debt older than a day) relax a kind's
  entry to its own stops, apt floored at 0.3 - only for the hive's own droughts, never while an attribution tag lasts,
  never below rested-lite (energy 0.5, strain 0.4, no draw within a game day), never for a woman of a roster's sleeping
  group, and never for the Inmost Heart: a replacement heart always passes the full gate.
* While an attribution tag lasts (the player's effect window) the hive adds no woman and no held hour: no new session
  and no renewal, a stopped device's women only moved to another of its kind with their session's end, an appointment
  only as a swap (into the outgoing woman's own place, she moved out to rest in the same decision, both moves paid or
  neither), exits and finished sessions only to rest, recovery or holding, newcomers to holding, the rosters rotating
  their own groups at most at last shift's count.
* The shift clock (`rosters`, `shift_targets`) - three shifts a hive day, changing at 00:00, 08:00 and 16:00 (the game
  clock's day begins at 06:00); last shift's workers to a Somnarium bed (holding when the beds are full), this shift's
  group to the line, cut to the line's target or filled from the pool by fit; the shift's orders go out with the
  mover each needs and wait for it. With no Somnarium, or its clock cut, labour is staffed as wants.
* The hive's answers to resistance (`ANSWERS`): a strike, an opened String, a lie, a flaw, a scream, a restless hall
  lower her fit for that kind; collusion bars the Lattice for 3 game days; a defiant pair is never paired again; a
  falter makes the hive trust her ledger less; a screaming relay, a restless murmurer and a parted pair are sent to
  rest - a rest kind no harsher than the kind she leaves. Never a harsher kind, a longer session or a crown
  (`check_answers` proves it from the registry's exposure profiles). A woman caught after an escape, or freed and
  taken back, goes to rest (`place_one`): a niche, or a bed no harsher than her last place - never to work, a draw or
  a crown.
* The view (`view`) - the top needs, each deck's power and band, its kinds staffed and short, its Keepers, the shift and
  the queue, for the Nexus, Tally and Somnarium panels.
```

## 2. `docs/testing.md`

### 2a. The suite table (anchor: `## The suite`, after WP-05's row for `test_hollow_economy.py`; fallback: after the row for `test_hollow_registry.py`, or at the end of the Hollow rows)

New row:

```
| `python tests/test_hollow_cantor2.py [--pure] [seed]` | ~2 s | the Cantor v2's allocator (alloc.py), no world (`--pure`: the world-free sections - today all of them): every formula of the need vector; the wants with the doctrine weights and the identity floor; the gates - a woman of 17.9 years and a man are never given a place in any kind by any path, the entry rules, the kinds' own stops, bars, rosters, appointments, the 2-game-hour rule; the greedy allocation (x0.85 a pick down to 0.08, the movers' budget, renewal in place, the floor's asks and the exits first, re-assignment with the session's end kept); the recovery reserve; care-critical relaxation and its bounds (the hive's own droughts only, never while a tag lasts, never below rested-lite, never the sleeping shift, never the Heart); the shift change and every line's target on the game clock; the notes' answers and the ledger's confidence; no woman and no held hour added while an attribution tag lasts; every answer gentler than the kind it answers (the registry test, the deleted crowned labour refused); the compiled gates equal to kindspec.test on 10,000 seeded cases; determinism and purity; junk snapshots read as defaults (a seeded junk fuzz); a decision at 60 candidates x 47 kinds (tests/data/registry47_model.json) within 3 ms on the worst case - every weighed woman through her gates, 24 moves, without and with a Somnarium - judged on the median of 5 rounds' medians (CPU time) |
```
