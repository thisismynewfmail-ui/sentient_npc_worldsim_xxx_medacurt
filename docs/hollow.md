# The Hollow: an alien faction

The Hollow (the Hollow Choir) are a sterile, biomechanical species whose machines run on *lumen*, a bioelectric substance
their own bodies cannot make and human bodies can. Their hives grow out of the ground near human towns, just out of
sight: black chitin and pale bone above, a factory of pipes and green light below. They take adult women (nobody knows
why only women; the few who came back remember needles, cold light and machines that hummed in chords), strip them of
every item they carry, and keep them as stock in biomechanical devices. Infiltrators (Masks) walk into towns wearing the
grown faces of men. A harrow-ship (UFO) can fly out, lift someone up in a beam and fly home - simulated in full near the
player and in the abstract far away. Nothing is scripted: the hive decides from what it knows (the towns its Seekers have
seen, what captured explorers knew), what it needs (capacity, power, components, reach) and what its units perceive.
Captives remain full NPCs and can be rescued.

This page is both the developer documentation and the contract between the server (`sentient/hollow/`) and the browser
(`web/js/hollow/`). Field names here are exact.

## Hard rules (tested)

* The Hollow take **adult women only**: `sex == "f"` and `age >= 18` (`hollow.target_ok`). Checked at target choice, at every
  device entry, at the F6 button and in background missions. Anyone made younger than 18 while held is let go at once.
* They take **items, never clothing**: inventory slots, the held item and money. Outfit and wardrobe are never touched
  (`units.strip_items`).
* Device poses are fixed and neutral: supine with the arms at the sides, upright with the wrists at the sides, seated,
  curled on the side, kneeling. Alien-placed NPC Display Stands go through the stand's own cleaned settings and envelope.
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
| `hive_gen.py` | the hive blueprint: blocks, tiles, anchors, devices (`build_hive`) |
| `stamp.py` | stamping a hive into chunks (a `World.prepare` hook; untracked edits into loaded chunks) |
| `units.py` | alien NPC records (`make_alien`, `remask`), traveller captives, `strip_items` |
| `manager.py` | `HollowManager`, the session subsystem (`session.hollow`) |
| `devices.py` | the device framework and registry; `dev_*.py` the thirteen device kinds |
| `logistics.py` | conveyor belts, the gullet, vaults |
| `captive_mind.py`, `captive_lines.py` | a captive's mind in any device, and her lines |
| `alien_mind.py`, `alien_lines.py` | the castes' brains and actions, and their words |
| `ufo.py` | harrow-ships |
| `town_watch.py` | what people make of it: suspicion, terror, the missing, alarms, curfew |

Browser, `web/js/hollow/`: `index.js` (the hub `Hollow`, created by game.js), `alien.js` (true form, mask tells;
used by person.js and skin.js), `poses.js` (device poses; used by person.js), `devices.js` (device visuals from `hdev`
tiles), `devpanel.js` (the device panel), `ufo.js` (the ship model and beam), `tether.js` (tow tethers, feed tubes,
crown cables, memory needles on the generalised chain), `fx.js` (effects and sounds).

## Blocks (`sentient/world/blocks.py`, appended; ids 452-484)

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
`hdev_rest` (carpet), `hdev_nexus` (carpet). All carry the tag `hollow_device` (the browser treats them as interactive).
`B.HOLLOW_DEVICE[kind]` and `B.DEVICE_KIND[bid]` map kinds and ids.

## Items (`sentient/items/items.py`)

`hollow_tether` "Tow Tether" (tool; works like the NPC Collar), `thrall_crown` "Thrall Crown (inert)" (valuable; sprite kind
`crown`), `hive_sigil` (key: opens its hive's seal-doors), `lumen_cell`, `chitin_plate`, `neural_silk` (materials),
`hollow_gel` "Nutrient Gel" (food), `hollow_lash` "Neural Lash" (weapon; a blow stuns: `weapon.stun`).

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
| `mark` | the hive mark on the back of her left hand: 1 glowing (held), 2 a scar (after) |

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
| `cradle` | curled on the side (fetal), slow sway | (cx, ay - 3.6, cz) |
| `organ` | upright, back to the organ, head tilted back, mouth open humming | as frame |
| `wheel` | walking in place, stiff marionette gait (`sp`: step speed) | under the axle: slots at -0.9/0/+0.9 along the axle |
| `maw` | standing rigid, arms a little out, trembling | as frame |
| `echo` | kneeling, head raised, mouth open when made to speak | as frame |
| `beam` | floating, limp (or flailing when conscious and struggling), turning slowly | rises with the beam |
| `sling` | floating limp, slightly reclined, behind the holder | follows the holder |

`hold.m` (mode) drives the head, eyes and struggle: struggle, panic, plead, call, defiant, endure, watch, talk, sag,
despair, doze, limp, engaged, dream, faint, count, claustro, listen, shield, drift, relive, haze, calm, hum, break, speak,
silence, work, resist, walk, slump, terror. Unknown modes are neutral (use a hasOwnProperty pick).

## Device tiles (`{"type": "hdev"}` on the anchor block)

```
{"type": "hdev", "kind": k, "dev": "h1:frame:3", "v": int, "f": 0..3, "occ": [nid|null per slot], "pw": 0..1,
 "st": {...per kind...}, "cfg": {...cosmetic...}}
```
`client_tile` passes it on; a change is broadcast as `{"t": "hdev_state", "pos": [x,y,z], "tile": {...}}` (newer `v` wins).
`st` per kind: `berth {"fog","on"}`, `frame {"gem" 0..1 growth, "gk" gem item key, "flow" 0..1, "on"}`, `cocoon {"grow" 0..1,
"cr" crystals 0..9}`, `cradle {"on", "pulse" 0..1}`, `organ {"hum" 0..1, "n" voices, "brk" 0..1}`, `dynamo {"spin" rad/s,
"n" walkers, "jam"}`, `loom {"tray" 0..4, "on"}`, `maw {"busy"}`, `echo {"on"}`, `memory {"on", "img": ["town"|"face"|"road"|
"map"|"home"...]}`, `vine {"pods" 0..1}`, `skinvat {"grow" 0..1}`, `nexus {"glyphs" 0|1}`, `rest {}`. `cfg`: `{"glow": "#hex",
"fog": 0..1, ...}` (cosmetic only). The snapshot's `hold` adds per kind: berth `fog`, frame `flow`/`gem`, cocoon `grow`/`cr`,
cradle `pulse`, dynamo `sp` (step speed).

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
* **memory** (Memory Loom): the chair is the anchor; above the head a halo of glass-fine needles (tether.js needles to the
  scalp), a lens ring before the eyes, and a cloud of light with floating images of what is being read (`img`).
* **cradle** (Hush Cradle): a grey-green membrane chrysalis hanging on fleshy cords from the anchor, swaying, lit from within
  by a slow lavender pulse, the curled captive a shadow inside.
* **organ** (Choir Organ alcove): a ribbed back plate fused to bone pipes rising high behind the captive, a translucent
  resonator sac at her throat swelling with the hum; pipes glowing with `hum`, flickering with `brk` (a broken chord).
* **dynamo** (Lumen Dynamo): a great upright wheel (radius 3.5) of black ribs and taut membrane turning about the axle
  anchor (`spin`), its rim under the walkers' feet, a coil throwing green arcs.
* **maw** (Sorting Maw): an arch of fused ribs like a jaw over the anchor (3 wide, 4 high), feelers inside that sweep when
  `busy`, a throat of pale light.
* **echo** (Echo Cistern): a tall bell of dark glass over the kneeling captive, a ribbed probe at her throat.
* **vine** (Nutrient Vine): a thick glistening vine hanging from the anchor, pale weeping pods (`pods`) over a chitin basin.
* **skinvat**: a vat of fluid with a hanging, empty human-shaped skin (a Mask's face growing: `grow`).
* **rest**: a ribbed niche; **nexus**: the Cantor's dais, a ring of glyphs glowing.

## The device panel

Right-click (or E) a device anchor, or "Device" in a held captive's menu:
`{"t": "hdev_open", "pos", "kind", "label", "dev", "occ": [{"slot", "id", "name", "mode", "words", "vit": {"hp","blood","fear",
"conscious","plasma","bone","hush","energy"}}|null], "st", "cfg", "pw", "actions": [{"a", "label", "slot", "enabled", "why"}],
"fields": [{"k", "type": "color"|"range"|"check", "label", "value", "min", "max", "step"}]}`.
The browser sends `{"t": "hdev_act", "pos", "a", "slot"}`, `{"t": "hdev_cfg", "pos", "cfg": {...}, "final"}`,
`{"t": "hdev_close", "pos"}`. Actions: `free` (label per kind: Open the pod, Unclamp her, Cut her out, Lift the halo, Cut her
down, Prise the crown off, Lift the bell, Unfasten her), `halt` (stop the draw), `jam` (the dynamo). The panel closes beyond
9 m. Captive NPC menus carry `"labels": {"free": "...", "device": "Device"}` for their custom entries.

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
`hollow_stun {id, by}` (a neural lash), `hollow_mark {id}` (the hive mark burned in at the Maw), `hollow_chord {pos, n, broken}`,
`hollow_screech {id, pos}` (an alien's alarm), `hollow_crack {pos}` (a geode cracked off), `hollow_pulse {id}` (a crown
punishes), `hollow_land {ufo, pos}`; also `hollow_hold {id, pos, k}` (someone put into a device), `hollow_free {id, why, pos}`
(let out), `hollow_gulp {pos}` (the gullet swallows an item), `hollow_maw {pos}` (the Maw's feelers sweep),
`hollow_bleed {id}` (a nosebleed after the Memory Loom), `hollow_tether {id, by}` (a tow tether clamps on),
`hollow_crown {id}` (a Thrall Crown clamps on). The browser plays what it knows and ignores the rest.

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
  `{"t": "hollow_admin", "op": "ufo_fly", "pos": [x,z]}`.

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
founded per beat after it.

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
4. Device records from the blueprint (`Devices.make`: world coordinates, slots, where each slot holds a body).
5. The crew (`units.make_alien` per caste of `CREW[size]`), registered with the index flag `ax: "unit"` at their niches.
6. 20-40% of the capacity already held (`_prefill`): women of the towns round about, taken on the roads (new people;
   no town is emptied), stripped, in every kind of device (the doctrine's twice as often) and in the pens.

### The hive's people (index flag `ax`)

`ax` ("unit" or "captive") takes a person out of the generic activation pass and the town background (`hooks.kept`,
npcs.py `_activation_pass`, `_bg_job`, `_merge_bg`): the manager brings them into the world itself (`_activation`,
within 72 blocks of the player, nearest first, up to `MAX_ACTIVE + HIVE_EXTRA`) exactly where the hive has them.
`hooks.pinned` keeps their index position (`sync_record`). An escaped captive (loose and more than `ESCAPED_R` from her
hive, or freed into a capsule) loses `ax` and `taken` and becomes an ordinary person again (`was_taken`, the scar).

### The device framework (devices.py)

A device kind is a `Kind` subclass registered with `@register`: `dev_basic.py` gives every kind's bones (label, noun,
slots, pose, where it holds a body, the flags `stasis`, `fed`, `holds`, `capacity`, `draw`, `warmth`, `exertion`);
the `dev_<kind>.py` modules register the full kinds over them (`load_kinds` imports them all; a broken module is
reported and its basic kind stays). Hooks, all guarded:

| hook | when |
|---|---|
| `body_at(dev, slot, n)` | where the body is held: `([x, y, z], yaw)` |
| `st0(dev)` | a new device's shown state |
| `on_enter(H, hive, dev, slot, n, ah, now)` | she has just been put in |
| `tick(H, hive, dev, slot, n, ah, dtc, now)` | once a real second, for an occupant in the world: the procedure on her body; returns event words for her mind |
| `catch_up(H, hive, dev, slot, n, ah, dtc, now)` | back in the world after `dtc` clock seconds away |
| `bg(H, hive, dev, slot, nid, sm, dtc, now)` | an occupant out of the world, on the index mirror `sm["med"]` |
| `work(H, hive, dev, dtc, now)` | the device's own process (outputs); True when its shown state changed |
| `on_free(...)`, `actions(...)`, `act(...)`, `fields(...)`, `clean_cfg(...)`, `vitals(...)`, `snap(...)` | leftovers, the panel, the snapshot |

`Devices.put(n, dev_id, slot, by, how)` (in the world) and `put_record(nid, ...)` (out of it) check the hard rules,
strip her (an Eat's food goes back in her pocket first), set `n.d["ahold"]` and `dev["occ"]`, mirror the index,
start the `Held` action (`ahold_ok`; `hooks.switch_ok` refuses every other action while held) and tell the browsers.
`transfer` moves her between devices without a release reaction; `release(n, why, by)` / `release_record` let her go
(set down at the device's stand) and hand her mind its reaction (`captive_mind.on_release`). `update_held` (npcs.py
hands every held person to it) pins her, runs the body (frozen in stasis; otherwise the body ticks in the hive's still
air with the warm dead-band clamped away and feeding devices holding hunger and thirst down), the senses (slower: she is
held still), the mind (`captive_mind.tick` once a second with the kind's events) and the brain; ten times a second, half
the held on each tick. `power_fail` opens every device that needs power. The panel protocol is above.

`med` (a captive's lasting body state, `n.d["med"]` mirrored to `sm["med"]`): `plasma` (deficit), `bone` (density;
`Body.bone` makes fractures likelier), `hush` (conditioning), `strain`, `hoarse`, `memgap`, `mark`, `voice`.

### The Cantor and missions (cantor.py)

Every 30 clock seconds: stock rotation by `med` thresholds (drained frame -> cradle, leached cocoon -> cradle, rested ->
the doctrine's devices, the pens emptied into free stations, the unread to the Memory Loom) - an order for a Keeper
(`hive["orders"]`) when she is in the world, at once when she is not; missions (`hive["missions"]`): Seekers out while no
town is known (they learn whichever town comes into their sight - usually the nearest, not always), then raids (night),
lures (evenings, quiet towns) and ships (night, enough reach, a Pilot). `cantor.advance` moves the units of missions over
the land while they are out of the world; in the world the live mind (alien_mind.py) carries the mission on.

### Hooks into the rest of the game (hooks.py)

npcs.py: the activation pass and the background skip `ax`; `_update_npc_inner` hands the held to `Devices.update_held`
and the carried (a ship's beam, a Reaper's sling) to `HollowManager.carried`; `sync_record`'s pin; percepts
(`hollow`, `mask`, `cloak`, `held`, `held_by`, `taken`; a Stalker's cloak thins the sight itself and a witness's:
`cloak_of`) and `seen_by` -> `town_watch.perceived`; snapshots (`al`, `cst`,
`cloak`, `hold`, `lead`, `crown`, `mark`); names (a true form's designation); `wont_stop_for_player`; `has_key` (a
hive's seal-doors open to its own people and the sigil's bearer); the hive's goods are nobody's to pick up; deaths;
`capture` (a capsule frees her); the NPC menu (`free`, `device`, with `labels`) and `_player_action`; F6 `ufo_abduct`;
`detail` (`ufo`, `hollow`); the collar code accepts the Tow Tether (`COLLAR_KEYS`). brain.py: `hooks.brain` (the held,
the tethered, the crowned and every alien get only their own candidates) and `hooks.human` (the town watch's candidates,
a captive's in a pen); `switch` gated by `hooks.switch_ok`. situation.py: a locked cage in a hive is blamed on the hive,
never the player; a woman out of a hive's cage reports it. social.py: persona clauses and template replies for the
Hollow and the people they hold (no rating rule - a captive on a stand of the gallery gets the Hollow's clause, never the
stand's own). society.py: a true form cries no alarm at a beast and keeps no danger memory of one (a Mask does, as a
man would). display.py: `enter_active(n, cell, by, cfg, how)` for an NPC captor
(the hive's gallery), and a captor no longer witnesses its own crime. interact.py: a device's panel on use; a seal-door
does not move without the sigil. travel.py: hive places and `hive:<id>` destinations. explorers.py: the Hollow's
people are never recruited. perception.py: the noise kinds `ufo`, `beam`, `chorus`, `screech`. life/npc.py: the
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
and its language-model `apply` (no word back, only the notice "X doesn't notice you."; F6 "command" too), `npc_interact`
(the menu opens with `"unaware": true` - no greeting, no stopping - offering only the player's own tools,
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
while F4 is on, it never learns by whom. F6 "command" gets no answer from an alien. An alien the player sets into a
Display Stand is held like anyone (the field's record names the player, so people who see it held still blame them); it
perceives nothing of the player and never learns who held it. J catches and sets down aliens as before.

### Persistence

`hollow.json`: `rolled`, `next_id`, `hives` (everything above, devices included), `ufos`, `towns` (the town watch),
`logi`, recent `events`. Blueprints are never saved (rebuilt from each hive's seed). Records keep `species`/`hollow`
(aliens) and `taken`/`ahold`/`crown`/`tether`/`med`/`was_taken` (captives); the index keeps `ax`, `taken`, `hcaste`,
`med`. `_heal` puts device records and index flags back in step after a load.

### Debugging

`GET /api/hollow/debug`: every hive (doctrine, size, power, reach, alarm, lumen, parts, people, devices and who is in
them, known towns, missions), the ships, recent events. `GET /api/hollow/hives`, `GET /api/hollow/ufos`.

### The device kinds (dev_*.py)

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
| loom | a crowned worker; a part an hour (neural silk, chitin plate, lumen cell) into a tray of 4, to the vaults when full or every 3 h (`dev_loom.collect` for a Drone); strain +0.05/h, forearm pain, energy -0.04/h; `work`, `slump`, `pulse` (when her mind sets `ah["resist"]` the crown punishes) |
| memory | a session of a game hour (slower while her mind sets `ah["shield"]`): her home town at 0.15 (`H.learn_town`), the places she knows (and an explorer's guild map) at 0.40, lure profiles of her women kin and friends at 0.65 (`hive["lures"]`), a face at 0.85 (`hive["faces"]`); `taken["read"]`; afterwards memory gaps, a headache, a nosebleed, dazed (`ah["dazed"]`); `taken_home`, `taken_map`, `taken_kin`, `taken_face`, `shield`, `read` |
| organ | hoarse +0.06/h, thirst, neck pain; the chord every 20 s near the player (noise `chorus`, fx `hollow_chord`); her mind's `ah["break"]` breaks it (`brk`, alarm); freeing an alcove: the Cantor screeches (`alien_mind.on_alarm("chord")`); `hum`, `breathless`, `break` |
| dynamo | spin 0.25 rad/s per walker on her feet (power 0.35 each, counted by spin); strain +0.07/h, energy -0.06/h, foot pain; collapse below energy 0.08 (`ah["spent"]`), walks again at 0.35; panel `jam` (alarm, a bang); `dev_dynamo.unjam` is the hive's; `walk`, `stumble`, `collapse` |
| maw | `dev_maw.intake(H, hive, dev, n, by)`: strip and scan at 2 s, the mark at 4 s (left hand), through at 6 s to her first station (or out with an order for a pen); the player under the arch: the feelers twitch; `feelers`, `mark`, `through` |
| echo | a forced line every 30 s (her kin's names); her voice kept after a game hour (slower while `ah["silence"]`): `med.voice`, `taken["voice"]`, every lure profile of her kin `voice: true`; `speak`, `silence`, `voice` |
| vine | pods refill over 2 h; `dev_vine.serve(H, hive, dev, n)` (a meal at the basin), `dev_vine.bowl(H, hive, dev)` (a bowl of gel for a pen) |
| skinvat, rest, nexus | `dev_fixtures.start(H, hive, dev, mask)` grows a Mask a new face over a game day (uses `hive["faces"]`); `rest(H, n, dtc)` mends an alien at a niche; `speak(H, hive, dev, on)` lights the Cantor's dais |

The gallery (gallery.py): the hive's NPC Display Stands with its own taste (still and neutral postures, a slow turn or a
sway, violet, green or cold-white fields, a veil, scan lines) varied stand by stand, cleaned by the stand's own rules;
`stock` leaves orders for Keepers to bring rested women to empty stands, `place` puts one in (`displays.enter_active`),
`study` lets a Wright adjust a stand through the same settings the player's panel uses; a woman on a stand has `taken`
stage `gallery` (not counted against the hive's device capacity).

### The captive's mind (captive_mind.py)

Once a second (`tick`) the mind scores every mode of her device's kind (`KIND_MODES`) from her feelings, her body (pain,
energy, sedation, blood loss, `med`), her temperament (tags, courage, willpower, self-control), how long she has been
held and who is about (aliens by caste and by whether what they are doing names her; kin and women of her town among the
captives; a human from outside: hope, a plea, a call for help); a mode holds 6-20 s and wears out unless it still clearly
leads; the device's events (`gem`, `faint`, `wake`, `taken_home`, `mark`, `pulse`...) force their modes. `rt["mode"]` is the
snapshot's `hold.m` (docs names only), `sg`/`sa`/`ey` follow the body. Her will is written into the hold for the device to
read: `ah["resist"]` (the loom and the wheel: the crown punishes), `ah["shield"]` (the Memory Loom reads slower),
`ah["break"]` (the Choir Organ's chord breaks), `ah["silence"]` (the Echo Cistern keeps her voice slower). Lines come from
captive_lines.py, spaced (a full hall murmurs, it does not shout), muffled in the stasis fog; memories are tagged
`hollow`. Released, she reacts by why she was let out (relief and thanks to a rescuer, flight for the gate, rage at an
alien near, dazed after the Memory Loom). Loose in a hive or shut in a pen she has candidates of her own (`hollow_eat_gel` -
refused at first, eaten when hunger wins -, `hollow_comfort`, `hollow_pace`, `hollow_lie_down`, `hollow_grieve`,
`hollow_escape` for the gate, `hollow_flee`, `hollow_hail`). The lasting harm is `n.d["hollow_scar"]` (`sev` halving every
5 game days, `kinds`, `pk`): `flashback(H, n, trigger)` (alien, mask, green, chord, ship, hive) - the town watch fires it
when she sees one of them again; `ai/trauma.py` is not used (its test keeps it the Display Stand's).

### The tow tether and the thrall crown (holds.py)

`tether_on(H, n, holder, sling=None)` (adult women only; she is taken and stripped as it clamps, unless the player holds
it): awake she runs `Tethered` (moods comply, plead, resist, panic, fight; `n.leash_res` 0.12-0.9 slows the holder through
`drag_of`; she follows its trail round corners and through the doors it opened, which shut and relock behind), limp she is
slung (1.0 m behind its back, 1.1 m up) and set down and led once she has been awake a while; the cord is hard-clamped to
its length + 1.2 m along the holder's trail. The holder dead, knocked out or gone from the world: the cord falls slack
(unless both leave the world together far from the player: then she travels with it - `sm["tow"]` - and goes through the
intake when it gets home). `crown_on` / `crown_off` (prised: a scream, a headache, dazed, the inert crown to the player;
slack at a power failure or the Cantor's death); `Crowned` walks her puppet-smooth to her task (a loom seat, the wheel,
the vine - eating portion after portion until she is fed -, an idle spot; `crown_task` for orders); her will grows
against the crown's grip (willpower, anger, grief, time) until a breakthrough (freeze, stagger, plea, claw, bolt for the
gate) and a pulse (`crown[1]` in the snapshot). `update_carried` is the update of a body in a beam or a sling. `free(H, n,
by, conn)` frees her from either (the NPC menu's "free").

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
