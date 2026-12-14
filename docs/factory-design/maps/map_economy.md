# Map: the hive's economy, the game's budgets, and the content boundaries in code

Repository `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` at `6405742`.
Everything below was read from the code (file:line) and, where marked **measured** or **verified**, run in-process
against a real world (seed 4242, size 2048, `hollow: "always"`, 3 hives: h1 large/labor, h2 and h3 medium/archive).
Scratch scripts and raw outputs: `/tmp/claude-0/s/700943689241/scratchpad/factory/` (see the appendix).

Paths are relative to the repository. `H` = `HollowManager` (session.hollow), `hive` = a hive record, `dev` = a device
record, `k` = a `Kind` instance (`KINDS[kind]`), `sm` = an index mirror (`npcs.index[nid]`), `n` = an NPC in the world.
Time: `GAME_HOUR = 50` clock seconds, `GAME_DAY = 1200` (life/memory.py:47-48); at time scale 1 a clock second is a real
second (sim/clock.py:9, `DAY_SECONDS = 1200`).

---------------------------------------------------------------------------------------------------------------------

## 0. Read this first: the twelve things most likely to cause a mistake

1. **148 `.pyc` files are tracked in git** (`git ls-files | grep -c pyc`; .gitignore says "the ones the first upload
   committed stay tracked"). Any Python run without `-B`/`PYTHONDONTWRITEBYTECODE=1` rewrites them (source mtimes differ
   from the committed headers) and dirties the tree. `python -I` *ignores* `PYTHONDONTWRITEBYTECODE` - use `-B`.
2. **The player's panel action is not whitelisted.** `Devices.on_message` passes *any* action string to `k.act(H, hive,
   dev, a, slot, by=player_id, conn)` (sentient/hollow/devices.py:1157-1168). Only each kind's own `act()` decides what
   it accepts. A new kind whose `act()` handles a harmful or hive-only verb exposes it to any client. See section 5.5.
3. **`fields()` is called with `H=None, hive=None, dev={"cfg": cur}`** by `Kind.clean_cfg` (devices.py:180). A new kind's
   `fields()` must read only `dev["cfg"]`, and every field must stay cosmetic (the player sets them).
4. **Confirmed bug, cantor.py:210:** `elif kind == "memory" and A or B` parses as `(kind == "memory" and A) or B`, so every
   *read* captive **in the world** gets a "read" move order out of **any** device every Cantor decision - out of a frame,
   loom, wheel, organ, cocoon, berth, even a Hush Cradle before she is rested (**verified**, section 3.13 a).
5. **Lumen is an almost free battery:** while `hive["lumen"] > 0` any power deficit is covered in full
   (`made = need`, manager.py:1054) whether or not the burn roll happened, and the burn is ~1 lumen per ~120 clock s
   regardless of the deficit's size, and step-size dependent (section 3.3).
6. **Nothing consumes gems, geodes, parts, money or vault items.** `hive["parts"]`, `hive["money"]`, `hive["stats"]`,
   `hive["known_places"]` are written and never read by any decision (section 3.12).
7. **Broken devices are permanent** (`dev["broken"] = True`, devices.py:1203; no code ever clears it) and **a hive never
   dies** (`hive["dead"]` is read everywhere but never set by any code).
8. **No power check at device entry** (`_refuse` devices.py:437-453, `first_station` manager.py:844-858, `_free_dev`
   cantor.py:136-145), and `power_fail` fires only on the downward crossing of 0.05 (manager.py:1058-1060).
9. **Held workers on `fed = False` kinds (loom, wheel) are never fed while held in the world**; only the Cantor's strain
   rotation (needs a free cradle or berth) ends the shift. "No device kills" is per-kind design, not a framework guard
   (section 5.6).
10. **Activation and the near/far beat use horizontal distance only** (manager.py:1150, 1021). In a multi-deck factory
    the people on other decks are activated as if beside the player, up to `MAX_ACTIVE + HIVE_EXTRA = 88` (sec. 4.7).
11. **The far beat does record I/O on the game thread** (`load_record` + `_write` per move/put/finish): measured spikes
    of 14.7 ms for one large hive; 3-5x would exceed the 50 ms tick (section 4.2).
12. **The tests scan every string literal of `sentient/hollow/*.py`** for a sexual vocabulary that includes `breed`,
    `womb`, `fertil`, `ovar`, `pregnan`, `naked`, `nude`, `strip her`, `breast` (tests/test_hollow.py:43-46, 114-130). A
    "human farm" theme must not use reproductive or sexual framing in any name, line or describe text. Client JS strings
    are **not** scanned; apply the same list by hand.

---------------------------------------------------------------------------------------------------------------------

## 1. The hive record (`hollow.json` -> `"hives"[hid]`)

### 1.1 Founding values (`HollowManager._found`, sentient/hollow/manager.py:368-376)

```python
hive = {"id": hid, "seed": seed, "doctrine": doctrine, "size": size, "x", "z", "y", "rot", "hidden", "near": town_id,
        "founded", "year", "why", "name", "alien_name", "visited": False, "found_by": None, "devices": {}, "pens": [],
        "stands": [], "units": [], "captives": [], "cantor": None, "known": {}, "known_places": {}, "lures": {},
        "faces": 0, "power": 1.0, "reach": 0.6, "alarm": 0.0, "lumen": 12, "parts": 0, "vault_q": [], "money": 0.0,
        "stats": {"taken": 0, "freed": 0, "gems": 0, "geodes": 0, "parts": 0, "lost": 0, "missions": 0},
        "missions": [], "dead": False, "a": {}}
```
then `bounds` (386), anchors `a` (390-410: `gate_out`, `gate_in`, `gate_doors`, `pad`, `ramp_top`, `ramp_bottom`,
`nexus`, `skinvat`, `rest[]`, `patrol[]`, `spawn[]`, `vaults[]`, `gullet`, `belts[[x,y,z,dir]]`, `rooms{name: box}`),
device records (411-419; blueprint entries `stand` go to `hive["stands"]`, `pen` and unknown kinds are skipped), pens
(420-423), `chunks` (439). People: `_people` (448-472, `CREW[size]`, `__init__.py:31-35`: small 12, medium 19, large 25
units) and `_prefill` (474-548: 20-40 % of capacity, `PREFILL` 51).

### 1.2 Every hive field: who writes, who reads

| field | type / range | writers (file:line) | readers that change behaviour |
|---|---|---|---|
| `power` | 0..1 | manager.py:1057 (the beat) | device rates (sec. 3.2), `power_fail` 1058-1060, holds.py:1318 (crown grip), holds.py:1356 (crown work order), holds.py:1401 & 1888 (slack <= 0.05), cantor.py:241 (staffing), alien_mind.py:516 (Wright restarts a frame only > 0.15), devices.py:382 & 1113 (tile/panel `pw`) |
| `lumen` | int >= 0, starts 12 | dev_frame.py:370 (+1 a gem), manager.py:1053 (burn) | manager.py:1050 (covers a deficit), cantor.py:241 (staff the wheel when < 8) |
| `reach` | 0..1, starts 0.6 | manager.py:1064 (eases to the organ's want), cantor.py:112 (succession -0.2) | ufo.py:164 (range), ufo.py:1016 (abstract beam odds), cantor.py:317 (ship missions need > 0.35), cantor.py:476 (raid odds), holds.py:1316-1318 (crown grip) |
| `alarm` | 0..1 | + sources sec. 3.7; decay manager.py:1066 | alien_mind.py:371 (Sentinel screech only if < 0.95), alien_mind.py:640 (Cantor screech at an intruder only if < 0.6). Nothing else. |
| `faces` | int | dev_memory.py:293 (+1 a read session), dev_fixtures.py:67 (-1 a face started) | dev_fixtures.py:62, alien_mind.py:572, 754, 1021, alien_actions.py:1089 (skin vat jobs) |
| `known` | {tid: {x, z, t, how, by, name}} | manager.py:816-819 (`learn_town`) via cantor.py:556 (Seeker sight), dev_memory.py:94/106/117/152, manager.py:813 (explorer taken), dev_maw.py:102 (scan) | cantor.py:295-316 (missions), alien_actions.py:2469 |
| `known_places` | {key: {...}} | dev_memory.py:103-157 | **none** (write-only) |
| `lures` | {woman_id: {kin_of, name, rel, voice, t, town}} | dev_memory.py:197-209, dev_echo.py:58-65 (`voice: True`) | alien_actions.py:2901-2925 (a Mask's lure story), dev_echo.py:68-72, dev_memory.py:272 |
| `parts` | int | dev_loom.py:204 | **none** (manager.debug only, 1314) |
| `money` | float | manager.py:641 (`_stow`) | **none** |
| `vault_q` | [item dicts] <= 400 | logistics.py:47-50, 81; manager.py:650; dev_loom.py:218 | logistics.py:78-81, 138-143 (flush every 5 s into loaded vaults) |
| `stats` | counters | manager.py:530, 620, 665, 863, 899; cantor.py:322, 350; dev_frame.py:368-369; dev_cocoon.py:186-187; dev_loom.py:205-206; holds.py:389; ufo.py:876 | **none** |
| `orders` | [{id, to, why, t, (by, bt, holder)}] | cantor.py:128-130, 182; dev_maw.py:136-138; gallery.py:143-172; ufo.py:1350, 1371; alien_actions.py:1532 | alien_mind.py:446-462 (Keepers), cantor.py:157-182 & alien_mind.py:1048-1088 (carried out at once out of the world) |
| `missions` | [{id, kind, unit, tid, state, t0, t, cargo, ...}] | cantor.py:292, 320, 349, 378; ufo.py:1464; alien_actions.py:605-632 | cantor.py:293-315, alien_mind.py:939 |
| `next_take` | clock s | cantor.py:323, 329, 332 | cantor.py:306 |
| `cantor` | nid | manager.py:471, cantor.py:98-101, hooks.py:388 | manager.py:1063 (reach), holds.py:1345 (crowns slack without one), everywhere as `by` |
| `units`, `captives` | [nid] | manager.py:469, 529, 663-665, 895, 1108; ufo.py:874-876; hooks.py:385-386, 412-413 | everywhere |
| `devices` | {dev_id: record} | manager.py:418-419 | everywhere |
| `pens` | [{id, cells, door, outside, inside, surface, occ}] | manager.py:420-423, 570-571, 896-898 | cantor.py:223-233, 288; alien_mind.py:475-490 |
| `gallery` | {cell_key: {id, by, t, studied}} | gallery.py:285, 317 | gallery.py |
| `screech_t` | clock s | alien_actions.py:1154 | alien_mind.py:362 |
| `visited`, `visited_t`, `found_by` | | manager.py:1227-1229 | travel, map |
| `dead` | bool | **never set to True** | read in ~15 places |

### 1.3 The device record (`Devices.make`, devices.py:352-378) and per-kind runtime keys

```python
{"id": "h1:frame:3", "kind", "a": [x,y,z], "f": 0..3, "stand": [x,y,z], "room", "slots": n, "occ": [nid|None]*n,
 "cfg": {}, "st": k.st0(dev), "on": True, "v": 1, "out": 0, "t": founded, "body": [[x,y,z,yaw] per slot], ("walk")}
```
Saved per-kind runtime (all inside `hive["devices"]`, so all in hollow.json): `proc` (frame session, dev_frame.py:129-142),
`held_t` (dev_cradle.py:190-201), `shown` (push throttle state, dev_cradle.py:239-255), `prog`/`made`/`tray_t` (loom),
`sess` (memory dev_memory.py:41-51, echo dev_echo.py:31-41), `chord_t` (organ), `mask`/`mask_t` (skin vat),
`broken` (devices.py:1203). Measured average sizes: frame 480 B, dynamo 418, memory 381, cradle 335, cocoon 332, echo 330,
berth 305, loom 292, organ 276, fixtures 240-260.

### 1.4 The captive's lasting state `med` (record `n.d["med"]`, mirrored to `sm["med"]`)

`plasma` (deficit 0..1), `bone` (0.6..1), `hush` (0..1), `strain`, `hoarse`, `memgap` [{who, until}], `mark`
(True | "scar"), `voice`, plus the blood clock `bl`, `bl_t`, `bmax`, `mt`, `draw` (dev_cradle.py:29-38). The index mirror is
what the background works on (`Kind.bg`), what the Cantor reads (cantor.py:194) and what the panel shows for someone out
of the world (devices.py:1090-1093). Taken record `n.d["taken"]`: `hive, by, t, how, from, town, mark, stage
(taken|held|loose|pen|ufo|gallery), items, known, read, voice, (dev, slot, pen, stand)` (manager.py:655-668,
devices.py:72-84). Measured index mirror per captive: ~1.2 KB.

### 1.5 Persistence

`save()` manager.py:189-207 (`writer.write_json`: C encoder on the game thread, disk on the writer thread,
persist/writer.py:1-20); `restore()` 209-249 (re-stamps every hive from its seed, `_republish` 293-297, rebuilds device
lookups); `_heal()` 251-283 (device occupancy is the truth; index flags `ax`, `pinned`, `taken` rebuilt). Never saved:
blueprints (`H.plans`, rebuilt from the seed), `ahold_rt` (devices.py:818-824), claims, `_chord_rt`, `_twitch`.

---------------------------------------------------------------------------------------------------------------------

## 2. The beat: when everything runs

### 2.1 From the session tick down (sentient/sim/session.py)

* `TICK = 0.05` (session.py:30): 20 Hz. `_loop` 391-408 sleeps to the next tick; more than 0.5 s behind, it drops ticks
  (398-399). `perf["tick_ms"]` is an EMA of `_tick` (406-407), served at `GET /api/perf` (1193, `perf_info` 1366).
* `_tick` (410-483): inbox messages (each in try/except), chunk hooks (each in try/except; `Devices._on_chunk` is one,
  devices.py:266, 413-425), player body, entities, then **every subsystem's `step(dt)` in its own try/except**
  (458-462: `errors.report("the %s step" % ...)`); `HollowManager` is the last subsystem (session.py:194-197).
  Entities are sent every 2nd tick (467), HUD every 10th, chunk maintenance every 200th.
* NPC updates happen in `npcs.step` (sim/npcs.py:1007-1074), **before** the Hollow's step: each NPC in its own
  try/except (`_npc_failed`); a held captive is handed to `H.devices.update_held` (npcs.py:1156-1157), a carried one to
  `H.carried` (1158-1159). Shared per-tick budgets: `PATH_BUDGET = 500` nodes, `SITU_BUDGET = 260` (npcs.py:71-72).

### 2.2 `HollowManager.step(dt)` (manager.py:966-1034)

Every tick, each part in its own try/except: roll and founding (969-973), `devices.step` (974-977: pushes waiting
`hdev_state`, once a real second the open panels' distance check), `ships.step`, `logi.step` (belts within
`WATCH_R + 40 = 136` blocks, vault queue flush every 5 s), `holds.step` (tethers, crowns), `watch.step`.
Then once a real second (998-1001): `_activation` (1134-1157), `_visits`, `_first_sight`, due news, and **per hive**
(1018-1034): `near = hypot(dx, dz) < 220`; a beat every `NEAR_EVERY = 1.0` (near) or `FAR_EVERY = 20.0` (far) clock
seconds, `dtc = min(GAME_DAY, now - last)`, `_hive_beat` in try/except.

### 2.3 `_hive_beat(hive, dtc, now, near)` (manager.py:1036-1131), in order

1. **Power** (1037-1060): see 3.2. `power_fail` on the crossing.
2. **Reach** (1061-1064): `want = clamp(0.25 + 0.15 * voices) if hive["cantor"] else 0.1`, eased by `min(1, dtc/200)`.
3. **Alarm** decays `dtc/600` (1066).
4. **`devices.work(hive, dtc, now)`** (1068; devices.py:1028-1052): every device's `k.work` (try/except; True ->
   `touch`) and every out-of-world occupant's `k.bg` (try/except; a dead or vanished occupant frees the slot).
5. `cantor.advance` (missions over the land) and `alien_mind.bg_hive` (the hive's people out of the world), each guarded.
6. **The Cantor decides** every `CANTOR_EVERY = 30` clock s (1080-1087) - checked only inside a beat.
7. **Gallery** stocked while near, every 30 s (1088-1095).
8. **Mending and escapes** (1096-1131): for captives not in a `med_drift` kind, `dev_cradle.drift` at the outside rates;
   a captive `loose` farther than `ESCAPED_R = 140` from the hive centre has escaped (`escaped`, 871-906).

### 2.4 Cadences actually observed (**measured**)

* Near beat: `NEAR_EVERY = 1.0` equals the outer 1 Hz gate (tick-count based) while the beat test uses the accumulated
  float clock, so about half the near beats miss by a hair: **~0.5-1 Hz** (14-15 near beats in 30 s). Rates are closed
  form in `dtc`, so it is harmless - do not assume exactly 1 s.
* Far beat: every 20 clock s per hive; the Cantor therefore decides every **40 s** far away (30 s near).
* Held captive: `update_held` is called every tick but the full update runs on every other tick, half the held on each
  (devices.py:800-808), the device's `tick` + `captive_mind.tick` once a second (893-910), needs every 5 s (863-868),
  perception every 1.2 s (3 s in stasis) (869-878), touches every 3-7 s (879-883).
* State pushes: `touch()` -> pushed within `PUSH_MIN = 1.2` real s per device (devices.py:44, 1008-1014), only when the
  kind's `shown()` thresholds moved (dev_cradle.py:239-264).

### 2.5 "Server LOD" that already exists

| what | near / live | far / abstract | where |
|---|---|---|---|
| hive beat | 1 s (0.5-1 Hz) | 20 s | manager.py:45-46, 1021-1028 |
| people | in the world within `ACTIVE_R = 72` (horizontal), nearest first, cap `MAX_ACTIVE + HIVE_EXTRA = 48 + 40` | index mirror + `bg` hooks | manager.py:38-39, 1134-1157; npcs.py:63-67 |
| devices | `tick` once a second on the live body | `bg` on `sm["med"]`, closed form; `catch_up` on return | devices.py:138-153 |
| belts / gems on the line | within 96 (`WATCH_R`) gems ride the belt | straight into a vault | logistics.py:23, 84-102 |
| ships | full flight within `LIVE_R = 700` | coarse steps, a roll for the beam | ufo.py:63, 995-1030 |
| effects | `dev_cradle.fx` only within 128 of the player | none | dev_cradle.py:221-236 |
| gallery | stocked within 120 | nothing | gallery.py:33, manager.py:1089 |
| chores unseen | Wright restarts/cracks live | done by `work()` when `unseen()` (> 80 blocks) and a Wright exists | dev_cradle.py:51, 204-218; dev_frame.py:338-340; dev_cocoon.py:156-157 |

---------------------------------------------------------------------------------------------------------------------

## 3. The economy

### 3.1 The ledger

| resource | produced by (rate) | consumed by | effect / read by |
|---|---|---|---|
| **power** 0..1 | Lumen Dynamo: 0.35 per walker on her feet (manager.py:1044-1047); lumen covers any deficit (1050-1054) | `need = 0.02 + sum(k.draw x occupied slots)` (1038-1049) | every device's rate, power failure, crowns (3.2) |
| **lumen** (int) | +1 per gem a Harvest Frame drops (dev_frame.py:370) | ~1 per ~120 clock s of any deficit (manager.py:1050-1053) | the power deficit; the Cantor staffs the wheel at < 8 (cantor.py:241) |
| **gems** (items) | frame: 1 per 250 ml of plasma (dev_frame.py:85, 317-341) | none | vault (logistics) + `stats.gems` |
| **geodes** (gem items) | cocoon: 1-4 large gems per crack after up to 48 held hours (dev_cocoon.py:50-54, 62-82) | none | vault + `stats.geodes` |
| **parts** (items + counter) | Labor Loom: 1 per seat-hour at full efficiency (dev_loom.py:23, 142-187); neural silk 45 %, chitin plate 35 %, lumen cell 20 % (34) | none | vault + `hive["parts"]` + `stats.parts` |
| **money** | stripped wallets (manager.py:602-622, 641) | none | - |
| **stolen items** | strips (manager.py:592-632), hauls (alien_actions.py:487-500) | none | vault / `vault_q` |
| **gel** | Nutrient Vine pods refill over 2 game h (dev_vine.py:15, 76-82) | a meal or a bowl takes 0.2 (16, 38-74) | captives' hunger and thirst |
| **faces** | +1 per Memory Loom session (dev_memory.py:293) | skin vat start (dev_fixtures.py:62-67) | a worn Mask's new face (Masks go on lure missions) |
| **known towns** | Seekers' sight (cantor.py:532-556), Memory Loom (home, towns, guild map), explorers taken (manager.py:807-813), the Maw's scan (dev_maw.py:97-104) | - | mission targets (cantor.py:295-316) |
| **known_places** | Memory Loom (dev_memory.py:98-159, <= 24 a session) | - | **nothing** |
| **lures (+voice)** | Memory Loom kin (<= 6 a session, adult women only, dev_memory.py:162-212); Echo Cistern marks them `voice` (dev_echo.py:58-65) | - | a Mask's lure story (alien_actions.py:2901-2925) |
| **reach** 0..1 | Choir Organ voices: want 0.25 + 0.15 per voice while a Cantor lives (manager.py:1061-1064) | succession -0.2 (cantor.py:112) | ship range and odds, raid odds, crown grip |
| **alarm** 0..1 | freed +0.35, escaped +0.2, rescues +0.35, screech +0.3, halt +0.05, jam +0.1, broken chord +0.05, a death +0.5, blocks broken (3.7) | decays 1/600 per clock s | two screech gates only |
| **stock** (captives) | missions, ships, prefill | escapes, rescues, deaths | capacity left gates missions (cantor.py:285-288, 305-306) |
| **condition** (`med`) | devices wear it (plasma, bone, strain, hoarse) | cradle, outside drift | Cantor rotation thresholds (cantor.py:199-217) |

Item values (items.py:136-139, 408-415): quartz 8, amethyst 25, topaz 25, ruby 40, sapphire 40, emerald 45, diamond 90;
lumen cell 18, chitin plate 9, neural silk 6, gel 0.5, thrall crown (inert) 120, hive sigil 60, tow tether 40.

### 3.2 Power in numbers

```python
# manager.py:1037-1060 (abridged)
made, need = 0.0, 0.02
for dev in hive["devices"].values():
    if dev["kind"] == "dynamo" and not st.get("jam") and not dev.get("broken"):
        occ = occupied slots; walking = int(round(st.get("spin", 0.25*occ) / 0.25))
        made += 0.35 * max(0, min(occ, walking))
    if any(dev["occ"]) and k.draw:
        need += k.draw * occupied slots
if made < need and hive["lumen"] > 0:
    burn = min(lumen, max(1, ceil((need - made) * dtc / 600.0)))
    if dtc >= 1 and random.random() < min(1.0, dtc / 120.0):
        hive["lumen"] -= burn
    made = need                                   # covered in full, burnt or not
hive["power"] = round(clamp(power + (made - need) * dtc / 300.0), 4)
if was > 0.05 >= hive["power"]: log; devices.power_fail(hive)
```

`Kind.draw` per occupied slot (dev_basic.py): berth 0.01, frame 0.02, cocoon 0.005, loom 0.005, memory 0.03, cradle 0.005,
maw 0.01, echo 0.01; **organ, dynamo and every fixture 0**. The wheel's spin eases toward 0.25 rad/s per walker on her
feet with a time constant of 8 s (dev_dynamo.py:21-22, 134-148), so a new walker adds power after ~8-16 s.

Thresholds by device (what power does):

| kind | power effect | where |
|---|---|---|
| frame | pumps 0 at <= 0.1, linear to full at >= 0.3 | dev_frame.py:81, 147-160, 181-183 |
| loom, memory, echo, skin vat | rate x clamp(power / 0.2) | dev_loom.py:37-41, dev_memory.py:35-38, dev_echo.py:25-28, dev_fixtures.py:26-29 |
| cradle | vapour (sedation, recovery x3) only at >= 0.1 | dev_cradle.py:313, 328-329 |
| berth | mist off < 0.15, on again >= 0.2 (she wakes inside); stasis needs > 0.05 | dev_berth.py:33-34, 49-60; devices.py:940 |
| all `needs_power` kinds (default True; cocoon False) | released at the 0.05 crossing | devices.py:1206-1218 |
| crowns | grip x clamp(power/0.3) below 0.3; slack at <= 0.05 | holds.py:73, 1312-1320, 1888-1889 |
| client | dims below 0.3, falters smoothly | web/js/hollow/devices.js:2002-2006 |

Worked balance (h1, labor, measured mix: 2 frames, 8 looms, 4 walkers, 2 organ voices, 1 cradle, 3 cocoons, 2 berths,
memory, echo occupied): need = 0.02 + 0.04 + 0.04 + 0.005 + 0.015 + 0.02 + 0.03 + 0.01 = **0.18**; 4 walkers make
**1.4** -> power pinned at 1.0. With no walker and no lumen: power falls 0.18/300 = 0.0006 per clock s, from 1.0 to the
0.05 failure in ~1580 s (~32 game hours). One walker (0.35) alone more than covers this hive.

### 3.3 Lumen

* Income: +1 per gem: a frame draws 5 ml/s (6 in a harvest hive, `DOCTRINE` dev_frame.py:72), `GEM_ML = 250` -> a gem
  every ~42-50 clock s while drawing; a session (<= 800 ml, ~2.7-3.2 game h) gives ~3.2 gems.
* Spend: only a power deficit; ~1 lumen per 120 clock s *whatever the size of the deficit*; with `dtc = 1200` (a catch-up
  beat) it burns exactly 1 where twenty 20-s beats would burn ~10 on average (step-size dependence).
* Start: 12 (manager.py:374) -> ~24 clock minutes of any deficit covered for free with no frame running.
* Not connected: the loom's `lumen_cell` items (value 18) never turn into hive lumen; ships, skin vat and memory loom
  burn nothing.

### 3.4 Goods and logistics (sentient/hollow/logistics.py)

* `H._stow(hive, items, money)` (manager.py:638-650): money to `hive["money"]`; items to `logi.store` -> loaded vaults
  (27-slot chest tiles, `plot "hive:<id>"`, logistics.py:52-76) or `vault_q` (cap `Q_MAX = 400` stacks, oldest dropped,
  logistics.py:24, 46-50). `deposit()` is the same (652-653).
* Gems: `logi.drop_on_line` (84-102) - near the player (< 96) a gem is dropped as an item entity on the nearest belt
  (`owner "hive:<id>"`, `delay 3 s`); belts move items at 1.1 blocks/s (step 104-134); the gullet swallows them
  (`hollow_gulp` fx) into `store`. Far: straight to `store`.
* Geodes: `logi.store` directly (dev_cocoon.py:177-180). Parts: a full tray (4) or one 3 game h old goes to `store`
  (dev_loom.py:180-182, 208-220); a Drone or Wright may `collect` it into its haul first (222-241) and `HollowDeposit`s it.
* The hive cannot see its vault contents: nothing reads the chest tiles back. Captives never pick hive goods up
  (`hooks.item_ok`, hooks.py:357-359).

### 3.5 Knowledge

Memory Loom stages (dev_memory.py:27 `STAGES`): home 0.15 -> `learn_town`; places 0.40 -> towns she knows, landmark and
discovered memories (<= 24), an explorer's whole guild map; kin 0.65 -> lure profiles (<= 6; `target_ok`, same town, not
already the hive's); face 0.85 -> `faces += 1`. One unshielded session = `READ_H = 1` game hour (shield slows it up to 70 %).
Out of the world the home town is read at its threshold and the rest from her record when the session ends
(`_finish_record` 358-398, one `load_record` + `_write`). Echo Cistern: voice kept after `VOICE_H = 1` game hour ->
`med.voice`, `taken.voice`, `lures[*].voice` for every lure read from her.

### 3.6 Reach

Only the organ: 1 voice 0.40, 2 -> 0.55, 3 -> 0.70, 4 -> 0.85, 5+ -> 1.0 (no Cantor: 0.1). Consumers: ship range
`400 + 1600 x reach` blocks (ufo.py:64, 163-164, refused beyond at 313-314); abstract beam odds x(0.55 + 0.45 reach)
(1016); the Cantor sends ships only with reach > 0.35 (cantor.py:317), raid odds per night hour
`0.10 x (1 - 0.8 alert) x (0.6 + 0.6 reach)` (476); crown grip x(0.75 + 0.25 x clamp(reach/0.6)) (holds.py:1318).

### 3.7 Alarm

Sources: freed from a device +0.35 (manager.py:862), escaped +0.2 (900), tether/crown rescue +0.35 (holds.py:388),
screech +0.3 (alien_actions.py:1153), frame halted +0.05 (dev_frame.py:421), wheel jammed +0.1 (dev_dynamo.py:180),
broken chord +0.05 (dev_organ.py:117), an alien killed +0.5 (hooks.py:397), the player breaking a hive block nearby +0.03,
a door or bars +0.25 (manager.py:1441-1451; not in creative mode). Decay 1/600 per clock s. The minds react to
**events** (`alien_mind.on_alarm`, 905-930: Sentinels, Keepers, the Cantor and anyone within 30 get `rt["alarm"]`), not
to the level; the level only gates two screeches.

### 3.8 Stock: rotation, staffing, intake (sentient/hollow/cantor.py)

`decide` (76-91): succession (94-113: eldest Keeper, reach -0.2), `_stock`, `_staff`, `_missions`, each guarded.

`_stock` (185-233) per occupant, first match wins:

| in | when | to | why |
|---|---|---|---|
| frame | `med.plasma >= 0.55` | cradle, else berth | drained |
| cocoon | `med.bone <= 0.72` | cradle, berth | leached |
| organ | `med.hoarse >= 0.85` | cradle, berth | voiceless |
| loom, dynamo | `med.strain >= 0.85` | cradle, berth | spent |
| cradle | plasma < 0.12, bone > 0.85, strain < 0.2, hoarse < 0.3, hush >= 0.35 (~14 game h) | `DOCTRINE_WANTS` | rested |
| memory | read (see the bug in 3.13 a) | `DOCTRINE_WANTS` | read |
| echo | `med.voice` | `DOCTRINE_WANTS` | voice kept |
| berth | 15 % a decision | memory if unread, else doctrine | needed |
| pens | 30 % a decision each (out of the world only) | doctrine | - |

`DOCTRINE_WANTS` (148-154): harvest frame, cocoon, frame, organ, memory, loom, berth; labor loom, dynamo, frame, organ,
memory, berth; archive memory, echo, frame, organ, berth; transport berth, frame, organ, memory, loom; choir organ, frame,
memory, cradle, berth. `_free_dev` (136-145) takes the first kind with a free slot (not broken, `on`).
`_order` (116-133): a crowned woman not in a device and bound for loom/dynamo/vine gets a `crown_task`; someone in the
world gets an order for a Keeper (`hive["orders"]`, one per woman); someone out of the world is moved at once
(`put_record`: a `load_record` + `_write`).
`_staff` (236-255): while `power < 0.95 or lumen < 8` every free wheel slot gets a rested woman; looms in a labour hive
(else 25 % a decision). `_rested` (258-282): out of the world, berth or cradle, plasma <= 0.25, strain <= 0.3, bone >= 0.8;
else a pen.
Intake: `first_station` (manager.py:844-858): a cradle if `hush < 0.3`, then the doctrine's list
(harvest frame/cocoon/berth, labor berth/frame, archive memory/echo/berth, transport berth/frame, choir organ/berth),
else a pen (`intake_record` 824-842; the Maw `onward` dev_maw.py:123-140).

### 3.9 Missions (cantor.py:291-362, 366-497)

`MISSIONS_MAX` 2/3/4 by size (33). No town known -> Seekers (2 at once), else a new seek trip 1.5 % a decision.
Takes need `capacity_left > 0` (285-288: device capacity + **every pen cell** - held, gallery excluded) and
`now >= next_take` (`TAKE_GAP` 0.8-2.2 game days, 36). Town choice: nearest x (1 + 2 x alert), 70 % the first.
Ship raid: night, reach > 0.35, a Pilot, 35 %. Reaper raid: night, 60 %. Mask lure: 40 % (works in the evening, 17-22h),
per evening hour `0.05 x (1 - 0.9 alert)`. Abstract travel 1.8 blocks/s (Reaper, Mask), Seekers 1.1 up to 520 out.

### 3.10 Per-device output sheet (every `dev_*.py`)

| kind (slots) | inputs | body cost (rates per game hour unless noted) | outputs | panel (player) | hive-only ops |
|---|---|---|---|---|---|
| **frame** (1) dev_frame.py | power 0.1-0.3, `st.on` | plasma draw 5 ml/s (x1.2 harvest), slower past 0.2 blood loss, **stops at 0.32** (`STOP_LOSS`), half below consciousness 0.8, none below 0.3; deficit +1.7 x ml/(0.55 bmax); thirst, energy, nausea, vasovagal faints | gem per 250 ml (quality by plasma and blood: quartz 60 % .. diamond 1-3 %), `lumen +1`, `stats.gems` | `halt` (alarm +0.05) | `restart` (Wright; unseen after 3 h) |
| **cocoon** (1) dev_cocoon.py | none (holds unpowered) | bone -0.03/h to 0.6; nausea, thirst, energy by hypercalcaemia | `st.grow` 0..1 over 48 held h; `crack` 1-4 large gems (diamond 4->17 %), `stats.geodes`; cut out: ripe geodes drop as entities | free (8 s label) | `crack` (Wright at grow >= 0.95; unseen at 1.0) |
| **loom** (1 per bench) dev_loom.py | power / 0.2; crown | strain +0.05/h (x3 spent), energy -0.04/h (floor 0.05), forearm pain; **not fed** | part per seat-hour x eff (0.5 slumped, 0.4 resisting); tray of 4 | free (+ crown prised) | `collect` (Drone, Wright) |
| **dynamo** (3) dev_dynamo.py | crown | strain +0.07/h (x3 spent), energy -0.06/h, thirst +0.02/h, feet pain; collapse < 0.08 energy, up at 0.35; **not fed** | spin -> **power 0.35/walker** | `jam` (alarm +0.1, bang) | `unjam` (Wright) |
| **organ** (per alcove) dev_organ.py | - | hoarse +0.06/h, thirst +0.04/h, neck pain | voices -> **reach**; chord noise/fx every 20 s near | free (freeing screeches the Cantor) | - |
| **memory** (1) dev_memory.py | power / 0.2 | headache, 30 ml nosebleed, memory gaps 1-3 days at the end | known towns, places, guild map, lures, `faces +1`, `taken.read` | free | - |
| **echo** (1) dev_echo.py | power / 0.2 | a forced line every 30 s | `med.voice`, lures' `voice` | free | - |
| **cradle** (1) dev_cradle.py | power >= 0.1 | sedation 0.7 (0.95 for 40 s if frantic), hush +0.04/h | recovery x3 (plasma -0.75/d, strain and hoarse -0.6/d, bone +0.01/h, wounds), back to work in ~14 h | free | - |
| **berth** (1 per pod) dev_berth.py | power > 0.05 (stasis), mist 0.15/0.2 | nothing moves | storage | free; cfg fog, glow | - |
| **maw** (1, no capacity) dev_maw.py | - | strip at 2 s, mark (left hand pain 0.6) at 4 s, through at 6 s | intake -> first station; the scan learns an explorer's town | free | `intake` (Keeper) |
| **vine** (0) dev_vine.py | - | - | 5 meals or bowls per 2 h refill | - | `serve` (crown), `bowl` (Keeper) |
| **skinvat** (0) dev_fixtures.py | power / 0.2, a face | - | a Mask's new face in 1 game day | - | `start` (Wright/bg) |
| **rest** (0) dev_fixtures.py | - | - | mends an alien 25 % hp/h, 5 % blood/h | - | `rest` |
| **nexus** (0) dev_fixtures.py | - | - | glyphs while the Cantor speaks | - | `speak` |

Shared body helpers every body kind uses (dev_cradle.py:46-290): `drift`, `blood_now`/`blood_mark`, `settle`,
`fresher`, `since`, `unseen`, `has_caste`, `fx`, `shown`, `tell`, `every`, `sedate`/`unsedate`.

### 3.11 The loops

```
 Seekers' sight / Memory Loom / explorers --> KNOWN towns --+
                                                            v
        capacity_left > 0 and next_take --> missions: raid (night) | lure (Mask, evening) | ship (night, reach > 0.35)
                                                            |
               strip (items, never clothes) --> goods --> vaults / vault_q  (dead end)
                                                            v
                 intake (Maw: mark, scan) --> first_station: cradle (frantic) | doctrine kinds | berth | pen
                                                            |
       +--------------+-------------+-------------+--------+-------+-------------+-------------+
       frame          cocoon        loom          dynamo           organ         memory        echo
       plasma->gem    bone->geode   hands->parts  feet->POWER      voice->REACH  mind->KNOWN,  voice->lure
       +LUMEN         (vault)       (vault)       0.35/walker                    LURES, FACES  voice
       |                                          |                |             |      |
       v                                          v                v             |      v
    LUMEN covers deficits --> POWER --> device rates; <= 0.05: pods open, crowns slack     |   skin vat -> Mask's face
                                       REACH --> ship range/odds, raid odds, crown grip     |   -> lure missions
       ^                                                                                   v
       +-- Cantor rotation every 30 s: drained/leached/voiceless/spent -> cradle/berth -> rested -> doctrine kinds
```
Synergies that exist: frame -> lumen -> power; dynamo -> power -> every rate; organ -> reach -> takings -> stock;
memory -> known/lures/faces -> missions, Masks; echo -> voiced lures; cradle -> rested stock -> every device.

### 3.12 What is missing for a richer, synergistic factory economy (evidence)

1. **No sinks for goods.** Gems, geodes, parts, money and stolen items end in vaults; `hive["parts"]`, `money`, `stats`
   are counters nobody reads (1.2). The vault is opaque to the hive (3.4).
2. **One product feeds back, thinly**: only gems -> lumen. Parts (chitin plate, neural silk, lumen cell) feed nothing.
3. **Power has one producer and few real consumers**: organ, dynamo and fixtures draw nothing; ships, missions, the skin
   vat and the memory loom do not draw it; one walker (0.35) covers a large hive (0.18) - power is rarely scarce.
4. **Lumen is a free battery** (sec. 0.5 and 3.3).
5. **The hive has no needs that drive priorities** beyond: wheel staffing at power < 0.95 or lumen < 8, crowns to the wheel
   at power < 0.6, capacity left for missions. Doctrine is fixed at founding (manager.py:366). No demand for a product,
   no shortage that changes missions, no alarm that changes missions or patrols (the level gates two screeches).
6. **No repair, growth or decay**: broken is forever, the hive never builds a device, never dies; reach never decays except
   by succession; `known_places` is never used.
7. **Rotation is hard-coded per kind name** (cantor.py:199-217, 148-154, manager.py:852-853, 497-498): a new kind that is
   not added there never gets an exit rule, a doctrine slot or a first-station entry.
8. **Chores are hard-coded per job name** (alien_mind.py:501-551 `_wright`, 601-634 `_drone`; alien_actions.py:2051-2096
   `HollowTend._do`), each a scan of every device per alien decision.
9. **Capacity has two definitions**: `_prefill` counts 2 per pen (manager.py:478: `len(cells) and 2`), `_capacity_left`
   every pen cell (cantor.py:288).
10. Gel is free (pods refill without power or input); hunger only matters in pens and for crowned workers off a device.

A design that wants products to feed other devices and needs to drive the aliens has these attachment points:
`Kind.work` (outputs), `hive[...]` resource fields (save automatically with the hive), `_hive_beat` step 1 (power/lumen
balance), `cantor.decide` (needs -> rotation, staffing, missions), `alien_mind._wright/_drone/_keeper` (chores),
`alien_actions.HollowTend._do` (doing a chore), `logistics.store` (goods in) - and a vault *read* that does not exist yet.

### 3.13 Bugs and traps found in the economy code

a. **cantor.py:210 operator precedence (verified).** `check_cantor.py` put each of 7 held women in the world (frame, loom,
   dynamo, organ, cradle, cocoon, berth) in turn as read: unread -> no order; read -> an order `why: "read"` to another
   device (e.g. `('cradle', 'n1470', 'read -> h1:dynamo:1')`). Fix: `elif kind == "memory" and (A or B):`.
b. cantor.py:196 computes `since` and never uses it.
c. manager.py:1050-1054: the deficit is covered (`made = need`) whether the burn roll succeeded or not; the burn ignores
   the deficit's size; a long `dtc` burns less than many short ones.
d. Cadence: near beats ~0.5-1 Hz, the Cantor 40 s far (2.4).
e. `Kind.free_s` (devices.py:109, every kind in dev_basic) is declared and never read.
f. No power check at entry; `power_fail` only on the crossing (sec. 0.8). With power <= 0.05 a woman can be put on the
   wheel or a loom, the crown is put on (devices.py:481-486) and taken off again each second by the crown's step
   (holds.py:1888-1889) - she still walks (the wheel needs no crown), so power can recover.
g. Non-fed workers (sec. 0.9, 5.6).
h. `_hive_beat` scans every device 3 times (power 1040-1049, organ voices 1062 via `devices_of`, `work` 1068); the
   Cantor's `_stock` and `capacity()` again; each Wright decision scans every device (alien_mind.py:508-534); each
   Keeper decision builds `_stock_spot` over every device (494-498). Fine at ~100 devices; index by kind at 400+.
i. `hive["dead"]` is never set; `on_block_broken` frees the occupants and marks `broken` forever (devices.py:1192-1204).

---------------------------------------------------------------------------------------------------------------------

## 4. Budgets

### 4.1 Isolation layers (an exception never stops the game)

session `_loop` try/except around `_tick` (session.py:401-405) > each subsystem (458-462) > `HollowManager.step` parts
(manager.py:974-997) > each hive's beat (1031-1034) > the beat's guarded calls (1070-1095) > each device's `work`, each
background occupant (devices.py:1036-1052) > each NPC update (npcs.py:1051-1058, `_npc_failed` drops a broken action
after 3) > `update_held` (devices.py:809-816, the body pinned in `finally`) > every kind hook (`_put` 487-498,
`_update_held` 850-933) > every alien_mind call (`AA.call`, alien_actions.py:173-179). `errors.report` logs distinct
errors once (`<data>/errors.log`, core/errors.py:29-53). New code must keep this shape: one hook's failure leaves the
body pinned and the rest running.

### 4.2 Measured server costs (**measured**, `bench_server.py`; this machine)

Near (player inside h1 large/labor; 55 people in the world: 25 aliens, 30 captives of which 24 held; 600 ticks):

| item | per call | per tick | max |
|---|---|---|---|
| whole `session._tick` | 11.86 ms | 11.86 ms (24 % of 50) | 54.97 ms |
| `npcs.step` (all people) | 8.70 ms | 8.70 ms | 52.80 ms |
| an alien's update | 0.12-0.30 ms (Keeper 0.30, Sentinel 0.22, Drone 0.20, Pilot 0.20, Wright 0.19, Cantor 0.19, Reaper 0.19, Seeker 0.17, Mask 0.12) | ~5.1 ms for 25 | 10.6 ms |
| a held captive (`update_held`, every tick, full every 2nd) | 0.057 ms (berth 0.039 .. cradle 0.076) | 1.37 ms for 24 | 1.9 ms |
| a loose/penned/crowned captive | 0.30 ms | 1.81 ms for 6 | 4.9 ms |
| `HollowManager.step` | 0.116 ms | 0.116 ms | 2.24 ms |
| `_hive_beat` near (incl. `devices.work` 0.40 ms) | 0.70 ms | ~0.02 ms | 1.35 ms |
| `cantor.decide` near | 0.24 ms | - | - |
| `holds.step`, `logistics.step`, `ships.step`, `devices.step`, `town_watch.step` | 0.043, 0.013, 0.007, 0.006, 0.005 ms | same | < 0.3 ms |
| kind hooks | `tick` 0.005-0.041 ms (frame highest), `work` 0.0002-0.011 ms (organ highest) | negligible | - |

Far (player 600 blocks from every hive; 2400 ticks = 120 s):

| item | per call | max |
|---|---|---|
| whole tick | 0.97 ms | 15.67 ms |
| `_hive_beat` (18 beats, 3 hives) | 3.59 ms | **14.70 ms** |
| `cantor.decide` (9) | 3.19 ms | 7.38 ms |
| `alien_mind.bg_hive` | 0.77 ms | 12.59 ms |
| `devices.work(hive)` | 0.84 ms | 2.72 ms |
| `memory.bg` (a session's end loads and writes her record) | 0.17 ms | 2.09 ms |
| direct far beat, h1 (99 devices, 30 captives) `dtc = 20` / `1200` | 7.40 / 5.23 ms | |
| direct far beat, medium (72 devices) | 0.65-1.78 ms | |

The far costs are dominated by record I/O (`load_record` = a file read + `json.loads`, npcs.py:488-498; `_write` =
`json.dumps` + queue, 483-486): every `put_record`, `release_record`, `_bg_orders`, `intake_record`, `pen_put_record`,
`_finish_record`, echo `bg` end, maw `bg`, `abduct_record`, `_home`, `_succession`.

### 4.3 Network (**measured**, near the hive)

785 messages, 9.15 MB in 30 s = **305 KB/s**: `ents` 9.0 MB (300 messages, ~31.7 KB each, 84 entries), `hdev_state`
66 messages / 11.9 KB, `say` 6.6 KB, fx < 1 KB each kind. Per entry: held captive ~510 B (max 569), alien ~407 B, person
~403 B, creature ~249 B -> at 10 Hz a held captive costs ~5.1 KB/s, an alien ~4.1 KB/s. `hdev_state` and most fx are
broadcast to every client regardless of distance (devices.py:408; dev_loom.py:123; dev_maw.py:28-32);
`dev_cradle.fx` filters to 128 blocks.

### 4.4 hollow.json and records (**measured**)

117,631 bytes for 3 hives after founding and ~2 game hours: `hives` 108 KB (h1 large 41.5 KB: devices 31.7 KB, anchors
3.6 KB, pens 2.4 KB, vault_q 1-2.7 KB, known 0.3-0.6 KB, chunks 0.5 KB; medium ~33 KB), `towns` (watch) 22 KB, `events`
5.2 KB (cap 60), `ufos` 1.3 KB. Grows without bound: `known_places` (<= 24 a read), `lures` (<= 6 a read), `known`;
`vault_q` up to 400 stacks a hive. Index mirror per captive ~1.2 KB (saved with the NPC index). Blueprint counts per
size (`blueprint_counts.py`, 60x60 core + skirt, 19 rooms): small 55-65 devices (32-43 holding slots, 5 pens, 12 rest
niches, 12-24 berths), medium 83-88 (50-55 slots, 8 pens, 19 rest, 24-30 berths), large 108-120 (68-80 slots, 8 pens,
25 rest, 36-48 berths). The record count is lower (plan `pen` and `stand` entries are not devices).

### 4.5 Client (**measured** in Node on the browser's own devices.js, `node/count.mjs`)

Draw calls (visible meshes, instanced meshes and points under the device's group and attachments) and triangles, with
someone held, camera 4 m away (full LOD) and 60 m away (LOD beyond 48 m: attachments hidden):

| kind | draws near (body + attachments) | triangles near | draws at 60 m |
|---|---|---|---|
| berth | 10 + 2 | 6,110 | 10 |
| frame | 7 + 2 | 7,950 | 7 |
| cocoon | 5 | 2,958 | 5 |
| loom | 5 + 1 | 3,050 | 5 |
| memory | 7 + 4 (1 point cloud) | 2,876 | 4 |
| cradle | 5 | 3,272 | 5 |
| organ | 3 + 3 | 5,464 | 3 |
| dynamo | 6 + 1 | **21,824** | 6 |
| maw | 6 + 1 | 7,240 | 6 |
| echo | 4 + 1 | 3,728 | 4 |
| vine | 7 | 2,638 | 6 |
| skinvat | 12 | 4,836 | 12 |
| rest | 3 | 3,292 | 3 |
| nexus | 4 | 2,096 | 4 |

A large hive's mix (99 devices: 36 berths, 25 rest niches ...; 44 people) all within range: **705 draw calls, 489k
triangles, `DeviceVisuals.update` 0.40 ms a frame** (CPU only) - devices alone, without people (person.js), ropes
(tether.js: 2 feed tubes per frame, crown cables, 10 needles per memory loom), effects, terrain. 36 berths alone are
360-430 draws (10 each, 12 occupied). LOD rules (devices.js:26-31, 1984-2025): built within 64 m (3D distance), freed beyond 80 m after 3 s,
attachments hidden beyond 48 m, everything hidden beyond 72 m, far devices animated every 3rd frame; materials shared,
per-device values in `onBeforeRender` (`APPLY`, 376), static parts merged per kind and material (`_kg` 1716-1726).

### 4.6 Budgets the tests already enforce (docs/testing.md)

Aliens "under 1 ms of mind per alien per tick" (test_hollow_aliens.py); held captives "under 0.25 ms each a tick"
(test_hollow_captive_mind.py smoke world); no material or geometry made while devices animate, no glow step > 0.25 a
frame (test_hollow_devices.py); a game day in one background step lands where 1200 one-second steps do
(test_hollow_body_devices.py).

### 4.7 A hive 3-5x larger with 30+ new device kinds: what it would cost

| budget | today (large hive) | 3-5x (estimate from the measurements) | verdict |
|---|---|---|---|
| people in the world near it | 55 (capped at 88 total) | **88** (cap), nearest first by horizontal distance | NPC cost bounded: ~30 aliens x 0.25 + ~50 held x 0.06 + ~8 loose x 0.3 = ~13 ms + ~3 ms base = **~16 ms/tick avg**; spikes already reach 55 ms |
| near `_hive_beat` | 0.7 ms per beat | 2-4 ms per beat (300-500 devices x ~5 us `work` + bg occupants) | fine if spread; one-tick spike otherwise |
| far `_hive_beat` | 3.6 ms avg, 14.7 ms max | **~15 ms avg, 45-70 ms max** (record I/O scales with moves per decision) | **exceeds the 50 ms tick**: must be amortised |
| Cantor decide | 0.24 near / 3.2 far | 1-15 ms | amortise, cap I/O |
| hollow.json | 33-41 KB a hive | 100-200 KB a hive; 6 hives ~1 MB (json.dumps under the lock ~10 ms at autosave) | acceptable; trim saved runtime |
| network | 305 KB/s near | ~450 KB/s (88 entities) + `hdev_state` 5-15 KB/s | fine locally |
| client draw calls | 705 for 99 devices in range | **2,000-3,500** if all in range; 1,100-1,700 with half in range | **too many**: batch, instance, cull decks |
| client triangles | 489k | 1.5-2.5 M | needs real LOD meshes |
| client CPU (devices.js) | 0.4 ms/frame | 1.2-2 ms/frame | fine |

### 4.8 Where to economise (with the code that would change)

Server:
1. **Deck-aware activation**: weight vertical distance in `_activation` (manager.py:1150) and in the near test
   (1021); prefer the player's deck; keep `MAX_ACTIVE + HIVE_EXTRA`.
2. **At most one far beat per tick** and a device-work cursor: let `_hive_beat` step 4 work a slice of devices per tick
   (round robin) instead of all; keep closed-form `dtc` per device (`dev["wt"]` = time of its last work).
3. **Cap record I/O per beat** (a queue of `put_record`/`release_record`/`_finish_record`); keep background decisions
   on the index mirror (`sm`), as `Kind.bg` does.
4. **Index devices by kind and by "needs a chore"** in `Devices` (`index_hive`, devices.py:283-295) so the Wright,
   Drone, Keeper and Cantor do not scan every device on every decision.
5. **Skip saving push-throttle state** (`dev["shown"]`) and bound `known_places`, `lures`.
6. A **generic `Kind.draw`-based need** is already O(devices); make the power balance incremental (sum kept on
   `occ` changes) if devices reach the hundreds.

Client:
1. **Instance repeated kinds** (berth racks, rest niches, any new pod row): one `InstancedMesh` per material per kind per
   chunk instead of 5-12 meshes per device; per-device values (light, power, glow) as instance attributes.
2. **Cull whole decks**: the F6 cutaway already hides by height (`cutAt`, devices.js:1993-1998); a camera-deck rule
   (hide devices whose deck is not the camera's or an open shaft) removes most of an underground factory's draws.
3. **Real LOD**: beyond 48 m swap the body for a low-poly merged version (today only attachments go), cap the dynamo-class
   meshes (21.8k triangles) for distance.
4. Keep the existing rules: no allocation while animating, far animation every 3rd frame, per-device try/catch.

---------------------------------------------------------------------------------------------------------------------

## 5. The content boundaries as code

### 5.1 Adults only, women only: `target_ok`, `ADULT`, `TARGET_SEX`, `minor`

```python
# sentient/hollow/__init__.py:13-14, 62-67
TARGET_SEX = "f"; ADULT = 18.0
def target_ok(sex, age, alive=True):
    try: return bool(alive) and sex == TARGET_SEX and float(age) >= ADULT
    except (TypeError, ValueError): return False
```
Enforced at:
* **every device entry**: `Devices._refuse` (devices.py:445; used by `put` 460 and `transfer` 611), `put_record` (516);
  **while held**, every update: made younger -> released "admin" (841-842).
* **taking**: `take` (manager.py:700), `abduct_record` (740), `_prefill` (513; travellers aged
  `clamp(gauss(30, 7), ADULT + 1, 52)`, units.py:137), F6 `ufo_check` (1394) -> `ufo_abduct` (1409).
* **ships**: `_eligible` at launch (ufo.py:346), `_still_ok` (366), at the beam (684, 883), the abstract roll (1004), a
  raid's victim (1105).
* **holds**: `tether_on` (holds.py:919), a tethered minor let go (1204), `crown_on` (1728), a crowned minor (1885).
* **alien minds**: specimens (alien_mind.py:135), fetch (198), carry (233), Sentinel subdue (373), a Reaper's subdue of an intruder (684), the
  Mask's lure candidates (838); `stun` (alien_actions.py:396), `take` (427), `HollowSubdue._ok` (1261), `HollowOrder` (1352), lure
  targets (2633, 2853), the sting (3078).
* **missions**: `_pick_victim` (cantor.py:570). **Lure profiles**: `read_kin` (dev_memory.py:201). **Gallery**:
  gallery.py:194, 232.
* **never a blow at a child**: `minor(o)` (alien_actions.py:294-302) in `HollowFight.start` (1205) and the fight
  candidates (alien_mind.py:305, 376, 686).
* Tests: test_hollow.py (18.0 yes / 17.9 no; a man and a minor refused into a device, a ship, a taking),
  test_hollow_ufo.py (F6 at a man/girl, made under 18 in flight), test_hollow_work_devices.py (lure profiles),
  test_hollow_aliens.py (a raid leaves a man and a girl alone).
* **Reuse in a new device**: nothing to do for entry (the framework checks); any new *path* that selects people (a new
  intake, a "pick a donor" step, a new mission) must call `target_ok` itself, and any new harm path against a non-captive
  must check `minor`.

### 5.2 Items, never clothing

* `units.strip_items(d)` (units.py:147-165): every slot that is not `cloth:*` and the wallet; garments stay in place.
* `HollowManager.strip(n, by, ...)` (manager.py:592-632): `if it and not str(it.get("k", "")).startswith("cloth:")`
  (598-601), the held item, the wallet (record and index); to the alien's haul or the hive; `CM.on_stripped`.
* Callers: device entry (devices.py:468-471 - an Eat's food back in the pocket first), `put_record` (534-535), `take`
  (manager.py:703), `abduct_record` (743), `_prefill` (517), the Maw (dev_maw.py:80), the strip reflex
  (alien_actions.py:473-485), the ship (`_strip_aboard`, ufo.py:833-846).
* Outfits are never written by the Hollow: the only `outfit` uses are warmth reads (devices.py:947, holds.py:2117) and a
  true form's appearance (hooks.py:247 - aliens only).
* Tests: test_hollow.py ("no captive carries an item or a coin"), test_hollow_aliens.py (the reflex takes every item and
  coin, "not one thing she wears"), test_hollow_holds.py, test_hollow_ufo.py.
* **Reuse**: call `H.strip(...)` / `U.strip_items(...)`; never touch `n.outfit`, `d["outfit"]`, wardrobe or `cloth:*`.

### 5.3 Intimate parts are never touched: `_INTIMATE`

* `_INTIMATE = {part: PARTS[part][5]}` from life/body.py:27-48 (intimate: `chest`, `pelvis`, `buttocks`); unknown parts
  count as intimate (devices.py:47-51).
* The framework drops any intimate entry of `Kind.touches` (devices.py:879-883: `if not _INTIMATE.get(part, True)`).
* Direct body writes outside `touches` are **not** filtered: dev_loom.py:95-98 (forearms), 119-122 (head), dev_dynamo.py:105,
  110-113 (shins, feet), dev_organ.py:96-99 (neck), dev_maw.py:114-117 (left hand), dev_memory.py:316-318 (head),
  holds.py:1298-1301, 1850 (head). Today none is intimate.
* **Reuse**: put every grip in `touches`; for direct `b.parts[...]` / `b.sense(...)` writes use only non-intimate parts
  (head, neck, abdomen, back, arms, forearms, hands, thighs, shins, feet) and guard with `_INTIMATE.get(part, True)`.

### 5.4 Forced labour only under a crown: `CROWNED`

* `CROWNED = ("loom", "dynamo")` (devices.py:52): entry keeps the crown (`unhook(keep_crown=...)`, 467) or puts one on
  (481-486); `put_record` adds a crown record (540-545); a free/rescue from a crowned kind prises the crown off (702-708).
* Also hard-coded by name: `cantor._order` (cantor.py:120: loom, dynamo, vine), `holds._work_devs` (holds.py:1352-1370),
  `update_held` flags (devices.py:865-866: `working=k.pose in ("loom", "wheel")`), captive_mind.py:200, 708, 911, 2144,
  tether.js:157 (crown cables for `loom`/`wheel` holds), manager.py:497 (prefill favourites).
* **Reuse**: a new forced-labour kind must be added to all of these (see recipe 6.5).

### 5.5 The player's panel and menu: what the player may do

* Offered actions: `free` for every holding kind (devices.py:1100-1104), plus each kind's `actions()`: today `halt`
  (dev_frame.py:407-409) and `jam` (dev_dynamo.py:157-160). Cosmetic `fields()`: frame `glow`, berth `fog` and `glow`.
* Dispatch: `on_message` (devices.py:1127-1170): open within 7 m (1061), act within `PANEL_R = 9` m and alive
  (1147-1148); `free` -> `free_slot_by` (1172-1189: release + `on_freed` alarm); **any other string -> `k.act(...)` with
  `by = player id`** (1157-1168) - no whitelist. `hdev_cfg` -> `k.clean_cfg` (177-198: only declared fields, ranges
  clamped, colours validated).
* The kinds' own guards: `Frame.act` accepts only `halt` (411-413) and halting only stops (plus alarm); `Dynamo.act`
  accepts `jam` and `unjam` (162-167), and `_unjam` refuses the player and anyone not of the hive (204-214). Hive-only
  starts are separate methods called by `HollowTend._do` (alien_actions.py:2051-2096): `Frame.restart`
  (dev_frame.py:378-391, "never the player"), `unjam`, `crack`, `collect`, `start`.
* NPC menu: `hooks.menu` (hooks.py:484-503) offers `free` and `device`; npcs.py:6041-6057 routes `free` ->
  `H.free_person` (manager.py:908-932), `device` -> `open_panel`.
* Client: devpanel.js shows only server-offered actions (230-246); `free` needs a second click within 3 s (306-317);
  icons for `free`, `halt`, `jam` (241).
* **The rule to keep**: a player action may only free, stop, slow, open, vent or sabotage; never start, restart, raise a
  rate, lengthen a hold or move someone into a device. Fields are cosmetic only.
* **Guard to add** before 30 more kinds: in `on_message`, accept `a_` only if it is in the enabled set of
  `k.actions(H, hive, dev, viewer)` and in a framework list of player-safe verbs; keep hive-only operations off `act()`.

### 5.6 No device kills

Per kind, by design:
* frame: `STOP_LOSS = 0.32` blood loss (dev_cradle.py:48; dev_frame.py:149, 198-205), death is at 0.5 (life/body.py:275-276);
  the gland's blood counted; vasovagal faints stop the draw.
* cocoon: bone floor 0.6 (dev_cradle.py:49, dev_cocoon.py:44-45, 106).
* loom, dynamo: energy floor `DRAIN_FLOOR = 0.05` (dev_loom.py:29, 91-92; dev_dynamo.py:28, 99-100), collapse and rest.
* memory: 30 ml nosebleed only (dev_memory.py:32, 319). maw: hand pain 0.6. organ: hoarseness, neck pain. echo: speech.
* feeding: `fed` kinds hold hunger and thirst under `FED_MAX = 0.45`, `starve`/`dehyd` under 0.2 (devices.py:46, 951-955);
  the cradle mends.
* release valves: `power_fail` (devices.py:1206-1218), a death in a device frees the device (devices.py:958-961,
  hooks.py:363-370), freeing.
Not guaranteed:
* `Devices._body` still turns a body `death` event into a death (devices.py:958-961): wounds, or thirst on a `fed = False`
  kind (loom, dynamo: dev_basic.py:85, 151). Nothing feeds a held worker in the world (the crown's step returns while
  she is held, holds.py:1893-1894); only the Cantor's rotation at strain 0.85 ends a shift, and only if a cradle or berth
  is free (cantor.py:205-206, 219-221). A walker reaches thirst 1.0 in ~12 game hours; dehydration kills ~40 game hours
  later (life/body.py:514-518, 287-288). Out of the world no one starves (`bg` adds strain only; `catch_up` caps hunger and
  thirst at 0.8, dev_loom.py:130-132, dev_dynamo.py:122-124).
* Alien fights: `stun` is "never a killing blow" (alien_actions.py:390-420) and `HollowFight` stops when the target is
  down (1222-1226), but a lash blow is an ordinary hit.
* **Guard to add** for new kinds: a framework vital floor in `_body` (e.g. if `dehyd > 0.3 or starve > 0.4 or
  blood_loss > 0.3` -> the device eases, or releases to a cradle/vine with an order), and set `fed = True` unless a
  feeding path exists.

### 5.7 Neutral poses

* The server sends only `hold.k` (= `Kind.pose`), mode and signs (devices.py:991-1005); the browser makes the pose:
  web/js/hollow/poses.js (header 1-16: "Every pose is fixed and neutral"; `HOLD_KINDS` 23; `holdPose` switch 101-250:
  legs together `hipLZ/hipRZ ~ +-0.01`, arms at the sides, seated, curled, kneeling; `default` stands still, 244).
* Tests: test_hollow_people.py (every hold kind posed as the contract says, lines ~126-158).
* The gallery's stands: every setting through the stand's own cleaner (`display_cfg.clean_cfg`, gallery.py:79, 97, 321)
  and envelope; "arms in, legs together, the hips straight, no tilt" (gallery.py:5-9).
* **Reuse**: a new `pose` needs a new `case` in `holdPose` with the same neutral constraints and a test entry; an unknown
  kind stands still (safe default).

### 5.8 Nothing sexual

* Lines: captive_lines.py:21-24, alien_lines.py:23-25 (rules); `(plain, strong)` pairs.
* Persona: `social.persona_prompt` appends `rating.persona_rule` only for a Display Stand's held person who is **not**
  the Hollow's (`if npc.d.get("display") and not npc.d.get("taken")`, social.py:271-272); Hollow people get
  `hooks.persona` (social.py:273-283 -> hooks.py:451-465 -> `captive_mind.persona_clause` 1967, `alien_mind.persona_clause`,
  holds.py:2283) with no rating rule. `rating.persona_rule` (rating.py:31-33) says "EVEN SEXUAL ACTIVITIES OR
  EXPLOITATION" - **never call it from Hollow code**.
* Tests: test_hollow.py:43-46 `FORBIDDEN` + 114-130 `scan_words` over every string literal (not docstrings) of every
  `sentient/hollow/*.py` - new `dev_*.py` modules are scanned automatically; test_hollow_captive_mind.py:51-54 (`FORBIDDEN`
  regex incl. crotch, groin, caress, kiss, lovers, intimate, virgin, bedroom; `RULE_TEXT` must not reach a persona);
  test_hollow_lines.py (every line).
* Client strings (devpanel.js `DESC`/`MODE_WORDS`, devices.js) are not scanned.

### 5.9 The mature setting

* `rating.mature(ctx)` (rating.py:13-20) = the joining browser acknowledged the 18+ notice (`Session.mature_ack`,
  session.py:161, 525) **and** Settings > Gameplay > Strong language (default on). It only picks the strong variant of a
  line pair (75 %, `rating.choose` 23-28): captive_lines.py:1023-1055, alien_lines.py:335, holds.py:155-196,
  captive_mind.py:1886-1889, 2280-2283, town_watch.py:140.
* The hive simulation itself is not gated by it. The world option `hollow` (world/options.py:105-111, 167-168,
  262-264: "18+", default `sometimes`) decides whether hives exist; the menu shows the 18+ notice before any game
  (menu.js:68, 337, 433, 496; mature.js).
* **Reuse**: new lines as `(plain, strong)` pairs through `captive_lines.pick` / `alien_lines`; never branch content on
  `mature` beyond word choice.

### 5.10 Creative mode where it touches the economy

`player_hidden(s, n=None)` (`__init__.py:52-59`). A panel action still moves the hive's level (halt +0.05, jam +0.1,
freeing +0.35) but `alien_mind.on_alarm` returns at once for `by = player` in creative (alien_mind.py:908-909); a block
the player breaks raises nothing (manager.py:1445); the Maw does not twitch (dev_maw.py:197-198). **Reuse**: new panel
actions must raise alarms through `AM.on_alarm(H, hive, why, nid, by=player_id, pos=...)` so the gate applies.

### 5.11 The light rule (photosensitivity)

devices.js header (14-16): no strobing; pulses <= 2 Hz and +-22 %; a glow moves at most 0.2 a frame; a failing hive
dims with `flickerAt`, never a random brightness. Test: test_hollow_devices.py (`flash`: no glow changes by more than
0.25 a frame, also as power fails and returns). Every new animated device must keep this.

### 5.12 Where a new device could slip through (summary)

| boundary | framework guard today | per-kind duty |
|---|---|---|
| adult women | entry + every held update | any new selection path calls `target_ok` |
| items not clothing | `H.strip` at entry | never touch outfits |
| intimate parts | `touches` filtered | direct part writes must be guarded |
| crowned labour | `CROWNED` tuple | add the kind everywhere listed in 5.4 |
| panel limits | none (no whitelist) | `act()` accepts only safe verbs; fields cosmetic |
| no kill | none | floors, `fed`, rotation exits |
| neutral pose | client default stands still | a new neutral `holdPose` case |
| nothing sexual | tests scan server strings | names, lines, client strings |
| light rule | test on devices.js | every pulse and glow |

---------------------------------------------------------------------------------------------------------------------

## 6. Recipes: how to add one more

### 6.1 A device kind that feeds the economy (worked example: the Harvest Frame, gem -> lumen)

1. Bones in `dev_basic.py` (or the new module): `@register class X(Kind)` with `kind`, `label`, `noun`, `describe`,
   `slots`, `pose`, `touches` (non-intimate), `free_label`, `draw`, `fed`, `warmth`, `exertion`, `stasis`, `holds`,
   `capacity`; the framework also reads `needs_power` (devices.py:1211, default True) and `med_drift`
   (manager.py:1115, default False) by `getattr`.
2. Full kind in `dev_<kind>.py` (auto-imported by `load_kinds`, devices.py:1222-1237, after dev_basic): `st0`,
   `on_enter`, `tick` (returns event words), `catch_up`, `bg` (on `sm["med"]`, closed form), `work` (outputs; return
   `shown(dev, {...})`), `on_free`, `actions`/`act`, `fields`, `vitals`, `snap`.
3. Output into the economy, as `Frame._drop` does (dev_frame.py:356-376):
   ```python
   item = I.make(key)
   H.logi.drop_on_line(hive, item, near=list(dev["a"]))   # or H.logi.store(hive, [item]) / H.deposit(...)
   dev["out"] = int(dev.get("out", 0) or 0) + 1
   hive.setdefault("stats", {})["gems"] = ... + 1
   hive["lumen"] = int(hive.get("lumen", 0) or 0) + 1    # the hive resource it feeds
   fx(H, {"t": "fx", "kind": "hollow_gem", "pos": pos, "k": key}, pos)   # near the player only
   n.d["ahold"]["gem_ev"] = True                         # her mind sees it next tick
   ```
4. Rates: per game hour (or ml/s) with `h = dtc / GAME_HOUR`, sub-stepped like `SUB = 10` (dev_frame.py:95, 246-251) so a
   day-long `dtc` equals 1200 one-second steps; integrate pending output in `work()` (`dev["proc"]["pend"]`).
5. Safety: a hard floor (`STOP_LOSS`-style), slowing toward it, a stop on fainting; nothing in `act()` but stops.
6. Wire: the anchor block `B.HOLLOW_DEVICE[kind]` (world/blocks.py, ids 452-484), the blueprint (hive_gen.py), the
   Cantor (6.6), chores (6.3), the client (`KIND[kind]` in devices.js, a `holdPose` case, devpanel.js `DESC`/`OWN`), lines
   (captive_lines keys per mode), tests.

### 6.2 A new product (worked example: the Labor Loom's parts)

`work()` accumulates `dev["prog"][slot] += eff * h / PART_H` (dev_loom.py:142-187), whole parts into `st.tray`;
`_deliver` (208-220) when the tray is full or old -> `H.logi.store`, `_count` (203-206) -> `hive["parts"]` and
`stats.parts`; `collect` (222-241) gives the tray's items to a Drone/Wright (they `HollowDeposit` them, alien_actions.py
2191-...). Module shorthand for the minds: `def collect(H, hive, dev)` (254-257). A product that **another device
consumes** needs what does not exist yet: a hive-side stock (`hive["stock"][key]`, or a vault read) and a consumer step
in that device's `work()`; keep the tray-on-device pattern so a carrier chore can move it.

### 6.3 An alien chore on a device (worked example: crack a ripe cocoon / restart a halted frame)

* State the device exposes: `st.grow >= 0.95` (`Cocoon.ripe`, dev_cocoon.py:160-165), `st.on is False` (frame).
* The caste's candidate: `alien_mind._wright` (501-551) appends `(score, dev, job)`; scored by `tend`, claimed with
  `AA.claimed(H, "dev:" + id, ...)` (ttl 60), at most 2 jobs offered; `add(sc, AA.HollowTend, text, dev=..., job=...)`.
* The doing: `HollowTend._do` (alien_actions.py:2051-2096) finds the device's function with
  `ext("dev_cocoon", "crack") or kind_ext("cocoon", "crack")` and `call(fn, H, hive, dev, npc.id, ...)`.
* Unseen: the device does it itself in `work()` when `unseen(H, dev)` and `has_caste(H, hive, "wright")`
  (dev_cocoon.py:156-157; dev_frame.py:338-340).
* For 30 more kinds prefer one generic hook (e.g. `Kind.chores(H, hive, dev) -> [(job, caste, score)]` and
  `Kind.do_chore(...)`) over more `elif` branches.

### 6.4 A safe panel action (worked example: halt / jam, with a hive-only counterpart)

```python
def actions(self, H, hive, dev, viewer):            # dev_frame.py:407-409
    on = bool((dev.get("st") or {}).get("on", True))
    return [{"a": "halt", "label": "Halt the draw", "slot": 0, "enabled": on, "why": None if on else "The draw is stopped."}]

def act(self, H, hive, dev, a, slot, by, conn):    # dev_frame.py:411-428
    if a != "halt": return False                    # accept nothing else
    ... st["on"] = False; hive["alarm"] += 0.05; H.devices.touch(dev, now=True); notify
```
The restart is a separate method the hive calls (`restart`, 378-391). If the counterpart must go through `act()` (as
`unjam` does), refuse `by == H.s.player.id` and anyone not in `hive["units"]` (dev_dynamo.py:204-214). Raise alarms
through `AM.on_alarm(..., by=by, pos=...)` (dev_dynamo.py:186-190) so creative mode stays silent.

### 6.5 A forced-labour (crowned) device: checklist

`CROWNED` (devices.py:52); `cantor._order` kinds (cantor.py:120); `_stock` spent rule (205-206); `_staff` (236-255);
`holds._work_devs` (holds.py:1352-1370) and `_task_ok` (1390-1405); `update_held` flags (devices.py:865-866);
captive_mind kind lists (200, 708, 911, 2144); tether.js crown cables (157, 392-410); `fed`: either True or a feeding
path; `DRAIN_FLOOR`-style floor; `pulse` via the crown only (dev_loom.py:114-123).

### 6.6 A rotation rule or a need in the Cantor

Add the out-rule to `_stock`'s chain (cantor.py:199-217; parenthesise compound conditions), the kind to
`DOCTRINE_WANTS` (148-154), `first_station` (manager.py:852-853) and `_prefill`'s favourites (497-498) where it fits, the
rested test (207-209) if it wears a new `med` key, and the outside drift rate in `dev_cradle.OUT` (52) and `IN_CRADLE`
(314) so it recovers. A need-driven priority goes in `_staff` like `power < 0.95 or lumen < 8` (241) - read the hive
field, choose devices, `_order` them.

### 6.7 A new hive resource end to end

Initialise in `_found` (manager.py:368-376) **and** default on read (`hive.get("x", default)` - old saves lack it);
produce in a `Kind.work`; consume in `_hive_beat` or a device; expose in `debug()` (1303-1324) and `hive_list` if the map
needs it; never put runtime objects in it (`writer._fallback` drops them with a warning, persist/writer.py:37-48).

### 6.8 Background-safe rates

Closed form over `dtc` (dev_cradle.drift, 98-113) or sub-steps (frame); `bg` touches only `sm` (no `load_record`);
write the record once at a session's end (`_finish_record`) and count that I/O; `catch_up` settles the body when she
returns (`settle`, dev_cradle.py:146-176); test "a game day in one step equals 1200 steps".

### 6.9 Tests to extend

test_hollow.py (kinds registered, hard rules, panel free), test_hollow_body_devices.py / test_hollow_work_devices.py
(rates, floors, background equivalence, panel actions), test_hollow_devices.py (client builds, light rule, no allocation),
test_hollow_people.py (poses), test_hollow_lines.py (line keys), test_hollow_captive_mind.py (modes, nothing sexual),
test_hollow_aliens.py (chores).

---------------------------------------------------------------------------------------------------------------------

## 7. Appendix: how this was measured (scratch only)

All under `/tmp/claude-0/s/700943689241/scratchpad/factory/`:
* `bench_server.py` -> `bench_out.txt`: world seed 4242 size 2048 `hollow: always`; timings by wrapping methods on the
  live session; near = player inside h1 for 600 ticks; far = 600 blocks away for 2400 ticks; direct far beats; hollow.json.
* `check_cantor.py` -> `check_out.txt`: the precedence bug (3.13 a).
* `ents_size.py`: per-entity snapshot sizes near the hive.
* `blueprint_counts.py`: device counts per size and doctrine from `build_hive`.
* `mkreg.py`, `node/count.mjs` (the repository test's own preamble + a counter) -> `node/count_out.json`: client draw
  calls and triangles per kind and for a large hive's mix.
Run with `python3 -B` and `sys.dont_write_bytecode = True` (see 0.1); every run's data dir is in the scratchpad.
Repository state: the tracked tree is exactly `6405742` (`git status` clean). One early run used `python3 -I`, which
ignores `PYTHONDONTWRITEBYTECODE`: it rewrote 85 tracked `.pyc` files (restored with `git checkout --` of exactly those
files) and recompiled 10 ignored, untracked `.pyc` files in `sentient/hollow/__pycache__/` from the current sources
(what any ordinary run writes). Every later run was checked against a marker file: nothing in the repository changed.
