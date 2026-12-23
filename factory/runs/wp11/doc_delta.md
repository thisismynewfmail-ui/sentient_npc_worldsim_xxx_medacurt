# WP-11 Panel engine core - doc delta (plan 4.6; for the phase I-B closer)

Branch `fp/wp11` (updated after the verifier's round: the rules the repair added are in section 2's paragraph and
section 3's row). The package adds four new files and edits no shared doc. Below: the exact text to add, by target
file and anchor. Anchors are quoted from the `factory` tip `5444a31`; if WP-04's delta (its `panel_math.py` row) is
applied first, put these rows after that one.

---------------------------------------------------------------------------------------------------------------------

## 1. `docs/hollow.md` - section "## Files", the server table

Anchor (old, keep):

```
| `devices.py` | the device framework and registry; `dev_*.py` the thirteen device kinds |
```

Add after it (after WP-04's `panel_math.py` row if that is there):

```
| `panel.py` | the device panel v2's engine (CONTROLS 2-3): the declarations a kind's `controls` table is written in (`Wd`, `Dial`, `Verb`, `Seq`, `Step`, `Lock`, `Cos`, `Controls`), `compile_controls` (a bad table refused at registration; `Kind.verbs` and the KindSpec row's verbs and effects derived from it), the spec and its signature, the live values, the offers and the guard's order of refusal, holds, sequences, glyph locks, find, cosmetics and presets (with `LOOKS_COMMON`, the Looks every kind gets), the monotone-safety monitor, the overload and override, items and the care reserve, logs; the legacy adapter for a kind without a table |
| `panel_text.py` | every player-facing string the panel engine sends (results, reasons, phrases and taps, labels, the Looks, telemetry templates), and the loader of the kinds' own panel lines (`klines/<key>.py` `DONE` and `LOG`) |
| `alarm.py` | the one alarm door: `raise_alarm` (level, noise, the castes' minds), `record` (a sabotage's record: who, the effect, until when), `found` (the hive finds it: raised, popped, forced locks re-keyed) - nothing raised or recorded for a player in creative mode |
```

---------------------------------------------------------------------------------------------------------------------

## 2. `docs/hollow.md` - section "## The device panel": a paragraph at its end

Add after the paragraph ending `Captive NPC menus carry "labels": {"free": "...", "device": "Device"} for their custom
entries.` (and after WP-04's "The shared maths" paragraph if it is there):

```
**Panel v2's engine** (`sentient/hollow/panel.py`, CONTROLS 2-3; wired into `devices.py` by the framework's panel
package, WP-21 - until then the v1 panel above is what the game sends). Every kind's panel is one structure (header,
tabs Held / Machine / Hive / Tamper / Looks / Find, widgets of 30 types) cached per kind, number of places and variant
and signed (`sig`, a CRC of its canonical JSON), plus the values the browser can see - the header, the visible tab,
the focused place - each read from a value source (`st.`, `pr.`, `s.`, `p.`, `tray.`, `med.`, `vit.`, `ah.`,
`line.`, `stock.`, `study.`, `ledger.`, `census`, `hive.`, `fn:`, `pm:`) and quantised. Messages in:
`hdev_open {pos, focus?, tab?, reopen?}`, `hdev_focus {pos, slot, tab}`, `hdev_act {pos, a, slot, arg, ph:
tap|down|up|cancel, rid}`, `hdev_cfg {pos, cfg, final}`, `hdev_preset {pos, op: load|save|delete|reset, name}`,
`hdev_find {pos, q, by: name|town|kin, page, rid}`, `hdev_close {pos}`. Out: `hdev_open {pv: 2, pos, sig, kind, dev,
label, alien: {name, tr, g}, describe, hive, slots, focus, tab, head, tabs, cos, cfg, presets, vals, rt, v, refresh}`,
`hdev_live {pos, sig, v, rt, focus, tab, vals}` (the changed values, every 0.5 real s and at once after an act),
`hdev_result {pos, rid, a, slot, ok, code, text, need?, prog?}`, `hdev_found {pos, rid, q, by, page, pages, total,
rows}`, `hdev_presets {kind, list}`. A widget's `scope` says where it acts: `device` - the act's `slot` is null (a
device-level verb is its own place, never slot 0's); `slot` - the focused place. An act passes the guard's order of
refusal - not a declared player's verb, no panel of this device open, not offered (disabled, not ready, another place
or tab), a bad argument, a hold out of order - each counted in `devices.REFUSED` and never reaching the kind; then the
precondition at receipt, the item it needs (a hive sigil, a metal tool, a metal tool or a chitin plate - used up -,
food - chosen, used up), its cooldown, a lock's answer (three wrong: shut for 30 real s), and the effect. A table is
checked when its kind registers: a verb named for harm or for one of the hive's own levers (restart, unjam, retune,
rekey ...) is never a player's verb, whatever its class - the device's own lock, clamp and seal (release) and its seal,
drain and bleed (sabotage) are the only such names it may use; a break needs the device empty or her circuit safe;
and every place has a way out (free, an override, or a release sequence none of whose steps waits for the device to
be empty). Every effect is measured before and after over every place of the device (each exposure component;
`held_s`, the time still to hold her up to her projected exit - a goal session's finish when sooner than her session's
end; `held_after`, her time held past it; who is in it; its procedure flags; its switch; whether it was broken round
her; session ends; dials; her vitals): an act that would raise any of them is undone and refused (`panel.MONOTONE`),
and what cannot be measured - a kind's exposure that fails or is no number, a session end taken away or no time -
counts as the worst there is (the monitor fails closed). A release it flags stands (nobody is put back) and is
counted. Dials turn one way only, judged at the offer and again at receipt; sequences are the device's state, nothing
stored; locks' patterns come from the hive's seed and are re-keyed when the hive finds them forced; a sabotage leaves
a record on the device (`dev["sab"]`: who, the effect, until when) that the hive's service finds; phrases and taps
reach her at most once a minute at a device and six times a game hour; loot goes into the pack only once the act has
passed the monitor (a full pack leaves it where it was), and nothing that takes from the care stocks - gel, water,
salt, haem, lumen, whether the verb names its item or only its `take:<item>:<n>` effect - is offered at or below the
hive's care reserve. The
Looks tab offers every kind's own fields and the common ones (`LOOKS_COMMON`: light hue and intensity, glow pulse rate
at most 2 Hz, haze density, membrane translucency, vein colour, spark density, machine sound "(what you hear)", hall
lights from its console) - read by the browser alone. A kind without a table gets one from its v1 hooks (the legacy
adapter: its `actions()`, `vitals()`, `st` and `fields()`), never a verb it did not declare.
```

---------------------------------------------------------------------------------------------------------------------

## 3. `docs/testing.md` - section "## The suite", the table

Anchor (old, keep): the row beginning

```
| `python tests/test_hollow_devices.py` | ~1 s | (Node) the device visuals
```

Add before it (beside the other Hollow rows; after WP-04's `test_hollow_panel_math.py` row if that is there):

```
| `python tests/test_hollow_panel.py --unit` | ~2 s | the device panel v2's engine (panel.py, panel_text.py, alarm.py) on stand-in hives with real people and the real `Devices`, before the framework routes the panel to it: every stand-in table compiles (CONTROLS 2.15's Haem Orrery, a laboratory with every widget and lock type, a goal walk with movers, a census fixture, a ten-place ward) and two dozen bad tables are refused by kind and field; every player-facing string passes the content scans; the signature is the same across calls, values and processes; the largest spec under 16 KB, a values pass under 0.3 ms, an act under 1 ms, a live message under 1.5 KB; the offers are exactly the enabled verbs in view; the guard's order of refusal on a table of junk (never reaching the kind), holds, sequences (the Orrery's release end to end), the five lock types, dials judged twice, find, presets, the Looks changing the device's looks alone; the monitor undoing and refusing a rogue kind's harsher effect (a raised exposure, someone put in, a switch on, a started procedure, a later or vanished session end, a dial turned back, a device broken round her, an exposure that fails or is no number), a sabotage that would keep her held past her session's end, a slowed goal session stretched to its cap; harm-named verbs and the hive's levers refused in every class; breaks only empty or with her circuit safe; no dead-end way out; the alarm door (nothing in creative mode), sabotage records and their finding, the overload and the override, items and the care reserve; the legacy panel of the 14 v1 kinds; 2,500 junk messages; a save and reload mid-session; with the economy when it is in the tree (`--sig` prints the stand-in signatures for the cross-process check; `--world` is the framework's, later) |
```
