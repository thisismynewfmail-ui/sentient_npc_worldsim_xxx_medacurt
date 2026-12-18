# WP-04 `panel_math` twins - doc delta (plan 4.6; for the phase I-A closer)

Branch `fp/wp04`. The package adds three new files and edits no shared doc. Below: the exact text to add, by target
file and anchor. Line references are to the `factory` tip `e814499`.

---------------------------------------------------------------------------------------------------------------------

## 1. `docs/hollow.md` - section "## Files"

### 1a. The server table: one row after the `devices.py` row

Anchor (old, keep):

```
| `devices.py` | the device framework and registry; `dev_*.py` the thirteen device kinds |
```

Add after it:

```
| `panel_math.py` | the device panel's shared pure maths, twinned bit for bit by `web/js/hollow/panel_math.js` (imports nothing of the game): the Display Stand's rounding and junk rules, the vitals bands and load words, every kind's load on her (`load(kind, x)`, the panel's toll) and projection (`proj_<kind>`), the one-way dial rule, the glyph locks and script, the cosmetics' cleaning and the preset rules |
```

### 1b. The browser paragraph

Old:

```
crown cables, memory needles on the generalised chain), `fx.js` (effects and sounds).
```

New:

```
crown cables, memory needles on the generalised chain), `fx.js` (effects and sounds), `panel_math.js` (the panel's
shared maths, the twin of `panel_math.py`; imports nothing).
```

(The words "memory needles" in that old line are v1 residue that WP-09 owns; this delta leaves them as they are.)

---------------------------------------------------------------------------------------------------------------------

## 2. `docs/hollow.md` - section "## The device panel": a paragraph at its end

Add after the paragraph ending `Captive NPC menus carry "labels": {"free": "...", "device": "Device"} for their custom entries.`:

```
**The shared maths** (`sentient/hollow/panel_math.py` and `web/js/hollow/panel_math.js`, CONTROLS 6.2): one module in each
language with the same functions (snake_case / camelCase), constants and rounding (`round_d`: halves up), proved equal
bit for bit by `tests/test_hollow_panel_math.py`, so the browser previews a dial with exactly the numbers the server
judges. It holds: the vitals bands (`band(name, v)` -> tone 0-3 and a word; no band calls "ok" what a device stops for:
SpO2 94, heart rate 130, systolic 95), `LOAD_WORDS` (Idle < 0.05, Light < 0.35, Steady < 0.6, Heavy < 0.85, At the
limit), `dia_of` (the diastolic estimate), `hb_gdl` / `plt_count` (the records' deficits as g/dL and 10^9/L; 1 haem
unit = 100 ml); every kind's load on her, `load(kind, x)` (0..1, CONTROLS 4.x's "Load on her", on the values the panel
holds - `IN[kind]` lists them with default and range, junk reads as the default, a missing rate as the hive's own rate),
and its projection, `proj(kind, x)` / `proj_<kind>(x)` (the toll and, while a dial is dragged, the header gauge's ghost
needle and the dial's notes) for the 41 kinds that hold someone or have a dial; `NO_EXPOSURE`, the seven fixtures that
hold nobody (tally, censer, carillon, vine, skinvat, rest, nexus), whose load is 0 whatever the values; the rates a
kind's procedure shares with its panel (`orrery_rate`, `orrery_proj`, `thorn_titre`, `titre_curve`, `bloom_mob`,
`bloom_curve`, `galvanic_power`, `throughput`, `lung_rhythm`, `lavage_air_c`, `power_f`); the one-way dial rule
(`dial_range`, `dial_take`: a value past the limit is refused, one on the wrong side of the current setting held at it);
`fnv1a32` / `mulberry32` (util.js's `strHash` / `rng`), the glyph locks' patterns and checks (`lock_pattern`, `lock_ok`,
`pins_ok`, `timing_ok`, `align_quality`) and `timing_glow` (the timing ring's brightness, dimmest at phase 0.5 where a
press is judged right); the glyph script (`glyph_word`, `glyph_num`, `glyph_line`, `GLYPHS`); `clean_cos` and
`preset_name` (the Stand's junk rules; a name of 1-24 printable characters, exactly what `str.isprintable` lets through
but with one table in both languages). A kind feeds its load with its dials, its care and stop flags and its rates as its
procedure has them now (an eased kind: its rates 0 or its stop flag); a time held is `held_for` (since she was put in),
never the exposure component `held_s`. The Memory Loom's dial is `filaments`; the Choir Lung's load is the share of its
8 game hour session she has been held (it never paces her breath, audit F5).
```

---------------------------------------------------------------------------------------------------------------------

## 3. `docs/client.md` - section "## The Hollow's people and machines (`web/js/hollow/`)"

### 3a. A bullet before "* **Checks**:"

```
* **The panel's shared maths** (`hollow/panel_math.js`, no imports): the twin of `sentient/hollow/panel_math.py`, bit for
  bit (docs/hollow.md, "The device panel"): the bands and load words the vitals block and the toll gauge show, every
  kind's `load` and `proj` (the previews while a dial is dragged), the one-way dial rule that limits a dial's slider
  (`dialRange`, `dialTake`), the glyph locks and the timing ring's glow (`timingGlow`), the glyph script and strokes
  (`GLYPHS`), `cleanCos` and `presetName`; `FUNCS` holds the functions a widget's `pm:<fn>(...)` source may name, by
  their snake_case names. Only + - * / and comparisons on floats (no Math.pow, sin, exp or log on a value), so the two
  languages never differ in the last bit.
```

### 3b. The "* **Checks**:" bullet

Old:

```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py` (Node, with
```

New:

```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py`,
  `tests/test_hollow_panel_math.py` (Node, with
```

---------------------------------------------------------------------------------------------------------------------

## 4. `docs/testing.md` - section "## The suite": a row after the `test_hollow_devices.py` row

```
| `python tests/test_hollow_panel_math.py` | ~2 s (Node.js for the parity part; without it a skip line) | the device panel's shared maths (`sentient/hollow/panel_math.py`, `web/js/hollow/panel_math.js`): both modules answer the same JSON inputs bit for bit (53 800 calls over 90 functions and tables: `round_d` on exact halves for 0-3 decimals, every vitals band through its marks, every kind's `load` and `proj_<kind>` on a grid of each input, random contexts and junk, every one-way dial, `fnv1a32` on 500 keys and `mulberry32`'s first 1000 values for 50 seeds against util.js itself, the lock patterns for 200 keys, the glyph script, `clean_cos` on the Display Stand's junk list, `preset_name` with every control, format and separator character, -0.0 in each argument of every function); and in Python: it imports nothing of the game; the design's worked examples; every kind's load at values worked by hand from its CONTROLS 4.x line (168 over the 47 kinds) and the projections' notes at theirs (107), every input of every kind pinned by one of them, so a formula changed the same way in both languages fails; all 47 kinds covered (a projection for the 41 that hold someone or have a dial, the seven that hold nobody in `NO_EXPOSURE` with a load of 0 on every input); no load rises while a dial moves its safe way or a care flag is set; `dial_take` never leaves the safe sweep; the Lung never paces (F5) and `held_after` is an exposure component (F3); the timing ring dimmest where a press is judged right; `preset_name` refuses exactly what `str.isprintable` refuses |
```

---------------------------------------------------------------------------------------------------------------------

## 5. `docs/factory-design/design/errata.md` - section "## 5. CONTROLS": rows the closer may add (WP-04's resolutions)

The errata's row for 4.1.12 already says "the load and the dial are re-derived without them" (owner D1.2, WP-04). These
rows record how `panel_math` resolved it and two more points it had to settle (owner column: WP-04, done):

```
| 4.1.12 `lung` (`:1371`), the load | `|lung pace - her own| / her own, x0 unmasked or following` | `held_for / 8 gh`, x0 unmasked (the share of its session she has been held, as the Inmost Heart's 12 gh); `ease` changes only the rhythm line (`lung_rhythm`: x0.9 at its floor 0.6, ECONOMY R7) | F5 | WP-04 |
| 4.4.6 `memory` (`:2384`), the dial's id | `needles` | `filaments` (D-6): `panel_math.IN["memory"]` reads `filaments`; WP-21's table must name its dial so | D4, D-6 | WP-04, WP-21 |
| 2.10 (`:371`), the timing ring | `0.78 + 0.22 sin` (with a phase-0 sine it is dimmest at phase 0.75, outside the window 0.5 +- 0.22 the press is judged in) | `panel_math.timing_glow(rt, t0)`: 0.78 + 0.22 at phase 0, 0.78 - 0.22 at phase 0.5 (dimmest at the judged centre), smooth between; every ring showing a timing clue (the Mimic Glass, the Vigil Lantern) draws with it | - | WP-04; WP-12, D2.6 `vigil`, D6.2 `mimic` |
```
