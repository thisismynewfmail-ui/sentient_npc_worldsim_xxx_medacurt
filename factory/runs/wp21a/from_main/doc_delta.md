# WP-21a - doc deltas (plan 4.6)

Exact text for the closer of phase I-D. Anchors are quoted from the `factory` tip `380301b`. Where an earlier
package's delta (WP-11 section 2 and 3, WP-12's testing rows) has been applied first, the anchor named here is in its
text; where it has not, the "else" line says where the text goes.

---------------------------------------------------------------------------------------------------------------------

## 1. `docs/hollow.md` - section "## The device panel": the first paragraph (the v1 panel) replaced

Old (the whole first paragraph, from `Right-click (or E) a device anchor, or "Device" in a held captive's menu:` to
`Captive NPC menus carry "labels": {"free": "...", "device": "Device"} for their custom entries.`) - replace with:

```
Right-click (or E) a device anchor or one of its console cells, or "Device" in a held captive's menu: the browser sends
`hdev_open {pos, focus?, tab?}` and the server answers with the device's panel v2 (`pv: 2`, below: one renderer for
every kind - its own table, or for a kind without one the legacy adapter's, built from its v1 hooks: `free` on the
Held tab for each place, its other actions as device-level buttons on the Tamper tab - the frame's `halt`, the
dynamo's `jam` - its `vitals()` as the place's readouts, its `fields()` as its Looks). The seven panel messages
(`hdev_open`, `hdev_focus`, `hdev_act`, `hdev_cfg`, `hdev_preset`, `hdev_find`, `hdev_close`) go from the manager to
`Devices.on_message` and from there to the engine (`panel.on_message`); `Devices.step` runs the engine's live tick
(every 0.5 real s: the changed values of every open panel, `hdev_live`, and a panel closed - `hdev_close` - when its
player walked beyond 9 m, died, or its device is gone), `Devices.push` sends an open panel its device's change at once,
`Devices.send_panel` / `open_panel` send the panel (again). After a reconnect the browser sends `hdev_open {pos,
reopen: true}` for the panel it still shows (taken out to 9 m; past that `hdev_close`). A held captive's NPC menu
carries `"labels": {"free": "...", "device": "Device"}` and, when her device lets her out by a release sequence
(`devices.sequence_release`: a v2 table with a release sequence on her place), `"free_panel": {"slot", "pos"}`: the
menu's free opens that device's panel on her place, Held tab - and the server refuses a direct free from the menu for
her ("Open her device's panel to free her.", `manager.free_person`); a rescuer's pull still frees her. The player's own
presets (`hdev_preset` save / load / delete) are kept in `player.json` (`Player.hdev_presets`, `{kind: {name: cfg}}`,
cleaned at the load by `panel.clean_hdev_presets`: unknown kinds and built-in names dropped, 8 a kind, 64 in all).
```

---------------------------------------------------------------------------------------------------------------------

## 2. `docs/hollow.md` - section "## The device panel", WP-11's paragraph "**Panel v2's engine**"

If WP-11's delta 2 is applied, in its first sentence replace

`wired into ``devices.py`` by the framework's panel package, WP-21 - until then the v1 panel above is what the game sends`

with

`wired into ``devices.py`` by WP-21: every device's panel, from its own table or the legacy adapter's`

(else nothing: WP-11's paragraph goes in with this text instead).

---------------------------------------------------------------------------------------------------------------------

## 3. `docs/hollow.md` - section "### The device framework (devices.py)": the hooks table, rows added after `restart`

Anchor (old, keep): the row beginning `` | `restart(H, hive, dev, by, push)` | ``. Add after it:

```
| `controls` | the kind's panel v2 table (`panel.Controls`, CONTROLS 3.2): compiled at `register` (a bad table - a verb named for harm or for one of the hive's levers - refuses the kind: its basic kind stays); none: the legacy adapter's panel from `actions`/`vitals`/`fields` |
| `exposure(H, hive, dev, slot, n, sm)` | what the procedure would still do to her over her horizon (the sooner of a game hour and her session's end): `{component: number}` (`devices.EXPOSURE`) - the panel's monitor judges every act by it; default `{}` |
| `session_s(H, hive, dev, slot, med)` | her session's length, clock seconds, or None (no session clock); default: the KindSpec row's (`row_session_s`: `cap_h` game hours, a shift's 8) |
| `give_back(H, hive, dev, slot, nid, n)` | the RX rule: what the device holds of her body given back on every way out but death, before `on_free` (`n` None out of the world: her record); returns the ml given back; default 0 - held to the marks (it may only give back) |
| `emergency(H, hive, dev, slot)` | the panel's override: her circuit made safe at once (default: `give_back` as an override) |
| `session_done(H, hive, dev, slot, nid, n, sm, now)` | her session's end on the clock, once, as the framework eases her (`n` None out of the world, `sm` her index mirror): a goal kind marks its goal met for scheduling (audit F4 - what it took so far is all the hive learns); held to the marks; default nothing |
| `vals`, `find`, `retune`, `exit_t`, `lamp`, `do_<verb>` | the panel's values beyond the record, the census search, the hive's retune, a goal session's projected exit, the console lamp, and a v2 verb's effect (`do_<verb>(H, hive, dev, slot, arg, by, conn)`) |
```

---------------------------------------------------------------------------------------------------------------------

## 4. `docs/hollow.md` - section "### The device framework (devices.py)": a paragraph after the one ending `The panel protocol is above.`

```
**The session clock** (integration F-1, audit F3 and F4). `put`, `put_record`, `transfer` and a kind's new session set
her session's end, `ah["end_t"]` = now + `session_s` (an end she keeps from a re-assignment is never exceeded),
mirrored in the index's taken record; from then on it is only ever lowered (`devices.lower_end`; the panel's monitor
refuses any act that would make it later - a care verb that slows a goal session lowers it to the projected finish at
the hive's rate, F4). At her end the kind eases her instead of its procedure (`ease`), the kind's `session_done` runs
once (F4: a goal session eased before its goal counts as complete for scheduling - the Memory Loom marks the reading
read, what it took so far all the hive learns; the Echo Cistern marks nothing, its goal being her voice kept) and the
hive is asked to move her on (`cantor.ask(..., "done")`, every 30 clock s while no order or pending move of the hive's
already moves her; out of the world in a factory hive only the Cantor v2 is asked - `ask_v2` - since the v1 floor's ask
would move her at once past the background's pending moves); half a game hour on (`devices.HELD_BOUND`) with no move
the restraints open and she is set down at the device's stand (`release(n, "bound")`), her order kept - a Keeper still
comes for her; a crowned worker's crown comes off with the bound, quietly (`holds.crown_off(..., "bound")`), so
nothing walks her straight back into a new shift. Out of the world the kind's `bg` runs only up to her end
(`register` wraps every kind's resolved `bg` - its own, one inherited from an unregistered base, or Kind's no-op:
`_session_bg`) and the same ask and bound follow (`Devices.session_out_bg`); the bound waits while a move is under way
for her (it lands at its ETA) and a place a pending move reserved is nobody else's (`Devices.free_slot`). The bound
falls at the end of her place's turn in the background (its cadence: 1, 20 or 120 clock s) unless the background works
the place up to the bound's own time (`Devices.bounds_due` lists them in time order). Places of recovery are never held
to it (their stay is the care); a kind with no session length has no clock. An older save's hold gets an end lazily, a
short grace spread by her id.

**The RX rule** (integration F-2, audit D4). Every way out of a device but death - freed, rescued, the floor, the bound,
power, gone, escape, a transfer, out of the world - runs the kind's `give_back` first and its `on_free` after
(`Devices._leftovers`); her body is held to what it was before the release (`hold_marks`, `devices.body_worse` names
the fields): no body field worse after a release than before it - blood, water, food, toxins, drink, air, temperature,
her organs, every part's wounds, bleeding and pain, the harmful effects (sedation, hallucinogens, paralysis), her
condition (`COND_WORSE`: hunger, thirst and nausea never higher, energy and stamina never lower) and her consciousness -
whatever either hook did (put back, counted in `GUARDED`); a player's verb is held to the same fields, a kind's own
procedure (which does tire a worker) to the vitals' hard marks and to no wound. A crowned worker's crown comes off with her
release inert and quietly (`holds.crown_off(..., "released")`: no prise - no head pain, sedation, convulsion or scar -
her belief in it gone; the inert crown to whoever freed her). Her mind's record of the captivity (`hollow_scar`, the
hold's own) is not a body field and is the same for every device.

**The one alarm door** (integration F-5/F-6). Every alarm a player's act raises goes through `alarm.raise_alarm`
(re-exported by `devices`): a woman freed 0.35 (`manager.on_freed`), each later woman of a mass release 0.10, the
frame's halt 0.05, the dynamo's jam 0.1 with its bang, a crown a rescuer prises 0.35 (`holds._alarm`); a crown that
comes off with her device's release raises nothing of its own (the release raised the one alarm). With the player in
creative mode nothing is raised, counted, heard, told to the hive's minds or recorded (`alarm.record`, the device's
`sab`) - crowned workers included. `manager.debug()` shows the guard's refusals (`devices.REFUSED`) and the monitor's
undone acts (`panel.MONOTONE` - any count is a kind's bug).
```

---------------------------------------------------------------------------------------------------------------------

## 5. `docs/hollow.md` - section "### The safety layer (devices.py)", "The verb guard": its last sentences replaced

Old: from `` `panel_spec` drops any action a kind offers that it did not declare a player's verb; `` to `` and `act`
gets `slot` None for a device-level verb. `` - replace with:

```
The panel's offers are the engine's (`panel.Offer`, per browser: the enabled verbs of the view it last sent - its tab
and its place); an `hdev_act` passes the engine's order of refusal (not a declared player's verb, no panel of this
device open, not offered, a bad argument - junk `arg` - or a hold out of order - junk `ph`) before anything reaches a
kind; `Devices.verb_refusal` keeps wave 0's first three steps on those offers. A place is an occupant's slot or None -
a device-level verb's own place (`devices.verb_slot`): an offer of one never authorises the other.
```

---------------------------------------------------------------------------------------------------------------------

## 6. `docs/testing.md` - section "## The suite", the table

(a) The row of `python tests/test_hollow_panel.py` (WP-11's delta 3): replace its first cell and append to its last:
first cell `python tests/test_hollow_panel.py [--unit] [--world]`; time `--unit` ~3 s, `--world` ~5-6 min; append to
"proves":

```
; the panel wired into devices.py (WP-21): the seven messages through the manager's door, Devices.step / push /
send_panel reaching the engine, wave 0's verb_refusal on the v2 offers; register (a table compiled, a bad one refused,
a v1 verb named for harm made the hive's, every kind's resolved bg held to the clock); the RX rule through every way
out (give_back then on_free, death gives nothing back, a rogue give_back or on_free put back, out of the world with her
record, a crowned worker's crown off with her release quietly); the session clock (end_t at put and put_record,
mirrored; lower_end only lowers; no verb raises it; at her end the ease and the ask, every 30 s; the bound at end + half
a game hour, her order kept, a crowned worker's crown off with it; out of the world the bg up to her end, no v1 floor ask
in a factory hive, the bound waiting for a pending move, reserved slots kept); audit F4's eased goal session (a Memory
Loom reading cut at its end counts as read, session_done once, one set of gaps, in and out of the world); the menu's
free_panel and free_person's refusal; the alarm door (0.35, a mass release's 0.10, nothing in creative, holds' crown
alarm through it); the player's presets through player.json. --world: a large v2 hive in a real world - every device's panel opened through the session and kept open
30 real s of the world's ticks (in groups within reach, tabs and places cycled: none closed, every spec <= 16 KB, the
live diffs arriving), one release end to end per holding kind through the real door (the frame halted and the
Dynamo's drum jammed first: out, alive, let go, her body no worse), manager.debug()'s counters, no error in the loop
```

(else: add the row with that text after the row of `test_hollow_panel_math.py`).

(b) A new row after it:

```
| `python tests/test_hollow_controls_fuzz.py [--full] [--kinds a,b] [--skip S4]` (`FUZZ_N`, `FUZZ_SEED`) | ~40 s (`--full` the nightly matrix) | CONTROLS 7.2: the player never starts or intensifies harm - every message through the real door on stand-in hives with real people, the 14 live kinds (through the legacy adapter until their tables) and the panel suite's stand-in tables: F-4 (conscious_floor 0, the validator), every table compiles, F-8 (no up-dial at its cap raises exposure); FUZZ_N walks a kind (default 60, a rotating seed per kind per run, printed) of 30 steps - work in and out of the world, hive levers, verbs from the offers of every tab and place with limit / current / step / random / junk arguments, cosmetics and presets, junk - judged by I-MS over every occupant (held_s to the projected exit, held_after, ends, places, procedures, switches, dials, bodies, MONOTONE), I-RX, I-GUARD (spies on every do_<verb>, act and free), I-QUIET, I-TRAP, I-OUT (free or the override, else a search over the release verbs on a twin); I-PREFIX over every release sequence's prefixes; the v1 Dynamo's jam is no trap (every walker freed on a jammed drum); I-CARE against hivetwin over each verb's full window, the hive's decisions held, and with a FAILED deck; the hive's own answer to it (the Cantor deciding) by audit F1(2) - its hours held, women held, planned hours and summed harms never above its twin's, a turn given to another woman allowed, to nobody past the worst-off of the twin hive (a check with the Cantor v2, PENDING for WP-22 with the v1 Cantor), proved by three answers of the hive's own hand; the twins share their luck (what a held woman's step rolls is her place's at that moment); I-CARE reads thirst and hunger by their true peak from the level a held woman is fed at (`devices.FED_MAX`) and by their climb, never by where the feeding cycle stands at a beat's end; a FAILED deck is darkened through the ledger's own window; U-EXP (an honest drawer passes, a liar is caught) |
```

(c) The row of `python tests/test_hollow_safety.py`: in its "proves" cell replace

`the verb guard - every kind's panel verbs declared with a class, and for every kind every undeclared verb (harmful words, junk, other kinds' verbs, the hive's own) and every declared one the panel did not offer (no panel open, closed, another browser's, disabled, another place's) reaches nothing (2600 sent: no act, no free, nothing changed)`

with

`the verb guard on the panel v2 offers - every kind's verbs declared with a class, and for every kind and every tab every undeclared verb (harmful words, junk, other kinds' verbs, the hive's own) and every declared one the panel did not offer (no panel open, closed, another browser's, disabled, another place's or tab's), with junk arguments and junk phases, reaches nothing (20,096 sent: no act, no free, nothing changed)`

and replace `no death in a device, no vital past its hard mark while held in a working device, no intimate part ever touched`
with `no death in a device, no vital past its hard mark while held in a working device, no intimate part ever touched (the floor's let-outs counted as they are said)`.

(d) The row of `python tests/test_hollow_creative.py [seed]`: replace `a freed captive and a broken hive block alarm nobody;`
with `a freed captive and a broken hive block alarm nobody; the I-ALARM pair - a sabotage and a free through a device's own panel raise the alarm, tell the minds, leave a record and make a noise in survival, and none of it in creative mode;`.
