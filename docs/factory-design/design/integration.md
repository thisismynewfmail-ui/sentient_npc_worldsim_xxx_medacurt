# Integration: the four factory designs reconciled into one contract (binding)

Owner: INTEGRATION. Binding inputs: `decisions.md` (the request, the content boundaries, the decisions and amendments)
and `selection.md` / `selection.json` (the 33 kinds). Reconciled here: `layout.md` (LAYOUT), `economy_minds.md`
(ECONOMY), `controls.md` / `controls.json` (CONTROLS) and `client_arch.md` (CLIENT), written in parallel, each assuming
interfaces of the others. Repository read at `a299dc3` (wave 0 merged: the verb guard, the vital floor, fed workers, one
door to a body part; `hollow-factory` at `471de3e`; `factory-gen` still at `a299dc3`, so nothing of generator v2 is
committed yet). Scratch for this document: `/tmp/claude-0/s/700943689241/scratchpad/factory/plan/` (`kinds_all.json` -
every design's per-kind rows side by side; `verbs.json` - the controls tables flattened; `tools/gather.py`).

**How this document binds.** Where it and any of the four designs disagree, this document wins. Where it is silent, the
design that owns the domain (1.0) stands as written. Every resolution names who changes what. Names follow `layout.md`
wherever that costs nothing (generator v2 is being built from it now: its plan schema is not changed anywhere below; every
addition is to messages, tiles and records, never to `build_hive2`'s output).

Contents: 0 the resolutions in one page - 1 the conflicts and their resolutions (1.0 who owns what, 1.1 names and keys,
1.2 counts, 1.3 protocols, 1.4 framework rules, 1.5 ownership of state, 1.6 what was assumed and specified nowhere) - 2 the
canonical per-kind table (47 kinds) - 3 the canonical interfaces (KindSpec with one example in full, the plan keys, the
plan message, panel v2, fx, resources and items, med and body fields, snapshot and tile fields, effect keys) - 4 what is
still open, and who decides.

---------------------------------------------------------------------------------------------------------------------

## 0. The resolutions in one page

1. **Owners.** LAYOUT owns the plan, room keys, block rows, anchors and the doctrine x size table; ECONOMY owns the
   `KindSpec` registry, resources, rates, sessions, chores, minds and recovery; CONTROLS owns verbs, the guard, panel v2
   (protocol, widgets, value sources), alarm levels and two framework rules (the session clock, the RX rule); CLIENT owns
   the browser, pose names and the tile's visual state keys. The registry (`kindspec.SPECS`) is the one place a kind is
   declared; it is filled from those four owners exactly as section 2 lists.
2. **Names.** Decks are the integers 0 (surface), 1, 2, 3 everywhere, the browser included (no `'surface'` string; a hive
   without a plan has deck `null`). Halls are LAYOUT's room keys (`hub`, `tally_room`, `shelf_n`/`shelf_s`, `landing_d1`,
   `sanguine`, `recovery`, `cognition_vault`, ...): ECONOMY's hall names (`intake_hub`, `count_room`, `breath_hall`, ...)
   are retired. Blocks are LAYOUT 8.5 (ids 485-517, `hollow_socket` 518). Poses are CLIENT's (`shelfward`, not `niche`;
   `throatway`, not `capsule`). Verbs are CONTROLS'. Chore jobs and resource keys are ECONOMY's. Tile state keys are
   CLIENT 6.0b's (ECONOMY R2's and CONTROLS' `st.` names are renamed onto them, table 2.2).
3. **The tile carries only what the browser draws** (`dev["st"]`, stepped); a device's private state is `dev["proc"]`,
   its dials `dev["p"]`, its lock epochs `dev["locks"]`, its sabotage records `dev["sab"]`. The tile gains `lk` (looks per
   slot), `g` (static geometry: `sc`, `ax`, `var` and the I-3 fields) and publishes `fault`/`broken` from the record;
   `pw` is the device's deck bank.
4. **Counts.** `sentient/hollow/hive2/table.py` is the single source of the doctrine x size table; `KindSpec.place` is
   dropped. ECONOMY's Somnarium change is adopted: 2/3/5 rows (labour +1 in medium and large) with `GROW["somnarium"] = 0`
   (caps 2/4/6) - the Night Ward is unchanged in every size; a large labour hive fills its sixth row position.
5. **Panel v2 is CONTROLS' protocol verbatim** (`hdev_open` v2, `hdev_focus`, `hdev_act` with `arg`/`ph`/`rid`,
   `hdev_live` every 0.5 s, `hdev_result`, `hdev_find`/`hdev_found`, `hdev_preset`/`hdev_presets`). CLIENT's `hdev_ui`,
   `val`, `sec`, `actions[]`, `occ[]` and its widget vocabulary are retired; its renderer implements CONTROLS' 30 widget
   types in `devpanel.js` + `widgets.js` (CLIENT's file plan), with `panel_math.js` and the glyph strokes in `anchors.js`.
6. **The plan message** is LAYOUT 20.6 plus `wells` for the Bell-Well and the Spark spire, `halls[].name`, `stations[].s`
   (metres along the run), `tanks` and `buds` (dormant growth alcoves); a new `levels` message carries the hive-wide values
   the browser draws (deck power, torque, tank levels); growth progress travels as `bud` messages.
7. **Framework rules adopted for every kind**: CONTROLS' session clock (`ah["end_t"]`, only ever lowered), the RX rule
   (`Kind.give_back` on every way out but death), one alarm door (`devices.raise_alarm`, silent in creative mode),
   `conscious_floor` 0 for all 47 (the validator refuses more), a ladder of stops with the session end beside the device's
   own stops, surface devices on deck 1's power, heat, nerve, calm and ambient.
8. **Gaps filled**: who writes the looks (`tile.lk`), the aliens' `tend`, every fx, the `levels` and `bud` messages, the
   `service`, `breathe` and derived `restart` chores, the dial/lock/sabotage records, the Hollow's social line logs for the
   panel, the panel's unit conversions, the Ganglion's `tap` event, the `called` and `band` snapshot flags, the tools API,
   and a v2 Maw that bands instead of burning (no mark that scars, in any hive - boundary 4).
9. **Still open** (section 4): tuning numbers (ECONOMY's harness), the Echo Cistern's kneel (a pre-existing pose outside
   boundary 5's list: CLIENT with the owner), tank levels live or static (CLIENT), a Mask's bait leaving into a town
   (ECONOMY, town_watch), and a short list of playtest values.

---------------------------------------------------------------------------------------------------------------------

## 1. The conflicts and their resolutions

### 1.0 Who owns what (the tie-breaker for anything below)

| domain | owner | the others read it, never redefine it |
|---|---|---|
| generator v2, the plan schema (`layout.md` 15), room keys, `rooms[].sees`, portals, routing, activation, siting, stamping | LAYOUT | everyone |
| block rows (`HOLLOW_DEVICE_DEFS` label, shape, rgb, light; ids), anchors, stands, `sc`, `fp`, `path`/`wheel`/`hub`/..., consoles, growth slots, tanks, tubes | LAYOUT | ECONOMY (`KindSpec.block` copies the row), CLIENT (draws inside `fp`) |
| the doctrine x size table (`hive2/table.py`: TIERS, NAMES, BASE, PLUS, GROW) | LAYOUT (numbers from the selection, amended by 1.2) | ECONOMY (wants, prefill), the tests |
| the `KindSpec` schema and registry, resources and their rates, stores, trays, sessions (lengths), exits, entries, fit, med fields and recovery, chores (job names), minds (modes, events, will flags, lines), ambient, social, the Cantor, background, growth | ECONOMY | CONTROLS, CLIENT |
| verbs (names, classes, sequences, locks, dials, needs, alarm levels), the guard, panel v2 (messages, widget schema, value sources, `panel_math`), presets, phrases, the session-clock rule, the RX rule, override, overload, the alarm door | CONTROLS | ECONOMY implements the hooks its kinds need |
| browser code and files, pose names (`hold.k`) and poses, the tile's visual state keys and encodings (`st`, `lk`), stand-ins, chore animation styles, fx visuals and sounds, budgets | CLIENT | ECONOMY publishes the keys; LAYOUT feeds the geometry |
| `devices.py`, `dev_basic.py`, `hooks.py`, `manager.py` framework edits | the owner of each rule named in 1.4 / 1.6 | - |

### 1.1 Names and keys

**N-1. Deck ids.** LAYOUT 1.1 adopted integers 0 (surface), 1, 2, 3; the prototype writes `"d1"`; ECONOMY's R1 `deck`
column uses `1|2|3|"every"|"surface"`; CLIENT 3.2/3.7 uses `'surface'` for the camera's deck and `0` for "a v1 device".
*Resolution:* integers 0-3 in every plan field, record, message and API, the browser included. `KindSpec.deck` is a tuple
of the decks a kind may be placed on (section 2: `throatway` (0, 1, 2, 3), `vigil` (0, 1, 2, 3), `ganglion` (1, 2, 3),
`consoler` (1, 2), `vine` (0, 1, 3), `rest` (0, 1, 2, 3)); a device's own deck is `dev["deck"]` from its spec. In the
browser a device of a hive without a plan (v1) has `deck = null` and is never culled; the camera's deck is 0-3.
*Why:* one encoding; `0` already means the surface in LAYOUT's `deck_of`. *Changes:* CLIENT `decks.js` (`'surface'` -> 0,
`0` -> `null` for no plan); ECONOMY R1; the prototype's strings map 1:1 (LAYOUT, already adopted).

**N-2. Hall (room) keys.** ECONOMY R1 names halls from the selection (`intake_hub`, `count_room`, `shelf_wards`,
`intake_lane`, `atelier_faces`, `breath_hall`, `sanguine_hall`, `recovery_wing`, `column_mid`, `gut_hall`,
`wrights_studio`, `stations`, `long_throat`, `column_landing`); LAYOUT's plan has its own room keys. *Resolution:*
LAYOUT's keys, everywhere (`dev["hall"]`, `KindSpec.hall`, the ambient record, the plan message's `halls[].id`). The map:

| ECONOMY R1 | LAYOUT room key | ECONOMY R1 | LAYOUT room key |
|---|---|---|---|
| `intake_hub` | `hub` | `recovery_wing` | `recovery` |
| `count_room` | `tally_room` | `column_mid` | `landing_d2` (the Heart's console; its body in `column_core`) |
| `shelf_wards` | `shelf_n`, `shelf_s` (a tier's own gallery) | `choir_crown` (lattice) | `cognition_vault` (murmur, organ, nexus stay `choir_crown`) |
| `intake_lane` | `lavage_lane` (the second colonnade: `shelf_s`) | `gut_hall` | `landing_d3` (palate), `gut_annex` (vines) |
| `atelier_faces` | `atelier` | `wrights_studio` | `wright_studio` |
| `breath_hall` | `landing_d1` | `stations` | the station's room (`courtyard`, `intake`, `landing_d1..3`, `hub`, ...) |
| `sanguine_hall` | `sanguine` | `long_throat` | `throat_d2`, `throat_d3`, the spokes `spoke1_*`, `spoke_d2_*`, `spoke_d3_*`, `vestibule`, `courtyard` |
| `column_landing` | `landing_d1..3` | `racks`, `paddock`, `bell_well`, `flight_works`, `mill_gallery`, `warm_gallery`, `lower_ward`, `root_hall`, `coil_hall`, `mill_hall`, `galley_hall`, `well_hall`, `night_ward`, `atelier_hands`, `deep_rock`, `loom_hall`, `mending_hall` | unchanged |

*Why:* the generator agents are writing these names now; the economy reads halls only for adjacency, ambient and
growth. *Changes:* ECONOMY R1/R8 text and the ambient record; the docs.

**N-3. Block rows.** ECONOMY R1's `block` column (e.g. carousel "cube 7", shelfward "cube 4", lung "cube 6", orrery
"chair 6", galvanic "cube 8") and CLIENT 6.0's "anchor (shape)" column (e.g. tally "carpet", lung "chain") disagree with
LAYOUT 8.5 for 32 of the 33 kinds (the shape for 15, the light for 31); CLIENT 3.9 also assumes a Vigil's block light of
10 (LAYOUT 6, ECONOMY 11). *Resolution:* LAYOUT 8.5 is the block row for every new kind (label, shape, rgb, light), ids 485
upward in the selection's order (485 `carousel` ... 517 `ganglion`), then `hollow_socket` (518). ECONOMY 4.2 gave rgb to
CLIENT, but CLIENT specifies none: LAYOUT's rgb stands. `KindSpec.block` copies the row; R-1 checks it. CLIENT's anchors
are LAYOUT's (see N-5b for what moves in the models); the Vigil's block light is 6 (LAYOUT proved its light coverage with
its rows), her living light (`st.lt` 6..14 through `uLamps`) is the browser's. *Why:* a block's shape decides nav and
walkcheck (carpet walk-on, stool/chair seats, cube machines) - LAYOUT proved its plans with these shapes. *Changes:* ECONOMY R1, CLIENT 6.0 column
"anchor (shape)".

**N-4. The console block.** CONTROLS 8 asked for a new `hdev_console` block or a tagged plate; LAYOUT chose
`hollow_socket` + an `hpart` tile. *Resolution:* LAYOUT's. `Devices.at(cell)` resolves an `hdev` anchor or any cell whose
tile is `{"type": "hpart", "dev": id}`; `hive["consoles"]` (copied by `_found` from `plan["consoles"]`, keys
`"x,y,z"` world cells, values device ids) lists the sockets LAYOUT guarantees within 7 m of a standing cell; the panel's
distance checks use the cell it was opened from (CONTROLS 2.3). No `hdev_console` block exists.

**N-5. Pose names (`hold.k`).** ECONOMY R1 proposed `niche` (shelfward) and `capsule` (throatway); CLIENT 5.4 uses
`shelfward` and `throatway`; the rest agree; the Arbour is (`arbour`, `healer`). *Resolution:* CLIENT's names (CLIENT owns
poses; ECONOMY R1 calls its names proposals). New fixtures (tally, censer, carillon) have `pose = None` (not in
`HOLD_KINDS`); the 14 keep their v1 strings, fixtures included (`vine`, `skinvat`, `rest`, `nexus`: unused, kept so the
registry rows reproduce v1). `HOLD_KINDS` += the 31 names of CLIENT 5.4.

**N-5b. Anchors versus model origins.** CLIENT 6.0 put several anchors where LAYOUT does not (the lung and the heart on
the column axis, the orchard at its trunk, the lattice at the vault's centre, the galley at the hull's centre, the
stepmill at stall 0, the drover at the ring's centre, the ignition at the spire, the shelfward at niche 0 - LAYOUT: throne
0 at bearing 30, the deck-2 landing console, couch 0, the throne at bearing 180, bench 0, the axle end, a console at the
track, pedestal 0, niche 4). Ring kinds' first seats also sit at bearings that a cardinal `f` cannot express.
*Resolution:* LAYOUT's anchors stand (8.2 wins, as LAYOUT 1.1 says); the browser no longer derives seats or model origins
from fixed local tables: the tile's static `g` carries `sc` (every slot's body frame relative to the anchor) and `ax` (the
model's origin relative to the anchor), section 3.8. `KIND.seats` stays as the gallery's default for a demo device only.
*Why:* LAYOUT varies rings and rows by size, doctrine and hall; one source (the server's `body_at`) keeps stand-ins and
live women on the same seat, and the I-6 agreement test becomes exact. *Changes:* the framework's `tile()` (ECONOMY's
framework wave), CLIENT `atOf`/`slotFrame`/stand-ins read `g.sc`/`g.ax`.

**N-6. The tile's state keys.** Three sets exist per kind: ECONOMY R2 `st` (e.g. carousel `on, ang, gate, bell, jam,
tq`), CLIENT 6.0b (carousel `k, tq, act, mute, pane, jam, lock`) and the `st.`/`s.` sources in CONTROLS 4.x (carousel
`st.angle, st.halt, st.locked, st.pace, s.station, s.cuffs, s.verdict`). *Resolution:* the keys the browser reads are
CLIENT 6.0b's names, ranges and steps (the visual state contract), plus the generic keys of N-7; ECONOMY's and CONTROLS'
names for the same quantities are renamed onto them (table 2.2); everything else a kind keeps is private:
`dev["proc"]` (panel source `pr.<key>`), per place `dev["proc"]["s"][slot]` (source `s.<key>`), dials `dev["p"]` (source
`p.<dial>`), lock epochs `dev["locks"]`. *Why:* the tile goes into chunk payloads and every `hdev_state` broadcast; the
existing kinds already keep their process in `dev["proc"]` (`dev_frame.py`); ECONOMY asked CLIENT to confirm its keys
(12.3), CLIENT asked ECONOMY to publish its table (I-4), CONTROLS allowed renames ("keys may be renamed, behaviour not").
*Changes:* ECONOMY R2 `st` column (section 2 replaces it), CONTROLS' source strings, `KindSpec.st` = the published keys.

**N-7. Generic tile keys.** CLIENT reads `on`, `fault`, `broken`, `gr`, `dorm` in `st`; ECONOMY stores `fault`,
`broken` on the record and `st.regrow` during regrowth; there is no record for a dormant alcove. *Resolution:* `tile()`
publishes `st.fault = 1` / `st.broken = 1` from the record when set; regrowth progress is `st.gr` (ECONOMY's `regrow`
renamed); `dorm` is dropped (dormant alcoves are `buds` in the plan message, P-1); `st.clue` (lock clues, P-6) is generic;
`on` is the procedure flag as in v1 (`dev["on"]`, the power flag, shows as `pw = 0`).

**N-8. Verbs.** ECONOMY R7 gave provisional verb names (care "ring governor down", sabotage "shift the counterweight",
loot "a Haem Flask"); CONTROLS 4.x declares 258 named verbs. *Resolution:* CONTROLS' names and classes (section 2.2);
R7's names are void; R7's effect keys survive as normalised in N-9. The framework adds `dial` (care) to kinds with dials,
`override` (release) to kinds with a multi-step release, `ov_open`/`ov_push` (sabotage) to overloadable kinds; the hive's
own levers are declared `"hive"` and never offered: `restart`, `unjam`, `retune`, `rekey` and the kind-named ones
(`rebalance`, `rethread`, `unbind`, `regrow`, `spark`, `refill`). `KindSpec.verbs` and `KindSpec.effects` are filled
by `panel.compile_controls` from the kind's `Controls` table (CONTROLS 8; ECONOMY 4.2 agrees), so `Kind.verbs` (wave 0's
guard) is derived and R-2 compares it. The 14 existing kinds take CONTROLS 4.4's tables (e.g. the frame gains `rinse`,
`choke`, `gem`; the vine `bowl`; the nexus `smear`): `tests/test_hollow_safety.py`'s `sec_verbs` is updated with them.

**N-9. Effect keys.** CONTROLS 8.1 uses ECONOMY 2.11's keys and proposes `freeze:census:<h>`, `shift_cut`,
`stale:reading|voice|face|alloc`, non-numeric amounts (`stock_spoil:resin:all`, `:tray`, `:flask`, `:session`),
`line_zero` on things that are not hive lines (`mainspring`, a deck's `calm` share, `flow`) and `take <res> <n>`.
*Resolution:* all accepted under one grammar (3.9): amounts may be a number or `all` (the device's own store), `tray`,
`flask` (the current flask or cycle), `session` (the current session's yield); `line_zero:<line>[@deck|@dev]:<h>` holds a
line at its sabotage floor (`SAB_FLOOR`: sap 0.2, flow 0.2, rhythm 0.3, everything else 0) for `h` game hours, `h = 0`
empties a stored line now and lets production refill it; `take:<item>:<n>` gives the item and debits the stock or tray
behind it (3.6). Each
effect names the one chore that undoes it (3.9), which fixes the restart list (N-10).

**N-10. Chore jobs.** ECONOMY R6 names the jobs; CLIENT 7.3 animates its own proposals (`load`, `receive`, `crank`,
`lancet`, `retest`, `round`, `grille`, `spouts`, `breath`, `free`, `tune`, `score`, `lines`, `arch`, `floor`, `drains`,
`clutch`, `seat`, `reel`, `tend`, `belt`, `ground`, `pacer`, `thread`, `bobbin`, `vial`, `dose`, `dress`, `bleed`, `bridge`,
`pile`, `valve`, `feed`, `send`, `unstick`, `glass`, `stalk`, `shift`); CONTROLS needs a Wright's service round that
retunes dials, re-keys forced locks and finds quiet sabotage, and a Keeper who re-engages a halted carrier; ECONOMY 6.5
uses a `breathe` chore its R6 table lacks; 2.8 names `haul` (R6: `goods`) and a Drone's `sort`. *Resolution:* ECONOMY's job
names; R6 gains `service`, `breathe` and a derived `restart` list (3.9: every kind with a `stop` effect or a care halt -
carousel, lavage and drover also by Keepers); the Yoke's fouled valve is a `stop` (CONTROLS 8.1) so the Yoke moves from
`unjam` to `restart`; `haul` is `goods`; ECONOMY 3.3's `upgrade` is R6's `apply`; `sort` is a Drone candidate (no ChoreSpec: it has no
device); the `wall` chore is G-19's. The aliens'
snapshot `tend.j` uses the job name, or one of the action names `put`, `take`, `read`, `round`, `call`, `launch`,
`inspect`, `study` when an action (not a chore) works at a device. CLIENT's `service` tables are re-keyed (table 2.4);
`dose` is dropped (a unit's serum is booked at departure, no visit). `ChoreSpec.anim` is the server's `npc.anim` (`'work'` for
every device chore, as CLIENT 7.1 keeps it); the browser's motion is CLIENT's `KIND.service[job]` style.

**N-11. Resource keys and their place.** The selection writes `clot-silk`, `town-dust`, `hush resin`, `hive['stock']`,
`hive['lines']`, `hive['study']`, `st.tray`; ECONOMY writes `clotsilk`, `towndust`, `resin`, `hive["eco"]["stock"]`,
`["line"]`, `["study"]`, `dev["tray"]`; CONTROLS reads `stock.<key>`, `line.<key>`, `study.<key>` from ECONOMY's records;
CONTROLS' `flow` widget colour names include `silk` and `power`. *Resolution:* ECONOMY's keys and places (3.6); the
widget's colour names are colours (`silk` = clot-silk broth, `power` = the conduit), not resource keys.

**N-12. Item keys.** *Resolution:* the selection's 13 new keys (`haem_flask`, `clot_silk`, `ichor_vial`, `serum_vial`,
`bloom_flask`, `hush_resin`, `hive_band`, `mimic_reel`, `design_slate`, `hand_spool`, `drip_flask`, `home_gel`,
`voice_reed`) and the reused ones (`lumen_cell`, `thrall_crown`, `chitin_plate`, `neural_silk`, `gem_*`, `hollow_gel`,
`salt`, `splint`, `hive_sigil` - all present in `sentient/items/items.py`). `home_gel` is one key whose instance carries
`name="Gel of <town>"` and `town=<id>` (`items.make(key, n, **kw)` keeps them; `items.py:429` already shows
`inst["name"]`) - the selection's open "per-item name" is closed. ECONOMY R7 "her inert crown" = `thrall_crown` from the
v1 crown-off path (a release step, not loot: CONTROLS). The item <-> stock map is 3.6.

**N-13. Panel message and widget names.** CLIENT 9.1 assumed `hdev_ui`, `val`, `sec`, `head: {gauge, glyphs}`, widget
`id`, `actions[]`, `occ[]`, `fields`, `presets: {list, builtin}`; CONTROLS 2.1/2.4 specifies `hdev_live`, `vals`, sections
as `section` widgets with `kids`, `head: [widgets]`, `alien: {name, tr, g}`, widget `w`, buttons as widgets with
`{en, why, cd}` values, the slot map as a widget, `cos`/`cfg`, `presets: [{name, builtin, cfg}]`. *Resolution:*
CONTROLS', verbatim (CLIENT 0.3 I-9 itself says CONTROLS is authoritative); CLIENT's `SCHEMA` adapter is not needed and is
not written. The full difference list is P-3.

**N-14. File, function and module names.** *Resolution:* `build_hive2` (ECONOMY R-8 wrote `build_hive_v2`);
`hive_gen.py` is v1 itself (ECONOMY 4.5 wrote `hive_gen_v1.py`; LAYOUT 16 pins it by sha1); LAYOUT's `KINDS2[kind]` is
`kindspec.SPECS[kind]` (until `kindspec.py` lands, `hive2/table.py` carries the prototype's `SLOTS2`, LAYOUT 22.2); the
panel renderer is `web/js/hollow/devpanel.js` (rewritten; exports `devicePanel(game, m)` with the API of CONTROLS 6.3:
`refresh`, `onLive`, `onResult`, `onFound`, `onPresets`, `onState`, `tick`) + `widgets.js` (CLIENT's file plan wins over
CONTROLS' `panel2.js`); CONTROLS' `glyphs.js` is folded into CLIENT's import-free `anchors.js` (`GLYPHS` = CONTROLS 2.13's
stroke table); `panel_math.js` sits beside them in `web/js/hollow/` (CONTROLS 6.2).

**N-15. Units on the panel.** CONTROLS shows `med.hb` in g/dL (9-15, floor mark 11.0) and `med.plt` in 10^9/L (100-400);
ECONOMY stores both as deficits 0..1 (the Orrery stops at hb 0.25, the Spinneret at plt 0.35); CONTROLS' Orrery reads "58
ml/h" and "290 ml" where ECONOMY says 0.58 units a gh and 2.9 units a session. *Resolution:* the records keep ECONOMY's
deficits; `panel_math` gains `hb_gdl(hb) = round_d(13.8 - 11.2 x hb, 1)` (0 -> 13.8, the Orrery's stop 0.25 -> 11.0, the
panel's floor mark) and `plt_count(plt) = round_d(300 x (1 - plt), 0)` (the Spinneret's stop 0.35 -> 195); widget sources
become `pm:hb_gdl(med.hb)` / `pm:plt_count(med.plt)`; **1 haem unit = 100 ml drawn** (a Haem Flask holds one unit), so
CONTROLS' ml figures and ECONOMY's units are the same numbers. The vitals block's keys are CONTROLS' (`hr bp spo2 temp
pain stress con fear energy thirst hunger blood failing`), not CLIENT 9.3's (`pulse sys dia conscious`).

**N-16. The doctrine x size table's home.** ECONOMY 4.2 puts counts in `KindSpec.place` ("LAYOUT caps by geometry");
LAYOUT 1.1 says `table.py` "is generated from `KindSpec.place`"; `kindspec.py` must import nothing from the package
(ECONOMY 4.1) and does not exist yet while G1/G2 port `table.py`. *Resolution:* `sentient/hollow/hive2/table.py` is the
single source (TIERS, NAMES, BASE, PLUS, `large_only`, GROW, `count`, `cap`); `KindSpec.place` is removed from the schema
(the registry keeps `tier`, `deck`, `hall` and `doctrine` = wants and gate); readers of counts read `plan["counts"]`
(built) or `table.count()`; R-8 checks built plans against `table.py`. *Why:* decision 3 asks for "a per-doctrine x size
table", the architecture rule asks the registry for "deck/room placement and doctrine weights" - both hold; nothing is
written twice.

**N-17. One list of grown devices.** LAYOUT 13.3 keeps `hive["grown"] = [{"slot", "kind", "t"}]` (read by
`build_hive2(..., grown=)` so the stamp places them); ECONOMY 1.3/3.2 keeps `eco["growth"]["grown"]` for its cap.
*Resolution:* `hive["grown"]` is the one list (LAYOUT's; `H.grow_device` appends to it); ECONOMY's cap counts
`len(hive["grown"])`; `eco["growth"]` keeps only `queue`, `wear_t`, `plan` and the walls list.

### 1.2 Counts

**K-1. The Somnarium's rows.** The selection and LAYOUT 8.3 build 1/2/3 rows (labour +1 in medium and large; caps
2/4/5 with `GROW` 1); ECONOMY R8 (marked `*`, 10.3 item 2) needs 2/3/5 rows - a bed for every worker of the sleeping
shift (8-20 a shift), or labour's shift clock cannot run. *Resolution:* ECONOMY's counts, `BASE["somnarium"] = (2, 3, 5)`,
labour +1 in medium and large (unchanged), and `GROW["somnarium"] = 0`. Built: small 2 rows (8 beds) in every doctrine;
medium 3 (labour 4); large 5 (labour 6); caps 2 / 4 / 6. The Night Ward's vault is **unchanged in every size** (`zr` 68 /
74 / 80 from caps 2 / 4 / > 4, as before) and its six row positions (9 and 18 at z 65, 71, 77) already exist in LAYOUT 6.5 and the
prototype: a large labour hive simply fills the sixth, and has no Somnarium growth slot (the other large hives keep one).
*Proved here* with the prototype copied to `/tmp/claude-0/s/700943689241/scratchpad/factory/plan/proto_amended/` and only `table.py` changed: small, medium and large x
labour and harvest x seeds 1234 and 77 - counts equal to the table, lining 0 failures, every device stand reached, the
sixth row's stand (19, -36, 76) reached, 0 duck spots, rule D7 (`rail_check.py --all`): no open edge in any of the 15
doctrine x size hives. *Changes:* `hive2/table.py` (two numbers), LAYOUT 8.2/8.3 rows, ECONOMY R8 (already so). G1/G2
re-run `matrix.py` once.

**K-2. The other tuning changes of ECONOMY 10.3** (stored lines in batches, base loads, lumen, need-gated wants, transfusion
limits, perfusion, the loom split, salt, resin, vines, water units, lavage and grading times, press appointments, the
recovery reserve, care-critical overrides) change rates, not counts: no table row moves. The doctrine identity (`W` 1.3,
floor 0.3) lives in `KindSpec.doctrine.wants`.

**K-3. PLUS for the 14 existing kinds.** LAYOUT 8.3 applies a doctrine's PLUS to medium and large only, for old kinds too
(v1 applied the old kinds' PLUS to every size); ECONOMY R8 wrote "v1 COUNTS / PLUS". *Resolution:* LAYOUT's one rule for
v2 hives; v1 hives are frozen in `hive_gen.py` and keep v1 counts. ECONOMY's R-11 (v1 equivalence) is about v1 hives
only, so nothing conflicts.

**K-4. Crews, niches, consoles, growth caps.** Crews (ECONOMY 6.4: Keepers 6/9/12, Wrights 5/7/9, Drones 4/5/6,
Sentinels 3/5/7, plus the surface castes: 24/35/46 units) fit LAYOUT's rest niches (surface 30, deck 1 12, deck 2 10,
deck 3 8 = 60; overflow one deck up); growth caps (ECONOMY 3.2: 4/6/8 grown devices a hive) fit LAYOUT's growth slots
and ring alcoves (deck 2 four, deck 3 three, plus every unbuilt slot of a cap). No change.

**K-5. Counts for everything else** agree across the four designs (checked row by row against `table.py`): section 2.1
lists `BASE` s/m/l, the PLUS entries and the caps for all 47 kinds.

### 1.3 Protocols

**P-1. The plan message (LAYOUT 20.6 = CLIENT I-1).** The shapes agree. Four things CLIENT reads that LAYOUT did not send,
and one LAYOUT reserved that nobody draws: (a) CLIENT 3.7 lists the Bell-Well, the Paddock shaft, the Spark spire shaft
and the Spine as wells; LAYOUT sends `column` and `light`; (b) `halls[].name` (LAYOUT's `rooms` have no display name);
(c) `stations[].s` (CLIENT 3.9: a capsule's path position) is not a plan field; (d) dormant growth alcoves - LAYOUT 13.3
"the client draws a dormant bud", CLIENT 6 keys it on a tile's `st.dorm`, but no device record exists before
`H.grow_device` (ECONOMY 3.2); (e) LAYOUT 13.4's tanks ("reserved volumes the client fills") are not in the message and
CLIENT has no tank renderer. *Resolution:* the message (built by `manager` from the plan meta; no plan schema change)
gains: `wells` entries `{id: 'bell', box, decks: [1]}` (the Bell-Well's room box) and `{id: 'spire', box, decks: [0, 1]}`
(the spire shaft) - the Spine runs inside `column`; `halls[].name` from a fixed word-scanned table `hive2.ROOM_TITLES`
(default: the key, title-cased); `stations[].s` = metres along the station's `run` polyline from its first point to the
point nearest the dock; `tanks: [{id, kind, deck, box}]` (world); `buds: [{id, a, f, deck, kinds, gr}]` - every alcove of
`plan["alcoves"]` not yet grown, `gr` the growth progress of a queued growth there (else 0). A growth in progress sends
`{t: 'hollow', kind: 'bud', hive, id, gr}` whenever `gr` crosses a 0.05 step; at 1.0 the device record appears (tile,
`hollow_grow` fx) and the browser drops the bud whose cell now holds an anchor. CLIENT draws buds (a closed caul whose
membrane swells with `gr`, batched per deck) and tanks (fluid vessels from the part library, filled from `levels`, P-2).
Full shape: 3.3.

**P-2. Hive-wide values the browser draws (new `levels` message).** CLIENT's living hall dims with "the hive's power"
(3.9 `uHiveLive.z`), its belts move at a torque-driven speed (ECONOMY 2.8: `0.4 + 1.0 x torque` blocks a second), tanks
need levels - no design sends any of these. *Resolution:* `{t: 'hollow', kind: 'levels', hive, pw: [b1, b2, b3], band:
[...], tq, sap, water, pneuma, haem, gel, serum, resin}` (0..1, quantised 0.05; `haem`, `gel`, `serum`, `resin` as
stock / cap), sent by `manager` every 2 real s while a player is within 220 m of a v2 hive and anything changed, and once
with the plan message. Values: `ECO.view(hive)` (ECONOMY). v1 hives: none (today's behaviour).

**P-3. Panel v2: CONTROLS' protocol, CLIENT's renderer.** The two designs disagree on almost every name (N-13). Binding:
CONTROLS 2.1-2.16 verbatim. The renderer (CLIENT 9) changes accordingly:

| topic | CLIENT 9.1 / 9.3 assumed | binding (CONTROLS) |
|---|---|---|
| live values | `hdev_ui {t, pos, v, val}` at <= 4 Hz | `hdev_live {pos, sig, v, rt, focus, tab, vals}` every 0.5 real s, changed values only; once at once after an act |
| structure | `head: {gauge, glyphs}`, `tabs[].sec[]` with `w[]`, widget `id` | `head: [widgets]`, `tabs[].kids[]` (sections are `section` widgets with `kids`), widget `w`; `alien: {name, tr, g}` carries the glyph word |
| occupants | `occ[]` with `since`, `vit` | the `slotmap` widget (Held tab) and `h.who` (header); `vit` is the `vitals` widget |
| actions | `actions[{a, label, slot, enabled, why, cls, hold, arm}]` | buttons, toggles, phrases, sequence steps and dials are widgets; their values carry `{en, why, cd}`; the class is the widget's `cls` |
| cosmetics | v1 `fields`, `presets: {list, builtin}` | `cos` (fields), `cfg`, `presets: [{name, builtin, cfg}]`; `hdev_preset op` `load/save/delete/reset`; answer `hdev_presets {kind, list}` |
| acts | `hdev_act {pos, a, slot, arg?}` | `hdev_act {pos, a, slot, arg, ph, rid}`; every act answered by `hdev_result {rid, ok, code, text, need, prog}`; the control greys until then (2 s) |
| holds | a `hold` widget that sends once when full | `button` with `confirm: 'hold'`; `ph: 'down'` on press, `'up'` on release (or `'cancel'`); the server times it |
| dials | `valve`/`dial` sending `{a, arg: value}` | `dial` widget `{cur, range, en, why}`; sends `{a: 'dial', slot, arg: [p, value]}` on release |
| sequences | `{i, st: [done/now/wait/blocked], why}` | `{st: [[state, why, prog], ...]}`, states `done`, `run`, `ready`, `locked`; only `ready` steps clickable |
| locks | n tumblers of a 12-glyph alphabet, pattern drawn from `lockGlyphs` | five types (`match order timing pins align`), value `{st, tries, until, clue, t0}`, CONTROLS 2.10's patterns and 2.13's glyph script; the clue comes from the server (`st.clue` on the tile, `clue` in the value) |
| find | a `find` widget sending an act `{a, arg: text}` | `hdev_find {pos, q, by, page, rid}` -> `hdev_found {rows, page, pages, total}`; row verbs offered per row; "Mark on the map" = the existing `map_marker` |
| focus and tab | client-side | `hdev_focus {pos, slot, tab}`: the server computes only what is visible |
| widget types | `text kv meter gauge vitals spark wave flow ring map log seq lock valve dial toggle hold button color range check swatch select preset find` | the 30 of CONTROLS 2.4: `section slotmap gauge meter bars vitals spark wave curve flow map log readout list lamp dial button toggle phrases seq lock tray find face bones pins strip series ring note`; CLIENT's names map `text`->`note`, `kv`->`readout`, `valve`->`dial`, `hold`->`button` (confirm hold), `select`->a `cos` enum, `preset`->the Looks tab's presets block |
| vitals value | `{pulse, sys, dia, spo2, temp, pain, stress, conscious}` | `{hr, bp: [sys, dia], spo2, temp, pain, stress, con, fear, energy, thirst, hunger, blood, failing}`; bands and words from `panel_math.band` (identical in both languages) |
| text | client `DESC`, `OWN`, `MODE_WORDS` | v2 specs carry their own text from `panel_text` (server, word-scanned); the client tables stay only as the v1 fallback |
| class colours | the six classes coloured, unknown classes dropped | kept (CLIENT 9.3's colours; defence in depth behind the guard) |

CLIENT's build-once / update-in-place rules (9.2: keep tab, slot, scroll, drag, armed and held controls across a
restructure; `textContent` only; a malformed widget renders "-") are kept: they are the renderer's, and CONTROLS 2.2
requires the same.

**P-4. Live state of devices.** Unchanged from wave 0 and agreed by all: tile pushes as `hdev_state {pos, tile}` at most
every 1.2 real s per device, on joining (`send_states`) and with chunk payloads; the panel takes only `cfg` from it.
v2 adds nothing to the push path except the tile's new fields (3.8).

**P-5. Snapshot fields.** CLIENT reads `hold.k` per slot (I-6), `tend: {k, j, at}` on an alien at work (I-7), `called: 1`
on a captive walking a Carillon call (I-11) and `band: 1` on a banded captive (I-13); ECONOMY specifies none of them.
*Resolution:* `hooks.snapshot` writes them (3.8): `tend` while `HollowTend` or an action listed in N-10 works at a device
(ECONOMY, castes v2); `called` while `HollowCalled` runs (ECONOMY); `band` while `med.band` is set (ECONOMY); `hold.k` from
`KindSpec.pose` per slot (framework). The existing `mark` field stays for v1 marks until they fade (F-13).

**P-6. Glyphs and locks.** CLIENT 2.6 and `anchors.js` plan "the 12-glyph alphabet" and `lockGlyphs(key, n)`; CONTROLS
2.10/2.13 define 216 composite glyphs (6 per zone x 3 zones, 5 x 5 grid strokes), numerals, `glyph_word`/`glyph_num`/
`glyph_line` and server-side deterministic lock patterns (`fnv1a32` + `mulberry32`, twinned with `util.js`).
*Resolution:* CONTROLS'. `anchors.js` exports `GLYPHS` = CONTROLS 2.13's zone strokes and numerals, and the browser
draws lintel clues from `st.clue[lock_id]` (the server writes it; the browser never derives a pattern). `lockGlyphs` is
not written. The device models draw glyph lines with the same strokes (CLIENT 2.6's glyph strip texture is painted from
them).

**P-7. Effects (fx).** CLIENT 8.2 lists 15 new `hollow_*` kinds and assumes ECONOMY emits them (I-8); CONTROLS adds
`hollow_overload` and `hollow_hold_noise`; ECONOMY lists none. *Resolution:* the canonical list with fields, emitter and
reader is 3.5; CLIENT adds the two CONTROLS fx (an overload's sparks and shriek with no flash; a hold's rising noise at the
device); every emitter goes through `dev_cradle.fx` (128 m) or the framework's broadcast as today.

### 1.4 Framework rules (what one design needs from another, now binding for every kind)

**F-1. The session clock (CONTROLS 3.4).** Adopted. Every holding kind returns `Kind.session_s(H, hive, dev, slot, med)`;
the framework stores `ah["end_t"] = now + session_s` when a session starts (`put`, `put_record`, or the kind's own new
session; mirrored in the index's taken record) and only ever lowers it; at `end_t` the framework calls `Kind.ease`
instead of `Kind.tick` and `cantor.ask(H, hive, dev, nid, "done")`. Lengths are ECONOMY's (`KindSpec.session`: `cap_h`
for `session`, `pass`, `appointment`; the roster's 8 gh for `shift`; the volume cap converted at the hive's rate at the
start for volume-capped draws - Orrery 2.9 units, Bellows 300 ml, frame 800 ml; the kind's own cap for `stay`; the trip
plus at most 1 gh waiting for `transit`; none for `hold`). ECONOMY's exit rules keep their thresholds; a threshold can
only end a session sooner. `ah["end_t"]` is the one time-based stop; the rotation wording "4 gh -> niche" in R3 means
`cap_h = 4`. `cantor.ask(..., "done")` is honoured whatever the session's `min_h` (ECONOMY 5.5's `min_h` only stops the
allocator moving her early for a gain; it never holds her past `end_t`).

**F-2. The RX rule (CONTROLS 3.7).** Adopted: `Devices._leftovers` (wave 0) calls `Kind.give_back` then `Kind.on_free`
on every way out (freed, rescued, power, floor, transfer, intake, capture, admin, gone - not death); `give_back` returns
what the device holds of her body (the Orrery's bowl, the Spinneret's circuit, the Thorn's press, the Bellows' bladder,
the Bloom's circuit, the Orchard's line, the frame's gland) - in the world onto her body, out of it onto her blood clock.
The frame's behaviour changes (its gland's blood now always goes back). ECONOMY's kind modules implement `give_back`;
the hook and its test are CONTROLS'.

**F-3. The ladder of stops (ECONOMY 8.1 with F-1).** For every quantity a device moves: the device's own stop (it eases
itself) and the session end (`end_t`) < the Cantor's exit (<= 30 s) < the floor's soft mark (wave 0: eased, `cantor.ask`)
< the hard mark (let go to recovery) < lethal (never). A stop may equal its exit for a quantity that is not a floor vital
(the Orrery eases at hb 0.25 and the Cantor moves her at hb 0.25 at its next decision: ECONOMY R3 "exits at the same
marks"); an exit is always strictly below the floor's soft mark. Recovery kinds (orchard, arbour, somnarium, cradle,
berth) are never eased or let out by the floor. Wave 0's `RECOVERY = ("cradle", "berth")` becomes `kindspec.recovery_for(vital)` (ECONOMY
8.2). `test_hollow_floor2.py` F-L checks the order from the registry, the session end included.

**F-4. `conscious_floor`.** Dormant in wave 0 (`devices.py:1221`: a value > 0 would hold always, `rt["faint"]` is never
set); the selection's risk 11 asks for "the conscious_floor fix (Vigils and relays can faint)". *Resolution:* every one of
the 47 kinds declares `body.conscious_floor = 0.0` and the `kindspec` validator refuses anything else (no device keeps a
woman awake: the Vigil goes dark at its own stop and the relay lets her faint, ECONOMY R4). The dormant branch stays
untouched (no behaviour change in wave 0's code).

**F-5. One alarm door (CONTROLS 3.9).** ECONOMY 2.11 has `ECO.sabotage`/`take_loot` raise `on_alarm(..., by=player)`
and 2.8's vault reconcile raise `on_alarm("loot")`; CONTROLS says effects never raise and every panel alarm goes through
`devices.raise_alarm`. *Resolution:* CONTROLS'. `ECO.sabotage` and `ECO.take_loot` apply effects only; levels are
CONTROLS 4.x's (R7's provisional levels are void); the Vault Hall's reconcile is the hive finding missing goods:
`devices.raise_alarm(H, hive, "loot", 0.03, by=player, pos=chest)` at most once per 30 real s; `manager.on_freed`, the
frame's `halt`, the dynamo's `jam` and the organ's chord move to the door (CONTROLS 3.9). `raise_alarm` is CONTROLS'
(framework); its callers are everyone's.

**F-6. Creative mode.** *Resolution:* `raise_alarm` does nothing when `player_hidden(H.s)`, and no sabotage record is
written then (CONTROLS); besides, every new perception of the player goes through the same predicate as `alien_mind`'s
own sight: a Vigil's sighting of the hidden player is not relayed (`hollow_seen` not sent, no `on_alarm("seen")`), the
Tally never reports a band the player carries, and no Sentinel `answer` or Keeper candidate is raised by the hidden
player (ECONOMY). Tested in
`test_hollow_creative.py` with the panel suite's I-ALARM.

**F-7. Surface devices and deck-indexed lines.** ECONOMY indexes power, heat, nerve, calm and the ambient record by
`dev["deck"] - 1` (decks 1-3); LAYOUT places devices on deck 0 (the Maw, the Surface Lock station, the gate and pad
Vigils, the surface vine, rest niches, display stands) - `0 - 1` would read deck 3's values in Python. *Resolution:*
`economy.deck_index(dev) = max(1, dev.get("deck", 1)) - 1`: the surface compound draws on deck 1's bank and reads deck 1's
heat, nerve, calm and ambient record (the compound is fed by the deck-1 trunk). A v1 device (no `deck`) reads deck 1.
The tile's `pw` is `ECO.power_at(hive, dev)` (that bank) when `dev["on"]`, else 0.

**F-8. The verb guard v2.** Wave 0's `Kind.verbs` becomes derived from the kind's `Controls` table (N-8); `safe_verb`
unchanged; the offers, refusal order, holds, sequences and the monotone-safety invariant are CONTROLS 3.3-3.4. One
correction: the Lavage's `air` dial (up, "1.0 = 45 C, the cap") would raise the `heat` exposure (air over 40 C) that its
own load formula counts - the monitor would refuse it every time. *Resolution:* the player's `air` dial is capped at
`0.89` (40 C); the hive's own setting may run warmer (ECONOMY R4: at most 45 C at the arches, its own procedure). Rule for
every up-dial: its cap may not raise any exposure component (the fuzz checks it).

**F-9. Per-kind temperature band** (ECONOMY R4): `body.temp_band` replaces wave 0's fixed hall clamp in `Devices._body`
for the kind; adopted (the Thorn 35.9-38.5 C under the floor's 39.5 soft mark; the Orchard 36.6-37.7 C).

**F-10. Ledger confidence.** CONTROLS' Carousel calibration dials make readings "uncertain" and require that "`fit`
treats a reading with confidence under 0.5 as unknown"; ECONOMY's ledger has no confidence. *Resolution:* each graded
aptitude in `hive["ledger"][nid]["g"]` carries a confidence `c` (0..1: 1 at a full test, scaled by the dials' fractions
of the hive's setting); `alloc.fit` reads an aptitude with `c < 0.5` (or stale) as the population mean - the gentlest
default (ECONOMY).

**F-11. The purged cradle.** CONTROLS needs "the Hush Cradle's rested test waiving hush after a purge" (purging must not
lengthen a stay). *Resolution:* `kindspec.rested(med, for_kinds)` skips the hush >= 0.35 mark for a woman whose cradle
vapour the player purged during this stay (`dev["proc"]["purged_t"]` within it) (ECONOMY).

**F-12. Fallbacks the boundary needs** (CONTROLS 3.5): care rounds without the Tally (Keepers' v1 rounds and ECONOMY 6.5's
perceived distress), feeding without the Carillon (spouts and bowls, care-first), the vines' base refill without the
Palate (0.35 a vine) - ECONOMY confirms all three exist in its design; the twin-hive fuzz (I-CARE) proves them.

**F-13. The Maw's mark.** v1 burns a mark into the back of her left hand that "glows while she is theirs, and scars"
(`dev_maw.py:112-125`, `med["mark"]`, snapshot `mark: 2` for a scar); the selection's risk 1 left "the scar should fade
in every hive (decide)"; no design decided; boundary 4 forbids permanent marks. *Resolution:* in v2 hives the Maw closes
a band (`med.band`, the Tally's census) and never marks; in every hive (v1 included) no mark scars: `med["mark"]` becomes
a glowing glyph that fades - it clears 3 game days after release (`drift`), the snapshot sends `mark: 1` only while it
glows, and `"scar"` is never written again (existing saves: read as faded). Owner: ECONOMY (`dev_maw`, drift); CLIENT
draws no scar. It lands with the infrastructure wave (a boundary fix).

**F-14. Records versus the tile** (N-6, N-7): `dev["st"]` holds only published, stepped keys (the kind's `shown()`
decides when a push is due, `dev_cradle.shown` semantics); `dev["proc"]` the kind's private process (saved); `dev["p"]`
the dials (saved; the player lowers them, the `service` chore's `retune` restores the hive's values); `dev["locks"]`
`{lock_id: epoch}` (saved); `dev["sab"]` `{verb: {t, by, lv}}` (saved, never in creative mode); `dev["looks"]` the slot
looks (published as `tile.lk`); runtime only (not saved): `Devices.traces`, `Devices.logs`, `Devices.say` (G-9),
`Devices.lockrt`, `Devices.holding`, `Devices.offers`, `Devices.sent`.

### 1.5 Ownership of state (one writer per field; everyone else reads)

| state | owner (module) | written by | read by |
|---|---|---|---|
| the plan (`build_hive2` output), `hive2/table.py`, `plan["counts"]`, rooms, portals, `sees` | LAYOUT (`hive_gen2`, `hive2/*`) | the generator in the worker | `manager`, `route`, ECONOMY (alcoves, gullets, stations), the plan message |
| `hive["gen"]`, `zones`, `r`, `escaped_r`, `half`, `extent`, `grown`, `consoles`, `doors` (static list), `a[...]` v2 keys | LAYOUT (`manager._found`) | `_found`, `H.grow_device` (`grown`) | everyone |
| `hive["doors"][id]` runtime `{slack, forced}` | ECONOMY (`economy`, the sap line) | the settle (sap), Sentinels/escapes (forced) | `route.py`, doors code |
| `hive["eco"]` (lines, power banks and bands, water, stocks, debts, study, `amb`, `shift`, `growth`, `decline`, `missions_v2`, `stats`) | ECONOMY (`economy`; `ambient` writes `amb`, `alloc` writes `shift`, `growth` writes `growth`/`decline`) | the beat v2 | CONTROLS via `ECO.*` and `cantor.view`, minds, the `levels` message |
| `hive["ledger"]`, `hive["census"]` | ECONOMY (`dev_carousel`, `dev_tally`) | the Carousel (grades, confidence F-10), the Tally (bands) | `alloc`, panels, Keepers |
| `hive["social"]`, `sm["soc"]` | ECONOMY (`social`) | social life | minds, plans, panels (`fn:` logs) |
| `hive["moves"]`, `hive["notes"]`, `hive["orders"]` | ECONOMY (`background`, `alloc`, `cantor`) | the Cantor v2 | castes, background |
| `hive["lumen"]`, `hive["power"]` (legacy mirror) | ECONOMY | the settle | v1 readers, map |
| device spec -> record static fields: `id kind a f stand room hall deck var slots sc fp path walk wheel hub hang gates` | LAYOUT (spec) / framework (`Devices.make` transforms) | `Devices.make` | everyone |
| `dev["occ"]`, `dev["body"]`, `dev["looks"]` | framework (`devices.py`) | put / release / transfer | everyone; `looks` -> `tile.lk` |
| `dev["st"]` (published) and `dev["proc"]` (private) | the kind (`dev_<kind>.py`) | `tick`, `bg`, `work`, chores' effects, panel acts through the kind's `do_<verb>` | the tile (st), panels (`st.`, `pr.`, `s.` sources) |
| `dev["p"]` (dials), `dev["locks"]`, `dev["sab"]` | CONTROLS (`panel.py`) | the panel engine (player acts); `service` (retune, rekey) and `devices.found` (pop) on the hive's side | the kind's procedure (`panel.dial(dev, p, slot)`), panels |
| `dev["wear"]`, `fault`, `fault_t`, `broken`, `broken_t`, `up`, `flaw` | ECONOMY (`growth`) | wear, repair, regrow, upgrade | everyone; `fault`/`broken` published by `tile()` |
| `dev["tray"]`, `dev["sat"]`, `dev["mx"]`, `dev["pend"]` | ECONOMY (`economy`, `logistics`) | the settle, `put`, `collect`, loot | the kind (rates), panels, `shown()` (tray counts published under the kind's key) |
| `dev["ch"]`, `dev["ch_t"]`, `Devices.chores` | ECONOMY (`chores`) | `chores.refresh` | castes |
| `dev["wt"]` | ECONOMY (`background`) | the cursor | the cursor |
| `n.d["ahold"]` (`ah`): `end_t` | CONTROLS rule / framework | `put`, the kind's session start; only lowered | framework, Cantor |
| `ah`: `ease` (wave 0), will flags, `sess`, `eye`, `ns`, kind fields | the kind / framework (wave 0) | `tick`, `captive_mind._will` | the kind (`will(ah, flag, bg)`), panels (`ah.` sources) |
| `ah`: `phrase_ev`, `tap_ev` | CONTROLS (`panel.py`) | the `speak`/`tap` verbs | `captive_mind` (event `phrase`/`tap`) |
| `med` new fields (`tone hb plt titre dose mob grade band calls`), v1 fields | ECONOMY (the kinds, `drift`, recovery kinds) | devices, drift | Cantor, minds, panels (`med.` sources) |
| `sm["hl"]` (the look cache), `sm["hdeck"]` | framework (looks), ECONOMY (home deck) | taking/prefill (looks), `_people` v2 | `put_record` (looks), castes |
| `p.hdev_presets` (player) | CONTROLS | `hdev_preset` | panels |
| runtime: `Devices.offers`, `sent`, `holding`, `lockrt`, `traces`, `logs`, `say`, `panels` | CONTROLS (`say`: ECONOMY's `social` writes it) | panel engine | panel engine |
| browser: `DeviceVisuals`, stand-ins, crowd, conduits, decks, panel DOM | CLIENT | - | - |

### 1.6 What was assumed and specified nowhere (now specified)

**G-1. The looks on the tile (CLIENT I-5, "owner ECONOMY & MINDS (framework)"; ECONOMY: "the occupancy-look fields of the
tile are CLIENT/LAYOUT's and are not read here").** Nobody wrote them. *Resolution:* the framework (`devices.py`) writes
`dev["looks"][slot]` with CLIENT 4.1's grammar (`a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED`, ~50 bytes) at every `put`,
`put_record` and `transfer`, clears it at every release, and `tile()` publishes it as `lk`; the string is computed from
`NPC.appearance()` once when a woman is taken or prefilled and cached in her index mirror (`sm["hl"]`) so out-of-world
puts load no record. Implementer: the framework wave (ECONOMY's file plan, `devices.py`); grammar and parser: CLIENT.

**G-2. The aliens at work (CLIENT I-7).** *Resolution:* `hooks.snapshot` adds `tend: {k, j, at}` for an alien while
`HollowTend` (any ChoreSpec) or a device action (N-10's action names) works at a device: `k` the kind, `j` the job,
`at` the anchor cell; `anim` stays `'work'` (ECONOMY, castes v2).

**G-3. Who emits each fx (CLIENT I-8).** *Resolution:* table 3.5 names the emitter of every `hollow_*` kind.

**G-4. Hive-wide levels for the browser** - P-2.

**G-5. Growth on screen** - P-1 (`buds`, `bud`), N-7 (`st.gr` for regrowth).

**G-6. Deck 0 devices** - F-7.

**G-7. The plan message's extra fields** (`wells` bell/spire, `halls[].name`, `stations[].s`, `tanks`, `buds`) - P-1.

**G-8. The service round, the Censer's breath, restarts.** CONTROLS relies on "a Wright's service" (retune dials, re-key
forced locks, find quiet sabotage) and "a Keeper re-engages a halted wheel"; ECONOMY 6.5 has Keepers order a `breathe`;
neither is in R6. *Resolution:* R6 gains (all ChoreSpecs, ECONOMY):

| job | caste | kinds | when | w | dur s | needs | effect | unseen |
|---|---|---|---|---|---|---|---|---|
| `service` | wright | every kind in a v2 hive with dials, locks or sabotage records | a dial below the hive's setting, a lock forced (`dev["sab"]` names a lock verb), any `dev["sab"]` record, or 2 game days since the last service | 0.5 (0.9 with a record) | 6 | - | `retune` (dials to the hive's values), `rekey` (forced locks: epoch + 1), `devices.found` for each record (the alarm it raises is CONTROLS' `found` level), the pawl reset (`bl_pawl`), a muffled chime or a cut vein mended | 4 gh |
| `breathe` | keeper | censer | its ward's disquiet `st.dq >= 0.6`, or a frantic woman (ECONOMY 6.5) with no Consoler free | 0.8 | 4 | resin (its charge) | the Censer breathes now, inside its own limits (R4) | 0.5 gh |
| `restart` (extended) | wright (+ keeper for carousel, lavage, drover) | every kind with a `stop` effect or a care halt (3.9) | `st.on == False` stopped by a halt or a sabotage, power band >= dim | 1.25 | 4 | galvanic: charge 0.2 | `kind.restart` (wave 0 hook, the hive's hand only) | 3 gh |

**G-9. Panel logs from social life.** CONTROLS reads `fn:whispers` (Shelf Ward), `fn:talk` (Drover's Ring), `fn:answers`
(Lexicon Well): "the line logs behind them (their social 7.6)"; ECONOMY's social life keeps no log. *Resolution:*
`Devices.say[dev_id]` = a runtime `deque(maxlen=8)` of `{t, name, key}` (a captive line key and its speaker); `social.py`
appends on every in-world transmission at a device, the Lexicon Well appends each answer (`town`, `place`); not saved
(ECONOMY writes, CONTROLS reads). It is the `Devices.say` of F-14.

**G-10. The panel's unit conversions** - N-15 (`hb_gdl`, `plt_count`, 1 haem unit = 100 ml).

**G-11. Phrases and taps reaching her mind.** CONTROLS 2.14 sets `ah["phrase_ev"]`/`ah["tap_ev"]` and gives each phrase
key its effect (help hope +0.15, hold fear -0.10, name will +0.05, look hope +0.15, breathe fear -0.10; taps hope +0.10);
ECONOMY's MindSpec has a `phrase` event for the Consoler and the Heart but no `tap` event for the Ganglion and one effect per
kind. *Resolution:* the event word `phrase` reads its effect by key from `captive_mind.PHRASE_FX` (CONTROLS' numbers; ECONOMY
may tune within the mind's caps); the Ganglion's MindSpec gains the event `tap` (watch 2; hope +0.10; with p 0.3 she passes
a `strike` rumour along the trunk - ECONOMY 7.6). Lines `consoler.phrase`, `inmost.phrase`, `ganglion.tap` (>= 4 pairs).

**G-12. The Vigil's guide cue.** ECONOMY 7.2: `guide` -> "`st.av` 2: her light leans toward the way"; CLIENT 6.32 reads an
optional `st.gd` (-1 / 0 / +1: the side her eyes slide to) and `rel` for averted. *Resolution:* `st.gd` (-1, 0, +1) is the
guide cue (ECONOMY writes it from the will flag), `rel = 1` is averted; `av` is not a key.

**G-13. The browser's registry.** ECONOMY's R-7 runs Node against `DESC`, `OWN` and `HDEV_SIGIL`; CONTROLS moves `DESC`,
`OWN`, `MODE_WORDS` to the server; CLIENT 11.1 #1 needs "the registry JSON". *Resolution:* one dump, `tools/dump_kindspec.py
--out <path>` (ECONOMY), carries per kind `slots`, `pose`, `st` (published keys and steps), `deck`, `tier`, `verbs`; both
`test_hollow_registry.py` R-7 and `test_hollow_factory_client.py` #1 read it. R-7 checks `DEVICE_KINDS`, `HOLD_KINDS` and
`HDEV_SIGIL` for every kind and `DESC`/`OWN` for the 14 only (new kinds' text is the server's).

**G-14. The tools API** (CLIENT I-12: `/api/hollow/plan`, `/api/hollow/activate?nid=`, `hollow_admin {op: 'hive_found',
size, doctrine}`, `{op: 'power', v}`). *Resolution:* `plan` and `hive_found` - LAYOUT (`manager`, from the plan meta and
the F6 path); `activate` - LAYOUT (activation); `power` (sets every deck's bank) - ECONOMY; all admin-only, wave 4 at the
latest (the tour needs them).

**G-15. The consoles map.** `hive["consoles"]` is a JSON dict: key `"x,y,z"` (a world cell), value the device id (N-4).

**G-16. A bud's or a tank's kind names.** `buds[].kinds` and `tanks[].kind` use LAYOUT's names (`tanks`: `cistern`, `sap`,
`haem`, `gel`, `serum`, `resin`); CLIENT maps a tank to a FLUIDS colour by that name.

**G-17. A rerouted capsule (CONTROLS' Throatway `reroute`).** CONTROLS sends a captive's capsule to the Surface Lock or
to the player's station, where it opens ("an unordered arrival draws a Sentinel in 20 s"); ECONOMY's capsule legs assume
every arrival is an order's next leg. *Resolution:* an arrival with no matching order is a release: the station's
`free_slot_by(..., how="freed")` when she climbs out (RX: nothing of hers is in a capsule), her order is dropped (the
Cantor re-plans at its next decision), and `raise_alarm(..., "freed", 0.35)` brings the v1 freed response (Sentinels
converge); the browser gets a second `hollow_capsule` with the same `id`, `from: null` (from where it is now), the new
`to` and the remaining `dur` (CLIENT moves an existing capsule from its current position). ECONOMY (orders, handoff) and
CONTROLS (the verb) implement their halves.

**G-18. "Read her" on the Carousel.** CONTROLS' `fn:read_her` shows her home town and her kin held here; ECONOMY 5.11 says
the panel shows the hive's verdict from `hive["notes"][nid]`. *Resolution:* both - CONTROLS' rows, then one row with the
hive's verdict (`cantor.verdict(hive, nid)`, ECONOMY: a short fixed phrase from the notes, word-scanned).

**G-19. Blocks placed by growth and regrowth.** LAYOUT 13.3 places a grown device's blocks in touched chunks by tracked
`World.set` writes with cause `("npc", wright_id)`; ECONOMY 3.1 re-places a regrown anchor "by a tracked edit" with
cause `("hollow", "regrow")` - but `"hollow"` is in `sim/world.py`'s `UNTRACKED` (map_layout 11), and neither design says
what happens when the chunk is not loaded (`World.set` returns False), which is the unseen hive's normal case.
*Resolution:* one path, `manager.place_blocks(hive, writes, by)` (LAYOUT, stamping): a loaded chunk gets the writes now
with the tracked cause `("npc", by)` (`by` = the Wright's id, or for an unseen chore the id of a Wright of the hive);
an unloaded touched chunk gets them queued in `hive["edits"]` (`[{cell, bid, meta, tile}]`, bounded 256) and applied by
`_on_chunk` when it loads, before the device's tile is pushed; an untouched chunk needs nothing (the plan is re-compiled
with `hive["grown"]`, and a regrown device's blocks are the plan's own). ECONOMY's growth and regrowth call it, and so
does its wall mending (3.1: `eco["growth"]["walls"]`), whose `wall` chore R6 also lacks: `wall` | wright | hosted on the
`nexus` spec, claim `hive:wall` | a wall in the list | 0.6 | 8 | plates 1 | the block back | 2 gh.

---------------------------------------------------------------------------------------------------------------------

## 2. The canonical per-kind table (47 kinds)

### 2.0 How to read it

* **key** = the kind key = the `HOLLOW_DEVICE` key of its anchor block (`hdev_<key>`), the `KindSpec` key, the browser's
  `KIND` key and the `dev_<key>.py` module of a new holding kind (fixtures may share a module).
* **block** = id, label, shape, rgb, light - LAYOUT 8.5 for the 33 (ids 485-517 in this order), `blocks.py` for the 14
  (471-484). `hollow_socket` (518, "Hollow Socket", stool, (36, 40, 38), light 2) is every non-anchor seat, bed back,
  pedestal, plate, keel, trough, drum and console cell, its tile `{"type": "hpart", "dev": id}`.
* **deck: halls** = LAYOUT room keys (N-2), the primary first; a device's own are `dev["deck"]`, `dev["hall"]` (= `room`).
* **slots / pose** = `KindSpec.slots` and `hold.k` per slot (N-5); `-` a fixture (no stand-in, not in `HOLD_KINDS`).
* **counts** = `hive2/table.py` (binding, K-1): BASE small / medium / large; PLUS in medium and large hives only (`L` =
  large only); cap = the slots a hall is laid out for (unbuilt ones are growth slots). Tier A builds everywhere; tier B in
  medium and large, and in a small hive only when its doctrine's first two names include it; tier C when named (medium:
  any name; small: the first two), always in large. Doctrine names in order (small takes the first two): harvest `lavage
  consoler murmur mindseye`; labor `drover mirrorhands mindseye murmur`; archive `lattice mimic lexicon mindseye
  mirrorhands`; transport `carillon lexicon mimic consoler`; choir `murmur ganglion consoler lattice`.
* **tile `st`** (2.2) = the keys the browser reads (CLIENT 6.0b names, ranges and steps; `#` a counter wrapping at 1000;
  bits an int mask), plus the generic `on`, `fault`, `broken`, `gr` (regrowth 0..1), `clue` (lock clues); "renamed" says
  which ECONOMY R2 / CONTROLS `st.` names now mean that key; anything else a design named lives in `dev["proc"]` (panel
  source `pr.<key>`), per place in `dev["proc"]["s"][slot]` (`s.<key>`), dials in `dev["p"]`, trays in `dev["tray"]`
  (`tray.<res>`), the session end in `ah["end_t"]` (`ah.end_t`).
* **verbs** (2.2) = CONTROLS' names and classes, then the framework's (`dial` care, `override` release, `ov_open`/`ov_push`
  sabotage) and the dials (`+` up only, `-` down only), sequences and locks; `free` (release) is in every holding kind's
  sequence `out`. Hive levers (never offered): `restart`, `unjam`, `retune`, `rekey` + those named in the chores column.
* **effects** = 3.9's grammar (`take:<item>:<n>` for loot; `-` the device's own state only).
* **chores** (2.3; their browser names 2.4) = ECONOMY R6 job names + G-8; every kind in a v2 hive also has `repair`, `regrow` and (with dials,
  locks or records) `service` (Wright) - not repeated. **makes / eats** = resource keys (rates: ECONOMY R2, unchanged).
  **med** = the med and body fields it raises (ECONOMY R4 and 8.3). **mind** = modes [documented `hold.m`], will flag ->
  what the device reads, events (ECONOMY 7.2; G-11 adds `tap`). **items** = what its loot verbs give.

### 2.1 Identity, block, placement, slots, poses, counts

| # | key | block (id: label, shape, rgb, light) | deck: halls | tier | slots | pose per slot | BASE s/m/l | PLUS (m, l) | cap s/m/l |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `carousel` | 485: Grading Carousel, cube, (40,46,42), 6 | 1: `hub` | A | 6 | `carousel` x6 | 1/1/1 | - | 1/1/1 |
| 2 | `tally` | 486: Tally Spindle, cube, (70,90,80), 7 | 1: `tally_room` | A | 0 | - | 1/1/1 | - | 1/1/1 |
| 3 | `shelfward` | 487: Shelf Ward Tier, carpet, (40,34,32), 3 | 1: `shelf_s`, `shelf_n` (small: south only) | A | 10 | `shelfward` x10 | 2/4/6 | transport +2 | 4/8/10 |
| 4 | `censer` | 488: Lull Censer, cube (floor console; body at `hang`), (60,50,70), 4 | 1: `shelf_s`, `shelf_n`, `pens_d1` | A | 0 | - | 1/2/2 | harvest +1, transport +1 | 1/3/3 |
| 5 | `carillon` | 489: Calling Carillon, cube (the drum; peal at `peal`), (190,180,160), 4 | 1: `bell_well` | B | 0 | - | 1/1/1 (small: transport) | - | 1/1/1 |
| 6 | `lavage` | 490: Lavage Colonnade, carpet, (36,44,42), 4 | 1: `lavage_lane`; the second (large): `shelf_s` | B | 4 | `lavage` x4 | 1/1/2 (small: harvest) | - | 1/1/2 |
| 7 | `drover` | 491: Drover's Ring, cube (console; `hub` overhead), (180,170,150), 4 | 1: `paddock` | B | 6 | `drover` x6 | 1/1/1 (small: labor) | - | 1/1/1 |
| 8 | `consoler` | 492: Consoler, stool, (196,132,64), 5 | 1: `hub`, `landing_d1`, `spoke1_w` (both gallery heads), `intake`; 2: `recovery` | C | 1 | `consoler` | 2/3/4 (small: harvest) | harvest +1, choir +2 | 2/5/6 |
| 9 | `mimic` | 493: Mimic Glass, stool, (40,60,58), 4 | 1: `atelier` | C | 1 | `mimic` | 1/1/2 (small: archive) | archive +1 | 1/2/3 |
| 10 | `lexicon` | 494: Lexicon Well, chair, (170,160,140), 4 | 1: `atelier` | C | 1 | `lexicon` | 1/1/1 (small: transport) | - | 1/1/1 |
| 11 | `ignition` | 495: Spark Gallery, stool (pedestal 0), (196,150,70), 5 | 1: `flight_works` | A | 4 | `ignition` x4 | 1/1/1 | transport +1 (L) | 1/1/2 |
| 12 | `lung` | 496: Choir Lung, chair (throne 0), (120,110,110), 5 | 1: `landing_d1` (body in `column_core`) | A | 6 | `lung` x6 | 1/1/1 | - | 1/1/1 |
| 13 | `orrery` | 497: Haem Orrery, carpet (couch), (46,70,56), 5 | 2: `sanguine` | A | 1 | `orrery` | 1/2/3 | harvest +2 | 2/5/6 |
| 14 | `spinneret` | 498: Clot Spinneret, carpet, (150,110,100), 4 | 2: `mill_gallery`, `sanguine` | A | 1 | `spinneret` | 1/2/2 | harvest +1 | 2/4/4 |
| 15 | `thorn` | 499: Fever Thorn, chair, (40,34,30), 5 | 2: `warm_gallery` | A | 1 | `thorn` | 1/2/3 | harvest +2, transport +1 | 2/5/6 |
| 16 | `bellows` | 500: Ichor Bellows, carpet (bed head), (60,80,60), 4 | 2: `lower_ward`, `sanguine` | A | 1 | `bellows` | 2/3/4 | harvest +2 | 4/7/8 |
| 17 | `bloom` | 501: Root Bloom, carpet (trough head), (120,140,110), 5 | 2: `root_hall`, `warm_gallery` | A | 1 | `bloom` | 1/1/2 | harvest +1 | 2/3/4 |
| 18 | `orchard` | 502: Replenishment Orchard, chair (couch 0), (160,150,130), 4 | 2: `recovery` | A | 6 | `orchard` x6 | 1/1/2 | harvest +1 | 1/2/3 |
| 19 | `arbour` | 503: Mending Arbour, carpet (board head), (200,170,110), 5 | 2: `recovery` (the Mending Row) | A | 2 | `arbour`, `healer` | 1/1/2 | labor +1 | 2/3/4 |
| 20 | `inmost` | 504: Inmost Heart, cube (deck-2 console; deck-3 console a socket), (110,30,40), 6 | 2: `landing_d2` (body in `column_core`) | A | 1 | `inmost` | 1/1/1 | - | 1/1/1 |
| 21 | `lattice` | 505: Reckoning Lattice, chair (throne at bearing 180), (190,184,164), 6 | 2: `cognition_vault` | C | 6 | `lattice` x6 | 1/1/1 (small: archive) | - | 1/1/1 |
| 22 | `murmur` | 506: Murmur Conduit, stool (cowl seat), (150,120,130), 3 | 2: `choir_crown` | C | 1 | `murmur` | 1/1/2 (small: choir) | choir +1 | 1/2/3 |
| 23 | `galvanic` | 507: Galvanic String, stool (seat 0), (40,60,50), 5 | 3: `coil_hall` | A | 8 | `galvanic` x8 | 1/1/2 | labor +1 | 2/3/4 |
| 24 | `stepmill` | 508: Endless Stair, cube (axle end), (50,46,44), 4 | 3: `mill_hall` | A | 6 | `stepmill` x6 | 1/1/1 | labor +1 | 1/2/2 |
| 25 | `galley` | 509: Galley, stool (bench 0), (60,44,36), 4 | 3: `galley_hall` | A | 8 | `galley` x8 | 1/1/1 | labor +1 (L) | 1/1/2 |
| 26 | `yoke` | 510: Twin Yoke, cube (pivot), (190,180,160), 4 | 3: `well_hall` | A | 2 | `yoke` x2 | 1/2/2 | labor +1 | 1/3/3 |
| 27 | `palate` | 511: Palate, chair, (110,90,80), 4 | 3: `landing_d3` (gut in `column_core`) | A | 1 | `palate` | 1/2/3 | - | 1/2/3 |
| 28 | `somnarium` | 512: Somnarium, carpet (bed 0 head), (50,50,70), 4 | 3: `night_ward` | A | 4 | `somnarium` x4 | **2/3/5** (K-1) | labor +1 | **2/4/6** |
| 29 | `mindseye` | 513: Mind's-Eye Lathe, chair, (210,200,180), 5 | 3: `wright_studio` | C | 1 | `mindseye` | 1/1/1 (never small) | - | 0/1/1 |
| 30 | `mirrorhands` | 514: Mirror Hands, stool, (50,60,70), 4 | 3: `atelier_hands` | C | 1 | `mirrorhands` | 1/1/1 (small: labor) | - | 1/1/1 |
| 31 | `throatway` | 515: Throatway Station, carpet (dock), (196,132,44), 5 | 0: `courtyard` (Surface Lock); 1: `intake` (Fold), `hub` (blood and works gates), the Catacomb dock; 2, 3: `landing_d2`, `landing_d3` (the Spine); 2: `recovery`, `sanguine`; 3: `coil_hall` (order: LAYOUT 8.4) | A | 1 | `throatway` | 4/6/8 | transport +2 | 4/8/10 |
| 32 | `vigil` | 516: Vigil Lantern, carpet, (46,96,66), 6 | 0: `courtyard` (gate, pad); 1: `vestibule`, `spoke1_*`; 2: `spoke_d2_*`, `throat_d2`; 3: `spoke_d3_*`, `throat_d3` (order: LAYOUT 8.4) | A | 1 | `vigil` | 6/10/14 | archive +4 | 6/14/18 |
| 33 | `ganglion` | 517: Ganglion, stool, (200,200,210), 5 | 1-3: `landing_d1..3` (relays); knots `sanguine`, `galley_hall`, `shelf_s`, `coil_hall` | B | 1 | `ganglion` | 3/3/5 (small: choir) | choir +2 | 3/5/7 |
| 34 | `berth` | 471: Transport Rack Berth, carpet, (40,70,56), 4 | 1: `racks` (v1 recipe) | old | 1 | `berth` | v1 `RACKS` / `RACKS_TRANSPORT` | - | v1 |
| 35 | `frame` | 472: Harvest Frame, carpet, (34,40,36), 5 | 2: `sanguine` | old | 1 | `frame` | 4/6/8 | harvest +2 | 6/10/12 |
| 36 | `cocoon` | 473: Lithic Cocoon Root, carpet, (150,100,40), 4 | 3: `deep_rock` | old | 1 | `cocoon` | 2/3/4 | harvest +2 | 3/6/7 |
| 37 | `loom` | 474: Labor Loom Seat, stool, (40,36,40), 3 | 3: `loom_hall` | old | 1 | `loom` | 3/4/6 | labor +2 | 5/8/10 |
| 38 | `memory` | 475: Memory Loom, chair, (190,184,164), 5 | 1: `atelier` | old | 1 | `memory` | 1/1/1 | archive +1 | 1/2/2 |
| 39 | `cradle` | 476: Hush Cradle Cord, chain, (110,80,120), 6 | 2: `recovery` | old | 1 | `cradle` | 2/3/4 | - | 3/4/5 |
| 40 | `organ` | 477: Choir Organ Alcove, carpet, (190,180,160), 6 | 2: `choir_crown` | old | 1 | `organ` | 3/4/5 | choir +2 | 3/6/7 |
| 41 | `dynamo` | 478: Lumen Dynamo Axle, cube, (30,40,34), 8 | 3: `coil_hall` | old | 3 | `wheel` x3 | 1/1/1 | labor +1 | 1/2/2 |
| 42 | `maw` | 479: Sorting Maw, carpet, (200,190,170), 5 | 0: the hood | old | 1 (no capacity) | `maw` | 1 | - | 1 |
| 43 | `vine` | 480: Nutrient Vine, chain, (80,120,70), 5 | 0: the gantry; 1: `landing_d1` bays; 3: `gut_annex` | old | 0 | (`vine`, unused) | 5/5/5 | - | 5 |
| 44 | `echo` | 481: Echo Cistern, carpet, (40,60,70), 5 | 1: `atelier` | old | 1 | `echo` | 1 | - | 1 |
| 45 | `skinvat` | 482: Skin Vat, cube, (120,90,80), 7 | 1: `atelier` | old | 0 | (`skinvat`, unused) | 1 | - | 1 |
| 46 | `rest` | 483: Rest Niche, carpet, (30,36,32), 3 | 0: `quarters`; 1: `keepers_hall`; 2: `mending_hall`; 3: `quarters_d3` | old | 0 | (`rest`, unused) | niches 30 / 12 / 10 / 8 by deck (crews, K-4) | - | - |
| 47 | `nexus` | 484: Cantor's Dais, carpet, (93,255,138), 9 | 2: `choir_crown` | old | 0 | (`nexus`, unused) | 1 | - | 1 |

Result (K-1, checked): small 24 new kinds in every doctrine (38 of 47 with the 14); medium 29 (archive 31); large all 33
(47 of 47). Capacity (`capacity = False`): maw, throatway, carousel, lavage, drover, consoler, orchard, somnarium, arbour
and the fixtures (ECONOMY R1).

### 2.2 The tile's state, verbs and effects

The browser reads exactly the `st` keys below (and the generic ones of 2.0); ECONOMY's R2 `st` column and CONTROLS'
`st.`/`s.` source strings are renamed as the third column says (N-6). Verbs are CONTROLS 4.x's, framework verbs after the
`+`. Every holding kind's `Kind.verbs` = these + `"hive"` levers; the guard refuses anything else.

| key | tile `st` keys the browser reads (+ generic) | renamed onto them | verbs (CONTROLS) + framework verbs | dials, sequences, locks | sabotage and loot effects (3.9) |
|---|---|---|---|---|---|
| `carousel` | `k` wheel step 0..5; `tq` 0..1 (0.1); `act` 6 bits (stations working); `mute`; `pane` 0/1; `jam`; `lock` | R2 `ang`->`k`, `tq`; `gate`->`pr.gate`, `bell`->fx `hollow_startle`; CTL `st.angle`->`k`, `st.locked`->`lock`, `st.halt`->`on`=0 (`pr.why` 'halt'), `st.pace`/`st.bands`/`st.sent`->`pr.`, `s.station/cuffs/verdict` per place | `halt:care` `mute:care` `cloud:sabotage` `jam:sabotage` `lock:release` `cuffs:release` `free:release` `band:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `lancet-`, `horn-`, `grip-`, `bell-`; seq out(release: lock>cuffs>free) | jam: jam; cloud: stale:ledger; band: take:hive_band:1 |
| `tally` | `c` [green, amber, red, violet, dim] (0.05 each); `sort` #; `tg`; `dimv` # | R2 `glyph lit dim`->`c`/`dimv`; CTL `st.tangle_until`->`tg` (+`pr.`), `st.missing`/`st.spare`->`pr.`/`tray.band` | `dim:sabotage` `tangle:sabotage` `silence:sabotage` `bands:loot` + `ov_open:sabotage` `ov_push:sabotage` | - | dim: - (a false 'missing' at her last place); tangle: freeze:census:1; silence: - (`census[band].silent`); bands: take:hive_band:1 |
| `shelfward` | `g` 10 bits open; `w` 0..1 (0.1); `sp` spouts; `lamp` 0..1 (0.25); `dq` 0..1 (0.1); `bled`; `jam` 10 bits; `clue` (10 niche locks) | R2 `wind`->`w`, `open`/`lift`->`g`, `mia`->`pr.mia`; CTL `st.wind`->`w`, `st.disquiet`->`dq`, `st.bled`->`bled`, `st.housing/miasma/spout_*/temp`->`pr.` | `spouts:care` `jam_open:sabotage` `bl_open:sabotage` `bl_pawl:sabotage` `tumble:release` `free:release` `sigil:release` `open_tier:release` + `dial:care` | dials `lamp+`; seq bleed(sabotage: bl_open>bl_pawl); out(release: tumble>free); lock grille(match via tumble) | jam_open: - (the niche out of use); bl_open: (step); bl_pawl: line_zero:mainspring@dev:0 (until `service` resets the pawl) |
| `censer` | `dq` 0..1 (0.1); `hz` 0..1 (0.25); `ch` 0..1 (0.1); `cap`; `crack`; `br` # | R2 `haze`->`hz`, `ch`; `swing`: drawn from `br`; CTL `st.charge`->`ch`, `st.capped`->`cap`, `st.braked`->`pr.` | `purge:care` `brake:sabotage` `cap:sabotage` `crack:sabotage` `canister:loot` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `thr+`; seq capseq(sabotage: brake>cap) | brake: (step); cap: stop; crack: stock_spoil:resin:all; canister: take:hush_resin:4 |
| `carillon` | `wedge`; `muf` 16 bits; `scr`; `call` # (the `hollow_peal` fx carries the sequence); `clue` (the drum) | R2 `call`, `wedge`; `ph`: in the fx; CTL `st.wedged`->`wedge`, `st.rows/next/spindle_locked`->`pr.` | `spindle:sabotage` `wedge:sabotage` `muffle:sabotage` `pins:sabotage` + `ov_open:sabotage` `ov_push:sabotage` | seq wedgeseq(sabotage: spindle>wedge); lock drum(pins via pins) | spindle: (step); wedge: stop; muffle: - (that chime's patterns are noise until `service`); pins: lockout:24 |
| `lavage` | `d` metres moved 0..24 (0.1); `v` m/s 0..0.3 (0.02); `vap` 0..1 (0.25); `ht` 0..1 (0.25); `jam`; `n` 0..4 | R2 `ph`->`d`, `tq`->`v`, `vap`; CTL `st.floor`->`v`, `st.halt`->`on`=0, `st.vap_c/air_c`->`pr.` (`vap`, `ht` their 0..1) | `halt:care` `vent:sabotage` `jam:sabotage` `catch:release` `free:release` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `vap+`, `air+`, `floor-`; seq out(release: halt>free); group(release: halt>catch) | vent: stop; jam: jam |
| `drover` | `a` boom angle at the push (0.01 rad); `w` rad/s 0..0.55 (0.01); `sup` 6 bits; `sat` 6 bits; `jam`; `slip` # | R2 `spd`->`w`, `arms`->`sup`/`sat`; CTL `st.angle`->`a`, `st.speed`->`w`, `st.locked`->`pr.` | `ease:care` `bar:care` `jam:sabotage` `lock:release` `pin:release` `free:release` `all:release` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `pace-`; seq out(release: lock>pin>free) | jam: jam |
| `consoler` | `hum` 0..1 (0.1); `vc` 0/1 (kept voice); `hand` 0 lifted / 1 resting; `ph` # | R2 `hum`, `hand` (same) | `plain:care` `silence:care` `lift:care` `speak:care` `free:release` `reed:loot` + `ov_open:sabotage` `ov_push:sabotage` | - | reed: take:voice_reed:1 |
| `mimic` | `rec` 0..1 (0.05); `cov`; `dim` 0..1 (0.25); `spoil`; `mask`; `clue` (the drum) | R2 `rec`, `mask`; CTL `st.face`->`pr.`, `st.reel`->`tray.reel`; dial `booth`->`dim` | `cover:care` `wipe:sabotage` `veil:release` `free:release` `catch:loot` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `booth-`; seq out(release: veil>free); lock drum(timing via catch) | wipe: stale:reel; catch: take:mimic_reel:1 |
| `lexicon` | `it` item key or ''; `rt` -1 / 0..4; `q` 0..9; `salt` | R2 `item`->`it`, `rec`->`pr.rec`; CTL `st.queue`->`q` | `rest:care` `water:care` `salt:sabotage` `free:release` `take:loot` + `ov_open:sabotage` `ov_push:sabotage` | - | salt: stale:lexicon; take: take:hoard (the item in hand, by identity) |
| `ignition` | `ch` 0..1 (0.02); `bs` 0..1 (0.1); `gnd` 4 bits; `slip`; `bleed` | R2 `belt`->`bs`, `arc`->fx `hollow_arc`; CTL `s.field` per place | `ground:care` `slip:sabotage` `chain1:sabotage` `chain2:sabotage` `chain3:sabotage` `chain4:sabotage` `free:release` + `ov_open:sabotage` `ov_push:sabotage` | seq bleed(sabotage: chain1>chain2>chain3>chain4); out(release: ground>free) | slip: stop; chain1-3: (step); chain4: line_zero:charge:0 |
| `lung` | `ph` breath phase at the push (0.05); `per` 6..14 s (0.5); `rh` (0.05); `pn` (0.05); `mask` 6 bits worn; `still`; `ease`; `stut` # | R2 `br`->`ph`/`per`, `rh`, `pn`, `still`, `sync`->`pr.sync`; CTL `st.rate/depth`->`per`/`pr.depth`, `st.still_until`->`still` (+`pr.`), `s.breath` per place | `follow:care` `unmask:care` `decouple:sabotage` `valve1:sabotage` `valve2:sabotage` `valve3:sabotage` `free:release` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `ease-`; seq still(sabotage: decouple>valve1>valve2>valve3); out(release: unmask>free) | decouple, valve1, valve2: (step); valve3: line_zero:pneuma:2 + line_zero:rhythm:2 |
| `orrery` | `sp` 0..1 (0.05); `bowl` 0..1 (0.05); `tilt` 0..1 (0.1); `cw`; `fl` 0..4 | R2 `spin`->`sp`, `bowl`, `fl`; CTL `st.rpm`->`sp`, `st.rack`->`fl`, `st.sep`->`pr.`, `s.bowl_ml/clamp/ml` per place, `s.end_t`->`ah.end_t` | `ret:care` `clamp:release` `withdraw:release` `free:release` `weight:sabotage` `flask:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `gov-`; seq out(release: clamp>ret>withdraw>free) | weight: jam; flask: take:haem_flask:1 |
| `spinneret` | `sp` (0.1); `bob` (0.05); `drip` (0.1); `ten` (0.1); `seal`; `snarl`; `rk` 0..6; `rest`; `clue` (the seal) | R2 `spin`->`sp`, `bob`, `thr`->`ten`; CTL `st.rpm`->`sp`, `st.bobbin`->`bob`, `st.bobbins`->`rk`, `st.tension`->`ten`, `st.sealed`->`seal`, `st.gland`->`pr.`, `s.circuit_ml` per place | `spars:care` `brake:care` `toggle:sabotage` `snarl:sabotage` `rinse:release` `withdraw:release` `free:release` `bobbin:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `clamp-`; seq out(release: rinse>withdraw>free); lock seal(order via toggle) | toggle: jam (the gland sealed: its `unjam` needs bloom 1); snarl: stock_spoil:clotsilk:tray; bobbin: take:clot_silk:1 |
| `thorn` | `tmp` 0..1 = 37.0..38.5 C (0.05); `fan` (0.25); `dose` #; `press`; `fr` (0.05); `vi` 0..6; `bind`; `gall` (0.25); `clue` (the bind) | R2 `ph`->`press`/`dose`, `fv`->`tmp`, `load`->`fr`, `bound`->`bind`; CTL `st.bound`->`bind`, `st.rack`->`vi`, `st.latched/pinned`->`pr.` | `fan:care` `gall:care` `skip:care` `latch:sabotage` `pin:sabotage` `glyph:sabotage` `drain:sabotage` `flood:sabotage` `ret:release` `withdraw:release` `free:release` `vials:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `flow-`; seq bind(sabotage: latch>pin>glyph); out(release: ret>withdraw>free); lock bind(match via glyph) | latch, pin: (step); glyph: jam; drain: stock_spoil:towndust:2; flood: stock_spoil:serum:session; vials: take:serum_vial:n |
| `bellows` | `wv` (0.1); `pr` (0.1); `fl` (0.05); `punct`; `back` | R2 `wave`->`wv`, `fl`; CTL `s.bladder_ml/ichor_ml` per place | `retlast:care` `valve:release` `withdraw:release` `free:release` `puncture:sabotage` `backflush:sabotage` `vials:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `press-`, `wave-`; seq out(release: valve>(wait)>withdraw>free) | puncture: stock_spoil:ichor:150; backflush: stock_spoil:ichor:tray; vials: take:ichor_vial:n |
| `bloom` | `mob` (0.05); `col` (0.05); `fl` [5] (0.1); `sep` (0.1); `chill`; `wth` -1/0..4 | R2 `ph`->`mob`/`col`, `fl`; CTL `s.ache/phase/yield` per place | `ease:care` `cancel:care` `wither:sabotage` `chill:sabotage` `ret:release` `withdraw:release` `free:release` `flask:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `clamp-`; seq out(release: ret>withdraw>free) | wither: stock_spoil:bloom:flask; chill: stop; flask: take:bloom_flask:1 |
| `orchard` | `dr` [6] (0.25); `fr` (0.1); `tx` 6 bits; `warm` (0.25) | R2 `drip`->`dr`, `pump`->`fr`; CTL `st.rack`->`tray.drip`, `s.cap/ml` per place | `full:care` `transfuse:care` `close:release` `easeout:release` `free:release` `dripflask:loot` `salt:loot` + `dial:care` | dials `warm+`; seq out(release: close>easeout>free) | dripflask: take:drip_flask:1; salt: take:salt:1 |
| `arbour` | `lim` 0..4; `knit` (0.05); `cg` (0.25); `fing` (0.25); `clue` (the set) | R2 `set`->`knit`, `cage`->`cg`, `heal`->`pr.`; CTL `s.cage`->`cg`, `st.splints/dressings`->`tray.` | `guide:care` `draught:care` `warm:care` `bands:release` `fingers:release` `free:release` `splint:loot` `silk:loot` + `dial:care` | dials `cage-`; seq out(release: bands>fingers>free); lock set(align via guide) | splint: take:splint:1; silk: take:clot_silk:1 |
| `inmost` | `bpm` 40..140 (2); `fl` (0.05); `tp` (0.05); `ho`; `stop`; `bleed` | R2 `bpm` band 0..4 -> real bpm (the ambient record keeps the band), `fl`, `stop`; CTL `st.bled_until`->`bleed` (+`pr.`) | `speak:care` `cock:sabotage` `closecock:sabotage` `cut:release` `tap:loot` + `dial:care` | dials `warm+`; seq bleed(sabotage: cock>(wait)>closecock) | cock: (step); closecock: line_zero:flow:2; tap: take:lumen_cell:1 |
| `lattice` | `sum` (0.05); `cons` (0.05); `cnt` #; `mind` 6 bits; `pause`; `fal`; `clue` (the false sum) | R2 `sph`->`sum`, `cons`; CTL `st.consensus`->`cons`, `st.false_sum`->`fal`, `st.housing`->`pr.` | `pause:care` `lift:care` `easeseat:care` `housing:sabotage` `rings:sabotage` `closeh:sabotage` `free:release` + `override:release` `ov_open:sabotage` `ov_push:sabotage` | seq false(sabotage: housing>rings>closeh); out(release: lift>free); lock false(match via rings) | housing, rings: (step); closeh: false_sum |
| `murmur` | `ph` #; `hope` (0.25); `cut` 3 bits (decks 1-3 whose vein is cut) | R2 `talk`->`ph`, `veins`->`cut` (inverted); CTL `st.says`->`pr.` | `water:care` `rest:care` `cut:sabotage` `cowl:release` `free:release` + `ov_open:sabotage` `ov_push:sabotage` | seq out(release: cowl>free) | cut: line_zero:calm@deck:0 (that deck's share from her, until `service` mends the vein) |
| `galvanic` | `cur` (0.05); `cells` 8 bits closed; `br` 8 bits bridged; `open`; `pile` (0.1); `q` [8] (0.1) | R2 `v`->`cur`, `n`->`cells`, `run`->`on`, `open`, `pile`; CTL `s.bridged`->`br`, `st.trough_c`->`pr.`, `s.drain` per place | `cover:care` `lay:care` `closec:care` `lift:release` `free:release` `open:sabotage` `tap:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `warm+`; seq bridge(care: cover>lay>closec); out(release: (bridge)>lift>free) | open: stop (the pile spent into its rod); tap: take:lumen_cell:n |
| `stepmill` | `w` rad/s 0..1.2 (0.05); `jam`; `stall` 6 bits; `n` 0..6 | R2 `spin`->`w`, `jam` | `stopstall:care` `jam:sabotage` `crown:release` `free:release` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `drum-`; seq out(release: stopstall>crown>free) | jam: jam |
| `galley` | `sr` 0..30 a minute (1); `sap` (0.05); `ship` 8 bits; `cpl` 0/1; `rel` (0.25) | R2 `stroke`->`sr`, `sap`, `relief`->`rel`; CTL `st.valve`->`rel` | `ship:care` `crack:sabotage` `openv:sabotage` `uncouple:sabotage` `crown:release` `free:release` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `stroke-`; seq relief(sabotage: crack>(wait)>openv); out(release: ship>crown>free) | crack: (step); openv: line_zero:sap:1; uncouple: stop |
| `yoke` | `sr` 0..24 (1); `lock`; `car` 0..2; `cis` (0.05); `vlv`; `bias` (0.25) | R2 `stroke`->`sr`, `lock`, `bias` | `level:care` `drink:care` `foul:sabotage` `free:release` `both:release` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `bias-`; seq out(release: level>free) | foul: stop |
| `palate` | `bt` (0.1); `home`; `cup`; `gel` (0.1); `sour`; `clue` (the valves) | R2 `batch`->`bt`, `cup`, `peri`->`pr.`; CTL `st.soured`->`sour`, `st.crop`->`pr.` | `cup:care` `rinse:care` `feed:care` `crop:sabotage` `valves:sabotage` `lift:release` `free:release` `gel:loot` `homegel:loot` `salt:loot` | seq sour(sabotage: crop>valves); out(release: lift>free); lock sour(order via valves) | crop: (step); valves: stale:home; gel: take:hollow_gel:1; homegel: take:home_gel:1; salt: take:salt:1 |
| `somnarium` | `stage` four digits '0'..'3'; `dim` (0.25); `warm` (0.25); `sh` (0.05); `wake` 4 bits | R2 `shift`->`sh`, `canopy`->`dim`, `cut`->`pr.cut` | `cutclock:sabotage` `wake:release` `free:release` + `dial:care` | dials `dim-`, `warm+`; seq out(release: wake>free) | cutclock: shift_cut |
| `mindseye` | `des` (0.05); `rest`; `smear`; `tools` [<= 4 item keys]; `kind` (the bottleneck kind) | R2 `prog`->`des`, `slab`->`pr.`; CTL `st.design`->`des`, `st.slates`->`tray.slate` | `rest:care` `smear:sabotage` `whiskers:release` `free:release` `slate:loot` + `ov_open:sabotage` `ov_push:sabotage` | seq out(release: whiskers>free) | smear: stale:designs; slate: take:design_slate:1 |
| `mirrorhands` | `sk` 0..5; `rec` (0.05); `scr`; `rest` | R2 `rec`, `sk`; CTL `st.spools`->`tray.spool`, `s.fidelity` per place | `rest:care` `warm:care` `scramble:sabotage` `sleeves:release` `free:release` `spool:loot` + `ov_open:sabotage` `ov_push:sabotage` | seq out(release: sleeves>free) | scramble: stale:hands; spool: take:hand_spool:1 |
| `throatway` | `dock` 0 empty / 1 closed / 2 open; `ir` (0.25); `pn` (0.1); `lock`; `bleed`; `who` 0 / 1 captive / 2 goods; `clue` (the wheels) | R2 `press`->`pn`, `dock`, `who`, `lock` | `reroute:release` `equalise:release` `free:release` `bleed:sabotage` `wheels:sabotage` `goods:loot` + `ov_open:sabotage` `ov_push:sabotage` | seq out(release: equalise>free); lock lockout(order via wheels) | bleed: line_zero:pneuma:0; wheels: lockout:2; goods: take:hoard (the capsule's crate) |
| `vigil` | `lt` 6..14 (0.5); `fl` (0.1); `rel` 0 sending / 1 averted / 2 blind; `perch`; `shade`; `hood`; `loop`; `open`; `gd` -1/0/+1 (G-12); `clue` (the loop) | R2 `lt`, `relay`->`rel`, `av`->`gd`/`rel`, `shade`; CTL `st.light`->`lt`, `st.loop_until`->`loop` (+`pr.`), `s.eye`->`ah.eye` | `perch:care` `vent:care` `water:care` `hood:care` `shade:sabotage` `junction:sabotage` `catch:sabotage` `seal:sabotage` `blind:sabotage` `seal1:release` `seal2:release` `free:release` `cell:loot` + `ov_open:sabotage` `ov_push:sabotage` | seq loop(sabotage: junction>catch>seal); out(release: seal1>seal2>free); lock loop(timing via catch) | shade: - (her light hidden); junction, catch: (step); seal: - (2 gh of a looped picture); blind: - (the relay cut until `service`); cell: take:lumen_cell:1 |
| `ganglion` | `nv` (0.05); `fe` 0 calm / 1 fear / 2 anger / 3 hope; `fid` (0.1); `sh`; `gnd`; `damp` | R2 `ng`->`nv`, `feel`->`fe`, `ground`->`gnd`, `spark`: the browser's conduit sparks; CTL `s.fidelity`->`fid`, `s.nerve`->`ah.ns`, `st.silent_until`->`pr.` | `shunt:care` `tap:care` `cap:sabotage` `rod:sabotage` `filaments:release` `free:release` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `damp+`; seq ground(sabotage: cap>(wait)>rod); out(release: shunt>filaments>free) | cap: (step); rod: nerve_zero:@deck:1 |
| `berth` | v1: `fog`, `on` | - | `wake:release` `free:release` `drain:sabotage` | seq out(release: wake>free) | drain: stop |
| `frame` | v1: `gem`, `gk`, `flow`, `on` | CTL `s.fill` per place | `halt:sabotage` `rinse:care` `free:release` `choke:sabotage` `gem:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `pumps-`; seq out(release: halt>rinse>free) | halt: stop; choke: stop (the gland makes no gem); gem: take:gem:1 |
| `cocoon` | v1: `grow`, `cr` | - | `water:care` `score:release` `free:release` `sour:sabotage` `geode:loot` + `dial:care` | dials `leach-`; seq out(release: score>free) | sour: stop; geode: take:gem:1 (a large one) |
| `loom` | v1: `tray` (v2: the total of `dev["tray"]`), `on` | - | `rest:care` `still:release` `crown:release` `free:release` `snap:sabotage` `tray:loot` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `pace-`; seq out(release: still>crown>free) | snap: jam; tray: take:tray (its parts) |
| `memory` | v1: `on`, `img` | - | `still:care` `scramble:sabotage` `free:release` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `needles-`; seq out(release: still>free) | scramble: stale:reading |
| `cradle` | v1: `on`, `pulse` | CTL `st.resin`->`tray.resin` | `purge:care` `free:release` `resin:loot` | seq out(release: purge>free) | resin: take:hush_resin:1 |
| `organ` | v1: `hum`, `n`, `brk` | - | `rest:care` `water:care` `free:release` `crack:sabotage` + `ov_open:sabotage` `ov_push:sabotage` | - | crack: jam (that alcove) |
| `dynamo` | v1: `spin`, `n`, `jam` | - | `jam:sabotage` `brake:release` `crown:release` `free:release` + `dial:care` `override:release` `ov_open:sabotage` `ov_push:sabotage` | dials `pace-`; seq out(release: brake>crown>free) | jam: jam |
| `maw` | v1: `busy` | - | `stay:care` `free:release` `back:loot` `jaw:sabotage` + `ov_open:sabotage` `ov_push:sabotage` | - | jaw: jam; back: take:hoard (her own items, by identity) |
| `vine` | v1: `pods` | - | `bowl:loot` | - | bowl: take:hollow_gel:1 |
| `echo` | v1: `on` | - | `reed:sabotage` `free:release` + `dial:care` `ov_open:sabotage` `ov_push:sabotage` | dials `bell-` | reed: stale:voice |
| `skinvat` | v1: `grow` | - | `spoil:sabotage` + `ov_open:sabotage` `ov_push:sabotage` | - | spoil: stale:face |
| `rest` | - | - | `foul:sabotage` + `ov_open:sabotage` `ov_push:sabotage` | - | foul: stop |
| `nexus` | - | - | `smear:sabotage` | - | smear: stale:alloc |

### 2.3 Chores, makes and eats, med fields, mind, items

Rates are ECONOMY R2/R4/7.2's (unchanged; `gh` a game hour). "+ G" = the generic Wright chores (`repair`, `regrow`,
`service`) every kind has in a v2 hive. `collect` = Drone or Wright emptying its tray. Will flags are read only through
`kindspec.will(ah, flag, bg)`.

| key | chores (caste: job) | makes / eats (resource keys) | med and body it moves; its own stops | mind: modes [hold.m]; will flag -> what the device reads; events | items |
|---|---|---|---|---|---|
| `carousel` | keeper: `turn` (torque < 0.3); wright: `unjam`, `restart` (+ keeper); `collect` (bands) + G | makes `ledger`, `grade`, `towndust` (+0.2 a newcomer), `reflex`, `anatomy`, a band (`med.band`, census) / eats `torque` (>= 0.3, else a third of the pace), power 0.01 | `med.grade`, `med.band`; hand ache 0.15 (fingertip drop); stops: breath horn at SpO2 94, any faint stops the wheel | endure, panic, plead, watch, falter [resist], whisper [talk]; `falter` -> the grade it reads x (1 - 0.35 falter); events lancet, bell, band, gate | `hive_band` |
| `tally` | `collect` (bands) + G (the tangle found by `service`) | makes `census`, Keeper rounds, the missing alarm / eats idle 0.005 pu | - | - (fixture; its alarms reach Keepers) | `hive_band` |
| `shelfward` | drone: `water` (spouts, water < 0.25); keeper: `bowl` (a dry spout); wright: `crank` (sap < 0.25) + G | makes holding (capacity), `mainspring` (`st.w`, +0.004 a woman moving), disquiet, miasma / eats `sap` 0.002 a grille lift; her gel and water (the care draw); heat 0.002 a niche (comfort) | `med.tone` -0.1 a day while still; no restraint (the grille only) | rest [doze], pace [walk], knock [call], whisper [talk], sing [hum], comfort [talk], still [endure], despair; `still` -> her treadle winds nothing (`w` falls); `knock` -> `dq` +0.1 and the knock channel; events grille, bowl, call | - |
| `censer` | wright: `refill` (resin 1 = 4 breaths), `restart`; keeper: `breathe` (G-8) + G | makes `calm[d]` +0.3 while breathing / eats `resin` 0.25 a breath; stores resin 6 | its hall's haze: fear x0.7 (ambient `haze`); at most 6 breaths a game day | - (fixture; ambient word `haze`) | `hush_resin` |
| `carillon` | wright: `restart` (wedged) + G (`service` clears a muffle); keeper: action `call` (HollowCall) | makes called walks (moves with no Keeper), 30 s of stillness in an alarm / eats `sap` 0.002 a grille opened by a call; idle 0.005 | reads `med.calls`, `med.hush` (no pull under hush 0.35) | - (fixture; ambient word `bells`; the called walk: `HollowCalled`, mode drift, hum [hum] under it) | - |
| `lavage` | wright: `unjam`, `restart` (+ keeper) + G | makes hygiene (+0.55 a pass), infection -0.1, miasma down / eats `torque` >= 0.3, power 0.004 (its lumen-warmed vapour), heat 0.01 (comfort); **no water** | body hygiene, infection; stops: the floor stops for a fall, 3 s standing still, consciousness < 0.6 | walk, stop [resist], whisper [talk], endure, panic; `stop` -> the floor stops 3 s each time; events vapour, warm, loop | - |
| `drover` | wright: `unjam`, `restart` (+ keeper) + G | makes `tone` (+0.08 a gh; +0.1 to 0.7 at the bar), hope +0.02 a gh (daylight) / eats `torque` >= 0.3, power 0.002 | `med.tone`; stops: pace <= 1.1 m/s and her energy, the boom stops for a stumble, the clutch slips over 15 kg | walk, sit [resist], talk, look [watch], sag [slump]; `sit` -> her arm stops (three sitting stop the round); events daylight, stumble | - |
| `consoler` | keeper: action `put` (6.5's frantic orders) + G | makes on her fear -0.15 (floor 0.2), stress -0.1, `hush` +0.02 a gh; `calm[d]` +0.05 / eats a kept voice (Echo) or a hum, power 0.005, heat 0.005 | `med.hush`, `med.calls` +0.02 a gh; its hand lifts when she pulls away | rigid [endure], turn [resist], lean [calm], weep [despair], listen; `turn` -> its comfort x0.5 and hush x0.3 (`hand` 0); events voice, phrase (G-11) | `voice_reed` |
| `mimic` | `collect` (reel) + G; Mask: `seat` (a Mask candidate, not a chore) | makes `mimic` (+0.06 a gh), a reel a session / eats a Mask at the glass, `lexicon[town]`, power 0.01 | -; stops: 2 gh, the filaments never touch her face | talk [speak], blank [resist], spoil [defiant], watch, endure; `blank` -> mimic gain x (1 - 0.6 blank); `spoil` -> that Mask's tell +0.1; event reel | `mimic_reel` |
| `lexicon` | drone: `carry` (items to the tray) + G | makes `lexicon[town]` (+0.08 a gh), routes 10 hoard items a gh (food, tools, medicine, coins, bait) / eats hoard items, power 0.01 | `med.hoarse` +0.08 a gh; stop: hoarse 0.6 | answer [speak], lie [defiant], silent [silence], endure, hoarse [sag]; `lie` -> a lie share of her town's lexicon; `silence` -> gain x (1 - 0.7 silence); event item | the item in hand (hoard) |
| `ignition` | wright: `unjam` (rethread), `restart` (slipped belt), `spark` (a black start, charge 1.0) + G | makes `charge` (+0.125 a woman x (0.6 + 0.4 calm)) / eats `torque` >= 0.3, power 0.01; stores the pile's charge | `med.strain` +0.02 a gh; stops: no discharge while anyone is over 130 bpm, one in 90 s, never through her | endure, calm, fear [panic], unrest [resist], watch; `unrest` -> her charge build x (1 - 0.5 unrest); events arc, tingle | - |
| `lung` | wright: `restart` (stilled) + G | makes `pneuma` (+0.042 a pacer), `rhythm`, the vines' refill x (1 + 0.12 a pacer) / eats `water` 0.05 (vine beds), power 0.004 + idle 0.004 | -; stops: the mask lifts at fear 0.6 or nausea 0.4, SpO2 floor 94 (a relief valve), 8 gh | breathe [calm], strike [break], stutter [panic], drift, endure, despair; `strike` -> sync x (1 - 0.6 strikers / pacers), two within 30 s: a hive-wide stutter; events stutter, mask | - |
| `orrery` | wright: `restart`, `unjam` (rebalance); `collect` (flasks) + G | makes `haem` 0.58 units a gh (1 unit = 100 ml) / eats `salt` 0.01, power 0.02, heat 0.01; stores haem 6 | `med.hb` +0.069 a unit drawn; stops: hb 0.25, blood loss 0.12 (the bowl counted, rinsed back), consciousness 0.6, 130 bpm, 2.9 units a session | endure, count, dizzy [sag], faint, plead, struggle, cold [endure]; `tense` (struggle) -> the draw x (1 - 0.3 tense); events bowl, dizzy, faint, cold | `haem_flask` |
| `spinneret` | wright: `restart`, `unjam` (rethread; a sealed gland needs bloom 1); `collect` (bobbins) + G | makes `clotsilk` 0.667 bobbins a gh / eats `ichor` 13.3 ml a gh, power 0.01; stores clotsilk 8 | `med.plt` +0.08 a gh; stops: plt 0.35, any open bleed, blood loss 0.1, consciousness 0.7 | endure, whisper [talk], struggle, dizzy [sag], watch, despair; `slack` (struggle) -> silk x (1 - 0.4 slack); event bobbin | `clot_silk` |
| `thorn` | wright: `refill` (towndust 1 = 4 doses), `elute`, `restart`, `unjam` (bound); `collect` (vials) + G | makes `serum` (3 x titre doses a 3-gh press), deck-2 `heat` 0.05 a fever / eats `towndust` 0.25 a dose, `water` 0.02, power 0.01 (0.025 pressing); stores serum 6 | `med.titre`, `med.dose`; core temp +1.4 C over the fever day; press plasma +0.04 a gh; temp band (35.9, 38.5); stops: mist at 38.0 C, the gall at 38.3, a reaction (2 % a dose) stops and bars her, one dose in 3 days, never a press on a draw day | endure, fever [sag], plead, watch, struggle, despair; `flinch` (struggle at a dose) -> the dose misses with p 0.5 flinch; events dose, fever, press, reaction | `serum_vial` |
| `bellows` | wright: `restart`; `collect` (flasks) + G | makes `ichor` 35 ml a gh, `lumen` +1 a 150 ml / eats `water` 0.04 (her drip), power 0.005, heat 0.005; stores ichor 300 | `med.plasma` +0.024 a gh; thirst +0.04 (the drip gives it back); stops: thirst 0.7, plasma 0.45, systolic < 95, 300 ml | endure, drift, plead, struggle, despair, watch; `tense` -> ichor x (1 - 0.4 tense); events wave, flask | `ichor_vial` |
| `bloom` | wright: `tonic`, `cut`, `grow` (the growth queue), `restart` (chilled); `collect` (flasks) + G | makes `bloom` 1 a cycle / eats `ichor` 60 ml a cycle, power 0.02, heat 0.02; stores bloom 3 | `med.mob` (marrow 0 -> 1 over 48 gh; back ache 0.2-0.35); collecting: plasma +0.025 a gh; stops: an ache under the left ribs stops and bars her, cycles 20 days apart, three in all | endure, ache [sag], watch, plead, struggle, despair; `tense` -> collection x (1 - 0.3 tense); events tonic, ache, flask | `bloom_flask` |
| `orchard` | drone: `carry` (gel, salt: care, w 1.4) + G | makes recovery (3.7), transfusions / eats `gel` 0.05, `salt` 0.005, `water` 0.1 a couch, `haem` 1 a transfusion; power 0.005 + idle 0.004 (care, shed 5), heat 0.004 a couch | recovery: hb -0.18 a day (+ -0.07 a transfused unit), plt -0.5, plasma -0.75, hunger and thirst toward 0.2, energy +0.06 a gh; temp band (36.6, 37.7); the line seals if she pulls it; never above 38 C | rest [drift], talk, eat [endure], refuse [resist], despair, sleep [doze]; `refuse` -> her drip recovery x0.5 (the fed clamp still holds); events drip, transfusion, warm | `drip_flask`, `salt` |
| `arbour` | wright: `resin` (geodes 1, ichor 10 ml); drone: `carry` (dressings) + G | makes fracture set and knit (0.133 a gh to 0.8), bleeding -80 %, infection -0.08, bone +0.02, `medicine` (+0.02 a gh with a healer) / eats `geodes` 1 a fracture, `clotsilk` 1 a dressing, `ichor` 10 ml a cast, `medicine` 1 (optional); power 0.005 (care), heat 0.01 | the patient's limb parts only (`devices.body_parts`); stops: sedation <= 0.3, the cage's pressure capped, never the chest or hips | patient: endure, pain [sag], calm, watch, plead; healer: tend [work], hide [resist], talk; `hide` -> the hive's medicine gain x0.3; events set, cast | `splint`, `clot_silk` |
| `inmost` | keeper: `keep` (every 4 gh: water, gel, a blanket); wright: `restart` + G | makes `flow`, `temper`, `lumen` (+0.125 x flow a gh) / eats the engine deck's waste heat (it moves it), power 0.02 | - (a rested woman kept warm); stops: a handover at fear > 0.7 for 2 gh, energy 0.3, 12 gh | rest [calm], hold [resist], flutter [panic], drift [doze], despair, listen; `hold` -> temper's rise x (1 - 0.7 hold); events alarm, handover, phrase (G-11) | `lumen_cell` |
| `lattice` | wright: `restart` + G; Cantor: action `read` | makes `reckon` (+0.05 a mind-gh of consensus) / eats known towns and places (reads), power 0.005 + idle 0.005 | head ache <= 0.4; stops: energy 0.15, head pain 0.4, 4 gh | reckon [work], collude [defiant], strain [sag], drift, despair; `collude` -> a ring sum >= 1.5 makes the next sum false; events sum, check | - |
| `murmur` | + G (`service` mends a cut vein) | makes `calm[d]` (+0.4 x voice_q to each deck reached, -0.25 x hope slipped) / eats power 0.005 | `med.hoarse` +0.08 a gh; stop: hoarse 0.6 | speak, hope [defiant], silent [silence], hoarse [sag], despair; `hope` -> her calm x (1 - 0.6 hope), listeners' hope +0.02 a phrase, a `help` rumour; `silence` -> no calm from her | - |
| `galvanic` | wright: `restart` (+ charge 0.2), `brine` (salt 1 + water 2) + G (`service` lays bypass plates) | makes power (0.075 a closed cell x q_min), the pile's lumen from surplus, heat 0.05 a string / eats `salt` 0.02, `water` 0.1 a running string, `charge` 0.2 a restart; stores lumen 20 | `med.strain` +0.06 a gh; stops: the draw tapers above strain 0.5, her cell shunts itself at 0.7 | endure, share [endure], slump, open [resist], despair, watch; `share` -> she takes 20 % of the weakest neighbour's strain rate; `open` -> the string drops that beat; events drop, run | `lumen_cell` |
| `stepmill` | wright: `unjam`, `restart` + G | makes `torque` (0.15 a climber x tone_f x grip_f), heat 0.04 / eats `crowns` (one a climber), power 0.005 | strain +0.07, energy -0.06, feet ache; stop: her stall at energy 0.08 | climb [walk], resist, stumble [resist], slump, despair; `resist` -> her climbing x0.4 and a crown pulse; events pulse, stumble, collapse | `thrall_crown` (prised off on release) |
| `galley` | wright: `restart` (uncoupled) + G (`service` the relief valve) | makes `sap` (+0.055 a rower x tone_f x grip_f), heat 0.04 / eats `crowns`, power 0.005 | strain +0.065, energy -0.055, forearm ache; stop: at energy 0.08 her oar unships | row [work], resist, slump, whisper [talk], despair; `resist` -> her stroke x0.4 and a crown pulse; events pulse, stroke | `thrall_crown` (on release) |
| `yoke` | wright: `restart` (the fouled valve: N-10) + G | makes `water` (+8 units a beam x (0.7 + 0.3 bond) x (0.7 + 0.3 tone)), heat 0.08 / eats -; the cistern cap +20 a beam | strain +0.05, energy -0.05; stops: the beam locks level under energy 0.1, water at hand, 8 gh | lift [work], carry [work], rest [endure], defy [defiant], talk, despair; `carry` -> her strain x1.5, her partner's x0.5; `rest` -> both lock the beam; `defy` -> both: the beam stops; events lock, parted | - |
| `palate` | drone: `carry` (food to the gut); `collect` (portions, salt) + G | makes `gel` (0.04 a nutrition point x (1 + 0.5 gel_q)), `salt` (0.03 a fold-gh, x0.5 without a taster, + 0.03 an item), `gel_q`, `home[town]` / eats `food` (4 items a gh a fold), `water` 0.05, power 0.005; stores salt 6, gel 10 | nausea (body) from tasting; `med.hush` +0.02 a home-gel meal; stop: the cup withdraws above nausea 0.4 | taste [endure], refuse [resist], nausea [sag], watch, despair, remember [relive]; `refuse` -> gel_q gain x (1 - 0.7 refuse), home x0.5; events cup, home | `hollow_gel`, `home_gel`, `salt` |
| `somnarium` | keeper: `wake` (the shift change); wright: `restart` (the clock) + G | makes recovery (energy +0.3 a gh, strain -0.06 a gh, stress -0.04 a gh), the shift clock (the first built keeps it) / eats power 0.005 (care), heat 0.004 a bed | recovery for labour only; no sedation; woken gently | sleep [doze], dream, wake [calm], drift, lie_awake [watch]; no will flag (`lie_awake` lowers her energy gain x0.6); events wake, shift | - |
| `mindseye` | wright: `apply` (designs 1), `restart`; drone: `tools`; `collect` (slate) + G | makes `designs` (+0.15 x (0.5 + mind) x (1 + 0.3 craft)) / eats `tools` 1 a design, power 0.02; stores designs 3 | head ache <= 0.35; stops: 3 gh, energy 0.25 | design [work], flaw [defiant], strain [sag], watch, despair; `flaw` -> the next design's device faults U(2, 5) days later; events line, slate | `design_slate` |
| `mirrorhands` | wright: `install` (at the looms); `collect` (spool) + G | makes `hands[skill]` (+0.25 x fidelity) / eats power 0.01 | strain +0.03, hands ache; stops: strain 0.4, 3 gh | perform [work], spoil [defiant], tire [slump], watch, despair; `spoil` -> fidelity 1 - 0.8 spoil (loom faults +0.02 a gh); event taken | `hand_spool` |
| `throatway` | keeper: `meet` (HollowHandoff), action `put` (into the capsule); wright: `free_capsule`, `unjam` (iris); drone: `goods` + G | makes transit (5-20 clock s a trip) / eats `pneuma` 0.02 a trip, `sap` 0.001 a dock, `plates` 1 a 40 trips; idle 0.002 | -; stops: no launch unsealed or while her nausea > 0.5, fail-open on pressure loss, docking deceleration capped, fresh air | curl [endure], panic [claustro], call (muffled), count [listen]; `count` -> p 0.08 x count a trip she learns a `route` fragment; events swallow, dock, coast | the capsule's crate (hoard) |
| `vigil` | drone: `water` (spouts) + G; sentinel: `answer` (a converge, not a `tend`) | makes `light` (`st.lt` 6-14), sightings (`seen`), `lumen` +0.125 a gh / eats `water` 0.005, heat 0.002 (comfort); no power | energy -0.05, eye strain `ah.eye` +0.075 (-0.075 a 60-s blink-rest); stops: dark at energy 0.15 or eye 0.6, the perch takes her weight | watch, avert [silence], guide [defiant], flare [engaged], doze, despair; `avert` -> no sighting of what she averts from; `guide` -> `st.gd` (G-12); events sight, blink, dark | `lumen_cell` |
| `ganglion` | wright: `restart` (grounded) + G | makes `nerve[d]` / eats power 0.01 | energy -0.06, nerve strain `ah.ns` +0.075, head ache <= 0.25; stops: nerve strain 0.6, she may faint (`conscious_floor` 0) | relay [work], scream [break], tap [talk], drift [doze], fear [panic], despair; `scream` -> two knots within 20 s: the deck's crowns slack 60 s, its orders lost; `tap` -> a `strike` rumour along the trunk; events glimpse, order, scream, `tap` (G-11) | - |
| `berth` | wright: `restart` (drained) + G | holding in stasis (her clock stops) / power 0.01 (care) | v1 (stasis) | v1 | - |
| `frame` | v1 `restart`; `collect` (gems, the v1 belt) + G | plasma -> a gem a 250 ml, `lumen` +1 a gem / power 0.02 | v1 `med.plasma`; stop 0.32 blood loss (v1); RX: the gland's blood always goes back (F-2) | v1 | `gem_*` |
| `cocoon` | v1 `crack`; wright: `restart` (soured) + G | `geodes` 1-4 a crack x heat_f / power 0.005, heat 0.02 | v1 `med.bone` | v1 | `gem_*` (large) |
| `loom` | v1 `collect`; wright: `crown` (silk 3 + lumen 1), `unjam` (snapped) + G | parts: `plates` 0.5, `silk` 0.3, `lumen` 0.2 (v2 split) / `crowns`, power 0.005 | v1 `med.strain` | v1 | `chitin_plate`, `neural_silk`, `lumen_cell`, `thrall_crown` |
| `memory` | + G | known towns, places, lures, faces / power 0.03 | v1 | v1 | - |
| `cradle` | wright: `scrape` (resin) + G | recovery, `resin` 0.02 a gh / power 0.005 (care), heat 0.004 | v1 recovery, `med.hush`, `med.calls` (+0.04 a gh for the patterns played near) | v1 | `hush_resin` |
| `organ` | wright: `unjam` (cracked alcove) + G | `reach` x (0.85 + 0.15 rhythm) x (0.8 + 0.2 calm) / - | v1 `med.hoarse` | v1 | - |
| `dynamo` | v1 `unjam` + G | power 0.35 a walker x tone_f x grip_f, heat 0.04 / `crowns` | v1 `med.strain` | v1 | `thrall_crown` |
| `maw` | v1 intake; wright: `unjam` (jaw) + G | intake -> the Surface Lock capsule (v2), the band / power 0.01 | v2: `med.band`; v1 mark fades (F-13) | v1 | her own items (hoard) |
| `vine` | v1 `bowl` (keeper) + G | `gel` 0.35 a vine x lung x heat_f x perfusion (v2) / `water` 0.05, heat 0.01 | - | - | `hollow_gel` |
| `echo` | + G | kept voices (v1; read by the Consoler) / power 0.01 | v1 | v1 | - |
| `skinvat` | v1 `skin` + G | faces x heat_f / `faces`, `lumen` 1 a face, heat 0.02 | - | - | - |
| `rest` | wright: `restart` (fouled) + G | units mend x1.6 with ichor / `ichor` 10 ml a mend-hour, heat 0.01 | (the aliens' own) | - | - |
| `nexus` | - | the Cantor's dais (the Lattice's sums, the Vigils' relayed sight, the census, the Ganglion trunk end here) | - | - | - |

### 2.4 Chore names in the browser (CLIENT 7.3 re-keyed)

`tend.j` is one of ECONOMY's jobs or the action names of N-10; CLIENT's `KIND.service` tables are keyed by them (an
unknown job falls back to `service._`). CLIENT's proposals map so:

| kind | CLIENT 7.3 job -> canonical `tend.j` |
|---|---|
| carousel | `load`/`receive` -> `put`; `crank` -> `turn`; `lancet` -> `service`; `retest` -> (none: dropped); `unjam` |
| tally | `read` -> `read` (action); `untangle` -> `service` |
| shelfward | `round` -> `round` (action); `grille` -> `put`/`take`; `spouts` -> `water` |
| censer | `refill`; `breath` -> `breathe` |
| carillon | `free` -> `restart`; `tune` -> `service`; `score` -> `read` (action); + `call` (action: the Keeper at the drum) |
| lavage | `lines` -> `put`; `arch` -> `service`; `floor` -> `unjam`; `drains` -> (none: dropped) |
| drover | `clutch` -> `unjam`; `round` -> `put`/`take` |
| consoler | `seat` -> `put` |
| mimic | `reel` -> `collect`; the Mask's sit is its own action (no `tend`) |
| lexicon | `tend` -> `carry`; `listen` (Mask) -> (none) |
| ignition | `belt` -> `unjam`; `ground` -> `service`; `launch` -> `launch` (action, Pilot); + `spark` |
| lung | `free` -> `restart`; `pacer` -> `put` |
| orrery | `rebalance` -> `unjam`; `restart`; `flask` -> `collect` |
| spinneret | `thread` -> `unjam`; `regrow`; `bobbin` -> `collect` |
| thorn | `refill`; `elute`; `vial` -> `collect`; `dose` -> (none: dropped) |
| bellows | `flask` -> `collect` |
| bloom | `cut`; + `tonic`, `grow` (CLIENT adds service points) |
| orchard | `refill` -> `carry` |
| arbour | `resin`; `dress` -> `carry` |
| inmost | `bleed` -> `service`; `restart`; + `keep` (Keeper) |
| lattice | `read` -> `read` (action); `tend` -> `restart` |
| murmur | `water` -> (none: no chore; dropped) |
| galvanic | `bridge` -> `service`; `restart`; `pile` -> `brine` |
| stepmill | `unjam` |
| galley | `valve` -> `service`; `crank` -> `restart` |
| yoke | `valve` -> `restart`; `water` -> (none: dropped) |
| palate | `feed` -> `carry`; `tend` -> `service` |
| somnarium | `wake` |
| mindseye | `apply`; `tools` |
| mirrorhands | `install` |
| throatway | `send` -> `put`; `meet`; `unstick` -> `free_capsule`; `goods` |
| vigil | `glass` -> `repair`; `stalk` -> `service`; `shift` -> `put`/`take` |
| ganglion | `ground` -> `restart`; `shift` -> `put`/`take` |
| the 14 | as CLIENT 7.3 (`restart`, `unjam`, `crack`, `collect`, `skin`, `inspect`, `study`) |

---------------------------------------------------------------------------------------------------------------------

## 3. The canonical interfaces

### 3.1 The KindSpec declaration (`sentient/hollow/kindspec.py`)

ECONOMY 4.2's schema, amended by this document: `place` removed (N-16); `deck` a tuple of ints and `hall` a tuple of
LAYOUT room keys (N-1, N-2); `block` = LAYOUT's row with its id (N-3); `pose` CLIENT's (N-5); `st` = the published keys
and their push steps (N-6; CLIENT's names); `session` gains `cap_vol` (F-1's volume caps); `body` gains `posture`
(`standing seated reclined lying curled walking working free`, read by `update_held`'s flags, ECONOMY 4.5) and
`conscious_floor` must be 0 (F-4); `verbs` and `effects` are filled by `panel.compile_controls` from the kind's
`Controls` table (N-8), never written by hand; `amb` = what the kind adds to the ambient record (`{"sight": bool,
"adds": (amb keys)}`; sounds are CLIENT's `KIND.sound`); the generic chores (`repair`, `regrow`, `service`) are appended
for gen-2 hives by `kindspec` itself. Validation at import (`_K(**fields)`): unknown field -> `ValueError`; every DSL path
in `kindspec.PATHS`; every resource in `RESOURCES` (3.6); every verb class in `VERB_CLASSES + ("hive",)`; every effect in
3.9's grammar; `slots == len(pose)` when `pose` is a tuple; `body.conscious_floor == 0.0`; `st` keys a subset of the
dump CLIENT's test reads (G-13).

One example in full - the Haem Orrery (values: ECONOMY R1-R7 and 7.2, CONTROLS 4.2.1, LAYOUT 8.2/8.5, CLIENT 6.0b/6.13;
`SPEC` rows and lines are written by the kind's wave and tuned by ECONOMY's M1 scenarios):

```python
SPECS["orrery"] = _K(
    # identity (ECONOMY, from the selection)
    key="orrery", name="Haem Orrery", noun="the haem orrery",
    describe="Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, "
             "the rest goes back.",
    alien=("Morauveth-Ulm", "the turning red"),            # glyph word: panel_math.glyph_word("Morauveth-Ulm") = [103, 18]
    gen=(2,), tier="A", module="dev_orrery",
    hooks=("st0", "on_enter", "tick", "ease", "bg", "work", "catch_up", "on_free", "give_back", "emergency", "restart",
           "unjam", "session_s", "exposure", "vals", "shown", "scores", "feel", "body_text",
           "do_ret", "do_clamp", "do_withdraw", "do_weight"),   # each must exist on the registered kind (R-2)
    # placement (LAYOUT 8.2, 8.5; counts live in hive2/table.py, not here)
    deck=(2,), hall=("sanguine",),
    block={"id": 497, "label": "Haem Orrery", "shape": "carpet", "rgb": (46, 70, 56), "light": 5},
    # slots and bodies
    slots=1, holds=True, capacity=True, pose="orrery", crowned=False,
    recovery=None, care=False,
    # power (ECONOMY 2.5): pu a slot, pu idle, shed band
    draw=0.02, idle=0.0, needs_power=True, shed=3,
    # the economy (ECONOMY R2): per occupied slot per gh at full satisfaction
    makes={"haem": 0.58}, eats={"salt": 0.01}, stores={"haem": 6.0}, heat=0.01,
    mult=("rhythm", "perfusion", "calm", "anatomy"), tray={"haem": 3},
    # the tile (CLIENT 6.0b): published key -> push step (0 = any change)
    st={"sp": 0.05, "bowl": 0.05, "tilt": 0.1, "cw": 0, "fl": 1},
    # sessions and rotation (ECONOMY R3; the session clock, F-1: end_t = start + the lesser of cap_h and cap_vol at the
    # hive's rate when the session starts; only ever lowered)
    session={"kind": "session", "cap_h": 5.0, "min_h": 0.5, "cap_vol": {"haem": 2.9}},   # min_h: the allocator's
                                                           # hysteresis (5.5), never past end_t
    exit=[({"any": [[["ah.drawn", ">=", 2.9]], [["med.hb", ">=", 0.25]], [["body.blood_loss", ">=", 0.12]],
                    [["body.consciousness", "<", 0.6]], [["ah.hr130_s", ">=", 60]]]},
           ("orchard", "cradle", "berth"), "drained")],
    entry=[["med.hb", "<", 0.06], ["med.plasma", "<", 0.25], ["body.hunger", "<", 0.4], ["med.draw_h", ">=", 24]],
    #   med.draw_h: game hours since her last frame, Orrery or press draw (new PATHS entry; the three kinds stamp med.draw_t)
    fit={"apt": [("ledger.hb", 1.0), ("calm", 0.2)], "hist": ("faint", "drained")},   # hb grade x (0.8 + 0.2 calm)
    # med and body (ECONOMY R4, 8.3)
    med={"hb": {"in": 0.04, "cap": 0.25}},                 # +0.069 a unit drawn (~0.04 a gh); cap = its own stop
    stops=[[["med.hb", ">=", 0.25]], [["body.blood_loss", ">=", 0.12]], [["body.consciousness", "<", 0.6]],
           [["body.hr", ">", 130]], [["ah.drawn", ">=", 2.9]]],     # past any: ah["ease"] = why; the bowl rinsed back
    body={"fed": True, "warmth": 1.1, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pain", 0.2), ("r_forearm", "pain", 0.2), ("back", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    # chores (ECONOMY R6 + G-8); repair, regrow and service are appended for gen-2 hives; "anim" is the server's npc.anim
    # ('work' for every device chore) - the browser's style is CLIENT's KIND.service[job] (2.4)
    chores=[
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "==", True]],
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "==", True]],
         "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"),
         "when": {"any": [[["dev.tray.haem", ">=", 3]], [["hive.line.torque", "<", 0.3], ["dev.tray.haem", ">", 0]]]},
         "w": 0.9, "dur": 4.0, "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
    ],
    # the player's controls (CONTROLS 4.2.1): filled by panel.compile_controls(dev_orrery.controls) - shown for reading
    verbs={"ret": "care", "dial": "care", "clamp": "release", "withdraw": "release", "free": "release",
           "override": "release", "weight": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage", "flask": "loot",
           "restart": "hive", "unjam": "hive", "rebalance": "hive", "retune": "hive", "rekey": "hive"},
    effects={"weight": "jam", "flask": "take:haem_flask:1", "override": "stop", "ov_push": "break"},
    # the mind (ECONOMY 7.1-7.2)
    mind={"modes": ("endure", "count", "dizzy", "faint", "plead", "struggle", "cold"),
          "hm": {"dizzy": "sag", "cold": "endure"},                       # new internal modes -> documented hold.m
          "spec": {"dizzy": (0.3, 0.5, 0.7, (12, 20), "down", None),     # sg, sa, ey, line gap, gaze, shout
                   "cold": (0.2, 0.3, 0.9, (14, 24), "down", None)},
          "class": {"dizzy": "quiet", "cold": "quiet"},
          "scores": "scores",
          "events": {"bowl": ("count", 4.0, "orrery.bowl", [("disgust", 0.1)], None)},
          "will": {"struggle": "tense"}, "reads": {"tense": "the draw x (1 - 0.3 tense)"}, "bg": {"tense": 0.1},
          "context": ("hb",), "words": {"count": "Counting what drains into the bowl"}, "pains": "orrery",
          "persona": "orrery", "body_text": "body_text",
          "lines": ("enter", "endure", "count", "dizzy", "faint", "plead", "struggle", "cold", "bowl")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},                                     # sight.orrery: a first-sight kind
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
)
```

The kind's module (`dev_orrery.py`) holds its procedure and its `controls = Controls(...)` table (CONTROLS 3.2: head,
tabs, dials, verbs with `when`/`do`, sequences, override, overload, cosmetics, presets, logs, exposure); `compile_controls`
writes `verbs` and `effects` into `SPECS["orrery"]` at registration, so the registry, the guard and the sync test see one
truth. A fixture (e.g. `tally`) declares `slots=0, holds=False, capacity=False, pose=None, mind=None, session=None`.

### 3.2 The plan keys the other systems read (LAYOUT 15, unchanged)

| plan key | shape (LAYOUT 15) | read by |
|---|---|---|
| `gen`, `w`, `d`, `skirt`, `seed`, `doctrine`, `size`, `box`, `extent` | as 15 | `manager` (`_found`, restore), siting, the plan message |
| `decks` | `[{"id": 1..3, "name", "floor", "feet", "top", "band"}]` | ECONOMY (`deck_of`, power per deck), the plan message (`y0` = feet, `y1` = top's ceiling) |
| `rooms` | `{key: {"deck", "kind", "box", "floors", "segs", "sees"}}` | `route`, activation (`sees`), ECONOMY (adjacency: bells, haze, first sights), the plan message (`halls`) |
| `portals`, `links`, `doors` | as 15 (`doors[].sap`, `role`) | `route`, ECONOMY (sap doors), the plan message (`portals`) |
| `devices` | spec v2: `{"id", "kind", "deck", "a", "f", "slots", "stand", "room"/"hall", "var", "sc", "fp", "path", "walk", "wheel", "hub", "hang", "gates", "peal", "spire", "gut", "mask_seat", "chute", "station", ...}` | `Devices.make` (transforms every point and box), `tile.g` (3.8) |
| `consoles` | `[{"cell", "dev", "stand"}]` | `_found` -> `hive["consoles"]` (`"x,y,z"` -> id), CONTROLS |
| `belts`, `belt_lines`, `gullet`, `gullets`, `vaults` | as 13.1-13.2 | ECONOMY logistics |
| `tanks`, `tubes` | as 13.4-13.5 | the plan message (`tanks`, `runs`) |
| `alcoves` | `[{"id", "deck", "hall", "kinds", "spec", "a", "f", "stand", "fp", "cells"}]` | ECONOMY growth (`H.grow_device`), the plan message (`buds`) |
| `stations` | `[{"dev", "deck", "name", "dock", "stand", "run"}]` | ECONOMY (legs, handoffs, goods), the plan message (`stations` + `s`) |
| `counts` | `{kind: built}` | ECONOMY (prefill favourites, wants), R-8 |
| `rest`, `spawn`, `spawn_by_deck`, `patrol`, `patrols`, `posts`, `zones`, `capacity`, `pad`, `gate`, `ramp`, `nexus`, `skinvat`, `anchors`, `gallery_cfg`, `pens` | as 15 | `manager`, castes (homes per deck: ECONOMY 6.4), activation |

Runtime API on `H` (LAYOUT 1.1, 19): `H.deck_of(hive, pos) -> 0..3`; `H.legs(hive, from_cell, to_cell, who=None) ->
[{"kind": "walk"|"capsule"|"stair", "from", "to", "deck", "est_s"}]`; `plan_route(H, hive, frm, to, who)`;
`H.grow_device(hive, alcove_id, kind) -> dev | None`; `hive_at(pos, r=None)`; `inside(hive, pos, pad=0)`.

### 3.3 The browser's plan message and its two companions

Built by `manager` from the plan meta, sent per gen-2 hive on join and when the player first comes within 220 m (never
for v1 hives); world coordinates; decks are 0-3 (N-1):

```
{t: 'hollow', kind: 'plan', hive, gen: 2, rot, ext: [x0, z0, x1, z1], surf: oy,
 decks:   [{id: 1..3, y0: feet, y1: the deck's highest ceiling}],
 wells:   [{id: 'column', box, decks: [1, 2, 3]}, {id: 'light', box, decks: [1]},
           {id: 'bell', box, decks: [1]}, {id: 'spire', box, decks: [0, 1]}],                      // P-1 (a)
 portals: [{id, box, a, b}],
 halls:   [{id: room key, name: ROOM_TITLES[key], deck, box}],                                      // P-1 (b)
 runs:    [{id, type, deck, r, pts}],            // type: trachea nerve shaft sap water heat power speak optic haem ichor plasma
 stations:[{dev, run, s}],                       // s: metres along run from its first point (P-1 (c))
 tanks:   [{id, kind, deck, box}],               // kind: cistern sap haem gel serum resin (P-1 (e))
 buds:    [{id, a: [x, y, z], f, deck, kinds: [...], gr}]}                                          // P-1 (d)

{t: 'hollow', kind: 'bud', hive, id, gr}         // a growth in progress crossed a 0.05 step; at 1.0 the device appears
{t: 'hollow', kind: 'levels', hive, pw: [b1, b2, b3], band: [..3], tq, sap, water, pneuma, haem, gel, serum, resin}
                                                 // every 2 real s within 220 m when anything changed (0.05 steps); P-2
```

### 3.4 Panel v2 (CONTROLS 2, binding; CLIENT renders it)

Browser -> server (game thread; `pos` = the cell the panel was opened from; within 7 m to open, 9 m to act and stay):
`hdev_open {pos, focus?, tab?}`, `hdev_focus {pos, slot, tab}`, `hdev_act {pos, a, slot, arg, ph: 'tap'|'down'|'up'|
'cancel', rid}`, `hdev_cfg {pos, cfg, final}`, `hdev_preset {pos, op: 'load'|'save'|'delete'|'reset', name}`,
`hdev_find {pos, q, by: 'name'|'town'|'kin', page, rid}`, `hdev_close {pos}`.

Server -> browser: `hdev_open {pv: 2, pos, sig, kind, dev, label, alien: {name, tr, g}, describe, hive, slots, focus,
tab, head: [widget], tabs: [{id, label, icon, kids: [widget]}], cos, cfg, presets: [{name, builtin, cfg}], vals, rt, v,
refresh}`; `hdev_live {pos, sig, v, rt, focus, tab, vals}` (0.5 real s, changed values only); `hdev_result {pos, rid,
a, slot, ok, code, text, need?, prog?}` (codes `ok holding cancelled stale bad refused precondition hold_short need_item
cooldown wrong locked_out nothing full busy`); `hdev_found {pos, rid, q, by, page, pages, total, rows: [{id, band, name,
town, tone, deck, place, ago, pos: [x, z], acts}]}`; `hdev_presets {kind, list}`; `hdev_state {pos, tile}` (unchanged);
`hdev_close {pos}`; `notify`.

Widget: `{w, type, label, tip?, g?, scope: 'device'|'slot', ...type fields}`; types (30): `section slotmap gauge meter
bars vitals spark wave curve flow map log readout list lamp dial button toggle phrases seq lock tray find face bones pins
strip series ring note`; values `null` = unknown; `{v, h: true}` hidden; `{v, t: tone}`; tones 0-3 with a word.
Standard ids: `h.state h.power h.who slots vit toll mode lines alarm log`, and `d.<dial> a.<verb> seq.<s> lk.<lock>
tray.<verb> find`.

Value sources (CONTROLS 2.5, amended by N-6/F-14): `st.<key>` published tile state; `pr.<key>` = `dev["proc"][key]`;
`s.<key>` = `dev["proc"]["s"][slot][key]`; `p.<dial>` = `dev["p"][dial]`; `tray.<res>` = `dev["tray"][res]`;
`med.<key>`, `vit.<key>`, `ah.<key>` (incl. `ah.end_t`, `ah.eye`, `ah.ns`, will flags); `line.<key>[@deck]` =
`ECO.level`; `stock.`, `study.`, `ledger.`, `census`; `hive.alarm|power|band|shift`; `fn:<name>` (`Kind.vals`; `fn:whispers`,
`fn:talk`, `fn:answers` read `Devices.say`, G-9); `pm:<fn>(...)` (`panel_math`, both languages; gains `hb_gdl`,
`plt_count`, N-15).

Phrases: `help hold name look breathe` (Consoler, Heart); taps `hope together wait` (Ganglion); effects by key from
`captive_mind.PHRASE_FX` (G-11). Locks: CONTROLS 2.10 (`match order timing pins align`; `key = "%d|%s|%s|%d" % (seed &
0xffffffff, dev id, lock id, epoch)`; three wrong: 30 real s out; epochs in `dev["locks"]`; clues on the tile `st.clue`).

### 3.5 Effects (`{t: 'fx', kind, ...}`, through `dev_cradle.fx` within 128 m unless said)

| fx kind | fields | emitted by (owner) | the browser (CLIENT) | kick |
|---|---|---|---|---|
| `hollow_arc` | pos | `dev_ignition` at each discharge (ECONOMY) | the bolt up the spire, ramped; globes dim | `jolt` |
| `hollow_peal` | pos, seq, pat | `dev_carillon` at each call (ECONOMY) | the striker's sequence, tube swings (HEAR 120) | `bell` (the hushed in hearing) |
| `hollow_haze` | pos, on | `dev_censer` at a breath's start and end | ribs contract, haze born / thinned | - |
| `hollow_startle` | pos, slot | `dev_carousel` when the bell strikes | the bell behind her | `start` |
| `hollow_capsule` | id, from, to, dur, cargo, nid | `dev_throatway` at a launch (`from`/`to` = station dev ids; a reroute re-sends the same `id` with `from: null`, G-17) | the capsule along the trachea runs (`stations[].s`) | `launch`, `dock` |
| `hollow_bobbin` | pos | `dev_spinneret` at each bobbin | the bobbin rolls to the rack | - |
| `hollow_flask` | pos, k | the kinds' `collect` and loot (`k`: haem, bloom, ichor, serum) | a flask or vial taken | - |
| `hollow_heart` | pos, what: stop/shock/restart/handover | `dev_inmost`; the framework on a cut-down (ECONOMY) | the beat stops or resumes; `sig.shock` | `beat` (shock) |
| `hollow_strike` | pos | `dev_lung` at a stutter | the sacs shudder, the ceilings' breath falters | `stutter` |
| `hollow_scream` | pos, deck | `dev_ganglion` at a scream | knot flare, the nerve shock-wave on its deck | `scream` |
| `hollow_seen` | pos | `dev_vigil` at a relayed sighting (never of the hidden player, F-6) | glass ripple, a bead up the optic stalk | - |
| `hollow_missing` | pos | `dev_tally` at a missing alarm (and the player's `dim`) | one vial dims | - |
| `hollow_vent` | pos, k: sap/pneuma/heat/air | the sabotage of a line (`openv` sap, `valve3` pneuma, `closecock` heat, `bleed` air) | a coloured puff of vapour | - |
| `hollow_jam` | pos | any `jam` effect on stepmill, drover, carousel, lavage (ECONOMY's `ECO.sabotage`) | the grinding stop | - |
| `hollow_grow` | pos, kind | `growth` when a growth or a regrowth completes (ECONOMY) | the caul splits; the bud is dropped | - |
| `hollow_overload` | pos | the framework at the overload's fuse end (CONTROLS) | sparks and a shriek, no flash (CLIENT adds it) | - |
| `hollow_hold_noise` | pos, a, noise | the panel engine at a noisy hold's `down`, within 32 m (CONTROLS) | a rising mechanical noise at the device (CLIENT adds it) | - |
| existing | `hollow_free`, `hollow_mark`, `hollow_gem`, `hollow_crack`, `hollow_chord`, `hollow_pulse`, `hollow_crown`, `hollow_strip`, `hollow_tether`, `hollow_beam`, `hollow_shed`, `hollow_maw`, `hollow_mask`, `hollow_land`, `hollow_hold`, `hollow_gulp`, `hollow_bleed` | unchanged | unchanged | - |

Kicks without an fx: `fasc` (a Galvanic fasciculation, seeded in the browser), `sig` (a conduit spark reaching a knot),
`tug` (the Drover's `slip` counter). Unknown kinds are ignored (CLIENT 8.2).

### 3.6 Resources and items

**Lines** (`hive["eco"]["line"]`, 0..1): stored - `sap`, `pneuma`, `water` (`L["water"]` = `eco["water_u"]` / cap),
`charge`, `brine`; instantaneous - `torque`, `rhythm`, `flow`, `temper`, `nerve[d]`, `calm[d]`, `heat[d]` (per deck,
index F-7); per device - `light` (a Vigil's `st.lt`), `mainspring` (a Shelf Ward tier's `st.w`). Power: per deck banks
`eco["power"]["bank"][0..2]`, bands `full dim shed release failed`; `hive["power"]` the legacy mean.

**Stocks** (`hive["eco"]["stock"]`; base caps + devices' `stores`): `haem` (units, 1 = 100 ml), `clotsilk` (bobbins),
`ichor` (ml), `serum` (doses), `towndust`, `bloom` (flasks), `salt`, `resin`, `designs`, `gel` (pods), `food` (items),
`plates`, `silk`, `gems` (`gems_q` sub-dict), `geodes`, `crowns`, `tools`, `medicine`; `lumen` stays `hive["lumen"]`
(int + `power.lumen_f`); `faces` (`hive["faces"]`), `reach` (`hive["reach"]`), `money` (`hive["money"]`) as v1; the hoard
`hive["vault_q"]` (items by identity, cap 400 stacks).

**Knowledge** (`hive["eco"]["study"]`, `hive["ledger"]`, `hive["census"]`): `reflex`, `anatomy`, `mimic`,
`lexicon[town]`, `reckon`, `hands[skill]`, `medicine`, `gel_q`, `home[town]`, `designs_p`, `seen`; the ledger
`{nid: {bt, hb, plt, plasma, titre, marrow, hyg, tone, hush, g: {build, stamina, voice, nerve, mind, c (F-10)}, t, sus}}`;
the census `{band: {nid, col, deck, dev, pos, t, dim, silent}}`; v1 `known`, `known_places` (pruned at 20 days, cap 64),
`lures`.

**Items** - what each loot verb gives and what it takes from the economy (`ECO.take_loot` with `take:<item>:<n>`):

| item key | name | given by (kind: verb) | taken from |
|---|---|---|---|
| `haem_flask` (new) | Haem Flask | orrery: `flask` | `S["haem"]` 1 unit (the device's flask view) |
| `clot_silk` (new) | Clot-Silk Bobbin | spinneret: `bobbin`; arbour: `silk` | the tray (spinneret), `S["clotsilk"]` 1 (arbour's dressings) |
| `ichor_vial` (new) | Ichor Vial | bellows: `vials` | `S["ichor"]` 50 ml a vial |
| `serum_vial` (new) | Serum Vial | thorn: `vials` | the tray (`S["serum"]` 1 a vial once banked) |
| `bloom_flask` (new) | Bloom Flask | bloom: `flask` | the tray (a ripe flask = 1 bloom) |
| `hush_resin` (new) | Hush Resin (a material only) | censer: `canister` (4); cradle: `resin` (1) | the censer's charge store; the cradle's tray |
| `hive_band` (new) | Hive Band | carousel: `band`; tally: `bands` | the bands tray (none from a woman: her band comes off with her release) |
| `mimic_reel` (new) | Mimic Reel | mimic: `catch` (a timing lock) | the reel tray (that Mask's tell +0.1) |
| `design_slate` (new) | Design Slate (the deck plan on the map) | mindseye: `slate` | `S["designs"]` 1 |
| `hand_spool` (new) | Hand-Pattern Spool | mirrorhands: `spool` | the spool tray (that skill's `hands` stale) |
| `drip_flask` (new) | Drip Flask | orchard: `dripflask` | gel 0.2 + water 0.3 units, as a non-care draw (CONTROLS 3.8: offered only above the reserve) |
| `home_gel` (new) | Gel of <town> (instance `name`, `town`) | palate: `homegel` | gel 0.2 (a portion), non-care |
| `voice_reed` (new) | Voice-Reed | consoler: `reed` | the reed tray (the kept voice it held) |
| `lumen_cell` | Lumen Cell | inmost: `tap`; galvanic: `tap`; vigil: `cell`; loom: `tray` | `hive["lumen"]` 1 a cell (the pile: never raising the draw on the women) |
| `thrall_crown` | Thrall Crown (inert) | stepmill, galley, loom, dynamo: `crown` (a release step) | her own crown (no stock) |
| `hollow_gel` | Nutrient Gel | palate: `gel`; vine: `bowl` | gel 0.2 a portion, non-care |
| `salt` | Salt | orchard: `salt`; palate: `salt` | `S["salt"]` 1, non-care |
| `splint` | Splint | arbour: `splint` | the splints tray |
| `gem_*` | gems (geodes large) | frame: `gem`; cocoon: `geode` | `S["gems"]` / `S["geodes"]` (the quality mix `gems_q`) |
| `chitin_plate`, `neural_silk` | v1 | loom: `tray` | the loom's tray |
| hoard items | as stolen | lexicon: `take`; throatway: `goods`; maw: `back` | the hoard by identity (owner tags kept) |
| `hive_sigil` (needed, never given) | Hive Sigil | needed by shelfward `sigil`/`open_tier`, drover `all` | - (never used up) |

Every new item needs a sprite, an `items.py` entry and the word scans; uses stay safe (`hush_resin` is never usable on a
person). The Vault Hall mirror (ECONOMY 2.8) shows stocks as these items (`VAULT_LAYOUT`).

### 3.7 Med, hold and body fields (new), with their recovery

ECONOMY 8.3 is binding; restated with the fields CONTROLS and CLIENT read:

| field | where | range, default | raised by | recovery (OUT anywhere / cradle / orchard / somnarium) | exit / entry marks | read by |
|---|---|---|---|---|---|---|
| `tone` | `med` | 0..1, 0.8 | falls: still devices -0.1 a day, labour -0.02 a day | -0.05 a day in a niche not pacing, 0 pacing / -0.1 / -0.1 / -0.02 a day; the Drover +0.08 a gh | labour's `tone_f` | panel (`tone` meter), minds (`c["tone"]`), fit |
| `hb` | `med` | 0..1 deficit, 0 | Orrery +0.069 a unit; Bloom +0.02 a cycle | -0.06 / -0.12 / -0.18 (+ -0.07 a transfused unit) / -0.06 a day; berth 0 | Orrery 0.25; entry < 0.06 (Orrery), < 0.15 (other draws) | panel (`pm:hb_gdl`), minds (`weak`), fit |
| `plt` | `med` | 0..1 deficit, 0 | Spinneret +0.08 a gh | -0.25 / -0.5 / -0.5 / -0.25 a day | 0.35; entry < 0.08 | panel (`pm:plt_count`), body (bleeding x (1 + plt)) |
| `plasma` (v1) | `med` | 0..1 deficit | frame, Bellows +0.024 a gh, Thorn press +0.04, Bloom +0.025 | -0.25 / -0.75 / -0.75 (+ -0.03 a unit) / -0.25 a day | frame 0.55, Bellows 0.45 | as v1 |
| `strain` (v1) | `med` | 0..1 | labour, Galvanic, Spark, Mirror Hands | -0.2 / -0.6 / -0.2 a day / -0.06 a gh (somnarium) | 0.6 (v2 labour), entry < 0.25 | panel, rosters |
| `hoarse` (v1) | `med` | 0..1 | Organ, Murmur, Lexicon +0.08 a gh | -0.2 / -0.6 / -0.2 / -0.2 a day | 0.6 / 0.85; entry < 0.3 | panel |
| `hush` (v1) | `med` | 0..1 | cradle +0.04 a gh, Consoler +0.02, home gel +0.02 a meal | -0.15 a day / +0.96 (v1) / 0 / 0 | the call's pull from 0.35; the purged-cradle waiver (F-11) | Carillon, minds |
| `calls` | `med` | `{pattern: 0..1}` | cradle +0.04 a gh (patterns played near), Consoler +0.02, home gel +0.02 | -0.15 a day each (gone within ~3 days of release); humming -0.05 a bell | the pull from 0.3 | Carillon, panel |
| `titre` | `med` | 0..1, 0 | the Thorn's course | after the peak -0.05 a day | the press at the peak | Thorn, panel (`curve`) |
| `dose` | `med` | `{n, t, peak, press, bar}` | the Thorn | - | n < 3, 72 gh apart, not barred | Thorn, fit |
| `mob` | `med` | `{t, n, last, bar}` (marrow = clamp((now - t) / 48 gh)) | the Bloom's tonic | - | n < 3, 20 days apart, not barred | Bloom, ledger `marrow` |
| `draw_t` | `med` | clock time | frame, Orrery, Thorn press | - | entry: 24 gh since (3.1's `med.draw_h`) | entries |
| `grade` | `med` | `{build, stamina, voice, nerve, mind, t, sus}` | the Carousel (the hive's copy in the ledger with confidence `c`) | - | - | fit, panel |
| `band` | `med` | str or None | the Carousel's bander; v2 Maw | removed at release when the player takes it (`hive_band`) | - | census, snapshot `band: 1` |
| `mark` (v1) | `med` | True / None | the v1 Maw | fades: clears 3 game days after release (F-13); `"scar"` never written | - | snapshot `mark: 1` |
| `end_t` | `ah` | clock time | the session start (F-1) | only lowered | the session's end | framework, Cantor, panel |
| `eye` | `ah` | 0..1 | Vigil +0.075 a gh | -0.075 a 60-s blink-rest; cleared at release | Vigil dark at 0.6 | Vigil, panel |
| `ns` | `ah` | 0..1 | Ganglion +0.075 a gh | cleared at release (recovers in the niche at 0.3 a gh) | Ganglion 0.6 | Ganglion, panel |
| `phrase_ev`, `tap_ev` | `ah` | key | the panel's `speak` / `tap` | consumed at her next tick | - | `captive_mind` |
| will flags | `ah` | 0..1 | the resisting modes (`_will`) | x0.6 a tick out of the mode | - | the kind via `will(ah, flag, bg)` |
| body: `spo2`, `temp`, `nausea`, `energy`, `hygiene`, `infection`, fractures, bleeding (existing body fields) | `Body` | as the body model | the kinds through `devices.body_parts` / `ache` / `sense` only (wave 0's one door) | the body's own; the recovery kinds of ECONOMY 8.3 | the floor's marks (wave 0) and the kinds' stops (2.3) | panel vitals |

### 3.8 Snapshot and tile fields

**Tile** (`Devices.tile`): `{type: 'hdev', kind, dev, v, f, occ, pw, st, cfg, lk, g}` - `pw` = the device's deck bank
(F-7) or 0 when `dev["on"]` is false; `st` = `dev["st"]` + `fault`/`broken` from the record (N-7); `lk` = `[look | null
per slot]` (G-1); `g` = static, set at `Devices.make`: `sc: [[dx, dy, dz, yaw] per slot]` (the server's `body_at`
frames minus the anchor cell's floor centre, world axes, metres, the server's yaw), `ax: [dx, dy, dz]` (the model origin,
derived by `Devices.make` from fields the spec already has - its `hub` (lung, inmost, drover), `gut` (palate), `spire`
(ignition) or `wheel` centre (carousel) when present, else the centroid of `sc` for multi-slot kinds (the Orchard's
trunk, the Lattice's sphere, the Galley's hull, the Stair's drum, a String, a tier, a row), else omitted - so LAYOUT's
spec gains no field), `var` (`dev["var"]`), and CLIENT I-3's fields (censer `h`, carillon `c`, lung `land` and `R`,
inmost `win`, ignition `sp`, palate `chute` and `seg`, lavage `len` = its path's cells). `occ` keeps up to 16 entries.

**Person snapshot** (`hooks.snapshot`): `hold: {k, m, sg, sa, ey, at, f, s, sp, ...}` with `k = KindSpec.pose` of her
slot (I-6); `tend: {k, j, at}` on an alien at work (G-2); `called: 1` during a Carillon call (P-5); `band: 1` while
`med.band` is set; `mark: 1` while a v1 mark still glows (F-13).

### 3.9 Effect keys (ECONOMY 2.11 + CONTROLS 8.1, one grammar)

| key | does | undone by |
|---|---|---|
| `stop` | `st.on = False`, `pr.stopped = True` (occupants stay, no output) | `restart` (wright; + keeper for carousel, lavage, drover) |
| `jam` | as stop, and `dev["jam"] = True`; fx `hollow_jam` on carriers | `unjam` (wright; the spinneret's sealed gland needs bloom 1) |
| `break` | `dev["broken"] = True` (empty, or after a safe release only; the guard checks) | `regrow` (bloom 1 + clot-silk 2, 0.5 day) |
| `line_zero:<line>[@deck|@dev]:<h>` | the line held at its sabotage floor (`SAB_FLOOR`: sap 0.2, flow 0.2, rhythm 0.3, else 0) for h gh; `h = 0`: a stored line (or a tier's mainspring) emptied now, refilled by production | time; `@dev` holds (the Murmur's vein, a bled pawl) by `service` |
| `nerve_zero:<deck or @deck>:<h>` | `nerve[d]` 0, crowns on d slack, no restarts by order | time, or `restart` at the Ganglion |
| `stock_spoil:<res>:<n or all/tray/flask/session>` | n of a stock lost (`all` the device's own store; `tray`; `flask` the current flask or cycle; `session` the session's yield so far) | - (lost) |
| `stale:<what>` | knowledge made stale: `ledger` (her entry `t = 0`), `lexicon` (the last gh of it), `designs` (progress 0), `hands`, `reel`, `home`, `reading`, `voice`, `face`, `alloc` (the next allocation is the gentlest default) | - (work refreshes it) |
| `lockout:<h>` | a station or a Carillon pattern refused for h gh | time |
| `false_sum` | the Lattice's next sum false: the next mission misfires | the next mission (then `devices.found`) |
| `freeze:census:<h>` | the census not updated for h gh | time (`service` finds it) |
| `shift_cut` | the shift clock cut: staffing by orders only | `restart` at the Somnarium |
| `take:<item>:<n>` / `take:hoard` / `take:tray` | loot: the item(s) into the pack, the stock debited by 3.6 | - |
| `(step)`, `-` | a sequence step before the effect; the device's own state only | - |

`ECO.sabotage(H, hive, dev, key, by)` and `ECO.take_loot(H, hive, dev, key, by)` apply only these; the alarm is the
panel's (`raise_alarm`, F-5); a quiet sabotage writes `dev["sab"][verb]` and is raised when found (`devices.found`,
called by `service`, a failed mission or a frozen census).

---------------------------------------------------------------------------------------------------------------------

## 4. Still open, and who decides

### 4.1 Open (each with its owner and when it must be settled)

| # | what | owner, deadline | default until then |
|---|---|---|---|
| O-1 | Serum coverage outside harvest hives (the model: 50-60 %, target 70 %): the press yield 3 -> 3.5 x titre, or a second press at a booster peak | ECONOMY, by the harness's H10 in wave 3 | yield 3 x titre |
| O-2 | Every other exact rate, target and threshold (ECONOMY's "tune" numbers) | ECONOMY's harness (10.2 targets) per wave; a change that moves a count or a stop re-opens this document | the numbers in ECONOMY R2-R4 |
| O-3 | The Echo Cistern's pose: v1 has her kneeling upright under the bell (`poses.js:212`, docs "kneeling, head raised"); boundary 5 lists standing, seated, reclined, lying, upright-suspended, curled, walking and working at a station, and forbids only "kneeling-presented". Not a conflict between the designs (none changes it), but a pre-existing pose outside the list | the owner of the project decides; CLIENT implements | unchanged; recommended: seated on a low bone stool under the bell (a `poses.js` case, a stand-in seat and the G9 envelope; no server change) |
| O-4 | A Mask's lure bait (a real stolen valuable from the hoard) passing into a town's records | ECONOMY with `town_watch`, before wave 4 (the Masks' craft) | the item leaves the hoard with its identity; the town records nothing |
| O-5 | Tanks drawn static or live (`levels`) | CLIENT, wave 4 (polish) | static fill at 0.7 |
| O-6 | Playtest values: the Orrery bowl's 20 clock s return, hold lengths (<= 3 s), phrase and tap strengths (within the mind's caps), the `service` round's cadence (2 game days), the `levels` cadence (2 s) | CONTROLS (panel values) and ECONOMY (cadences, strengths), after the first playable wave | the values here |
| O-7 | `ROOM_TITLES` wording (the halls' display names in the plan message) | LAYOUT, with the plan message (step 8); word-scanned | the room key, title-cased |
| O-8 | `SPEC` rows (sg, sa, ey, line gaps, gaze) and lines for every new internal mode | ECONOMY, per wave (M1, R-6) | 3.1's example rows are the pattern |
| O-9 | A player's journal entry from the Lattice's "Copy the sum" (browser-only today) | CONTROLS, later | browser-only, lost on reload |

### 4.2 Closed by the designs or by this document (the selection's "decide later" list)

| question (selection 10) | decided by | decision |
|---|---|---|
| heat per deck or per hall; sap and mainspring per deck or hive-wide | ECONOMY 12.3 | heat per deck; sap one hive-wide main; mainspring per Shelf Ward tier |
| whether the player may ride capsules; speak through the Murmur | CONTROLS 0, decision 9 | no and no (a fast-travel exploit and a hold on the player's body; a hive-wide hope lever the crown answers with pain) |
| the missing alarm for a carried or dropped band | ECONOMY 12.3 | the band reads as its wearer where it lies; the decoy works once |
| each doctrine's shed order | ECONOMY 2.5 | `shed` 1-5 per kind; the doctrine's WANTS kinds one band higher |
| pruning `known_places` once the Lattice reads it | ECONOMY 2.2 | older than 20 game days pruned, cap 64 |
| the Mask's seat behind the Mimic Glass | CLIENT 7.3 / ECONOMY 6.2 | a Mask candidate (`seat`), drawn as the Mask's own `sit` on the stool, no `tend` |
| which kinds need new `hold.m` modes | ECONOMY 7.1 | none: every new mode maps onto the 32 documented ones |
| per-size slot counts | selection, LAYOUT | fixed per kind; size changes the number of devices |
| 'Gel of <town>' as a per-item name | this document (N-12) | one key `home_gel`, the instance's `name` and `town` |
| the Maw's scar | this document (F-13) | no mark scars in any hive; v2 bands |
| `conscious_floor` | this document (F-4) | 0 for all 47, validated |
| the Somnarium's rows | this document (K-1) | 2/3/5, labour +1, GROW 0 |
| where the counts live | this document (N-16) | `hive2/table.py` |
| the panel's protocol | this document (P-3) | CONTROLS', verbatim |

---------------------------------------------------------------------------------------------------------------------

## Appendix A. What each design changes now (the edit list)

**LAYOUT** (G1/G2 in flight - the plan schema is untouched):
1. `hive2/table.py`: `BASE["somnarium"] = (2, 3, 5)`, `GROW["somnarium"] = 0`; re-run `matrix.py` (K-1; proved in
   `/tmp/claude-0/s/700943689241/scratchpad/factory/plan/proto_amended/`). LAYOUT 8.2/8.3's Somnarium row reads 2/3/5 (labor +1), cap 2/4/6.
2. `table.py` is the single source of counts; LAYOUT 1.1's "generated from `KindSpec.place`" is void (N-16).
3. The plan message (step 8): `wells` + `bell`, `spire`; `halls[].name` (`ROOM_TITLES`); `stations[].s`; `tanks`; `buds`;
   and `manager.send_bud(hive, alcove_id, gr)` for growth progress (P-1). `/api/hollow/plan`, `/api/hollow/activate`,
   `hollow_admin hive_found` (G-14).
4. `_found` copies `plan["consoles"]` into `hive["consoles"]` with `"x,y,z"` keys (N-4, G-15).
5. `manager.place_blocks(hive, writes, by)` and the `hive["edits"]` queue for growth and regrowth (G-19); `hive["grown"]`
   is the one grown list (N-17).

**ECONOMY** (`kindspec`, the framework wave, the kinds):
1. The schema of 3.1 (no `place`; `deck`/`hall` tuples of ints and LAYOUT room keys; `block` = LAYOUT's row; CLIENT's
   poses; `st` = CLIENT's keys; `session.cap_vol`; `body.posture`; `conscious_floor` validated 0; `amb` redefined;
   `verbs`/`effects` filled by `compile_controls`). R1 halls and poses (N-2, N-5), R2's `st` column replaced by 2.2,
   R6 amended (G-8, N-10), R7 superseded (N-8), effect keys per 3.9, R-7/R-8/F-L per G-13, N-14, F-3.
2. Framework (`devices.py`): `dev["looks"]` + `tile.lk` + `sm["hl"]` (G-1); `tile.g` (`sc`, `ax`, `var`, I-3 fields) and
   the published `fault`/`broken` (N-7, 3.8); `pw` per deck (F-7); `dev["proc"]`/`dev["p"]`/`dev["locks"]`/`dev["sab"]`
   split (F-14); `RECOVERY` -> `recovery_for` (F-3); `temp_band` (F-9).
3. `economy.deck_index` for deck-0 devices (F-7); `ECO.sabotage`/`take_loot` raise nothing; the vault reconcile through
   `raise_alarm` (F-5); `ECO.view` feeds `levels` (P-2).
4. Snapshot: `tend`, `called`, `band`, `mark` while it glows (P-5, F-13); creative filters for the Vigil, the Tally and
   chores (F-6).
5. The ledger's confidence `c` and `alloc.fit` (F-10); the purged-cradle waiver (F-11); the Maw's band and the fading mark
   (F-13); `Devices.say` (G-9); `PHRASE_FX` and the Ganglion's `tap` event (G-11); the Vigil's `st.gd` (G-12);
   `tools/dump_kindspec.py` as the one browser registry (G-13); `med.draw_t` (3.7); the fx of 3.5; growth progress
   `bud` messages through `manager.send_bud`; the `power` admin op (G-14).
6. Growth: `len(hive["grown"])` for the cap, no `eco["growth"]["grown"]` (N-17); block writes through
   `manager.place_blocks` (G-19).

**CONTROLS** (`panel.py`, `panel_math`, `controls.json`, the kind tables):
1. Value sources per 3.4 (`pr.`, `s.` in `dev["proc"]`, `p.` in `dev["p"]`, `tray.`, `ah.end_t`); every `st.` source
   renamed per 2.2 (N-6).
2. Consoles are `hollow_socket` cells (N-4); the Lavage `air` dial capped at 0.89 (F-8); `hb_gdl`, `plt_count` and the
   haem unit (N-15); effect keys in `controls.json` normalised to 3.9 (`take:<item>:<n>`, `nerve_zero:@deck:1`,
   `line_zero:...@dev`).
3. The renderer contract (6.3) names CLIENT's files: `devpanel.js` + `widgets.js` + `panel_math.js`, glyphs in
   `anchors.js` (N-14). `sec_verbs` in `test_hollow_safety.py` takes the 14 kinds' 4.4 tables (N-8).

**CLIENT** (`web/js/hollow/`):
1. The panel renderer implements CONTROLS' protocol and its 30 widget types; no `SCHEMA` adapter, no `hdev_ui` (P-3).
2. Decks 0-3 and `null` for no plan (N-1); wells `bell`/`spire`; buds and tanks; the `levels` reader (belts' speed, tank
   levels, the living hall's power per deck) (P-1, P-2).
3. Seats and model origins from `tile.g.sc`/`g.ax`; anchors and block shapes are LAYOUT's (N-3, N-5b).
4. The glyph script and lock clues are CONTROLS' (`GLYPHS` in `anchors.js`, `st.clue`; no `lockGlyphs`) (P-6); fx
   `hollow_overload`, `hollow_hold_noise` (P-7); `service` tables keyed per 2.4; `st` reads per 2.2 (with `gd`, `clue`,
   `gr` for regrowth, no `dorm`); `DESC`/`OWN`/`MODE_WORDS` only for the 14 (G-13).
