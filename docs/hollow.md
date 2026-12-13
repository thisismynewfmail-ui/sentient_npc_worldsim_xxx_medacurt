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
| `cloak` | 0..1, a cloaking Stalker (draw translucent with a heat-shimmer edge) |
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
"cr" crystals 0..9}`, `cradle {"on"}`, `organ {"hum" 0..1, "n" voices, "brk" 0..1}`, `dynamo {"spin" rad/s, "n" walkers}`,
`maw {"busy"}`, `echo {"on"}`, `memory {"on", "img": ["town"|"face"|"road"|"map"|"home"...]}`, `vine {"pods" 0..1}`,
`skinvat {"grow" 0..1}`, `nexus {}`, `rest {}`. `cfg`: `{"glow": "#hex", "fog": 0..1, ...}` (cosmetic only).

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
* **dynamo** (Lumen Dynamo): a great upright wheel (radius ~2.4) of black ribs and taut membrane turning about the axle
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
with rising motes, and a low warbling hum (louder near).

## Effects (`{"t": "fx", "kind": ...}`)

`hollow_strip {id, pos}` (items pulled away: a shimmer over the body), `hollow_shed {id, pos}` (a Mask's face sloughs
off), `hollow_mask {id}` (a new face grown), `hollow_gem {pos, k}` (a gem drops from a gland), `hollow_beam {ufo, id, on}`,
`hollow_stun {id, by}` (a neural lash), `hollow_mark {id}` (the hive mark burned in at the Maw), `hollow_chord {pos, n, broken}`,
`hollow_screech {id, pos}` (an alien's alarm), `hollow_crack {pos}` (a geode cracked off), `hollow_pulse {id}` (a crown
punishes), `hollow_land {ufo, pos}`.

## Map, travel and F6

* `GET /api/travel`: `places` always holds every hive `{"id": "hive:h1", "kind": "hive", "name", "x", "z", "r", "visited",
  "alive"}`; a plan to `hive:h1` is refused in survival until the player has walked inside it ("You have never set foot
  inside ...: you can travel only to a hive you have walked into."). `GET /api/hollow/ufos` -> `{"t", "list": [{"id",
  "pos": [x,z], "state", "alt" 0..1, "beam", "dir": [dx,dz]|null}]}` (always 200).
* F6 selected person: `npc_inspect` detail carries `"ufo": {"ok", "why", "hive"}`; `{"t": "npc_admin", "id", "op": "ufo_abduct"}`
  sends a ship (founding a hive near her town first if the world has none). World buttons: `{"t": "hollow_admin", "op":
  "hive_found", "pos": [x,y,z]}`, `{"t": "hollow_admin", "op": "ufo_fly", "pos": [x,z]}`.

## Persistence

`hollow.json` (hives with their devices and stock, ships, town watch, events), record fields `species`/`hollow` (aliens),
`taken`/`ahold`/`crown`/`tether`/`med` (captives), index mirrors `ax` ("unit"|"captive", hollow-managed: no generic
activation, no town background) and `taken`. Hive blocks are untracked edits re-stamped onto freshly generated chunks.
