# WP-03 doc delta (plan 4.6) - for the I-A closer (this package edits no shared doc)

Words checked against the content boundaries: nothing sexual, no nudity, adults only, no harm, neutral poses.

## 1. `docs/testing.md` - "## The suite", the table: a new row after the `test_hollow_lines.py` row

Old text: (none - insert a row)

New text:

```
| `python tests/test_hollow_registry.py [seed]` | ~1 s | the KindSpec registry (`sentient/hollow/kindspec.py`, its rows in `kspec/`), no world made: every row validates strictly (the validator refuses an unknown field, DSL path or op, resource, verb class, effect key, posture, a `conscious_floor` other than 0, a pose tuple that is not one a slot, a `place` or `counts` field - counts live in the generator's table); the 485 block ids of every world before the factory are pinned by name (`tests/data/block_ids_v1.json`) and the 14 anchors are the rows'; `compile_rule` gives `test`'s answer, with the same random draws, on 2,000 seeded rules; every effect key the canonical per-kind table writes is accepted; the 14 rows hold today's values (the registered kinds' attributes, the modules' rates, the minds' tables) but for the Echo Cistern, the Sorting Maw and the Memory Loom, whose description and touches are checked against the decisions instead, in both generators (the words each must name and the removed words none may; every touch a light pressure on the parts decided: the plate at the jaw line, the Maw's band and her hands, the filaments on her hair); the v1 decisions read through the registry equal a frozen copy of the v1 code (`tests/fixtures/cantor_v1.py`: the Cantor's exits, staffing, rested limits, first stations, favourites, the crown's order, the beat's makers, the castes' machine jobs) on thousands of seeded women, hives and devices; `tools/dump_kindspec.py` writes JSON equal to `kindspec.dump()` and refuses a path inside any repository; `kindspec` imports nothing of the game |
```

## 2. `docs/testing.md` - after the paragraph that says every harness in `tests/` and `tools/` runs with `PYTHONDONTWRITEBYTECODE=1` (around "every harness in `tests/` and `tools/` has this line")

Old text: (none - insert a paragraph)

New text:

```
`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every kind's
KindSpec row as JSON (a directory gets `kindspec.json`): the registry the browser's tests and the docs tables read. It
refuses a path inside this repository or inside any other git working tree (exit 2, nothing written).
```

## 3. `docs/hollow.md` - "## Files", the server table: two new rows after the `devices.py` row

Old text: (none - insert rows)

New text:

```
| `kindspec.py` | the per-kind contract (the KindSpec registry): every kind's row validated at import, the predicate DSL (`test`, `compile_rule`), the accessors the sites that name kinds read (`spec`, `live_kinds`, `field`, `exit_rules`, `recovery_for`, `rested`, `fallback_for`, `kinds_with_hook`, `store_kinds`, `chores_for`, ...), the v1 tables kept exactly (`V1`), `dump()`; imports nothing of the game |
| `kspec/` | one row a kind (`ROW = dict(...)`, plain data); `kspec/__init__.py` lists the kinds in block order (`KINDS`: the kind at index i owns anchor block 471 + i) |
```

## 4. `docs/hollow.md` - "## Server internals": a new section "### The KindSpec registry (kindspec.py, kspec/)" before "### The device framework (devices.py)"

Old text: (none - insert a section)

New text:

```
### The KindSpec registry (kindspec.py, kspec/)

Every device kind declares in one row (`sentient/hollow/kspec/<key>.py`, `ROW = dict(...)`) what it is (name,
noun, description, block, decks and halls), what it holds and how (slots, pose, posture, touches, warmth, exertion,
stasis), what it makes and eats, its session, its exits, entry gate and its own stops (a small predicate DSL over her
med record, her live body, the hold, the device and the hive), its chores, its verbs and their effects, its mind (the
modes and the hold.m each shows, its line keys, its will flags), whether a stay counts toward the after-effect record
(`distressing`) and whether hives build it (`live`). `kindspec.py` validates every row at import - an unknown field,
path, resource, verb class or effect key, a posture outside the neutral list, or a `conscious_floor` other than 0 is
an error - and imports nothing of the game.

A row's own fields are what a hive of the first generator reads; `v2` holds what a factory hive reads differently
(`kindspec.field(kind, name, gen)`). The fourteen kinds of the first hives hold today's values, so the old hives decide
exactly as before: `tests/test_hollow_registry.py` compares the rows and accessors with a frozen copy of the v1 code.
Counts per doctrine and size are not in the registry: they live in the generator's table.

The DSL: a rule is a list of `[path, op, value]` clauses (all must hold) or `{"any": [rule, ...]}`; a missing value
reads as the path's documented default; a clause on her body or feelings is false out of the world; `==` compares as
JSON does (a bool equals only a bool); `roll` draws a random number only when it is reached. `compile_rule(rule)`
gives the same answer as `test(rule, ctx)` from cached closures.

`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every row as
JSON.
```
