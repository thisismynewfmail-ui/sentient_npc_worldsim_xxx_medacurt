---------------------------------------------------------------------------------------------------------------------

## 4. Every kind's controls

### 4.0 How to read the tables, and what every panel has

**What every panel has (the framework adds it; the tables below list only the kind's own):**

* **Header (sticky):** the label; the alien name in glyphs over its translation (new kinds); `h.power` (the deck's power
  band, `ECO.band(hive, dev)`: full, dim, shed, release, failed - with `ECO.power_at` as a number); `h.state`; the kind's **header gauge** (each table's
  first line); `h.who` - the focused woman's name, held for (game time, the Stand's `heldFor`), what she is doing (her
  mode's words, live from the snapshot), and "Failing: <vital>" when the vital floor has eased her device.
* **Held tab** (holding kinds): `slots` (the slot map, multi-place kinds: click or 1-9/0 to focus), `vit` (the vitals
  block: pulse, blood pressure, SpO2, temperature, pain, stress, consciousness - plus fear, energy, thirst, hunger, blood
  when the kind lists them), `toll` ("Load on her": the kind's load formula in shared maths, words Idle / Light / Steady /
  Heavy / At the limit; previewed live while a dial is dragged), `mode`, the kind's held widgets, its care levers, its
  release sequence `seq.out` and, when it has one, `a.override` (a 3 s hold).
* **Machine tab:** the kind's machine widgets and its device dials (`d.<id>`). A dial that acts on her - every dial of a
  one-place kind, and every `on: slot` dial - sits in the Held tab instead, under her vitals, so the player sees the
  effect where it lands.
* **Hive tab:** `lines` (what it makes and eats, with levels, from ECONOMY's line table), `alarm`, `log` (the telemetry,
  glyphs over translations), and the kind's hive widgets.
* **Tamper tab:** the kind's sabotage (buttons, sequences, locks) and, when allowed, the `overload` sequence (3.6).
* **Looks tab:** the cosmetic fields, the presets (built-in and the player's own: load, save, delete), Reset.

**Columns.** *Widgets*: the tab, the id, the type (2.4), the label, the source (2.5) and notes (ranges, marks). *Dials*:
the id, `on` (`device` or `slot`: one value for each place), the unit, the hive's setting (where it starts and where a
Wright's retune puts it back), the limit (the floor of a down dial, the cap of an up dial), the step, the safe way, and its
effect (each dial also needs the kind's procedure to read it). *Verbs*: `on` (`device`, `slot` = the focused place, `row`
= a find row); "offered when" lists the precondition (the engine shows the why when it fails); "does" names the state
change (keys as the economy names them - ECONOMY & MINDS may rename the keys, not the behaviour); "alarm" in the 3.9
scale ("found +x" = raised when the hive discovers it); "hold" in real s. *Sequences*: steps in order, each "done when"
(a predicate over the panel's values), its interlock when it is more than "the step before is done", and the process it
runs (a gauge in the step). *Locks* (2.10). *Looks* and *built-in presets*. *Exposure*: the `Kind.exposure` components the
kind uses (3.4) and its load formula. *Log keys* with their translation templates (`panel_text.LOG`).

Every verb listed is also, implicitly: refused unless offered (3.3), passed through the exposure monitor (3.10), and
answered with `hdev_result`. `free` always calls `free_slot_by` (and so the RX rule and `on_freed`). Cooldowns are per
device and place, in clock time.

