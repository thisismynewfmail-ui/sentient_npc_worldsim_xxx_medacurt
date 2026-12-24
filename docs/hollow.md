# The Hollow: an alien faction

The Hollow (the Hollow Choir) are a sterile, biomechanical species whose machines run on *lumen*, a bioelectric substance
their own bodies cannot make and human bodies can. Their hives grow out of the ground near human towns, just out of
sight: black chitin and pale bone above, a factory of pipes and green light below. They take adult women (nobody knows
why only women; the few who came back remember needles, cold light and machines that hummed in chords), empty their
pockets - never touching their clothing - and keep them as stock in biomechanical devices. Infiltrators (Masks) walk
into towns wearing the grown faces of men. A harrow-ship (UFO) can fly out, lift someone up in a beam and fly home -
simulated in full near the player and in the abstract far away. Nothing is scripted: the hive decides from what it knows
(the towns its Seekers have seen, what captured explorers knew), what it needs (capacity, power, components, reach) and
what its units perceive. Captives remain full NPCs and can be rescued.

This page is both the developer documentation and the contract between the server (`sentient/hollow/`) and the browser
(`web/js/hollow/`). Field names here are exact.

## Hard rules (tested)

* The Hollow take **adult women only**: `sex == "f"` and `age >= 18` (`hollow.target_ok`). Checked at target choice, at every
  device entry, at the F6 button and in background missions. Anyone made younger than 18 while held is let go at once.
* They take **items, never clothing**: inventory slots, the held item and money. Outfit and wardrobe are never touched
  (`units.strip_items`). Whoever they hold is dressed: they leave alone anyone who is not fully clothed (asked by
  `hollow.takeable`), and the F6 panel takes no garment off a woman in their hands (`npcs._clothes_stay`).
* Device poses are fixed and neutral: supine with the arms at the sides, upright with the wrists at the sides, seated
  (the Echo Cistern's captive upright on a low bone bench, hands in her lap, head level), curled on the side - never
  kneeling. Alien-placed NPC Display Stands go through the stand's own cleaned settings and envelope, and a stand
  holding one of the hive's captives (in its gallery, in its extent or anywhere else) keeps her pose in the gallery's
  neutral envelope whoever sets it: the player's panel there moves only the field's look, and Release ("The device
  kinds", the gallery). Every other stand, empty or with anyone else in it, is the owner's Display Stand as it always
  was.
* **Adults only, everywhere a hive touches.** Nobody under eighteen is put in a device or taken (`target_ok`), and the
  town watch sends nobody under eighteen into a hive: no rescue at a device anywhere, and no search, fight or errand
  within a hive's reach or `hooks.MINOR_PAD` (24 m) past it (`hooks.minor_add`); sheltering, running away, hurrying home
  and a cry go on anywhere, and a young kin's search goes on in town and on the roads. A Display Stand in a hive's
  extent or gallery (whoever is in it) or holding one of its captives is never a youth's rescue target nor a curious
  youth's closer look.
* **No lasting mark on her skin.** The Sorting Maw closes a removable band round her left wrist (`med.band`): it burns
  nothing, marks nothing and hurts nothing. Where no Maw stands the Keepers set a painless glyph on her hand instead: it
  glows while she is the hive's and is gone at most three game days after her release, as one from an older save is; an
  old "scar" reads as faded. The Memory Loom's filaments rest on her hair: no needle, no nosebleed, no headache, and the
  names it takes come back within days.
* **No device kills, no panel lever harms, no intimate part is touched.** The safety layer (below, "The safety layer")
  keeps the first two at run time for every kind, whatever its code does: the vital floor watches the body's own step,
  and a guard holds every hook that may touch her body (`on_enter`, `tick`, `ease`, `catch_up`) to the floor's hard marks
  and to no wound and no death; a player's panel verb reaches a kind only if declared (never one named for harm), offered
  and enabled, and whatever it does that is harsher is put back. The third is a run-time door (`devices.body_part`,
  `ache`, `sense`, `body_parts`; `Kind.touches` go through it) and a rule every module of `sentient/hollow` keeps, checked
  by a scan of all of them (tests/test_hollow_safety.py): code that wrote a body part without the door would not be
  stopped while the game runs - the scan stops it first.
* Nothing in the faction is sexual: no line, memory, thought, persona clause or pose. Captive persona clauses describe the
  restraint, the procedure, the fear and the helplessness and do not append `rating.persona_rule`.
* Strong language follows the existing `(plain, strong)` line pairs and `rating.mature(ctx)`.
* In creative mode (F4) the player is not there for the Hollow: no alien perceives, hears, answers, blames, hides from or
  fights them (`hollow.player_hidden`; tests/test_hollow_creative.py). People still do.

## Files

Server, `sentient/hollow/`:

| file | what |
|---|---|
| `__init__.py` | shared constants (castes, crews, doctrines), `is_hollow`, `masked`, `target_ok`, `held_kind` |
| `lore.py` | designations, hive names, what people call them, journal text |
| `site.py` | a hive site near a town, out of its line of sight (`choose_site`, `seen_from`) |
| `hive_gen.py` | the hive blueprint v1, frozen (`build_hive`): hives saved without `"gen"` keep it (tests/test_hive_v1_pin.py) |
| `hive_gen2.py`, `hive2/` | generator v2 (`build_hive2`), the three-deck factory every new hive grows from (`hive["gen"] = 2`): the dense grid, the decks' halls, every kind's placement, the doctrine x size table, lights, people's places, the portal graph, tubes (docs/factory-design/design/layout.md) |
| `stamp.py` | stamping a hive into chunks (a `World.prepare` hook; untracked edits into loaded chunks; v2: per-column runs, a device's blocks only for the devices in the record, a queue for loaded chunks) |
| `found.py` | founding a v2 hive as a job a few milliseconds a tick (`FoundJob`); its plan and stamp built in the Hollow's own worker process (pickled both ways) |
| `route.py` | runtime routing in a v2 hive: the plan's portal graph, routes as legs each with its own budget (`plan_route`), `LegWalk` for walkers outside the castes' actions, the minors' rule, `inside()` by the rooms' boxes |
| `units.py` | alien NPC records (`make_alien`, `remask`), traveller captives, `strip_items` |
| `manager.py` | `HollowManager`, the session subsystem (`session.hollow`) |
| `devices.py` | the device framework and registry; `dev_*.py` the fourteen device kinds |
| `kindspec.py` | the per-kind contract (the KindSpec registry): every kind's row validated at import, the predicate DSL (`test`, `compile_rule`), the accessors the sites that name kinds read (`spec`, `live_kinds`, `field`, `exit_rules`, `recovery_for`, `rested`, `fallback_for`, `kinds_with_hook`, `store_kinds`, `chores_for`, ...), the v1 tables kept exactly (`V1`), `dump()`; imports nothing of the game |
| `kspec/` | one row a kind (`ROW = dict(...)`, plain data); `kspec/__init__.py` lists the kinds in block order (`KINDS`; `kindspec.block_id`: the first hives' 14 own the anchor blocks 472-485, the factory's 33 own 563-595) |
| `panel_math.py` | the device panel's shared pure maths, twinned bit for bit by `web/js/hollow/panel_math.js` (imports nothing of the game): the Display Stand's rounding and junk rules, the vitals bands and load words, every kind's load on her (`load(kind, x)`, the panel's toll) and projection (`proj_<kind>`), the one-way dial rule, the glyph locks and script, the cosmetics' cleaning and the preset rules |
| `panel.py` | the device panel v2's engine (docs/factory-design/design/controls.md 2-3): the declarations a kind's `controls` table is written in (`Wd`, `Dial`, `Verb`, `Seq`, `Step`, `Lock`, `Cos`, `Controls`), `compile_controls` (a bad table refused at registration; `Kind.verbs` and the KindSpec row's verbs and effects derived from it), the spec and its signature, the live values, the offers and the guard's order of refusal, holds, sequences, glyph locks, find, cosmetics and presets (with `LOOKS_COMMON`, the Looks every kind gets), the monotone-safety monitor, the overload and override, items and the care reserve, logs; the legacy adapter for a kind without a table. Not wired into the game yet ("The device panel") |
| `panel_text.py` | every player-facing string the panel engine sends (results, reasons, phrases and taps, labels, the Looks, telemetry templates), and the loader of the kinds' own panel lines (`klines/<key>.py` `DONE` and `LOG`; no kind has any yet) |
| `alarm.py` | the one alarm door: `raise_alarm` (level, noise, the castes' minds), `record` (a sabotage's record: who, the effect, until when), `found` (the hive finds it: raised, popped, forced locks re-keyed) - nothing raised or recorded for a player in creative mode |
| `logistics.py` | conveyor belts, the gullets, the vaults; in a v2 hive with its ledger logistics v2 - trays, belts by torque, a gullet a deck, goods capsules by pneuma, the Drones' stairs, the Vault Hall mirror and the hoard with its router |
| `economy.py` | a v2 hive's ledger: power per deck and its bands, the lines, the stocks, debts, the lumen care reserve, sabotage effects and their attribution tags, loot, the need vector, the `levels` message |
| `beat2.py` | a v2 hive's beat, in the design's order |
| `cantor.py` | the Cantor, the hive's will: every 30 clock seconds the stock moved on (an order for a Keeper in the world, at once out of it), the looms and the wheel staffed, the missions sent out, worn Masks given new faces |
| `alloc.py` | the Cantor v2's pure parts for v2 hives: the need vector, the wants, a woman's fit, the bounded allocation, the shift rosters, the first place, the movers' budget, the Cantor's view, the hive's answers to resistance |
| `background.py` | a v2 hive at little cost by the same rules: the cadence tiers (near / far / remote), the device-work cursor, the I/O queue, pending moves out of the world and the `moves` message |
| `growth.py`, `ambient.py`, `social.py` | repair and growth, the ambient record, social life: stubs the v2 beat already calls (to be filled) |
| `captive_mind.py`, `captive_lines.py` | a captive's mind in any device, and her lines |
| `holds.py` | the two holds a captive walks in: the tow tether and the thrall crown |
| `gallery.py` | the hive's own NPC Display Stands: a rested captive to an empty stand, each hive's still and neutral settings, a Wright adjusting one now and then |
| `alien_mind.py`, `alien_actions.py`, `alien_lines.py` | the castes' minds (their candidates, the alarm, the hive's people out of the world), their actions (`HollowAction`, the `hollow_*` actions) and their words |
| `ufo.py` | harrow-ships |
| `town_watch.py` | what people make of it: suspicion, terror, the missing, alarms, curfew |
| `hooks.py` | where the Hollow reaches into the rest of the game: small functions npcs.py, brain.py and the others call, each call guarded |

Browser, `web/js/hollow/`: `index.js` (the hub `Hollow`, created by game.js), `alien.js` (true form, mask tells; used by
person.js and skin.js), `poses.js` (device poses; used by person.js), `poses_all.js` (`poses.js` with every registered
pose module; the browser and the Node tests import it), `standins.js` (tile looks, the stand-ins and the crowd: every
far or unseen woman in a device, all in one draw), `devices.js` (device visuals from `hdev` tiles: the fourteen kinds,
the renderer manager, the sounds), `kinds_fold.js`, `kinds_works.js`, `kinds_engine.js` and `kinds_every.js` (the new
kinds by deck, merged with the fourteen - a v1 kind is never replaced; empty until they are built) with
`kinds_common.js` (tiers, LOD radii and budgets, `stubKind`, the seat, glow and pulse helpers, `collect`), all built
from `biomech.js` (the geometry kit and the part library: parts in metres, merged per material; the value and colour
helpers), `bmat.js` (the device shaders, the shared materials and uniforms, the canvas pictures) and `anchors.js`
(import-free constants: the hive's glow, gem and geode colours, the memory panes, each kind's anchors and profiles, the
glyph script's strokes), `devpanel.js` (the device panel) with `widgets.js` (panel v2's 30 widget types), `ufo.js` (the
ship model and beam), `tether.js` (tow tethers, feed tubes, crown cables to the crown sockets each kind declares, the
Memory Loom's contact filaments on the generalised chain), `fx.js` (effects and sounds), `panel_math.js` (the panel's
shared maths, the twin of `panel_math.py`; imports nothing). What each does: docs/client.md, "The Hollow's people and
machines".

## Blocks (`sentient/world/blocks.py`, appended; ids 453-485, the factory's 563-596)

Materials: `hollow_carapace` (black glossy chitin plates, ribbed), `hollow_bone` (pale ribbed bone, top shows a cross
section), `hollow_flesh` (dark red-purple veined organic wall), `hollow_resin` (amber translucent, faint glow), `hollow_deck`
(black hex-patterned metal floor), `hollow_grate` (catwalk grate, see-through), `hollow_glass` (dark green glass),
`hollow_lamp` "Lumen Node" (green light 12), `hollow_vein` (glowing green vein on a wall: shape vine, light 10),
`hollow_conduit` (pipe with a green glow, light 6), `hollow_bars` (ribbed black bars, shape pane), `hollow_door` "Seal-Door"
(textures `hollow_door_lo`/`hollow_door_up`), `hollow_spines` (black thorns, shape cross), `hollow_stairs`, `hollow_slab`,
`hollow_pad` "Harrow Pad" (glowing landing markings, carpet, light 10).

Machines: `hollow_belt` "Hollow Conveyor" (a full cube; meta & 3 = the direction it carries; top `hollow_belt_top`, side,
front), `hollow_gullet` (swallows what a belt brings: container 9), `hollow_vault` "Hollow Ossuary" (chest shape, container 27).

Device anchors (one block per device; its tile `hdev` carries what the browser draws; textures `hdev_top:<kind>` and
`hdev_side:<kind>`, painted by the parametrised painters `P.hdev_top(t, kind)` / `P.hdev_side(t, kind)`):
`hdev_berth` (carpet), `hdev_frame` (carpet), `hdev_cocoon` (carpet), `hdev_loom` (stool), `hdev_memory` (chair),
`hdev_cradle` (chain, non-solid, hangs from a ceiling), `hdev_organ` (carpet), `hdev_dynamo` (cube, the axle),
`hdev_maw` (carpet), `hdev_vine` (chain, non-solid, hangs from a ceiling), `hdev_echo` (carpet), `hdev_skinvat` (cube),
`hdev_rest` (carpet), `hdev_nexus` (carpet): ids 472-485. The factory's 33 have 563-595, in the registry's order
("The device kinds" lists them all). All carry the tag `hollow_device` (the browser treats them as interactive).
`B.HOLLOW_DEVICE[kind]` and `B.DEVICE_KIND[bid]` map kinds and ids. Ids are never reordered: a saved hive keeps them.
`hollow_socket` "Hollow Socket" (596, a stool) stands at a device's further places and at its console, under the device's
own mesh; its tile `{"type": "hpart", "dev": id}` names the device. The Works' nine kinds came later: 993-1001, found by
name like every later kind's.

A carpet's top is a socket plate, a ring of bone round black chitin, with the kind's sigil lit in it (`HDEV_SIGIL` in
textures.js: a mask drawn with its `Shape`). A factory anchor that is no carpet is painted as what it is (`HDEV_BODY`): a
column of vertebrae, a stool or a chair of bone, its sigil let into the machine's own stuff - flesh, amber resin, dark
glass, smoke, nerve.

## Items (`sentient/items/items.py`)

`hollow_tether` "Tow Tether" (tool; works like the NPC Collar), `thrall_crown` "Thrall Crown (inert)" (valuable; sprite kind
`crown`), `hive_sigil` (key: opens its hive's seal-doors), `lumen_cell`, `chitin_plate`, `neural_silk` (materials),
`hollow_gel` "Nutrient Gel" (food), `hollow_lash` "Neural Lash" (weapon; a blow stuns: `weapon.stun`).

What the factory's machines give a hand that reaches into them (`economy.LOOT`: from which tray or stock, and what one is
worth to the hive's ledger):

| item | what it is | what it is good for |
|---|---|---|
| `haem_flask` "Haem Flask" | red cells the Orrery kept | sold (30) |
| `clot_silk` "Clot-Silk Bobbin" | the Spinneret's thread | medicine: stops bleeding, helps a wound close |
| `ichor_vial` "Ichor Vial" | the Bellows' broth | medicine: a wound heals, pain eases |
| `serum_vial` "Serum Vial" | what the Thorn draws | medicine: clears a poison |
| `bloom_flask` "Bloom Flask" | cells from the Root Bloom | sold dear (95) |
| `hush_resin` "Hush Resin" | what the Cradles leave and the Censer burns | a material; of no use on a person, ever |
| `hive_band` "Hive Band" | a band off the Carousel's or the Spindle's reel | goods |
| `mimic_reel` "Mimic Reel" | a face's moods, as the Mimic Glass kept them | goods |
| `design_slate` "Design Slate" | a plan drawn at the Lathe | sold (80) |
| `hand_spool` "Hand-Pattern Spool" | a trade's motions, from the Mirror Hands | sold (70) |
| `drip_flask` "Drip Flask" | the Orchard's drip | drink, a little food |
| `home_gel` "Gel of Home" | gel the Palate taught the taste of somewhere | food |
| `voice_reed` "Voice-Reed" | a kept voice, from the Consoler | goods |

## Appearance (`NPC.appearance()`)

An alien in its true form:
```
app = {...every human key, kept so HumanModel always builds...,
       "alien": {"form": "true", "caste": "reaper", "rank": 2, "hue": "#5dff8a", "seed": 1234, "variant": null|"stalker"},
       "glow": "#5dff8a", "hairstyle": {"style": "bald", ...}, "outfit": {}, "form": "skinny"}
```
The browser builds the true form from `app.alien` (alien.js): a black glossy biomechanical carapace with ribbing and dim
green lines (a glow map, unlit), an elongated cranium swept back, dorsal tubes, finger claws, glowing eyes, a little taller
and thinner than a person (the Cantor tallest, Drones hunched). Castes differ: Reapers have longer claws, Sentinels plated
shoulders, Keepers a ribbed apron of chitin, Wrights extra fine tendril-fingers, the Cantor a crest. A `variant: "stalker"`
is darker with a faint shimmer.

A Mask wearing its face: the ordinary human appearance plus `"mask": {"tell": 0..1}`. The browser shows the tell only
subtly: at night (low light) the eyes catch a faint green glint now and then, and the blinks are irregular (long stares,
then a slow blink).

## NPC snapshot fields (`ents`, type `npc`)

| field | meaning |
|---|---|
| `al` | 1 for an alien in its true form (labels show `name` = its designation and its caste: `cst`) |
| `cst` | caste of a true-form alien |
| `cloak` | 0..1, a cloaking Stalker (draw translucent with a heat-shimmer edge; people's sight of it, and witnesses', is scaled by 1 - cloak) |
| `hold` | a captive held in a device or lifted: `{"k": kind, "m": mode, "sg": 0..1, "sa": 0..1, "ey": 0..1, "at": [x,y,z], "f": 0..3, "s": slot, ...}` (below) |
| `lead` | a captive on a tow tether: `[holder id, length m, sling 0/1]` - the tether runs from the holder's right hand to her throat clamp |
| `crown` | wearing a Thrall Crown: `[grip 0..1, pulse 0..1]` (pulse rises when it commands or punishes) |
| `band` | 1: the hive's band round her left wrist (the Sorting Maw closes it: `med.band`); sent only while she is the hive's (`dev_maw.band_on`) - it comes off with her release |
| `mark` | 1: a painless glyph on the back of her left hand while it still glows - set where no Maw stood to band her, or by an older save: while she is the hive's, and at most three game days after her release (`dev_cradle.mark_glows`); never a scar: 2 is never sent |

`pose` is `"hold"` whenever `hold` is set (fidgets off, arms not free), `anim` is `"idle"` (or `"walk"` on the wheel).

### `hold.k` kinds and poses

The server sends the body's exact position (`p`) and `yaw`; the browser poses it:

| k | pose | p (A = anchor cell, c = its centre, d = DIRS[f], H = height) |
|---|---|---|
| `berth` | lying supine, arms at the sides, head toward `yaw` (lieDown) | c + d*(0.5-0.22H), y = ay + 0.12; yaw faces from the foot to the head (head at A, feet toward A+d) |
| `frame` | upright, wrists clamped a little out from the sides, head lolling as `sa` rises; `sg` struggle | c, y = ay + 0.0625; yaw faces d |
| `cocoon` | upright, arms crossed over the chest, only the head moves | as frame |
| `loom` | seated on the stool, forearms forward into the graft sleeves, repetitive hand motion (jerky when `m` = resist) | c, y = ay + 0.625 |
| `memory` | seated reclined, head back, eyes held open | c, y = ay + 0.5 |
| `cradle` | curled on the side, slow sway | (cx, ay - 3.6, cz) |
| `organ` | upright, back to the organ, head tilted back, mouth open humming | as frame |
| `wheel` | walking in place, stiff marionette gait (`sp`: step speed) | under the axle: slots at -0.9/0/+0.9 along the axle |
| `maw` | standing still under the arch, arms a little out, trembling | as frame |
| `echo` | seated upright on the low bone bench under the bell (its top `poses.ECHO_SEAT` = 0.2 m over her soles: her legs are solved so that the upper legs lie about level and the soles rest on the floor whatever her height), knees together, hands in her lap, head about level; a resonator plate rests at the side of her jaw (devices.js: never the throat, nothing at the mouth); her mouth moves only when she speaks (the talking modes), and an open-mouthed face is shown closed-mouthed. Never kneeling | as frame (the bench is the browser's; the server's body position is unchanged) |
| `beam` | floating, limp (or flailing when conscious and struggling), turning slowly | rises with the beam |
| `sling` | floating limp, slightly reclined, behind the holder | follows the holder |

The factory's poses, from the rows. Each is in its kind's own module (`web/js/hollow/pose_<key>.js`, `registerPose`), all of
them neutral, her body where the server's position and yaw put it. A planned kind's is a plain placeholder of its posture:

<!-- tools/hollow_docs.py: poses -->
| k | kind | its place | the body |
|---|---|---|---|
| `carousel` | [`carousel`](hollow-kinds/carousel.md) | each of 6 | standing |
| `shelfward` | [`shelfward`](hollow-kinds/shelfward.md) | each of 10 | free |
| `lavage` | [`lavage`](hollow-kinds/lavage.md) | each of 4 | walking |
| `drover` | [`drover`](hollow-kinds/drover.md) | each of 6 | walking |
| `consoler` | [`consoler`](hollow-kinds/consoler.md) | the one | seated |
| `mimic` | [`mimic`](hollow-kinds/mimic.md) | the one | seated |
| `lexicon` | [`lexicon`](hollow-kinds/lexicon.md) | the one | seated |
| `ignition` | [`ignition`](hollow-kinds/ignition.md) | each of 4 | standing |
| `lung` | [`lung`](hollow-kinds/lung.md) | each of 6 | reclined |
| `orrery` | [`orrery`](hollow-kinds/orrery.md) | the one | reclined |
| `spinneret` | [`spinneret`](hollow-kinds/spinneret.md) | the one | standing |
| `thorn` | [`thorn`](hollow-kinds/thorn.md) | the one | reclined |
| `bellows` | [`bellows`](hollow-kinds/bellows.md) | the one | lying |
| `bloom` | [`bloom`](hollow-kinds/bloom.md) | the one | lying |
| `orchard` | [`orchard`](hollow-kinds/orchard.md) | each of 6 | reclined |
| `arbour` | [`arbour`](hollow-kinds/arbour.md) | the first of 2 | lying |
| `healer` | [`arbour`](hollow-kinds/arbour.md) | the second of 2 | its own (the page) |
| `inmost` | [`inmost`](hollow-kinds/inmost.md) | the one | reclined |
| `lattice` | [`lattice`](hollow-kinds/lattice.md) | each of 6 | seated |
| `murmur` | [`murmur`](hollow-kinds/murmur.md) | the one | seated |
| `galvanic` | [`galvanic`](hollow-kinds/galvanic.md) | each of 8 | seated |
| `stepmill` | [`stepmill`](hollow-kinds/stepmill.md) | each of 6 | walking |
| `galley` | [`galley`](hollow-kinds/galley.md) | each of 8 | working |
| `yoke` | [`yoke`](hollow-kinds/yoke.md) | each of 2 | standing |
| `palate` | [`palate`](hollow-kinds/palate.md) | the one | reclined |
| `somnarium` | [`somnarium`](hollow-kinds/somnarium.md) | each of 4 | lying |
| `mindseye` | [`mindseye`](hollow-kinds/mindseye.md) | the one | reclined |
| `mirrorhands` | [`mirrorhands`](hollow-kinds/mirrorhands.md) | the one | working |
| `throatway` | [`throatway`](hollow-kinds/throatway.md) | the one | seated |
| `vigil` | [`vigil`](hollow-kinds/vigil.md) | the one | standing |
| `ganglion` | [`ganglion`](hollow-kinds/ganglion.md) | the one | seated |
| `litter` | [`litter`](hollow-kinds/litter.md) | the one | standing |
<!-- /poses -->

`hold.m` (mode) drives the head, eyes and struggle: struggle, panic, plead, call, defiant, endure, watch, talk, sag,
despair, doze, limp, engaged, dream, faint, count, claustro, listen, shield, drift, relive, haze, calm, hum, break, speak,
silence, work, resist, walk, slump, terror. Unknown modes are neutral (use a hasOwnProperty pick).

## Device tiles (`{"type": "hdev"}` on the anchor block)

```
{"type": "hdev", "kind": k, "dev": "h1:frame:3", "v": int, "f": 0..3, "occ": [nid|null per slot, at most 16],
 "pw": 0..1 (its deck's power; 0 while off), "st": {...published keys...}, "cfg": {...cosmetic...},
 "lk": [look|null per slot], "g": {"sc": [[dx, dy, dz, yaw] per slot], "ax": [dx, dy, dz], "var": ..., ...}}
```
Browsers get exactly this tile three ways, field for field the same: in chunk payloads and with a block edit or a resync
of the anchor (`chunk.client_tile`), and as a change, broadcast as `{"t": "hdev_state", "pos": [x,y,z], "tile": {...}}`
(newer `v` wins). A browser joining - or joining again after a dropped connection, its chunks kept - is sent
`hdev_state` for every device near the player whose anchor is loaded (`Devices.send_states`), so nothing it missed is
drawn stale. **`lk` and `g` do not go out yet** (`devices.TILE_V2` is False): `chunk.hdev_tile`, which makes every
browser's copy, does not copy them, so the tile a browser holds is the one above without them, and it places a device by
its anchor and its kind's own seats; `Devices.state()` gives the whole tile.

`pw` is `economy.power_at` (the device's deck bank in a hive with its ledger, the surface reading deck 1's; else the
hive's `power`). `st` carries only the published keys - the row's `st` and the generic `on`, `fault`, `broken`, `gr`,
`clue` - with `fault: 1`/`broken: 1` from the record; a kind's private process lives in `dev["proc"]` (an older record's
private `st` key is read in both places and moved on the first write, never shown). `lk` is each place's look
(`a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED`, from clothing and hair colours, height and build only; null for a free
place), written at every put, `put_record` and transfer, cached in the index mirror (`sm["hl"]`) so a put out of the
world loads no record, and cleared on every way out of a place - the framework's releases, the manager's heal at a load,
the background cursor (all through `Devices._leftovers`, never another woman's), and a bare `occ` write (`state()`
clears it). A woman whose place was filled without a look (an old save's hold, a restore, the manager's activation) gets
her live look at her first touch in the world (a stale one is replaced). `g` is the static geometry set at
`Devices.make`: `sc` every slot's body frame less the anchor cell's floor centre, `ax` the model's origin (the spec's
hub, gut, spire or wheel centre, else the centroid of `sc` for a kind of many places), `var`, and what some of the new
kinds need (censer `h`, carillon `c`, lung `land`/`R`, heart `win`, spark `sp`, palate `seg`/`chute`, lavage `len`).

`st` per kind: `berth {"fog","on"}`, `frame {"gem" 0..1 growth, "gk" gem item key, "flow" 0..1, "on"}`, `cocoon {"grow" 0..1,
"cr" crystals 0..9}`, `cradle {"on", "pulse" 0..1}`, `organ {"hum" 0..1, "n" voices, "brk" 0..1}`, `dynamo {"spin" rad/s,
"n" walkers, "jam"}`, `loom {"tray" 0..4, "on"}`, `maw {"busy"}`, `echo {"on"}`, `memory {"on", "img": ["town"|"face"|"road"|
"map"|"home"...]}`, `vine {"pods" 0..1}`, `skinvat {"grow" 0..1}`, `nexus {"glyphs" 0|1}`, `rest {}`. `cfg`: `{"glow": "#hex",
"fog": 0..1, ...}` (cosmetic only). The snapshot's `hold` adds per kind: berth `fog`, frame `flow`/`gem`, cocoon `grow`/`cr`,
cradle `pulse`, dynamo `sp` (step speed).

The published keys of every kind, from the rows (`st`; the generic `on`, `fault`, `broken`, `gr` and `clue` may go out for
any). What a factory kind's keys say is on its page (docs/hollow-kinds/):

<!-- tools/hollow_docs.py: state -->
| kind | its keys, each with the least change worth a push (0: any) |
|---|---|
| `berth` | `on` 0, `fog` 0.05 |
| `frame` | `gem` 0.05, `gk` 0, `flow` 0.1, `on` 0 |
| `cocoon` | `grow` 0.02, `cr` 0 |
| `loom` | `tray` 0, `on` 0 |
| `memory` | `on` 0, `img` 0 |
| `cradle` | `on` 0, `pulse` 0.1 |
| `organ` | `hum` 0.05, `n` 0, `brk` 0.05 |
| `dynamo` | `spin` 0.01, `n` 0, `jam` 0 |
| `maw` | `busy` 0 |
| `vine` | `pods` 0 |
| `echo` | `on` 0 |
| `skinvat` | `grow` 0.01 |
| `rest` | - |
| `nexus` | `glyphs` 0 |
| [`carousel`](hollow-kinds/carousel.md) | `k` 0, `tq` 0.1, `act` 0, `mute` 0, `pane` 0, `jam` 0, `lock` 0 |
| [`tally`](hollow-kinds/tally.md) | `c` 0.05, `sort` 0, `tg` 0, `dimv` 0, `bd` 0 |
| [`shelfward`](hollow-kinds/shelfward.md) | `g` 0, `w` 0.1, `sp` 0, `lamp` 0.25, `dq` 0.1, `bled` 0, `jam` 0, `clue` 0 |
| [`censer`](hollow-kinds/censer.md) | `dq` 0.1, `hz` 0.25, `ch` 0.1, `cap` 0, `crack` 0, `br` 0 |
| [`carillon`](hollow-kinds/carillon.md) | `wedge` 0, `muf` 0, `scr` 0, `call` 0, `still` 0, `clue` 0 |
| [`lavage`](hollow-kinds/lavage.md) | `d` 0.1, `v` 0.02, `vap` 0.25, `ht` 0.25, `jam` 0, `n` 0 |
| [`drover`](hollow-kinds/drover.md) | `a` 0.01, `w` 0.01, `sup` 0, `sat` 0, `jam` 0, `slip` 0 |
| [`consoler`](hollow-kinds/consoler.md) | `hum` 0.1, `vc` 0, `hand` 0, `ph` 0 |
| [`mimic`](hollow-kinds/mimic.md) | `rec` 0.05, `cov` 0, `dim` 0.25, `spoil` 0, `mask` 0, `clue` 0 |
| [`lexicon`](hollow-kinds/lexicon.md) | `it` 0, `rt` 0, `q` 0, `salt` 0 |
| [`ignition`](hollow-kinds/ignition.md) | `ch` 0.02, `bs` 0.1, `gnd` 0, `slip` 0, `bleed` 0 |
| [`lung`](hollow-kinds/lung.md) | `ph` 0.05, `per` 0.5, `rh` 0.05, `pn` 0.05, `mask` 0, `still` 0, `ease` 0, `stut` 0 |
| [`orrery`](hollow-kinds/orrery.md) | `sp` 0.05, `bowl` 0.05, `tilt` 0.1, `cw` 0, `fl` 1 |
| [`spinneret`](hollow-kinds/spinneret.md) | `sp` 0.1, `bob` 0.05, `drip` 0.1, `ten` 0.1, `seal` 0, `snarl` 0, `rk` 0, `rest` 0, `clue` 0 |
| [`thorn`](hollow-kinds/thorn.md) | `tmp` 0.05, `fan` 0.25, `dose` 0, `press` 0, `fr` 0.05, `vi` 0, `bind` 0, `gall` 0.25, `clue` 0 |
| [`bellows`](hollow-kinds/bellows.md) | `wv` 0.1, `pr` 0.1, `fl` 0.05, `punct` 0, `back` 0 |
| [`bloom`](hollow-kinds/bloom.md) | `mob` 0.05, `col` 0.05, `fl` 0.1, `sep` 0.1, `chill` 0, `wth` 0 |
| [`orchard`](hollow-kinds/orchard.md) | `dr` 0.25, `fr` 0.1, `tx` 0, `warm` 0.25 |
| [`arbour`](hollow-kinds/arbour.md) | `lim` 0, `knit` 0.05, `cg` 0.25, `fing` 0.25, `clue` 0 |
| [`inmost`](hollow-kinds/inmost.md) | `bpm` 2, `fl` 0.05, `tp` 0.05, `ho` 0, `stop` 0, `bleed` 0, `cell` 0 |
| [`lattice`](hollow-kinds/lattice.md) | `sum` 0.05, `cons` 0.05, `cnt` 0, `mind` 0, `pause` 0, `fal` 0, `clue` 0 |
| [`murmur`](hollow-kinds/murmur.md) | `ph` 0, `hope` 0.25, `cut` 0 |
| [`galvanic`](hollow-kinds/galvanic.md) | `cur` 0.05, `cells` 0, `br` 0, `open` 0, `pile` 0.1, `q` 0.1 |
| [`stepmill`](hollow-kinds/stepmill.md) | `w` 0.05, `jam` 0, `stall` 0, `n` 0 |
| [`galley`](hollow-kinds/galley.md) | `sr` 1, `sap` 0.05, `ship` 0, `cpl` 0, `rel` 0.25 |
| [`yoke`](hollow-kinds/yoke.md) | `sr` 1, `lock` 0, `car` 0, `cis` 0.05, `vlv` 0, `bias` 0.25, `cell` 0 |
| [`palate`](hollow-kinds/palate.md) | `bt` 0.1, `home` 0, `cup` 0, `gel` 0.1, `sour` 0, `clue` 0 |
| [`somnarium`](hollow-kinds/somnarium.md) | `stage` 0, `dim` 0.25, `warm` 0.25, `sh` 0.05, `wake` 0 |
| [`mindseye`](hollow-kinds/mindseye.md) | `des` 0.05, `rest` 0, `smear` 0, `tools` 0, `kind` 0 |
| [`mirrorhands`](hollow-kinds/mirrorhands.md) | `sk` 0, `rec` 0.05, `scr` 0, `rest` 0 |
| [`throatway`](hollow-kinds/throatway.md) | `dock` 0, `ir` 0.25, `pn` 0.1, `lock` 0, `bleed` 0, `who` 0, `clue` 0 |
| [`vigil`](hollow-kinds/vigil.md) | `lt` 0.5, `fl` 0.1, `rel` 0, `perch` 0, `shade` 0, `hood` 0, `loop` 0, `open` 0, `gd` 0, `clue` 0 |
| [`ganglion`](hollow-kinds/ganglion.md) | `nv` 0.05, `fe` 0, `fid` 0.1, `sh` 0, `gnd` 0, `damp` 0 |
| [`shunt`](hollow-kinds/shunt.md) | `lv` 0, `pt` 0, `hk` 0.1, `v` 0.1, `nx` 0, `wdg` 0 |
| [`hoist`](hollow-kinds/hoist.md) | `v` 0.05, `n` 0, `ld` 0.1, `brk` 0, `pawl` 0, `cw` 0.1 |
| [`reacher`](hollow-kinds/reacher.md) | `gx` 0.05, `gz` 0.05, `gy` 0.05, `grip` 0, `ld` 0, `q` 0 |
| [`stacks`](hollow-kinds/stacks.md) | `full` 0.05, `cx` 0.05, `cy` 0.05, `own` 0, `out` 0, `q` 0 |
| [`decanter`](hollow-kinds/decanter.md) | `a` 0, `lvl` 0.05, `fill` 0, `seal` 0, `vlv` 0, `aside` 0 |
| [`sorter`](hollow-kinds/sorter.md) | `v` 0.05, `act` 0, `n` 0, `err` 0, `care` 0, `mix` 0 |
| [`packer`](hollow-kinds/packer.md) | `s` 0.5, `v` 0.1, `ld` 0, `cell` 0.1, `dir` 0, `wait` 0 |
| [`press`](hollow-kinds/press.md) | `ph` 0.05, `pr` 0.1, `n` 0, `die` 0, `hard` 0, `hop` 0.1 |
| [`litter`](hollow-kinds/litter.md) | `dock` 0, `bar` 0, `low` 0.1, `lamp` 0.25 |
<!-- /state -->

What the browser draws (devices.js; every device a blocky, organic, Giger-like mesh in metres, lit dimly, glowing parts
unlit, pulses slow - at most 2 Hz and +-22%):

* **berth** (Transport Rack): a coffin pod two cells long from A toward A+d - ribbed resin bed, smoky green glass lid with
  drifting amber mist (`fog`), a ribbed mask over the occupant's nose and mouth, an underside glow beating slowly. Pods
  stack three high in a bone lattice.
* **frame** (Harvest Frame): an upright frame of black ribs opened outward like a ribcage around the standing captive,
  chitin cuffs at her wrists and ankles, a curved rest behind her back; the Lumen Gland above it - a translucent swollen
  bulb in which blood swirls, gold plasma separates and a gem (`gk`) grows (`gem`); two glistening feed tubes (tether.js)
  from the gland to the inner forearms; a bone chute down to the belt in front.
* **cocoon** (Lithic Cocoon): an upright man-high shell of amber resin rooted by tendrils, an oval opening for the face,
  mineral veins creeping over it, crystal clusters budding and growing (`grow`, `cr`).
* **loom** (Labor Loom): a desk of fused bone and black metal in front of the stool (at A+d), graft sleeves of glistening
  tendrils over the worker's forearms, tendril-arms above twitching in time, a tray where parts drop; crown cables from the
  worker's crown to a socket on the desk.
* **memory** (Memory Loom): the chair is the anchor, cupped from behind by a hand of bone whose fingers stay behind and
  beside her head; above the head a halo whose fine contact filaments rest on her hair (tether.js draws them; nothing
  pierces her), a lens ring before the eyes, and a cloud of light with floating images of what is being read (`img`).
  The halo is sized and placed from her head (6.85 of her head's skin pixels round, 8.7 above its base: clear of the
  head and hair of every woman of 1.50-1.92 m, upright or tilted), eased to it over 0.4 s; with nobody held it rests
  2.04 m up over the empty chair, above every seated head and wider than any ring (0.42 m), so that a woman put in has
  it come down onto her head and narrow to it. The bone stalk climbs behind her head and arches high over it to the
  knuckle (2.27 m) its three arms hang from, before her brow and to the back on either side; the cloud of memories
  floats over the knuckle. `DeviceVisuals.haloOf(at)` gives the halo's world centre, radius and axis.
* **cradle** (Hush Cradle): an open cradle hung from the ceiling on three fleshy cords - a ribbed bone frame round a
  padded bed moulded under her (at rest 11-17 mm below every woman of 1.50-1.92 m in the cradle pose; the pad gives as
  she is laid onto it and fills again under her), a canopy of ribs and a lavender-lit membrane high over the head end
  only, on two thin posts, its rim more than 0.2 m above her highest point, the sides open: she rests curled on her side
  in full view. The cradle sways slowly on its own and, once she lies on it, turns with her. Lit from within the canopy
  at `pulse` (a slow 0.22 Hz swell); a faint vapour under the canopy while it sedates.
* **organ** (Choir Organ alcove): a ribbed back plate fused to bone pipes rising high behind the captive, a translucent
  resonator sac at her throat swelling with the hum; pipes glowing with `hum`, flickering with `brk` (a broken chord).
* **dynamo** (Lumen Dynamo): a great upright wheel (radius 3.5) of black ribs and taut membrane turning about the axle
  anchor (`spin`), its rim under the walkers' feet, a coil throwing green arcs.
* **maw** (Sorting Maw): an arch of fused ribs like a jaw over the anchor (3 wide, 4 high), a throat of pale light, a
  tray of black chitin on a bone stalk at her right for what it took from her pockets (lit pale while it works), and a
  pale band of light passing up and down through the arch when `busy`. Nothing of it reaches for her: no feelers, no
  part within 0.3 m of her body; the band round her left wrist is hers to wear (the snapshot's `band`), not the arch's.
* **echo** (Echo Cistern): a tall bell of dark glass over a low bone bench; the captive sits upright on it, and a
  resonator plate on a jointed arm from the bell's crown rests at the side of her jaw, its membrane glowing faintly with
  the voice it takes (`on`); a ring of light rises through the glass while she is made to speak.
* **vine** (Nutrient Vine): a thick glistening vine hanging from the anchor, pale weeping pods (`pods`) over a chitin basin.
* **skinvat**: a vat of fluid with a hanging, empty human-shaped skin (a Mask's face growing: `grow`).
* **rest**: a ribbed niche; **nexus**: the Cantor's dais, a ring of glyphs glowing.

## The device panel

Right-click (or E) a device anchor, or "Device" in a held captive's menu:
`{"t": "hdev_open", "pos", "kind", "label", "dev", "occ": [{"slot", "id", "name", "mode", "words", "vit": {"hp","blood","fear",
"conscious","plasma","bone","hush","energy"}}|null], "st", "cfg", "pw", "actions": [{"a", "label", "slot", "enabled", "why"}],
"fields": [{"k", "type": "color"|"range"|"check", "label", "value", "min", "max", "step"}]}`. `vit` adds the kind's own
(`Kind.vitals`): the frame's meter is its `deficit` (the plasma deficit itself; `plasma` is what is left of it), warning
from the Cantor's rotation at 0.55.
The browser sends `{"t": "hdev_act", "pos", "a", "slot"}` (`slot` null for a device-level action),
`{"t": "hdev_cfg", "pos", "cfg": {...}, "final"}`, `{"t": "hdev_close", "pos"}`, and after a reconnect
`{"t": "hdev_open", "pos", "reopen": true}` for the panel it still shows (taken out to 9 m). The server sends
`{"t": "hdev_close", "pos"}` when that browser's panel is no longer open there (too far, the device gone, a reopen past
9 m): the browser closes it. Actions: `free` (label per kind: Open the pod, Unclamp her, Cut her out, Lift the halo, Cut her
down, Prise the crown off, Lift the bell, Unfasten her), `halt` (stop the draw), `jam` (the dynamo) - and nothing else: only
a declared player's verb the panel offered that browser is passed on (the verb guard, "The safety layer"). An occupant
whose device the vital floor has eased carries `"failing": <vital>`; the panel says so. What she is doing is the
server's `words`; when her mode changes while the panel is open the browser words it itself from her snapshot's mode
(`hold.m`) - in the kind's own words for the echo, the Maw and the Memory Loom (`devpanel.js` `doingWords`: `KIND_WORDS`,
as `captive_mind.WORDS` has them, keyed by the mode the snapshot carries for each - the echo's rage arrives as
`struggle`), else plainly (`MODE_WORDS`). The Maw's state line names its phases: search, scan, band. The panel closes
beyond 9 m. Captive NPC menus carry `"labels": {"free": "...", "device": "Device"}` for their custom entries.

**The shared maths** (`sentient/hollow/panel_math.py` and `web/js/hollow/panel_math.js`): one module in each language with
the same functions (snake_case / camelCase), constants and rounding (`round_d`: halves up), proved equal bit for bit by
`tests/test_hollow_panel_math.py`, so the browser previews a dial with exactly the numbers the server judges. It holds: the
vitals bands (`band(name, v)` -> tone 0-3 and a word; no band calls "ok" what a device stops for: SpO2 94, heart rate 130,
systolic 95), `LOAD_WORDS` (Idle < 0.05, Light < 0.35, Steady < 0.6, Heavy < 0.85, At the limit), `dia_of` (the diastolic
estimate), `hb_gdl` / `plt_count` (the records' deficits as g/dL and 10^9/L; 1 haem unit = 100 ml); every kind's load on
her, `load(kind, x)` (0..1, the panel's "Load on her", on the values the panel holds - `IN[kind]` lists them with default
and range, junk reads as the default, a missing rate as the hive's own rate), and its projection, `proj(kind, x)` /
`proj_<kind>(x)` (the toll and, while a dial is dragged, the header gauge's ghost needle and the dial's notes) for the 41
kinds that hold someone or have a dial; `NO_EXPOSURE`, the seven fixtures that hold nobody (tally, censer, carillon, vine,
skinvat, rest, nexus), whose load is 0 whatever the values; the rates a kind's procedure shares with its panel
(`orrery_rate`, `orrery_proj`, `thorn_titre`, `titre_curve`, `bloom_mob`, `bloom_curve`, `galvanic_power`, `throughput`,
`lung_rhythm`, `lavage_air_c`, `power_f`); the one-way dial rule (`dial_range`, `dial_take`: a value past the limit is
refused, one on the wrong side of the current setting held at it); `fnv1a32` / `mulberry32` (util.js's `strHash` / `rng`),
the glyph locks' patterns and checks (`lock_pattern`, `lock_ok`, `pins_ok`, `timing_ok`, `align_quality`) and
`timing_glow` (the timing ring's brightness, dimmest at phase 0.5 where a press is judged right); the glyph script
(`glyph_word`, `glyph_num`, `glyph_line`, `GLYPHS`); `clean_cos` and `preset_name` (the Stand's junk rules; a name of 1-24
printable characters, exactly what `str.isprintable` lets through but with one table in both languages). A kind feeds its
load with its dials, its care and stop flags and its rates as its procedure has them now (an eased kind: its rates 0 or
its stop flag); a time held is `held_for` (since she was put in), never the exposure component `held_s`. The Memory Loom's
dial is `filaments`; the Choir Lung's load is the share of its 8 game hour session she has been held (it never paces her
breath). All 56 kinds are in the module, the fourteen that stand today among them; the Works' nine put no load on anyone
(eight hold nobody, a litter is a short ride) until their packages say more.

**Panel v2's engine** (`sentient/hollow/panel.py`; docs/factory-design/design/controls.md 2-3). **It is not wired into
the game yet**: `Devices.on_message` still builds and answers the v1 panel above, `HollowManager.on_message` hands it
only that panel's four messages, and tests/test_hollow_panel.py drives the engine on stand-ins. Every kind's panel is
one structure (header, tabs Held / Machine / Hive / Tamper / Looks / Find, widgets of 30 types) cached per kind, number
of places and variant and signed (`sig`, a CRC of its canonical JSON), plus the values the browser can see - the header,
the visible tab, the focused place - each read from a value source (`st.`, `pr.`, `s.`, `p.`, `tray.`, `med.`, `vit.`,
`ah.`, `line.`, `stock.`, `study.`, `ledger.`, `census`, `hive.`, `fn:`, `pm:`) and quantised.

Its messages in: `hdev_open {pos, focus?, tab?, reopen?}`, `hdev_focus {pos, slot, tab}`, `hdev_act {pos, a, slot, arg,
ph: tap|down|up|cancel, rid}`, `hdev_cfg {pos, cfg, final}`, `hdev_preset {pos, op: load|save|delete|reset, name}`,
`hdev_find {pos, q, by: name|town|kin, page, rid}`, `hdev_close {pos}`. Out: `hdev_open {pv: 2, pos, sig, kind, dev,
label, alien: {name, tr, g}, describe, hive, slots, focus, tab, head, tabs, cos, cfg, presets, vals, rt, v, refresh}`,
`hdev_live {pos, sig, v, rt, focus, tab, vals}` (the changed values, every 0.5 real s and at once after an act),
`hdev_result {pos, rid, a, slot, ok, code, text, need?, prog?}`, `hdev_found {pos, rid, q, by, page, pages, total,
rows}`, `hdev_presets {kind, list}`. A widget's `scope` says where it acts: `device` - the act's `slot` is null (a
device-level verb is its own place, never slot 0's); `slot` - the focused place.

An act passes the guard's order of refusal - not a declared player's verb, no panel of this device open, not offered
(disabled, not ready, another place or tab), a bad argument, a hold out of order - each counted (`REFUSED`) and never
reaching the kind; then the precondition at receipt, the item it needs (a hive sigil; a metal tool; a metal tool or a
chitin plate, used up; food, chosen and used up), its cooldown, a lock's answer (three wrong: shut for 30 real s), and
the effect. A table is checked when its kind registers: a verb named for harm or for one of the hive's own levers
(restart, unjam, retune, rekey ...) is never a player's verb, whatever its class - the device's own lock, clamp and seal
(release) and its seal, drain and bleed (sabotage) are the only such names it may use; a break needs the device empty or
her circuit safe; and every place has a way out (free, an override, or a release sequence none of whose steps waits for
the device to be empty).

Every effect is measured before and after over every place of the device (each exposure component; `held_s`, the time
still to hold her up to her projected exit - a goal session's finish when sooner than her session's end; `held_after`,
her time held past it; who is in it; its procedure flags; its switch; whether it was broken round her; session ends;
dials; her vitals): an act that would raise any of them is undone and refused (`panel.MONOTONE`), and what cannot be
measured - a kind's exposure that fails or is no number, a session end taken away or no time - counts as the worst there
is (the monitor fails closed). A release it flags stands (nobody is put back) and is counted. Dials turn one way only,
judged at the offer and again at receipt; sequences are the device's state, nothing stored; locks' patterns come from
the hive's seed and are re-keyed when the hive finds them forced; a sabotage leaves a record on the device
(`dev["sab"]`: who, the effect, until when) that the hive's service finds; phrases and taps reach her at most once a
minute at a device and six times a game hour; loot goes into the pack only once the act has passed the monitor (a full
pack leaves it where it was), and nothing that takes from the care stocks - gel, water, salt, haem, lumen, whether the
verb names its item or only its `take:<item>:<n>` effect - is offered at or below the hive's care reserve.

The Looks tab offers every kind's own fields and the common ones (`LOOKS_COMMON`: light hue and intensity, glow pulse
rate at most 2 Hz, haze density, membrane translucency, vein colour, spark density, machine sound "(what you hear)",
hall lights from its console) - read by the browser alone, never by a body, a mind or perception. A kind without a table
gets one from its v1 hooks (the legacy adapter: its `actions()`, `vitals()`, `st` and `fields()`), never a verb it did
not declare.

**Panel v2 in the browser** (`web/js/hollow/devpanel.js` + `widgets.js`): a spec with `"pv": 2` is drawn by the v2
renderer; one without it (what the server sends today) still draws the first layout. It is the hive's instrument in
black chitin and bone - a header (the device's name in the Hollow's glyphs with its translation, its state and the
deck's power as lamps, its own gauge, who is held, for how long and doing what, and "Failing: <vital>" when the vital
floor has eased her), the tabs Held, Machine, Hive, Tamper, Looks and Find, a result line and a foot (Compact, Close); a
drag handle on its left edge widens it from 360 to 720 px (from 600 px a tab lays out in two columns), kept per kind
with the fold of each section and Compact. It is built once per `sig` and updated in place: `hdev_live` sets the widgets
whose values changed (a place's own only when they are for the place in focus), an `hdev_open` with the same `sig`
changes values only, and a new `sig` rebuilds what changed - a widget whose structure is unchanged stays as it was, and
the tab, the place in focus, the scroll, a dial being dragged, an armed key and a hold in progress are kept.

The browser sends `hdev_act` with `slot` null for a device's own verb or dial, else the place in focus; `ph` "tap", or
"down" then "up" for a hold, "cancel" with Escape; and shows every `hdev_result` on the result line. A control greys
until its answer (at most 2 s: "No answer.") and sends nothing more meanwhile - a double press acts once (a hold's up or
cancel always goes). Dials are one-way spines: they move only through their safe sweep - the other way the slider bumps
and the tip says "It turns only down." - preview the load on her, the header gauge's ghost needle and the projection
(`panel_math.proj`) while dragged, and send `{a: "dial", arg: [p, value]}` once, on release (or Enter). Holds fill a
ring round the key on the browser's clock; arm keys ask again for 3 s ("Open the bands?"). Sequences show each step
(done, under way, ready, or locked with its why) and only a ready step can be pressed. The five glyph locks (match:
three rings round the composite cut into the device; order: toggles under a strip that lights their glyphs in turn;
timing: a ring breathing on the server's time, caught as it dims; pins: the drum's grid over the hive's call; align: two
rings lined up with glowing marks) are turned without a message and send their answer once; a wrong answer shakes the
lock and counts a try (three: it will not turn for 30 s). An order lock's toggle i is marked with
`glyph_word('order:<lock id>:<i>')`'s first glyph (`widgets.js` `orderGlyphs`; the numerals 1-6 instead if two would
look alike), so a device that pulses the order in the world can light the same glyphs. A tray row `{i, k, label, n,
note}` can be taken unless it says `en: false`, with its item's sprite; a gauge draws its live marks (`{v, m}`). The
census (`hdev_find` -> `hdev_found`) lists rows with Mark (the map's own `map_marker`) and the row verbs the server
offers (the Tally's "Dim her vial", "Silence her vial"; sent with `slot` null, the device's own). Focus and tab changes
go out as `hdev_focus` 100 ms after the last one.

The Looks tab draws `cos` like the Display Stand's Field section (colour pickers with swatches, sliders, checks,
switches; previewed on the device at once, `hdev_cfg` at most every 160 ms and once on release) with the kind's presets.
Keys: `[` / `]` change tabs, `1`-`9`/`0` focus a place, `/` (or Ctrl+F) the census query, arrows turn a dial its safe
way (PageDown/PageUp five steps, Home to its limit), Space or Enter press a key (held for a hold), Escape cancels a hold
first, then closes; the keys it takes stop at the panel. Everything it animates keeps the light rule (no brightness
moves more than 0.2 a frame; pulses +-22 % at most twice a second; a faltering lamp by `flickerAt`), its stylesheet too:
every state that changes an element's opacity or brightness filter takes 0.2 s, and a state that brightens a background
eases it (a lit pin, a done step). When the player's system asks for less motion (`prefers-reduced-motion`, followed
while the panel is open) nothing moves - no slide, shake or bump, the vitals trace and waves drawn still, the flow's
beads stopped, needles and map tokens set at once, a running step and a faltering lamp steady; the order lock's clue
reads as numerals and the timing lock says "Now - catch it." - while brightness changes still ease. Meters and gauges
are meters to assistive tech, a place and a census row say their tone in words as well as colour, and the spark's and
map tokens' hover values are SVG titles. In a held woman's menu, `free` with `free_panel` (top level, or under `labels`;
`true` or `{pos, slot}`; no server sends it yet) opens her device's panel on her place, Held tab, instead of freeing her
at once. game.js hands `hdev_live`, `hdev_result`, `hdev_found` and `hdev_presets` to the open panel.

## The harrow-ship (`ents`, type `ufo`, within 700 blocks)

`{"id": "u1", "type": "ufo", "p": [x,y,z], "yaw", "st": "docked"|"lift"|"cruise"|"seek"|"hover"|"beam"|"descend"|"landed"|"unload",
"beam": 0..1, "bt": npc id|null, "lights": 0..1}`. Cruise 14 blocks/s at a safe height; hovers 12-16 above its target. The
browser draws a dark ribbed saucer (~9 blocks across) with a ring of green lights, an underside glow, a cone beam (`beam`)
with rising motes, and a low warbling hum (louder near). `p` is the ship's centre at the plane of its rim: landed or docked it
stands on four insect legs reaching 2.45 m below `p` (so the server sets it down at the pad's top + 2.45); the legs unfold for
`descend`, `landed`, `unload` and `docked`, the ramp lowers for `unload`.

## Effects (`{"t": "fx", "kind": ...}`)

`hollow_strip {id, pos}` (items pulled away: a shimmer over the body), `hollow_shed {id, pos}` (a Mask's face sloughs
off), `hollow_mask {id}` (a new face grown), `hollow_gem {pos, k}` (a gem drops from a gland), `hollow_beam {ufo, id, on}`,
`hollow_stun {id, by}` (a neural lash), `hollow_mark {id}` (a painless glyph set on her hand where no Sorting Maw stands
to band her), `hollow_chord {pos, n, broken}`,
`hollow_screech {id, pos}` (an alien's alarm), `hollow_crack {pos}` (a geode cracked off), `hollow_pulse {id}` (a crown
punishes), `hollow_land {ufo, pos}`; also `hollow_hold {id, pos, k}` (someone put into a device), `hollow_free {id, why, pos}`
(let out), `hollow_gulp {pos}` (the gullet swallows an item), `hollow_maw {pos, id}` (the Maw's ribs close round her: the
search, the scan; with `band`: its band closes on her left wrist; with `twitch`: its ribs twitch at the player),
`hollow_tether {id, by}` (a tow tether clamps on),
`hollow_crown {id}` (a Thrall Crown clamps on). The browser plays what it knows and ignores the rest.

A v2 hive's goods capsules send `hollow_capsule {id: "goods:<hive>:<n>", from, to, dur, cargo: "goods", nid: null}`
(from deck 2's or deck 3's Spine station to the Fold's; `dur` the rest of its 8 or 14 s ride; one capsule in a deck's
tube at a time) to a browser within 128 m - once a v2 hive has its ledger ("The factory's ledger", below); the browser
does not draw them yet.

## Map, travel and F6

* `GET /api/travel`: `places` always holds every hive `{"id": "hive:h1", "kind": "hive", "name", "x", "z", "r", "visited",
  "alive"}`; a plan to `hive:h1` is refused in survival until the player has walked inside it ("You have never set foot
  inside ...: you can travel only to a hive you have walked into."). `GET /api/hollow/ufos` -> `{"t", "list": [{"id",
  "pos": [x,z], "state", "alt" 0..1, "beam", "dir": [dx,dz]|null}]}` (always 200).
* F6 selected person: `npc_inspect` detail carries `"ufo": {"ok", "why", "hive"}`; `{"t": "npc_admin", "id", "op": "ufo_abduct"}`
  sends a ship (founding a hive near her town first if the world has none). World buttons: `{"t": "hollow_admin", "op":
  "hive_found", "pos": [x,y,z], "here": true}` (*Hive here*: the hive grows with its middle at x, z - the ground the
  server's own - stamped at once into the chunks already loaded there, which every browser is told to fetch again,
  `chunks_refresh`; only on ground nobody has changed: if a chunk it would grow into has been edited (touched in
  memory - built on, dug, a door opened, as a town's soon are) or saved, no stamp could ever reach it, so the hive is
  refused - nothing of it kept - and the admin told "No hive can grow there: that ground has been changed ..."; without
  `here` it grows beside the town nearest pos, out of its sight, as a rolled hive does),
  `{"t": "hollow_admin", "op": "ufo_fly", "pos": [x,z]}`. `hive_found` also takes `size` (small, medium, large) and
  `doctrine` (harvest, labor, archive, transport, choir).
* **The tools API**, admin only: `GET /api/hollow/plan?hive=<id>&key=<k>` answers a v2 hive's plan message ("The factory
  below"; without `hive` the first living v2 hive's; 404 for a v1 hive, or a v2 hive whose plan is still being built),
  and `GET /api/hollow/activate?nid=<id>&key=<k>` brings one of the hive's people into the world where the hive has her
  (`{"ok", "nid", "active", "pending", "pos", "hold"}`: `pending` while the ground she stands on is not loaded yet - ask
  again; never anyone under 18 inside a hive). The key is the session's own (`HollowManager.admin_key`, written to the
  world's folder as `hollow_admin.key` for the tools on this machine); a request without it, or with another, is refused
  (403). The `hollow_admin` messages are answered for a browser connection that has joined the session (the game's own,
  whose overseer panel sends them) or a message carrying the key; anyone else is told "Only the admin can do that." and
  nothing happens.
* **Markers and journeys inside a hive**: a map marker sent with a deck's height inside a v2 hive keeps it
  (`set_marker`), and a journey to it ends on the land above (`_wild_target`). A companion under 18 is set down at a
  hive's gate spot, never beside the player before its very gate, and one out of the world is kept before the gate
  (`_place_companions`; "Never a minor inside", below).

## Persistence

`hollow.json` (hives with their devices and stock, ships, town watch, events), record fields `species`/`hollow` (aliens),
`taken`/`ahold`/`crown`/`tether`/`med` (captives), index mirrors `ax` ("unit"|"captive", hollow-managed: no generic
activation, no town background) and `taken`. Hive blocks are untracked edits re-stamped onto freshly generated chunks.

## Server internals

### The world option and the roll

`world_options.hollow` (world/options.py, the New World screen's "The Hollow", 18+): `off`, `rare`, `sometimes`
(default), `often`, `always`. It is in neither MAP_KEYS nor HIST_KEYS: hives are stamped at runtime and change no land or
history, so every world made before the Hollow loads unchanged and rolls once (`hollow.json` "rolled"). The roll
(`manager._maybe_roll`) decides how many hives grow and near which towns (bigger towns a little likelier); one hive is
founded per beat after it. A v2 roll looks at every town in that order before it gives up (a v2 hive needs far more room
than a v1 compound, and a world dense with towns has little): the first towns with room grow the announced number, and
a roll that still falls short logs it ("The Hollow found room for only 2 of its 3 hives").

### Founding (`HollowManager.found_hive(town, rng, doctrine, size, at, why)`)

1. `site.choose_site`: 110-260 blocks beyond the town's edge (a second, wider and steeper pass on crowded land), dry,
   nearly level, off the roads, away from other towns, lost-age sites and hives, on chunks nobody has edited, out of the
   line of sight of every town near enough to see it (its roofs and eyes all round its edge); the gate faces away from
   the town.  An admin's `at` (F6 *Hive here*) is taken as it is - but refused (`None`, `refused = "changed"`, before
   anything is recorded or stamped) if a chunk its blocks or levelled ground would go into has been edited or saved
   (`site._chunks_free`, as `choose_site` checks).
2. `hive_gen.build_hive(seed, doctrine, size)`: the blueprint in local coordinates (60x60 core plus a 6-wide skirt;
   surface compound at y 0, the underground factory at y -15; every hall lined; every device, pen, niche and the pad
   reachable from the gate with the hive's key, nothing inside without it - with the courtyard deep in snow too: the
   gate's lintel is three blocks up and the surface pens are open over their doors, so nobody steps up onto drifted snow
   under a two-block lintel).
3. `stamp.compile_hive` -> per-chunk raw writes, `Stamper.publish` (an atomic swap), `Stamper.stamp_loaded` for chunks
   already loaded (cloned, stamped, swapped in under the world lock; browsers told `{"t": "chunks_refresh"}`).

   Generator v2 (every hive founded now, `hive["gen"] = 2`; `HollowManager._plan` dispatches on `hive.get("gen", 1)`, so
   an old save's hives stay v1): `hive_gen2.build_hive2` builds the factory - v1's compound on the surface, three decks
   below (feet -14, -25, -36) round the Vital Column, two stair towers, the Maw's ramp turned and the Masks' Stair - as a
   dense grid of structure plus each device's own blocks as its spec's `parts`; `stamp.compile_hive2` writes the grid as
   per-column runs and the parts only of the devices in the hive's record (a kind that is not live yet, and an
   unbuilt slot of a hall, stay empty, walkable bays: `plan["reserved"]`, `plan["alcoves"]`); the plan's grid is dropped
   once compiled; chunks already loaded go into the Stamper's queue, nearest the player first, a few milliseconds a tick
   (F6 *Hive here* stamps at once). The record keeps v1's anchors in their meaning (`a`: the gate, pad, ramp ends, nexus,
   skin vat, rest niches surface first, spawn points, deck 1's vaults and gullet, every belt line) and adds the decks'
   (`belt_lines`, `gullets`, `decks`, `doors`, `patrols`, `posts`, `spawn_by_deck`, `stations`), its `extent` (the bounds),
   `zones`, `r` and `escaped_r`.
4. Device records from the blueprint (`Devices.make`: world coordinates, slots, where each slot holds a body).
5. The crew (`units.make_alien` per caste of `CREW[size]`), registered with the index flag `ax: "unit"` at their niches.
6. 20-40% of the capacity already held (`_prefill`): adult women of the towns round about, taken on the roads (new
   people; no town is emptied), dressed, their pockets emptied, in every kind of device (the doctrine's twice as often)
   and in the pens.

### The hive's people (index flag `ax`)

`ax` ("unit" or "captive") takes a person out of the generic activation pass and the town background (`hooks.kept`,
npcs.py `_activation_pass`, `_bg_job`, `_merge_bg`): the manager brings them into the world itself (`_activation`,
within 72 blocks of the player, nearest first, up to `MAX_ACTIVE + HIVE_EXTRA`) exactly where the hive has them.
`hooks.pinned` keeps their index position (`sync_record`). An escaped captive (loose and more than `ESCAPED_R` from her
hive, or freed into a capsule) loses `ax` and `taken` and becomes an ordinary person again (`was_taken`): the hive's
band comes off her wrist (`med["band"]` gone from her record and the index) and nothing is left on her skin - a glyph
fades within three game days of her release (`was_taken.back`), and no scar is ever written. The out-of-world intake
(`intake_record`) and the founding's seeded captives are banded through `dev_maw.band_record`, never marked.

### The factory below (generator v2: founding, siting, routing, activation)

A v2 hive (`hive["gen"] == 2`; every hive founded now) is the three-deck factory of
`docs/factory-design/design/layout.md`; a hive saved without `"gen"` stays a v1 hive for ever (its plan from the frozen
`hive_gen.build_hive`, pinned by `tests/test_hive_v1_pin.py`). Its record adds `zones`, `extent`, `r` (its farthest
walked cell + 4: 63-66), `escaped_r` (`max(140, r + 60)`), `half`, `doors` (a seal-door's slack state), `grown` (the one
list of devices grown since its founding: `{"slot", "kind", "t"}`), `edits` (block writes waiting for a saved chunk to
load) and `consoles` (`"x,y,z"` -> device id). Every v2 hive's plan places every one of the 33 new kinds at least once,
in every size and doctrine (size and doctrine change the counts, never which kinds there are; a small hive's Wrights'
Studio takes its extent to z -19); a device is made only for a kind the game has (`devices.KINDS`, the fourteen today),
so the others' places stand empty until they are built.

* **Founding** is a job (`found.FoundJob`), stepped by `HollowManager._jobs_step` within 4 ms a tick: the plan's meta and
  cover map built in a worker (`found.build_meta_job`) while the cheap siting loop runs in slices; the exact checks and
  the cover sweep (`site.check2`) in slices; the record; the stamp compiled in the worker (`found.compile_job`); the
  record kept, the stamp published, the loaded chunks queued (nearest the player first); the crew, then the prefill, a
  tick each. Where the world makes its chunks in worker processes the worker is one process of the Hollow's own
  (`found.pool_of`, warmed while the roll waits, retired at shutdown) - never the chunk pool, never quietly a thread:
  the meta and the writes are pickled both ways (`job.paths`, `H.found_log` say where each part ran). `found_hive()`
  runs the same job to its end at once (tests, tools). The session keeps the plan's meta alone (no grid). A session
  ticked by its caller - a test or a tool, its own loop stopped (`found.driven`: the tick runs on another thread than
  the loop's, `Session.thread`) - has no tick to keep on time: there a job runs as far as it goes each tick and waits
  for its worker, a far hive's restore is waited for and the stamp queue is done in the tick, so a hive grows two
  ticks after its job begins, the same ticks every run, however fast the worker is (its work still runs in the worker
  process). The game's own loop keeps every budget - also in the tick it is in when quitting stops it.
* **Siting** (`site.candidates2`, `features_reason`, `check2`; layout.md 18) reads the plan's extent: rivers, lakes and
  ancient sites over the whole turned extent, roads only over the compound, other hives' extents, the floor at 51-105,
  and three natural blocks over every hall (`cover_iter`, the cover map). **F6 *Hive here*** goes through the same job
  and the same physical checks (`site.here_reason2`, no town spacing), each turn of the hive tried; a refusal tells the
  admin why (`site.REASONS`: the land too low or too high, water, a road, a town's ground or an ancient site, another
  hive, too little rock, changed ground).
* **At load** a v2 hive's plan is built again from its seed (`_plan(hive)`, by `hive["gen"]`); one farther than its reach
  + 220 from the player gets its plan and stamp from the worker (`_restore_later`, `found.restore_job`), published when
  they come, its loaded chunks then stamped; until then its walkers use their plain search and `inside()` the bounds.
* **Routing** (`route.py`; layout.md 19): the plan's walked cells cut into segments (rooms and their pieces, arcs, levels,
  stair flights, every door its own) joined by portals; `plan_route(H, hive, frm, to, who)` runs Dijkstra over the
  portals and returns legs, each a path search with its own budget (60 a block of its length + 200, 400-3000), so a walk
  from the gate to deck 3 (30-40 legs) costs a few hundred nodes a leg where one search would cost thousands.
  `who = {"key", "slack_ok", "capsule", "age"}`: the hive's own walk through every door (`KEEPER`); a captive making for
  the way out through a seal-door only once it has gone slack (`CAPTIVE`, a "door" leg hers to force); a called walk
  never through a shut door (`CALLED`). The doors are the plan's, their state the world's: a door the player has broken
  (its blocks gone - the gate's rule "broken, or never there: the way out is open", moved inward) or one standing
  unlocked is no door to anyone (`route.door_open`, nav's own rule: a cell a body stands in, no locked door in it; a
  chunk not loaded or still to be stamped counts as shut). A keyless walker's plan reads the doors from the world each
  time and the doors open to her are part of the cache's key (512 routes a hive), so a door broken, unlocked, locked
  again or gone slack changes her routes at once; a seal-door broken also empties the hive's cache. Three failures of a
  leg mark its pair of segments bad for 90 s. `HollowAction.route` walks the hive's people leg by leg (the castes'
  every walk; a walk's time limit stretches to its route's own time, `route_eta`); `route.LegWalk` does the same for a
  captive's escape (with the doors shut, to the first seal-door between her and the gate - `nearest_door`, none while
  she has a way through - to pound on it; a lost leg is planned again from where she stands), a crowned worker's walk
  to her seat and the vine, the thrall's bolt, a rescuer's walk in (through seal-doors only with the sigil, or broken
  ones) and kin out searching for someone missing (as a rescuer walks). A captive's short walks - to a
  bowl of gel, to the woman beside her, away from one of them, to someone from outside - stay her plain search with
  its small budget inside her segment or the next one (`route.near_segs`) and go leg by leg as a called walk farther
  (`LegWalk.go_short`). `route_time` and `legs` are ECONOMY's views of a route.
* **Never a minor inside** (adults only, everywhere a hive touches): `plan_route` gives a walker under 18 (`who["age"]`)
  no route to anything inside a hive (its compound, a hall on any deck, 8 blocks round them), only the way out to one
  already inside; `route.minor_refused` keeps the plain-search fallback from doing it instead (`LegWalk.go_route`: no
  walk at all); `_activation`/`activate` never bring anyone under 18 into the world inside a hive. Every intent that can
  lead into a hive needs 18 (town_watch.py): a guard or soldier of the watch is one only at 18 (`_guard`: the fights,
  the pursuits, the watches on the dark), the rescue intent and `hollow_free` are adults' (a minor's old intent is
  dropped), `_go_fight` sends nobody under 18 at one of them, and a pursuit (`ai/actions.py` `Pursue`, after any report)
  ends at a hive's pad for a pursuer under 18; kin under 18 search only clear of every hive - outside its extent and its
  reach plus 24 m (`minor_clear`): her search's place is drawn back toward her town until it is (`minor_spot`), and
  every goal of her search is.

  The player's followers under 18 stop short of a hive (`route.follow_hold`): with the one she follows inside it (8
  blocks round it), she stops where she stands when that is just outside (within 48 m of the gate spot), else she waits
  at the gate spot (`route.gate_spot`: before the gate, clear of the hive and 8 blocks round it); the party's catch-up
  brings her only there and only from far off, and `npcs.teleport_near` never puts anyone under 18 inside a hive (the
  Follow action's own catch-up, the party's); she follows again once the player comes out. Fast travel sets a companion
  under 18 down at a hive's gate spot, not beside the player before its very gate, and a party member out of the world
  turns up there too (`sim/travel.py` `_place_companions`). However a follower under 18 got there - a hive founded round
  her, an old save - one standing in a hive, or set down (not walked) within 8 blocks of it, is put at its gate spot at
  once, every tick before anyone acts or anything is sent (`npcs._minors_out`, `HollowManager.minor_out`).

  And no walk of anyone under 18 aims into a hive or 8 blocks round it, whatever the action - every walk of the generic
  brain asks (`ai/actions.py` `Action.go`, `HollowManager.minor_refused`: a curious girl after a call for help from a
  hive's courtyard, a young guard running to a scream, a wander, a flight; one already inside may walk out); a way past
  along the walls, outside them, is not barred.

* **`inside(hive, pos, pad)`**: v2 - within the compound's surface zone or inside a room's box (by deck, through the
  rooms' spatial hash), so the land over the deep wings is not inside; until the plan's meta is there, the bounds.
  `hive_at` and the alarm and escape radii read `hive["r"]` / `hive["escaped_r"]`.
* **Activation by deck** (layout.md 20.4, decisions 5(a)): the hive's people within 72 blocks (horizontally) come into
  the world nearest first up to the cap (`MAX_ACTIVE + HIVE_EXTRA`); in a v2 hive someone on another deck than the
  player's, in a hall the player cannot see (`rooms[r]["sees"]`: the column's landings, the Bell-Well's galleries, glass
  between halls), counts 40 blocks farther a deck between - so when a big hive fills the world, the player's deck and
  the halls open to it come first. Keepers and Sentinels count no decks (an order for someone in the world, a captive
  loose in it, an alarm are carried out only by those in it). `activation_order(p)` gives the order.
* **Keepers' orders**: one Keeper to a captive (an order for her taken by another keeps every other order for her for
  it, and a Keeper renews its claim while it works on it); a led captive caught on a device's parts is drawn down the
  holder's trail once it waits for her. In a v2 hive a free Keeper takes the vital floor's orders (`failing`: to
  recovery) before every other, always; among the rest (and among the floor's own) the order nearest it counting 30 m a
  deck between them and 1 m less for every second the order has waited since it was first posted (`t0`: the floor
  renews its own order's `t`, never `t0`), at most 600 s' worth - none waits for good (v1's nearest-first rule left a
  far one behind the near ones for ever; any order waiting ~9 minutes comes before every fresh one of its class); a
  recovery's a little sooner, a gallery order behind the hive's work (`alien_mind.ORDER_*`; v1 hives keep nearest
  first). A medium v2 hive's three Keepers carry about 1.5 orders a minute where its Cantor gives about 4: the crews per
  deck and the Throatway's handoffs that keep up are castes v2's (ECONOMY 6.4). Sentinels walk the round, and guard the
  posts, of their own deck (their home's).
* **Its doors never stand open**: the hive's walkers shut (and lock again) the doors they pass, across every leg of a
  route; a crowned worker's walk does too (the crown is the hive's key); and every few seconds while the player is
  near, the hive shuts and locks any seal-door or gate left standing open or unlocked with nobody in its doorway
  (`_doors_warden`: a walk cut short, a save made while one stood open) - but not one whose sap has gone slack
  (`hive["doors"][id]["slack"]`); a door broken stays broken (no door to anyone, above).
* **The browser's plan message** (layout.md 20.6; `HollowManager.plan_msg(hive)`), built from the plan meta the session
  keeps, in world coordinates: `{t: 'hollow', kind: 'plan', hive, gen: 2, rot, ext, surf, decks, wells, portals, halls,
  runs, stations, tanks, buds}` - `decks` `[{id, y0 (feet), y1 (the deck's highest ceiling)}]`; `wells` `[{id, box,
  decks}]` (column, light, bell, spire); `portals` the stair runs and the two ways down, `{id, box, a, b}`, a and b the
  decks they join; `halls` every room, `{id, name, deck, kind, box}`, the name from `hive2.ROOM_TITLES` (word-scanned)
  or the key title-cased; `runs` the veins and mains, `{id, type, deck, decks, r, pts}`; `stations` `{dev, run, s}`, s
  the metres along the run to the point nearest the dock; `tanks` `{id, kind, deck, box}`; `buds` every growth slot not
  grown, `{id, a, f, deck, kinds, gr}`, gr a queued growth's progress (an `eco["growth"]["queue"]` entry naming its
  `slot`). It is 20-31 KB a hive, sent to a browser on its join (every v2 hive's) and broadcast when the player first
  comes within 220 m (`PLAN_R`) of a v2 hive the browsers have not had (one founded, or whose plan came from the worker,
  since); never for a v1 hive. No browser code reads it yet.
* **Its companions**: `{t: 'hollow', kind: 'bud', hive, id, gr}` from `send_bud(hive, alcove_id, gr)` whenever a
  growth's progress crosses a 0.05 step (for growth to call), and the levels message (`economy.levels_msg`) after the
  plan and every 2 real s within 220 m when it changed, once the hive has its ledger.
* **Growth's blocks** (layout.md 13.3): `grow_device(hive, alcove_id, kind=None)` - for growth to call when a growth
  completes - grows a device in a growth slot (a slot of a hall's cap: its kind fixed) or a dedicated shell (a one-slot
  device of `kind`, `hive_gen2.grown_spec`), only of a kind the game has a device for: `hive["grown"]` gains it (a plan
  built again from the seed places it: `_plan`, the restore), the plan meta follows, the record is made (`Devices.make`,
  `index_hive`) with its consoles, the hive's published stamp gains its blocks (new per-chunk writes, published whole: a
  chunk generated afresh has it - the same writes a plan rebuilt with `grown` compiles to), its blocks go out through
  `place_blocks`, and its tile is pushed. `place_blocks(hive, writes, by)`: a loaded chunk gets the writes at once as
  tracked edits with the cause `("npc", by)` (a Wright of the hive for an unseen chore); a chunk not loaded but saved
  (never stamped again) gets them queued in `hive["edits"]` (at most 256), made by the manager's chunk hook when it
  loads - after the stamp's safety net, before the devices push their tiles; a chunk never saved needs nothing. A loaded
  chunk still waiting for its stamp (the Stamper's queue: a hive founded beside the player, one restored from the
  worker) is stamped before the write (a tracked write marks a chunk touched, and the stamp passes a touched chunk by);
  a queued write leaves the queue only once it is made or the world holds it (a chunk dropped again before its hook ran
  keeps its writes for the next load).
* **The consoles map**: `hive["consoles"]` lists, for every device in the record, its console sockets
  (`plan["consoles"]`) as `"x,y,z"` world cells -> the device's id; made at founding, filled for an older v2 save at
  load, extended by `grow_device`. Every console in today's plans belongs to a new kind (Lung, Heart, Throatway, Shelf
  Ward, Censer, Carillon), so the map stays empty until those kinds are built.

### The KindSpec registry (kindspec.py, kspec/)

Every device kind declares in one row (`sentient/hollow/kspec/<key>.py`, `ROW = dict(...)`) what it is (name, noun,
description, block, decks and halls), what it holds and how (slots, pose, posture, touches, warmth, exertion, stasis),
what it makes and eats, its session, its exits, entry gate and its own stops (a small predicate DSL over her med record,
her live body, the hold, the device and the hive), its chores, its verbs and their effects, its mind (the modes and the
`hold.m` each shows, its line keys, its will flags), whether a stay counts toward the after-effect record
(`distressing`) and whether hives build it (`live`). `kindspec.py` validates every row at import - an unknown field,
path, resource, verb class or effect key, a posture outside the neutral list, or a `conscious_floor` other than 0 is an
error - and imports nothing of the game.

A row's own fields are what a hive of the first generator reads; `v2` holds what a factory hive reads differently
(`kindspec.field(kind, name, gen)`). The fourteen kinds of the first hives hold today's values, so the old hives decide
exactly as before: `tests/test_hollow_registry.py` compares the rows and accessors with a frozen copy of the v1 code.
Counts per doctrine and size are not in the registry: they live in the generator's table (`hive2/table.py`).

The DSL: a rule is a list of `[path, op, value]` clauses (all must hold) or `{"any": [rule, ...]}`; a missing value reads
as the path's documented default; a clause on her body or feelings is false out of the world; `==` compares as JSON does
(a bool equals only a bool); `roll` draws a random number only when it is reached. `compile_rule(rule)` gives the same
answer as `test(rule, ctx)` from cached closures.

`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path outside the repository>` writes every row as
JSON.

### The device framework (devices.py)

A device kind is a `Kind` subclass registered with `@register`. What a kind is - label, noun, describe, pose, slots,
touches, how she is freed, power, feeding, stasis, recovery, verbs, passage, harsh - is declared once, in its KindSpec
row (`sentient/hollow/kspec/<kind>.py`, validated by `kindspec.py`); `dev_basic.py`'s bones copy it
(`dev_basic.from_spec`) and keep only where each kind holds a body (`body_at`); `Kind.sp` is the row, and
tests/test_hollow_registry.py proves every registered kind equals its row. The `dev_<kind>.py` modules register the full
kinds over the bones (`load_kinds` imports them all; a broken module is reported and its basic kind stays). Hooks, all
guarded:

| hook | when |
|---|---|
| `body_at(dev, slot, n)` | where the body is held: `([x, y, z], yaw)` |
| `st0(dev)` | a new device's shown state |
| `on_enter(H, hive, dev, slot, n, ah, now)` | she has just been put in (held to the marks: `run_hook`, "The safety layer") |
| `tick(H, hive, dev, slot, n, ah, dtc, now)` | once a real second, for an occupant in the world: the procedure on her body; returns event words for her mind (held to the marks) |
| `catch_up(H, hive, dev, slot, n, ah, dtc, now)` | back in the world after `dtc` clock seconds away (held to the marks) |
| `bg(H, hive, dev, slot, nid, sm, dtc, now)` | an occupant out of the world, on the index mirror `sm["med"]` |
| `work(H, hive, dev, dtc, now)` | the device's own process (outputs); True when its shown state changed |
| `ease(H, hive, dev, slot, n, ah, dtc, now)` | instead of `tick` while the vital floor has eased her device (her body failing): the procedure idle, nothing done to her body - only what the kind must keep (its own `med` drift, giving back what it holds of her); default nothing (held to the marks) |
| `on_free(H, hive, dev, slot, nid, n, by, how)` | her leftovers, on every way out of a device: `release`/`transfer` in the world, `release_record` and `put_record`'s move from her old device out of it, a woman who died out of the world (the hive's beat, or `_heal` at a load) (`n` is None there) - only for her own place, never one another woman holds now |
| `restart(H, hive, dev, by, push)` | the hive starts a stopped device again (a Wright's `HollowTend` "restart"); the default never restarts anything; the kind's own must refuse any `by` that `hive_hand` refuses |
| `actions(...)`, `act(...)`, `fields(...)`, `clean_cfg(...)`, `vitals(...)`, `snap(...)` | the panel, the snapshot (`act` gets `slot` None for a device-level verb; held to its word: `Devices._act_kept`) |

`Devices.put(n, dev_id, slot, by, how)` (in the world) and `put_record(nid, ...)` (out of it) check the hard rules,
empty her pockets (an Eat's food goes back in first), set `n.d["ahold"]` and `dev["occ"]`, mirror the index,
start the `Held` action (`ahold_ok`; `hooks.switch_ok` refuses every other action while held) and tell the browsers.
`Devices.place_from_capsule(conn, cell, nid)` is the player's door: creative mode's J at a device that holds people
(`Session._m_capsule` op `hdev`, the same gesture as the Display Stand's) activates the chosen capsule's person at the
anchor and hands her to `put` with `how="capsule"` - the kind's own rules decide (adult women only, no failing
body outside a recovery kind, a free place, the panel's reach); a refusal says so and the canister keeps her.
`transfer` moves her between devices without a release reaction; `release(n, why, by)` / `release_record` let her go
(set down at the device's stand) and hand her mind its reaction (`captive_mind.on_release`); freed or rescued from the
loom or the wheel the crown is prised off with her, in the world (`holds.crown_off`) and out of it
(`holds.crown_off_record`: the inert crown into the player's pack, what it leaves on her mind - `hollow_scar`, "The
captive's mind" - in her record). `update_held` (npcs.py hands every held person to it) pins her, runs the body (frozen
in stasis; otherwise the body ticks in the hive's still air with the warm dead-band clamped away and feeding devices
holding hunger and thirst down), the senses (slower: she is held still), the mind (`captive_mind.tick` once a second
with the kind's events) and the brain; ten times a second, half the held on each tick. `power_fail` opens every device
that needs power. The panel protocol is above.

The framework's kind-naming sites read the registry: `devices.CROWNED` is the rows' `crowned`; the held woman's
`sitting`/`working` flags and a faint's rest come from the row's `body.posture` (`kindspec.flags`: the seated Echo
Cistern sits); the vital floor lets a failing woman out to the kinds whose `recovery` row treats the failing vital
(`kindspec.recovery_for(vital, gen)`: in a v1 hive the Hush Cradle then the berth for every vital, as before;
`devices.RECOVERY` stays that v1 list for `manager.first_station`).

`Devices.make` turns a blueprint entry (v1) or a generator-v2 spec into the record: the spec's points, slot cells (their
facings turned), boxes (re-normalised), paths and gates moved to the world as the anchor is (the carousel's wheel centre
and the carillon's peal, given on half-cells, as points), `deck`/`hall`/`var` kept, the records `proc` (the kind's
private process), `p` (dials), `locks`, `sab` (sabotage), `looks` and the static `g`. `Kind.body_at` defaults to a
slot's own `sc` cell. A held body is kept in her kind's `body.temp_band` (the halls' 35.9-37.7 unless the kind says
otherwise). `Devices.at(cell)` resolves an anchor, a console (`hive["consoles"]`) or a socket whose tile is `{"type":
"hpart", "dev": id}`. The snapshot's `hold.k` is the slot's pose (a row may give one pose a slot). Runtime state, never
saved: `Devices.sent`, `holding`, `traces`, `logs`, `lockrt`, `say` (the last 8 lines heard at a device), `by_console`,
`panels`, `offers`. `stepped(dev)` decides a push from the row's `st` steps. An older save's hold gets its session end
on its first touch (now plus what is left of her session, a short spread grace when she is overdue - never 0).

`med` (a captive's lasting body state, `n.d["med"]` mirrored to `sm["med"]`): `plasma` (deficit), `bone` (density;
`Body.bone` makes fractures likelier), `hush` (conditioning), `strain`, `hoarse`, `memgap` (the names the Memory Loom
took: each back within one to three game days, never past five - `dev_memory.gaps_now` reads the ones still missing),
`band` (the hive's band on her wrist, `dev_maw.band_of`, also in `taken["band"]`; on while she is the hive's:
`dev_maw.band_on`), `mark` (a glyph: `dev_cradle.mark_glows`; an old `"scar"` reads as faded), `voice`.

### The safety layer (devices.py)

Three rules the framework keeps for every kind, so that no new kind can break them by what it forgets - and, for the
first two, by what its code does: they hold at run time whatever a kind's hooks do. The third is a door plus a rule
checked by a scan (below).

**The verb guard.** A kind declares every verb its panel may offer with its class (`Kind.verbs`, `{verb: class}`):
`info` (shows something), `care` (eases her: rinse, warm, water, a slower rate), `sabotage` (stops or breaks the device:
`halt`, `jam`), `release` (`free`), `loot` (takes what it made), `cosmetic` (its looks) - `devices.VERB_CLASSES`; none of
them starts, restarts or intensifies anything done to her. The hive's own levers may be declared as `"hive"` (named,
never offered, never passed on). Today: `free` (release) on every holding kind, the frame's `halt` and the dynamo's
`jam` (sabotage), the dynamo's `unjam` (hive); fixtures declare none. A class is the kind's own word, so the framework
holds both ends of it. At `register` a verb named for harm (`devices.HARM_WORDS`, the whole name or any word in it:
start, restart, resume, unjam, increase, more, faster, harder, tighten, intensify, pulse, punish, draw, drain, pump,
on, go, load, lock, clamp, put...) declared a player's is made the hive's own and said once - never offered. And
whatever a player's verb does, `Devices._act_kept` puts back at once any part of it that is harsher: the device switched
on again, a lever of `Kind.harsh` (`{st key: "up"|"down"}`, the way it is harsher for her; default `{"on": "up"}`; the
frame `on`/`flow`, the dynamo `on`/`jam` (down)/`spin`; in st and in an occupant's hold) moved its harsh way, someone put
in, an occupant's body worse in any vital or wounded - counted in `devices.GUARDED` and said once per kind and verb. By
its class as well: an `info` or `cosmetic` verb changes nothing in the device's st, and a `care` verb may lower any st
value but raise (or change, if it is not a number) only a lever declared gentle that way (`harsh` "down": open, vented)
- so an "ease" lever is bounded by the framework, never above where it was. `panel_spec` drops any action a kind
offers that it did not declare a player's verb; `send_panel` remembers, per browser, the enabled actions (verb and
place) of the panel it last sent (`Devices.offers`); `on_message` passes an `hdev_act` on - to `free_slot_by` or
`Kind.act` - only for one of those (`Devices.verb_refusal`: else "not a declared player's verb", "no panel of this
device open", "not offered"). A place is an occupant's slot or None - a device-level verb's own place
(`devices.verb_slot`): an offer of one never authorises the other, and `act` gets `slot` None for a device-level verb.
Anything else reaches nothing: it is counted (`devices.REFUSED`) and logged once per kind and reason (`errors.note`).
Hive-only operations check `devices.hive_hand` as well. A browser that reconnects asks again for the panel it has open
(`hollow.rejoin`: `hdev_open` with `reopen`, taken out to `PANEL_R` 9 m - where an open panel stays open - not the 7 m
an opening needs), so its actions are offered anew to the new connection; past that the server answers `hdev_close`
and the browser closes the panel (`hollow.closePanel`, as for every `hdev_close` the server sends).

**The vital floor.** Every body a device holds is watched in the held-body path (`Devices._body`, before and after the
body's step, and after the kind's procedure) for each way the body model can die in a step (`life/body.py`
`_check_death`), as a need on its own scale (`devices.FLOOR`, `vital_needs`):

| vital | measure | clear | soft | hard | lethal |
|---|---|---|---|---|---|
| blood | blood loss | 0.33 | 0.36 | 0.40 | 0.5 |
| water | dehydration (`Body.dehyd`: grows only at full thirst, 1/40 a game hour) | 0.15 | 0.25 | 0.5 | 1 |
| food | starvation (`Body.starve`: at full hunger, 1/200 a game hour) | 0.15 | 0.25 | 0.5 | 1 |
| air | 98 - SpO2 % | 10 | 13 (85 %) | 23 (75 %) | 48 (50 %) |
| cold | degrees under 37 C | 1.5 | 2 (35 C) | 3 (34 C) | 9 (28 C) |
| heat | degrees over 37 C | 2 | 2.5 (39.5 C) | 3.5 (40.5 C) | 6 (43 C) |

Past **soft** the procedure eases to idle: `ah["ease"]` names the vital, `Kind.ease` runs instead of `Kind.tick` (the
frame draws nothing and gives the gland's blood back, the cocoon leaches nothing, the loom rests her hands, the wheel lets
her stand, the Maw lets her through at once; the default does nothing to her), the panel shows her `failing`, and the
hive is asked to rotate her (`cantor.ask`: an order for a Keeper to a free cradle or berth, in place of any other order
for her; asked again every 30 clock s, the order given stands - "Failing" below; `cantor._stock` rotates an eased woman
first). Back under **clear** on every vital the ease ends. Past
**hard** she is let go to recovery (`Devices._let_out`): the nearest free Hush Cradle, else a free berth (its stasis
stops her clock; it needs the hive's power), else set down safely beside the device (`release(n, "floor")`). The
**lethal** line itself no step in a device may reach: before the body's step `lethal_step` judges the worst a step could
do (bleeding on at its rate, thirst and hunger at full, the oxygen falling straight to where the loss sends it) and, if
it could reach a lethal line, the step is not run there - she is set down first, whatever the kind. Recovery kinds
(`Kind.recovery`: the cradle, the berth) are never eased or let out - they are the recovery; in stasis the body is frozen
and nothing can fall. Before the floor looks, the halls hold the core at 35.9-37.7 C and a feeding kind feeds.

The floor watches the body's own step; a kind's hooks run code of its own on her body as well, and one call of them can
do anything to it. So the framework marks the body before every hook that may touch it in the world - `on_enter`,
`tick`, `ease`, `catch_up` (`devices.run_hook`) - and holds it to the marks after (`devices.hold_marks`): a hook may take
a vital toward its hard mark but never past it (nor, past it already, any further), and the floor then lets her go to
recovery as for anything else; it may never wound - no bleeding opened or worsened, no part's hit points lost, no bone
broken, no burn or infection, no organ harmed, no poison, no drink - nor kill: whatever it did past that is put back at
once (a death with what caused it), counted in `devices.GUARDED` and said once per kind and hook (`errors.note`, a kind's
bug). Out of the world no body runs (her record keeps it as it was): a kind's `bg` works on `sm["med"]` - its contract,
not watched by the guard; when she is back in the world the floor sees her body before her first procedure. What the
floor cannot undo is a body past saving when it came (a wound bleeding faster than any recovery): the lethal guard sets
her down, and a death within `FLOOR_WATCH` (two game hours) of the floor letting her out is said aloud
(`hooks.on_death`), as is a death in a device (`hollow-death-in-device`: none should happen - a step that could kill is
not run there, and what a hook did is put back).

The marks lie past everything the kinds do in their normal work, so a working hive never meets them: the frame stops
drawing at 0.32 blood loss (`STOP_LOSS`), fed kinds hold hunger and thirst under `FED_MAX` 0.45 and starvation and
dehydration at 0.2, the halls' warmth keeps the core far from 35 C and 39.5 C, and the workers are fed (below).
tests/test_hollow_safety.py drives every holding kind for game days at 40x and 200x from a normal body (the floor never
triggers) and from extreme ones - dehydrated, starving, anaemic, cold, exhausted, sedated, all at once: no death, and
no vital past its hard mark while she is held in a working device.

**Failing.** A body the floor acted on (eased past a soft mark, let go past a hard one, set down) is failing until every
vital is back under its clear mark (`devices.failing`; the flag `n.d["failing"]` = `{"v": vital, "t"}`, mirrored on the
index, set by the floor and dropped when she is clear). No working device takes her: `Devices._refuse` (`put`,
`transfer`) and `put_record` answer "failing" for every kind but a recovery kind and a passage (`Kind.passage`: the
Maw, whose ease lets her through at once to recovery). The crown walks her to no machine
(`holds._task_ok`, `_assign`: the vine when hungry or thirsty, else to stand and wait), the Keepers and the Maw send her
to recovery or a pen (`manager.first_station`: a free Hush Cradle, else a berth, else None), and the Cantor neither
staffs her (`_rested`) nor moves her on to work: an eased or failing woman in a working device goes to recovery, one in a
berth (which only stops her clock) to a free cradle, one in a cradle stays there until clear, one in a pen to a cradle
only. In the world her live body says when she is clear. Out of the world her body is frozen in her record: in a Hush
Cradle it mends there as the body itself would (`Devices._mend_record`, `devices.mend_saved_body`: wounds clot, blood
back at 2 % a game hour, dehydration down at 1/12 and starvation at 1/60 a game hour, the oxygen where the lungs and the
blood send it), a record read and written once a game hour at most, and the flag goes when every vital is clear. The
floor's order for her (`cantor.ask`, asked again every 30 clock s) stands while its cradle or berth can take her or a
Keeper is bringing her - only its time renewed - and a new one is made only when there is none.

**Fed workers.** The loom and the wheel do not feed (`fed = False`) and the crown's step leaves a woman in a device to
the device: so the framework feeds them at their places (`Devices._feed`) - whenever hunger or thirst passes `FED_MAX`,
the Nutrient Vine's gel is given her there (`dev_vine.serve`: a portion of the pods each, as at the basin, out cold too),
until both are down to `FED_BACK` 0.35, five portions at most. With no gel anywhere in the hive (the vines dry, broken
or gone) she goes unfed, and the vital floor eases her and has her rotated long before it matters.

**The one door to a body part.** The Hollow's code writes a body part or a sensation only through
`devices.body_part(b, part)` (the part's record - of a live `Body` or a saved body's dict - or None for an intimate or
unknown part), `ache(b, part, level, add)`, `sense(b, part, kind, intensity, source, data)` and `body_parts(b)` (every
part it may touch: the cradle's and the rest niche's mending). Intimate parts (`body.PARTS`: chest, pelvis, buttocks)
and unknown names are refused by `touchable`; the kinds' `touches` go through `sense` too. The door is what the game
runs; that nothing goes round it is a rule, checked by a scan of every module of `sentient/hollow` (not only the device
kinds) for a part, a sensation or a blow (`.parts`, `.sense(`, `.hit(`) outside `devices.py`: the only ones are the
Hollow's own bodies and reads, each named in the test with why (the lash reading whether it landed, the Hollow mending
at rest - `alien_actions.mend` returns for anyone not of the Hollow - a unit reading its wounds, a unit's body made).

### The Cantor and missions (cantor.py)

Every 30 clock seconds: stock rotation by `med` thresholds (drained frame -> cradle, leached cocoon -> cradle, rested ->
the doctrine's devices, the pens emptied into free stations, the unread to the Memory Loom) - an order for a Keeper
(`hive["orders"]`) when she is in the world, at once when she is not; missions (`hive["missions"]`): Seekers out while no
town is known (they learn whichever town comes into their sight - usually the nearest, not always), then raids (night),
lures (evenings, quiet towns) and ships (night, enough reach, a Pilot). `cantor.advance` moves the units of missions over
the land while they are out of the world; in the world the live mind (alien_mind.py) carries the mission on.

Which kinds and when come from the KindSpec registry, the first hives' decisions unchanged
(tests/test_hollow_registry.py runs them against a frozen copy of the v1 code on 12 recorded hives): `_stock` checks a
failing body first (to the recovery kinds; a berth's to the menders), then the kind's v1 exit rules
(`kindspec.exit_rules(kind, 1)`: drained, leached, voiceless, spent, rested, read, a voice kept, the store's 0.15 draw);
the doctrine's wants are `kindspec.doctrine_wants` (the store, the berth, otherwise); the pens go to the menders when
failing; `_staff` is `kindspec.staff_v1` (the wheel while power or lumen is short, the looms in a labour hive or on a
roll); `_rested` looks in `kindspec.staff_sources` with `kindspec.rested(med, ("staff",))`. The gallery's specimens come
from the stores (`kindspec.store_kinds`) under `kindspec.rested(med, ("show",))`.

### The factory's ledger (economy.py, beat2.py) - v2 hives

This section and the three after it (the allocator, logistics v2, the background) are a v2 hive's economy; its design is
`docs/factory-design/design/economy_minds.md`. **None of it runs in the game yet**: the modules are built and proved on
their own, on stand-ins, while `manager._hive_beat` still gives every hive v1's beat, `cantor.decide` still decides by
v1's rules and nothing sets a hive's ledger up. So a v2 hive in the world has no `eco`, `economy.is_v2` is false for it,
its belts, gullets and vaults work as a v1 hive's do and no `levels` or `moves` message is sent.

A v2 hive's ledger is `hive["eco"]` (`economy.init_eco`: the lines, three deck banks and their bands, the cisterns, 18
stocks, debts, study, the ambient record, the shift clock, growth and decline, missions, counters, the attribution tags
`sab`, line holds `hold`, the fallback flags `fb`), with `ledger`, `census`, `social`, `moves` and `notes` beside it. A
v1 hive has none of it: every reader answers as v1 does (`hive["power"]`), and the v1 beat is unchanged
(tests/test_hollow_economy.py E11 pins it).

`beat2.run(H, hive, dtc, now)` is a v2 hive's beat: the due moves landed at their ETAs (`background.ready`), the settle
and the dark decks' moves; reach (the Organ's voices, weighed by rhythm and calm) and the alarm's decay; the devices at
work (`background.cursor`); `growth.step`; the missions and the hive's people out of the world; `background.moves`; the
Cantor every 30 clock s; `ambient.update`, `social.bg`; the gallery near the player; drift and escapes. Each step is
guarded on its own.

`economy.settle` (once a beat, at most a game day) settles the beat in closed form within it, whatever its length - a
near beat's second, a far beat's 20 s, a remote beat's 120 s, a day caught up at once - so the tiers change how often
the ledger is settled, never what it decides:

* **Power per deck, event by event.** Need = a base (0.05 / 0.08 / 0.10 pu a deck by size) + every powered device's draw
  for whom it holds + its idle draw + the comfort lamps (the comfort kinds - Shelf Ward, Orchard, Somnarium, Consoler,
  Lavage, Hush Cradle, Vigil Lantern - keep whom they hold warm on floor lamps while their deck's heat is under 0.7,
  counted as care; any other kind's heat weight is a growth factor or production's own, never care). Supply = the power
  makers x the trunk (0.92 + 0.06 brine); the trunk runs through the engine deck, so while deck 3 is dark the lit decks
  run on the battery alone. The battery (`hive["lumen"]` whole cells + `power.lumen_f`, 0.05 pu-gh a cell) covers a
  deficit, capped at 0.10 + 0.05 a String - care's share uncapped and from every cell. Care first. Between two events
  every rate is constant, so the banks, the cells and each deck's heat move in closed form and the next event's clock
  time is exact; the events are a band crossed, a deck dark or lit again, the free cells or every cell run out, a move
  landing at its ETA (until then she counts in her old place - for the draws, the heat target and RELEASE's order
  alike), a power maker's or a cells' maker's turn (`economy.stepped`: its row makes power, or lumen it banks itself;
  taken inside the beat every 20 clock s while it holds someone, with the ledger as it stands then), RELEASE's next
  device, a dark deck's women moved, a deck's heat crossing 0.7. Each release or move happens at its time with its
  places worked to it (`background.work_to`, `put_at`).
* **The bands**: FULL >= 0.6; DIM >= 0.3 (rates x P / 0.6); SHED >= 0.15 (shed <= 2 idle, drawing nothing; the
  doctrine's own kinds one band higher; a deck that fell under 0.3 lights its shed kinds again only once its bank is
  back at 0.32 - SHED itself lifts the bank, so a deck whose supply lies between its two needs cycles between 0.3 and
  0.32 at a pace of its own instead of crossing 0.3 back and forth without end); RELEASE >= 0.05 (one device every clock
  second lets its women go - by the kind's own shed, lowest first, the doctrine's own kinds last within their band; care
  kinds and spring-held niches hold); FAILED below (the deck's powered holders let go the moment it goes dark, and
  anyone a powered holder takes in there later; kinds that make power never do). A dark deck lights again by a black
  start (a Wright's spark: charge 1.0 -> the bank at 0.2), by the wheel's own walkers (deck 3, at the moment its bank
  climbs to 0.1), or - decks 1 and 2 - one game hour after deck 3 and they stood so, at that clock time. `hive["power"]`
  stays the mean of the banks for v1 readers; `power.dry_t` says when the battery last ran dry (while it is).
* **The lumen care reserve**: 6 game hours of every deck's care load, sized as if the halls were cold. Only care draws
  it: the battery's other discharge, lumen eaten by devices and lumen loot stop above it. A dark deck's care kinds and
  its wards' lamps run from the cells, so its women stay warm. A quarter of a game hour after a deck goes dark every
  woman on it (held, penned or set down loose there) is moved to a lit deck - a failing woman to the recovery kinds that
  treat her, anyone else to the kind she was in (a berth to a berth) or a ward, never to a recovery kind she does not
  need - out of the world at that moment, in the world by a Keeper's order. With no ward free a woman loose or penned
  goes to the emptiest pen of a lit deck, past its room if every one is full (a dark hall is cold); a woman held in a
  care device keeps her reserve-fed place until one frees - and the moment the cells run dry she is let out of the cold
  device to a ward or a lit pen (past its room if need be): no woman stays in an unpowered care device. So too a comfort
  kind that holds without power (the Shelf Ward's springs): past the reserve, once its deck's halls are cold (under
  0.7) - the cells' dry moment or the heat's crossing, whichever is later - its women are let out to a ward or a lit
  pen; warm halls keep them. A woman in the world set down on a dark deck past the reserve, or loose or penned there
  with no ward free, gets a Keeper's order to the emptiest lit pen (why "dark", priority 3).
* **Lines.** Stored (sap, pneuma, charge, brine; the cisterns in units) integrate what their makers make less their
  leaks. What a maker adds to them, to the cisterns and to the stocks no v1 code makes yet (the vine's gel, the cradle's
  resin) counts the hours each woman worked it within the beat and what its deck's power let it do at each moment: the
  bank / 0.6 under FULL, idle in SHED for a shed <= 2 kind and on a dark deck, a care kind by its deck's care fed; a
  place emptied within the beat by its women's own units for their hours there; the satisfaction and multiplier a make
  reads are the last settle's (lines before stocks) - but for a kind whose row names heat, whose multiplier is taken over
  the beat with its deck's mean heat in it. The stored lines' per-event uses (a door cycle, a capsule's trip, a
  launch, a black start) are drawn when they happen. Instantaneous (torque, rhythm, flow, temper, nerve, calm and heat
  per deck) follow who works now (temper follows the alarm). All but heat read their targets as the beat ends and move
  toward them from its start, a transient within their own time constants (20-60 s; temper 120 s). Heat (120 s) reads
  its target again inside the beat, whenever someone comes to or goes from a device that makes heat or needs it, and at
  each turn of a power maker that makes heat too (the wheel). The target is what labour and fevers make, delivered by
  the Heart's flow and shared by need: 1.0 on a deck where nothing needs heat, 0 where something does and none is made.
  Each deck's heat moves toward it within the beat in closed form (the comfort lamps switched at the crossing of 0.7).
  Any line but heat that no built device makes keeps its founding value (brine leaks once a String is built). The
  cisterns: drinking first and never stopped (a debt when dry), the processes down to a 15 % reserve, the vines first to
  stop.
* **Stocks.** Care is drawn first and in full (what the bank lacks becomes a debt, paid first by the next production,
  the need 1.0 while it stands); every other consumer of a short stock gets the same share. The demand is what every
  device would eat at full satisfaction over the hours it worked within the beat - its occupants' hours there (a woman
  who came in late counts from her arrival, one let go early until then) and, for a powered kind, only while its deck
  let it work; the gel and drinking water of the held and the loose likewise. Producers put what they make in their own
  work (`economy.put`; the vine's gel and the cradle's resin are put by the settle until their modules do, for the hours
  each woman was in the place within the beat). Caps: a base plus every built device's stores; the excess is spilled and
  counted.
* **Multipliers** (rhythm, perfusion, anatomy, hands, upgrade, calm, heat, fault) multiply a device's rate, clamped to
  0.6..1.4; tone and grip weigh each worker. `economy.rate(hive, dev)` = satisfaction x power factor x multiplier.

Sabotage and loot: `economy.sabotage(H, hive, dev, key, by)` applies one effect of the design's grammar
(`docs/factory-design/design/integration.md` 3.9: stop, jam, break - only an empty device -, line_zero, nerve_zero,
stock_spoil, stale, lockout, false_sum, freeze:census, shift_cut; `arg` names an `@deck` effect's deck) and raises no
alarm (`alarm.raise_alarm` is the one door). Every effect - and every loot - writes attribution tags on what it touches
(`eco["sab"]["line:<k>" | "deck:<d>" | "stock:<r>"] = {until, by, dev, eff, t, of}`, `of` listing every effect behind
the tag; `economy.tagged`), and an effect on the trunk's power (a power maker stopped, jammed or broken, a trunk line
zeroed, a grounded nerve under the crowned walkers, lumen looted) tags every deck. A tag lives while any effect behind
it stands - its device still down, a hold it left still on, a stock or a refilled line not back where the effect found
it, the shift clock still cut, a deck still below the band it had (dark: until it is lit again) - and half a game hour
more. A restart (`economy.resume(dev, hive=)`) and a Wright's service (`economy.mend`) undo what the grammar says they
undo; a water hold never takes the cisterns under their drinking reserve. While a tag stands, the shortfall is the
player's work: it is met by the aliens' own fallbacks, published as `eco["fb"]` (Drones carry water, the comfort lamps
warm the wards, a Wright black-starts, a Keeper hand-turns the wheel, Drones carry trays, Keepers walk, Wrights crank
the grilles), and never by a relaxed gate - `economy.care_critical` names only the hive's own droughts. A stale reading
or voice never brings her back for another session. `economy.take_loot` gives a loot verb's items from the bank, a tray,
the battery or the hoard; lumen only above the care reserve, gel, salt and haem only above theirs and never under a care
debt.

Knowledge (the ledger's grades, reflex, anatomy, mimic, lexicon per town, reckon, hands per skill, gel_q, home per town)
lives in `eco["study"]`: a knowledge kind raises it with `economy.learn(hive, key, amount, sub)` and its readers read
`economy.study(hive, key, sub)`, 0..1.

For panels and the browser: `economy.view(hive)` (lines, banks, bands, stocks with caps, debts, reserves, tags,
fallbacks), `economy.needs(H, hive)` (the Cantor's need vector, 0..1; goods on the belts, in the gullets and the
capsules count as on their way, 0.8 x) and `economy.levels_msg(hive)` - the `levels` message `{t: 'hollow', kind:
'levels', hive, pw, band, tq, sap, water, pneuma, haem, gel, serum, resin, belt}` in steps of 0.05 (`belt`: the belts'
speed in blocks a second, `logistics.belt_speed` - 0 under torque 0.3; no message for a v1 hive). A surface device
(deck 0) and a v1 device read deck 1 (`economy.deck_index`).

The economy's per-beat scope (`with economy.scope(hive):` - beat2 holds it over the whole beat) reads the hive's device
table without walking every device: the table (each device's row and deck, the devices that bank a stock, make each
resource, draw on each deck, eat a stock, need heat, name a multiplier, take their turns in the window) is kept from
beat to beat and checked so it never goes stale - at a scope's first read every device must still be the record it was
built from, of its kind and on its deck, and every one of its kinds' registry rows the same; at every later read the
device set; occupancy, broken flags and state are read live; `economy.invalidate(hive)` (beat2 after growth) makes the
next read check it whole. Outside a scope every read checks the kept table whole (one pass over the device set). A
dropped hive's table is let go with it, two hives held at once each keep theirs, and `economy.forget()` lets every kept
table go (a world unloaded). A hive `beat2` has run on is the exception: the background's I/O queue and budget still
hold its record after it is dropped, and so its table stays, until a world's unload clears them (nothing does yet) or
another hive of the same id has its first beat. A kind's work passes its own occupancy to `economy.made`
(`background.occ_of`), or `made` reads the device's own; a make in a kind's `work()` reads its deck's power as it stands
when it is worked - within a long beat the cursor works it after the ledger, at the beat's end.

### The Cantor v2's allocator (alloc.py) - v2 hives

The Cantor v2 (not called yet: `cantor.decide` staffs every hive by v1's rules) decides from a snapshot: its hive's
women (med, live body in the world, feelings, ledger and notes, where they are and what they are doing), its devices and
their free places, the hive's levels (or the need vector), the attribution tags and the hive's own care-critical
droughts (economy.py), the shift clock and rosters, the movers it has. `alloc.py` is pure - no world, no clock, no
global random: the same snapshot and the Cantor's seeded rng give the same moves, in whatever order the snapshot lists
them. Kinds come from the registry (kindspec, their gen-2 fields).

* **The need vector** (`need_vector`): stocks against their targets with what is in the pipeline, a debt 1.0; power per
  deck and its anticipation; torque by day; sap, water (doubled under 0.25), pneuma, rhythm, flow (1.0 with an empty
  heart), charge, heat, nerve and calm per deck, light, reach, and the knowledge the hive lacks.
* **The wants** (`wants`): a kind wants what it makes at the need (a by-product at 0.6), times its doctrine weight; the
  doctrine's own kinds keep 0.3 while their product is under 90 % of its cap. Labour on a shift is the rosters' while a
  Somnarium runs the clock; recovery, holding, fixtures, transit and the Maw are never wanted.
* **A woman's fit** (`fit`): gate x aptitude x history x stay x move. The gate: an adult woman (`target_ok`, checked at
  every pick), the kind's entry rule, her body past none of its own stops, no bar, no roster (the off group may take a
  light pass: a grading, a wash, a walk - never a draw), no appointment, not moved for a need within 2 game hours, not
  in a session. Aptitudes come from the ledger: a grade or a reading (a blood deficit, a titre, a marrow) whose entry's
  confidence is under 0.5 (the Carousel's calibration dials lower it), or an entry older than 3 game days (2 in an
  archive hive), reads as the population mean - an uncertain reading never routes her anywhere. The kind's history and
  the hive's answers (below) lower it; her best kind raises it x1.15; her own finished session's kind x1.15 (she is
  renewed where she is rather than moved for a small gain); the walk costs 0.05 to another hall, 0.12 to another deck
  (0.25 while the capsules coast).
* **One decision** (`allocate`, every 30 clock s): the floor's asks first (priority 3: the recovery kinds treating the
  failing vital, her deck first, whatever the movers have left), then the exit rules (a working destination only if she
  passes its full gate, never a shift kind while the rosters run, and rest last: an exit always has somewhere to go),
  the appointments (the full gate; never out of a session before its minimum; a roster's woman only for an off-shift
  light pass; a swap is one in for one out - she takes the outgoing woman's own place and the outgoing woman goes to
  rest in the same decision), a woman out of a stopped device to another of its kind (her session's end kept; past one
  of the kind's own stops, or barred from it, she goes to rest instead), then the needs: the best want x fit pair first,
  a kind's want x0.85 after each woman, nothing under 0.08, within the movers' budget (a free Keeper a move, a Carillon
  call for up to six hushed women, six moves out of the world). Before a new draw the free recovery places must cover
  the draws ending within 4 game hours, or the draws' wants are x0.3. A finished session no need takes goes to rest (a
  niche or a bed no harsher than her kind) - never on to work.
* **Care-critical droughts** (water under 0.25, a deck in RELEASE or FAILED, a care debt older than a day) relax a
  kind's entry to its own stops, aptitude floored at 0.3 - only for the hive's own droughts, never while an attribution
  tag lasts, never below rested-lite (energy 0.5, strain 0.4, no draw within a game day), never for a woman of a
  roster's sleeping group, and never for the Inmost Heart: a replacement heart always passes the full gate.
* **While an attribution tag lasts** (the player's effect window) the hive adds no woman and no held hour: no new
  session and no renewal, a stopped device's women only moved to another of its kind with their session's end, an
  appointment only as a swap (into the outgoing woman's own place, she moved out to rest in the same decision, both
  moves paid or neither), exits and finished sessions only to rest, recovery or holding, newcomers to holding, the
  rosters rotating their own groups at most at last shift's count.
* **The shift clock** (`rosters`, `shift_targets`): three shifts a hive day, changing at 00:00, 08:00 and 16:00 (the
  game clock's day begins at 06:00); last shift's workers to a Somnarium bed (holding when the beds are full), this
  shift's group to the line, cut to the line's target or filled from the pool by fit; the shift's orders go out with the
  mover each needs and wait for it. With no Somnarium, or its clock cut, labour is staffed as wants.
* **The hive's answers to resistance** (`ANSWERS`): a strike, an opened String, a lie, a flaw, a scream, a restless hall
  lower her fit for that kind; collusion bars the Lattice for 3 game days; a defiant pair is never paired again; a
  falter makes the hive trust her ledger less; a screaming relay, a restless murmurer and a parted pair are sent to
  rest - a rest kind no harsher than the kind she leaves. Never a harsher kind, a longer session or a crown
  (`check_answers` proves it from the registry's exposure profiles). A woman caught after an escape, or freed and taken
  back, goes to rest (`place_one`): a niche, or a bed no harsher than her last place - never to work, a draw or a crown.
* **The view** (`view`): the top needs, each deck's power and band, its kinds staffed and short, its Keepers, the shift
  and the queue, for the Nexus, Tally and Somnarium panels.

### Logistics v2 (logistics.py) - v2 hives

A v1 hive's belts, gullet and vaults are as they always were, and a gen-2 hive whose ledger is not set up - every one in
the game today - keeps them too, its belt lines swept where they lie (decks 2 and 3), its watch radius its reach + 30
where that is farther than 96 m. A v2 hive with its ledger (`economy.is_v2`) moves its goods for real, and nothing is
credited before it arrives:

* **Two kinds of goods.** The hive's products are counts in the ledger's stocks. The things taken from people are items
  in the **hoard** (`hive["vault_q"]`): each keeps its identity (`owner`, `from`), oldest first, at most 400 stacks
  (past that the oldest are lost). `store()` (what the hive takes from people, hauls, a v1 kind's delivery) puts into
  the hoard; the router banks the hive's own products among them as it sorts. Goods in a tray, on a belt, at a gullet or
  in a capsule are in transit: `logistics.pipeline(hive)` counts them for the Cantor; nobody can draw them.
* **Trays.** `logistics.put(hive, res, n, dev)` puts a product into the device's tray (`dev["tray"]`, at most what the
  kind's row `tray` allows of it; a full tray spills the rest, counted) and anything else into the bank (`economy.put`).
  Haem, ichor and gel go by vein straight into their banks. While torque >= 0.3 the belts carry every tray's whole units
  to its deck's gullet within the beat (riding the belt as items when the player watches and a belt runs beside the
  device); under 0.3 the belts stand and the trays wait for a Drone (`collect`), or empty themselves out of sight after
  2 game hours (a loom's 3).
* **Belts** run at (0.4 + 1.0 x torque) x (0.9 + 0.1 x rhythm) blocks a second and stand under torque 0.3.
* **Gullets**, one a deck. Deck 1's is in the Vault Hall: what reaches it is home. Decks 2 and 3 send their goods up the
  Spine in goods capsules while pneuma >= 0.3: one capsule in a deck's tube at a time, the next leaving when the last is
  up (8 or 14 clock s a ride), each with up to 4 crates of 6 units, 0.004 pneuma a crate once a Choir Lung is built
  (before that pneuma holds its founding value). Under 0.3 the crates wait and the Drones carry them by the stairs, a
  crate a trip (`haul` at the gullet, `arrive` at the Vault Hall); out of sight a Drone's round trip takes 2 game hours
  from deck 2, 3 from deck 3. A frame's gem lands on the belt beside it when the player watches; out of sight the belt
  carries it to the gullet (or it waits on a standing belt). The hive's own items left on a belt nobody watches are
  delivered.
* **The Vault Hall mirror.** Every 5 real s while the player is within 96 m of the vaults (and at once when a hoard item
  leaves by another hand), every vault chest is read against what was last written there (`tile["mir"]`), then the
  chests still as last written are written with their share of `VAULT_LAYOUT`: chest 0 the gems (by the mix the frames
  made) and geodes (large stones, `geode: 1`), 1 the plates, silk and the lumen cells above the care reserve, 2 the
  vials and flasks, 3 salt, resin, slates and bobbins, 4.. the hoard oldest first. A stock with a reserve shows only
  what lies above it and nothing while a care debt stands (lumen: the care reserve). No chest offers more than a
  non-care hand may take: the mirror runs at once when what may be taken of a stock falls under what its chest offers
  (the stock fell, a care debt on it stands, its reserve rose - more women in care; the reserves are worked out every
  tick while the player holds one of the hive's vaults open, and at the first tick of one just opened), when the hoard
  changes or when the chest the player holds open was changed, and a chest offering more of something than its share is
  written over - the open one too, its window sent again to the connection that holds it (otherwise the open chest is
  not written).
* **Looting it.** A chest that changed was looted or given to: what is missing is debited from the stock it showed - at
  once only what a non-care hand may take, the reserves being care's alone; what a take outran (a draw landing between
  the chest's write and the take's booking) is owed (`eco["logi"]["owed"]`, counted in `eco["stats"]["looted_short"]`)
  and paid out of the stock's free goods as they come (`eco["stats"]["looted_paid"]`) before that stock is offered
  again, so nothing is made from nothing - or from the hoard by identity, counted in `eco["stats"]["looted"]`, tagged to
  the player (the attribution tags), and the hive finds it: `alarm.raise_alarm(H, hive, "loot", 0.03, by=player,
  pos=chest)`, at most once in 30 real s, nothing in creative mode. What the player put in becomes the hive's (food into
  the gut's queue, its products into their stocks, the rest into the hoard). A vault broken open spilled what it showed:
  that is taken too. A chest record that is not one the mirror writes (a junk save) is taken as what the chest holds -
  nothing booked - and put right. Far from the Vault Hall nothing is read or written (one last reading as the player
  leaves). `Logistics.after_beat(hive)`, called right after a hive's beat, pays what is owed and writes a stale chest
  over at once, so no take made after it is outrun by that beat's draws (a take made before the beat and not booked yet
  still can be: it is owed).
* **The hoard's router** (`hoard_route`): food to `S["food"]`, tools to `S["tools"]`, medicine (bandages, splints,
  potions that heal and do not poison) to `S["medicine"]`, coins to the purse, the hive's own products (plates, silk,
  cells, stones) to their stocks; valuables - a stone taken from a person (it carries an owner or a "from") among them -
  stay as the Masks' lure bait (`take(hive, "bait", 1, why, out)`), everything else stays, sorted. Each routed thing is
  remembered by identity (`eco["stats"]["routed"]`, the last 64). A working Lexicon Well routes 10 a game hour; without
  one the Drones sort 3 a game hour out of sight.
* **The vault-read API**: `stock_items(hive, key)`, `take(hive, key, n, why, out=None)` (stocks above their reserve and
  never in a care debt; the commonest stones first; hoard things by identity), `put`, `hoard_add`, `hoard_route`,
  `collect`, `gullet_put`, `haul`, `arrive`, `pipeline`, `belt_speed`, `made_here`, `chest_rows`; `Logistics.beat(hive,
  now)`, `.mirror(hive)`, `.reconcile(hive)` (run by `Logistics.step` - a beat every clock second while watched, every
  10 out of sight; the mirror on its own 5-second pass) and `.after_beat(hive)`. The state is `hive["eco"]["logi"]`
  (saved with the hive; `owed` among it).

### The background (background.py) - v2 hives

A far or remote hive runs the same rules as a near one, in closed form, so the hive the player comes back to has lived
its days (its stocks, its machines, the women's bodies, their moves) and the tiers change how often and how much at
once, never what happens (tests/test_hollow_background.py: one hive along a game day and over 3 game days at 1, 20 and
120 s beats, and its care rules past the reserve at 20 s, 120 s and one-day steps). A game day caught up in one step
keeps every clock rule at its time and the care rules, but its power timeline is approximate (its power makers' turns at
most 12 in the step, the other devices in at most 3 steps, satisfaction and multipliers read once). Before its ledger
the beat lands its due moves at their ETAs (`background.ready`); the ledger's window takes the power makers' and the
cells' makers' turns at their times (`background.turn_steps`), so the cursor passes over them.

* **Tiers** (`background.tier(H, hive)`): near - the player within the hive's `bounds` + 60 blocks (horizontally; the
  decks below count); far - within 1,000 blocks; remote - beyond. A beat every ~1 real s near, 20 clock s far and 120
  clock s remote (`EVERY`; `due(H, hive, now, last)` for the manager's loop); the Cantor then decides every 30 / 40 /
  120 clock s. The ambient record runs near only (`ambient_on`); social life is full near, its background form far, off
  remote - rumours and plans frozen (`social_mode`).
* **The cursor** (`background.cursor`, the beat's devices at work): a round-robin slice of ceil(N x dtc / 20 s) devices
  in the order of their ids (`hive["_cur"]`) - about N/20 a near beat, all of them a far or remote beat. Each device is
  worked over its own time since `dev["wt"]` (at most a game day): the kind's `work`, then each occupant out of the
  world her kind's `bg` on her own clock (`dev["ws"]` when she arrived, left the world or waits for a move). A turn
  longer than 20 s of a device holding someone is worked in up to 3 steps (a remote beat: 3 x 40 s), so a kind's own
  decisions on her are taken at close to the near granularity. A failing woman mending in a Hush Cradle has her record
  read and written through the I/O queue. In a beat whose ledger took the stepped devices' turns the cursor passes over
  a power maker or a maker of cells (unless it is overdue). The economy's per-beat scope is held over the turn, so a
  kind's `economy.put` does not walk every device for the caps; a kind passes its own occupancy to `economy.made`
  (`background.occ_of(H, dev)`).
* **Pending moves** (`background.move(H, hive, nid, to, why, prio, fb)`; `hive["moves"]`, at most 64, one a captive):
  out of the world a move has legs (the router's where the hive has its graph, else 1 clock s a block walked and 30 s a
  deck crossed at the column), an ETA (their sum) and its target slot reserved (`dev["res"][slot] = nid`; nobody else's
  move gets it). It lands at the start of the first cursor at or after its ETA: her old place and her new one are worked
  to the ETA first, then `put_record` moves her (her old place released in the same step), her new place's clock for her
  starting at the ETA - her body's time is exact at every tier. In the world it is an order for a Keeper (a higher
  priority replaces a lower one). A woman who comes into the world before her move lands gets an order with the legs she
  has left, the slot still reserved for it. An order for a woman who has left the world becomes a pending move. A move
  never lands on a broken device, a slot someone else holds, or a dark deck: its fallback kinds, else it is dropped and
  she stays where she is. A move gone stale is dropped too - she was let go (out of the world no pending move takes a
  loose woman: the Keepers catch her, as in the world) or another hand moved her since it was planned. Only an adult
  woman who is the hive's captive is ever moved (`target_ok`); a failing one only to recovery or a passage. Saved moves
  are read leniently: junk in them (legs that are no legs, a time that is no number) is passed over or the move dropped,
  never an error that stops the beat.
* **The I/O queue** (`background.io`): record loads and writes from the background - at most 4 loads and 4 writes a hive
  a beat, shared by the moves that land and the queued operations (by priority, then age, a key once). The cap is the
  background's own share: the kinds' own `bg` hooks (the memory loom's and the echo's `_finish_record`, the Maw's
  intake, the skin vat's finish) and the v1 Cantor's out-of-world moves still read and write records directly.
  `io_moves(H, hive)` is the allocator's budget of moves out of the world a decision (at most 6: what the beats until
  the next decision can land).
* **The `moves` message** (`background.moves_msg(H, hive)`, for the manager to send): `{t: 'hollow', kind: 'moves',
  hive, list: [{nid, lk, legs: [{from, to, deck, t0, t1}]}]}` - the legs still to walk on the player's deck within 72 m
  of her, of the women out of the world (`lk`: her look from the index's cache); None when there are none. It is made
  for the browser to draw them as stand-ins walking their legs.
* `on_return(H, nid, now)` brings her clock out of the world up to now as she comes into the world (before the device's
  `catch_up`); `left_world(H, nid, now)` starts it again when she leaves it - and that clock is kept even when a landing
  works her device to an earlier time.

### The castes' minds (alien_mind.py, alien_actions.py, alien_lines.py)

An alien is an ordinary NPC record (units.py: a man's genome - the pattern its Mask is grown from - with
`d["species"] = "hollow"` and `d["hollow"]` = hive, caste, rank, desig, form, mask, drives, task, haul, variant, stats,
home) and decides as people do, in the shared brain (ai/brain.py: scored candidates, the habit network, hysteresis);
only its candidates are its own. Its runtime notes (`n.hv_rt`: wounds seen, the last alarm, its foe, timers) are never
saved. tests/test_hollow_aliens.py runs every caste at its work in a live world.

How it runs. `Brain.candidates` asks `hooks.brain` before anything human (only a Display Stand's field comes first), and
for one of the Hollow that is `alien_mind.candidates(brain, ctx, n, out, add, sch)` and nothing else: no need, fear,
emergency or leisure of a person is offered. `hooks.switch_ok`, the gate on `Brain.switch`, binds only the held, the
tethered and the crowned to their holds' own actions; an alien's switches pass. In the world it decides every 1.2-2.5
clock seconds (npcs.py `next_think`) and at once on an interrupt - "task" as it comes into the world, "alarm"
(`on_alarm`), "attacked" (a blow), "shed", a gunshot or a scream heard as by anyone - and its action steps every tick;
sight, hearing, light and line of sight are npcs.py's, as for anyone. At each decision `candidates` keeps the human
nerves numbed (`body.sensations` a `_Numb` list: no flinch, no running off screaming at a blow - `_wounds` sees what
hurt it), swaps a stock human group thought for one of its caste's (`_scrub`; a Mask keeps them), sorts what it sees
(`_look`), reads its wounds, runs the strip reflex and shuts doors left ajar (`shut_left`); then come the shared
candidates, its caste's (`_CASTE[caste]`) and what every one of them does. The brain weighs them as anyone's (the habit
factor, a little noise, a cooldown on an action that would not start); an action with `interruptible = False` (screech,
fight, subdue, lead and order, retreat, stalk, lure, crew) is never dropped for a better choice and gives way to an
interrupt only for a candidate scoring 1.5 or more.

Out of the world. The index flag `ax: "unit"` keeps them out of the generic activation pass and the town background
(`hooks.kept`): the manager brings them in itself (`_activation`, once a second: within `ACTIVE_R` 72 blocks of the
player, nearest first, up to `npcs.MAX_ACTIVE` 48 + `HIVE_EXTRA` 40) exactly where the index has them, and they leave
the world, as anyone, past 104 blocks. Out of it a unit has no mind. Each hive's beat (every clock second within 220
blocks of the player, every 20 beyond; `dtc` at most a game day) runs `cantor.advance` (the units of missions moved over
the land, above) and `alien_mind.bg_hive`: a unit at home is put back at its home cell if the index has it outside its
hive, and banks the mending it does there (`sm["hv_rest"]`, up to a game day); a Mask's face wears in town and is
regrown at home (the Mask, below); orders for captives out of the world are carried out at once (`_bg_orders`: the Maw's
intake, a pen, a device; a gallery stand's order dropped); a captive whose holder is out of the world rides with it and
is taken in once it is inside its hive - or, the holder dead, is loose where she lies (`_bg_carried`). Units on a
mission are cantor.py's, a ship's crew in flight ufo.py's. Back in the world (`on_activate`): the face as it wore away
(the index's `mask_i`), the banked mending (`alien_actions.mend`), the cloak 0, the runtime notes cleared, the nerves
numbed, and the brain told "task": its task is taken up at once.

Guards. A broken mind never takes the game down: `hooks.brain` wraps the candidates (`errors.report`, "the Hollow: an
alien's candidates"), the caste's own mind is wrapped again, and every `begin` and `step` of a `HollowAction` subclass
is wrapped as the class is defined (`_reported`: a broken begin refuses to start, a broken step fails the action - in
errors.log, not only swallowed - and the unit decides again; the doors seen to after each step likewise). A device
kind's extra goes through `alien_actions.call` (`(False, None)` and a report), a sibling module through `mod()` (None
while it is missing or broken: the castes fall back to the plain fixtures - a skin vat that only remasks, a vine whose
gel is simply there), a line through `line()` (None). The manager guards `on_activate`, `bg_hive` (and each Mask, the
orders and the carried within it), the Cantor's decisions and every mission.

The drives and the castes. `DRIVES` = acquire, strip, conceal, obey, aggress, preserve, explore, tend; `CASTES[caste]` =
(rank, form, the eight base drives, display name). Each unit's drives are its caste's +-0.12 (`units.drives_for`,
clamped to 0..1) and weigh its choices: acquire (taking a woman: a subdue, a stalk, a lure, asking twice), strip
(walking over to empty her pockets), conceal (the freeze on a stalk, how far a lure walks to be unseen), obey (the alarm, the
perimeter, the Cantor's orders), aggress (a blow answered, an intruder fought), preserve (home when gravely hurt),
explore (a Seeker's trip), tend (the machines, the stock, the pens, the hauling). The rank goes on the record
(`hollow.rank`) and to the browser (`alien.rank`: alien.js grows the cranium with it); the display name is the caste's
word in a true form's backstory (`"<desig>, a keeper of <hive>."`). The crews by hive size (`CREW`), the toughness
(`units.TOUGH`: every body part's hit points times it) and the kit (`units.KIT`: what a slain one drops):

| caste | rank | form | drives (a s c o ag p e t) | crew S/M/L | tough | carries | for |
|---|---|---|---|---|---|---|---|
| Cantor | 5 | true | .4 .5 .2 1 .5 .7 .2 .9 | 1/1/1 | 3.0 | sigil, 2 lumen cells | the hive's voice at its dais; a screech at any alarm |
| Mask | 3 | mask | .9 .3 1 .8 .2 .8 .6 .2 | 1/2/3 | 1.5 | bread, 20-80 coins | a stranger in a town, in a grown face: the lure |
| Pilot | 3 | true | .5 .5 .6 .9 .3 .8 .5 .3 | 1/1/2 | 1.6 | sigil, a lumen cell | waits by the pad; every ship flies with one |
| Seeker | 2 | true | .4 .5 .9 .8 .3 .9 1 .1 | 1/2/2 | 1.8 | lash | finds the towns |
| Reaper | 2 | true | 1 1 .7 .8 .7 .5 .4 .3 | 2/3/4 | 2.2 | lash, tether | raids by night; a ship's fetcher |
| Keeper | 2 | true | .5 1 .2 .9 .5 .6 .1 1 | 2/3/4 | 2.0 | sigil, tether, lash | the stock: the Cantor's orders, recapture, the pens fed |
| Wright | 2 | true | .2 .6 .2 .9 .2 .7 .3 1 | 1/2/2 | 1.6 | sigil, 2 chitin plates | the machines and the gallery |
| Sentinel | 1 | true | .3 .8 .3 1 1 .4 .1 .3 | 2/3/4 | 2.4 | lash | the walls, the gate, the pens |
| Drone | 1 | true | .1 1 .2 1 .1 .5 .1 .7 | 1/2/3 | 1.8 | - | carries to the vaults |

All are men's records, aged 24-46, never hungry or thirsty (`no_food`) and keeping no human night (`sched`); Reapers and
Sentinels are the strongest (strength 0.95). When a hive grows, every caste but the Sentinels is set at a rest niche,
its home (`hollow.home`), the Sentinels at spawn points. The Stalker is a Reaper grown with `variant: "stalker"` (one
Reaper in eight, `make_alien`) that cloaks as it stalks (the Reaper, below); the browser draws it darker, with a
shimmer. Below: what they all share, each caste in turn, and their words.

Sight, sorted. `_look` sorts its percepts the hive's way - women it may take (`spec`) and those lying senseless
(`down`), threats (armed, a guard or a soldier, the player), cover (anyone else), the hive's captives (`taken`; `loose`:
this hive's, held by no device, pen, tether, crown, beam or stand and with no order waiting for her) and intruders
(`intr`: the player, or anyone not a captive, inside the hive's bounds) - passing over its own kind (a `hollow` or a
`mask` percept) and anyone held, tethered, crowned or on a stand; the castes act on `intr`, `loose` and `down`. What
people see of it is on their percepts (`hooks.percept`, `alien_mind.percept`): a true form's `hollow` (its caste) and a
Stalker's `cloak`; a Mask's `mask` (its tell, 1 - the face's integrity) and `luring` (whom it is leading off). A
Stalker's cloak (`hooks.cloak_of`, 0..0.85) scales people's sight of it, and a witness's, by 1 - cloak (npcs.py), and
the town watch fails to make it out at all with a chance of 0.75 x cloak. A Mask's disguise is a real face (Appearance:
the browser's tell is 1 - 0.85 x its integrity); people see through it look by look - their suspicion of it,
`hw.susp[alien] = [s, t, seen, flags]`, is the town watch's (see "The town watch"), and a guard fighting it within 2.4 m
tears 0.03 of the face a look (`town_watch.TEAR_K`). The castes read that suspicion back (`alien_actions.suspicion`: a
lure counts it against her). A Mask seen leading a woman off adds a bounded cue to the suspicion's rate - 0.003, or
0.006 when she is the watcher's kin or liked over 0.4, on top of 0.004 for a Mask about a lure, never more than
`town_watch.LURE_CUE_MAX` 0.01: a cue among the others, never proof.

A foe. `_wounds` measures what it lost since its last look (each part's loss over its maximum; a Mask's face tears by as
much). Only a loss that came with a blow - the brain told "attacked" - makes the striker its foe (`rt["foe"]`,
`rt["hit_t"]`); a fall, or a bleed long after, makes none. For `FOE_FRESH` 14 clock seconds it answers with
`HollowFight` (1.5 + 0.8 aggress, +0.4 a Sentinel or a Reaper, -0.6 below half its health) while it has 0.35 of its
health or more and knows where the foe is within 24 blocks - never one of its own hive (no grudge in the press), never a
minor (`minor`: under 18, never one of the Hollow, never the player: the blow is shrugged off), never the player in
creative mode (see "Creative mode"). `HollowFight` is the ordinary fight, with the lash or claws (a Mask's is a man's; a
true form draws its weapon and says `choir_threat`); it refuses a minor as its target and ends the moment the target is
down - an intruder down is done with, a woman down is stock.

The alarm. `hive["alarm"]` (0..1) rises with a screech (+0.3), a captive freed from a device, a tether or a crown
(+0.35), an escape (+0.2), the death of one of the hive's people (+0.5), the dynamo jammed (+0.1), a chord broken
(+0.05), a frame halted (+0.05) and a hive block the player breaks (+0.25 a seal-door or bars, else +0.03; never in
creative mode), and falls by 1/600 a clock second at each beat. `alien_mind.on_alarm(H, hive, why, nid, by, pos)` -
"freed" (`manager.on_freed`, `holds._alarm`), "chord" (a voice taken out of the Choir Organ), "noise" (the jammed
dynamo, a broken hive block), "screech" (every screech) - gives every Sentinel, Keeper and Cantor in the world, and any
other unit within 30 blocks of the place, `rt["alarm"] = {why, nid, by, pos, t}` and an "alarm" interrupt; the place is
pos, else where the captive is, else where the culprit is. Out of the world nothing happens; in creative mode an alarm
the player raised reaches nobody. It is forgotten after `ALARM_FRESH` 60 clock seconds. Sentinels, Keepers, Reapers and
the Cantor answer it (below); the other castes let it pass. `HollowConverge` runs to a standable cell by the place (60 s
to get there) and looks about for 4 s; it carries `by` (the alarm's culprit, or the noise's source) only so that F4 can
end a run to the player's.

The screech. `HollowScreech` rears up in a fight stance for 1.6 s and screeches (`alien_actions.screech`): a noise
"screech" of level 1.0 (people hear it too), `fx hollow_screech`, a `choir_screech` line, the hive's alarm +0.3 and
`on_alarm("screech")` at the place it screeches about (else its own). A unit screeches at most every `SCREECH_EVERY` 25
clock seconds, and never within 10 of the hive's last (`hive["screech_t"]`): one alarm is heard.

Hurt. Below 0.3 of its health it makes for home to mend - `HollowRest` inside the walls (1.8 + preserve),
`HollowRetreat` outside (2.2 + preserve) - and below 0.22 lets a captive on its tether go (`untether`, "holder_hurt").
Inside and under 0.85 it rests (0.35 + 1.6 x what it lost): `HollowRest` stands at its own rest niche (its home, when
that is one; else the nearest) and mends by the niche (`dev_fixtures.rest`: a quarter of each part's hit points a game
hour, the bleeding, the blood), else by `alien_actions.mend` (0.6% of each part's maximum a clock second, the bleeding
and the pain going, the blood back); done at 0.97 of its health, or after 240 s.

By day. A true form in a town's streets by day (daylight 0.35 or more) - or at any hour once a lure's face is gone -
retreats home at 3.0, unless a ship set it down there to fetch someone; `HollowTravel` refuses a goal in a town by day
and gives up when day finds it on the way (`town_ok`). `HollowRetreat` runs home (a path, else straight over the land),
cannot be dropped, and gives up only when stuck or after 400 s.

Shed. `alien_mind.shed(H, n, why)` - through `alien_actions.shed` - takes a Mask's face off where it stands: the form
"true", integrity 0 (the index's `mask_i` too), `app_v` moved on (the browser rebuilds the look), `fx hollow_shed`, a
`mask_reveal` line, the hive's log, a "shed" interrupt; a Mask out on a mission turns for home (False: it wore no face).
It sheds when the face is spent - integrity 0 or less at its next look ("spent": worn away by blows or by days in
town) - or when a guard's grapple tears it through (`town_watch._tear`, at 0.02 or less: "torn"). From then on it is
what it is: its designation over its head, people's terror (the town watch), the retreat home.

Doors. The hive's seal-doors open for its own (`hooks.door_key`: one of them, a crowned thrall while the crown holds
her, the sigil's bearer). Every door a unit's way opens is shut again behind it - and locked again where it was locked,
the gate above all. A Mover shuts its own as it walks on, but one replaced mid-walk (a new way, a stretch steered, a
walk cut short) forgets them, and a new way forgets which were locked; so `HollowAction._doors` notes every door its
mover opened, after each step and at `stop` (`_ajar`: cell -> was locked, from the mover's `relock`), and `_shut` shuts
each once the unit is 1.6 m clear of it - never one its way still goes through, never on anyone in or right by the
doorway (`npcs.door_occupied`: `shut_door` answers "occupied"). A door with someone in it when the action ends goes to
the hive's runtime list (`ajar_left`), and every alien's next look tries those again (`shut_left`). A pen's door is
`lock_pen`'s: both halves, shut and locked, not on anyone in it.

Claims. Two units never go for the same thing: `claim`/`claimed` (`H._am_claims`, runtime only) on a woman (45 s), a
pen's feeding (120 s), a device's job (60 s), a loose item (30 s) - and only while the claimant is in the world.

Never. A woman is taken only if `target_ok` (alive, a woman, 18 or older): checked as it chooses her (`_look`, the
stalk's and the lure's choice, an intruder, a ship's fetch) and again at the deed (`stun` refuses anyone else, `take`,
`HollowSubdue._ok`, `HollowLead.begin`, the lure's turn before the sting, `holds.tether_on`). No blow is ever aimed at a
minor: none answered, none at an intruder child (the alarm only), and `HollowFight` refuses one. The strip takes items
and money, never clothing: `carries` overlooks garments (and the hive's own gel), `manager.strip` takes the pockets, the
held item and the purse, `loose_items` never lifts a garment, and the player's things are never taken. The lash stuns and
stops. Nothing sexual is said or thought: the persona clauses forbid flirting, courting, touching and talk of bodies
(and no rating rule is appended), a Mask turns courting aside (`MASK_DEFLECT`), and the tables are checked
(tests/test_hollow_lines.py).

What every one of them does, after its caste's mind. The strip reflex (`_reflex`, at every decision): a captive, or a
woman lying senseless, within arm's reach (`REACH` 1.6 m, 2 up or down) who carries anything loses all of it at once
(`manager.strip`: into its haul, `fx hollow_strip`, a true form's `choir_strip`, her mind told) - by a Mask only
where nobody would see (`watchers`, 15 m); its haul is put away whenever it passes a vault. A captive on its tether:
`HollowLead` (3.0), on to where she goes. A haul inside the walls: `HollowDeposit` (0.45 + 0.08 an item, at most +0.5).
A loose captive or a woman down within 7 m who still carries something: `HollowStrip` (0.6 + 0.6 strip; a Mask only
inside the walls). Inside: `HollowPost` at its home (0.18, 8-20 s, looking about); outside: `Idle` (0.12). A ship's
tasks (ufo.py) come before the rest (6.0, and nothing else is offered after them): "crew" or "ufo" - aboard,
`HollowCrew`, nothing of its own; "board" - `HollowBoard`, to the ship on its pad or in the field until the ship takes
it in; "fetch" - set down near a woman under a roof, in after her (`HollowSubdue` with `known`: it knows where she is; a
Keeper stings, a Reaper lashes) and out to the ship with her (`HollowLead` to `"ship:<id>"`), letting her go below 0.22
of its health; a ship gone or no longer waiting drops the task.

Moving. `HollowAction` is every action's base: the hive and the manager at hand, a Mask's `mask_label` (what people see
it doing - "taking a stroll", "talking with someone", "walking with someone"; a true form's label is never sent),
`route` by way of the hive's ramp when the goal is on its other level (`ramp_top`, `ramp_bottom`), and
`far_go`/`far_step`: a path where one can be found (4000 nodes), else straight over the land, hopping a block, 6-8 s at
a time.

The Cantor (one a hive). The hive's will is cantor.py's (above), every 30 clock seconds whether its Cantor is in the
world or not: its orders go to the Keepers, its missions to Seekers, Reapers, Masks and the ships. The body stands at
its dais (`HollowPost` "dais" at the nexus's stand, 30-70 s, 0.8) or walks the halls (the patrol points, 4-10 s, 0.25),
and speaks for the hive there (`HollowPost._dais`): when the player stands within 14 blocks and it saw them in the last
2 s, it looks at them and says a `choir_cantor` line, the dais's ring of glyphs lit for a while after
(`dev_fixtures.speak`: the nexus's `st.glyphs`), and speaks again 18-30 s on; never in creative mode. Every alarm but a
screech makes it screech (2.2) - a voice torn out of the Choir Organ among them - and so does an intruder in sight
within 20 blocks while the hive's alarm is under 0.6 (1.9). Its template answer is a `choir_cantor` line seven times in
ten. Dead: the hive's alarm +0.5, every Thrall Crown of its hive in the world slack (`holds.crown_off`, "cantor"), and
at the hive's next decision its first Keeper takes up the chord (`_succession`: caste cantor, rank 5; the hive's reach
-0.2); with no Keeper left the hive has no Cantor, and its reach sinks toward 0.1.

The Mask (a stranger: a man's name and face, a cover trade from `units.COVER`, a cover story, bread and 20-80 coins in
its pockets). Wearing its face it is a man to everyone: its name over its head, a plain activity (`mask_label`), a man's
menu (talk, give, compliment, insult, push, attack, thoughts, inventory, favourite), stopping to talk as a man does
(`hooks.wont_stop`), a man's fight. It says no choir-speech, empties nobody's pockets where it could be seen, and three
thoughts in four are its cover's (`mask_cover`). Its work is the lure mission (cantor.py sends a Mask whose face is
worth wearing, `mask_i` 0.5 or more): out - `HollowTravel` to a spot a fifth to half of the town's radius from its
middle, on the hive's side; work - inside 1.05 radii its face wears 0.12 a game day (`MASK_DAY`), and it walks among
them (`HollowMingle`, 0.7: a public spot, 10-30 s, a `mask_greet` or `mask_small_talk` to someone within 4 m every 25-60
s) and lures; back - home when the face is under 0.15, after three game days, or when the face is gone. Out of the world
the same mission is a roll (`LURE_P`) and the face wears as in town (home below 0.1).

The lure (`HollowLure`, 1.1 + 0.6 x acquire x her vulnerability). Only from 17 to 22 h (`LURE_EVENING`), never before
its `lure_next`, never in a town whose alert is over 0.75; she is a woman it may take, awake, out of doors, within 30 m,
in view or seen in the last 15 s, alone (nobody else who could see her within 12 m), not claimed, not one who refused it
in the last two game days; her vulnerability is 0.35 + 0.3 kind + 0.2 curious + 0.1 adventurous - 0.3 fear - 0.6 her
suspicion of it - 0.4 the town's alert (0.15 at least). It walks up to her (she stops to hear it out), greets her
(`mask_greet`) and tells a story fitted to her (`_fit`): someone she loves whom the hive holds (a profile in
`hive["lures"]`, read out of that captive by the Memory Loom) by name - `mask_lure_kin`, {kin} `"your daughter <name>"`
(mother, wife; else friend) - or, once the Echo Cistern has kept that one's voice, in it - `mask_lure_voice`, {rel}
"Mother" from a child, "Love" from a spouse, else her own name; else by her temper, `mask_lure_injured` (kind),
`mask_lure_curious` (curious, adventurous) or `mask_lure_trade` (greedy). The choice is hers (`willingness`): her
kindness, curiosity, trust and liking of it, the hour (+0.1 from 17 to 21 h, -0.15 from 23 to 5 h) and the story (the
hurt for the kind, the strange for the curious, a bargain for the greedy, kin +0.3 and +0.3 more in the stolen voice)
against her fear, the town's alert, its tell, her caution and anxiety and her suspicion of it (x 0.8) - less 0.15 each
time it asks. She says yes (`ACCEPT`; it says `mask_accept`) and follows it (`Follow`, 2.2 m, up to 480 s), or no
(`REFUSE`) - and with its acquire over 0.6, at a coin's toss, is asked once more (`mask_insist`). A refusal stands:
`mask_refused`, she is noted (`refused`, at most 16 kept), and it tries someone else the next evening (`lure_next`: the
next 17:00 at least six game hours off). With her it walks out past the town's edge on the hive's side (1.25-1.45
radii), waits when she lags (40 s at most), coaxes her on up to three times if she stops (`mask_insist`), and where
nobody could see them (within 16 + 10 x conceal metres) turns: `mask_slip`, she understands (`taken_lure_turn`,
captive_lines.py), it stings her (no blow), takes her (`how` "lure"), slings her on its tether and turns home with her.
Someone in sight: farther out, away from them, six tries; 360 s, then "not tonight". Its face coming away mid-lure ends
it, and she follows it no further.

The face. Worn by blows, by days in town and by a guard's grapple, a Mask's face under 0.5 - or gone - is regrown at
home. Where the skin vat grows faces itself (`dev_fixtures.start`: from a face the Memory Loom read out,
`hive["faces"]`, over a game day) a Wright starts it - or, with no Wright of the hive in the world, the Mask itself
after 20 s at the vat - and the Mask need not wait; where the vat is only a fixture the Mask waits at it (`HollowPost`
"vat", 60-120 s, 0.9) and is remasked after 75 s, or at once by a Wright's job (`units.remask`: a new name and face from
the same genome; `fx hollow_mask`). Out of the world the vat is started for it (`sm["vat"]`) - or, with no vat that
grows faces, it is remasked on its record after `VAT_BG` (a quarter of a game day). A face spent is shed (above). Its
template answers (`reply`, no language model) go by what was asked - `mask_greet`, `mask_name`, `mask_job`, `mask_where`
(where it is from), `mask_small_talk`, a `mask_slip` three times in ten once the face is under 0.35 - and, from
alien_mind's own lists, a polite no to anything like courting (`MASK_DEFLECT`: a flirt, a hug, a dance, a compliment),
to following (`MASK_FOLLOW`), an insult (`MASK_INSULT`), goodbye (`MASK_BYE`). Its persona clause has it conceal what it
is and answer as the man it pretends to be; it never flirts, courts or touches anyone.

The Pilot. Its body waits by the pad (`HollowPost` "pad", a standable cell within 3 of it, 20-45 s, 0.7). Every
harrow-ship flies with one: `launch` refuses without a free Pilot, and its crew is the Pilot and, for an abduction or a
raid, a fetcher (a Reaper, else a Keeper while another stays home); the Cantor sends a ship only at night, with reach
over 0.35 and a Pilot free. Crew in the world are told "board" and walk to the ship (ufo.py waits `BOARD_WAIT` 12 s for
them), aboard they are out of the world ("ufo"), and set ashore at home they are idle again. A woman lifted in the beam
is taken by the Pilot (`H.take(n, pilot, "ufo")`).

The Seeker. It finds the towns: the Cantor sends one out while the hive knows none (two at once) and now and then
afterwards (one at once, 1.5% a decision), toward the eighth of the compass the hive knows least, for 0.4-1.0 game days,
out for the first half. In the world `HollowSeek` (1.5 + 0.3 explore) walks the bearing in 40-block legs (turned up to
1.4 rad round a town by day, never within 8 blocks of the map's edge) and looks every 2.5 s: a town is the hive's
(`look_for_towns`, `learn_town` how "seeker") when its edge is within `SEE_TOWN` 300 blocks x the daylight (0.35 at
least) and a line from its eye reaches the town's roofs - through the blocks within 72 blocks of the town's middle, over
the land farther - whichever comes first. Someone free in view within 24 m: it stands still 2-4 s and bends its bearing;
home when its time is up. Out of the world `cantor.advance` walks it out at 1.1 blocks a clock second (at most 520 from
the hive) and it learns a town whose edge is within 190 blocks in a line of sight. At home it waits at the gate
(`HollowPost` "gate", 10-25 s, 0.25).

The Reaper. Raids: the Cantor sends one at night (six times in ten when no ship goes; `TAKE_GAP` 0.8-2.2 game days
between two takings). Out - by night `HollowTravel` at a run to the town's edge (1.05 radii, on the hive's side), by day
to a spot beyond its sight (1.45 radii) to wait for dark (`HollowPost` "lurk", 40 s); work - by night `HollowStalk`
(1.6 + 0.4 acquire), by day out of the streets and waiting, home after 0.6 of a game day without luck; back - home at a
run. `HollowStalk` prowls its stretch of the edge at 0.8 of its pace from dark spot to dark spot (the darkest of four a
short walk either way); every 0.6 s it looks for a woman in view within 40 m whom nobody else could see (`ALONE_R` 15 m;
not asleep, taken, held, tethered or on a stand, not claimed, not one it gave up on in the last 40 s) and follows her
from behind - a pace back along the way she faces, crouched within 10 m unless she runs - checking every 0.4 s that she
is still alone (else it lets her be) and freezing, crouched, 1.2-2.4 x (0.6 + conceal) s whenever anyone more than 2.5 m
off looks its way (`looked_at`, seeing it at least 0.35 - 0.2 x conceal); at 0.9 of the lash's reach (2.2 m) it lashes
her (`stun`, a real blow: `fx hollow_stun`, senseless 90-150 s), takes her (`how` "raid": a kidnapping for any witness),
slings her on its tether and turns the raid home, carrying her at 1.7 x its walking pace. Dawn ends the prowl; 600 s at
most. Out of the world the raid is a roll each night hour (`RAID_P` 0.10, less with the town's alert, more with the
hive's reach). At home, an intruder inside the walls: a woman it may take is lashed and taken to the Maw (1.5 + 0.5
acquire), anyone else but a child within 10 blocks fought (1.3 + 0.6 aggress); an alarm within 30 blocks answered (1.2);
else it walks the perimeter (`HollowPatrol`, 0.3). It is the ship's fetcher first (`ufo.FETCHERS`). The Stalker cloaks
only while it stalks: in the dark, keeping still or creeping unseen, its cloak thickens (0.25 a second still, 0.1
creeping, to 0.85); looked at, it holds what it has; moving fast, or by day, it thins 0.8 a second; a strike, the end of
the stalk and coming into the world clear it.

The Keeper. The Cantor's orders (`hive["orders"]`: who goes where) are its first work: `HollowOrder` (0.9 + 0.8 obey,
less with the distance, +0.4 to the Maw) takes the nearest captive with an order no other Keeper took up in the last
90 s, goes to her and gets her out of what holds her - out of her device (`Devices.release`, "transfer": no release
reaction), out of her pen (drawn out through its door from the bars, the door locked again once both are through), off
another's tether hand to hand (a Reaper's at the gate), or a sting if she is loose and running - puts her on its tether
(`choir_soothe` or `choir_assign`) and leads her (`HollowLead`) where the order says: a device (`choir_store` at a
berth, else `choir_assign` {device}), a pen (walked in - or put through the door from the bars where it will not take a
body - pushed to the back, the door locked), the Maw (`dev_maw.intake`, waiting its turn while it is busy) or a gallery
stand (`gallery.place`); a place full or gone is chosen again (her first station, else a pen). Its pace is what she
allows (`holds.drag_of`: 1.0 with the cord slack, down to 0.45 with her fighting it at its end); it waits when she is
more than the cord and 0.9 m behind, and reels her in at the end. Stopped while still fetching her, it frees the order
for another Keeper. A unit home with a captive leaves an order for the Maw and waits for a Keeper 25 s (2 s with none in
the world), then takes her itself. Recapture: an alarm for a freed captive sends it after her (2.0, a sting, then to a
pen with room - three a pen, `hollow.PEN_ROOM`, the one number the blueprint's `SLOTS["pen"]`, the hive's capacity (the
prefill and the Cantor's takings, `HollowManager.capacity_of`) and the Keepers all read - else a free station, else the
Maw), or to the place (1.4); any other alarm within 40
blocks (1.2); loose stock in sight in the hive or within 20 of it (1.4 + 0.4 tend) - the hive's book of her (its band) tells
it where she is in its halls. The pens fed: a pen whose people in the world are hungry (0.45 or more) and have no bowl
by them (`HollowFeed`, 0.55 + 0.5 tend + 2 x the hunger past 0.45): a bowl from the nearest Nutrient Vine (2 s at it,
`dev_vine.bowl`; dry pods, no bowl) set down inside through the bars. Between, a round among the stock (`HollowPost`
"stock" at an occupied device, 6-14 s, 0.35). A ship takes a Keeper as its fetcher when no Reaper is free.

The Wright. The machines. Its jobs (each device claimed 60 s; the best two offered, less with the distance), each 0.6 +
0.6 x tend times its weight: free a jammed dynamo (1.6; `dev_dynamo.unjam`, 5 s - only the hive restarts the wheel),
restart a halted Harvest Frame while the power is over 0.15 and its occupant's plasma deficit is under 0.5 (1.25;
`Kind.restart` - the device's own kind's, 4 s; a kind without a restart of its own is never restarted and nothing is
written into it; every hive-only lever (`restart`, `unjam`) refuses any hand but the hive's own, `devices.hive_hand`: a
unit of the hive, a Hollow in the world, or `"hive"` for a kind's own unseen work - never the player; the panel offers
`halt` alone), start a worn Mask's new face in the skin
vat (1.1, 10 s), crack a ripe cocoon's geodes (1.0; `Cocoon.ripe`, grown 0.95; `Cocoon.crack`, 6 s, the gems to the
vaults), empty a loom's tray (0.9; `dev_loom.collect`, 4 s, into its haul for a vault). It studies whoever is held on
one of the gallery's stands (0.4, 8-14 s: `gallery.study` adjusts the stand through the stand's own settings, and a
`choir_study` line) and looks a machine over (0.38, 5-10 s). Unseen - more than 80 blocks from the player - the devices
do a Wright's work themselves if the hive has one: a halted frame is restarted after three game hours
(`dev_frame.HALT_WAIT`), a fully grown cocoon cracked.

The Sentinel. The walls. An intruder inside them in its sight: first the screech (3.2, while the hive's alarm is under
0.95), then a woman it may take is lashed and taken to the Maw (`HollowSubdue` "intruder", 1.8 + 0.6 acquire), anyone
else but a child fought (1.7 + 0.8 aggress) - a child gets the alarm only. It hears, too: a noise inside the walls
(level 0.15 or more, not a screech or a voice) made by someone not of the hive nor its stock, or by the player, more
than 3 m off sends it to look (`HollowConverge`, 1.35) - never the player's in creative mode. An alarm: to the place
(1.55 + 0.2 obey). A captive loose inside within 18 m: a sting, and back (1.1). Otherwise it walks the perimeter
(`HollowPatrol`, 0.75 + 0.2 obey: the hive's patrol points in order from the nearest, either way round, three to six
legs with a 2-5 s look about at each, 240 s at most) or stands guard at a pen's door or the gate (`HollowPost` "guard",
15-40 s, 0.5).

The Drone. In the hive or within 6 blocks of it: an item lying loose (`loose_items`: at rest, not on a belt, not in a
pen, never a garment; claimed 30 s) is picked up (`HollowHaul`, 0.95 + 0.3 tend, less with the distance; up to six a
trip, the next within 5 m) and put away (`HollowDeposit`, 0.85 + 0.1 an item, at most +0.6: the nearest vault,
`manager.deposit` - the vaults or their queue); a loom's tray with parts in it is carried off (0.8 + 0.3 tend); another
unit at home and idle with goods has them taken off its hands (0.6). Between, it stands by the gullet or a vault
(`HollowPost` "belts", 8-18 s, 0.3).

Spoken to. A Mask stops and answers as a man (the language model with its persona clause, else `reply`). A true form
never stops for the player (`hooks.wont_stop`: "busy"): its menu does not open - it says the ordinary brush-off ("Not
now!", "Can't talk!") and the player is told it won't stop to talk - and a word to it gets the brush-off too. Its
thoughts can be read (its caste's own), F6's detail shows `hollow` (caste, designation, form, hive, task, mask, drives,
haul), and over its head stand its designation and its caste, in green. For the template engine `reply` still has a true
form's answer in the Choir's words (a `choir_cantor` line for the Cantor seven times in ten, `choir_threat` six times in
ten to an intruder in its hive, else `choir_study`, `choir_threat` or `choir_soothe`), and its persona clause has it
speak rarely and coldly, regard people as stock, never explain the hive, never flirt nor speak of affection or of
anyone's body.

The words (alien_lines.py). `LINES[key]` is a list of (plain, strong) pairs - or {category: pairs}, only for `rumour`,
by how much a town knows (unknown, rumour, known) - and `THOUGHTS` a list of thoughts for every caste and for
`mask_cover`. `pick(mgr, key, n, rng, cat, **fmt)` and `think(key, n, rng, **fmt)` are captive_lines.py's machinery
(`choose_line`, `fill`): a pair at random, its strong variant three times in four when `rating.mature(mgr)` (the 18+
notice accepted in the browser that joined, and Settings > Gameplay > Strong language, on by default), the names
filled - the caller's, then the speaker's own ({full}, {first}, {job}), then plain words (`NAMES`: {name} "her" - "love"
where a searcher or a reunion calls it out -, {kin} "your sister", {rel} "love", {device} "machine", {town} "the town",
{captor} "that thing", {full} "a friend", {first} "friend", {job} "traveller") - and never an exception; an unknown key
is "...". The castes speak through `alien_actions.line`/`speak` (None for "..." or a table not there; `say`, or `shout`
with a kind) and think through `thought_text`/`think` (its caste's thoughts; a Mask's three in four its cover's; {town}
where it stands). The keys the castes speak: a Mask's (`mask_greet`, `mask_small_talk`, `mask_where`, `mask_name`,
`mask_job`, `mask_lure_injured`, `mask_lure_curious`, `mask_lure_kin`, `mask_lure_voice`, `mask_lure_trade`,
`mask_accept`, `mask_refused`, `mask_insist`, `mask_slip`, `mask_reveal`) and the choir-speech of a true form
(`choir_acquire` as it takes, `choir_strip`, `choir_store`, `choir_soothe`, `choir_assign` {device}, `choir_study`,
`choir_threat`, `choir_screech` - written as the sound -, `choir_cantor`); `choir_pain` and `choir_death` are in the
table but nothing speaks them. The rest are the people's (`w_*`, `guard_alien`, `kin_*`, `rumour`, `curfew`: the town
watch's). Strong means a colder, more explicit indifference for the Hollow, swearing and rawer fear and fury for people,
never slurs; no line or thought is sexual - tests/test_hollow_lines.py checks every key, the pairs, the names and the
vocabulary, and `pick` and `think` in every case.

### Hooks into the rest of the game (hooks.py)

npcs.py: the activation pass and the background skip `ax`; `_update_npc_inner` hands the held to `Devices.update_held`
and the carried (a ship's beam, a Reaper's sling) to `HollowManager.carried`; `sync_record`'s pin; percepts
(`hollow`, `mask`, `cloak`, `held`, `held_by`, `taken`; a Stalker's cloak thins the sight itself and a witness's:
`cloak_of`) and `seen_by` -> `town_watch.perceived`; snapshots (`al`, `cst`,
`cloak`, `hold`, `lead`, `crown`, `band`, `mark`); names (a true form's designation); `wont_stop_for_player`; `has_key` (a
hive's seal-doors open to its own people and the sigil's bearer); the hive's goods are nobody's to pick up; deaths;
`capture` (a capsule frees her); the NPC menu (`free`, `device`, with `labels`) and `_player_action`; F6 `ufo_abduct`;
`detail` (`ufo`, `hollow`); the collar code accepts the Tow Tether (`COLLAR_KEYS`). brain.py: `hooks.brain` (the held,
the tethered, the crowned and every alien get only their own candidates) and `hooks.human` (the town watch's candidates,
a captive's in a pen; for someone under eighteen the watch's go through `hooks.minor_add` - a rescue at a device never,
nothing whose place - its `pos`, a search's last-seen place, where the one it is about is now - lies within a hive's
reach and `MINOR_PAD` past it (`hooks.hive_near`); sheltering, running away, hurrying home and a cry anywhere);
`switch` gated by `hooks.switch_ok`. situation.py: a locked cage in a hive is blamed on the hive, never the player
(`cage_blame`: inside the hive's reach + 16 m - 60 for a v1 hive); a woman out of a hive's cage reports it. social.py:
persona clauses and template replies for the Hollow and the people they hold (no rating rule - a captive on a stand of
the gallery gets the Hollow's clause, never the stand's own). society.py: a true form cries no alarm at a beast and
keeps no danger memory of one (a Mask does, as a man would). display.py: `enter_active(n, cell, by, cfg, how)` for an
NPC captor (the hive's gallery), and a captor no longer witnesses its own crime. interact.py: a device's panel on use; a
seal-door does not move without the sigil. travel.py: hive places and `hive:<id>` destinations. explorers.py: the
Hollow's people are never recruited. perception.py: the noise kinds `ufo`, `beam`, `chorus`, `screech`. life/npc.py: the
appearance hook. session.py: the subsystem, ship entities.

### Creative mode (F4): the player unseen

In creative mode the player is not there for the Hollow: no alien - true form or Mask, any caste, any hive - perceives,
hears, answers, blames, waits for, hides from or fights them. People are unchanged (they still see, hear and answer a
creative player), and survival is unchanged for everyone.

The two functions. `hollow.player_hidden(s, n=None)` (`__init__.py`) is true while `s.player.gamemode == "creative"` -
with `n`, only when `n` is one of the Hollow - and is read at the moment it matters: F4, a direct assignment and a
creative save loaded all count, nothing is set up on the toggle, and back in survival every gate opens at once (a
stand-in player without a `gamemode` reads as survival). `hooks.forget_player(mgr, n)` makes one alien let go of
everything it holds about the player: `lkp`, `aware`, `seen_last`, a look at them, `p_seen` and `watched_by`, their
percepts and noises, the engagement, a language-model answer still on its way, `combat` (the player's id becomes `True`:
in a fight, with nobody it knows), `hv_rt` `foe`/`hit_t` and an `alarm` they set off, and an action aimed at them
(finished: following them, a chase, a fight, a flight, a chain's `Leashed`) - a run to an alarm they raised or to their
footsteps among them (`alien_mind` gives each `HollowConverge` the alarm's `by`, or the noise's source, for this).
`Session._m_creative` calls it for every alien in the world the moment F4 goes on, `npcs._perceive` with each look while
the player is hidden (a direct assignment, a load, an alien that comes into the world later). Its memories, feelings and
relationship stay, and so do its place in the player's party and a collar on it (both only suspended, see below); back
in survival its next look sees the player again.

Where they are read. npcs.py: `_perceive` (the player is no target - no sight, glimpse, percept, `aware`, `lkp`, gaze,
company or impression - and no noise of theirs is heard: neither their own nor the louder door noise a door they move
makes for everyone, which is nobody's but carries `{"by": the player}` in its `data` - `on_door(..., by)` from
`interact._toggle_door`; people hear it and turn to it as before), `_watched` (no eyes of theirs felt), `known_pos`
(None for the player: fights, head turns, fear sources, the snapshot's `look` follow), `_feel` (no touch of theirs),
`hear_speech` (the nearest person answers instead), `witness` (no crime of theirs seen), `attack` (the blow lands -
damage is physical, and people still witness it - but is nobody's: no fear, no grudge, `combat = True`), `player_talk`
and its language-model `apply` (no word back, only the notice "X doesn't notice you."; F6's "command" too, by design),
`npc_interact` (the menu opens with `"unaware": true` - no greeting, no stopping - offering only the player's own tools,
`UNAWARE_ACTS`: read thoughts, inspect, favourite, attack, and a Display Stand's own Release and Field settings;
`web/js/panels.js` shows "X doesn't notice you." in place of the talk row), `_player_action` (nothing else gets through,
and no engagement), the engagement in `_update_npc_inner`, `release_capsule` and the admin teleport (`placed.by` and the
capsule memory name nobody), `follow_target` and the 1 Hz catch-up (in the party, it follows nobody: no `Follow`, and
never teleported after the player - it stays where it is, as a member told to wait), `_leash_step` and `_take_chain`
(on a chain, no `Leashed` - it knows no holder; the chain still pulls it along), `collar_tug`, `collar_hook` and
`collar_off` (the player's own doings with the chain move it - a yank, a hook, the collar coming off - but no feeling,
grudge, word, memory, report, flight or fight of them names the player: off, it goes on as it was). society.py
`separate` (it does not step aside from the player's body), interact.py (music leaves it cold; the party window's Wait
and Follow get "X doesn't notice you." and change nothing), travel.py `companions` (it does not come along on fast
travel: it stays, as one told to wait - unless on the chain in the player's hand, which drags it along) and
`_settle_companions` (dragged along on the chain, it puts the road down to nobody),
situation.py (the player is never its captor: a locked room outside a hive, a field or a set-down is blamed on nobody),
display_mind.py `_known` (held in a Display Stand's field, it never learns who set it there: no feeling, memory or harm
of the field names the player, and let down it says nothing to them, neither flees from nor fights them, reports nobody
and leaves `placed.by` naming nobody), display.py `release_record` (let go while out of the world: `placed.by`, the
memory and the harm name nobody) and `_set_down_plain` (the field never took it: set down by nobody), manager.py
`on_block_broken`, dev_maw.py `_twitch`. In the alien files: `_look` (neither a `person` nor a `weapon_aimed` percept of
the player is recorded), `_wounds` and `candidates` (never the player as its foe), the Sentinel's hearing, `on_alarm`,
`reply` (no intruder's threat), `watchers` and `looked_at` (the player is no witness: the Mask's strip reflex, a lure, a
Stalker's freeze and cloak), `HollowPost._dais` (the Cantor does not speak for the hive before them),
`HollowScreech.begin` and `HollowFight.start`/`step` (nothing starts or goes on against them).

The alarm. An alarm the player sets off never reaches the hive's minds (`alien_mind.on_alarm` returns at once for `by` =
the player: a captive freed, a jammed dynamo, a voice torn from the organ, a block broken), and a hive block the player
breaks raises no level. The level still moves with the hive's machines (a freed captive, a jammed dynamo, a halted frame
raise it as in survival); it points at nobody and decays.

What changes for the player. An alien in their party stays in it, but follows nobody while F4 is on (it stays where it
was, is not teleported after them and does not come along on fast travel); back in survival it follows them again, and
the 1 Hz catch-up brings it to them if it is far behind. A collar on it stays on and the chain in the player's hand (F4
neither takes it off nor lets go of it); yanked, hooked to a wall, dragged along on fast travel or freed of the collar
while F4 is on, it never learns by whom. F6's *Full control* command - the overseer's inner voice,
`{"t": "npc_admin", "id", "op": "command", "text"}` - does not reach one of the Hollow while F4 is on either, and that
is by design (the project owner decided it): `npcs._admin` hands the words to `player_talk`, whose gate answers exactly
as when the player talks to it - the notice "X doesn't notice you." (X its designation in its true form, the face's
first name on a Mask), and no answer, no stopping, no chat kept; only the passing surprise the op gives anyone ("a voice
in my head said: ...", 0.2, naming nobody) is felt, before the gate. An alien the player sets into a Display Stand is
held like anyone (the field's record names the player, so people who see it held still blame them); it perceives nothing
of the player and never learns who held it. J catches and sets down aliens as before.

### Persistence

`hollow.json`: `rolled`, `next_id`, `hives` (everything above, devices included), `ufos`, `towns` (the town watch),
`logi`, recent `events`. Blueprints are never saved (rebuilt from each hive's seed). Records keep `species`/`hollow`
(aliens) and `taken`/`ahold`/`crown`/`tether`/`med`/`was_taken` (captives); the index keeps `ax`, `taken`, `hcaste`,
`med`. `_heal` puts device records and index flags back in step after a load.

An old world keeps its v1 hives exactly (no `gen`): their device records gain `looks`, `proc`, `p`, `locks`, `sab` and
`g` only when first written; held women keep their places at load and none is rotated by it; an old `"scar"` reads as
faded (tests/test_hollow_saves.py, on the save of tests/data/save_v1/). A v2 hive also saves `grown`, `edits`,
`consoles`, and - once its ledger runs - `eco`, its pending moves (`hive["moves"]`), the cursor's place (`hive["_cur"]`)
and each device's clocks and reservations (`wt`, `ws`, `res`); the background's I/O queue is runtime only.

### Debugging

`GET /api/hollow/debug`: every hive (doctrine, size, power, reach, alarm, lumen, parts, people, devices and who is in
them, known towns, missions), the ships, recent events. `GET /api/hollow/hives`, `GET /api/hollow/ufos`.

`PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hive_plans.py SIZE [DOCTRINE] [SEED] [--full] [--out <path>]` draws a v2
hive's decks as ASCII plans, with a legend: as stamped today (a kind the game has no device for yet is an empty bay) or,
with `--full`, every planned device by a stand-in. It refuses a path inside any git working tree (exit 2).

### The device kinds (dev_*.py)

The registry knows 56: the fourteen of the first hives, the 33 of the factory and the nine of the Works - the eight machines
of its transport, which hold nobody and touch nobody, and the litters. Hives build and staff only the kinds
whose row says `live` (`kindspec.live`). A planned kind has its row, its block, its page and empty modules; a factory
hive's plan holds its places all the same (`plan["reserved"]`), and they stand there as empty, walkable bays. A kind's
package touches that kind's own files and nothing shared:

| file | what it holds |
|---|---|
| `sentient/hollow/kspec/<key>.py` | its row: what the kind is, holds, makes and uses |
| `sentient/hollow/dev_<key>.py` | the procedure and its hooks, its panel's `controls` |
| `sentient/hollow/klines/<key>.py` | her lines, thoughts and persona in it, the panel's words (not the Works' eight machines) |
| `tests/kinds/<key>.py` | its own checks (`checks(ctx)`) |
| `web/js/hollow/kind_<key>.js` | its model, light, sound and effects |
| `web/js/hollow/pose_<key>.js` | how a body is held in it (not the Tally Spindle, the Lull Censer, the Calling Carillon and the Works' eight machines: they hold nobody) |
| `docs/hollow-kinds/<key>.md` | its page |

The tables of this page that name every kind are written from the rows, between marks like the next line's. To change one,
change the row, run `PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_docs.py --out <directory outside the repository>` and
copy its `hollow.md` over this page; `--check` names the tables that are behind. Hives: how many a small / medium / large one
has, a range where the doctrine decides. A passing place is not counted as room for captives; a care kind mends.

<!-- tools/hollow_docs.py: kinds -->
| kind | machine | the Hollow's word | block | deck: halls | places | in a hive (S / M / L) | wanted most by | hives |
|---|---|---|---|---|---|---|---|---|
| `berth` | Transport Rack Berth | - | 472 carpet | 1: `racks` | 1 (care) | by room | transport | build it |
| `frame` | Harvest Frame | - | 473 carpet | 2: `sanguine` | 1 | 4 / 6-8 / 8-10 | harvest | build it |
| `cocoon` | Lithic Cocoon | - | 474 carpet | 3: `deep_rock` | 1 | 2 / 3-5 / 4-6 | harvest | build it |
| `loom` | Labor Loom | - | 475 stool | 3: `loom_hall` | 1 (crowned) | 3 / 4-6 / 6-8 | labor | build it |
| `memory` | Memory Loom | - | 476 chair | 1: `atelier` | 1 | 1 / 1-2 / 1-2 | archive | build it |
| `cradle` | Hush Cradle | - | 477 chain | 2: `recovery` | 1 (care) | 2 / 3 / 4 | - | build it |
| `organ` | Choir Organ alcove | - | 478 carpet | 2: `choir_crown` | 1 | 3 / 4-6 / 5-7 | choir | build it |
| `dynamo` | Lumen Dynamo | - | 479 cube | 3: `coil_hall` | 3 (crowned) | 1 / 1-2 / 1-2 | labor | build it |
| `maw` | Sorting Maw | - | 480 carpet | 0: `maw` | 1 (passing) | 1 / 1 / 1 | - | build it |
| `vine` | Nutrient Vine | - | 481 chain | 0, 1, 3: `courtyard`, `landing_d1`, `gut_annex` | none | 5 / 5 / 5 | - | build it |
| `echo` | Echo Cistern | - | 482 carpet | 1: `atelier` | 1 | 1 / 1 / 1 | archive | build it |
| `skinvat` | Skin Vat | - | 483 cube | 1: `atelier` | none | 1 / 1 / 1 | - | build it |
| `rest` | Rest Niche | - | 484 carpet | 0, 1, 2, 3: `quarters`, `keepers_hall`, `mending_hall`, `quarters_d3` | none | by room | - | build it |
| `nexus` | Cantor's Dais | - | 485 carpet | 2: `choir_crown` | none | 1 / 1 / 1 | - | build it |
| [`carousel`](hollow-kinds/carousel.md) | Grading Carousel | Ithaerek-Varr | 563 cube | 1: `hub` | 6 (passing) | 1 / 1 / 1 | transport | planned |
| [`tally`](hollow-kinds/tally.md) | Tally Spindle | Nyrouss-Esk | 564 cube | 1: `tally_room` | none | 1 / 1 / 1 | - | build it |
| [`shelfward`](hollow-kinds/shelfward.md) | Shelf Ward | Azoul-Oss | 565 carpet | 1: `shelf_s`, `shelf_n` | 10 | 2 / 4-6 / 6-8 | transport | planned |
| [`censer`](hollow-kinds/censer.md) | Lull Censer | Vohra-Iru | 566 cube | 1: `shelf_s`, `shelf_n`, `pens_d1` | none | 1 / 2-3 / 2-3 | - | build it |
| [`carillon`](hollow-kinds/carillon.md) | Calling Carillon | Vesirn-Ohm | 567 cube | 1: `bell_well` | none | 1 / 1 / 1 | - | build it |
| [`lavage`](hollow-kinds/lavage.md) | Lavage Colonnade | Sseithl-Rau | 568 carpet | 1: `lavage_lane`, `shelf_s` | 4 (passing) | 1 / 1 / 2 | - | planned |
| [`drover`](hollow-kinds/drover.md) | Drover's Ring | Zhouveth-Kael | 569 cube | 1: `paddock` | 6 (passing) | 1 / 1 / 1 | - | planned |
| [`consoler`](hollow-kinds/consoler.md) | Consoler | Nyrehhl-Nai | 570 stool | 1, 2: `hub`, `landing_d1`, `spoke1_w`, `intake`, `recovery` | 1 (passing) | 2 / 3-5 / 4-6 | choir | planned |
| [`mimic`](hollow-kinds/mimic.md) | Mimic Glass | Zheisk-Esk | 571 stool | 1: `atelier` | 1 | 1 / 1-2 / 2-3 | archive | planned |
| [`lexicon`](hollow-kinds/lexicon.md) | Lexicon Well | Ithaex-Venn | 572 chair | 1: `atelier` | 1 | 1 / 1 / 1 | archive | planned |
| [`ignition`](hollow-kinds/ignition.md) | Spark Gallery | Azaesh-Kael | 573 stool | 1: `flight_works` | 4 | 1 / 1 / 1-2 | transport | planned |
| [`lung`](hollow-kinds/lung.md) | Choir Lung | Azuul-Ohm | 574 chair | 1: `landing_d1` | 6 | 1 / 1 / 1 | transport, choir | planned |
| [`orrery`](hollow-kinds/orrery.md) | Haem Orrery | Morauveth-Ulm | 575 carpet | 2: `sanguine` | 1 | 1 / 2-4 / 3-5 | harvest | planned |
| [`spinneret`](hollow-kinds/spinneret.md) | Clot Spinneret | Thyssa-Kael | 576 carpet | 2: `mill_gallery`, `sanguine` | 1 | 1 / 2-3 / 2-3 | harvest | planned |
| [`thorn`](hollow-kinds/thorn.md) | Fever Thorn | Iraeth-Nai | 577 chair | 2: `warm_gallery` | 1 | 1 / 2-4 / 3-5 | harvest | planned |
| [`bellows`](hollow-kinds/bellows.md) | Ichor Bellows | Uloura-Seth | 578 carpet | 2: `lower_ward`, `sanguine` | 1 | 2 / 3-5 / 4-6 | harvest | planned |
| [`bloom`](hollow-kinds/bloom.md) | Root Bloom | Oruiranx-Arath | 579 carpet | 2: `root_hall`, `warm_gallery` | 1 | 1 / 1-2 / 2-3 | harvest | planned |
| [`orchard`](hollow-kinds/orchard.md) | Replenishment Orchard | Kaeul-Nai | 580 chair | 2: `recovery` | 6 (care) | 1 / 1-2 / 2-3 | - | planned |
| [`arbour`](hollow-kinds/arbour.md) | Mending Arbour | Thovaul-Ulm | 581 carpet | 2: `recovery` | 2 (care) | 1 / 1-2 / 2-3 | - | planned |
| [`inmost`](hollow-kinds/inmost.md) | Inmost Heart | Ithouveth-Ohm | 582 cube | 2: `landing_d2` | 1 | 1 / 1 / 1 | choir | build it |
| [`lattice`](hollow-kinds/lattice.md) | Reckoning Lattice | Kaeyrek-Tesh | 583 chair | 2: `cognition_vault` | 6 | 1 / 1 / 1 | archive | planned |
| [`murmur`](hollow-kinds/murmur.md) | Murmur Conduit | Arehhl-Iru | 584 stool | 2: `choir_crown` | 1 | 1 / 1-2 / 2-3 | choir | planned |
| [`galvanic`](hollow-kinds/galvanic.md) | Galvanic String | Khaessa-Iru | 585 stool | 3: `coil_hall` | 8 | 1 / 1-2 / 2-3 | labor | planned |
| [`stepmill`](hollow-kinds/stepmill.md) | Endless Stair | Voira-Esk | 586 cube | 3: `mill_hall` | 6 (crowned) | 1 / 1-2 / 1-2 | labor | planned |
| [`galley`](hollow-kinds/galley.md) | Galley | Kaeirax-Rau | 587 stool | 3: `galley_hall` | 8 (crowned) | 1 / 1 / 1-2 | labor | planned |
| [`yoke`](hollow-kinds/yoke.md) | Twin Yoke | Eshoul-Kael | 588 cube | 3: `well_hall` | 2 | 1 / 2-3 / 2-3 | labor | build it |
| [`palate`](hollow-kinds/palate.md) | Palate | Ulehhssa-Oss | 589 chair | 3: `landing_d3` | 1 | 1 / 2 / 3 | - | planned |
| [`somnarium`](hollow-kinds/somnarium.md) | Somnarium | Morahnn-Ithe | 590 carpet | 3: `night_ward` | 4 (care) | 2 / 3-4 / 5-6 | - | planned |
| [`mindseye`](hollow-kinds/mindseye.md) | Mind's-Eye Lathe | Vesisk-Ithe | 591 chair | 3: `wright_studio` | 1 | 1 / 1 / 1 | archive | planned |
| [`mirrorhands`](hollow-kinds/mirrorhands.md) | Mirror Hands | Thaesk-Venn | 592 stool | 3: `atelier_hands` | 1 | 1 / 1 / 1 | - | planned |
| [`throatway`](hollow-kinds/throatway.md) | Throatway Station | Kheissa-Tesh | 593 carpet | 0, 1, 2, 3: `courtyard`, `intake`, `hub`, `bell_well`, `landing_d2`, `recovery`, `sanguine`, `landing_d3`, `coil_hall` | 1 (passing) | 4 / 6-8 / 8-10 | - | planned |
| [`vigil`](hollow-kinds/vigil.md) | Vigil Lantern | Ithirn-Esk | 594 carpet | 0, 1, 2, 3: `courtyard`, `vestibule`, `spoke1_w`, `spoke1_s`, `spoke_d2_n`, `spoke_d2_e`, `spoke_d2_s`, `spoke_d2_w`, `spoke_d3_n`, `spoke_d3_e`, `spoke_d3_s`, `spoke_d3_w` | 1 | 6 / 10-14 / 14-18 | - | planned |
| [`ganglion`](hollow-kinds/ganglion.md) | Ganglion | Sseitesh-Esk | 595 stool | 1, 2, 3: `landing_d1`, `shelf_s`, `landing_d2`, `sanguine`, `landing_d3`, `galley_hall`, `coil_hall` | 1 | 3 / 3-5 / 5-7 | choir | planned |
| [`shunt`](hollow-kinds/shunt.md) | Shunt | Eshourn-Tesh | 993 cube | 1, 2, 3: `vault_hall`, `flight_works`, `intake`, `hub`, `shelf_n`, `shelf_s`, `racks`, `throat_d2`, `sanguine`, `recovery`, `warm_gallery`, `root_hall`, `throat_d3`, `loom_hall`, `coil_hall`, `well_hall`, `galley_hall`, `yard` | none | - | - | planned |
| [`hoist`](hollow-kinds/hoist.md) | Marrow Hoist | Ouraeth-Kael | 994 cube | 3: `yard` | none | - | - | planned |
| [`reacher`](hollow-kinds/reacher.md) | Reacher | Khaerak-Venn | 995 cube | 1, 3: `yard`, `loom_hall`, `flight_works` | none | - | - | planned |
| [`stacks`](hollow-kinds/stacks.md) | Ossuary Stacks | Azoureth-Oss | 996 cube | 3: `yard` | none | - | - | planned |
| [`decanter`](hollow-kinds/decanter.md) | Decanter | Morauhl-Ulm | 997 cube | 2, 3: `yard`, `sanguine`, `gut_annex` | none | - | - | planned |
| [`sorter`](hollow-kinds/sorter.md) | Sorting Crown | Ithaersk-Varr | 998 cube | 3: `yard` | none | - | - | planned |
| [`packer`](hollow-kinds/packer.md) | Packer | Zhoukaer-Rau | 999 cube | 3: `yard` | none | - | - | planned |
| [`press`](hollow-kinds/press.md) | Husk Press | Vouraek-Seth | 1000 cube | 3: `loom_hall`, `wright_studio` | none | - | - | planned |
| [`litter`](hollow-kinds/litter.md) | Litter | Kheirael-Nai | 1001 carpet | 1, 2, 3: `vault_hall`, `flight_works`, `intake`, `hub`, `shelf_n`, `shelf_s`, `throat_d2`, `recovery`, `throat_d3`, `yard` | 1 (passing) | - | - | planned |
<!-- /kinds -->

What each draws, makes and uses in a factory hive (`kindspec.field(kind, name, 2)`; economy.py reads it), by the game hour. A
kind's page says what its rates are counted by - a place, a device, a session. A name without a number is needed or given,
at no rate of its own. Power: what each place at work draws, and what the device draws idle or not; heat: the warmth it
needs. Let go: the order in which a deck that runs short lets its machines go, 1 first, 5 (care) last, a dash never.

<!-- tools/hollow_docs.py: economy -->
| kind | power | let go | heat | makes | uses | keeps | its rate moves with |
|---|---|---|---|---|---|---|---|
| `berth` | 0.01 | 5 | - | - | - | - | - |
| `frame` | 0.02 | 3 | - | gems 1, lumen 1 | - | - | rhythm, perfusion, calm, anatomy |
| `cocoon` | 0.005 | 3 | 0.02 | geodes 0.05 | - | - | perfusion, heat |
| `loom` | 0.005 | 3 | - | plates 0.5, silk 0.3, lumen 0.2 | crowns | a tray of plates 4, silk 4, lumen 4 | rhythm, tone, hands, grip |
| `memory` | 0.03 | 1 | - | known 1, known_places 1, lures 1, faces 1 | - | - | - |
| `cradle` | 0.005 | 5 | 0.004 | resin 0.02 | - | a tray of resin 4 | perfusion, hands |
| `organ` | - | 3 | - | reach 0.15 | - | - | perfusion |
| `dynamo` | - | - | - | power 0.35, heat 0.04 | crowns | - | tone, grip |
| `maw` | 0.01 | 2 | - | - | - | - | - |
| `vine` | - | - | 0.01 | gel 0.35 | water 0.05 | room for gel 4 | perfusion, heat |
| `echo` | 0.01 | 1 | - | voices 1 | - | - | - |
| `skinvat` | 0.01 idle | 1 | 0.02 | - | faces 0.04, lumen 0.04 | - | heat |
| `rest` | - | - | 0.01 | - | ichor 10 | - | heat |
| `nexus` | - | - | - | - | - | - | - |
| [`carousel`](hollow-kinds/carousel.md) | 0.01 | 2 | - | ledger 1, grade 1, census 1, towndust 0.2, reflex 0.04, anatomy 0.06 | torque 0.3 | a tray of census 12 | rhythm |
| [`tally`](hollow-kinds/tally.md) | 0.005 idle | 2 | - | census 1 | - | a tray of census 12 | - |
| [`shelfward`](hollow-kinds/shelfward.md) | 0.001 | 4 | 0.002 | mainspring 0.004 | sap 0.002 | - | - |
| [`censer`](hollow-kinds/censer.md) | 0.005 idle | 2 | - | calm 0.3 | resin | room for resin 6; a tray of resin 4 | - |
| [`carillon`](hollow-kinds/carillon.md) | 0.005 idle | 2 | - | - | sap 0.002 | - | - |
| [`lavage`](hollow-kinds/lavage.md) | 0.004 | 2 | 0.01 | - | torque 0.3 | - | - |
| [`drover`](hollow-kinds/drover.md) | 0.002 | 2 | - | - | torque 0.3 | - | - |
| [`consoler`](hollow-kinds/consoler.md) | 0.005 | 1 | 0.005 | calm 0.05 | voices | a tray of voices 1 | - |
| [`mimic`](hollow-kinds/mimic.md) | 0.01 | 1 | - | mimic 0.06 | lexicon | a tray of mimic 1 | - |
| [`lexicon`](hollow-kinds/lexicon.md) | 0.01 | 1 | - | lexicon 0.08, food, tools, medicine, money | hoard 10 | - | - |
| [`ignition`](hollow-kinds/ignition.md) | 0.01 | 2 | - | charge 0.125 | torque 0.3 | - | rhythm |
| [`lung`](hollow-kinds/lung.md) | 0.004 + 0.004 idle | 4 | - | pneuma 0.042, rhythm 0.1 | water 0.05 | - | perfusion |
| [`orrery`](hollow-kinds/orrery.md) | 0.02 | 3 | 0.01 | haem 0.58 | salt 0.01 | room for haem 6; a tray of haem 3 | rhythm, perfusion, calm, anatomy |
| [`spinneret`](hollow-kinds/spinneret.md) | 0.01 | 3 | - | clotsilk 0.667 | ichor 13.3 | room for clotsilk 8; a tray of clotsilk 6 | rhythm, anatomy |
| [`thorn`](hollow-kinds/thorn.md) | 0.01 | 3 | - | serum 1, heat 0.05 | towndust 0.25 | room for serum 6; a tray of serum 12 | rhythm, anatomy |
| [`bellows`](hollow-kinds/bellows.md) | 0.005 | 3 | 0.005 | ichor 35, lumen 0.23 | water 0.04 | room for ichor 300; a tray of ichor 6 | rhythm, perfusion, anatomy |
| [`bloom`](hollow-kinds/bloom.md) | 0.02 | 3 | 0.02 | bloom 1 | ichor 60 | room for bloom 3; a tray of bloom 3 | perfusion, heat, anatomy |
| [`orchard`](hollow-kinds/orchard.md) | 0.005 + 0.004 idle | 5 | 0.004 | - | gel 0.05, salt 0.005, water 0.1, haem 1 | a tray of gel 6 | - |
| [`arbour`](hollow-kinds/arbour.md) | 0.005 | 5 | 0.01 | medicine 0.02 | geodes 1, clotsilk 1, ichor 10, medicine 1 | a tray of medicine 2, clotsilk 4 | hands |
| [`inmost`](hollow-kinds/inmost.md) | 0.02 | 4 | - | flow 1, temper 0.5, lumen 0.125 | - | a tray of lumen 1 | perfusion, calm |
| [`lattice`](hollow-kinds/lattice.md) | 0.005 + 0.005 idle | 1 | - | reckon 0.05 | known, known_places | - | rhythm |
| [`murmur`](hollow-kinds/murmur.md) | 0.005 | 1 | - | calm 0.4 | - | - | - |
| [`galvanic`](hollow-kinds/galvanic.md) | - | - | - | power 0.075, heat 0.05, lumen | salt 0.02, water 0.1, charge 0.2 | room for lumen 20 | rhythm, grip |
| [`stepmill`](hollow-kinds/stepmill.md) | 0.005 | 4 | - | torque 0.15, heat 0.04 | crowns | - | rhythm, tone, grip |
| [`galley`](hollow-kinds/galley.md) | 0.005 | 4 | - | sap 0.055, heat 0.04 | crowns | - | rhythm, tone, grip |
| [`yoke`](hollow-kinds/yoke.md) | - | - | - | water 8, heat 0.08 | - | room for water 20 | rhythm |
| [`palate`](hollow-kinds/palate.md) | 0.005 | 2 | - | gel 0.16, salt 0.03, gel_q 0.02, home 0.05 | food 4, water 0.05 | room for salt 6, gel 10; a tray of gel 4, salt 10 | heat |
| [`somnarium`](hollow-kinds/somnarium.md) | 0.005 | 5 | 0.004 | - | - | - | - |
| [`mindseye`](hollow-kinds/mindseye.md) | 0.02 | 1 | - | designs 0.15 | tools 1 | room for designs 3; a tray of designs 1 | rhythm |
| [`mirrorhands`](hollow-kinds/mirrorhands.md) | 0.01 | 1 | - | hands 0.25 | - | a tray of hands 1 | - |
| [`throatway`](hollow-kinds/throatway.md) | 0.002 idle | 4 | - | - | pneuma 0.02, sap 0.001, plates 0.025 | - | - |
| [`vigil`](hollow-kinds/vigil.md) | - | - | 0.002 | light 1, seen 0.1, lumen 0.125 | water 0.005 | a tray of lumen 1 | - |
| [`ganglion`](hollow-kinds/ganglion.md) | 0.01 | 3 | - | nerve 1 | - | - | - |
| [`shunt`](hollow-kinds/shunt.md) | 0.001 idle | 4 | - | - | - | - | - |
| [`hoist`](hollow-kinds/hoist.md) | 0.003 idle | 3 | - | - | torque 0.3 | - | - |
| [`reacher`](hollow-kinds/reacher.md) | 0.004 idle | 2 | - | - | torque 0.3 | - | - |
| [`stacks`](hollow-kinds/stacks.md) | 0.002 idle | 2 | - | - | torque 0.3 | - | - |
| [`decanter`](hollow-kinds/decanter.md) | 0.004 idle | 3 | - | - | - | a tray of haem 6, ichor 6, serum 6, gel 6 | - |
| [`sorter`](hollow-kinds/sorter.md) | 0.004 idle | 2 | - | - | torque 0.3, nerve 0.3 | - | - |
| [`packer`](hollow-kinds/packer.md) | - | - | - | - | lumen 0.02 | - | - |
| [`press`](hollow-kinds/press.md) | 0.002 idle | 2 | - | plates 0.2 | resin 0.3, torque 0.3 | a tray of plates 4 | rhythm |
| [`litter`](hollow-kinds/litter.md) | 0.001 idle | 5 | - | - | - | - | - |
<!-- /economy -->

What the hive's people do at a kind, opened by the row's rule and taken by whoever of those castes is free. Where nobody is
near to see it, it is done after the last column's hours. Repairing a fault and regrowing a broken device come to every
kind of a factory hive by themselves, and a Wright's service to one with dials or a lever of sabotage
(`kindspec.GENERIC_CHORES`). (factory): in a factory hive only.

<!-- tools/hollow_docs.py: chores -->
| kind | job | who | takes | opens when | with | unseen, done after |
|---|---|---|---|---|---|---|
| `berth` | `restart` (factory) | wright | 4 s | `dev.st.on == False and dev.proc.stopped and hive.band <= 1` | - | 3 h |
| `frame` | `restart` | wright | 4 s | `dev.st.on == False and dev.occ >= 1 and hive.power > 0.15 and med.plasma < 0.5` | - | 3 h |
| `cocoon` | `crack` | wright | 6 s | `dev.st.grow >= 0.95` | - | 2 h |
| `cocoon` | `restart` (factory) | wright | 4 s | `dev.st.on == False and dev.proc.stopped and hive.band <= 1` | - | 3 h |
| `loom` | `collect` | wright or drone | 4 s | `dev.st.tray > 0` | - | 3 h |
| `loom` | `crown` (factory) | wright | 10 s | `hive.stock.crowns < 2` | silk 3, lumen 1 | 2 h |
| `loom` | `unjam` (factory) | wright | 5 s | `dev.jam` | - | 2 h |
| `cradle` | `scrape` (factory) | wright | 4 s | `dev.tray.resin >= 1` | - | 2 h |
| `organ` | `unjam` (factory) | wright | 5 s | `dev.jam` | - | 2 h |
| `dynamo` | `unjam` | wright | 5 s | `dev.st.jam` | - | 2 h |
| `maw` | `unjam` (factory) | wright | 5 s | `dev.jam` | - | 2 h |
| `skinvat` | `skin` | wright | 10 s | `hive.faces > 0 and not dev.mask` | - | never |
| `rest` | `restart` (factory) | wright | 4 s | `dev.st.on == False and dev.proc.stopped and hive.band <= 1` | - | 3 h |
| `nexus` | `wall` (factory) | wright | 8 s | `hive.walls > 0` | plates 1 | 2 h |
| [`tally`](hollow-kinds/tally.md) | `read` | keeper | 5 s | `dev.proc.due > 0` | - | 0.5 h |
| [`tally`](hollow-kinds/tally.md) | `collect` | drone | 4 s | `dev.tray.census >= 8` | - | 6 h |
| [`censer`](hollow-kinds/censer.md) | `refill` | wright | 6 s | `dev.st.ch < 0.25 and not dev.broken` | resin 1 | 1 h |
| [`censer`](hollow-kinds/censer.md) | `restart` | wright | 4 s | `dev.st.on == False and not dev.broken` | - | 3 h |
| [`censer`](hollow-kinds/censer.md) | `breathe` | keeper | 4 s | `dev.st.dq >= 0.6 and dev.proc.pull` | - | 0.5 h |
| [`carillon`](hollow-kinds/carillon.md) | `restart` | wright | 4 s | `dev.st.on == False and not dev.broken` | - | 3 h |
| [`carillon`](hollow-kinds/carillon.md) | `tune` | wright | 5 s | `dev.st.muf > 0 and not dev.broken` | - | 6 h |
| [`inmost`](hollow-kinds/inmost.md) | `keep` | keeper | 6 s | `dev.proc.unkept_h >= 4.0 and dev.occ >= 1` | gel 0.2 | 1 h |
| [`inmost`](hollow-kinds/inmost.md) | `bleed` | wright | 6 s | `dev.st.bleed >= 1` | - | 1 h |
| [`inmost`](hollow-kinds/inmost.md) | `restart` | wright | 5 s | `dev.proc.halt == 1 and dev.occ >= 1` | - | 0.5 h |
| [`yoke`](hollow-kinds/yoke.md) | `restart` | wright | 5 s | `a n 'y'` | - | 2 h |
<!-- /chores -->

What the kinds of the first hives do:

Rates are per game hour and applied in closed form (or sub-steps), so a day-long background step equals a day of
one-second steps. `med_drift` kinds (berth, frame, cocoon, cradle) move `med` themselves; for everyone else the hive's
beat lets the drain, the strain, the hoarseness and the hush fade (`dev_cradle.drift`: plasma -0.25, strain -0.2, hoarse
-0.2, hush -0.15, bone +0.05 a game day). Blood out of the world runs on a clock in `med` (`bl` the loss at `bl_t`, `bmax`,
`mt` the last write, `draw` ml drawn while away), settled when she comes back (`dev_cradle.settle`). `Body.bone`
(0.6..1, life/body.py) makes a fracture likelier (`dmg > 0.35*max*bone`, chance `min(0.95, 0.55/bone)`) and recovers
0.05 a game day.

| kind | what it does (events for her mind) |
|---|---|
| berth | stasis (no body tick); consciousness drifts to 0.55; below power 0.15 the mist thins and she wakes inside (`wake`); out of the world nothing changes |
| frame | plasmapheresis at 5 ml/s (x1.2 harvest), slowing past 0.2 blood loss and stopping at 0.32 (it never kills), half rate below consciousness 0.8, none below 0.3 or below power 0.1; a session draws up to 800 ml, `med.plasma` += 1.7 ml/(0.55 blood_max) (a session ends near 0.6, the Cantor rotates at 0.55); the gland holds 350 ml of her blood while it runs (rinsed back at a session's end, on halt, at a power failure, on a transfer); a gem per 250 ml (quartz commonly, diamond 1-3%) down the chute onto the belt (`logistics.drop_on_line`), lumen +1; `tingle`, `dizzy` (>0.18 loss), `cold` (>0.25), `faint`, `gem`. Panel: `halt` only; the hive's Wright restarts (`Frame.restart`) |
| cocoon | `med.bone` -0.03/h to 0.6; hypercalcaemia (nausea, thirst, energy); geodes grow over 48 held hours (`st.grow`, `st.cr`); `dev_cocoon.ripe(dev)` / `Cocoon.ripe` (fully grown, `grow` >= 0.95: a Wright waits for it); `Cocoon.crack(H, hive, dev, by)` (a Wright: 1-4 large gems by growth, from 0.5, to the vaults; `crack`); cut out, ripe geodes drop; holds without power |
| cradle | sedation 0.7 (0.95 for 40 s if she is frantic: `wake` after); hush +0.04/h; plasma, strain, hoarse fall three times faster; energy back; wounds mend faster; bone +0.01/h; on leaving, groggy (sedation 0.5 for 1-2 min); back to work in about 14 game hours |
| loom | a crowned worker, fed at her place from the Nutrient Vine (the safety layer's fed workers); a part an hour (neural silk, chitin plate, lumen cell) into a tray of 4, to the vaults when full or every 3 h (`dev_loom.collect` for a Drone); strain +0.05/h, forearm pain, energy -0.04/h; `work`, `slump`, `pulse` (when her mind sets `ah["resist"]` the crown punishes) |
| memory | a session of a game hour (slower while her mind sets `ah["shield"]`): her home town at 0.15 (`H.learn_town`), the places she knows (and an explorer's guild map) at 0.40, lure profiles of her women kin and friends at 0.65 (`hive["lures"]`), a face at 0.85 (`hive["faces"]`); `taken["read"]`; afterwards memory gaps (each name back within one to three game days, never past five: `gaps_now`) and a moment's daze (`ah["dazed"]`) - its filaments rest on her hair: no needle, no nosebleed, no headache; `taken_home`, `taken_map`, `taken_kin`, `taken_face`, `shield`, `read` |
| organ | hoarse +0.06/h, thirst, neck pain; the chord every 20 s near the player (noise `chorus`, fx `hollow_chord`); her mind's `ah["break"]` breaks it (`brk`, alarm); freeing an alcove: the Cantor screeches (`alien_mind.on_alarm("chord")`); `hum`, `breathless`, `break` |
| dynamo | crowned walkers, fed at their places from the Nutrient Vine; spin 0.25 rad/s per walker on her feet (power 0.35 each, counted by spin); strain +0.07/h, energy -0.06/h, foot pain; collapse below energy 0.08 (`ah["spent"]`), walks again at 0.35; panel `jam` (alarm, a bang); `dev_dynamo.unjam` is the hive's; `walk`, `stumble`, `collapse` |
| maw | `dev_maw.intake(H, hive, dev, n, by)`: search / scan / band - her pockets emptied into its tray ("What it took from her pockets"; a Keeper's hands empty them, her clothes stay hers) and the scan at 2 s, a removable band of black chitin closed round her left wrist at 4 s (`med.band`, `taken.band`: `dev_maw.band_record`; painless - it touches her hands only, at 0.2 or less; an older glyph gives way to it), through at 6 s to her first station (or out with an order for a pen); out of the world the same band on her record; the player under the arch: its ribs twitch; `search`, `band`, `through` |
| echo | seated upright under the bell, a resonator plate at the side of her jaw (its only touch: head pressure 0.1); a forced line every 30 s (her kin's names); her voice kept after a game hour (slower while `ah["silence"]`): `med.voice`, `taken["voice"]`, every lure profile of her kin `voice: true`; `speak`, `silence`, `voice` |
| vine | pods refill over 2 h; `dev_vine.serve(H, hive, dev, n)` (a meal at the basin), `dev_vine.bowl(H, hive, dev)` (a bowl of gel for a pen) |
| skinvat | holds nobody; `dev_fixtures.start(H, hive, dev, mask)` grows a Mask a new face over a game day (uses `hive["faces"]`) |
| rest | holds no captive; `dev_fixtures.rest(H, n, dtc)` mends an alien at a niche |
| nexus | holds nobody; `dev_fixtures.speak(H, hive, dev, on)` lights the Cantor's dais |

The gallery (gallery.py): the hive's NPC Display Stands with its own taste (still and neutral postures, a slow turn or a
sway, violet, green or cold-white fields, a veil, scan lines) varied stand by stand, cleaned by the stand's own rules;
`stock` leaves orders for Keepers to bring rested women to empty stands, `place` puts one in (`displays.enter_active`),
`study` lets a Wright adjust a stand through the same settings the player's panel uses; a woman on a stand has `taken`
stage `gallery` (not counted against the hive's device capacity).

**The Hollow's captives on Display Stands** (sim/display.py `hive_of`): a stand holding one of the Hollow's captives
(`taken`) - in a hive's gallery, inside its extent or anywhere else - is the hive's study while she is theirs. There the
player's panel - settings, presets, reset - moves only the field's look (`display_cfg.FIELD_KEYS`: color, field, glow,
veil, pulse, sparks, hum, scan, light) and Release; the Motion and Restraint keys are refused with a word why ("The hive
keeps her pose: ...") and the panel is sent the stand's settings as they are held (its `display_open` and
`display_state` carry `hive: {why, keys, env}`). Whoever sets them - a Wright's `study`, an older save's tile, or nobody
(a stand that becomes the hive's while she is held there, looked at every second) - the pose stays in the gallery's
neutral envelope (`display_cfg.hive_clamp`: arm <= 0.2, leg <= 0.08, hip 0-8, tilt 0, slack >= 0.5, no waist band, the
shock off: upright, arms low, legs together, the cuffs never tight, no strain, no jolt) and her body follows. Nobody
under eighteen is sent to such a stand, nor to any stand in a hive's extent or gallery whoever is in it (`hive_place`,
`minors_barred`: no rescue, no curious closer look). Every other stand - empty, or with anyone else in it, wherever it
stands - is the owner's Display Stand as it always was.

### The captive's mind (captive_mind.py)

Once a second (`tick`) the mind scores every mode of her device's kind (`KIND_MODES`) from her feelings, her body (pain,
energy, sedation, blood loss, `med`), her temperament (tags, courage, willpower, self-control), how long she has been
held and who is about (aliens by caste and by whether what they are doing names her; kin and women of her town among the
captives; a human from outside: hope, a plea, a call for help); a mode holds 6-20 s and wears out unless it still clearly
leads; the device's events (`gem`, `faint`, `wake`, `taken_home`, `band`, `pulse`...) force their modes. `rt["mode"]` is the
snapshot's `hold.m` (docs names only), `sg`/`sa`/`ey` follow the body. Her will is written into the hold for the device to
read: `ah["resist"]` (the loom and the wheel: the crown punishes), `ah["shield"]` (the Memory Loom reads slower),
`ah["break"]` (the Choir Organ's chord breaks), `ah["silence"]` (the Echo Cistern keeps her voice slower). Lines come from
captive_lines.py, spaced (a full hall murmurs, it does not shout), muffled in the stasis fog; memories are tagged
`hollow`. One voice: a device that speaks for her (the Echo Cistern's plate) says its line and calls
`captive_mind.spoke(H, n, now)`, so her mind's spacing starts again from it - the `speak` event is her mode and her
feelings, never a second line in the same breath. Released, she reacts by why she was let out (relief and thanks to a rescuer, flight for the gate, rage at an
alien near, dazed after the Memory Loom). Loose in a hive or shut in a pen she has candidates of her own (`hollow_eat_gel` -
refused at first, eaten when hunger wins -, `hollow_comfort`, `hollow_pace`, `hollow_lie_down`, `hollow_grieve`,
`hollow_escape` for the gate, `hollow_flee`, `hollow_hail`). The lasting harm is `n.d["hollow_scar"]` (`sev` halving
every 5 game days, `kinds`, `pk`): `flashback(H, n, trigger)` (alien, mask, green, chord, ship, hive) - the town watch
fires it when she sees one of them again (a scar on her mind, none on her skin); `ai/trauma.py` is not used (its test
keeps it the Display Stand's).

### The tow tether and the thrall crown (holds.py)

`tether_on(H, n, holder, sling=None)` (adult women only; she is taken and her pockets are emptied as it clamps, unless
the player holds it): awake she runs `Tethered` (moods comply, plead, resist, panic, fight; `n.leash_res` 0.12-0.9 slows
the holder through `drag_of`; she follows its trail round corners and through the doors it opened, which shut and relock
behind), limp she is slung (1.0 m behind its back, 1.1 m up) and set down and led once she has been awake a while; the
cord is hard-clamped to its length + 1.2 m along the holder's trail (where nothing can draw her - a ledge the holder
climbed - she is set just behind it, as when it jumps). The holder dead, knocked out or gone from the world: the cord
falls slack (unless both leave the world together far from the player: then she travels with it - `sm["tow"]` - and goes
through the intake when it gets home). `crown_on` / `crown_off` (prised: a scream, a headache, dazed, the inert crown to
the player; slack at a power failure or the Cantor's death); `Crowned` walks her puppet-smooth to her task (a loom seat,
the wheel, the vine - eating portion after portion until she is fed -, an idle spot; `crown_task` for orders); her will
grows against the crown's grip (willpower, anger, grief, time) until a breakthrough (freeze, stagger, plea, claw, bolt
for the gate) and a pulse (`crown[1]` in the snapshot). `update_carried` is the update of a body in a beam or a sling.
`free(H, n, by, conn)` frees her from either (the NPC menu's "free").

### Harrow-ships (ufo.py)

Every hive keeps a ship docked on its pad (a large hive a second, moored 14 blocks over the compound). `launch(hive,
mission)` refuses without a docked ship, a free Pilot, the reach for the distance (`range_of`: 400 + 1600 x reach) or a
target it may take (adult women only, checked again over her and at the beam). A Reaper (or a Keeper) joins abduction
and raid crews; crew in the world board first (`{"k": "board", "ufo"}`). The flight: docked, lift, cruise (14 b/s at the
land's height + 28, climbing ahead of hills), seek, hover 12-16 over her (7 over a roof), beam - her items into the ship's
hold, `H.take(n, pilot, "ufo")`, `n.d["beam"]` while she rises at 1.5 b/s into the belly, then out of the world as cargo,
her index position riding with the ship -, home, descend, landed, unload: near the player she is set down on the pad and
a Keeper is ordered to take her through the Maw (the ship takes her in itself after two minutes if none comes); far away
the intake happens at once; the hold goes into the vaults. Under a roof the ship lands on open ground and sends its Reaper
in (`{"k": "fetch", "target", "ufo"}`), or waits, then gives up. Far from the player (700 blocks) a ship flies by time and
its beam is a roll on her situation (indoors, the town's alert, night, reach; an F6 abduction at least 0.85). Ships hum
(noise `ufo`), beam (noise `beam`), are seen (lines of sight, 170 m by day, less by night) and survive a save mid-flight.

### The town watch (town_watch.py)

Per town: `alert` 0..1 (decaying 0.25 a day), `level` (unknown, rumour, known), evidence, the missing, sightings, the
curfew. What people perceive drives it: a true form seen - terror, a cry heard by others (`w_alien_terror`,
`guard_alien`), guards, soldiers and armed hunters go for it, the alert and the level rise, news; a Mask - suspicion built
look by look from its tell, the dark, what it does (lingering by lone women; leading one off out of the lights -
`pc["luring"]` - plainer still, more so when she is the observer's own), the observer's perception and wariness: past
0.35 people keep clear (`hollow_avoid`), past 0.5 they warn others, past 0.65 they report it ("he's one of the Hollow");
a guard's grapple can tear its face; a held woman - horror, a report, a witnessed kidnapping if she is led on a tether
(guards and brave kin go for the holder), and people may free her from a device when none of them is near
(`hollow_free`); a taken woman found by her people - joy and an escort home. The missing are noticed at night (news), her
kin told when they are next in the world (a memory, grief, `hollow_search` by day calling her name, weeping); she comes
home - a reunion, the town knows where the hive is (and its explorers' guild). Curfew above 0.5 alert at night: women and
children home (`hollow_curfew`), guards on the town's edge (`hollow_watch`). Lights in the sky and a beam seen
(`on_ufo_seen`, `on_beam_seen`). A woman the hive once held who sees one of them again may relive it
(`captive_mind.flashback`, from hooks.seen_by).
