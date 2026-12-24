# Controls: the device panel v2, the verb guard and every kind's controls

The CONTROLS design for the Hollow's factory (one of four: LAYOUT, ECONOMY & MINDS, CONTROLS, CLIENT). Binding inputs:
`decisions.md` (the owner's request, the content boundaries, decisions 4 and 6, the amendments), `selection.md` /
`selection.json` (the 33 kinds and their control themes), `architecture_brief.md` and its maps. It builds on **wave 0**, the
safety layer already committed on branch `hollow-factory` at `7f1df70` (the verb guard, the vital floor, fed workers, the
one door to a body part: `sentient/hollow/devices.py:60-286`, `:1444-1591`, `tests/test_hollow_safety.py`), and on the NPC
Display Stand's panel, the model the owner named (`web/js/displaymenu.js`, `web/js/display_pose.js`,
`sentient/sim/display_cfg.py`, `sentient/sim/display.py:1455-1530`).

`controls.json` beside this file is the structured form of section 4 (every kind's widgets, dials, verbs, sequences,
locks, looks, presets, exposure keys and log keys), produced with this text by the scratch tool
`/tmp/claude-0/s/700943689241/scratchpad/factory/sys/ctl_build.py` (data in `ctl_deck1.py`, `ctl_deck2.py`, `ctl_deck3.py`,
`ctl_old.py` beside it), which also checks it (classes, declared steps, dial limits, a way out for every
holding kind, the Lavage's dry vocabulary, and the tests' word scans over every string - no hits).

Conventions: as in the brief. "clock s" are clock seconds (`H.now()`, a game hour is 50, a game day 1200); "real s" are
real seconds (`s.tick_n * 0.05`): every timing the player's hands feel (a hold, a lock's cooldown, a live update) is in
real seconds, every process in the device (a bowl draining, a fuse, a cooldown on a care verb) in clock seconds. `H`,
`hive`, `dev`, `k`, `n`, `sm`, `ah` as in the brief. "occ" = the focused place is occupied; "empty" = nobody held in the
device; "in the world" = she is a live NPC.

---------------------------------------------------------------------------------------------------------------------

## 0. The design in one page

**What the player gets.** Every one of the 47 kinds (the 33 new and the 14 registered today - the docs' "thirteen" counts
the `dev_*` modules; all 14 are covered) opens a panel in the Display Stand's manner, docked on the right with
the world in view: a sticky header (what the device is, its name in the Hollow's glyphs with a translation, the deck's
power, the device's state, a headline gauge, who is held and for how long and what she is doing), and up to five tabs -
**Held** (a slot map of every place and the focused woman's vitals - pulse, blood pressure, SpO2, temperature, pain,
stress, consciousness - her "load" gauge, her care levers and her release sequence), **Machine** (gauges, meters,
schematics, waveforms, the one-way dials), **Hive** (the lines it makes and eats, the alarm, a telemetry log in alien
glyphs with a translation line), **Tamper** (sabotage sequences, glyph locks, overload) and **Looks** (cosmetics and
presets). Census devices add **Find**. The panel is built once per spec signature and updated in place twice a second;
nothing the player is holding, dragging or arming is ever rebuilt under the pointer.

**What the player can do - and cannot.** The kinds' own 258 verbs (64 care, 80 sabotage, 84 release, 30 loot; info and
cosmetics are values, find, `map_marker` and `hdev_cfg`, not verbs) plus the framework's `dial`, `override` and `overload`;
34 one-way dials, 48 multi-step sequences with interlocks, 10 locks
(glyph match, glyph order, timing, a pin drum, an alignment), cosmetic fields with built-in and personal presets, a find
for the census. Every verb is declared with its safety class; every dial turns only toward less harm, never below its
floor and never past the current rate; no verb starts or intensifies a procedure, lengthens a hold or puts anyone into a
device; sabotage that breaks a device needs it empty or her circuit safely closed; every release returns whatever the
device holds of her body first.

**The decisions made here** (each argued where it is specified):

1. **One renderer for every kind.** The server sends a v2 spec for all 47 kinds; a kind without its own table gets one
   from its v1 hooks (the legacy adapter, 2.16). `devpanel.js` is replaced, its tables (`DESC`, `OWN`, `MODE_WORDS`)
   move to the server, where the word scan covers them.
2. **Sequences are state, not counters.** A step is done when the device's state says so (the clamp is shut, the bowl is
   empty); interlocks are predicates over the same values the player sees. Sequences survive reloads, a second browser
   and the hive undoing a step (2.9).
3. **The monotone-safety invariant is measured, not promised.** Every holding kind supplies `exposure()` - what it will
   do to her over the next game hour, component by component, and how long she is still to be held - and every player
   verb must leave every component of every occupant in the hive at or under its value before (3.4). The fuzz tests check
   it for every kind; a runtime monitor counts any breach.
4. **The session clock.** Each session has an end time fixed when it starts and only ever moved earlier; an eased rate
   shrinks what is left to draw instead of stretching the hold (3.4). Without it "ease" would lengthen holds.
5. **The trap rule.** A stop that would keep people standing on, walking on or cuffed to a carrier (the Carousel's wheel,
   the Lavage floor, the Drover's hub) needs the carrier empty; stops that brake smoothly under seated or crowned workers
   are allowed (3.5).
6. **The RX rule.** Every way out of a device - free, override, power, the vital floor, a rescuer, a transfer - returns
   the blood, plasma or fluid the device holds of her before she is out (3.7). It changes one existing behaviour: a freed
   woman's blood no longer stays in the Harvest Frame's gland.
7. **Override and overload are framework verbs.** Every kind with a multi-step release offers `override` (a 3 s hold: the
   kind's fast safe stop, then free, loud, the device left stopped until a Wright restarts it); every machine that is not
   a care kind offers `overload` (needs it empty: two holds and a 5 s fuse break it) (3.6, 3.7).
8. **One alarm door.** Every alarm a panel act raises - level, minds, noise, sabotage record - goes through
   `devices.raise_alarm`; in creative mode it does nothing at all (today `on_freed` and the frame's halt still move the
   level in creative mode). Quiet sabotage raises nothing until the hive finds it (3.9).
9. **No speech through the Murmur Conduit; no riding the Throatways** (both left open by the selection): the first would
   be a hive-wide hope lever that reaches crowned workers, whose resistance the crown answers with pain; the second is a
   new hold on the player's own body and a fast-travel exploit (4.2.10, 4.3.9).
10. **Cosmetic audio is the player's.** "Hum volume", "beat volume", "peal volume" change what the player hears, never
    what she hears; a Vigil's glass tint never changes her light (perception reads her light, not the tint).

**Built with the other designs.** ECONOMY & MINDS' `economy_minds.md` landed while this was written: its names are used
here (`KindSpec`, `ECO.*`, the session kinds of its R3, the census record, the effect keys of its 2.11, which section 8.1
maps every sabotage and loot verb to); LAYOUT's and CLIENT's designs were not yet in the folder, so what this design needs
from them is stated as interfaces (section 8).

**Files** (6.1-6.3): server `sentient/hollow/panel.py` (the engine), `panel_math.py` (pure, mirrored line for line by
`web/js/hollow/panel_math.js`), `panel_text.py` (every player-facing string), changes in `devices.py`, `manager.py`,
`hooks.py`, `sim/player.py` and each kind's module; client `web/js/hollow/panel2.js` (CLIENT's renderer), `glyphs.js`;
tests `tests/test_hollow_panel.py`, `tests/test_hollow_controls_fuzz.py`, `tests/test_hollow_panel_math.py`, a rewritten
panel section in `tests/test_hollow_devices.py`.

---------------------------------------------------------------------------------------------------------------------

## 1. Where this starts: wave 0, and what v2 adds

| concern | wave 0 (`hollow-factory` 7f1df70) | v2 (this design) |
|---|---|---|
| verbs | `Kind.verbs = {verb: class}`, classes `info care sabotage release loot cosmetic` (+ `"hive"`, never offered); `safe_verb`, `verb_slot` (`devices.py:157-171`) | kept as the class map, now **derived** from the kind's `controls` table (3.2); `safe_verb` unchanged |
| offers | `Devices.offers[id(conn)] = (anchor, frozenset((verb, place)))` of the enabled actions last sent (`:1506-1516`) | `panel.Offer`: anchor, sig, focus, tab and `{(verb, place): ArgOffer or None}`; replaced on every `hdev_open`, `hdev_live` that changes an enabled flag, and `hdev_found` (3.3) |
| refusal | `verb_refusal`: undeclared / no panel / not offered (`:1518-1529`); `_refused` counts and logs once (`:1531-1541`) | the same three, then `bad arg` and `hold out of order` (counted the same); then gameplay results (precondition, hold too short, item, cooldown, lock) answered with `hdev_result`, not counted (2.7) |
| act | `hdev_act {pos, a, slot}` -> `free_slot_by` or `Kind.act` | `hdev_act {pos, a, slot, arg, ph, rid}` -> the panel engine: guard, preconditions, effect (framework dial / step / lock / loot, or the kind's `do_<verb>`), alarm, exposure monitor, `hdev_result`, live update |
| panel | `panel_spec` (`:1444-1504`): occ, vit, st, cfg, actions, fields; re-sent whole after every act and push | `hdev_open` with `pv: 2`, `sig`, header, tabs, widgets, values; then `hdev_live` deltas; `hdev_open` again only when `sig` changes or the browser asks |
| fields | `color`, `range`, `check`; `clean_cfg` keeps unknown `cur` keys | `color`, `range`, `check`, `enum`, `swatch`; v2 `clean_cfg` keeps exactly the declared keys; presets per kind (2.12) |
| vitals | `hp, blood, fear, conscious, plasma, bone, hush, energy` + `Kind.vitals`; `failing` (`:1477-1479`) | the vitals block (pulse, BP, SpO2, temperature, pain, stress, consciousness, fear, energy, thirst, hunger, blood, failing) with bands from shared maths (2.4, 6.2) |
| vital floor | `FLOOR` soft / hard / lethal, `Kind.ease`, `cantor.ask` | unchanged; the session clock (3.4) reuses `Kind.ease` at the session's end |
| alarm | per kind (`hive["alarm"] +=` and `AM.on_alarm`), creative gate in `on_alarm` only | `devices.raise_alarm` for everything a panel act raises; sabotage records and discovery (3.9) |

Nothing in wave 0's tests changes meaning: `tests/test_hollow_safety.py`'s 2622 refused verbs keep reaching nothing (the
harmful-word list, junk types, other kinds' verbs, the hive's own), the frame's `halt` and the dynamo's `jam` still work
from an offered panel, `unjam` and `restart` stay the hive's. Its declared-verb check (`sec_verbs`, `:557-570`) is updated
to the v2 tables of the 14 kinds (section 4.4).

