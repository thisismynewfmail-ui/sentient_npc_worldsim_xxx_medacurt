# Map: the minds around the devices - the castes who run them, the captives held in them

Repository (read only): `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` @ `6405742`.
Every `file:line` below is of that commit. Paths are relative to `sentient/hollow/` unless they start with `sentient/`,
`tests/`, `web/` or `docs/`.

Companion maps in this folder: `map_framework.md` (the device framework: the `Kind` contract, put/release, the tick path,
power, the panel - its section 16 lists the captive-mind tables a kind should fill) and `map_layout.md` (hive_gen,
stamping, navigation, multi-deck scaling). This map is the **minds**: who decides what, from what knowledge, how often;
every order and how it is fulfilled; how a device gets serviced; how a captive moves; how her mind reads her device;
who interacts with whom; what is emergent and what is scripted; how to add a kind from the minds' side; the pitfalls.

Conventions. "clock s" = `H.now()` seconds; `GAME_HOUR = 50` clock s, `GAME_DAY = 1200` clock s
(`sentient/life/memory.py:47-48`). "real s" = server ticks x 0.05 (20 Hz). "In the world" = in `s.npcs.active` (a live
body, mind and brain). "Out of the world" = only the index mirror `sm = s.npcs.index[nid]` and the saved record; no mind
runs. `H` = the `HollowManager` (`s.hollow`), `hive` = a hive record dict, `dev` = a device record, `ah` = a captive's
hold record `n.d["ahold"]`, `rt` = her device runtime `n.ahold_rt`, `cm` = her transient mind state `n.hollow_cm`.

---------------------------------------------------------------------------------------------------------------------

## 0. Read first: what will bite (each is detailed in section 13)

1. **Two levels and one ramp are hard-coded in the minds' routing.** `H.level` (`manager.py:145-147`, "under" below
   `hive.y-5`), `H.waypoints` (`manager.py:149-160`), `HollowAction._ramp_legs` (`alien_actions.py:874-895`, "deep" below
   `hive.y-4`) all assume one ramp (`hive["a"]["ramp_top"/"ramp_bottom"]`). The captives' own actions and the crown do
   not use ramp legs at all: `Crowned` `go(max_nodes=6000)` (`holds.py:1552`), `HollowEscape` 6000
   (`captive_mind.py:2933`), `HollowFlee` 2000, `HollowHail` 900, `HollowEatGel` 700, `HollowComfort` 500, `HollowPace`
   300, the town watch's `HollowFree` 4000 (`town_watch.py:1437`). A multi-deck factory breaks all of these.
2. **Only ~88 NPCs live at once** (`npcs.MAX_ACTIVE` 48 + `manager.HIVE_EXTRA` 40, within `ACTIVE_R` 72 of the player,
   nearest first - `manager.py:1134-1157`). Everyone else in a vast factory is out of the world: their devices run `bg`
   only - no captive mind, no events, no lines, no animation, no Keeper walking them.
3. **The Cantor treats the watched and the unwatched hive differently.** Pens are emptied and the wheel/looms staffed
   only from captives *out of the world* (`cantor.py:229`, `_rested` `:267/279`). With the player inside the hive, the pens
   never empty by order (only the gallery takes from them) and nothing is staffed by order (only crowned women
   self-assign). Rotations of device occupants do go on (Keeper orders).
4. **Devices never ask; minds poll.** Wright/Drone/Keeper/Cantor read `dev["st"]`, `med`, flags. Each new service need is
   a new hard-coded branch in `alien_mind._wright`/`_drone`/`_keeper`, `HollowTend.begin/_do`, `cantor._stock`.
5. **Event words a mind does not know are dropped silently** (`captive_mind.py:1069-1073`). Today dead words: organ
   `hum` `breathless` `break`, dynamo `walk`, memory `shield` `read`, echo `silence` `voice`; dead overrides
   `EV_MODE[("organ","dizzy")]`, `[("memory","pulse")]`, `[("dynamo","pulse")]` (the devices never emit those).
6. **Will channels that are theatre:** the dynamo's `ah["resist"]` is written by `_will` (`captive_mind.py:1226`) and never
   read by `dev_dynamo` (docs `hollow.md:807` say the crown punishes it); `ah["dazed"]` set by `dev_memory` (`:257`,
   `:307`) is never read by `on_release` (docs `hollow.md:812` say she comes out dazed); `med.memgap` is only read by the
   persona text (`captive_mind.py:2148`).
7. **Double speech at the Echo Cistern (likely):** `dev_echo.tick` says the forced line with `H.s.npcs.say`
   (`dev_echo.py:122`) without touching `cm["line_t"]`, then the `speak` event makes `_event` say another `echo.speak`
   line (`captive_mind.py:1116-1117`). The unit test (`tests/test_hollow_work_devices.py:564`) runs the kind without the
   mind, so it does not see this. A device that speaks *for* her must set `captive_mind._cm(n)["line_t"]` or emit an
   event whose `EVENTS` entry has no line key.
8. **~15 hard-coded per-kind sites** must be touched for every new kind (list in 14.1). For 30+ kinds, introduce the
   registry proposed in 14.4 first.
9. **Orders are one per captive** (a rotation is not posted while any other order for her waits), silently not posted
   when a crowned woman's `crown_task` refuses (`cantor.py:120-126`), dropped after a game day (`cantor.py:165`), and their
   fallback (`HollowLead._route` -> `H.first_station`, `alien_actions.py:1513-1519`) ignores her `med`: a drained woman
   whose ordered cradle filled can be led onto a frame again.
10. **Keeper throughput is the hive's live bottleneck** (2-4 Keepers; one order ~ a minute of clock time). A vast,
    watched factory will accumulate stale orders. Out of the world every move is instant (`put_record`).
11. **`hive["parts"]` and `hive["money"]` accumulate and nothing spends them**; `hive["alarm"]` (the level) is read only to
    gate screeches (`alien_mind.py:371`, `:640`). They are free levers for an emergent economy.
12. **`fed = False` kinds (loom, dynamo):** nothing takes a hungry or thirsty worker to the vine while she is held (the
    crown's `_assign` runs only when she is *not* in a device, `holds.py:1893-1894`); only the strain rotation at 0.85
    relieves her. (`dev_loom.py:129`'s comment assumes otherwise.)
13. **Tests hard-code the vocabulary:** `tests/test_hollow_lines.py:46-58` `DEVICE_MODES` (per kind), `:80` `CASTE_KEYS`
    (must equal `hollow.CASTES`); `tests/test_hollow_captive_mind.py:55-57` `DOC_MODES` (every `hold.m`), `scen()`
    (`:304-400`) per mode name (every mode of every `KIND_MODES` kind must be reached).
14. **Creative mode:** every alarm, sight, hearing or blame of the player must go through `player_hidden`
    (`__init__.py`); `alien_mind.on_alarm` already returns for an alarm the player raised (`alien_mind.py:909-910`).
15. **Content boundaries are enforced in code at specific gates** (section 13.4). The `_INTIMATE` filter covers a kind's
    `touches` only: pain or `body.sense` set directly in a tick bypasses it.

---------------------------------------------------------------------------------------------------------------------

## 1. Files and who calls whom (the minds' part)

| file | lines | role for the minds | called by |
|---|---|---|---|
| `cantor.py` | 588 | the hive's will: stock rotation, staffing, missions; out-of-world missions | `manager._hive_beat` (`manager.py:1070-1087`) |
| `alien_mind.py` | 1231 | the castes' candidates (`candidates`), `on_activate`, `on_alarm`, `bg_hive`, `shed`, `percept`, persona, `reply` | `hooks.brain` (`hooks.py:51-56`), manager, devices, holds |
| `alien_actions.py` | 3235 | every `Hollow*` action (Post, Patrol, Screech, Fight, Subdue, Lead, Order, Feed, Tend, Haul, Deposit, Strip, Rest, Retreat, Travel, Seek, Stalk, Mingle, Lure, Converge, Crew, Board) and helpers (claims, stun, take, tether, strip, deposit, stage_of, mod/ext/kind_ext) | the brain (by class), `alien_mind` |
| `alien_lines.py` | 346 | the castes' words and thoughts (`pick`, `think`, `LINES`, `THOUGHTS`) | `alien_actions.line/speak/thought_text` |
| `captive_mind.py` | 3133 | the captive in a device (`tick`, `step`, `face`, `on_enter`, `on_transfer`, `on_return`, `on_stripped`, `on_touch`, `on_release`, `on_release_record`, `mode_words`), afterwards (`scar_level`, `flashback`), talk (`persona_clause`, `reply`), loose/pen (`candidates` + 9 actions) | `devices.py` (`:494`, `:618`, `:711`, `:758`, `:855`, `:890`, `:907`, `:931`, `:989`, `:1088`), `manager.strip` (`:627-631`), `hooks.human` (`:76-80`), `hooks.seen_by` (`:312-317`), social |
| `captive_lines.py` | 1089 | the captives' lines and thoughts (`LINES`, `THOUGHTS`, `pick`, `think`, `choose_line`, `fill`, `NAMES`) | `captive_mind._line/_think`, `holds._pick`, `dev_echo.line`, `hooks.greet`, `alien_actions.line(table=...)` |
| `holds.py` | 2388 | the tow tether (`Tethered`, moods) and the Thrall Crown (`Crowned`, will, grip, pulse, `crown_task`) | `manager`, `devices`, `hooks.brain`, `alien_actions.tether` |
| `manager.py` | 1455 | the beat (`step`, `_hive_beat`), the hive record, `take`, `strip`, `intake_record`, `first_station`, `on_freed`, `escaped`, activation | session |
| `devices.py` | 1238 | holds the body and hands the mind its events (`_update_held`), `put/transfer/release`, panel | npcs (`update_held`), manager |
| `dev_*.py` | | each kind's procedure; emits event words; reads the will flags; exposes service extras (`restart`, `ripe`, `crack`, `collect`, `unjam`, `intake`, `bowl`, `serve`, `start`, `rest`, `speak`) | devices, alien_actions (`ext`/`kind_ext`), holds |
| `gallery.py` | 334 | stand orders (`stock`), `place`, `study` | manager beat, `HollowLead._stand`, `HollowTend` |
| `town_watch.py` | 1473 | people's side: `_saw_held`, rescue intents, `HollowFree` | `hooks.seen_by`, `hooks.human` |
| `hooks.py` | 513 | routing brains (`brain`, `human`, `switch_ok`), percepts, menus | `sentient/ai/brain.py:130-131`, `:638`; npcs |
| `sentient/ai/brain.py` | | scoring, habit, hysteresis, interrupts (`decide` `:589-632`, `switch` `:634-660`, `GROUPS` `:31-32`) | npcs |

All calls into a mind are guarded twice (caller and callee) with `errors.report`; a broken mind never stops a device.
Sibling modules are looked up through `alien_actions.mod(name)` / `ext(mod, fn)` / `kind_ext(kind, fn)` / `call(fn, ...)`
(`alien_actions.py:131-180`): missing or broken -> `None` / `(False, None)` and the castes fall back to the plain fixtures.

---------------------------------------------------------------------------------------------------------------------

## 2. Cadence: who thinks, how often

| who | what runs | how often | where |
|---|---|---|---|
| manager | `step` (devices, ships, logistics, holds, watch) | every tick (20 Hz) | `manager.py:966-997` |
| manager | activation, visits, news, hive beats | once a real second | `manager.py:998-1034` |
| a hive | `_hive_beat` (power, reach, alarm decay, `devices.work` + `bg`, `cantor.advance`, `alien_mind.bg_hive`, Cantor, gallery, med drift, escapes) | every 1 clock s if the player is within 220 blocks, else every 20 clock s; `dtc = min(GAME_DAY, now-last)` | `manager.py:1018-1034`, `:1036-1131` |
| the Cantor | `cantor.decide` | every `CANTOR_EVERY` = 30 clock s (inside the beat) | `manager.py:1081-1087` |
| the gallery | `gallery.stock` | every 30 clock s while `near` (and only within `NEAR_R` 120) | `manager.py:1089-1095`, `gallery.py:169` |
| an alien in the world | `Brain.decide` -> `alien_mind.candidates` | every 1.2-2.5 clock s, and at once on an interrupt ("task", "alarm", "attacked", "shed", a scream/gunshot heard) | npcs `next_think`; `alien_mind.py:887`, `:930`; `alien_actions.py:530-532` |
| its action | `step` | every tick | brain |
| a held captive | `devices._update_held` | every other tick per person (parity `hash(id)&1`): ~10 Hz | `devices.py:796-816` |
|  | body (`_body`), pin | each of those | `devices.py:859-860`, `:937-965` |
|  | needs, intents | every 5 s | `devices.py:863-868` |
|  | perception (`_perceive`, company, observe) | every 1.2 s (3 s in stasis) or the situation's modifier | `devices.py:869-878` |
|  | device touches (`Kind.touches`) | every 3-7 s | `devices.py:879-883` |
|  | `Kind.tick` then `captive_mind.tick` | once a real second (`rt["acc"] >= 1.0`), `dtc = acc x clock.scale` | `devices.py:893-910` |
|  | `Brain.decide` (only `Held` is offered) | every 1.2-2.5 s or on an interrupt | `devices.py:911-921` |
|  | `Held.step` -> `captive_mind.step` (signs, gaze) | each processed tick; gaze every 0.5 s | `devices.py:983-989`, `captive_mind.py:1312-1314` |
|  | `captive_mind.face` | each processed tick | `devices.py:929-933` |
| a loose/pen captive | `hooks.human` -> `captive_mind.candidates` (+ the generic captivity of `ai/situation.py`) | at her brain's decisions | `hooks.py:68-86` |
| tethered/crowned | `holds.step` (clamp, sling, crown pulse fade) every tick; slower things once a real second; set rescan every 2 s | | `holds.py:1993-2045` |

---------------------------------------------------------------------------------------------------------------------

## 3. The hive record: the state the minds read and write

Created in `manager._found` (`manager.py:368-376`); saved whole in `hollow.json`. Fields the minds touch:

| field | type / init | written by | read by | notes |
|---|---|---|---|---|
| `doctrine` | one of `DOCTRINES` (`__init__.py`) | founding | `cantor.DOCTRINE_WANTS` (`cantor.py:148-154`), `manager.first_station` (`:852-853`), `_prefill` fav (`:497-498`), `cantor._staff` (`:243`), `dev_frame.DOCTRINE` | harvest, labor, archive, transport, choir |
| `size` | small/medium/large | founding | `cantor.MISSIONS_MAX`, `CREW` | |
| `units` | [nid] | `_people` (`:448-472`), `hooks.on_death` removes | castes, `on_alarm`, `bg_hive`, `cantor._units` | aliens (index `ax: "unit"`, `hcaste`) |
| `captives` | [nid] | `mark_taken` (`:663-665`), `_prefill` | beat, activation, gallery, `_capacity_left` | |
| `cantor` | nid or None | `_people`, `_succession` (`cantor.py:94-113`), `hooks.on_death` sets None | `cantor.decide` (`:78-79`), `holds._cantor_ok` (`holds.py:1344-1349`), reach | Cantor dead: crowns slack, succession next decision, reach -0.2 |
| `devices` | {dev_id: dev} | `Devices.make` | everyone | `dev["st"]` is the shown state the minds poll |
| `pens` | [{"id","cells","door","outside","inside","surface","occ"}] | `_found` (`:420-423`), `pen_put_record`, `pen_in` | Cantor, Keepers (`_dest_for`, `_hungry_pen`), Sentinel guard posts, captives (`H.pen_at`) | `PEN_ROOM = 3` (`alien_actions.py:40`) |
| `stands` | [[x,y,z]] | `_found` | gallery, Wright study | |
| `orders` | [order] | section 6 | Keepers, `cantor._orders`, `alien_mind._bg_orders`, `stage_of` | one per captive |
| `missions` | [mission] | `cantor._launch`, ships | Cantor, castes (`mission_of`), `bg_hive` | |
| `known` | {tid: {"x","z","t","how","by","name"}} | `H.learn_town` (`:815-821`) from Seekers, the Memory Loom, the Maw's scan of an explorer | Cantor missions | |
| `known_places` | {} | `dev_memory.read_places` (`dev_memory.py:103`) | nothing else today | |
| `lures` | {her_id: {"kin_of","name","rel","voice"}} | `dev_memory.read_kin`; `dev_echo.mark_lures` sets `voice` | `HollowLure._fit` (`alien_actions.py:2900-2941`) | the Memory Loom and the Echo Cistern feed the Masks |
| `faces` | int, 0 | `dev_memory._stage("face")` +1 (`dev_memory.py:293`) | skin vat `dev_fixtures.start` -1 (`dev_fixtures.py:62-67`), Wright/Mask vat jobs | |
| `power` | 0..1, 1.0 | beat (below) | `devices._body` stasis, kinds' `_power`, `holds._crown_grip`, Wright restart gate (>0.15), `holds._work_devs` (<0.6 wheel first), `cantor._staff` (<0.95) | <= 0.05 -> `devices.power_fail` (`:1058-1060`), crowns slack (`holds.py:1888`) |
| `lumen` | int, 12 | +1 per frame gem (`dev_frame.py:370`); burned at a power deficit | beat; `cantor._staff` (< 8 wants the wheel) | |
| `reach` | 0..1, 0.6 | beat; succession -0.2 | ship launch (`cantor.py:317` > 0.35), raid odds (`:476`), ship range (`ufo.py:164`), crown grip | |
| `alarm` | 0..1, 0.0 | section 11.4 | screech gates only (`alien_mind.py:371` < 0.95, `:640` < 0.6) | decays `dtc/600` a beat |
| `parts` | int, 0 | `dev_loom._count` (`dev_loom.py:203-206`) | debug only | **never spent** |
| `money` | float, 0.0 | `manager._stow` (`:640-641`) | debug only | **never spent** |
| `vault_q` | [item] | `_stow` when logistics is missing | logistics | |
| `stats` | {"taken","freed","gems","geodes","parts","lost","missions"} | many | debug | counters only |
| `screech_t`, `next_take` | float | `screech` (`alien_actions.py:1154`), `cantor._missions` | `_screech_ok`, `_missions` | |
| `a` | anchors in world cells | `_found` (`:390-410`) | see below | |

Anchors (`hive["a"]`) and their mind users: `gate_in` (escape goal `captive_mind._gate_goal`, `home_cell` fallback, Seeker
post, Sentinel guard spot), `gate_out` (crown bolt `holds.py:1666`, `cantor._home_pos`), `gate_doors` (`HollowEscape._sealed`),
`pad` (Pilot), `ramp_top`/`ramp_bottom` (`HollowAction.route`), `nexus` (Cantor's dais fallback), `rest` (`HollowRest`),
`patrol` (Patrol, Cantor's walk), `spawn` (Sentinels' homes, crowned idle spots `holds._spawn_spot`), `vaults`
(`HollowDeposit`, `near_vault`), `gullet` (Drone post), `rooms`. A multi-deck factory needs per-deck versions of most.

The beat's formulas (`manager.py:1037-1066`):
```python
made = sum(0.35 * min(occupants, round(st.spin / 0.25)) for each dynamo not jammed and not broken)
need = 0.02 + sum(Kind.draw * occupants for every occupied device)
if made < need and lumen > 0:                          # the deficit is covered by burning lumen ...
    burn = min(lumen, max(1, ceil((need - made) * dtc / 600)))
    if dtc >= 1 and random() < min(1, dtc / 120): lumen -= burn
    made = need                                        # ... so power neither falls nor recovers meanwhile
power = clamp(power + (made - need) * dtc / 300)       # falls only once the lumen is gone
reach += (want - reach) * min(1, dtc / 200),  want = clamp(0.25 + 0.15 * organ voices) if a Cantor else 0.1
alarm = max(0, alarm - dtc / 600)
```

The economy as flows (what feeds what): frame gems -> `lumen` -> covers power deficits; dynamo walkers -> power; organ
voices -> `reach` -> ships' range, raid odds, crown grip; Memory Loom -> `known` towns (missions), `lures` (Masks'
lures), `faces` (skin vat -> Masks' new faces); Echo Cistern -> `lures[*].voice` (stronger lures); looms -> parts (vaults,
`parts` counter: dead end); cocoons -> geode gems (vaults: dead end); strip/haul -> vault items and `money` (dead end);
capacity (free slots + pen cells) -> missions to take more women.

---------------------------------------------------------------------------------------------------------------------

## 4. The Cantor (`cantor.py`): the hive's will

### 4.1 The loop

`decide(H, hive, now, near)` (`cantor.py:76-91`), every 30 clock s, whether the Cantor's body is in the world or not:
1. `rng = random.Random(hash64(hive["seed"], "cantor", int(now // 30)))` - deterministic per 30 s window
   (but `_free_dev` shuffles with the global `random`, `:139`).
2. No living Cantor -> `_succession` (`:94-113`): the first Keeper in `hive["units"]` order becomes the Cantor (index
   `hcaste`, record `hollow.caste` + `rank` 5), `reach -= 0.2`; no Keeper -> `hive["cantor"] = None` (reach sinks to 0.1).
3. `_stock` (rotation, pens), `_staff` (the wheel and the looms), `_missions` - each guarded separately.

What it knows: everything in the hive record and every captive's `med`/`taken` through the index (or the live record
when she is in the world: `cantor.py:192-196`). This omniscience is by design (the Choir); it is not perception.

### 4.2 `_stock`: rotation of device occupants (`cantor.py:185-221`)

For every occupant of every device (in the world: `n.d["med"]`/`ahold`; out: `sm["med"]`/`taken`):

| she is in | when | she goes to (first kind with a free, unbroken, `on` slot, not her own device) | why |
|---|---|---|---|
| `frame` | `med.plasma >= 0.55` | cradle, else berth | "drained" |
| `cocoon` | `med.bone <= 0.72` | cradle, berth | "leached" |
| `organ` | `med.hoarse >= 0.85` | cradle, berth | "voiceless" |
| `loom`, `dynamo` | `med.strain >= 0.85` | cradle, berth | "spent" |
| `cradle` | `plasma < 0.12 and bone > 0.85 and strain < 0.2 and hoarse < 0.3 and hush >= 0.35` | `DOCTRINE_WANTS[doctrine]` | "rested" |
| `memory` | `taken.read` (index or live) | `DOCTRINE_WANTS` | "read" |
| `echo` | `med.voice` | `DOCTRINE_WANTS` | "voice kept" |
| `berth` | `rng.random() < 0.15` (each decision, each occupant) | `memory` if unread, else `DOCTRINE_WANTS` (default `("frame",)`) | "needed" |
| `maw` | never (it moves her on itself) | | |

```python
DOCTRINE_WANTS = {                                   # cantor.py:148-154 (a kind may appear twice: order of preference)
    "harvest": ("frame", "cocoon", "frame", "organ", "memory", "loom", "berth"),
    "labor": ("loom", "dynamo", "frame", "organ", "memory", "berth"),
    "archive": ("memory", "echo", "frame", "organ", "berth"),
    "transport": ("berth", "frame", "organ", "memory", "loom"),
    "choir": ("organ", "frame", "memory", "cradle", "berth"),
}
dest = _free_dev(H, hive, [k for k in to if k != kind] or to, avoid=dev["id"])     # cantor.py:219
```
`_free_dev` (`:136-145`): for kinds in order, the devices of that kind shuffled, the first not broken, `on`, with a free
slot. No destination -> nothing happens (she stays; asked again in 30 s). Not considered: how long she has been in the
device (`since` is computed at `:196` and never used), her fear/mode/will, her health beyond `med`.

### 4.3 `_order(H, hive, nid, to_dev, why)` (`cantor.py:116-133`)

* In the world, crowned, not in a device, and `to_dev["kind"]` in (loom, dynamo, vine): `holds.crown_task(H, n, {"k":
  "vine"|"device", "dev": id})` and return - the crown walks her there. The return value is ignored: if `crown_task`
  refuses (`_task_ok` false) no order is posted.
* In the world: append `{"id": nid, "to": dev_id, "why": why, "t": now}` unless an order for her exists.
* Out of the world: `H.devices.put_record(nid, dev_id, None, by=cantor, how="keeper")` at once; logged.

### 4.4 `_orders` (`cantor.py:157-182`), first thing in `_stock`

Drops orders whose captive is dead/missing or older than `GAME_DAY`; keeps those whose captive is in the world (a Keeper's
job); for one who left the world: a free device -> `put_record`; `"maw"` -> `H.intake_record`; `"pen"` or a full device ->
the emptiest pen (`pen_put_record`); `"stand:..."` -> dropped.

### 4.5 The pens (`cantor.py:222-233`)

Purges `pen["occ"]` of the dead and of anyone whose index stage is no longer "pen". Then for each occupant **out of the
world**, with probability 0.3 per decision: `put_record` into the first free station of `DOCTRINE_WANTS`. Occupants in
the world are skipped (`nid in mgr.active` -> continue) and get no order.

### 4.6 `_staff` and `_rested` (`cantor.py:236-282`)

```python
want = ["dynamo"] if power < 0.95 or lumen < 8 else []
if doctrine == "labor" or rng.random() < 0.25: want.append("loom")
# every unbroken, unjammed device of those kinds with a free slot gets _rested(H, hive) via _order(..., "staff")
```
`_rested`: an occupant of a berth or cradle **out of the world** with `plasma <= 0.25`, `strain <= 0.3`, `bone >= 0.8`;
score `0 (berth) / 1 (cradle) + strain`, lowest wins; else the first living pen occupant out of the world; else none
(staffing stops for this decision). Crowned workers put by `put_record` get a crown record at once (`devices.py:541-545`).

### 4.7 Needs and missions (`cantor.py:285-362`)

`_capacity_left = devices.capacity(hive) + pen cells - held (not gallery)`. Seekers while no town is known (2 at once),
then now and then (1.5% a decision); takes only when `capacity_left > 0` and `now >= next_take` (`TAKE_GAP` 0.8-2.2 game
days between takings, `MISSIONS_MAX` 2/3/4): a ship (night, reach > 0.35, a free Pilot, 35%), a Reaper's raid (night,
60%), a Mask's lure (40%, face `mask_i >= 0.5`). Missions out of the world are advanced by `cantor.advance` every beat
(`:366-497`). A bigger factory raises capacity but not the take rate: it fills slowly; `_prefill` gives a new hive 20-40%
(`manager.PREFILL`).

---------------------------------------------------------------------------------------------------------------------

## 5. The castes' minds in the world (`alien_mind.py`, `alien_actions.py`)

### 5.1 The candidates pipeline (`alien_mind.candidates`, `alien_mind.py:244-346`)

1. No `H`, no hive or a dead hive: `Wander` 0.3, `Idle` 0.2, return.
2. Numb the human nerves (`body.sensations = _Numb()`), `_scrub` a stock human thought, `see = _look(...)` (below),
   `_wounds` (foe only when the brain was told "attacked"), `inside = H.inside(hive, n.pos)`, `_reflex` (strip anyone
   held/taken or a senseless woman within `REACH` 1.6 m who carries anything; put a haul away by a vault), `shut_left`.
3. Shared, in order: a spent face sheds; `HollowRetreat` 3.0 (a true form in a town by day, not on board/fetch);
   ship tasks `crew`/`ufo` -> `HollowCrew` 6.0 and **return**; `board`/`fetch` -> `_ship_task` 6.0 and return; health
   < 0.3 -> `HollowRest` 1.8 + preserve (inside) / `HollowRetreat` 2.2 + preserve (outside), untether below 0.22; a foe
   within `FOE_FRESH` 14 s and 24 m, health >= 0.35 -> `HollowFight` 1.5 + 0.8 aggress (+0.4 Sentinel/Reaper, -0.6 below
   half health; never one of its own hive, never a minor, never the hidden player); a captive on its tether ->
   `HollowLead` 3.0 (`to` from `hv(n)["lead"]`); the alarm expires after `ALARM_FRESH` 60 s.
4. The caste's function (`_CASTE`, `:862-863`), guarded.
5. Everyone after: a haul inside -> `HollowDeposit` 0.45 + min(0.5, 0.08 x items); a loose captive or senseless woman
   within 7 m who carries -> `HollowStrip` 0.6 + 0.6 strip (not a Mask outside); inside and health < 0.85 -> `HollowRest`
   0.35 + 1.6 x (1 - health); inside -> `HollowPost` home 0.18 (8-20 s); outside -> `Idle` 0.12.

`_look` (`:96-143`) sorts percepts: `spec` (adult women free of the hive: `target_ok`), `down` (those senseless),
`threat` (armed, guard/soldier, the player), `cover`, `taken` (any captive), `loose` (this hive's, `stage_of(...) ==
"loose"`), `intr` (the player or a non-captive inside the bounds), `player`. It skips its own kind and anyone held,
tethered, crowned or on a stand.

### 5.2 From scores to an action (`sentient/ai/brain.py:589-660`)

Each candidate `[score, cls, why, kw]` is multiplied by a habit factor `0.85 + 0.3 x clamp(habit_g + 0.5, -0.5, 1.0)`
(0.70-1.15, per action group, learned per NPC), by noise U(0.9, 1.1), and by 0.25 if the action failed to start in the
last 20 s (cooldown). Hysteresis: the current action keeps going unless the best beats its score by 0.25 (+ up to 0.5 in
its first 8 s). **`interruptible = False`** actions are never dropped by an ordinary decision, and by an interrupt only
for a candidate scoring 1.5 or more: Screech, Fight, Subdue, Lead/Order, Retreat, Stalk, Lure, Crew. Groups must be one
of `GROUPS` (`brain.py:31-32`: sleep, eat, drink, hygiene, work, shop, social, leisure, dress, safety, curiosity, chores,
travel, worship). Action names are a registry (`sentient/ai/actions.py:19-21` `GROUP[cls.name] = cls`): a duplicate name
silently replaces another action. `HollowAction.__init_subclass__` wraps every `begin`/`step` in `_reported`
(`alien_actions.py:683-702`, `:761-766`): a broken begin refuses, a broken step fails, both reported.

### 5.3 The Keeper (`alien_mind._keeper`, `:426-472`) - the stock

| candidate | score | condition |
|---|---|---|
| `HollowSubdue` recapture (sting, `lash=False`, `to=_dest_for`) | 2.0 | an alarm with `nid` and she is loose |
| `HollowConverge` to the alarm | 1.4 | that alarm, she is not loose |
| `HollowConverge` | 1.2 | any other alarm within 40 m |
| `HollowSubdue` recapture | 1.4 + 0.4 tend | loose stock in sight, in the hive or within 20 of it, not claimed |
| `HollowOrder` | 0.9 + 0.8 obey - min(0.4, d/150) + 0.4 if to the Maw | the nearest order whose captive is in the world, not taken by another Keeper in the world in the last 90 s, not on another holder's tether (except `o["holder"]`, the one that brought her) |
| `HollowFeed` | 0.55 + 0.5 tend + 2 x max(0, hunger - 0.45) | `_hungry_pen`: a pen with an awake occupant in the world at hunger >= 0.45 and no gel bowl within 3 m of its middle cell; claim `"feed:<pen id>"` 120 s |
| `HollowPost` "stock" | 0.35 | at a random occupied device's stand, 6-14 s (a Keeper standing among the stock) |

`_dest_for` (`:417-423`): a pen with room (< `PEN_ROOM`, has an inside cell) -> "pen"; else `H.first_station(hive, her)`;
else "maw". A Keeper is also a ship's fetcher when no Reaper is free (`ufo.py`).

### 5.4 The Wright (`alien_mind._wright`, `:501-555`) - the machines

Jobs (device claimed `"dev:<id>"` 60 s; only devices with a `stand`, not broken), each `weight x (0.6 + 0.6 x tend)`:

| job | weight | detected by (polling) | done by |
|---|---|---|---|
| `unjam` | 1.6 | dynamo `st.jam` | `HollowTend` 5 s -> `dev_dynamo.unjam` (refuses the player, `dev_dynamo.py:204-216`) |
| `restart` | 1.25 | frame `st.on is False`, occupied, power > 0.15, occupant `plasma < 0.5` | 4 s -> `ext("dev_frame","restart")` (**frame only**: `alien_actions.py:2054`) |
| `skin:<mask id>` | 1.1 | `_skin_jobs` (`:562-584`): a worn Mask idle at home, `faces > 0`, an idle vat | 10 s -> `skin_start()` (`dev_fixtures.start`) or `remask` |
| `crack` | 1.0 | cocoon ripe (`dev_cocoon.ripe`: `st.grow >= 0.95`) | 6 s -> `Cocoon.crack` (gems to the vaults, `crack_ev` to her) |
| `collect` | 0.9 | loom `st.tray > 0` | 4 s -> `dev_loom.collect` -> items into its haul (`HollowDeposit` later) |

The best two jobs are offered, each minus `min(0.3, dist/200)` (not the skin job). Then: `study` 0.4 (someone on a
gallery stand: `gallery.study`, a `choir_study` line), `inspect` 0.38 (a random device with a stand, not rest/nexus,
5-10 s, a thought). The job's text is per job, not per kind (`alien_mind.py:544-545`).

### 5.5 The Drone (`alien_mind._drone`, `:601-633`) - the hauling

Inside or within 6 blocks: the first unclaimed loose item (`loose_items`: at rest, not on a belt, not in a pen, never a
garment; claim `"item:<id>"` 30 s) -> `HollowHaul` 0.95 + 0.3 tend - min(0.3, d/200) (up to 6 a trip, the next within
5 m); a haul -> `HollowDeposit` 0.85 + min(0.6, 0.1 x items); the first loom with parts in its tray -> `HollowTend`
"collect" 0.8 + 0.3 tend (**looms only**); another unit idle at home with goods -> `HollowHaul frm=` 0.6. Post at the
gullet or a vault 0.3 (8-18 s).

### 5.6 The Sentinel, the Cantor's body, the Reaper at home (alarm and intruders)

* Sentinel (`:367-403`): an intruder in sight -> `HollowScreech` 3.2 (screech allowed, hive alarm < 0.95), a woman ->
  `HollowSubdue` "intruder" 1.8 + 0.6 acquire (lash, to the Maw), anyone else but a child -> `HollowFight` 1.7 + 0.8
  aggress; an alarm -> `HollowConverge` 1.55 + 0.2 obey; a noise >= 0.15 inside the walls made by someone not of the
  hive nor its stock (captives' noises are ignored: `:391`), not a screech or voice, > 3 m off -> `HollowConverge` 1.35;
  a loose captive inside within 18 m -> `HollowSubdue` recapture 1.1; `HollowPatrol` 0.75 + 0.2 obey; guard post 0.5.
* Cantor (`:636-649`): any alarm but a screech -> `HollowScreech` 2.2; an intruder within 20 m with alarm < 0.6 ->
  screech 1.9; the dais 0.8 (30-70 s; speaks `choir_cantor` to the player seen within 14 m, lights the nexus glyphs);
  the halls 0.25.
* Reaper at home (`:682-691`): intruder woman inside -> subdue 1.5 + 0.5 acquire; anyone else within 10 -> fight 1.3 +
  0.6 aggress; an alarm within 30 -> converge 1.2; `HollowPatrol` 0.3.
* Pilot (pad post 0.7), Seeker (seek 1.5 + 0.3 explore; gate post 0.25), Mask (lure mission; vat post 0.9): no device
  work.

### 5.7 Claims (`alien_actions.py:254-276`)

`claimed(H, key, who, now, ttl=45)` is true when another unit **in the world** claimed `key` within `ttl`. Keys: a
person's id (Subdue, Lure, Stalk), `"feed:<pen id>"` (Feed, 120 s), `"dev:<dev id>"` (Tend, 60 s), `"item:<entity id>"`
(Haul, 30 s). Runtime only (`H._am_claims`), cleared by `unclaim` at the action's stop. Orders use their own claim
(`o["by"]`, `o["bt"]`, 90 s).

### 5.8 What an alien knows

From perception (as anyone: light, line of sight, hearing - `npcs._perceive`, sorted by `_look`): intruders, loose
captives, women to take, noises. From the hive's shared mind (no perception needed): every order, mission, device state
(`st`), every captive's `med` (Wright restart gate reads it from the index, `:518-520`), where a marked captive is
(`HollowSubdue` uses her position when she bears the mark, `alien_actions.py:1282-1283`), hunger in the pens. Runtime
notes `n.hv_rt` (foe, alarm, timers, hide spot) are never saved. It never reads a captive's emotions, mode or will.

### 5.9 Out of the world (`alien_mind.bg_hive`, `:933-973`)

A unit at home: banks mending (`sm["hv_rest"]`, up to a game day, applied by `on_activate` `:879-881`), put back at
its home cell if the index has it outside. Masks: face wear in town, vat regrowth (`_bg_mask` `:999-1045`). Orders for
captives out of the world: `_bg_orders` (`:1048-1087`, below). Captives carried by a holder out of the world:
`_bg_carried` (`:1090-1127`). `on_activate` (`:867-887`): face, mending, cloak 0, runtime cleared, nerves numbed,
interrupt "task".

---------------------------------------------------------------------------------------------------------------------

## 6. Orders: every kind, its shape, its lifecycle

`hive["orders"]` is a list of dicts, **at most one per captive** (every writer checks `o["id"] == nid` first).

| writer | file:line | shape | when |
|---|---|---|---|
| the Cantor | `cantor.py:127-131` | `{"id", "to": dev_id, "why": drained/leached/voiceless/spent/rested/read/"voice kept"/needed/staff, "t"}` | a rotation or staffing for a captive in the world |
| a unit home with a captive | `alien_actions.py:1531-1534` (`HollowLead._post_order`) | `{"id", "to": "maw", "why": "intake", "t", "holder": unit}` | a Reaper/Mask/fetcher reaches the hive with her on its tether |
| the Sorting Maw | `dev_maw.py:136-138` (`Maw.onward`) | `{"id", "to": "pen", "why": "intake", "t"}` | marked, but no station free |
| a harrow-ship | `ufo.py:1350-1352` | `{"id", "to": "maw", "why": "ufo", "t"}` | set down on the pad near the player |
| the gallery | `gallery.py:205` | `{"id", "to": "stand:x,y,z", "why": "gallery", "t"}` | an empty stand while the player is near |

Fields added while it is carried out: `"by"` (the Keeper), `"bt"` (when it took it up): `HollowOrder.begin`
(`alien_actions.py:1823-1824`), `HollowLead._wait` (`:1650-1653`). `HollowOrder.stop` during the fetch pops `"by"`
(`:1827-1832`): the order is free again.

`to` grammar (resolved by `HollowLead._route`, `alien_actions.py:1468-1521`): a device id (`"h1:frame:3"`), `"maw"`,
`"pen"`, `"pen:<pen id>"`, `"stand:x,y,z"`; `HollowLead` itself also knows `"home"` and `"ship:<ufo id>"` (never order
destinations).

**In the world** (a Keeper):
1. `_keeper` offers `HollowOrder(target=nid)` for the nearest eligible order (5.3).
2. `HollowOrder.begin` (`:1811-1825`): finds the order, refuses if another Keeper in the world took it < 90 s ago, sets
   `kw["to"]`, `kw["fetch"]`, calls `HollowLead.begin` (adult woman alive, else refuse), marks `by`/`bt`.
3. Fetch (`HollowLead._fetch`, `:1394-1448`): walks to her (`_where`: her device's stand, her pen's inside or outside
   cell, else her feet); then out of what holds her: a device -> `devices.release(her, "transfer")` (no release reaction,
   set down by the stand); a pen -> removed from `occ`, `pull_out` through the door; another's tether ->
   `untether(..., "transfer")`; loose and running -> a sting (`stun(lash=False)`). Then `tether(...)`, `hv(npc)["lead"]`,
   a `choir_soothe` / `choir_assign {device}` line.
4. Lead (`step`, `:1543-1598`): her `Tethered` action runs her moods (10.2); pace = walk speed x `holds.drag_of`
   (1.0 slack .. 0.45 fighting it); waits if she is > cord + 0.9 m behind; drags her down its trail when nothing moves
   her; 600 s limit.
5. `_route` re-chooses when the destination is no good: a device broken or full -> `H.first_station(hive, her)`, else a
   pen; no Maw -> pen; a full pen -> the nearest pen with room; a bad stand cell -> Maw.
6. Arrive (`_arrive`, `:1662-1714`): a device -> `devices.put(her, dev, by=npc, how=taken.how)` (a refusal: first station,
   else pen); the Maw -> `dev_maw.intake` (waits 2 s at a time while busy, up to 400 s; without the extra: the mark and
   the first station by hand, `_maw` `:1716-1739`); a pen -> untether "pen", `pen_in`, `push_in`, walk out, `lock_pen`;
   a stand -> `gallery.place` (refused: first station or pen). Then `choir_store` (berth) / `choir_assign`, `_done`
   removes the order and deposits its haul if by a vault.

**Out of the world** (nobody to see it): `alien_mind._bg_orders` every beat (`:1048-1087`): tether and `tow` dropped;
`"maw"` -> `H.intake_record` (unless already held); `"pen"`/`"pen:<id>"` -> release_record "transfer" if held, then the
named pen or the emptiest with room; a device -> `put_record`, refused -> `first_station` (note: `put_record` returns
`None` on success, so the fallback branch at `:1083-1086` runs only on a refusal); `"stand:"` -> dropped. `cantor._orders`
does the same at each decision for orders whose captive left the world (4.4). `_bg_carried` removes her orders when her
holder brings her in (`:1124-1126`). Stale after `GAME_DAY` (`cantor.py:165`; the gallery's own TTL `gallery.py:146`).

---------------------------------------------------------------------------------------------------------------------

## 7. How a device "asks" for service: it does not - it is polled

No device posts a request. Each need is a predicate some mind evaluates on its own schedule:

| need | the signal | who polls / where | what is done | if nobody comes (unseen fallback) |
|---|---|---|---|---|
| a halted frame | `st.on is False`, occupied, power > 0.15, occupant `plasma < 0.5` | Wright `_wright` (`alien_mind.py:516-521`) | `Frame.restart` (`dev_frame.py:378-391`) | `Frame.work`: after `HALT_WAIT` 3 game h, if `unseen(H, dev)` (> 80 blocks from the player) and the hive has a Wright (`dev_frame.py:337-339`) |
| ripe geodes | `st.grow >= 0.95` (`Cocoon.ripe`, `dev_cocoon.py:160-165`) | Wright (`:522-530`) | `Cocoon.crack` (`dev_cocoon.py:167-209`) | `Cocoon.work` at grow 1.0 if unseen and a Wright exists (`:155-156`) |
| a loom tray | `st.tray > 0` | Wright (`:531-532`), Drone (`:612-617`) | `dev_loom.collect` -> the unit's haul -> a vault | `Loom.work` delivers itself at `TRAY_MAX` 4 or after `DELIVER_H` 3 h (`dev_loom.py:177-179`) |
| a jammed wheel | `st.jam` | Wright (`:533-534`) | `dev_dynamo.unjam` (hive units only) | **none**: a jam left while the player walks away stays until a Wright is in the world |
| a worn Mask's face | Mask idle at home, integrity < 0.5, `faces > 0`, idle vat | Wright `_skin_jobs`; the Mask itself after 20 s at the vat (`alien_actions.py:1075-1096`) | `dev_fixtures.start` (a game day) or `remask` | `_bg_mask` (`alien_mind.py:999-1045`) |
| hungry caged women | a pen occupant in the world with hunger >= 0.45, no bowl near | Keeper `_hungry_pen` (`alien_mind.py:475-491`) | `HollowFeed`: a bowl from the nearest vine (`dev_vine.bowl`; dry pods -> fail) | out of the world her hunger is frozen: the town background skips `ax` people (`hooks.kept`) and activation restores the old `sm["needs"]` (`sentient/sim/npcs.py:809-811`) |
| a crowned worker's hunger | hunger or thirst > 0.6 | the crown `_assign` (`holds.py:1416-1422`) | `Crowned` walks her to the vine (`serve`, up to 5 portions) | only while she is *not* in a device (pitfall 0.12) |
| a session done (memory read, voice kept), a body worn (plasma, bone, hoarse, strain), rested in a cradle | `taken.read`, `med.*` thresholds | the Cantor `_stock` every 30 s | an order or a `put_record` | out of the world it is done at once |
| the hive short of power | `power < 0.95` or `lumen < 8` | the Cantor `_staff` | staff the wheel (out-of-world women only); crowned women self-assign (wheel first when power < 0.6) | |
| a busy Maw | `occ[0]` someone else | the leading Keeper (`_maw` returns "wait") | waits 2 s at a time | |
| a broken chord (`st.brk`) | `ah["break"]` | nobody | alarm +0.05, a noise "chorus" (Sentinels ignore captives' noises) | it heals over `BRK_FADE` 30 s |

Tend actions (`HollowTend`, `alien_actions.py:1991-2093`): `begin` claims `"dev:<id>"` (not for "inspect"), durations
`{"restart": 4, "unjam": 5, "crack": 6, "collect": 4, "study": 8-14, "skin": 10}` else 5-10 s; walks to the stand
(`near=1.3`), faces the anchor, `anim = "work"` for the real jobs else `"look_around"`, then `_do` dispatches by job name
to a hard-coded module function.

---------------------------------------------------------------------------------------------------------------------

## 8. How a captive moves between devices

Every path, with its decider:

| path | decider | in the world | out of the world |
|---|---|---|---|
| taken -> the Maw | the taker | `HollowLead` "home" -> order "maw" -> Keeper (or itself after 25 s / 2 s with no Keeper) | `cantor._home` / `_bg_carried` -> `intake_record` (`manager.py:824-842`) |
| the Maw -> first station | `dev_maw` | after 6 real s (`T_THROUGH`): `Maw.onward` -> `H.first_station` -> `devices.transfer`; none -> released + order "pen" | `Maw.bg` -> `first_station` -> `put_record`, else a pen |
| rotation (worn out, rested, read, voice kept, berth "needed") | Cantor `_stock` | order -> Keeper | `put_record` at once |
| pens -> stations | Cantor `_stock` pens loop (30% a decision) | **never** | `put_record` |
| staffing the wheel and the looms | Cantor `_staff` | crowned women only, by themselves (`holds._assign`) | `put_record` (+ a crown record) |
| -> a gallery stand | `gallery.stock` (berth occupants or pen occupants, `_rested`: plasma < 0.2, strain < 0.3, hoarse < 0.5, bone > 0.8, awake, health > 0.6) | order "stand:..." -> Keeper | dropped |
| recapture of a loose captive | Keeper/Sentinel (`HollowSubdue` recapture) | to `_dest_for`: a pen with room, else first station, else Maw | `cantor`/`bg`: none (a loose captive out of the world stays loose; > `ESCAPED_R` 140 from the hive she is free) |
| power failure | `devices.power_fail` (power crosses 0.05) | released "power" (loose) | `release_record` "power" |
| device broken | `devices.on_block_broken` / `_update_held` | released "gone" | `release_record` "gone" |
| freed by the player / rescued by people | `free_slot_by` (`devices.py:1172-1189`) | released "freed"/"rescued", `on_freed` alarm | `release_record` |

`first_station` (`manager.py:844-858`) - where the hive sends someone with nowhere planned:
```python
order = ["cradle"] if med.hush < 0.3 else []                 # the frantic and the new to a Hush Cradle first
order += {"harvest": ["frame", "cocoon", "berth"], "labor": ["berth", "frame"], "archive": ["memory", "echo", "berth"],
          "transport": ["berth", "frame"], "choir": ["organ", "berth"]}.get(doctrine, ["berth"])
# the first device of those kinds that is on, unbroken, with a free slot; None -> a pen
```
It ignores every `med` field but `hush` (pitfall 0.9). Note `"memory"` is in `DOCTRINE_WANTS` for "rested" women who
were read already: `dev_memory.tick` finishes at once for a read woman (`dev_memory.py:241-249`) and the next decision
moves her on ("read"): a wasted trip.

The clocks that drive rotation (per game hour; `GAME_HOUR` = 50 clock s):

| device | lasting effect | rate | the Cantor's limit | time to the limit |
|---|---|---|---|---|
| frame | `med.plasma` (deficit) | `DEFICIT_K` 1.7 x ml / (0.55 blood_max); `RATE` 5 ml/clock s (x1.2 harvest), slowing past 0.2 loss, none below consciousness 0.3; a session ends at 800 ml or deficit 0.6 (`dev_frame.py:71-95`) | 0.55 | a session |
| cocoon | `med.bone` | -0.03 (floor 0.6) | <= 0.72 | ~9.3 h |
| organ | `med.hoarse` | +0.06 | >= 0.85 | ~14 h |
| loom | `med.strain` | +0.05 (x3 below energy 0.15) | >= 0.85 | ~17 h |
| dynamo | `med.strain` | +0.07 (x3 below energy 0.15) | >= 0.85 | ~12 h |
| cradle | plasma, strain, hoarse fall 3x the outside rate; hush +0.04; bone +0.01 | | rested test (4.2) | ~14 h |
| outside any `med_drift` kind | `dev_cradle.drift`: plasma -0.25, strain -0.2, hoarse -0.2, hush -0.15, bone +0.05 a game day (`dev_cradle.py:52`) | | | |
| memory | `taken.read` | a session of `READ_H` 1 h (x(1-0.7 shield)) | read | ~1 h |
| echo | `med.voice` | `VOICE_H` 1 h (x(1-0.7 silence)) | kept | ~1 h |

---------------------------------------------------------------------------------------------------------------------

## 9. The captive's mind in a device (`captive_mind.py`)

### 9.1 What runs her, and what it may not do

* Her brain is offered only `Held` (6.0) while `n.d["ahold"]` exists (`hooks.brain`, `hooks.py:47-50`); `Brain.switch` is
  gated by `hooks.switch_ok` (`:89-99`): only actions with `ahold_ok = True` start (only `Held`). `Held`
  (`devices.py:211-247`) never moves the body; its `step` calls `captive_mind.step` through `Devices.step_action`.
* The device pins the body every processed tick (`devices._pin`) and runs it (`_body`); the mind writes only: the mode
  (`rt["cm"]`, `rt["mode"]` = the snapshot's `hold.m`, `ah["m"]`), the signs (`rt["sg"/"sa"/"ey"]`), the gaze
  (`n.look`), the expression (`n.expression`), the animation flag (`n.anim` walk on the wheel), feelings, memories,
  relations, thoughts, lines, `hollow_scar`, and the will flags in `ah` (9.9).

Her state lives in three places:

| store | saved? | keys |
|---|---|---|
| `ah = n.d["ahold"]` (the device's hold record) | yes | `dev, kind, slot, by, hive, t, last, how, at, yaw, m` (framework); `fl` (once-per-hold memory flags, `_flag` `:333-343`, <= 24); will flags `resist, shield, break, silence`; kind fields (`eff`, `read`, `voice_p`, `mw`, `spent`, `walking`, `pulse_t`, `vv_t`, `fainted`, `gem_ev`, `crack_ev`, `deep`, `deep_on`, `woke`, `dazed`, `got`...) |
| `rt = n.ahold_rt` (device runtime, `devices._rt` `:818-824`) | no; reset at every put/release | `acc, t0, first, mode, mode_t, next_line, sg, sa, ey, look_t, ev, dt, par, touch_t` (framework); mind: `cm, force, re, ext, F0, sharp, al, hu, fe, hope_t, flinch_t, ph, dart_t, tk` |
| `cm = n.hollow_cm` (`_cm` `:300-307`) | no; kept across devices and transfers, lost on reload | `hope, ex, did, line_t, seen, q, despair_t, pulse_t, gems, scar_t, al_near, hu_t, uncon, tired, sed, fmt, fmt_t, rel_t, read_t, speak_t, xfer_t, stage, comfort_t, hail_t, loose_t, al_adj, gate_n` |

Saved on her record: `hollow_scar`, `hollow_off`, `hollow_where`, `hollow_seen_hive`, `hollow_stripped`, `hollow_gel`,
`hollow_gate`, `hollow_gate_m`, the situation belief `captive` (`ai/situation.py`), `med`, `taken`.

### 9.2 The per-second pipeline (`_tick`, `captive_mind.py:1150-1182`)

```
events = Kind.tick(...) words  +  rt["ev"] (the body's "faint" from devices._body:962-963)
dt = min(5, now - rt["tk"])
unconscious        -> _out_cold: mode "limp", forced modes cleared, a faint/collapse memory once, gems counted; return
just came round    -> rt["re"] = 0, rt["cm"] = None (a fresh look at once)
c = _context(...)  -> what presses on her (9.3)
_feelings(...)     -> the restraint, the procedure, the aliens close, the haze's damping, hope, anger, relations (9.12)
said = _people(...)-> an alien coming close/leaving, a human from outside, kin/townsfolk/fellows (11.1)
for ev in events: said = _event(...) or said    -> forced modes, lines, feelings, memories (9.8)
_pick_mode(...)    -> hold or choose the mode (9.6)
_will(...)         -> write ah["resist"/"shield"/"break"/"silence"] (9.9)
if not said: said = _flush(...)       (a queued line now due)
if not said: _mode_line(...)          (the mode's own line when its time comes)
every 30 s: _scar_note(...)           (the lasting harm kept fresh)
```

### 9.3 The context `c` (`_context`, `:661-721`)

```python
F, Ag, X, Cu = fear, anger, anxiety, curiosity;  S = max(sadness, grief)          # n.mind.emotions
pain, energy, sed (sedation), con (consciousness)                                  # n.body
loss = 1 - blood / blood_max
plasma, bone, hush, strain, hoarse = med[...]  (defaults 0, 1, 0, 0, 0)
cold = clamp((36.6 - temp) / 1.4) + 0.5 * clamp(cold_stress)
courage, will, selfc = stats courage, willpower, self_control
kind (max of kind, empathetic), shy, anxious, calm, curious, intellectual, disciplined, pious, outgoing, cheerful,
aggressive, proud = tags
stub = clamp(0.5 will + 0.35 proud + 0.35 rebellious + 0.5 stubborn + 0.2 values.freedom + 0.15 aggressive)
held_d = now - ah.t;  held_a = max(held_d, now - taken.t);  days = held_a / GAME_DAY;  new = held_d < 90
quell = clamp(0.8 hush + sed)
ex = cm.ex (winded);  tired = clamp(0.6 (1-energy) + 0.5 ex + 1.0 loss + 0.5 plasma + 0.4 strain)
night;  grip = crown.grip, else 0.85 for loom/dynamo, else 0
st = dev["st"];  fog = kind.stasis and hive.power > 0.05 and dev.on
al = nearest hollow/mask percept within 24 m: (id, dist, caste);  al_d (99 if none);  al_w = CASTE_FEAR[caste]
hu = nearest other person within 32 m (not held/taken; the player included): (id, dist)
fel = captives (held or taken percepts) within 20 m, nearest first, <= 8: (id, dist, kin?, same town?)
for_me = al within 6 m and its brain's current action kw, or its hollow.task, names her (_for_me :646-657)
hope = cm.hope (first time: _hope_base)
```
`CASTE_FEAR` (`:642-643`): reaper 1.25, cantor 1.15, sentinel 1.05, keeper 1.0, wright 0.9, seeker 0.9, pilot 0.9, mask
0.85, drone 0.7. A captive sees a free man in the hive (a `mask` percept) as one of them (`_scan` `:625-628`).

### 9.4 The drives (`_drives`, `:738-764`) - the pulls under every device's modes

```python
new = 0.3 if c["new"] else 0.0
resist  = (0.3 + 0.6 Ag + 0.25 courage + 0.5 stub + new) * (1 - 0.8 quell) - 0.6 tired - min(0.4, 0.08 days) - 0.7 ex
panic   = (0.9 F + 0.4 X + 0.4 anxious - 0.35 courage - 0.3 calm - 0.2 selfc - 0.2 + 0.8 new) * (1 - 0.9 quell)
          - 0.3 tired - 0.5 ex
near    = al_d < 5 or (hu and hu.dist < 8)
plead   = 0.25 + 0.2 kind + 0.2 shy + 0.3 (1 - courage) + 0.3 F + 0.2 [hope < 0.6] + 0.3 [for_me]   if near else -1
if for_me: resist += 0.15 stub;  panic += 0.2 (1 - courage)          # it has come for her: the bold fight, the rest beg
call    = 0.12 + 0.2 F + 0.25 hope + 0.2 outgoing - 0.2 shy + 0.65 [hu] + 0.1 [fel] - 0.45 [al_d < 6] - 0.3 quell
endure  = 0.2 + 0.4 disciplined + 0.3 calm + 0.3 will + 0.25 selfc + 0.2 pious + min(0.3, held_d / 600) + 0.2 tired
watch   = 0.05 + 0.5 curious + 0.4 intellectual + 0.3 Cu - 0.4 F
despair = (0.45 - hope) 1.6 + 0.6 S + min(0.4, 0.08 days) + 0.2 tired - 0.2 cheerful - 0.1 will
          - 0.35 [hu within 20]                                         if hope < 0.5 else -1
weak    = 1.6 loss + 0.9 plasma + 0.4 (1 - energy) + 0.8 (1 - con)
numb    = 0.6 hush + 0.9 sed + min(0.3, 0.05 days) - 0.3 F
```

### 9.5 Each kind's modes and scores (`KIND_MODES` `:187-198`, `_kind_scores` `:767-836`)

`d` = the drives above; a score of -1 means "not possible now".

| kind | mode: score |
|---|---|
| berth | struggle: 0.8 resist; panic: panic + 0.2 anxious + 0.25 [not fog]; muffled: call + 0.05; plead; endure; watch: watch + 0.1; dream: (0.1 + 0.5 numb + min(0.7, 0.35 held_d/GAME_HOUR) + 0.3 night - 0.6 F) only in fog; despair; wake: 0.8 F + 0.35 only out of fog |
| frame | struggle: resist; endure; count: 0.2 + 0.3 disciplined + 0.35 intellectual + 0.2 will + min(0.3, 0.05 cm.gems) + 0.1 [st.flow] - 0.25 F; plead; call; watch_gems: watch + min(0.4, 0.6 st.gem) + 0.15 curious; dizzy: 1.2 weak - 0.35; faint: weak - 0.9 if con < 0.5; cold: 1.2 cold + 0.4 plasma - 0.3; despair |
| cocoon | claustro: panic + 0.4 anxious + 0.15 - min(0.4, held_d/1800); endure; muffled: call; plead; listen: 0.1 + 0.3 curious + min(0.4, held_d/1200) + 0.2 numb + 0.2 st.grow; numb: numb + 1.5 (1 - bone) + min(0.3, held_d/2400) - 0.2 F; despair |
| loom | work: 0.35 + 0.5 quell + 0.3 grip + 0.1 tired; resist: resist (1 - 0.45 grip) + 0.1 stub - 0.5 [pulsed < 30 s]; weep: 0.7 S + 0.5 max(0, despair) + 0.1 kind - 0.05; whisper: 0.3 + 0.3 outgoing + 0.2 kind + 0.2 [a kin near] if a fellow within 3.6 m; slump: 1.1 tired + 0.8 strain - 0.45 |
| memory | shield: 0.8 resist + 0.4 will + 0.25 new; panic: panic + 0.1; plead; relive: 0.2 + 0.5 S + 0.45 [read < 25 s] + 0.2 numb; drift: 0.8 numb + 0.3 tired + min(0.3, held_d/1800); despair |
| cradle | drift: 0.2 + 0.7 numb + 0.4 sed; haze: 0.7 resist + 0.3 will - 0.6 sed - 0.3 hush; calm: 0.9 numb + 0.4 hush - 0.3 F - 0.05; wake_panic: 0.9 F + 0.15 - 1.2 sed if sed < 0.3; despair; doze: 0.25 + 0.8 sed + 0.5 (1 - energy) + 0.3 night |
| organ | hum: 0.4 + 0.5 quell + 0.15 tired; break: 0.9 resist + 0.3 Ag - 0.4 hoarse; weep: 0.7 S + 0.4 max(0, despair); breathless: 0.8 hoarse + 0.4 (1 - energy) + 0.3 strain - 0.3; endure; despair; faint: weak - 0.9 if con < 0.5 |
| dynamo | walk: 0.4 + 0.5 quell + 0.3 grip; resist: resist (1 - 0.45 grip) - 0.5 [pulsed]; stumble: 0.5 tired - 0.25; despair; collapse: 1.2 (1 - energy) + 0.8 strain - 1.1 if energy < 0.12 |
| maw | terror: F + 0.4; struggle: resist + 0.1 |
| echo | speak: 0.1 + 0.6 quell - 0.4 resist + 0.6 [spoke < 12 s]; silence: 0.9 resist + 0.3 will; rage: Ag + 0.3 aggressive + 0.2 proud - 0.3 F - 0.1; despair |
| any other kind | `NEUTRAL` (`:199`): struggle: resist; panic; plead; endure; watch; despair |

The device state the mind reads directly is small: `st.gem`, `st.flow` (frame), `st.grow` (cocoon); everything else
reaches her through her body, her `med`, the events and the company.

### 9.6 Choosing and holding a mode (`_choose` `:839-863`, `_pick_mode` `:1185-1218`, `_set_mode` `:866-884`)

```python
for each mode k with sc[k] > -1:
    if k == "despair" and cur != "despair" and now - cm.despair_t < 60: sc[k] = -1      # despair spaced
    sc[k] += U(0, 0.15)                                                                   # a little noise
    if k == cur:  sc[k] += (grip - 0.3 - 0.2 ext) if due else (0.15 + grip)              # grip = 0.2 will for RESISTING
    else:         sc[k] -= 0.3 (1 - age/40) if she left k age < 40 s ago                # variety
best = argmax
```
`_pick_mode` order: a forced mode (`rt["force"] = [mode, until]`, set by `_force` from events and touches) holds while
it lasts and the kind has it; talking with the player (`mgr.engaged[id] > now`) -> mode "talk" (not in fog, not in the
Maw); else keep the current mode until `rt["re"]` unless "sharp" (fear rose > 0.2 since the last second, or an alien came
within 4.5 m); when due, the current mode must win again with a widening handicap (`ext`). Hold times: a new mode
`U(6, 20) x (1 + 0.3 will if RESISTING)`; a mode that wins again when due `U(6, 14)`. `_set_mode` stamps the old mode
(`cm.did`, `despair_t`), sets `rt["cm"]`, `rt["mode"] = HM_OVER.get((kind, m)) or SPEC[m][0]`, `ah["m"]`, brings the
next line forward to 1.5-4 s, thinks (60%) the mode's thought.

Mode classes (`:201-203`): `RESISTING = (struggle, resist, break, silence, shield, haze, rage)` (struggle bursts, will grip,
the will channel, winded), `URGENT = (panic, wake, wake_panic, claustro, terror)` (line gap 5 s, eyes wide, no murmur
limit), `QUIET = (dream, doze, limp, faint, collapse)` (no gaze, no walking, no face).

### 9.7 `SPEC`: each mode's body signs and voice (`:142-185`) - the browser contract

`mode: (hold.m sent, struggle sg, sag sa, eyes ey, (min, max) s between its lines or None, gaze, shout kind)`

```
struggle   (struggle 0.85 0.05 1.0 (9,16)  alien  -)      panic      (panic 1.0 0.0 1.0 (5,9)    dart   -)
plead      (plead   0.15 0.05 1.0 (8,14)  alien  -)      call       (call 0.25 0.05 1.0 (7,12)  human  help)
muffled    (call    0.3  0.05 1.0 (9,15)  human  -)      endure     (endure 0.08 0.2 0.3 (16,25) down  -)
watch      (watch   0.02 0.05 1.0 (14,22) up     -)      count      (count 0.03 0.15 0.6 (16,25) up    -)
watch_gems (watch   0.0  0.1  1.0 (14,22) up     -)      dizzy      (sag 0.05 0.75 0.4 (10,16)  -      -)
faint      (faint   0.0  1.0  0.0 None    -      -)      cold       (endure 0.2 0.3 0.6 (12,20) down   -)
despair    (despair 0.1  0.6  0.4 (12,22) down   -)      dream      (dream 0.0 0.7 0.0 None     -      -)
wake       (panic   0.95 0.0  1.0 (5,9)   dart   help)   claustro   (claustro 0.9 0.0 1.0 (6,11) dart  help)
listen     (listen  0.0  0.1  0.5 (16,25) -      -)      numb       (drift 0.0 0.5 0.3 (18,25)  -      -)
work       (work    0.1  0.2  0.7 (16,25) down   -)      resist     (resist 0.7 0.05 1.0 (10,16) -     -)
weep       (despair 0.1  0.45 0.4 (12,20) down   -)      whisper    (talk 0.05 0.1 0.9 (10,16)  fellow -)
slump      (slump   0.0  0.8  0.3 (16,25) down   -)      shield     (shield 0.3 0.05 1.0 (10,18) up    -)
relive     (relive  0.1  0.2  1.0 (10,18) up     -)      drift      (drift 0.0 0.5 0.35 (18,25) -      -)
haze       (haze    0.3  0.4  0.4 (12,20) -      -)      calm       (calm 0.0 0.4 0.4 (20,25)   -      -)
wake_panic (panic   0.95 0.0  1.0 (5,9)   dart   help)   doze       (doze 0.0 0.7 0.0 None      -      -)
hum        (hum     0.0  0.15 0.6 (16,25) up     -)      break      (break 0.6 0.05 1.0 (9,15)  -      -)
breathless (sag     0.05 0.7  0.5 (14,22) down   -)      walk       (walk 0.1 0.15 0.8 (16,25)  -      -)
stumble    (resist  0.9  0.3  1.0 (6,10)  down   -)      collapse   (faint 0.0 1.0 0.0 None     -      -)
terror     (terror  0.9  0.0  1.0 (5,9)   alien  -)      speak      (speak 0.1 0.1 0.9 (8,14)   -      -)
silence    (silence 0.3  0.05 1.0 (14,22) alien  -)      rage       (struggle 0.85 0.0 1.0 (8,14) alien -)
limp       (limp    0.0  1.0  0.0 None    -      -)      talk       (talk 0.05 0.05 1.0 None    player -)
HM_OVER = {("organ", "weep"): "hum"}     # weeping at the organ, the hum goes on
```
The `hold.m` sent must be one of the 32 documented modes (`docs/hollow.md:133-135`; the browser's `MODES`,
`web/js/hollow/poses.js:32-65`; test `DOC_MODES`). A new mind mode maps onto one of them (e.g. `numb` -> "drift").

### 9.8 What the device did: `EVENTS` (`:213-245`), `EV_KEY`, `EV_MODE` (`:246-248`), `_event` (`:1067-1120`)

`event: (mode forced, seconds, line key ("%s" = the kind's line prefix, then "frame"), feelings [(emotion, amount, why)],
memory once per hold (text, valence, importance))`

| event | forced mode, s | line key | feelings | memory | emitted by |
|---|---|---|---|---|---|
| gem | watch_gems 8 | frame.gem | fear .06, disgust .12 | "My blood was drawn up into the swollen gland above me and set into a jewel" -0.8/.85 | frame (`gem_ev`, `dev_frame.py:278-279`) |
| faint | faint 6 | %s.faint | fear .15 | "I fainted in %(noun)s" -0.6/.6 | frame, body (`devices.py:962-963`) |
| dizzy | dizzy 8 | %s.dizzy | anxiety .15 | - | frame |
| cold | cold 10 | frame.cold | discomfort .2 | - | frame |
| tingle | - | frame.tingle | anxiety .1 | - | frame |
| wake | wake 14 | %s.wake | fear .35, surprise .5 | "I woke inside %(noun)s - the thing that held me had failed" -0.7/.8 | berth (`dev_berth.py:83`), cradle (`dev_cradle.py:364`) |
| crack | - | cocoon.crack | fear .12, discomfort .15 | "They cracked a crystal off the shell..." -0.7/.75 | cocoon (`crack_ev`) |
| taken_home | relive 10 | memory.taken_home | guilt .5, fear .25 | "The needles read my town out of my head - now they know the way to %(town)s" -0.9/.95 | memory |
| taken_kin | relive 10 | memory.taken_kin | guilt .5, fear .3 | "The needles took %(kin)s's face out of my head" | memory |
| taken_face | relive 8 | memory.taken_kin | guilt .35 | "The needles took faces out of my memory" | memory |
| taken_map | relive 10 | memory.taken_map | guilt .4 | "The needles read every road I know out of my head" | memory |
| mark | terror 5 | maw_mark | fear .3, anger .2 | "They burned their mark into the back of my left hand" -0.85/.9 | maw |
| feelers | - | maw_feelers | fear .2, disgust .2 | - | maw |
| through | - | maw_through | fear .1 | - | maw |
| slump | slump 8 | loom.slump | sadness .1 | - | loom |
| pulse | work 6 | loom.pulse | fear .3, anger .1 | "The crown burned through my head when I fought it" | loom (`dev_loom.py:104`) |
| stumble | stumble 4 | wheel.stumble | fear .1 | - | dynamo |
| collapse | collapse 10 | wheel.collapse | fear .2 | "I collapsed on their wheel" | dynamo |
| speak | speak 8 | echo.speak | fear .15, anger .1 | - | echo |

Overrides: `EV_KEY = {("cradle","wake"): "cradle.wake_panic", ("dynamo","faint"): "wheel.collapse", ("dynamo","pulse"):
"loom.pulse"}`; `EV_MODE = {("dynamo","faint"): "collapse", ("dynamo","pulse"): "walk", ("organ","dizzy"): "breathless",
("cradle","wake"): "wake_panic", ("memory","pulse"): "panic"}`.

Side effects in `_event`: feelings scaled by `(1 - 0.5 quell)`, fear/anger aimed at `ah.by`; hope: gem -0.02, pulse
-0.04 (and `ah["resist"] = 0`, `cm.pulse_t`), any `taken_*` -0.08 (and `"hive:<id>"` like -0.1, `cm.read_t`), mark -0.05
(captor like -0.15, fear +0.1), wake +0.2 (the thing failed: a chance); speak sets `cm.speak_t`. A forced mode applies
only if the kind has it (`_force` `:887-892`). In fog only `wake` speaks. The line waits (queued 5 s) if she spoke < 2.5 s
ago. Unknown words: nothing, except `work` (10%: the thought `loom.work`).

### 9.9 Her will against the device (`_will`, `:1221-1233`)

```python
for flag, mode, kind in (("resist","resist","loom"), ("shield","shield","memory"), ("break","break","organ"),
                         ("silence","silence","echo"), ("resist","resist","dynamo")):
    if her kind == kind:
        v = clamp(0.25 + 0.4 will + 0.15 courage + 0.2 stub - 0.4 quell - 0.3 tired - 0.2 ex) if in that mode
            else ah[flag] * 0.6                                  # it eases off when she stops
        ah[flag] = round(clamp(v), 2) if v > 0.02 else 0.0
```

| flag | the device reads it | effect |
|---|---|---|
| `ah["resist"]` (loom) | `dev_loom.tick` `:86`, `:100-104`, `:109` | her hands slow (`eff` x0.4); a crown pulse every `PULSE_GAP` 8 clock s (and `PULSE_RT` 4 real s), then the flag is cleared |
| `ah["shield"]` (memory) | `dev_memory.tick` `:251-260` | reading x(1 - 0.7 shield); a "shield" event (dead) every 12 s |
| `ah["break"]` (organ) | `dev_organ.tick` `:100-104` | every `BREAK_GAP` 10 s: `st.brk` +0.6, alarm +0.05, a noise "chorus" 1.0, fx `hollow_chord broken`; the flag cleared |
| `ah["silence"]` (echo) | `dev_echo.tick` `:108-129` | voice kept x(1 - 0.7 silence); forced lines spaced x(1 + silence); above 0.5, a chance `0.6 silence` the line is held in |
| `ah["resist"]` (dynamo) | **nobody** | theatre (pitfall 0.6) |

### 9.10 Her lines (`_line` `:388-409`, `_say` `:430-446`, `_queue/_flush` `:449-473`, `_mode_line` `:1239-1263`)

* Keys: `"<LINE_KIND.get(kind, kind)>.<mode>"` (`_mode_key` `:373-376`; `LINE_KIND = {"dynamo": "wheel"}`; the Maw's every
  mode -> `maw_feelers`); `"<kind>.enter"`; event keys; shared keys (`alien_near`, `alien_leaves`, `kin_seen`,
  `fellow_seen`, `townsfolk_seen`, `rescuer_seen`, `rescuer_plea`, `transfer`, `items_gone`, `freed_*`,
  `rescued_thanks`, `home_longing`, `despair_general`, `reply_*`, `greet`, `cage.*`). For despair/weep, 35% a
  `home_longing`/`despair_general` line first.
* `_line(H, key|keys, n, cat=None, silence=False, **fmt)`: the first key `captive_lines.LINES` has -> `CL.pick(mgr, key,
  n, cat, **fmt)`; a line with a leftover brace or "..." -> the plain `FALLBACK` (`:68-98`) by key, by mode part, else
  `"_"`. `silence=True`: "..." means no line at all (the echo's "silence" mode).
* Names (`_fmt` `:531-547`, cached 120 s): `town` (her home), `kin` (`_kin` `:486-517`: spouse, children, parents,
  siblings, else a friend liked > 0.45; living, named), `captor` (the designation of `ah.by`/`taken.by`, only one of the
  Hollow), `device` (the kind's noun without "the "); plus `name` where a caller passes it. `captive_lines.fill` adds her
  own `full`/`first`/`job`; a missing name reads as `NAMES` (`captive_lines.py:1009-1010`: name "friend", rel "love",
  kin "Mother", device "machine", captor "that thing", town "my town"...).
* Spacing: `LINE_GAP` 8 s (5 s urgent), `EVENT_GAP` 2.5 s, one routine line in the whole world per `VOICE_GAP` 1.2 s
  (`_VOICE`, `:1236`), mode lines `x1.6` rarer with the player > 40 m away (`_far_factor`), in fog only `muffled` (and
  queued `.enter`); a line queue of 4 (`[key, fmt, due, until, shout]`). `SPEC[mode][6]` shouts ("help") are heard as
  noises by people (guards investigate cries for help); the castes ignore captives' noises.
* `captive_lines.pick` (`:1077-1080`): a `(plain, strong)` pair at random from the key's list (or the speaker's category
  list: `alien_near`, `alien_leaves`, `greet` are split by `category(n)` from `sentient/ai/display_lines.py`: afraid, angry,
  calm, curious, shy, plus "despair" when the caller asks), the strong variant 3 in 4 when `rating.mature(mgr)`.
  `think(key, n)`: a thought from `THOUGHTS[key]` (no variants). Unknown key -> "...".
* Table sizes today: 137 line keys (3 split), 4-8 pairs each; 107 thought keys. Lines exist for every mode of every kind
  that has a line gap; thoughts lack only `cradle.doze` and `organ.faint` (they fall back to nothing).

### 9.11 The body signs, gaze and face (`_step` `:1276-1314`, `_gaze` `:1317-1353`, `_face` `:1369-1407`)

* `sg` (struggle) toward `SPEC.sg x burst x (1 - 0.5 tired)`: bursts for RESISTING/claustro/wake/terror/stumble
  (`sin(1.7 t)`), panic jitter (6 Hz), cold shivering (9 Hz); x0.5 in the berth (slow motion); >= 0.9 for 0.4 s after a
  touch (flinch). `sa` (sag) toward `SPEC.sa + 0.4 tired + 0.3 sed` at 0.5/s; `ey` (eyes) toward `SPEC.ey x (1 - 0.5 sed)
  x (1 - 0.3 tired)`, wide for URGENT, >= 0.9 in the memory loom, <= 0.5 in the cradle. `n.anim = "walk"` on the wheel
  unless QUIET.
* Gaze every 0.5 s: the player while talking; someone from outside for 30 s after hope flared; else by `SPEC` gaze:
  alien (within 14 m), human, dart (random flicks between them), down, up, fellow (`rt["fe"]`), player.
* Face: QUIET none; URGENT scared; despair/weep crying; resisting angry (or pain/scared by which is stronger); relive
  sad; plead/call/muffled worried; dizzy/breathless/cold/slump pain or uneasy; drift/numb/calm bored ("blank in the
  haze"); work/walk/hum/speak sad or worried; watch/count/listen uneasy; endure pain or worried; haze sleepy; the cradle
  sleepy 0.7. Never `NO_FACE = (smitten, blushing, dreamy, playful)` (`:1357`, `:1406-1407`).

### 9.12 Feelings, hope and relations (`_feelings` `:896-954`)

| what | how |
|---|---|
| the restraint | `discomfort` toward 0.2 + 0.5 pain (rate .05) when pain > 0.1 or kind in (frame, cocoon, maw), why `PAINS[kind]` (`:957-960`) |
| the procedure | frame: fear toward 0.25 + 0.4 plasma when plasma > 0.25 or loss > 0.12; cocoon: discomfort 0.3 + 1.5 (1 - bone) when bone < 0.9; organ: discomfort 0.25 + 0.4 hoarse when hoarse > 0.3; loom/dynamo: discomfort 0.25 + 0.4 strain when strain > 0.3; memory: anxiety 0.35 |
| one of them within 6 m | fear toward `(0.3 + 0.35 (1 - courage)) (1 - d/6) (1 - 0.6 quell) x CASTE_FEAR` (+0.25 if `for_me`), disgust 0.2 |
| the haze | fear, anger, anxiety x `(1 - (sed + 0.5 hush) 0.02 dt)` each second (the Hush Cradle's purpose) |
| hope | drifts toward `_hope_base` = clamp(0.72 - 0.1 days - 0.35 hush - 0.1 sed + 0.1 cheerful + 0.15 will + 0.1 courage, 0.05, 0.9) at 0.02 dt; below 0.5: sadness toward (0.5 - hope) 0.9 |
| defiance | `stub > 0.45` and a captor: anger toward 0.45 stub at it |
| relations, once a minute | captor: like -0.02, trust -0.02, fear +0.01 (down to like -0.8); `"hive:<id>"`: like -0.02, fear +0.01 |
| winded `cm.ex` | +dt/25 in RESISTING/claustro/wake/wake_panic/stumble, +dt/15 in panic/terror, else -dt/40 |
| the scar's peak `pk` | max fear seen |

Hope moves elsewhere: someone from outside first seen (240 s gap) +0.35; a promise of help (`reply`) +0.2; a human
touch +0.15; rescued +0.3; back after time away -min(0.3, 0.15 away/GAME_DAY); the gate found sealed -0.1 (floor 0.05).

### 9.13 Entry, transfer, return, strip, touch, release

* `on_enter` (`:1421-1480`, from `devices._put` after the strip and `Kind.on_enter`): fear 0.45 + 0.35 (1 - courage) at
  `by`, anxiety .35, disgust .2 ("it's grown, not built"), anger .35 if proud + aggressive > 0.5; `by` like -0.25, trust
  -0.3, fear +0.2; `"hive:<id>"` like -0.2, fear +0.15; a memory ("They put me in %s in %s" -0.85/.9, or "... again"
  -0.7/.6 if this kind is in her scar's kinds); the situation belief `SIT.record(n)`: `b >= 0.9`, kind captive, by,
  realised; `_scar_note`; the `"<kind>.enter"` line now (shouted if fear > 0.7) or queued 3-5 s if she was just moved or
  just spoke (not in the Maw); a thought; the first time in the hive the "hive" thought; the first mode at once; the
  next mode line no sooner than 5-9 s.
* `on_transfer` (`:1483-1503`, `devices.transfer` only: the Maw's onward move): fear .25, anxiety .3, a memory if the
  kind changes, the "transfer" line, `cm.xfer_t`. A Keeper's rotation does **not** use `transfer`: release "transfer"
  (no reaction) -> the tether's moods -> `put` -> `on_enter`.
* `on_return` (`:1506-1531`, back in the world after > 0.5 game h): hope falls; stasis: "Time went by without me in %s";
  else sadness, loneliness, "Hours in %s, and nobody came" (if away > 2 h); a thought; a fresh mode at once.
* `on_stripped` (`:1545-1566`, `manager.strip`): fear .15, sadness .2, anger if proud; a memory once a day; the
  `items_gone` line queued 6-14 s later; a thought.
* `on_touch` (`:1569-1624`, every sensation with a `source`; the device's own `touches` have none and never reach
  here): one of the Hollow -> fear .25 (+.2 if it hurt), disgust .35, relation, a forced panic (fear > courage) or
  struggle (or the kind's nearest resisting mode) for 4 s, 50% an `alien_near` "afraid" line (not in the berth); a human
  -> surprise, then fear and a worse relation if it hurt, else hope .3, +0.15, the gaze; a stranger's touch the
  ordinary appraisal took as "welcome" has its affection/joy taken back.
* `on_release` (`:1628-1716`): `why` in freed (the player), rescued (anyone else), power, gone, escape, admin, capture;
  death/transfer -> nothing; capture -> belief lowered, nothing else. A rescuer (`by` not one of the Hollow, why
  freed/rescued): joy .45, gratitude .6, hope .5, like +0.4, trust +0.35, fear/anxiety x0.75; the rescuer NPC remembers
  and feels pride. How she takes it, `max` of (+U(0, 0.2)):
  ```python
  flee   = 1.1 F + 0.5 anxious + 0.4 (1 - courage) + 0.3 [an alien within 14 m]
  relief = 0.35 + 0.4 kind + 0.3 cheerful + 0.3 [rescuer]
  rage   = 1.1 Ag + 0.6 aggressive + 0.4 proud + 0.3 courage - 0.35
  shaken = 0.7 scar + 0.6 S + 0.3 anxious - 0.3 willpower + 0.5 weak
  ```
  `n.d["hollow_off"] = {t, how, why, kind, held, by}`; `rescued_thanks` or `freed_<how>`; memories; then
  `_after_release` (`:1724-1756`) tries in order: gone/admin or weak > 0.55 -> `Disoriented`; flee or power/escape ->
  `HollowFlee` (alien within 14 m) then `HollowEscape("away")`; rage -> `Emote rage` + escape; shaken -> `Emote despair`;
  else 65% escape; finally `Disoriented` 3-5 s - the first one `switch_ok` and `start` accept. `ah["dazed"]` is not
  read (pitfall 0.6).
* `on_release_record` (`:1768-1801`): out of the world - a memory in her saved mind, the scar, the belief, `hollow_off`
  `how: "far"`.

### 9.14 The lasting harm (`scar_level` `:1805-1816`, `_scar_note` `:1819-1846`, `flashback` `:1849-1902`)

`n.d["hollow_scar"] = {"sev", "t", "hive", "kinds" (<= 12 here; holds keeps <= 8), "pk", "since", "fb", "fb_m", "n"}`
(shared with `holds._scar` `holds.py:367-380`, which combines `sev` as `1 - (1-old)(1-new)`). While held, every 30 s:
`target = clamp(0.2 + min(0.35, 0.35 held/(4 GAME_DAY)) + 0.06 len(kinds) + 0.25 pk)`; `sev = max(level now, target)`.
It halves every `SCAR_HALF` = 5 game days once she is out. `flashback(H, n, trigger, src)`: not held, level >= 0.08, 120 s
apart, chance `clamp(1.5 level x FLASH_W[trigger] + 0.15)`; fear, anxiety, a memory once a day, a `FLASH` line
(screamed at level > 0.6 for alien/ship), a thought, and `Flee` from an alien or Mask seen at level > 0.35. Callers:
`hooks.seen_by` (an alien or a worn Mask seen: `hooks.py:312-317`), the town watch, `holds._flashbacks`.

### 9.15 Talk: `persona_clause` (`:1964-2093`) and `reply` (`:2212-2352`)

* Persona (for the language model; '' for anyone never held; no rating rule appended): `P_DEVICE[kind]` (`:1924-1950`;
  a generic sentence for an unknown kind), `_p_body(n, kind)` (`:2125-2154`, per-kind body sentences, plus "drugged and
  slow" when sedation > 0.4 or hush > 0.5), "Right now you are <mode words>", who took her (`P_HOW`) and when, her home,
  the other women (`_p_others`), her dominant feelings, what she knows of them (`P_KNOW`), `P_COLD`; the berth adds
  "muffled, broken words", the crown "a whisper". Out cold: "reply only with ...".
* `reply` (template answers): by intent (`Q_INTENTS` `:2192-2201`, then `social.classify`): help (bitter lines `BITTER`
  when hope < 0.2, 60%; else `reply_help`, hope +0.2), greet, name, where, who, long, alien, insult, flirt/compliment ->
  `reply_default` with anger/sadness, follow (`action: "follow"` only when loose in the halls, liked > -0.3, fear < 0.9),
  stay/bye, thanks, feel (her mode words), else `reply_default`. In the berth's fog: `berth.muffled` whatever is asked.
* Panel words: `mode_words(n, mode)` (`:1911-1920`): `WORDS[(kind, mode)]` (`:251-280`), else `PLAIN_WORDS` (`:281-292`).

### 9.16 Each kind, read by her mind (the matrix)

| kind | modes | device words she reacts to (dead words) | `med`/`st` read | will written | specials |
|---|---|---|---|---|---|
| berth | struggle panic muffled plead endure watch dream despair wake | wake | fog (power, `on`) | - | stasis: only muffled lines, sg x0.5, perception every 3 s, no line on a touch, reply muffled |
| frame | struggle endure count plead call watch_gems dizzy faint cold despair | gem faint dizzy cold tingle | plasma, loss, `st.gem`, `st.flow`, `cm.gems` | - | discomfort always; fear of the draw |
| cocoon | claustro endure muffled plead listen numb despair | crack | bone, `st.grow` | - | discomfort always; holds without power (`needs_power = False`); free_s 8 |
| loom | work resist weep whisper slump | pulse slump (work: 10% thought) | strain, grip, `cm.pulse_t`, fellows within 3.6 m | resist -> slower hands, crown pulse | crowned; `fed = False` |
| memory | shield panic plead relive drift despair | taken_home taken_kin taken_face taken_map (shield read) | `cm.read_t` | shield -> slower reading | eyes held open; `ah["dazed"]` unread |
| cradle | drift haze calm wake_panic despair doze | wake (-> wake_panic) | sedation, hush | - | eyes half shut, sleepy face; damps fear |
| organ | hum break weep breathless endure despair faint | faint (hum breathless break) | hoarse | break -> chord breaks, alarm | weep shown as hum; freeing her: `on_alarm("chord")` |
| dynamo (lines "wheel") | walk resist stumble despair collapse | collapse stumble faint (walk) | strain, energy, grip | resist (unread) | walks in place; crowned; `fed = False` |
| maw | terror struggle | feelers mark through | - | - | discomfort always; lines all `maw_*`; no entry line; never "talk"; not capacity |
| echo | speak silence rage despair | speak (silence voice) | `cm.speak_t` | silence -> slower voice, lines held in | the device says lines in her mouth (pitfall 0.7) |

---------------------------------------------------------------------------------------------------------------------

## 10. Captives not in a device: loose, caged, led, crowned

### 10.1 Loose in the halls or shut in a pen (`captive_mind.candidates`, `:2416-2546`)

Reached through `hooks.human` (`hooks.py:68-86`) for anyone with `n.d["taken"]` who is not held, tethered, crowned or
carried, awake, inside the hive's bounds + 3 (outside the walls she is an ordinary escapee; > `ESCAPED_R` 140 from the hive
the manager frees her, `manager.py:1127-1131`). The generic captivity (`sentient/ai/situation.py`, `Brain._captive`:
search, calls, pleading, breaking out) adds its own candidates alongside; town-bound actions (Sleep, Work, Vend, BuyAt,
FetchFood, DrinkAt, UseFixture, WarmUp, SitAt, ChangeClothes, Travel, Visit, GoTo, Patrol, Farm, Gather, Build,
UpgradeStation, StoreItems, SeekCompany) are multiplied by 0.08.

| candidate | score | when |
|---|---|---|
| (feelings) | fear toward (0.3 + 0.35 (1-courage)) (1 - d/10); relation every 20 s | one of them within 10 m |
| (the cage) | a `cage.enter` line when she comes to be in a pen | stage loose -> pen |
| `HollowEatGel` | 0.9 + min(0.8, want) | a gel bowl within 7 m (in her own pen's cells), `want > 0` |
| `HollowRefuseGel` | 0.75 + min(0.4, -0.3 want) | a bowl, `want <= 0`, 90 s since the last refusal/meal |
| `HollowComfort` (other=) | 0.6 + 0.6 kindly + min(0.4, 0.3 need) + 0.4 [kin] - 0.5 F | fear < 0.8, 60 s apart; a captive within 7 m, awake, `need = fear + 0.8 max(sad, grief) + 0.3 [she is held] >= 0.35` |
| `HollowPace` | 0.45 + 0.3 impulsive + 0.3 anxious + 0.2 willpower + 0.4 anxiety + 0.15 [hope > 0.4] - 0.6 (1 - energy) | in a pen, fear < 0.85 |
| `HollowLieDown` (rain=) | (0.5 night / 0.15) + 0.8 tired + 0.3 rain + 0.25 cold - 0.6 F | night, tired > 0.55, rain on a surface pen, or cold |
| `HollowGrieve` (pen=) | 0.45 + 1.5 (0.4 - hope) + 0.4 S | hope < 0.4 |
| `HollowEscape` (mode="away") | 1.25 + 0.4 belief + 0.3 F - 0.9 [tried the gate < 300 s ago] - 0.5 [an alien within 6] | loose (not in a pen), the hive has a `gate_in` |
| `Cower` | 1.35 + 0.5 F (+0.2 if hiding already) | loose, an alien within 10 m (16 if hiding), courage < 0.5 or fear > 0.6 |
| `HollowFlee` | 1.3 + 0.4 F (+0.2) | the same, braver |
| `Hide` | 1.1 + 0.4 F | an alien within 22 m and fear > 0.35 |
| `HollowHail` (target=) | 1.4 + 0.3 hope + 0.2 F | a person from outside within 30 m, no alien within 6, 40 s apart |
| (thoughts, scar) | | every 45 s |

`_gel_want` (`:2385-2400`): `hungry = 1.3 hunger + 0.9 thirst + 0.35 [ate before]`; `disgust = 1 + 0.2 proud + 0.2 refined
+ 0.15 aristocratic - 0.2 rough - 0.2 destitute - min(0.45, 0.12 refusals) - min(0.3, 0.1 days) - 0.3 hush (+0.5 before
the first refusal or meal)`; `want = hungry - disgust`. Hope here is `_loose_hope` (`:2549-2559`), eased 5% a decision
toward `clamp(0.75 - 0.1 days - 0.35 hush + 0.1 cheerful + 0.15 willpower, 0.05, 0.95)`, then the minimum of that and the
situation's own hope.

The actions (`:2576-3132`, all `@A.register`ed, all refuse to start while she is held): `HollowEatGel` (kneels, eats one
from the stack: `body.consume(food)`, disgust, shame, a memory the first time, `cage.gel_eat`), `HollowRefuseGel` (arms
crossed, her back to it, `cage.gel_refuse`), `HollowComfort` (to the bars beside her, two lines `cage.comfort`, the other's
fear/anxiety/loneliness x0.85, hope +0.12/+0.05, liking both ways, a `COMFORT_REPLY` from her 60%), `HollowPace` (2-4
legs between the pen's farthest cells, `cage.pace`), `HollowLieDown` (asleep at night or tired: energy back; wakes at once
with one of them within 3 m; `cage.rain`/`cage.night`), `HollowGrieve` (`cage.despair`/`despair_general`/`home_longing`,
sadness eases a little), `HollowEscape` (to `gate_in`; at the doors: pounds, shouts, `captive_try(npc, "door")`, fear,
hope -0.1, a memory, `hollow_gate` time; three turn-backs before reaching it -> "They guard the gate", the same block;
an open gate -> on as any escape), `HollowFlee` (16 blocks straight away, a scream `alien_near/afraid`, cornered ->
`flee_fail`), `HollowHail` (to the person, `rescuer_seen` then `rescuer_plea`, shouted beyond 6 m, kneels/prays within 4).

### 10.2 On a tow tether (`holds.Tethered`, `holds.py:729-901`) - every Keeper move in the world

While a Keeper leads her between devices, her brain runs `Tethered` only (`holds.candidates` `:1932-1946`). Her mood is
re-chosen every 5-9 s (`tether_mood`, `:688-714`):
```python
comply = 0.3 + 0.6 F (1 - courage) + 0.3 shy + 0.3 agreeable + 0.5 tired + 0.4 hurt + min(0.5, dur/600) + 0.2 (1 - hope)
plead  = 0.25 + 0.3 kind + 0.3 anxious + 0.3 (1 - courage) + 0.3 sad
resist = 0.2 + 0.5 courage + 0.5 proud + 0.5 rebellious + 0.4 anger + 0.2 freedom - min(0.4, dur/900) - 0.4 tired
panic  = 0.8 F + 0.4 anxious - 0.3 courage + 0.25 [dur < 40 s]
fight  = 0.8 anger + 0.7 aggressive + 0.4 courage - 0.55 - 0.4 tired   (only if health > 0.4 and energy > 0.2)
# + U(0, 0.15) each, +0.1 for the current mood
```
`leash_res` per mood (comply .12, plead .3, resist .85, panic .6, fight .9) -> `holds.drag_of` -> the Keeper's pace (1.0
slack .. 0.45) - the only way her will reaches an alien today. Lines `tether_<mood>` (panic is a "help" shout; seen by
someone: `rescuer_plea`). Slung (out cold) she is carried; awake 8 s in the sling she is set down and led.

### 10.3 Under a Thrall Crown (`holds.Crowned`, `holds.py:1467-1711`)

* On: `crown_on` (`:1714-1790`; also by `devices._put` for `CROWNED = ("loom", "dynamo")`, `devices.py:52`, `:481-486`):
  `crown = {"hive", "by", "t", "grip": 0.85, "g0": 0.85, "task", "will": clamp(0.1 + 0.3 willpower + 0.15 courage + 0.1
  rebellious), "pulse": 1.0, "n": 0}`; surprise, fear, anger, a memory, `crown.on`; out of a device she switches to
  `Crowned`.
* What it wants (`_assign` `:1407-1436`, re-checked every 8-14 s or when the task fails `_task_ok` `:1390-1404`):
  hunger or thirst > 0.6 -> the nearest vine (remembering the task it interrupts); a task with `until` in the future
  (an order: `crown_task(H, n, task, hold)` `:1907-1928`) -> kept; a still-valid device/vine task -> kept; energy > 0.12
  -> the nearest free seat from `_work_devs` (`:1352-1368`: looms then the wheel, the wheel first when power < 0.6;
  skipping broken, off, jammed, recently unreachable `bad`); else stand at its `at` or the nearest spawn point.
* Walking: a steady `CROWN_PACE` 1.35 m/s, `go(max_nodes=6000)` (no ramp legs); three failures mark the device `bad`
  for 90 s. At a device: `H.devices.put(npc, dev, by=crown.by, how="crown")` - the device takes over, the crown stays.
  At the vine: `_serve` portion after portion (2.5-4 s) until hunger and thirst <= 0.35 (5 at most).
* Her will (`_will` `:1323-1341`, once a real second, only when not in a device):
  `rate = (0.0012 + 0.0055 willpower + 0.004 anger + 0.0025 max(sad, 1 - hope) + 0.0015 min(1, worn_h/24) + 0.002
  rebellious + 0.0015 proud) x (1 - 0.6 tired)` per clock second.
  Grip (`_crown_grip` `:1312-1320`): `g0 x (0.75 + 0.25 clamp(reach/0.6)) x (clamp(power/0.3) if power < 0.3)`.
  `will > grip` -> a breakthrough (`_break_kind` `:1257-1272`: freeze, stagger, plea, claw, bolt for `gate_out` within
  90 m), 1.5-6 s of her own, then `pulse` (`:1285-1309`: `will x0.3`, `g0 +0.02` up to 0.97, head pain +0.35, fear, a
  `crown.pulse` line). Whispers every 12-22 s (`crown.walk`/`crown.wait`, 35% `loom.whisper` to a held or crowned woman
  within 4 m).
* Off (`crown_off` `:1793-1875`): prised by a rescuer (convulsions, sedation, headache, the inert crown to the rescuer,
  `holds._alarm` +0.35 and `on_alarm("freed")`), slack at power <= 0.05 or a dead Cantor, quietly when the hive moves her.
* In a device the crown's grip still tracks power and reach but her will does not grow (`_crown_step` `:1893-1894`); the
  device's mind (`captive_mind`, `c["grip"]`) has her will.

---------------------------------------------------------------------------------------------------------------------

## 11. Interactions

### 11.1 Captive and captive

| channel | where | what happens |
|---|---|---|
| seeing others held | `_scan` `fel` (held/taken percepts within 20 m, <= 8), `_people` `:1016-1046` | kin (or a friend liked > 0.45, a romance > 0.4): sadness .35, anger at her captor, fear for her, a memory once per hold, `kin_seen` with `{kin}`/`{rel}` (shouted beyond 6 m), every 300 s per kin; a woman of her town: `townsfolk_seen` (600 s, 50%); anyone: `fellow_seen` (300 s, 30%) |
| the murmur | `_VOICE` (`:1236`) | one routine line in the world per 1.2 s: a full hall murmurs, it does not shout |
| whispering at the looms | loom mode `whisper` (a fellow within 3.6 m), gaze `fellow` (`rt["fe"]`) | lines `loom.whisper` |
| the crown's whisper | `Crowned._whisper` `holds.py:1617-1635` | 35% `loom.whisper` to a held/crowned woman within 4 m |
| comfort in the pens | `HollowComfort` | the other's fear/anxiety/loneliness x0.85, hope +0.05..0.12, liking and trust both ways, a reply |
| the persona | `_p_others` `:2157-2174` | "X, whom you love, is held here too" / "Other women are held near you" |
| missing | - | no captive frees, warns, guides or plans with another; no shared knowledge (that the gate is sealed, where the vine is); no rivalry or dependence; no crowd behaviour (a hall rising when the power fails) |

### 11.2 Captive and alien

| channel | where | what happens |
|---|---|---|
| one of them close | `_feelings`, `_people` `:975-988` | fear by distance, caste (`CASTE_FEAR`) and the haze; within 4.5 m once: fear, relation, a "sharp" re-choice, 70% `alien_near` (by her temper's category, `despair` when hope < 0.2); leaving past 9 m: 50% `alien_leaves` |
| it has come for her | `_for_me` | plead and resist pull harder; fear +0.25 |
| its touch | `on_touch` | fear, disgust, a forced struggle/panic 4 s, a line |
| its deeds | `on_enter`, `_event` (mark, pulse), `on_stripped`, relations a minute | like/trust down, fear up for `by` and `"hive:<id>"` |
| loose | candidates | Cower, HollowFlee, Hide, the gate (they guard it) |
| led | `Tethered` | her mood sets the Keeper's pace (`drag_of`) |
| crowned | `Crowned` | her will breaks through; the crown pulses |
| the alien's side | sections 5, 7 | it reads her `med` (Cantor, Wright), hunger (Keeper), position (the mark), `carries` (the strip reflex), `stage_of` (loose); **it never reads her mode, emotions or will**: no alien quiets a frantic woman, answers a plea, punishes a broken chord or moves a breaking voice - only the loom's crown punishes, mechanically |

### 11.3 Captive and people (the player, rescuers, her town)

* `hu` (any other person within 32 m who is not one of them nor held): hope +0.35 the first time in 240 s, surprise,
  `rescuer_seen` (shouted "help" beyond 7 m; muffled in the pod); then `rescuer_plea` every 12-20 s within 12 m (loud
  when > 6 m and no alien within 10); gaze to them 30 s; `despair` loses 0.35 while they are within 20 m; `call` +0.65.
* Talk: `reply`, `persona_clause`; `mgr.engaged` -> mode "talk".
* Loose: `HollowHail`; the `follow` answer when loose in the halls.
* People (`town_watch.py`): `_saw_held` (`:920-960`: horror, disgust, anger and grief if she is theirs, a memory once a
  day, a report; a tether: a kidnapping witnessed, guards go for the holder); rescue intents -> `HollowFree`
  (`:1416-1472`): to her device's stand, 6-11 s of noisy work (a "bang" noise 0.5 every 2 s - Sentinels converge on it),
  `free_slot_by` -> "rescued" -> `on_freed`; works for every holding kind without change.
* The player: the panel's `free` (every holding kind), `halt` (frame), `jam` (dynamo); the NPC menu's `free`/`device`
  (`hooks.menu` `:484-504`).

### 11.4 The alarm

| source | level | `on_alarm` | file:line |
|---|---|---|---|
| a screech | +0.3 | "screech" at the place | `alien_actions.py:1153-1158` |
| a captive freed from a device (player or people) | +0.35 | "freed" (nid, by) | `manager.py:861-869` via `devices.free_slot_by` |
| freed from a tether or crown | +0.35 | "freed" | `holds.py:383-398` |
| an escape (> 140 from the hive) | +0.2 | - | `manager.py:900` |
| one of the hive's people dies | +0.5 | **-** (no mind is told) | `hooks.py:397` |
| the dynamo jammed | +0.1 | "noise" at the anchor; noise "bang" 0.85 | `dev_dynamo.py:180-188` |
| a voice freed from the organ | - | "chord" (nid, by) | `dev_organ.py:176-182` |
| a broken chord | +0.05 | - (noise "chorus" 1.0) | `dev_organ.py:113-125` |
| a frame halted | +0.05 | - | `dev_frame.py:421` |
| a hive block broken by the player | +0.25 door/bars, else +0.03 | "noise" at the block | `manager.py:1441-1451` |
| decay | -dtc/600 a beat | | `manager.py:1066` |

`on_alarm(H, hive, why, nid, by, pos=None)` (`alien_mind.py:905-930`): returns at once for an alarm the player raised in
creative mode; the place is `pos`, else the captive, else the culprit; every Sentinel, Keeper and Cantor **in the world**,
and any other unit within 30 m of the place, gets `rt["alarm"] = {why, nid, by, pos, t}` and the interrupt "alarm".
Kept `ALARM_FRESH` 60 s. Answers: Sentinel converge 1.55 + 0.2 obey; Keeper subdue 2.0 (freed and loose) or converge
1.4 / 1.2 within 40; Reaper converge 1.2 within 30; Cantor screech 2.2 (not for a screech). Out of the world nothing
happens. The level itself only gates screeches.

---------------------------------------------------------------------------------------------------------------------

## 12. What is emergent today, and what is scripted

Emergent (decided from what the mind knows, with no script):
* Each captive's behaviour is a continuous competition of scored modes built from her temperament (tags, stats, values),
  body (pain, energy, sedation, consciousness, blood loss, temperature), her device's toll (`med`), time held, hope,
  the company (which caste is near, whether it is doing something to her, kin, townswomen, someone from outside), with
  noise, hysteresis, variety and wear-out. Two women in the same frame behave differently and change over the days.
* Closed loops: resisting at the loom -> slower hands (fewer parts) -> crown pulses -> will knocked back, grip up ->
  fewer breakthroughs; shielding slows the Memory Loom -> fewer lures and faces later -> weaker Masks; silence at the
  cistern -> voices kept later -> weaker lures; breaking the chord -> alarm; the cradle's hush accumulates (`quell`) ->
  less resistance, less hope, more drift on the next shift; hope ebbs with the days and flares at a human face; the
  scar outlives the hold (flashbacks at the sight of them, the green light, the hum).
* The castes choose from drives (each unit's own, +-0.12 around its caste), perception (`_look`), the hive's polled
  states, claims and the alarm; the brain's habits learn per unit.
* The Cantor rotates from `med` thresholds and the hive's needs (power, lumen, capacity, known towns); the Memory Loom's
  readings and the Echo Cistern's voices feed the Masks' lures; organ voices feed reach -> ships, raids, crown grip.
* Rescue chains emerge: a captive's call for help -> a guard investigates -> a rescue intent -> noisy work -> a Sentinel
  converges.

Scripted or hard-coded (the levers to open up):
* Per-kind `if/elif` chains: `cantor._stock` (`:199-217`), `alien_mind._wright` (`:516-534`), `_drone` (loom only),
  `HollowTend` (`:2009-2010`, `:2051-2093`), `captive_mind._kind_scores`, `_feelings`, `_p_body`, `_will`, `PAINS`,
  `P_DEVICE`, `WORDS`, `KIND_MODES`, `EVENTS`, `first_station`, `_prefill` fav, `DOCTRINE_WANTS`, `holds._work_devs`,
  `CROWNED`, `cantor._order` crowned kinds.
* Fixed thresholds and chances: the rotation limits (0.55, 0.72, 0.85...), berth 15%, pens 30%, looms 25%, doctrine
  lists; time in a device is never weighed.
* The hive never reacts to a captive as a person: no alien reads her mode, fear, will or health beyond `med`; no
  individual memory ("this one fights the chord: the cradle"); no punishment, reward, calming or example-making beyond
  the loom's automatic pulse.
* The hive's level-of-alarm, `parts` and `money` drive nothing; gems and parts go to vaults and stop there.
* Captives never act together, never free one another, never pass on what they learned.
* The watched hive (in the world) and the unwatched one follow different rules (pens, staffing, instant moves).
* Lines are table picks by mode/event (no composition); thoughts likewise; the language model only answers talk.

---------------------------------------------------------------------------------------------------------------------

## 13. Pitfalls in full

### 13.1 Scale and routing (a vast, multi-deck factory)

1. **One ramp, two levels.** `manager.level` (`:145-147`), `manager.waypoints` (`:149-160`), `HollowAction._ramp_legs`
   (`alien_actions.py:874-895`) and `route` (`:863-872`) know `ramp_top`/`ramp_bottom` only. Every caste action goes
   through `route`/`far_go`; give them a deck graph (connector cells per pair of decks) and keep `route`'s contract
   (`self.via` legs, `max_nodes` per leg).
2. **The captives' and the crown's walks use plain `go`** with fixed budgets: `Crowned` 6000 (`holds.py:1552`, bolt
   4000 `:1668`), `HollowEscape` 6000 (`captive_mind.py:2933`), `HollowFlee` 2000 (`:3064`), `HollowHail` 900 (`:3091`),
   `HollowEatGel` 700 (`:2591`), `HollowComfort` 500 (`:2716`), `HollowPace` 300 (`:2795`); the town watch's
   `HollowFree` 4000 (`town_watch.py:1437`); `HollowSubdue` 1500 (4000 when `known`, `alien_actions.py:1297-1298`).
   The current hive already needs 4000-10500 nodes from the gate to its devices (`map_layout.md`, test output). A crown
   that cannot reach a seat marks it `bad` and stands; an escapee that cannot reach the gate fails and re-decides.
3. **The activation cap**: 48 + 40 NPCs alive at once, nearest first within 72 m (`manager.py:1134-1157`). Beyond it a
   captive is out of the world: no mind, no events, no lines; **the browser draws her device empty** - device visuals
   animate only occupants present in the snapshot (`web/js/hollow/devices.js:1926-1939`, e.g. the berth's lid stands open
   when `f.occ[0]` is missing, `:637-638`). Prioritise activation by what the player can see (deck, line of sight), or
   give out-of-world occupants a body-less tile animation.
4. **Keeper throughput.** 2-4 Keepers; an order is a walk, a fetch and a lead (~a minute of clock time). A cycle of
   frame -> cradle -> frame is two moves per ~15 game hours per captive: with ~100 captives in the world that is ~13 moves
   a game hour against ~3-5 the Keepers can make (estimate). Out of the world every move is instant.
5. **The watched hive moves less.** Pens empty and the wheel/looms are staffed only from out-of-world captives
   (`cantor.py:229`, `:267`, `:279`); inside the hive with the player, pens fill and stay full (only the gallery draws
   from them; Keepers feed them).
6. **The power/lumen loop is coarse.** A deficit is covered in full while any lumen remains (`manager.py:1050-1054`);
   power falls only when lumen is 0, then by `(need - made)/300` a clock second; at 0.05 every powered device lets go
   at once (`power_fail`) and every crown goes slack - a hive-wide mass release. Thirty new kinds with `draw` will make
   this cliff likelier; design the draw budget.

### 13.2 Orders and allocation

7. One order per captive (every writer checks the id). A rotation is not posted while another order for her exists
   (even a stale gallery order) - she waits until it is carried out or dropped (`GAME_DAY`).
8. `cantor._order` ignores `crown_task`'s result (`cantor.py:120-126`): a crowned woman whose task is refused gets no
   order.
9. Fallbacks ignore condition: `HollowLead._route` (`alien_actions.py:1513-1519`), `_arrive` (`:1698-1706`), `_bg_orders`
   (`alien_mind.py:1083-1086`) all fall back to `H.first_station` (cradle only if hush < 0.3, else the doctrine's kinds).
   A drained or voiceless woman can be put straight back to work; give `first_station` the rotation's `to` list, or a
   condition filter.
10. `DOCTRINE_WANTS` sends read women to the Memory Loom (a wasted trip, `dev_memory.py:241-249`), and never weighs time
    in a device (`since` unused at `cantor.py:196`).
11. `_free_dev` shuffles with the global `random` (`cantor.py:139`): allocation is not reproducible from the hive seed
    even though the Cantor's own rng is.
12. `PEN_ROOM = 3` (`alien_actions.py:40`) duplicates `hive_gen SLOTS["pen"]`; change both together.

### 13.3 Minds and devices

13. Unknown event words are dropped (`captive_mind.py:1069-1073`); dead today: organ `hum/breathless/break`, dynamo
    `walk`, memory `shield/read`, echo `silence/voice`. Add every word a new kind emits to `EVENTS` (or accept it is
    only informational) and check `EV_MODE` targets exist in the kind's modes (`_force` refuses otherwise).
14. An event's forced mode applies only if the kind has that mode (`_force` `:887-892`); otherwise only its line, feelings
    and memory happen (`frame.faint` stands in for any kind without `<kind>.faint`).
15. The dynamo's `ah["resist"]` and the memory's `ah["dazed"]` are written and never read; `med.memgap` is only persona
    text. A will channel must be read by the device or it is theatre.
16. A device that makes her speak must keep her line spacing (`_cm(n)["line_t"] = now`) or the mind will speak over it
    (the echo, pitfall 0.7).
17. `fed = False` kinds: nothing feeds a held worker in the world; the crown only feeds her when she is out of a device.
18. `captive_mind.tick` runs once a real second but `dtc` can be large after a lag; `dt` for feelings is capped at 5 s
    (`:1157`); a device's `tick` must integrate its own `dtc` in closed form (framework rule).
19. `n.hollow_cm` is not saved: after a reload hope restarts from `_hope_base`, the variety/spacing memory is empty, the
    line queue is lost. Once-per-hold memories survive (`ah["fl"]`).
20. The browser poses only the 32 documented `hold.m` modes (`poses.js:32-65`, unknown -> neutral) and the `hold.k` poses
    it knows (unknown -> standing): a new mode must map onto a documented one through `SPEC[m][0]`, a new pose needs a
    `poses.js` case.
21. `_mode_key` gives the Maw's every mode the key `maw_feelers`; a kind that wants its own keys per mode must not be
    special-cased like that.
22. The Cantor reads `med` from `n.d["med"]` in the world and `sm["med"]` out of it: a new `med` field must be mirrored
    (the framework copies `n.d["med"]` to `sm["med"]` every tick, `devices.py:902-905`) and drift outside its device
    (`dev_cradle.OUT`, `IN_CRADLE`) or nobody ever recovers from it.

### 13.4 Content boundaries: where the code enforces them (keep every gate)

| rule | gates in the minds' code |
|---|---|
| adult women only (`target_ok(sex, age, alive)`, `ADULT` 18, `__init__.py`) | `_look` spec (`alien_mind.py:135`); `stun` (`alien_actions.py:396-397`); `take` (`:427`); `HollowSubdue._ok` (`:1260-1266`); `HollowLead.begin` (`:1352`); `_lure_target` (`alien_mind.py:838`); `crown_on` (`holds.py:1728`); `devices._refuse` (`devices.py:445-446`), `put_record` (`:516-517`); `_update_held` lets go "admin" (`:841-842`); `_crown_step` (`holds.py:1885-1886`); `cantor._pick_victim` (`cantor.py:570`); `manager.take` (`:700`), `abduct_record` (`:740`) |
| never a blow at a minor | `minor()` (`alien_actions.py:294-302`); `HollowFight.start` (`:1205-1206`); foe dropped (`alien_mind.py:305-306`); intruder fights skip children (`:376-377`, `:686`) |
| items, never clothing | `manager.strip` skips `cloth:` (`:598-601`); `carries` (`alien_actions.py:279-287`); `loose_items` (`:2184-2185`); the player is never stripped (`strip` `:475`) |
| intimate parts never touched | `devices._update_held` drops a `touches` entry whose part is intimate or unknown (`devices.py:879-883`; intimate: chest, pelvis, buttocks); **direct** `b.parts[...]["pain"]` / `b.sense(...)` in a kind's tick are not filtered - use only head, neck, back, arms, forearms, hands, abdomen, thighs, shins, feet |
| nothing sexual | lines and thoughts scanned (`tests/test_hollow_lines.py:87-95` vocabulary, girls, slang, length; checks `:243-258`); captive mind texts (`tests/test_hollow_captive_mind.py:51-53` `FORBIDDEN`); no rating rule in personas (`captive_mind.py:1964-1967`); `NO_FACE` (`:1357`); a stranger's "welcome" touch reinterpreted (`:1593-1597`); `reply` flirt -> `reply_default` with anger (`:2314-2317`); Masks deflect (`alien_mind.py:1169-1170`) |
| the panel never starts or intensifies harm | panel actions: `free` (every holding kind, `devices.py:1101-1104`), frame `halt` (`dev_frame.py:407-428`), dynamo `jam` (`dev_dynamo.py:157-166`); `restart` and `unjam` are the hive's only (`Frame.restart` has no panel path; `_unjam` refuses the player `dev_dynamo.py:209-213`); new kinds: `act` must refuse every other verb |
| no device kills | frame `STOP_LOSS` 0.32, cocoon `BONE_FLOOR` 0.6, loom/dynamo `DRAIN_FLOOR` 0.05 (framework); the minds never deal damage beyond the lash's stun (`stun` stops when she is down) |
| creative mode | `player_hidden` in `_look`, `_wounds`, `candidates`, the Sentinel's hearing, `on_alarm`, `reply`, `watchers`, `looked_at`, `_dais`, `HollowScreech.begin`, `HollowFight`, `dev_maw._twitch`, `manager.on_block_broken` |

---------------------------------------------------------------------------------------------------------------------

## 14. How to add a new kind - the minds' side

The framework side (block, bones, procedure, blueprint, browser) is `map_framework.md` section 21. Everything below is
what the minds need so the new kind is *used* by the hive and *lived* by the woman in it.

### 14.1 Checklist

**A. The hive's mind (who puts her in, when she comes out, who tends it)**
1. Who is put in: `cantor.DOCTRINE_WANTS` (`cantor.py:148-154`); `manager.first_station` order (`manager.py:852-853`);
   `manager._prefill` favourites (`manager.py:497-498`). Labour driven by a crown: `devices.CROWNED` (`devices.py:52`),
   `holds._work_devs` kinds (`holds.py:1357`), `cantor._order`'s crowned kinds (`cantor.py:120`), `cantor._staff`'s
   `want` (`cantor.py:240-244`).
2. When she comes out: a branch in `cantor._stock` (`cantor.py:199-217`) on a `med` field or a `taken` flag, with `to`
   and `why`.
3. Recovery: the field's outside drift and cradle rate (`dev_cradle.OUT`, `IN_CRADLE`; framework), the cradle's rested
   test (`cantor.py:207-208`), `cantor._rested` (`:271`), `gallery._rested` (`gallery.py:105-107`).
4. Service: a polled predicate on the kind (a method plus a module shorthand, like `Cocoon.ripe`/`dev_cocoon.ripe`); a job
   in `alien_mind._wright` (`:508-534`), `_drone` (`:612-617`) or `_keeper`; its duration and animation in
   `HollowTend.begin`/`step` (`alien_actions.py:2009-2010`, `:2044`); its effect in `HollowTend._do` (`:2051-2093` -
   dispatch by `kind_ext(dev["kind"], job)`, not by a module name); the unseen fallback in `Kind.work`
   (`unseen(H, dev) and has_caste(H, hive, "wright")`).
5. Noise: which player or people's acts on it are heard: `hive["alarm"] += x` and/or `alien_mind.on_alarm(H, hive, why,
   nid, by, pos)` (creative mode is handled inside).
6. Its product: who counts it and who uses it (today gems, parts and money stop at the vaults).

**B. The captive's mind (`captive_mind.py`)**
1. `KIND_MODES[kind]` (`:187-198`): 4-7 modes; every mode has a `SPEC` entry (`:142-185`) whose `hold.m` is documented.
2. `_context` (`:661-721`): read the kind's new `med` field into `c`; fold it into `tired`/`weak` if it tires her.
3. A `_kind_scores` branch (`:767-836`), built on the drives `d` and `c`.
4. `EVENTS` (`:213-245`) for every word the kind's `tick` emits (or reuse words); `EV_KEY`/`EV_MODE` (`:246-248`).
5. A will channel: the `_will` table (`:1225-1226`) **and** the device reading the flag (plus a background constant like
   `dev_memory.BG_SHIELD`).
6. `_feelings` branch (`:903-915`), `PAINS[kind]` (`:957-960`).
7. `WORDS[(kind, mode)]` (`:251-280`); `PLAIN_WORDS[mode]` (`:281-292`) for a new mode.
8. `P_DEVICE[kind]` (`:1924-1950`); a `_p_body` branch (`:2136-2151`).
9. A new mode: `RESISTING`/`URGENT`/`QUIET` (`:201-203`), the `_face` lists (`:1378-1401`), `on_touch`'s resisting
   fallbacks (`:1605`), `_step` specials (`:1280-1308`).
10. `LINE_KIND` (`:200`) if the lines use another prefix.

**C. Lines (`captive_lines.py`)**: `"<kind>.enter"` and `"<kind>.<mode>"` for every mode with a line gap, and every event
key: >= 4 `(plain, strong)` pairs, <= 110 characters, plain pre-modern speech, only the names `{name} {rel} {full} {first}
{town} {captor} {kin} {device} {job}`, nothing sexual, women not "girls"; `THOUGHTS` >= 3 per key (header rules
`captive_lines.py:1-25`). The castes need nothing: `choir_assign {device}` uses the kind's noun.

**D. Tests**: `tests/test_hollow_lines.py:46-58` `DEVICE_MODES[kind]` (enter, every mode, every event key); every new
mode reachable in `tests/test_hollow_captive_mind.py` (`scen()` `:304+`); a unit test with the work-devices fakes for the
will channel; `tests/test_hollow_aliens.py` for a new job.

**E. Docs and browser**: `docs/hollow.md` (the captive's mind, the castes' jobs, the device table, `hold.m` if new);
`web/js/hollow/poses.js` for a new pose; the panel shows the server's `words`.

### 14.2 Worked example: the Ichor Still, minds side

`map_framework.md` 21.2 builds the kind `still` (a seated woman under a ribbed hood; a warm mist draws a salt-sweat into
lumen cells; `med["salt"]` capped at 0.7; `st {"on", "flow", "salt"}`; a `dizzy` event; `halt` for the player and
`restart` for the hive). Here is what makes the hive use it and the woman live it. Names and numbers are placeholders.

`cantor.py` - when she comes out, and when she is rested:
```python
# _stock, beside the organ branch (cantor.py:203-204)
            elif kind == "still" and med.get("salt", 0.0) >= 0.6:
                to, why = ("cradle", "berth"), "parched"
# the cradle's rested test (cantor.py:207-208): ... and med.get("hoarse", 0.0) < 0.3 and med.get("salt", 0.0) < 0.15 \
# _rested (cantor.py:271): if med.get("plasma", 0.0) > 0.25 or ... or med.get("salt", 0.0) > 0.3: continue
DOCTRINE_WANTS["harvest"] = ("frame", "cocoon", "still", "frame", "organ", "memory", "loom", "berth")
```
`manager.py` - `first_station` (`:852`): `"harvest": ["frame", "still", "cocoon", "berth"]`; `_prefill` (`:497`):
`"harvest": ("frame", "cocoon", "still")`. `gallery._rested` (`:105`): `... and float(med.get("salt", 0.0) or 0.0) <
0.3`. (Mind pitfall 13.9: `first_station` will still happily put a parched woman into a still - filter it.)

`alien_mind.py` - the Wright restarts a halted still (a branch in `_wright`'s loop, `:516-534`):
```python
        elif kind == "still" and st.get("on") is False and occupied and power > 0.15:
            nid = next((x for x in dev.get("occ") or () if x), None)
            o = ctx.active.get(nid) if nid else None
            med = (o.d.get("med") if o is not None else (ctx.index.get(nid) or {}).get("med")) or {}
            if float(med.get("salt", 0.0)) < 0.5:
                jobs.append((1.15 * (0.6 + tend * 0.6), dev, "restart"))
```
(its thought text at `:544-545` is keyed by job: "The frame is still..." - make it per kind.)

`alien_actions.py` - `HollowTend._do` dispatches by the device's own kind (`:2053-2061`):
```python
        if self.job == "restart":
            fn = kind_ext(dev["kind"], "restart") or ext("dev_" + dev["kind"], "restart")
            done = False
            if fn is not None:
                done, _ = call(fn, H, hive, dev, npc.id, what="the Hollow: a device restarted")
```
(`Still.restart(H, hive, dev, by)` bound, and `dev_still.restart(H, hive, dev, by)`, share the signature.)

`dev_still.py` - the will she brings against it, read by the device, and a word for her when a cell drops:
```python
BG_BRACE = 0.25                                   # (out of sight she still holds a little back)

def _rate(hive, dev, brace=0.0):
    if not dev_on(dev) or not (dev.get("st") or {}).get("on", True):
        return 0.0
    return clamp((power_of(hive) - 0.1) / 0.2) * (1.0 - 0.4 * clamp(brace))
# tick:  rate = _rate(hive, dev, f_(ah.get("brace")))  ...  if ah.pop("cell_ev", None): evs.append("cell")
# bg:    _rate(hive, dev, BG_BRACE)
# _drop: for _, nid in occupied(dev): (the live occupant's) n.d["ahold"]["cell_ev"] = True     (as the frame's gem_ev)
```

`captive_mind.py`:
```python
SPEC["brace"] = ("resist", 0.5, 0.05, 1.0, (10.0, 16.0), None, None)      # hold.m "resist": a documented mode
RESISTING = ("struggle", "resist", "break", "silence", "shield", "haze", "rage", "brace")
KIND_MODES["still"] = ("endure", "struggle", "brace", "plead", "dizzy", "watch", "despair")
EVENTS["cell"] = ("watch", 6.0, "still.cell", [("disgust", 0.12, "they wring their lumen out of me")],
                  ("The still wrung a cell of their lumen out of me", -0.6, 0.6))
WORDS.update({("still", "endure"): "enduring the hood", ("still", "struggle"): "fighting the hood",
              ("still", "brace"): "holding herself against the mist", ("still", "plead"): "begging for water",
              ("still", "dizzy"): "dizzy and parched", ("still", "watch"): "watching the drops run down the hood",
              ("still", "despair"): "sagging under the hood"})
PLAIN_WORDS["brace"] = "bracing herself"
PAINS["still"] = "the hood and the hot mist"
P_DEVICE["still"] = ("You sit under the hood of an Ichor Still, ribbed chitin over your head and shoulders, cuffs at your"
                     " forearms. A warm mist rolls over your skin and draws the salt and water out of you; the still drips"
                     " it away to make their lumen. You can try to hold yourself against it.")

# _context, after the med fields (:683-684)
    c["salt"] = mf("salt", 0.0)
# _kind_scores, before the default return (:835)
    if kd == "still":
        salt = c["salt"]
        return {"endure": d["endure"] + 0.05, "struggle": d["resist"] * 0.7,
                "brace": d["resist"] * 0.8 + c["will"] * 0.3 + (0.2 if c["new"] else 0.0) - salt * 0.4,
                "plead": d["plead"], "dizzy": d["weak"] * 1.1 + salt * 0.9 - 0.45,
                "watch": d["watch"] + 0.1, "despair": d["despair"]}
# _feelings, beside the other kinds (:903-915)
    elif kd == "still" and c["salt"] > 0.3:
        m.approach("discomfort", 0.25 + c["salt"] * 0.5, 0.04, None, "my lips are cracked and my mouth is dust", w, now)
# _will's table (:1225-1226): add ("brace", "brace", "still")
# _face's resisting list (:1384): add "brace";  on_touch's fallbacks (:1605): add "brace"
# _p_body (:2136-2151)
    elif kd == "still" and mf("salt", 0.0) > 0.35:
        out.append("The mist has drawn the water out of you: your lips are cracked, your head pounds and you are parched.")
```
The kind's `dizzy` word needs nothing new: `EVENTS["dizzy"]` forces `dizzy` (the still has it) and says `still.dizzy`
(else `frame.dizzy`).

`captive_lines.py` - every key below with four pairs or more (two shown), and `THOUGHTS` with three or more:
```python
    "still.enter": [("A hood - they're lowering a hood over me - it's so hot!", "A hood - gods, it's like an oven under here!"),
                    ("What is that mist? It's on my skin and it stings.", "What the hell is that mist? It stings - it's in my skin!")],
    "still.brace": [("Hold it in. Don't let it wring you dry.", "Hold it in, damn you. Don't let it wring you dry."),
                    ("Not one more drop. Not one.", "Not one more bloody drop. Not one.")],
    "still.plead": [("Please, water. Just a sip of water.", "Please - water, for gods' sake, just a sip."), ...],
    "still.watch": [("Every drop that runs down that pipe is me.", "Every drop down that pipe is me. Every bloody drop."), ...],
    "still.cell":  [("Another cell. That's me in there, glowing.", "Another cell. That's me in there, glowing, damn them."), ...],
    # still.endure, still.struggle, still.dizzy, still.despair likewise
THOUGHTS: "still.enter": ["An oven with a lid.", "It wants the water in me.", "Don't panic. Panic sweats."], ...
```

Tests: `tests/test_hollow_lines.py` `DEVICE_MODES["still"] = ["enter", "endure", "struggle", "brace", "plead", "dizzy",
"watch", "despair", "cell"]`; `tests/test_hollow_captive_mind.py` `scen()` - add `"brace"` to the resisting scenario
(`:328`); a work-devices test: brace 1.0 draws 40% slower than brace 0.0 over the same hour, `cell` reaches her mind as
`watch`; an aliens test: a Wright restarts a halted still with a woman in it. Docs: the device table, the Wright's jobs,
the captive's mind (brace shows as `resist`).

### 14.3 Other recipes

* **A new event word**: emit it from `Kind.tick` (a thing that happens in `work` sets a flag in the live occupant's `ah`
  and the next `tick` emits it: `gem_ev`, `crack_ev`); add `EVENTS[word]`; give it lines; list it in the test's
  `DEVICE_MODES`. Keep it rare (`every(ah, key, now, gap)` and a real-time `_ready` floor as the kinds do).
* **A new mode**: `SPEC` (a documented `hold.m`), `KIND_MODES`, the class tuples, `_face`, `WORDS`/`PLAIN_WORDS`, lines and
  thoughts, `scen()`.
* **A new will channel**: the `_will` table, the device's read, a background constant, a test (pitfall 13.15).
* **A new alien job**: the predicate, the job tuple and weight in the caste's function, the claim key (`"dev:<id>"`),
  `HollowTend` duration/anim/effect, an unseen fallback, a test.
* **A new order destination**: `HollowLead._route` and `_arrive` and `_noun` (`alien_actions.py:1450-1521`, `:1662-1714`),
  `alien_mind._bg_orders` (`:1061-1086`), `cantor._orders` (`:170-181`), `stage_of` (`:305-327`) if it is a new stage.
* **A new hive resource or need**: the field in `manager._found` (`:368-376`) read everywhere with `.get(k, default)`
  (old saves lack it), its writer, its reader (a Cantor decision, a caste's score), `manager.debug` (`:1303-1325`).
* **A new caste**: `CASTES`, `CREW` (`__init__.py`), `units.TOUGH`/`KIT` (`units.py:24-36`), `alien_mind._CASTE`
  (`:862-863`), `on_alarm`'s recipients (`:926`), `captive_mind.CASTE_FEAR` (`:642-643`), `alien_lines.THOUGHTS[caste]`
  (>= 6), `tests/test_hollow_lines.py:80` `CASTE_KEYS`, `web/js/hollow/alien.js` `CASTES` (`:28-38`), the docs' table.

### 14.4 PROPOSAL (not in the code): a per-kind mind contract, so 30+ kinds do not mean 30 x 15 edits

Read with `getattr` so the thirteen existing kinds keep working through today's tables:
```python
class Kind:                                     # devices.py - optional, all default None
    modes = None            # tuple of mind modes          -> replaces KIND_MODES[kind]
    line_kind = None        # line prefix                  -> LINE_KIND
    pains = None            # str                          -> PAINS
    persona = None          # str                          -> P_DEVICE
    words = None            # {mode: str}                  -> WORDS
    will = None             # {mode: ah flag}              -> the _will table (the device must read the flag)
    events = None           # {word: EVENTS-shaped tuple}  -> EVENTS / EV_KEY / EV_MODE for this kind
    def scores(self, c, d, cm, now): ...           # -> the _kind_scores branch
    def feel(self, n, c, w, now): ...              # -> the _feelings branch
    def body_text(self, n, med): ...               # -> the _p_body branch
    def rotate(self, H, hive, dev, slot, nid, med, taken): ...   # -> (to kinds, why) | None: the _stock branch
    def rested(self, med): ...                     # -> True when its toll has healed: joins the cradle test, _rested
    def service(self, H, hive, dev, now): ...      # -> [(weight, job, caste)]: replaces _wright/_drone branches
    def do_service(self, H, hive, dev, job, by): ...   # -> bool: replaces HollowTend._do branches
```
Captive_mind, the Cantor and the castes would ask the kind first and fall back to today's tables. Unused signals worth
wiring into such contracts for emergence: the alarm level; `ah["m"]` and the will flags (an alien could see a woman
fighting the chord); `hollow_scar`; `cm.hope`; `hive["parts"]`, `money`, gems in the vaults (consumers); time in a
device; the hive's per-captive history (who resists where).

---------------------------------------------------------------------------------------------------------------------

## 15. Constants quick reference (the minds)

| constant | value | where |
|---|---|---|
| `CANTOR_EVERY` | 30 clock s | `manager.py:44` |
| `NEAR_EVERY` / `FAR_EVERY` (beat) | 1 / 20 clock s; near = 220 blocks | `manager.py:45-46`, `:1021` |
| `ACTIVE_R`, `HIVE_EXTRA`, `MAX_ACTIVE` | 72, 40, 48 | `manager.py:38-39`, `sentient/sim/npcs.py:63-67` |
| `ESCAPED_R`, `HIVE_R` | 140, 44 | `manager.py:42-43` |
| `PREFILL` | 0.20-0.40 of capacity | `manager.py:51` |
| `TAKE_GAP`, `MISSIONS_MAX` | 0.8-2.2 game days; 2/3/4 | `cantor.py:33-36` |
| rotation limits | plasma 0.55, bone 0.72, hoarse 0.85, strain 0.85; rested plasma<0.12 bone>0.85 strain<0.2 hoarse<0.3 hush>=0.35; berth 15%, pens 30%, looms 25% | `cantor.py:199-217`, `:229`, `:243` |
| `_rested` (staff) | plasma <= 0.25, strain <= 0.3, bone >= 0.8 | `cantor.py:271` |
| order stale | `GAME_DAY` | `cantor.py:165`, `gallery.py:36` |
| `ALARM_FRESH`, `SCREECH_EVERY`, `FOE_FRESH` | 60, 25, 14 clock s | `alien_mind.py:36-38` |
| `REACH`, `LASH_REACH`, `STUN_S`, `ALONE_R`, `PEN_ROOM`, `L_TETHER` | 1.6 m, 2.2 m, 90-150 s, 15 m, 3, 4.2 m | `alien_actions.py:35-40` |
| claim TTLs | person 45, feed 120, dev 60, item 30 clock s | `alien_actions.py:262`, `alien_mind.py:466`, `:513`, `:606` |
| Keeper order lock | 90 s | `alien_mind.py:452`, `alien_actions.py:1817` |
| Keeper waits for another at the gate | 25 s (2 s with none) | `alien_actions.py:1649` |
| `LINE_GAP`, `LINE_GAP_URGENT`, `EVENT_GAP`, `VOICE_GAP` | 8, 5, 2.5, 1.2 s | `captive_mind.py:204-207` |
| `SCAR_HALF`, `FLASH_GAP` | 5 game days, 120 s | `captive_mind.py:208-209` |
| mode hold | new U(6,20) x (1 + 0.3 will if resisting); again U(6,14); despair 60 s apart; variety 40 s | `captive_mind.py:1214-1217`, `:851`, `:860-861` |
| `CROWN_PACE`, `GRIP0`, `POWER_FAIL` | 1.35 m/s, 0.85, 0.05 | `holds.py:70-73` |
| `TETHER_LEN`, `CLAMP_SLACK`, `WAKE_LEAD` | 4.2, 1.2 m, 8 s | `holds.py:59-66` |
| `FED_MAX` | 0.45 | `devices.py:46` |
| `GAME_HOUR`, `GAME_DAY` | 50, 1200 clock s | `sentient/life/memory.py:47-48` |
