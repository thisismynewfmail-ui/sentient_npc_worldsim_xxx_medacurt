
### 2.10 The Cantor: what your row tells it

It reads LIVE rows only (compiled in `alloc.py:700-770`). A decision: exits first, then the special allocations, then the needs of 2.3, highest want first; a score under .08 moves nobody, nobody is moved twice in 2 gh for a need.

| field | meaning |
|---|---|
| `session.kind` | `session`, `pass`, `appointment`: staffed by need, one woman at a time; `shift`: by the rosters; `stay`, `hold`: never by need (care, waiting); `transit` |
| `cap_h` | her end, gh. Without it (a volume, a goal) nothing ends unless your `session_s` gives clock s; the plans count 12 gh |
| `min_h` | no need, appointment or re-assignment takes her out sooner; exits and the vital floor do |
| `cap_vol` | read by nobody but the validator: convert it in `session_s` |
| `entry` | the gate. A kind that draws (`med` with plasma, hb or plt `in` > 0) also gets `med.draw_h >= 24` by itself (`DRAW_RULE` alloc.py:145) |
| `stops` | any of these rules true: she is never put in, and is eased. **Your `tick` and `bg` must stop too** |
| `exit` | `[(rule, (kinds or "@wants", ...), why)]`, first true rule decides; its kinds are tried only when it holds. A finished session without a true exit goes to rest or a pen |
| `fit` | score = gate x product(1 - w + w x aptitude) x (1 - .35 x min(2, n)) for each `hist` note x 1.15 (her best kind, or where she sits) x (1 - the way: .05 same deck, .12 other deck, .25 with pneuma under .3). A grade the ledger does not know well reads as the mean |
| `recovery` | `{treats, prio, rates}`: lowest `prio` first for a failing vital; never staffed by need |
| `doctrine.wants` | want x 1.3 in that hive, a floor of .3 while its product is under .9 of the cap, and `shed` + 1 |

**What a rule can see** (`v_exit_ctx.py`): `med.*`, `notes.*`, `held_h`, `hive.*` always. Of the device only `id kind deck hall slots free on jam fault broken`: `dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.wear` read their defaults, so such an exit never fires. `ah.*` reads **0.0** out of the world (`<=` rules fire at once, `>=` never); `body.*` and `mind.*` clauses are False there in `entry` (being waived by `kits`). So: decide by `med.*`, or count with `CANTOR.note`.

### 2.11 The Cantor: what you call, and when

| call | when | effect |
|---|---|---|
| `CANTOR.note(hive, nid, key, n=1, now=now)` | once per real event, never per tick | `strike open collude falter lie flaw scream escape`, `restless_h` (n = hours), `best` (`kind=`), `defy_with` (`partner=`). Any other key returns None; keys outside `NOTE_KEYS` in her notes are deleted |
| the hive's answers (`alloc.ANSWERS` 203) | | strike: lung; open: galvanic; lie: lexicon (fit x .65 each); collude: no Lattice for 3 days; flaw: mindseye x .5; scream, restless_h: to rest at once; falter: carousel, trust x .8; defy_with: the pair parted. Never a harsher place |
| `CANTOR.parted(H, hive, a, b, now)` | Yoke: a pair defiant for 1 gh of a shift (or `proc.defy = {"pair", "s", "shift"}`) | never paired again, both to rest |
| `CANTOR.cross_check(H, hive, dev, colluders, now)` | Lattice: a sum is finished | found with .15 x n/6: each noted, the sum lost; else `false_sum` |
| `CANTOR.heart_released(hive, dev, nid, now)` | Heart: your `on_free` in a handover | flow .25 for 60 clock s |
| `CANTOR.heart_stop(H, hive, dev, nid, why="cut")` | Heart: cut down with NO handover (it also notices by itself at the next decision) | units freeze 3 s, flow .1, decisions 1.2 x slower for 1 gh |
| `CANTOR.heart_flow(hive, dev, now)` | to draw an empty Heart | .25, .1 or None |
| `CANTOR.ask` (`ask_v2` 1857) | never: the framework's | "failing:<vital>" takes her to recovery at once; "done" at the next decision |
| `med["draw_t"] = round(now, 1)` | every kind that draws, at each draw | the daily budget. **Nobody stamps it on the preview**; `fp/wp28` does it for all: then drop yours |

**Special allocations** (cantor.py:1309-1640) read these, so keep them exact: Thorn `med.dose` `{n, bar, peak, press}` (called at the titre's peak +- 12 gh, once a dose); Bloom `med.mob` `{n, bar, marrow}` (tonic .2 gh, collected at marrow .8, 48 gh later); Consoler (fear .6 in the world near a free alcove, back afterwards); Carousel (newcomers, then readings older than 3 days); Heart (next one chosen 1 gh before the cap; rested, fed, warm, nerve .5, held 2 days; never relaxed); Yoke pairs (a tie of .5 or kin, both rested).
**The end of a session**: `ah.end_t` in the world, `taken.end_t` out of it, always a clock time. It is only ever lowered (`devices.lower_end` 674). At the end `session_done` once, then the Cantor's move; no move within .5 gh: her restraints open and she is set down ("bound"; recovery kinds are exempt). A goal reached: lower her end to now, that is all; `exit_t` tells the panel when it will be. `Devices.new_session` is only for the kind's own next round.

### 2.12 Chores (`chores.py` on `fp/wp23`; `F/runs/wp23/interface.md`)

A row: `{"job", "caste": (...), "when": rule, "w", "dur" clock s, "needs": {res: n}, "fn", "unseen_h", "claim": "dev", "boost"}`. `w` from 1.2 brings a Wright from another deck; `unseen_h` = gh open before it happens out of sight (None: never), if one of the caste lives, nobody sits there in the way and the player is over 80 m away or on another deck.
- **You get for nothing** (gen 2): `repair` (clotsilk 1, plates 1; + 1 gem for dynamo galvanic ignition vigil orrery; + 1 silk for ganglion lattice mindseye mirrorhands memory vigil), `regrow` (bloom 1, clotsilk 2), `service` if the row has a sabotage verb or dials (every 48 gh, or found sabotage), `collect` if it has a `tray`. **You write rows for** `restart` and `unjam` (without them a stopped machine stays stopped) and your own jobs (`refill`, `turn`, `scrape`, `elute`, ...).
- `fn(self, H, hive, dev, by=None, ...)` does the effect and returns True; `chores.do` checks the hand first and spends `needs` after. **Never check `by`, never draw the needs yourself.** Goods it takes out are *returned* (`[items]` or `{"n": {res: x}, "q": [items]}`), not stored. An own `restart` or `service` method runs first, then `ECO.resume` or the service round (found alarm, `ECO.mend`).
- `needs` may name stocks, stored lines and `core` (a gem or a geode), not `hoard` (never met today; `kits`).
- `when` sees `dev.st.*`, `dev.tray`, `dev.jam`, `dev.fault`...; clauses on `med.*` or `ah.*` are asked of everyone in the machine. A broken machine has only `regrow` open. **Nothing may be open at birth.**
- The Censer's keeper breathes in it through a `breathe` row; Throatway and Carillon keep the names `send(H, hive, dev, slot, to, by)` and `play(H, hive, dev, pattern, by)`.

### 2.13 Growth, wear, doctrine, how many there are (`growth.py`, `hive2/table.py`)

- **Wear** a gh = (.3 + .7 x activity) x (1 + .5 x (1 - rhythm))/288, double on a deck dark for a day: about 12 working days to a fault. A fault halves `mx` (held at .6), is repaired unseen after 1 gh and breaks the machine after 2 days: its women are moved, `regrow` after 2 gh, half a day of work; `st`, `proc`, `up`, `wear` start new, so `st0` must be a sound machine. You write nothing.
- **Only live kinds grow** (the bottleneck's maker, `GROW` 0 = never): bloom 3, plates 6, silk 2, a core, a design (or x 1.5); 1 day; 4, 6, 8 a hive, 2 a kind. Bloom's cap is 2 until a bed adds 3.
- `BASE` (table.py:26) counts small/medium/large, `PLUS` by doctrine, `SLOTS2` (70) places: vigil 6/10/14; throatway 4/6/8; bellows, consoler 2/3/4; shelfward 2/4/6; somnarium 2/3/5; ganglion 3/3/5; orrery, thorn, palate 1/2/3; censer, spinneret, yoke 1/2/2; bloom orchard arbour galvanic lavage murmur mimic 1/1/2; the rest 1/1/1. A small hive has one of you: your failure is its shortage.

## 3. What the tests enforce

All with `cd $W && PYTHONDONTWRITEBYTECODE=1 python3 -B`; over a few seconds through `$F/plan/bin/hrun <your id> light 300 ...`.

| command | judges your kind by |
|---|---|
| `tests/test_hollow_kind.py --kind <key> --only U1,U2,U3,U5,U8,U9,OWN` (`fp/wp31r`) | U1 `st0` = the row's `st`; U2 med fields move at `in` a gh (.005 or 10 %) and no others; U3 two days at x 20; U5 goods counted home; U8 one 1200 s step = 1200 of 1 s (.01); U9 no record I/O before the end; OWN your `tests/kinds/<key>.py` |
| `tests/test_hollow_castes2.py --kind <key> --unit` (`fp/wp23`) | every chore: closed at a sound new machine, opens when true, player, nobody and strangers refused, missing goods spend nothing, closed afterwards, unseen only out of sight |
| `-c "import sys; sys.path.insert(0,'tests'); import test_hollow_economy as T; T.sec_e10(); sys.exit(bool(T.FAILS))"` | E10 over **all 47 rows**: known resources, everything eaten is made and everything made is used |
| `-c "...; import test_hollow_cantor2 as T; T.f2_answers(); T.a12_live(); ..."` | F2: no answer sends her to a harsher place; A12: a decision within 3 ms (1.2 now) with your row live |
| `tests/test_hollow_registry.py` | the row's strict form, one Kind a row |
| `tests/test_hollow_economy.py`, `_econz`, `_background`, `_logistics`, `_growth`, `_cantor2` whole | nothing of yours by name (fixed lists: `EQ_KINDS` background.py:548; growth U6: only live kinds grow; background 625 loops `devices.KINDS`): run them before the last gate |
| `tests/hivetwin.py --self-test`; in your file `hivetwin.check(H, hid, lever, secs)` or `bed.twin(halted=True)` | no sabotage, care act or stop leaves anyone in the hive worse off (plasma, strain, hoarse, hb, plt, tone .005; hush .01; held hours .05) |
| `tools/hollow_economy.py --size large --doctrine <one that wants you> --days 30 --seed 3 --out <outside the repo>` (`fp/wp29`) | the balance: your line or stock neither starves nor floods |

The equality tolerances to beat in your own file (EQ): over a day at 1, 20 and 120 s beats stocks 1 %, bank and lines .01 (remote .05), lumen .1 (1.0), her med .005 (.03). `test_hollow_economy` registers a stand-in under the real name `galvanic` (98): do not test that kind between `register_standins()` and `forget_standins()`.
There is no `--kind` in the economy, background, growth, logistics or Cantor suites (the plan names `test_hollow_cantor2.py --kind`; it does not exist).
