# WP-29 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

Branch `fp/wp29`. Builds on WP-05's delta (`runs/wp05/doc_delta.md`): apply that first - its row for
`tools/hollow_economy.py` (the skeleton) is replaced by 1b here.

## 1. `docs/testing.md`

### 1a. The suite table (anchor: `## The suite`, after WP-05's row for `python tests/test_hollow_economy.py`)

New row:

```
| `python tests/test_hollow_balance.py [--pages] [--slow]` | ~8 s of CPU | the factory's balance, short (tools/hollow_economy.py on the real registry; no world): three game days of a hive of every size, a labour and a harvest one, against the design's targets as far as their makers and users are live - no care debt older than a day, no stock over its cap, what is made is used, every deck's bank at half or more, every line at its mark (one no live kind makes: on its founding value, asked for by nobody), no body past its marks, no urgent move two hours late; a check excused by a fault that is written down has to prove it (the same hive without the fault is short of nothing); a short decline (nobody taken, a quarter gone) without a deadlock; the cascades of a jammed Stair, a heart cut down and a fight - on the kinds' registry rows until they are live - with the hive's held hours never over its untouched twin's; a hive broken on purpose told from a sound one, by the name of what broke; some forty planted numbers, each caught by its own check; the same arguments the same run; nothing written inside a repository; a matrix that goes on where it stopped. `--pages` prints every run's page, `--slow` adds the quick plan against the generator's whole one, the same run under other hash seeds and a wave's check |
```

### 1b. WP-05's row for `tools/hollow_economy.py` (the skeleton) - replace it by a section (anchor: a new `## The factory's balance` between `## Writing a test` and `## Looking at it`)

```
## The factory's balance

`tools/hollow_economy.py` runs a factory hive (generator v2) for game days without a world: founded by the game's own
manager with real women and crew, stepped by its own beat (the ledger, the Cantor's decisions, the moves, growth, the
missions, the logistics) as a hive nobody is near is, and read against the economy's targets
(docs/factory-design/design/economy_minds.md 10.2). A game day takes about a third of a second of CPU. It never writes
inside a repository.

    python3 -B tools/hollow_economy.py --size large --doctrine labor --days 30 --seed 3 --out <dir>
    python3 -B tools/hollow_economy.py --size small --doctrine labor --days 10 --scenario sabotage:stepmill:jam:5 --out <dir>
    python3 -B tools/hollow_economy.py --wave 1 --out <dir>            # a wave's whole check, a table; exits 1 when short
    python3 -B tools/hollow_economy.py --matrix --days 30 --out <dir>  # 3 sizes x 5 doctrines x 3 seeds, resumed

A run prints one screen: the hours as small bars (each deck's bank, the lines, the stocks with what was made, used and
spilled a game hour), the moves and why they were made, every machine that was wanted and stood empty with the gate that
kept the women out, the missions; then each check that is short with its number, its bound, the first moment it went
wrong and what stood behind it then; what went wrong first; and, when the same cell was run into that directory before,
what changed since. A star marks the checks that decide: under a wave's rule (until every kind is live) no dead end, no
care debt over a day, no deck dark, no body past its marks, no deadlock, the step's size; the full targets once every
kind is live (`--rule` chooses). Beside the page: a JSON (every check with its value and pass or fail) and a CSV (a row
a game hour).

**To tune a number**: run the cell, change the number in the kind's `kspec` row, run it again with the same `--out`, read
the last line. `--as-live KINDS` (or `wave1`, `all`) takes kinds that are not live yet as live by their registry rows
alone, so a wave's balance can be seen before its devices are written; the page says that it is not the game as it is.

**The scenarios** (`--scenario`, or `all`): `decline` (nobody taken, a quarter of the women gone), `surge` (founded at 60 %),
`blackout:3` (deck 3's bank emptied), `no_heart`, `sabotage:<kind>:<effect>:<day>`, `wounds` (the hive's fighters mend for a
day). Each pulls its lever through the game's own code and is read for the cascade it must show (`S.*`) and against its
twin, the same hive with the same dice and no lever: its planned held hours and every woman's own must not rise above
the twin's. One whose kind is not live is skipped and says so.
```

## 2. `docs/hollow.md`

### 2a. The Debugging subsection (anchor: `### Debugging`, at its end)

```
The factory's economy out of sight - which decks run dark, which machine stands empty and which gate kept the women out,
what a changed number does over thirty days - is read with `tools/hollow_economy.py` (testing.md, "The factory's
balance").
```

## 3. `docs/README.md`

No change (testing.md is listed already).

## 4. Notes for the closers (not docs)

* `runs/wp29/findings.md` holds what the harness says about the economy today, by cause, with the numbers.
* A wave's closer: `tools/hollow_economy.py --wave N --out <scratch>/wave` after the merge; the same before the wave is
  written: `--wave N --as-live waveN`. WP-Z1: `--matrix --days 30`, then `--matrix --scenarios all --days 10`.
* The test's two excuses (`known` in tests/test_hollow_balance.py) go when alloc's gates see an unwatched body and
  background.io_moves stops counting the moves under way: delete `known`, `without_the_faults` and `sec_known` then (they
  excuse nothing by themselves once the faults are gone; the file prints "nothing was excused by a known fault").
