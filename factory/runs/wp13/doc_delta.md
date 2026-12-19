# WP-13 + WP-20 doc delta (for the I-C/I-D closer; plan 4.6)

(Amended by the repair round of Dec 19: the looks' clearing and first-touch rules, the two suites' rows; the
pre-repair text is kept at runs/wp13/repair/doc_delta.before_repair.md.)

Target files: `docs/hollow.md`, `docs/testing.md`. Anchors are headings of those files at factory 76526d4.

## WP-13 (registry sites)

### docs/hollow.md - "### The device framework (devices.py)", first paragraph

Old: "A device kind is a `Kind` subclass registered with `@register`: `dev_basic.py` gives every kind's bones (label, noun,
slots, pose, where it holds a body, the flags `stasis`, `fed`, `holds`, `capacity`, `draw`, `warmth`, `exertion`);"

New: "A device kind is a `Kind` subclass registered with `@register`. What a kind is - label, noun, describe, pose,
slots, touches, how she is freed, power, feeding, stasis, recovery, verbs, passage, harsh - is declared once, in its
KindSpec row (`sentient/hollow/kspec/<kind>.py`, validated by `kindspec.py`); `dev_basic.py`'s bones copy it
(`dev_basic.from_spec`) and keep only where each kind holds a body (`body_at`); `Kind.sp` is the row, and
`tests/test_hollow_registry.py` (R-2) proves every registered kind equals its row;"

Add after the paragraph that starts "`Devices.put(n, dev_id, slot, by, how)`":

"The framework's kind-naming sites read the registry (economy_minds.md 4.5): `devices.CROWNED` is the rows' `crowned`;
the held woman's `sitting`/`working` flags and a faint's rest come from the row's `body.posture` (`kindspec.flags`: the
seated Echo Cistern sits); the vital floor lets a failing woman out to the kinds whose `recovery` row treats the failing
vital (`kindspec.recovery_for(vital, gen)`: a v1 hive the Hush Cradle then the berth for every vital, as before;
`devices.RECOVERY` stays that v1 list for `manager.first_station`)."

### docs/hollow.md - "### The Cantor and missions (cantor.py)", append

"Which kinds and when come from the KindSpec registry, v1's decisions unchanged (R-11 runs them against a frozen copy of
the v1 code on 12 recorded hives): `_stock` checks a failing body first (to the recovery kinds; a berth's to the
menders), then the kind's v1 exit rules (`kindspec.exit_rules(kind, 1)`: drained, leached, voiceless, spent, rested,
read, a voice kept, the store's 0.15 draw); the doctrine's wants are `kindspec.doctrine_wants` (the store, the berth,
otherwise); the pens go to the menders when failing; `_staff` is `kindspec.staff_v1` (the wheel while power or lumen is
short, the looms in a labour hive or on a roll); `_rested` looks in `kindspec.staff_sources` with
`kindspec.rested(med, ("staff",))`. The gallery's specimens come from the stores (`kindspec.store_kinds`) under
`kindspec.rested(med, ("show",))`."

### docs/hollow.md - "### Hooks into the rest of the game (hooks.py)" (cage_blame row or sentence)

"`cage_blame` (situation: who shut her in): inside a hive's reach + 16 m (a v1 hive 60 m) the hive is blamed, never the
player."

### docs/testing.md - the `test_hollow_registry.py` row (replace its description's tail; the repair adds "gallery._rested
itself at the show marks against its v1 form")

Add: "R-1 (the anchor blocks are the rows'), R-2 exact (every registered kind equals its row; dev_basic repeats no row
value; `from_spec` follows a row), R-10 (`devices.CROWNED`, the stock kinds of `Devices.capacity`,
`hive_gen.CAPTIVE_KINDS`, `hive2/table.KEEPING`), cantor.py and gallery.py name no kind; R-11 on 12 recorded fixture
hives (seeded, on the stand-in H): the live `cantor._stock`/`_staff`, `manager.first_station`, `manager._prefill` equal
`tests/fixtures/cantor_v1.py`'s frozen v1 code - orders, puts, pens, records, logs, random draws. Under 3 s."

## WP-20 (framework v2)

### docs/hollow.md - "## Device tiles (`{"type": "hdev"}` on the anchor block)": replace the code block and the paragraph after it

```
{"type": "hdev", "kind": k, "dev": "h1:frame:3", "v": int, "f": 0..3, "occ": [nid|null per slot, at most 16],
 "pw": 0..1 (the device's deck bank; 0 while off), "st": {...published keys...}, "cfg": {...cosmetic...},
 "lk": [look|null per slot], "g": {"sc": [[dx, dy, dz, yaw] per slot], "ax": [dx, dy, dz], "var": ..., ...}}
```
"`pw` is `economy.power_at` (the device's deck bank; the surface reads deck 1's; a v1 hive its power). `st` carries only
the published keys - the row's `st` and the generic `on`, `fault`, `broken`, `gr`, `clue` - with `fault: 1`/`broken: 1`
from the record; a kind's private process lives in `dev["proc"]` (an older record's private st key is read in both places
and moved on the first write, never shown). `lk` is each place's look (CLIENT 4.1's `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED`,
from clothing and hair colours, height and build only; null for a free place), written at every put, put_record and
transfer, cached in the index mirror (`sm["hl"]`) so a put out of the world loads no record, and cleared on every way out
of a place - the framework's releases, the manager's heal at a load, the background cursor (all through
`Devices._leftovers`, never another woman's), and a bare `occ` write (state() clears it). A woman whose place was filled
without a look (an old save's hold, a restore, the manager's activation) gets her live look at her first touch in the
world (a stale one is replaced); out of the world, the manager's taking and prefill write `sm["hl"]` (WP-30/WP-14). `g` is the static geometry set
at `Devices.make`: `sc` every slot's body frame minus the anchor cell's floor centre, `ax` the model's origin (the spec's
hub, gut, spire or wheel centre, else the centroid of `sc` for a kind of many places), `var`, and CLIENT I-3's fields
(censer `h`, carillon `c`, lung `land`/`R`, heart `win`, spark `sp`, palate `seg`/`chute`, lavage `len`).
Browsers get exactly this tile three ways, field for field the same: in chunk payloads, block edits and resyncs
(`chunk.client_tile`), as a change (`hdev_state`) and on joining (`send_states`). `lk` and `g` ride on it once
`chunk.hdev_tile` copies them (`devices.TILE_V2`, set by the hand-off runs/wp13/handoff_chunk_hdev_tile.patch - until then
the tile is the fields above without them, and `Devices.state()` gives the whole tile v2)."

### docs/hollow.md - "### The device framework (devices.py)", append

"`Devices.make` turns a blueprint entry (v1) or a generator-v2 spec into the record: the spec's points, slot cells (their
facings turned), boxes (re-normalised), paths, gates moved to the world as the anchor is (the carousel's wheel centre
and the carillon's peal, given on half-cells, as points), `deck`/`hall`/`var` kept, the records `proc`, `p`, `locks`,
`sab`, `looks` and the static `g`. `Kind.body_at` defaults to a slot's own `sc` cell. A held body is kept in her kind's
`body.temp_band` (the halls' 35.9-37.7 unless the kind says otherwise: F-9). `Devices.at(cell)` resolves an anchor, a
console (`hive["consoles"]`, "x,y,z" -> device id) or a socket whose tile is `{"type": "hpart", "dev": id}`. The snapshot's
`hold.k` is the slot's pose (a row may give one pose a slot). Runtime state, never saved: `Devices.sent`, `holding`,
`traces`, `logs`, `lockrt`, `say` (the last 8 lines heard at a device), `by_console`, `panels`, `offers`. `stepped(dev)`
decides a push from the row's `st` steps. An older save's hold gets its session end on its first touch (now plus what is
left of her session, a short spread grace when she is overdue - never 0)."

### docs/hollow.md - "### Persistence", append

"An old world keeps its v1 hives exactly (no `gen`): their device records gain `looks`, `proc`, `p`, `locks`, `sab` and `g`
only when first written; held women keep their places at load and none is rotated by it; an old `"scar"` reads as
faded (tests/test_hollow_saves.py on `tests/data/save_v1/`, a save made at M0)."

### docs/testing.md - add rows after `test_hollow_registry.py`

| `python tests/test_hollow_framework2.py [seed]` | ~1 s | framework v2 with no world: the looks' grammar on crafted appearances and nothing but colours, hair, height and build; looks written at put, put_record and transfer, cleared on every way out (releases, put_record's move, work(), the manager's _heal, the background cursor when present, a bare occ write) and never another woman's, cached in sm["hl"], written at a held woman's first touch (missing or stale) and at a re-occupation, published as lk for an occupied place (state(); on every tile with TILE_V2); a stand-in kind's bodies on its slot cells; tile.g.sc within 1 mm of body_at minus the anchor for every slot of a generator-v2 hive at four turns, spec v2 moved as the anchor is, ax and CLIENT I-3's fields; pw per deck (deck 0 reads deck 1), st published with fault/broken, 16 places at most; the kind's temperature band; Devices.at on a console and an hpart socket; hold.k a slot; the records and the runtime state; stepped == dev_cradle.shown; an older save's session end; update_held's flags and a faint's anim from the row's posture in the hive's generator (through _update_held); the vital floor's let-out by the hive's generator (a v2 berth takes no air); cage_blame's reach + 16 m |
| `python tests/test_hollow_saves.py` | ~12 s | an old save (tests/data/save_v1/, made at M0 = 2ace123 by a scratch script: a v1 hive with held women and a scar) loads with today's code: the v1 hive restores as v1, held women keep their places, nobody is rotated by the load (session ends set on first touch, never 0), the scar reads faded, records migrate on their first write (every held woman in the world gets her look at her first touch; no free place shows one; an old record's st is shown whole; a planted private key is hidden and moved) |
