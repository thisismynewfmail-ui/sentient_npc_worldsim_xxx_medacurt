# Map: the Hollow's browser client (for the factory expansion)

Repository `/home/user/sentient_npc_worldsim_xxx_medacurt`, branch `claude/bold-tesla-5qkxg2` @ `6405742`. Read-only survey.
Every `file:line` below is at that commit. "D" = the `DeviceVisuals` instance (`web/js/hollow/devices.js`), "dev" = one
device record, "v" = its visuals record, "f" = the per-frame argument of a kind's `frame()`.

Measured numbers (draw calls, triangles) come from running the real `devices.js` / `person.js` in Node on a stand-in
world exactly as `tests/test_hollow_devices.py` does (scratch scripts in
`/tmp/claude-0/s/700943689241/scratchpad/factory/measure/run.mjs` and `.../factory/people/count.mjs`; nothing in the repo
was written).

---------------------------------------------------------------------------------------------------------------------------

## 0. Orientation

### 0.1 Files (client)

| file | lines | role |
|---|---|---|
| `web/js/hollow/index.js` | 91 | the hub `Hollow` (game.hollow): owns `devices`, `ufos`, `tethers`, `fx`; routes `hdev_state`, `hdev_open`, `hollow_*` fx, `hollow` msgs; each part in its own try/catch |
| `web/js/hollow/devices.js` | 2450 | `DeviceVisuals`: every device's living mesh from its anchor block + `hdev` tile; shaders, materials, geometry kit, 14 kinds (`KIND`), belts' treads, gullets, device sounds |
| `web/js/hollow/devpanel.js` | 431 | the device panel (`devicePanel(game, m)` -> `DevicePanel`), its injected CSS |
| `web/js/hollow/poses.js` | 294 | the held captive's poses (`holdPose`, `holdGroup`, `holdSpeed`, `holdLying`, `holdOf`, `MODES`, `HOLD_KINDS`) - no imports (Node tests import it raw) |
| `web/js/hollow/tether.js` | 542 | ropes on `chain.js`: tow tether (lead), feed tubes (frame), crown cables (loom/wheel), memory needles (memory) |
| `web/js/hollow/fx.js` | 871 | `HollowFx`: every `hollow_*` fx; plus a shared kit (`camOf`, `hazeU`, `hazed`, `radialTex`, `groundBelow`, `claimOnce`, `pxScale`, column/glow-point shaders) |
| `web/js/hollow/alien.js` | 257 | true forms (castes' body/pieces/posture), Mask tells - pure, no three.js |
| `web/js/hollow/ufo.js` | 774 | harrow-ship model + beam (`UfoView`, `UfoModel`) |
| `web/js/person.js` | 1418 | `HumanModel`: consumes `hold` (poses.js), draws the Hollow's gear (crown, mark, clamp), cloak, glint |
| `web/js/entities.js` | 982 | snapshots -> models; `_holdPlace` (figure turned), wheel walk speed, pick (lying holds) |
| `web/js/game.js` | 801 | message hooks (`hdev_state`, `hdev_open`, `hollow`, `chunks_refresh`, fx routing), frame order |
| `web/js/displaymenu.js` | 447 | the NPC Display Stand's panel - the model the owner wants device panels to look like |
| `web/js/display_pose.js` | 406 | stand maths; also `pulseWave`, `flickerAt` used by devices.js for the light rule |
| `web/js/textures.js` | 4521 | block painters; the Hollow section 3841-4445 (`P.hollow_*`, `P.hdev_top/side`, `HDEV_SIGIL`) |
| `web/js/chain.js` | 438 | the generic Verlet rope used by tether.js |
| `web/js/audio.js` | 318 | `_burst`, `_tone`, `_sweep`, `_voice` primitives + `hollow*` sounds |

### 0.2 The whole pipe in one paragraph

Server device record -> tile `{"type":"hdev",...}` on the anchor block (`sentient/hollow/devices.py:380-383`) -> broadcast
`{"t":"hdev_state","pos","tile"}` on every change (`devices.py:394-411`, at most every `PUSH_MIN` 1.2 s per device) ->
`game.js:258` -> `Hollow.onDeviceState` (`index.js:44`) -> `DeviceVisuals.onState` (`devices.js:1838`: newer `v` wins,
written back into the client chunk's tiles) and, if open, `DevicePanel.onState` (`devpanel.js:115`). Each frame
`game._frame` (`game.js:597`) poses people first (`entities.update`), then `hollow.update(dt, view)` (`game.js:616`) ->
`DeviceVisuals.update` (`devices.js:1891`): per device, LOD, power/glow, then `KIND[kind].frame(D, dev, v, f)` reading
`dev.st` (state), `dev.cfg` (cosmetics), `dev.pw` (power) and the occupants found by `hold.at` in entity snapshots
(`_indexOcc`, `devices.js:1927`) whose joints the attachments follow. The captive's body pose is NOT drawn by devices.js:
person.js calls `holdPose` (`poses.js:91`) from the snapshot's `hold` (`person.js:1156`).

### 0.3 Top pitfalls (details in section 18)

1. **`hdev` tiles never reach the browser in chunk payloads or `blocks` edits**: `sentient/world/chunk.py:31-53`
   `client_tile` has no `hdev` branch (returns None; verified by calling it). docs/hollow.md:143 and devices.js:18 say
   otherwise. A device is drawn with defaults (`st {}`, `cfg {}`, `pw 1`, no occ, `v -1`) until its first `hdev_state`
   push, and `on_join` (`manager.py:1250`) sends no device states. Devices that rarely change (berth, rest, nexus, skinvat,
   halted frames) stay at defaults for a new browser. Fix server-side (add the branch) before relying on tile state.
2. **The device panel rebuilds every control on every server refresh** (`devpanel.js:94-112` -> `_fields()` /
   `_actions()`), and the server sends a refresh (`hdev_open` again) on every push of that device (`devices.py:409-411`):
   a slider being dragged is replaced mid-drag (the new element is left at its HTML default because `_setControls` skips
   `dragKey`; the detached element may never fire `change`/`pointerup`, leaving `dragKey` stuck so that field ignores the
   server until another control is dragged), and the two-click "free" is disarmed (`_actions` calls `_disarm`) - a busy
   device can make freeing need several tries. The Stand's panel builds its controls once.
3. **Frame panel meter inverted**: `devpanel.js:47` shows `vit.plasma` as "Plasma deficit" (warn > 0.6), but the server
   sends `plasma = 1 - deficit` (`devices.py:1084`); the true deficit is `vit.deficit` (`dev_frame.py:438`).
4. **Light rule is tested**: no uI/uGlowI/uInner or additive instance colour may change by > 0.25 per frame
   (`tests/test_hollow_devices.py:238-259, 548`), even while power fails/returns; use `toward(cur, want, 0.2)`.
5. **No allocation in `frame()`** (test: zero new materials/geometries while animating, `test_hollow_devices.py:233-237,
   546`).
6. **The test places all kinds in a line 3 m apart** (`test_hollow_devices.py:193-200`): with 44+ kinds the sweep goes
   past `FREE_R` (80 m) for > 3 s, early kinds are freed and rebuilt, and kinds that make Points (`_points` -> a new
   BufferGeometry) then fail the allocation check. Re-layout to a grid when adding kinds.
7. **`f.occ` is a dense list sorted by `hold.s`**, not indexed by slot, and only holds people within the server's 72 m
   snapshot radius of the PLAYER (`sim/npcs.py:5637`); `_fromTile` truncates `dev.occ` to 8 slots (`devices.js:1761`).
8. **`dev.sm` has a fixed set of smoothed keys** (`devices.js:1735`); a new key read before set is `undefined` -> NaN.
9. **Device meshes are not pickable**; only the anchor block's tiny box (carpet 1/16 high, chain 1/16 wide) is
   (`world.js` raycast -> `shapeBoxes`); a woman standing on the anchor intercepts the click (`player.js:410`).
10. **Draw calls scale linearly**: ~7 per device (3-13), 15-20 per person; nothing is instanced across devices.
11. **No automated test compiles devices.js shaders** (Node only). Run `tools/hollow_devices_gallery.mjs` (headless
    Chromium + SwiftShader) for every new shader/kind.
12. **Lying holds are listed in three places** (`poses.js:25`, `entities.js:856`, `game.js:576`).

---------------------------------------------------------------------------------------------------------------------------

## 1. What the client receives (the contract)

### 1.1 Messages

| message | handler | shape (exact) |
|---|---|---|
| `hdev_state` | `game.js:258` -> `index.js:44` -> `devices.js:1838` + panel `devpanel.js:115` | `{t:'hdev_state', pos:[x,y,z], tile:{type:'hdev', kind, dev, v, f, occ, pw, st, cfg}}`; `tile:null` or `gone:true` -> forget |
| `hdev_open` | `game.js:259` -> `index.js:52` (`openPanel`: refresh the open panel if `samePos`, else `game.openWin(devicePanel(...), {sticky:true, dim:false})`) | `{t:'hdev_open', pos, kind, label, describe, dev, hive, occ:[{slot,id,name,mode,words,vit}|null], st, cfg, pw, actions:[{a,label,slot,enabled,why}], fields:[{k,type,label,value,min,max,step}], v, refresh?}` (`devices.py:1114-1116`, `refresh:true` added by `send_panel` after the first) |
| `hdev_close` (server->client) | not handled by the client (the panel closes itself at 9 m) | `{t:'hdev_close', pos}` (`devices.py:1022`) |
| `hollow` | `game.js:260` -> `index.js:67` | only `{kind:'hives', list:[{id,name,x,z,visited,alive}]}` is used (sets `game.hives`, refreshes the map); other kinds fan out to parts' `onMsg` (none implement it) |
| `fx` with `kind` starting `hollow_` | `game.js:369` -> `index.js:60` -> each part's `onFx` (`fx.js:387`, `tether.js:439`, `ufo.js:749`; DeviceVisuals has none) | see section 13 |
| `chunks_refresh` | `game.js:262-271` | `{list:[[cx,cz],...]}`: abort fetch + `world._unload`; the loader refetches |
| `blocks` | `game.js:209` -> `world.set(x,y,z,id,meta,tile)` (`world.js:534`) -> listeners -> `DeviceVisuals._onBlock` (`devices.js:1818`) | `[x,y,z,bid,meta,tile|null]`; for hdev blocks tile is always null today (see 1.3) |
| `ents` (npc) | `entities.js` | Hollow fields: `hold`, `pose:'hold'`, `held:null`, `lead`, `crown`, `mark`, `al`, `cst`, `cloak` (`sentient/hollow/hooks.py:187-226`) |

Client -> server: `hdev_act {pos, a, slot}` (`devpanel.js:319`), `hdev_cfg {pos, cfg, final}` (`devpanel.js:350`),
`hdev_close {pos}` (`devpanel.js:383`), `use_block {x,y,z,face,hit}` to open (`player.js:450-453`), `npc_action {id, a:'device'}`
from a held captive's menu (`panels.js:736`). Server side: `devices.py:1127-1170` (`on_message`), open distance `USE_R` 6 m
(`devices.py:43`), panel range `PANEL_R` 9 m (`devices.py:42`), cfg cleaned by `Kind.clean_cfg` (`devices.py:177-198`:
only keys in `fields()`, range clamped and rounded to 3 decimals, check -> bool, color `#rrggbb` lower-cased).

### 1.2 The `hdev` tile

```
{"type": "hdev", "kind": k, "dev": "h1:frame:3", "v": int, "f": 0..3, "occ": [nid|null per slot], "pw": 0..1,
 "st": {...per kind...}, "cfg": {...cosmetic...}}                                  (devices.py:380-383)
```
`pw` is 0 when the device is off (`dev.on` false). `v` increments on every `touch` (`devices.py:385-392`); a push is
immediate when `now=True`, else batched within `PUSH_MIN` 1.2 s (`devices.py:44`, `step` 1008-1014). `st` keys per kind:
section 6. The snapshot `hold` carries a few kind extras (berth `fog`, frame `flow`/`gem`, cocoon `grow`/`cr`, cradle `pulse`,
dynamo `sp`), but the client only uses `hold.sp` (wheel speed); visuals read the tile's `st`.

### 1.3 Chunk payloads: the intended path and the gap

Intended path (code present and tested with stand-ins): `world._ingest` (`world.js:641-679`) parses the payload's JSON tiles
into `c.tiles` keyed `String(((lx<<4)|lz)*128 + y)` -> `game.emit('chunk', c)` -> `DeviceVisuals.onChunk(c)`
(`devices.js:1776-1815`): (a) for each tile with `type:'hdev'` on a block that is `hdev_<kind>` with the same kind ->
`_track` + `_fromTile` (or, if the live state is newer, write `_tileOf(dev)` back into `c.tiles`); (b) every other device
block of the chunk (cls 1) -> tracked with defaults ("drawn empty"); belts (cls 2) -> `_setBelts`; gullets (cls 3).

The gap: the server serialises tiles through `sentient/world/chunk.py:31-53` `client_tile`, which handles
sign/grave/statue/book/flower/station/chest/container/display only and returns None for `hdev`; `to_client`
(`chunk.py:158-171`) drops None. Same for live edits (`sim/session.py:747, 988-1000` call `world.client_tile`). So in
practice only (b) happens: devices appear with defaults and take state from `hdev_state` pushes. The server's
`Devices._on_chunk` (`devices.py:413-425`) pushes only when the SERVER-side tile is stale (a server chunk load), not when
a browser fetches a chunk. Consequences: a newly joined or reconnected browser shows unchanged devices empty/default;
`tile.pw` (a failing hive) and `cfg.glow` (custom colours) are unknown until a change. Fix options (server): add
`if ty == "hdev": return {k: t.get(k) for k in ("type","kind","dev","v","f","occ","pw","st","cfg")}` (copies of dicts) to
`client_tile`; or push every device of the player's loaded chunks on join. The client needs no change for either.

### 1.4 How a device becomes a model

`_ids()` (`devices.js:1611-1622`) maps registry names: `hdev_<kind>` with a `KIND[kind]` -> cls 1 (`kindOf`), `hollow_belt`
-> cls 2, `hollow_gullet` -> cls 3. Then:

1. `_track(pos, kind)` (`devices.js:1729-1740`) makes the record (fields in 3.3), `_place` computes facing/yaw/`mid`.
2. `_fromTile(dev, t)` (`devices.js:1755-1769`) copies `v`, `f` (if finite, else meta & 3), `occ.slice(0,8)`, `pw`, `st`,
   `cfg` (the panel's preview patch stays over it for 0.8 s), `dev.id = t.dev`.
3. Each frame `_updateDev` (`devices.js:1984-2019`): within `BUILD_R` 64 m and the block still `hdev_<kind>` ->
   `_buildVis` (`devices.js:2026-2042`): `grp` (device frame) + `att` (world space) groups, `_static(dev, v, 'base', grp)`,
   then `KIND[kind].build(D, dev, v)`.
4. Then (every frame near, every third frame beyond 48 m) `KIND[kind].frame(D, dev, v, f)`.
5. Beyond `FREE_R` 80 m for 3 s -> `_freeVis` (`devices.js:2111-2119`); the record stays (state kept) until the block is
   gone (`_validate`, every 0.5 s: chunk missing > 30 s or > 200 m from the player, or a different block for > 1.5 s).

---------------------------------------------------------------------------------------------------------------------------

## 2. Frame loop and timing

`game._frame` (`game.js:597-628`): world.update -> player.update -> (admin camera) -> env.update -> **entities.update(dt,
view)** (people posed, holdPose applied, `_holdPlace`) -> `_chains` (collar chains) -> displays.update -> **hollow.update(dt,
view)** -> waypoint/beacon/debug/ui -> `renderer.render(scene, view)`. `dt = min(0.1, real dt)`; `view` is the F6 overseer
camera while `admin.camOn`.

`Hollow.update` (`index.js:37-42`) calls `devices`, `ufos`, `tethers`, `fx` in that order, each in try/catch.

`DeviceVisuals.update(dt, camera)` (`devices.js:1891-1911`):
1. `time += dt; frameN++`; `_shared(cam)` copies world uniforms (`uDaylight, uMinLight, uFogNear, uFogFar, uHaze, uCut`,
   `uAmbColor, uSunColor, uFogColor, uSunDir`) from `world.materials.shared` into its own `U`; `uTime = time % 3600`;
   `uPx` = pixels per metre for points.
2. every 0.5 s `_validate()` (forget gone devices; resample light at `dev.mid` for built ones: `_lightAt` takes the max
   sky/block light over the cell and 5 neighbours, /15).
3. `_indexOcc()` - anchor key -> people whose newest snapshot `hold.at` is that cell (sorted by `hold.s` when > 1).
4. per device `_updateDev` (each in try/catch -> `_fail`, logged once per message, max 40).
5. belts, gullets, sounds, then the open panel's `tick(dt)` (`devices.js:1910`) - the panel's auto-close depends on this.

`f` passed to `frame()` (`devices.js:1902, 2012-2018`): `{dt0: clamp(dt,0,0.1), dt: min(0.3, time since this device was
last animated), t: D.time (s since the hub was made), full: dist <= 48, occ: [entities held here] or NONE, cam}`. Far
devices (48-72 m) animate on frames where `(frameN + (seed & 3)) % 3 === 0` with the accumulated dt. Phases: `dev.ph`
(seeded per device, wrapped at `TAU*1000`).

Light rule (devices.js header 15-16; fx.js 9-10; display.js 12-13): nothing strobes; pulses at most +-22 % and <= 2 Hz
(`DP.pulseWave(ph) = 0.78 + 0.22 sin ph`, `display_pose.js:280`); any glow strength moves at most 0.2 per update
(`toward`, `devices.js:50`); a failing hive falters with `DP.flickerAt(t, seed)` (`display_pose.js:285-301`, a smooth
1.6 Hz dim with eased dips, <= 0.25/frame at 60 fps); never a random brightness per frame (random is used for positions
only: loom twitch `devices.js:931`, dynamo arc paths `1230-1239`).

---------------------------------------------------------------------------------------------------------------------------

## 3. DeviceVisuals internals

### 3.1 Constants (`devices.js:25-41`)

| const | value | meaning |
|---|---|---|
| `H` | 128 | chunk height (tile index math) |
| `BUILD_R` | 64 | visuals built within this many metres of the camera (dist to `dev.mid`) |
| `FREE_R` | 80 | freed after 3 s beyond |
| `LOD_FULL` | 48 | beyond: `att` hidden, `f.full=false`, animated every third frame |
| `LOD_ANY` | 72 | beyond: `grp` hidden |
| `SOUND_R`, `SOUNDS` | 18, 3 | the nearest 3 sounding devices within 18 m sound |
| `PANEL_KIND` | 'hdev' | the panel window kind |
| `DIRS` | `[[0,-1],[1,0],[0,1],[-1,0]]` | N E S W (f index) |
| `HIVE_GLOW` | '#5dff8a' | default glow |
| `GEM`, `GEODE` | colours | gem item key -> colour; cocoon crystal colours |

### 3.2 Maps

`devs` (key `'x,y,z'` -> dev), `beltChunks` (`'cx,cz'` -> belts of a chunk), `gullets` (key -> gullet), `_occ` (anchor key
-> entities), `_kgeo` (kind -> part -> material -> merged geometry), scratch `_v[0..7]` (Vector3), `_q`, `_m` (Matrix4),
`_col`, and `group` ('hollow-devices', in the scene). Constructor (`devices.js:1581-1608`) subscribes to `world.listeners`
(block edits) and `game.on('chunk')`, and replays already-loaded chunks.

### 3.3 The device record (`_track`, `devices.js:1733-1736`)

| field | meaning |
|---|---|
| `key`, `pos` | `'x,y,z'`, anchor cell ints |
| `kind` | device kind string |
| `v` | tile version (-1: none yet) |
| `f`, `fSet` | facing 0..3; whether the tile gave it (else block meta & 3) |
| `yaw`, `cos`, `sin` | `yaw = -f*PI/2`: turns local -z to face DIRS[f] |
| `mid` | world position of `KIND.at` (distance, light, sound) |
| `occ` | tile occ (ids or null, <= 8) - NOT used by the kinds' visuals today |
| `pw` | hive power 0..1 from the tile (1 when unknown) |
| `st`, `cfg` | tile state and cosmetics (objects, never null) |
| `id` | tile `dev` id |
| `vis` | visuals record or null |
| `far`, `miss`, `gone` | timers (free after 3 s beyond 80 m; validation) |
| `seed` | FNV hash of the key (deterministic looks) |
| `ph` | phase (seeded) |
| `glowK` | glow factor (toward `pwK`, 0.2/frame) |
| `pwK` | `(0.25 + 0.75*pw) * falter`; falter < 1 only below power 0.3 |
| `light` | `[sky 0..1, block 0..1]` sampled every 0.5 s |
| `sm` | smoothed values `{gem, flow, grow, hum, brk, spin, pods:0.5, on, mist}` - add yours (pitfall 8) |
| `u` | per-device uniforms for lit materials: `{uLL: Vector3(sky, block, power), uGlowC: Color, uGlowI}` |
| `patch`, `patchT` | the panel's live preview (0.8 s over echoes) |
| `glowHex` | last `cfg.glow` applied to `u.uGlowC` |
| `snd` | sound nodes `{n?, gain, nodes[]}` |

### 3.4 The visuals record (`_buildVis`, `devices.js:2035`)

`{grp, att, own: [], acc: 0, gdv: {uColor: dev.u.uGlowC, uI: 0}}` plus whatever the kind's `build()` adds. `grp`: a Group at
`(x+0.5, y, z+0.5)` turned by `yaw` (device-local frame). `att`: a Group at the world origin (for parts that follow the
occupant's joints in world coordinates). `own`: objects this device owns (InstancedMesh, Points) - disposed by
`_freeVis`. `gdv`: the dv of the 'glow' part of the static geometry.

### 3.5 LOD, culling, cutaway (`_updateDev`, `devices.js:1984-2019`)

- `dist = cam.position.distanceTo(dev.mid)`; build within 64; free after 3 s beyond 80.
- F6 cutaway: `cut = dev.pos[1] + (K.low||0) >= admin.cutAt() + 0.5` hides the whole `grp`; every shader also discards
  fragments with `vWorld.y > uCut` (`devices.js:135, 193, 204...`), so a device straddling the cut is sliced like the
  terrain. `admin.cutAt()` = `cut && camOn ? cutNow : Infinity` (`admin.js:55`).
- `grp.visible = dist <= 72 && !cut`; `att.visible = dist <= 48`.
- Frustum culling: plain meshes (`_mesh`) are culled by three.js with the shared geometry's bounding sphere (merged
  geometries compute it, `devices.js:487`). InstancedMesh (`_inst`) and Points (`_points`) set `frustumCulled = false`
  (they are drawn whenever their group is visible). Belt treads and fx are never culled either.

### 3.6 Power and glow (per frame, `devices.js:2001-2010`)

```js
const fail = clamp((0.3 - pw) / 0.3);
const falter = fail > 0 ? 1 - fail * (1 - DP.flickerAt(this.time * 0.6, dev.seed)) : 1;
dev.pwK = (0.25 + 0.75 * pw) * falter;
if (dev.cfg.glow !== dev.glowHex) { dev.glowHex = dev.cfg.glow; setHex(dev.u.uGlowC, dev.cfg.glow); }
dev.glowK = toward(dev.glowK, dev.pwK, 0.2);
dev.u.uGlowI = toward(dev.u.uGlowI, 0.4 * dev.glowK, 0.2);
dev.u.uLL.set(dev.light[0], dev.light[1], pw);
if (!K.ownGlow) v.gdv.uI = toward(v.gdv.uI, 0.8 * dev.glowK, 0.2);
```
`pwK` scales "how alive" a device looks; `glowK` is the smoothed version for light. `uLL.z` (power) also scales the hive's
lumen light in `worldLight` (`devices.js:89`).

### 3.7 Belts and gullets

- Belts: one InstancedMesh of `S.g.tread` (0.96 x 1 plane at y+1.004) per chunk (`_buildBelts`, `devices.js:2251-2272`),
  rebuilt on any belt edit in the chunk (`_beltsDirty`); the tread scrolls at 1.5 blocks/s times power
  (`clamp((pw-0.1)/0.3)`, `devices.js:2242-2248`) using `powerNear` (the nearest device's power within 48 m; O(devices)).
  Visible within 84 m (`LOD_ANY+12`) and below the cut.
- Gullets: lips torus (flesh) + throat disc (throat material), a swallow every ~4.2 s (`devices.js:2281-2305`).

### 3.8 Sound (`devices.js:2312-2347`, `SOUNDING` 2380-2450)

Every 0.25 s the nearest `SOUNDS`=3 built devices of a kind with a `SOUNDING` entry within 18 m are chosen; each frame
`SOUNDING[kind](D, d, au, k, f)` with `k = clamp(1 - dist/18) * vol.effects * (0.3 + 0.7*pw)`. Persistent nodes go in
`d.snd = {gain, nodes:[...]}` so `_stopSound` (fade 0.15 s, stop/disconnect after 700 ms) can free them; one-shots use
`au._burst(freq, dur, gain, q, type, delay)` / `au._tone(freq, dur, gain, type, slide, delay)` (`audio.js:40, 56`).
Existing: organ (a detuned chord, one oscillator per voice `st.n`, LFO wobble with `brk`), frame (a wet pulse per gland
swell while `sm.flow > 0.05`), dynamo (ratchet clacks, <= 10/s), cocoon (a creak every 5-12 s).

### 3.9 Errors and disposal

`_fail(where, err)` logs once per distinct message (max 40) and counts; tests read `D._errs`. `dispose()`
(`devices.js:2357-2375`) frees every device, belt, gullet, the kinds' merged geometries, every shared geometry, material
and canvas texture.

---------------------------------------------------------------------------------------------------------------------------

## 4. The per-kind contract (`KIND[kind]`)

### 4.1 Shape of an entry (`devices.js:578-582`)

```js
KIND.<kind> = {
  at: [x, y, z],        // REQUIRED. the device's middle in its local frame (metres): distance/LOD, light, sound
  low: -4.4,            // optional. lowest local y (hanging/pit devices): the F6 cutaway hides the whole device only
                        //   when even this is above the cut (cradle -4.4, dynamo -3.3, vine -2.6)
  ownGlow: true,        // optional. the kind drives v.gdv.uI (its 'glow' part) itself (berth, rest)
  parts() { return { base: { chitin: [geo...], bone: [...], glow: [...] }, lid: { chitin: [...] } }; },   // REQUIRED
  build(D, dev, v) {},  // REQUIRED (may be empty): living parts, once per build
  frame(D, dev, v, f) {}, // REQUIRED: animation
};
export const DEVICE_KINDS = Object.keys(KIND);   // devices.js:1577 - used by tests/tools; KIND = Object.create(null)
```
A kind is drawable iff a registry block `hdev_<kind>` exists AND `KIND[kind]` exists (`_ids`, `devices.js:1618`). Unknown
kinds in `hdev_state` are ignored (`devices.js:1847`, guarded with hasOwnProperty: 'constructor' is rejected too).

### 4.2 Local frame

Origin: the anchor cell's centre on its floor (`(x+0.5, y, z+0.5)`). `-z` = the way the device faces (`DIRS[f]`), `+x` its
right side (`[-d[1], d[0]]`), `+y` up, metres. Conversion helpers: `D._toWorld(dev, v)`, `D._toWorldDir`, `D._toLocal`
(4.6). Hanging devices (anchor in the ceiling) extend to negative y; the vine finds its floor with `D._floorBelow`.

### 4.3 `parts()` - static geometry (built once per kind, shared by every device)

`D._kg(kind)` (`devices.js:1716-1726`) calls `parts()` once, then `merge()`s each list into ONE BufferGeometry (positions,
normals, uvs; 16- or 32-bit index; the inputs are disposed). Material keys used by `_static` (`devices.js:2045-2054`):
`'glow'` -> `S.m.glow` with `v.gdv` (renderOrder 10), anything else -> `S.m[key]` with `dev.u` (lit materials: `chitin, bone,
flesh, metal, sinew, throat, resin`). `_static(dev, v, 'base', grp)` is automatic; any other part name must be instanced by
`build()` with a parent: `D._static(dev, v, 'lid', v.lidPivot)` (berth), `'sway'` (cradle, vine), `'wheel'` (dynamo). A part
can also be a geometry container never passed to `_static` and used with a special material manually:
`D._mesh(D._kg('dynamo').memb.memb, S.m.membB, v.membDv, v.wheel)` (`devices.js:1201`).

UV convention: texture coordinates in METRES (`uvm`, `box`, `tube` all do it) - the lit shaders draw ribs at `uRib` per
metre along `vUv.y`, so every part keeps one pitch.

### 4.4 `build(D, dev, v)` - living parts

Make meshes with the helpers (4.6) and parent them to `v.grp` (moves with the device), a sub-group of it (pivots), or
`v.att` (world space, hidden beyond 48 m). Keep per-device values in small "dv" objects (4.6/5.4). Everything made inside
`build` with `_inst`/`_points` is recorded in `v.own` (the manager sets `this._own = v.own` during `_buildVis`).
Initialise any state the kind adds (`v.x = ...`, `dev.sm.newKey ??= 0`).

### 4.5 `frame(D, dev, v, f)` - animation

Read `dev.st` (server state), `dev.cfg` (cosmetics, previewed live by the panel), `dev.pw/pwK/glowK`, `f.occ` (people),
`f.full` (near), `f.dt`, `f.t`, `f.cam`. Typical moves:
```js
sm.flow += ((on && e ? c01(st.flow, 0.5) : 0) - sm.flow) * (1 - Math.exp(-f.dt * 1.2));   // smooth a state value
dev.ph = (dev.ph + TAU * (0.3 + 0.35 * sm.flow) * f.dt) % (TAU * 1000);                 // a phase (< 2 Hz)
v.coreDv.uI = toward(v.coreDv.uI, (0.5 + 0.6 * sm.flow) * DP.pulseWave(dev.ph) * dev.pwK, 0.2);   // light rule
const m = f.full && D._model(e);                                                       // her model, or null
if (!m) { v.cuffs.visible = false; return; }
D._raise(m, 0.22 + 0.25 * sm.flow * dev.pwK);                                           // light her (only raises)
```
Rules: no `new` of materials/geometries/textures; use scratch `D._v[0..7]`, `D._q`, `D._m`, `D._col` (`_spanM`, `_ik`,
`_face` keep their own scratch, so passing `D._v[i]` to them is safe); set `instanceMatrix.needsUpdate` /
`instanceColor.needsUpdate` after writing instances; hide occupant attachments when `!m`; keep work cheap when `!f.full`.

### 4.6 Helper API on D (manager methods used by kinds)

| method | `devices.js` | does |
|---|---|---|
| `_mesh(geo, mat, dv, parent)` | 2056 | a Mesh with `userData.dv = dv`, `onBeforeRender = APPLY`; NOT added to `own` (shared geometry) |
| `_inst(geo, mat, dv, n, parent, colors=false)` | 2065 | InstancedMesh of n (DynamicDrawUsage), `frustumCulled=false`, optional `instanceColor` (filled 1), pushed to `own` |
| `_points(n, dv, parent, seed)` | 2078 | Points with its OWN BufferGeometry (position, color, size) + `userData.meta` (4 seeded floats/point), `S.m.pts`, renderOrder 12, pushed to `own` |
| `_stepCloud(p, t, R, Hh, on)` | 2099 | animates a `_points` cloud (swirl, slow twinkle) |
| `_static(dev, v, part, parent)` | 2045 | meshes of a kind's static part |
| `_kg(kind)` | 1716 | the kind's merged static geometry `{part: {mat: geo}}` |
| `_toWorld(dev, p)` / `_toWorldDir(dev, p)` / `_toLocal(dev, w, out)` | 2122/2126/2127 | local <-> world (in place) |
| `_model(e)` | 2132 | `e.model` if it has `j`, `B`, `j.head`; updates `e.obj` world matrices once per frame (`e._hdevF`); fills `m.s` |
| `_raise(m, L)` | 2140 | `m.setLight(min(1.1, L), m.torchF)` only if L > current light (entities sets the world light first each frame) |
| `_face(mesh, parentGrp, cam)` | 2145 | turn a quad to the camera inside a yawed group (billboard) |
| `_spanM(M, a, b, r)` / `_span(mesh, a, b, r)` | 2151/2158 | a unit cylinder/box from a to b with radius r (matrix / applied to a mesh) |
| `_ik(base, tip, l1, l2, pole, out)` | 2163 | two-bone IK: the joint position |
| `_cuffPoints(m, v)` | 2179 | wrists (elbow joint, y = -lowerArm+1.6 px) and ankles (knee joint, y = -shinLen+1.5 px) world pos/quat/radius |
| `_floorBelow(dev, from, max)` | 2191 | local y of the first solid block's top below a hanging device |
| `devAt(x,y,z)`, `powerNear(x,y,z,r)`, `preview(pos, patch)` | 1871/1873/1862 | for tether/fx/panel |
| `S.m`, `S.g`, `S.tex`, `U` | 1625-1713 | shared materials, geometries, canvas textures, uniforms |

### 4.7 Geometry kit (module functions, metres)

| fn | `devices.js` | signature / notes |
|---|---|---|
| `xf(g, pos, rot, scl)` | 386 | apply TRS (Euler XYZ) |
| `uvm(g, su, sv)` | 391 | scale uvs (to metres) |
| `box(w, h, d, pos, rot)` | 396 | BoxGeometry with per-face metre uvs |
| `cyl(rt, rb, h, seg, pos, rot, open=false, ts=0, tl=TAU)` | 402 | cylinder (partial with ts/tl) |
| `sph(r, pos, scl, ws=12, hs=9)` | 404 | sphere (scaled -> ellipsoid) |
| `torus(r, t, pos, rot, rs=6, ts=24, arc=TAU)` | 405 | torus / arc |
| `lathe(profile [[r,y]...], seg=20)` | 406 | revolved profile (cocoon, chrysalis, bell, pod, basin) |
| `tube(pts, r0, r1=r0, o)` | 414 | CatmullRom tube; `r0` may be `t => r`; `o.segs` (default `round(len*12)` clamp 4..64), `o.radial` (7), `o.knot` (bone knuckles every n m), `o.cap` |
| `merge(list)` | 465 | one geometry from many (disposes inputs) |
| `pair(fn)` | 491 | `[fn(1), fn(-1)]` mirrored |
| `ell(c, r, pol, az)` | 493 | point on an upright ellipsoid |
| `seeded(seed)`, `hashKey(s)` | 61, 65 | deterministic random (same look in every browser) |
| `setHex(col, hex)`, `rawCol(r,g,b)`, `hexCol(hex)` | 53-59 | colours written as-is (LinearSRGB: the shaders output sRGB-like values like the terrain) |
| `toward`, `c01`, `num`, `vOf`, `keyOf` | 43-50 | |

### 4.8 Canvas textures (`devices.js:495-575`)

Made only if `document.createElement` exists (`hasDoc`; null in Node). `S.tex.panes` = `paneAtlas()` 512x64: 8 white-stroke
cells `PANES = ['town','face','road','map','home','kin','river','blur']` (memory loom images; unknown -> 'blur').
`S.tex.glyphs` = `glyphStrip()` 1024x64 angular glyphs (no letters), RepeatWrapping (nexus). Used through `S.m.tex` with a
dv `{uTex, uCell: Vector4(offX, offY, scaleX, scaleY), uColor, uI, uPane}`.

---------------------------------------------------------------------------------------------------------------------------

## 5. Materials and shaders (the biomechanical look)

### 5.1 Shared uniforms `U` (`devices.js:1627-1629`)

`uTime, uDaylight, uMinLight, uFogNear, uFogFar, uHaze, uCut, uAmbColor, uSunColor, uSunDir, uFogColor, uPx` - copied each
frame from `world.materials.shared` (`world.js:381-399`). Every device ShaderMaterial includes them (`mk`, `devices.js:1630`).
GLSL3 (`glslVersion: THREE.GLSL3`, `out vec4 fragColor`): WebGL2 only. Common GLSL (`GL_COMMON`, `devices.js:68-94`):
`cHash`, `cNoise` (value noise), `fogAmt(d)`, `worldLight(N, ll)` with `ll = (sky 0..1, block 0..1, power 0..1)`: sky/sun
light by day, the hive's lumen light `vec3(0.62,0.95,0.72) * (0.45 + 0.55*power)` by block light, `uMinLight` floor.

### 5.2 Lit materials (`LIT_FRAG`, `devices.js:131-187`; made at `1640-1648`)

Per-device keys (dv = `dev.u`): `uLL` (Vector3), `uGlowC` (Color), `uGlowI`. Fixed per material: `uBase, uPat, uRib, uGloss`.

| `S.m.` | uPat | look | base rgb | rib/m | gloss | side |
|---|---|---|---|---|---|---|
| `chitin` | 0 | glossy black plates, a dim seam of `uGlowC*uGlowI` light in grooves where noise is high | .06,.07,.065 | 9 | 1.0 | Double |
| `bone` | 1 | fine ribs, pores, yellowed grooves | .8,.76,.66 | 20 | .15 | Double |
| `flesh` | 2 | raised veins (pinker), wet | .38,.12,.17 | 6 | .55 | Double |
| `metal` | 3 | black plates (5/m grid) and scratches, faint seams | .085,.095,.1 | 4 | .6 | Front |
| `sinew` | 4 | twisted glistening strands | .27,.29,.25 | 7 | 1.2 | Double |
| `throat` | 5 | rings closing inward, animated (`uTime*1.4`), dark centre (uses vUv radially) | .32,.1,.13 | 1 | .6 | Front |
| `resin` | 6 | ribbed amber, a little self-glow scaled by power | .5,.3,.09 | 9 | .7 | Front |

All add a rim glow of `uGlowC` scaled by block light and power. Instancing supported (`VERT` `USE_INSTANCING`,
`USE_INSTANCING_COLOR` -> `vCol` multiplies base / glow).

### 5.3 Special materials (`devices.js:1649-1670`; per-device keys = `material.userData.per`, defaults in parentheses)

| `S.m.` | shader | blending | per-device keys (dv) | used for |
|---|---|---|---|---|
| `glow` | `GLOW_FRAG` | additive, Double, no depth write | `uColor` (#5dff8a), `uI` (0); fixed `uSoft:0` | flat lines/rings of lumen; `color = uColor*vCol*uI` faded by fog |
| `glowSoft` | `GLOW_FRAG` | additive | same, `uSoft:1` (soft disc on a quad) | halos, underglow, throat light, scan sheet |
| `glassB` / `glassF` | `GLASS_FRAG` | transparent, Back/Front | `uLL, uTint (.05,.15,.1), uAlpha (.2), uMistC (1,.6,.2), uMist (0)` | lids, bell, vat (world-space drifting mist) |
| `membB` / `membF` | `MEMB_FRAG` | transparent | `uLL, uTint, uAlpha (.6), uVeinC, uVein (.5), uInnerC, uInner (0), uSeed` | chrysalis, gland skin, sacs, pods, husk (veined, lit from within) |
| `gland` | `GLAND_FRAG` | transparent | `uFlow (0), uI (1)` | blood swirling, gold plasma separating upward |
| `resinB` / `resinF` | `RESIN_FRAG` | transparent | `uLL, uFace (Vector4 world xyz, w=on), uHole (Vector3 radii), uGrow, uSeed, uI, uVeinC` | cocoon shell: discards an ellipsoid at her face, mineral veins creep with growth |
| `cryst` | `CRYST_FRAG` | opaque | `uLL, uColor, uI (.6)` | faceted crystals/gems (flat normals via dFdx) |
| `tread` | `TREAD_FRAG` | opaque | `uLL, uGlowC, uGlowI, uScroll` | belt slats with a moving chevron |
| `tex` | `TEX_FRAG` | additive, Double | `uTex, uCell, uColor, uI, uPane` | memory panes, dais glyphs |
| `pts` | `PTS_VERT/FRAG` | additive | `uColor, uI, uSize` (+ attributes `color`, `size`) | memory cloud, vine drops |

Back/front pairs: the same geometry drawn twice, `...B` with renderOrder 8 then `...F` with 9 (transparent sorting inside a
device is by renderOrder; the B pass is dimmer via `uSide`).

### 5.4 `APPLY` - per-device values on shared materials (`devices.js:376-382`)

```js
function APPLY(renderer, scene, camera, geometry, material) {
  const u = material.uniforms, per = material.userData && material.userData.per;
  if (!u || !per) return;
  const d = this.userData.dv;
  for (const k in per) { const t = u[k]; if (t) t.value = d && d[k] !== undefined ? d[k] : per[k]; }
  material.uniformsNeedUpdate = true;
}
```
Every mesh/instance/points made by the helpers has `onBeforeRender = APPLY`. So: one ShaderMaterial per look for the
whole game; per-device values live in the mesh's `userData.dv`; keys missing from a dv fall back to the material's
defaults. Values are assigned by REFERENCE (`t.value = d[k]`): a dv holds its own Color/Vector objects, except where
sharing is intended (`uLL: dev.u.uLL`, `uColor: dev.u.uGlowC` so a cfg glow change recolours every part). Never write
`material.uniforms.X.value` in a kind (it would change every device). `uniformsNeedUpdate` re-uploads all uniforms per
draw (cost per draw call).

### 5.5 Shared geometries `S.g` (`devices.js:1672-1712`; unit-sized, scaled per use)

`sphere` (r1, 16x12), `quad` (1x1 plane), `pane` (0.22 plane), `disc` (r1 circle), `unitCyl` (r1 h1 open, 8 sides: tendrils,
hoses, cables via `_spanM`), `openCyl` (14 sides: cuffs), `unitBox`, `ring` (torus r1 t.06, lying flat), `gem` (octahedron),
`crystal` (hex prism + point), `lid` (half cylinder 2 m: pod lid), `podCap`, `mask` (ribbed half shell for nose and mouth, in
metres for a head of nominal size, front -z), `lens`, `lensGlow`, `cocoon`, `chrys`, `bell`, `pod`, `basin`, `basinRim`,
`vatGlass`, `vatFluid`, `glyphBand`, `glyphDisc`, `tread`, `lips`, `throatDisc`.

### 5.6 Render order conventions

Belts 1; husk 6; gland core / vat fluid 7; transparent back faces 8; front faces 9; static 'glow' parts 10; points 12;
(fx.js: column 14/15, soft particles 16, glow points 17, flash/arc 18).

---------------------------------------------------------------------------------------------------------------------------

## 6. The 14 existing kinds (reference designs)

Anchor shapes from `sentient/world/blocks.py:823-848` (`HOLLOW_DEVICE_DEFS`), textures `hdev_top:<kind>` /
`hdev_side:<kind>` / bottom `hollow_deck`, pass cutout, tags include `hollow_device` and the kind. Pose = server
`Kind.pose` (`dev_basic.py`). Draws measured occupied & near (grp + att), triangles total.

| kind (block shape) | pose `hold.k` | `at` / `low` | `st` keys read | static parts | living parts (build) | occupant attachments (att) | draws (grp+att) / tris |
|---|---|---|---|---|---|---|---|
| berth (carpet) | berth | [0,.35,-.5] | `on`, `fog` (cfg `fog`) | base chitin/bone/resin/glow; `lid` chitin ribs (`ownGlow`) | lid pivot on +x rail with glass lid (B/F), glass foot cap (B/F), underglow quad | breathing mask on the face (head (0,1.5,-4.05) px), hose to the nearer end port | 10+2 / 6110 |
| frame (carpet) | frame | [0,1.3,0] | `on`, `flow`, `gem`, `gk` (cfg `glow`) | ribcage, spine, gland cradle, chute | Lumen Gland group: core (gland shader), skin (memb B/F), gem (cryst), halo | 4 cuffs + 2 struts (InstancedMesh openCyl) + 8 glow seams; feed tubes are tether.js | 7+2 / 7950 |
| cocoon (carpet) | cocoon | [0,1,0] | `grow`, `cr` | roots, crown tendrils | resin shell (B/F) with a face hole, 36 crystals (9 seeded sites x4, instanced+colour) | face opening follows head (0,3.3,-4.3) px | 5+0 / 3246 |
| loom (stool) | loom | [0,.9,-.5] | (`on`) | desk (metal), bone legs/arch, tray, socket | 26 sinew instances | 2 forearm sleeves + 6 tendrils to the desk, 3 IK tendril-arms twitching to her hands; crown cables are tether.js | 5+1 / 3050 |
| memory (chair) | memory | [0,1.25,0] | `on`, `img` (list) | bone hand/stalk, halo ring, needle sockets | cloud group: haze quad, 64 points, 5 panes (tex) | lens ring + glass + glow + arm before her eyes (head (0,3.3,-5.1)); needles are tether.js | 9+4 / 2816 |
| cradle (chain, non-solid) | cradle | [0,-3.2,0] / -4.4 | `on` | `sway` part: cords (flesh), cap | chrysalis (memb B/F) + inner glow, sways | - (she is the shadow inside) | 5+0 / 3272 |
| organ (carpet) | organ | [0,1.6,.2] | `hum`, `brk`, `n` | back plate, ribs, manifold, 5 bone pipes to 9 m | 10 glow lines (instanced+colour, per-pipe flicker by `brk`) | throat sac (memb B/F) at head (0,-0.3,-2.7), sinew tube to the plate | 3+3 / 5464 |
| dynamo (cube = axle) | wheel (3 slots) | [0,-1,0] / -3.3 | `spin` | `wheel` part (rim, spokes, tread), `memb` geometry, stator + coils | wheel group turning; membrane bays (B/F) | 32 arc segments (instanced, world space) | 6+1 / 21824 |
| maw (carpet) | maw | [0,1.8,0] | `busy` | arch of ribs, teeth, flesh rib | throat light quad, scan bar + sheet | 70 feeler segments (14 x 5 instanced) | 6+1 / 7240 |
| echo (carpet) | echo | [0,1,0] | `on` | base ring, crown, ribs | glass bell (B/F), voice ring rising | ribbed probe (3 instanced, IK) to throat (0,-0.4,-3.1) | 4+1 / 3728 |
| vine (chain, non-solid) | (no holder: `holds=False`) | [0,-1.8,0] / -2.6 | `pods` | `sway` part: vine + coil + bulb | 6 pods (memb instanced), 8 drop points, basin on the floor below (`_floorBelow`) | - | 7+0 / 2630 |
| skinvat (cube) | - | [0,2,0] | `grow` | frame, lid, hooks | husk (6 memb spheres), fluid (glassF), glass (B/F), floor glow | - | 12+0 / 4836 |
| rest (carpet) | - | [0,1.1,.2] (`ownGlow`) | - | niche ribs, flesh, glow veins | - | - | 3+0 / 3292 |
| nexus (carpet) | - | [0,.8,0] | (`glyphs` unused) | dais, rings, spokes | glyph band + floor ring (tex) | - | 4+0 / 2096 |

Mean 7.2 draw calls per device (3-13). Static (merged) vertices per kind: dynamo 13970, maw 3640, berth 3406, frame 3012,
organ 2884, rest 2019, loom 1973, echo 1756, skinvat 1663, cradle 1583, memory 1558, nexus 1342, vine 722, cocoon 651.

---------------------------------------------------------------------------------------------------------------------------

## 7. Performance

### 7.1 Measured

- Devices: table above (3-13 draws, 2-22k triangles each when occupied and within 48 m; beyond 48 m only the `grp` draws).
- People (`HumanModel`, Node measurement with the people test's canvas stand-in): a woman idle (braid, no outfit pieces)
  15 draws / 500 tris; the same woman held with crown + mark + throat clamp 20 draws / 1150 tris; an alien Keeper 17 draws.
  Each person also has 2 canvas-texture materials of its own (skin + face) -> program switches are cheap, texture binds not.
- JS cost of a kind's `frame()` in Node: 0.0002-0.015 ms per device per frame (negligible; the GPU/draw calls dominate).

### 7.2 What a factory costs

Draw calls ~= 7 x devices within 72 m (+ attachments within 48 m) + ~15-20 x people within the 72 m snapshot radius + ropes
(each Chain is one draw; feed tubes 2, crown cables 1-2, needles 10 per memory loom!) + terrain chunks + fx. A hall of 150
devices and 80 captives in view is ~1050 + ~1500 = ~2.5k draws before terrain - heavy for integrated GPUs and very slow
under SwiftShader. Every draw also re-uploads ~15-25 uniforms (`uniformsNeedUpdate`). Transparent B/F passes double the
draws of glass/membrane/resin parts and are sorted per object.

### 7.3 Existing budgets and levers

- No per-frame build budget for devices: every device that comes within 64 m in a frame is built in that frame (cheap:
  Mesh objects on shared geometry) - but the first device of each kind merges its static parts (`_kg`), which can take
  several ms for complex `parts()` (dynamo: 14k vertices of tubes). 30+ new kinds seen for the first time together = a hitch.
  (People have one: `BUILD_MS` 8 ms per frame, `entities.js:36, 304`.)
- People far (> 36 m) animate every third frame; off-screen every fourth (`entities.js:707-710`).
- Snapshots carry people within 72 m of the player (`sim/npcs.py:5637`).
- O(n) scans per frame: `_indexOcc` over all entities; `powerNear` over all devices per belt chunk per frame; `_validate`
  over all devices every 0.5 s.

### 7.4 Recommendations for the expansion

1. Budget builds (e.g. N devices or X ms per frame, nearest first, like `entities.js` `_mayBuild`), and warm `_kg` for the
   hive's kinds while far away.
2. Cap a new kind at ~6 draws near and ~3 far; put repeated elements in ONE InstancedMesh per device (as the loom's 26
   tendrils, the maw's 70 feelers); avoid Points and per-device geometry.
3. For kinds repeated by the dozen (racks, pods, vats), consider instancing the static body ACROSS devices of a kind: one
   InstancedMesh per (kind, part, material) with per-instance matrices; per-device light/glow would then need instance
   attributes (APPLY's per-mesh dv does not work per instance; `instanceColor` already reaches the lit/glow shaders as
   `vCol`).
4. Per-kind LOD radii (a 20 m column needs a larger LOD_ANY and an `at` at its visual centre; today the radii are global).
5. Keep transparent B/F pairs for parts that really need inside/outside views; one front pass for small ones.
6. Ropes: share needles-like ropes, lower segment counts, and use `stepEvery`/`sleep` (chain.js) - tether.js already
   steps every third frame past half range.

### 7.5 Headless / software rendering (tests and tools)

- Node tests (`tests/test_hollow_devices.py`, `test_hollow_people.py` Node part, `test_hollow_ufo_client.py`) run the real
  modules with stand-ins: no WebGL, shaders never compiled; canvas textures null in devices.js (`hasDoc`).
- Chromium + SwiftShader (`--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist
  [--disable-accelerated-2d-canvas]`) compiles shaders in `test_hollow_people.py` (persons only), `test_display_stand.py`,
  `test_browser_play.py`, and the manual tools `tools/hollow_devices_gallery.mjs` (every device kind, occupied/empty,
  day/night, near/far; exits 1 on browser errors), `tools/hollow_tour.mjs` (live hive), `tools/hollow_people_gallery.mjs`
  (poses), `tools/hollow_ui_shots.mjs` (UI, atlas, icons). docs/testing.md:105-133: pass `--fps 8` (or 4) on a busy
  machine, stub `window.AudioContext`, prefer `channel: 'chromium'`, replace `game.renderer.render` with a no-op for logic.

---------------------------------------------------------------------------------------------------------------------------

## 8. The held person: pose pipeline

### 8.1 Pipeline

1. Server pins her at `Kind.body_at` (`n.pos`, `n.yaw`, `n.pose='hold'`; `devices.py:967-981`) and adds `hold` to her
   snapshot (`devices.py:991-1005`): `{k: Kind.pose, m: mode, sg, sa, ey, at: anchor|null, f, s: slot, ...kind snap}`
   (`hooks.py:202-207`; also `sling` for tethered-and-slung, `beam` while lifted, `hooks.py:209-224`). `hold.m` is a DOCS
   mode: captive_mind maps its internal modes through `SPEC[mode][0]` (`captive_mind.py:142-185`; e.g. `muffled -> call`,
   `dizzy -> sag`, `stumble -> resist`, `collapse -> faint`, `rage -> struggle`).
2. `entities._step` (`entities.js:656-729`): `holdOf(st.s)` (`entities.js:867`: npc, alive, not on a Display Stand) ->
   `_holdPlace(e, hold, rdt)` (`entities.js:733-742`) -> `model.holdPlace(hold, dt)` -> `poses.holdGroup` every frame, once
   with null when the hold ends; the wheel's `hold.sp` replaces the ground speed for the gait (`entities.js:726-727`).
3. `HumanModel.update` (`person.js:956-1284`): `hold = s.disp ? null : holdOf(s)`; speed = `holdSpeed(hold) ?? 0` (only the
   wheel walks); no fidgets; activities by `s.anim` (server sends 'idle'/'walk'); `lieDown = 0`; `_pose(p,'hold')` (no-op);
   alien posture skipped; emotion layer (`_emotionLayer`; arms untouched because `s.pose` is set, but chestX/headX/lean
   still added); flinch; then `ho = holdPose(this, p, s, hold, dt)` (`person.js:1156`) sets the targets; `fixed` (no
   crouch/sit/held item/foot IK); feet kept on the floor if `ho.follow` (`person.js:1182-1186`); joints smoothed toward
   targets at `1-exp(-12 dt)` (lie at `-4 dt`); look-at ignored if `ho.look === false`, the head rests lying unless
   `ho.headLying`; eyes from `ho.gaze`; face `expr = ho.expr || s.expr`; lids `ho.lids` (`noBlink`), mouth `ho.talk`; hair
   hinges fall sideways with `holdTurn.rz`; `setHeld(null)`; gear (`_gear`, `person.js:875`).
4. After the people: devices.js reads her joints (attachments, `_raise` light), tether.js her joints (ropes).

### 8.2 The model: joints, units, measures

`HumanModel.build` (`person.js:504-679`): `group` -> `root` (scaled by `s` = metres per skin pixel = `H / B.total`,
`m.s`, `m.dims = {H, s, B, child, legLen (m)}`) -> joints (Object3D, local units = skin pixels):
`hips` (y = legLen) -> `spine` (y = hipsH) -> `chest` (y = waistH) -> `neck` (y = chestH) -> `head` (y = neckH|0, scaled by
`B.headK` for aliens); per side L/R: `shoulderX` (rotation order ZXY; at `(+-(chestW/2+armW/2), chestH-1.5, 0)` on chest)
-> `elbowX` (y = -(upperArm-1.5)) -> `wristX` (y = -lowerArm), `gripX` (y = -lowerArm+1.3, z -0.3); `hipX` (x +-legX on hips) ->
`kneeX` (y = -thighLen) -> `ankleX` (y = -shinLen); `gripTip` on elbowR. The model faces -z; the head box spans y 0..8, z
-4..4 (face at z = -4); the chest box spans y 0..chestH (her back at z = +chestD/2). `B` (skin px, `person.js:478-488`):
`chestW, chestD, chestH, waistW, waistD, waistH, hipsW, hipsD, hipsH, hipsZ, bust, armW, armD, upperArm, lowerArm, legW,
legD, shinW, shinD, thighLen, shinLen, gap, head (8), legX, legLen, torsoH, total` (+ `neckH`, `headK`, `alien` for true
forms). Joint rotations set each frame (`person.js:1202-1209`): `hips (0, pelvisY, pelvisZ)`, `spine (lean*0.6+spineX,
-pelvisY/2, spineZ)`, `chest (lean*0.4+chestX, chestY, chestZ)`, `shoulder (shX, shY, shZ)`, `elbow.x = el`, `hip (hipX, 0,
hipZ)`, `knee.x = kn`, `ankle.x = an`, `neck (-pitch*0.35+neckX, yaw*0.4, 0)`, `head (-pitch*0.65, yaw*0.6, headZ)`; `root`
turns for lying: `(-lie*PI/2, spinA + lie*PI, 0)`.

### 8.3 `holdPose(m, p, s, hold, dt)` contract (`poses.js:87-262`)

Writes absolute joint targets into `p` (person.js smooths them) and returns how the body is carried:

| field | meaning (consumer in person.js) |
|---|---|
| `hipsY` | hips height in skin px (`B.legLen` standing; seated `px(0.04)+legD*0.3`, the model origin is the seat) |
| `lean` | forward lean (spine/chest) |
| `lie` | 1: lying supine (root turned, head toward the yaw's facing) |
| `spin` | rad/s turning on the spot |
| `follow` | keep the feet (or kneeling knees) on the floor |
| `look` | false: ignore a look target (the device holds the head) |
| `headLying` | the head may turn while lying |
| `lids` | 0..1 (`hold.ey` if finite, else the mode's) |
| `noBlink` | eyes held open |
| `talk` | 0..1 mouth working |
| `expr` | `[name, k]` face override or null (`face.js:15-38`: e.g. `humming`, `surprised`, `scared`, `pain`) |
| `gaze` | `[x, y]` eye offset or null |

Sign conventions (`poses.js:12-15`): `shLZ<0 / shRZ>0` arms out; `shLX/shRX>0` arms forward; `shLY<0 / shRY>0` arms turned
in across the body; `el>0` elbows bend; `hipLX/hipRX>0` thighs forward; `kn<0` knees bend; `an<0` toes point;
`spineX/chestX>0` torso back (<0 forward); `headX>0` bows the head; `neckX>0` tips it back. Helpers: `stand(p)` (legs
straight together: hipX 0, kn -0.03, hipZ -+0.03, pelvis/spine/chest rotations 0), `seat(p, B, o, px)` (hipX 1.5, kn -1.45,
hipsY seat), `arms(p, a, el)` (shX 0.03, shY 0, shZ -+a, el).

### 8.4 Every pose (`poses.js:101-247`)

| `hold.k` | body | moved by | flags |
|---|---|---|---|
| `berth` | supine; `arms(0.07, 0.04)`; hipX 0, hipZ -+0.01, kn -0.03, an -0.25 | `sg`: slow struggle (w at 1.1/0.9 rad/s): shZ +-0.06*sg, el +0.175*sg, kn -0.075*sg | `lie 1`, `headLying`; HEAD 0.6; tremble off |
| `frame` | `stand` + `arms(0.24, 0.08)`, hipZ -+0.07 | `sg` (om = 2.4+3.5*thrash): shZ/shX/el/hipX/kn tug, chestY/pelvisY twist; `sa`: kn -0.32sa, spineX -0.08sa, chestX -0.1sa, headX +0.3sa, head roll | `follow` |
| `cocoon` | `stand`, arms crossed: shX 0.42, shLY -1.25/shRY 1.25, shZ 0, elL 1.95/elR 1.85 | only the head (mode layer) | `follow` |
| `loom` | `seat`; shX 0.85, shZ -+0.07; el 0.7 +- 0.16 alternating at 4.2 rad/s; spineX -0.12, chestX -0.06, headX +0.3 | `m:'resist'`: jerky (|w|^0.3) and bursts; `slump`/`despair`: x0.6 | seated |
| `memory` | `seat`; spineX +0.2, chestX +0.07; shX .02, shZ -+0.2, el 1.2; headX -0.3, neckX 0.12 | `sg`: el +0.25 alternating; `md.dart` (relive): darting gaze | `look false`, lids 1, `noBlink`; HEAD 0.25 |
| `cradle` | curled: hipLX 2.0/hipRX 1.9, kn -2.3/-2.35, an -0.3; shX 1.25, shLY -0.45/shRY 0.45, shZ +-0.1, el 1.45; spineX -0.3, chestX -0.3, headX +0.55; hipsY = legLen*0.45 | `holdGroup` turns her on her side (rz 1.45 + sway) about the curled body's middle | `look false`, `headLying`; HEAD 0.4 |
| `organ` | `stand` + `arms(0.06,0.06)`, shX -0.1; chestX +0.08, spineX +0.04; headX -0.4, neckX 0.18 | humming (expr `humming` 0.9, chest vibration `sin(38t)*0.006`) unless faint/limp/resist/break; resist/break: headY shake | `look false`, `follow`; HEAD 0.35 |
| `wheel` | marionette gait from `m.phase` (person.js advances it at `hold.sp`): hipX +-0.42*jerk, kn from cos, an; `arms(0.06, 0.1)` swinging +-0.12 | `m:'resist'`: a stumble now and then; headX +0.08 | `follow`, lean 0.02 |
| `maw` | `stand` + `arms(0.38, 0.05)`, hipZ -+0.06 | fast tremble `sin(57t)*0.03` | `follow` |
| `echo` | kneeling: hipX 0.05, kn -1.62, an 0.6; shX 0.35, shZ -+0.12, el 0.45; headX -0.3 | `m:'speak'`: talk 1, expr `surprised` 0.7 | `follow` |
| `beam` | floating; arms out 0.35 | `sg`: flailing arms/legs; headX +0.5*(1-sg) | `spin 0.35` |
| `sling` | floating limp: shZ -+0.16, el ~0.25, hipX ~0.2, kn ~-0.4; headX -0.3 + slow roll | `holdGroup` reclines (rx 0.42) about the hips | HEAD 0.6 |
| (unknown) | `stand` + `arms(0.08, 0.1)` | - | `follow` |

Mode layer after the switch (`poses.js:249-261`): `headX += md.hx*HEAD[k]`, `headZ += md.tilt*HEAD`, `headY += sin(t*w+ph) *
md.yaw * (thrash ? 0.35+0.65*sg : 1) * HEAD`, `headZ += sin(...)*md.roll*HEAD`, a fine tremble (not berth), `hum` -> expr
`humming` 0.7 (not berth). `ph` is per body (`m.holdPh = (B.legLen * 13.7) % 6.283`, `poses.js:97`): two women of the
same leg length move in step - seed it from the person if a row of identical devices must look unsynchronised.

### 8.5 Modes (`MODES`, `poses.js:32-65`) - the docs list of `hold.m`

`struggle, panic, plead, call, defiant, endure, watch, talk, sag, despair, doze, limp, engaged, dream, faint, count, claustro,
listen, shield, drift, relive, haze, calm, hum, break, speak, silence, work, resist, walk, slump, terror`. Keys: `hx` head
bow/lift, `yaw`/`roll` amplitudes at `w` rad/s, `tilt`, `thrash` (turn grows with sg), `lids`, `talk` (1 talking, 0.5
murmur), `hum`, `tremble`, `dart`. Unknown modes -> `NEUTRAL {lids: 1}` (hasOwnProperty pick). The panel's words for modes
are a separate table (`devpanel.js:35-44`, section 10).

### 8.6 `holdGroup`, `holdSpeed`, `holdLying`

`holdGroup(m, hold, dt)` (`poses.js:267-287`): turns `m.group` (inside `e.obj`) about a pivot `(0, pivot, 0)` with eased
`m.holdTurn = {rx, rz}` (`1-exp(-4 dt)`): cradle `rz = 1.45 + 0.05 sin(0.45t)`, `rx = 0.04 sin(...)`, pivot = `legLen*0.45*s`;
sling `rx = 0.42 + ...`, pivot `dims.legLen`; null hold -> rotation/position reset (tests check exact zeros). `holdSpeed` -> the
wheel's `hold.sp` (0..3, default 1.1), else null. `holdLying` -> `LYING = {berth, cradle}` (`poses.js:25`); the same rule is
duplicated in `entities.js:856` (pick as a low wide shape) and `game.js:576` (`_nearestLooked`).

### 8.7 Attachment points used today (skin px in a joint's frame; `m.s/0.053` scales metre-sized props)

| where | recipe | file |
|---|---|---|
| nose and mouth (mask) | `j.head.localToWorld((0, 1.5, -4.05))`, head world quaternion, scale `m.s/0.053` | devices.js:652-658 |
| face opening | head `(0, 3.3, -4.3)`, radii `0.2/0.24/0.2 * m.s/0.053` | devices.js:850-853 |
| before the eyes | head `(0, 3.3, -5.1)` | devices.js:1031 |
| over the head | head `(0, 5.6, -5.0)`; crown plug `crownPoint()` or head `(0, 8.6, 0.4)` | devices.js:1036; tether.js:430-433 |
| scalp ring | head `(4cos a, 8, 4 sin a)` | tether.js:464 |
| throat | head `(0, -0.3, -2.7)` (sac), `(0, -0.4, -3.1)` (probe), clamp `collarPoint()` or `(0, -0.6, -2.8)` | devices.js:1146, 1374; tether.js:245-248 |
| forearm sleeve | elbow `(0, -lowerArm*0.3, 0)` -> `(0, -lowerArm-1.4, -0.2)`, r = `(max(armW,armD)/2+0.55)*s` | devices.js:905-910 |
| inner forearm | elbow `(0, -lowerArm*0.55, -(armD/2+0.15))` | tether.js:307-308 |
| wrists / ankles | `_cuffPoints` (elbow y `-lowerArm+1.6`, knee y `-shinLen+1.5`) | devices.js:2179-2189 |
| over the shoulder front | `shoulder.localToWorld((+-0.4, 1.0, 0)) + fw*ra*0.8`, y + ra + 0.025 | tether.js:311-318 |
| body solids for ropes | head sphere, torso as two capsules, arms (`_body`) | tether.js:358-382 |
| right hand grip | `gripPoint()` (`j.gripTip`) | person.js:763 |

Never attach to chest front, pelvis or buttocks (server `life/body.py:27-45`, intimate flags; see section 15).

### 8.8 Her gear (person.js) and other looks

`setCrown(cr)` (`person.js:775`: band, spines lying closer with grip, eased pulse <= 1.6 Hz), `setMark(k)` (`805`: sigil on the
back of the left hand, 1 glowing / 2 scar), `setClamp(on)` (`828`: throat clamp with a socket), `setCloak` (aliens). Her
clothes are her skin texture and pieces (`skin.js` paints them; nothing in skin.js depends on `hold`); the Hollow never
removes clothing.

### 8.9 The aliens who run it

True forms are person.js models with caste proportions (`alien.js:28-38, 66-85`), painted carapace (`skin.js:1507-1746`),
pieces (cranium, dorsal tubes, claws, crest/plates/apron/hood/hump), stance (`alienPosture`, `alien.js:190-202`). Pitfall:
their work at devices is sent as `anim: 'work'` (`alien_actions.py:1955, 2044`), and person.js has no `'work'` case
(`person.js:1039-1132`) -> a working alien stands still (stance + slow head turn). Operator animations (tending, probing,
loading a rack) need new `anim` cases in person.js (and server anim names).

---------------------------------------------------------------------------------------------------------------------------

## 9. Ropes on people (`tether.js`)

Selection per person each frame (`tether.js:150-158`): `lead` (snapshot `lead` and no collar), `feed` (`hold.k === 'frame'`),
`crown` (`hold.k` loom|wheel and `s.crown`), `needles` (`hold.k === 'memory'`). Key `id:kind`; built only within
`RANGE = {lead:48, feed:40, crown:40, needles:24}`; hidden out of range / cut / invisible, freed after 3 s or when the field
goes; stepped every third frame past half range. Device geometry is re-derived from `hold.at`/`hold.f` (`_dev`,
`tether.js:480-486`: `c` anchor floor centre, `d` facing, `side`) with offsets that duplicate devices.js constants:
gland at `c + (0, 2.55, 0) - 0.1d` (= `GLAND_C`), loom socket `c + 1.0d, y+0.95`, dynamo axle `c.y + 0.5`, memory halo centre
`c.y + 1.62 - 0.05d` (= `HALO_C`). The frame's flow comes from the tile (`_tile(A).st.flow`, every 0.5 s). `onFx`:
`hollow_pulse` -> crown cables flash; `hollow_stun` -> tether tug.

`Chain` (`chain.js:26-...`): `new Chain(scene, world, length, segments, audio, opts)`; opts `{geo, mat (shared, never
disposed), name, radius, gravity, drag, iters, collide, bend 0..1, look: 'links'|'segments'|'tube', thick, sides, flow,
stepEvery, sleep}`; per frame `update(dt, a, b)`; `setLength(L)`, `tug()`, `dispose()`; properties `solids` (round solids it
slides round), `pull` (steady force), `via {i, at, k}` (a soft pin), `p` (positions), `n`, `L`, `ready`, `mesh`. Tube
look: `uv.y` 0..1 from end a to b (flowing shaders: `FEED_FRAG`, `CABLE_FRAG`, `tether.js:40-81`).

To add a rope for a new kind: add a case to the selection, a `RANGE` entry, an `_<kind>(it, e, m, dt)` method creating
chains once (`it.chains`, `it.mats`, `it.objs`) and updating ends from joints + `_dev(h)` offsets that match the kind's
constants in devices.js.

---------------------------------------------------------------------------------------------------------------------------

## 10. The device panel (`devpanel.js`)

### 10.1 Lifecycle and protocol

- Open: server `hdev_open` (after `use_block` within 6 m, or the captive menu's `device` entry) -> `Hollow.openPanel`
  (`index.js:52-58`): refresh the open panel if it is the same cell, else `game.openWin(devicePanel(game, m), {sticky:true,
  dim:false})` -> `ui.open` (`ui.js:327-344`) closes every other window (no `stack`), unlocks the pointer and sets
  `input.uiMode` (the player cannot move or act while it is open: `player.js:112-147`).
- Refresh: every later `hdev_open` (the server re-sends after each push of that device, `devices.py:409-411`, and after
  each `hdev_act`, `devices.py:1169`) -> `refresh(m)` rebuilds state rows, occupants, actions and fields (pitfall 2).
- Live: `hdev_state` -> `onState(m)` (`devpanel.js:115-136`): ignores older `v`; `gone`/`tile:null` -> close; takes `st`, `pw`,
  `cfg` (`_takeCfg` skips the key being dragged and keys pending send; then `_setControls`); occupant ids changed ->
  rebuild occupant blocks with names from snapshots until the next refresh.
- Act: `_act` (`devpanel.js:304-320`): `free` asks first (label + '?' for 3 s, class `armed`; second click sends); any action
  flushes pending cfg then sends `{t:'hdev_act', pos, a, slot}` (slot or null). Disabled buttons send nothing.
- Settings: `_edit(k, v, final)` (`devpanel.js:332-344`): set `cfg`/`pending`, `game.hollow.devices.preview(pos, {k: v})` at
  once, send `{t:'hdev_cfg', pos, cfg: pending, final}` at most every `SEND_MS` 160 ms while dragging and once on release.
- Tick (`devpanel.js:356-368`, from `DeviceVisuals.update`): every 0.5 s close if the player is > `CLOSE_R` 9 m from the
  anchor centre, the block is no longer `hdev_*`, `gone`, or the player is dead; else follow each occupant's `hold.m`.
- Close (`_close` / `dispose`, `devpanel.js:370-384`): flush pending, send `{t:'hdev_close', pos}`.

### 10.2 Layout (DOM, classes) and widgets

`panel(label, {id:'hdev-panel', icon:'station'})` (util.js:94) -> body `.hdp-body`:
1. `.hdp-desc` - the client's `DESC[kind]` (`devpanel.js:18-33`; the server's `describe` is ignored).
2. `.hdp-state` - meter "Hive power" (red < 0.3 "failing") + per-kind rows `.hdp-kv` (`_state`, `devpanel.js:145-180`: berth
   Stasis/Mist; frame Draw/Gem; cocoon Growth/Crystals; cradle Hush; organ Hum (voices)/Chord; dynamo Wheel rad/s/Walking; maw;
   echo Bell; memory Reading (`IMG_WORDS`); vine Pods; skinvat Skin; default nothing).
3. `.hdp-occs` - one `.hdp-occ` per slot (`data-slot`): `.hdp-name`, `.hdp-doing` (server `words`, then live `MODE_WORDS`
   of `hold.m`, "No longer held here"), meters `.hdp-meter` (label `.hdp-ml`, bar `.hdp-bar > .hdp-fill`, value `.hdp-mv`):
   Health (hp), Blood, Fear (`fearWord`), Conscious (`wakeWord`), the kind's own (`OWN`, `devpanel.js:46-50`: frame
   `plasma` [inverted, pitfall 3], cocoon `bone`, cradle `hush`, loom/dynamo `energy`); `.hdp-acts.in` for slot actions.
   Empty: "Nobody is held here." / "Place n: empty" / "Every place here is empty."
4. `.hdp-acts` - device-level actions (slot null or slot not occupied). Button: `btn small` (+`danger` for free),
   `data-a`, icon by verb (`free` door, `halt` pause, `jam` lock, else hand), disabled with `title=why` and `.hdp-why` text.
5. `.hdp-section` "Settings" `.hdp-fields` - rows `.hdp-row` per field: `color` (`<input type=color>` + hex), `range`
   (`<input type=range min max step>`; % if 0..1 else fixed decimals of `step`), `check` (checkbox). Hidden when no field.
6. `.hdp-foot` - Close.
CSS injected once (`ensureStyle`, `devpanel.js:391-430`, `#hdev-panel.win` right-docked 368 px, `adm-right` animation); armed
style `.btn.danger.armed` in `web/css/style.css:1120`.

### 10.3 What the panel takes from `hdev_open`

`label` (title), `kind`, `st`, `pw`, `v`, `occ[{slot,id,name,mode,words,vit:{hp,blood,fear,conscious,plasma,bone,hush,energy,
+kind vitals}}]`, `actions[{a,label,slot,enabled,why}]`, `fields[{k,type,label,value,min,max,step}]`, `cfg`. Ignored today:
`describe`, `dev`, `hive`, `refresh`, kind vitals not in `OWN` (berth `stasis`/`since`, frame `deficit`/`plasma_ml`/`flow`, cocoon
`growth`, cradle `sedation`, dynamo `strain`, echo `voice`).

Actions offered by the server today: `free` per occupied slot (every holding kind, label `Kind.free_label`), frame `halt`
(slot 0), dynamo `jam` (slot 0). The client renders ANY action and ANY field the server sends - it has no allow-list.

### 10.4 Tests that pin the panel (`tests/test_hollow_devices.py:395-478, 591-624`)

Kind `hdev`, id `hdev-panel`, style once; meters exactly `["Hive power","Health","Blood","Fear","Conscious","Plasma deficit"]`
for the frame spec; actions enabled/disabled with why; `free` in her block; field inputs `glow:color, pulse:range,
veins:checkbox`; action message shape; free two-click within 3 s; cfg throttle (2-4 messages, first immediate, last final);
echo never moves the dragged value; checkbox sent at once; closes at distance and when the block goes; malformed spec never
throws.

---------------------------------------------------------------------------------------------------------------------------

## 11. The NPC Display Stand's panel (`displaymenu.js`) - the model to follow

Opened by right-click/E/X on the plate (`player.js:549`, `use_block`) or "Field settings" in the held person's menu;
`game.js:251-256`: `display_open` -> refresh or `openWin(displayMenu(game, m), {sticky:true, dim:false})`; `display_state` ->
`displays.onState` + `panel.onState`; `display_presets` -> `onPresets`. Docked right (`#display-panel.win`, style.css:1084-1120,
372 px).

Widgets (built ONCE in `_build`, `displaymenu.js:98-177`; values updated in place by `_setControls`/`_values`/`_header`):
- Header `.dp-head`: who (`Holding <name> - <time held in game time>`), activity (snapshot `act`), a Comfort meter
  computed by the same pure formula as the server (`DP.strain(DP.limited(cfg, lim), pf)` -> band colour + word,
  `displaymenu.js:258-286`), hints (recovering countdown, how to put someone in).
- Sections `.dp-section` with icon titles: Motion (sliders rot with a centre detent, face + "Face me" button, sway,
  height, bob, tilt), Restraint (arm, leg, hip, slack sliders, waist check, cuff style radios), Field (energy colour +
  8 swatches + field colour with a Link checkbox, glow, veil, pulse, sparks, hum, scan check, light), Presets (select +
  Load/Delete, name input + Save).
- `_slider(parent, k, label, lo, hi, step, tip, extra)` (179-199): `<input type=range>` with tooltip, a right-aligned value
  `.dp-v`, a note line `.dp-note` under it (live explanations: "limited to 1.20 m by the ceiling", "glaring: hard on their
  eyes"); 0..1 keys shown in % (`PCT`); values clamped/rounded by `DP.SPEC`.
- `_check` (201), `_colour` (208), radios (127-136).
- Footer: Reset (all defaults, facing kept), Release (danger, armed two-click "Release Mara?" 3 s), Close.
Protocol: `display_cfg {x,y,z,cfg,final}` (throttled 160 ms + final), `display_reset {x,y,z}`, `display_preset {op:
load|save|delete, name, x,y,z}`, `display_release {x,y,z}`, `display_close {x,y,z}`; in: `display_open {pos, v, occ, name,
since, pf, lim, cool, creative, cfg, presets}`, `display_state {pos, v, occ, name, since, pf, cool, lim, cfg, gone}`. Local
preview `game.displays.preview(pos, patch)` (`display.js:317`); panel `tick` from `display.js:409` (close > 9 m, stand gone,
dead). Two panels stay in step: a dragged control is never overwritten by an echo.

What a "panel like the Stand's" for devices needs beyond devpanel.js today (client + server protocol):
- build controls once per field-spec signature; on refresh update values, occupant blocks and actions in place (keep the
  armed button, keep the dragged element);
- field metadata: section (`sec`) with icon, tooltip (`tip`), unit/format, live note, enum type (radio/select) and swatches -
  each new type also needs server `Kind.clean_cfg` support (`devices.py:177-198`);
- a header that shows how long she has been held (`vit.since`), a kind-specific gauge computed from shared pure maths
  (as `display_pose.js` is shared with `sentient/sim/display_cfg.py`);
- presets (per kind), Reset, per-slot controls;
- the content rule decides which controls may exist (section 15): cosmetic (colour, mist, glow, hum loudness, sway of a
  vine), protective one-way levers (halt, free, jam, ease/vent/rinse - lowering only), never a lever that starts or raises a
  procedure.

---------------------------------------------------------------------------------------------------------------------------

## 12. Opening panels, targeting, interaction

- `player.js:541-552` `_interactive(t)`: blocks tagged `hollow_device` are interactive; `player.js:403-454`: right-click / E
  (`interact`: KeyE, Mouse2 - `sentient/app.py:16`) or X (`sit`, `player.js:480`) on the targeted block sends
  `{t:'use_block', x, y, z, face, hit}`; the server answers `hdev_open` (or "Step closer to it." beyond 6 m).
- The target is the block under the crosshair by its VISUAL boxes (`world.js` `raycast` -> `shapeBoxes` -> `shapes.js`):
  carpet `[0,0,0,1,1/16,1]` (`shapes.js:101`), plate 3/16 (102), chair (110-116), stool (117), chain `[7.5/16..8.5/16]` column
  (205), cube. Device meshes are not pickable; a person picked under the crosshair (`entities.pick`) wins over the block
  (`player.js:410-427`) -> her NPC menu, where the server adds `labels: {free: <label>, device: 'Device'}` (`panels.js:683-690`,
  green `.btn.hollow`, icons `unlock`/`hive`) and `npc_action {a:'device'}` opens the panel.
- Implication for big/hanging/overhead devices: give them an anchor the player can aim at (a floor carpet/plate or a
  console block), or add client-side picking of device bounds (a per-device AABB test near the crosshair that sends
  `use_block` for the anchor) - today neither exists.

---------------------------------------------------------------------------------------------------------------------------

## 13. Effects (`fx.js`) and audio

### 13.1 Handled `hollow_*` fx (`fx.js:392-477`; hearing distances `HEAR`, `fx.js:278-279`)

| kind | fields | drawn | sound (`audio.js`) | HEAR m |
|---|---|---|---|---|
| `hollow_strip` | id, pos | column shimmer over her (1.4 s, #9dffc0) + sparks pulled from elbows/hips/chest toward the nearest alien within 4 m (`emit`) | `hollowStrip` | 40 |
| `hollow_shed` | id, pos | 46 dark flakes, 42 green sparks, flash at the head | `hollowShed` | 45 |
| `hollow_mask` | id | two ripples over the face | `hollowMask` | 14 |
| `hollow_gem` | pos, k | flash + 26 sparks in the gem's colour (`GEMS` by words in k) + 8 white | `hollowGem(loud, pitch)` | 36 |
| `hollow_beam` | ufo, id, on | (ufo.js flares the emitter) the sweep once (`claimOnce`) | `hollowSweep` | 150 |
| `hollow_stun` | id, by | arc ribbon from the alien's hand to her chest, sparks, flash; tether tug (tether.js) | `hollowStun` | 45 |
| `hollow_mark` | id | glow on the back of her left hand 2.6 s, smoke | `hollowMark` | 18 |
| `hollow_chord` | pos, n, broken | broken: violet vertical shock ring | `hollowChord(loud, n, broken)` | 90 |
| `hollow_screech` | id, pos | - | `hollowScreech(loud, delay=d/343)` | 140 |
| `hollow_crack` | pos | blue + violet sparks, dust, flash | `hollowCrack` | 45 |
| `hollow_pulse` | id | crown glow + ring; crown cables flash (tether.js) | `hollowPulse` | 30 |
| `hollow_land` | ufo, pos | ground shock ring + dust ring; hull bump (ufo.js) | `hollowLand` | 120 |

Sent by the server but ignored by the client (docs/hollow.md:207-210): `hollow_hold`, `hollow_free`, `hollow_gulp`,
`hollow_maw`, `hollow_bleed`, `hollow_tether`, `hollow_crown`. Beyond 120 m (260 for land) or above the F6 cut an fx is
heard only (`fx.js:400-403`, `_sound` map 480-489); loudness `clamp(1 - d/HEAR, 0.04, 1)`.

### 13.2 Building blocks

`_add(f)` (`fx.js:504-565`) kinds: `flash` (sprite of `S.dot`, rises and falls once), `shock` (ring r0->r1, alpha, `vertical`),
`column` (two-pass column shader over a body, follows `f.id`), `emit` (sparks streaming from her joints to `f.by`), `ripple`
(ring on the face, head frame), `arc` (camera-facing ribbon with smooth wander), `mark`/`crown` (sprite + ring). Each has
`dur`, optional `delay`, `color`, `at`/`id`. Pools (one draw each): `_sparks(p, n, color, speed, life, dir, spread, grav,
size, drag)` (360 additive glow points), `_flakes(p, n)` and `_dust(p, n, r, speed, life, rgb, ring, alpha, s0, s1)` (240 soft
points, normal blending, lit by daylight). Positions: `_joint(e, name, x, y, z, out)`, `_headPt`, `_chestPt`, `_handPt`,
`_crownPt` (`fx.js:347-376`). Light rule: `bump` (once up and down), arcs rise <= 0.2/frame (`fx.js:719`).

Shared exports used by ufo.js/tether.js (and available to new code): `TAU, GREEN (0x5dff8a), ease, camOf, hazeU, hazeAt,
hazed(mat, U, uMin, add)` (fog a built-in material like the land), `radialTex(size, fn)`, `groundBelow(world, x, y, z, depth)`,
`claimOnce(hub, key, sec)`, `pxScale(game, cam)`, `NOISE_GLSL`, `COLUMN_VERT/FRAG`, `columnUniforms`, `columnMats`,
`GLOWPT_VERT/FRAG`, `glowPoints(n, U, minPx)` (`fx.js:19-231`).

### 13.3 Adding an fx kind

Server sends `{t:'fx', kind:'hollow_<x>', ...}` (broadcast) -> no change in game.js (prefix routing) -> add a branch in
`HollowFx._onFx`, an entry in `HEAR`, in the far-sound map `_sound`, and an `audio.js` method (`hollow<X>(loud)` built from
`_burst/_tone/_sweep/_voice`, `audio.js:40-167`). Device-bound visuals (a pod bursting open, a vat draining) can instead go in
a new `DeviceVisuals.onFx(m)` - the hub calls `onFx` on every part that has one (`index.js:60-65`); DeviceVisuals has none
today. Test: `tests/test_hollow_ufo_client.py` runs every effect with and without a sound card and checks the 0.25/frame rule.

### 13.4 Audio primitives (`audio.js`)

`_burst(freq, dur, gain, q=1, type='bandpass', delay=0)` (noise through a filter), `_tone(freq, dur, gain, type='sine', slide=0,
delay=0)`, `_sweep(f0, f1, dur, gain, q=2, type='bandpass', delay=0)`, `_voice(freq, dur, gain, {type, formant, q, attack, slide,
delay, vib, vibHz})`; persistent graphs like `hollowHum(pitch)` return `{set(gain), stop()}`. All scale by `vol.effects`; no-ops
without `ctx`.

---------------------------------------------------------------------------------------------------------------------------

## 14. Textures, blocks, icons

### 14.1 Block textures (`textures.js`)

32x32 painters, one layer of a WebGL2 texture array per texture NAME (`buildBlockTextures`, `textures.js:4456-4478`); a name
`base:param` calls `P[base](t, param)` (`paint`, `textures.js:4480-4503`); every Hollow texture is checked by
`tests/test_hud.py:112-124` (own painter, deterministic). The Hollow section (`textures.js:3841-4445`):
- Palettes (3847-3852): `HGREEN #5dff8a`, `HDARK #030605`, `CHITIN` (9 steps #040706..#80a08c), `HBONE` (8), `FLESH` (8 dark
  red-purple), `AMBER` (8), `LAVENDER #b69cff`.
- Helpers: `gloss(ramp, v)` (smooth ramp), `rimW` (rim light on a mask, wrapping), `hiveGlow(t, shape, {c, core, halo, r, hot,
  a})` (a soft green halo round a pale core - the only way glow is painted), `hexCells`, `branches(r, {n, len, w, wiggle,
  fork, depth, x, y, a})` (veins/roots), `seamCol(s)`, `hiveDeck(t, {v, n, pins, ramp})`, `shape()` masks with `disc, discw,
  ring, ellipse, rect, poly, stroke, px, pw` (base class `Draw` `textures.js:69-126`, `Shape` 236-243: drawing into a 0/1 mask).
- Materials: `hollow_carapace` (3922), `hollow_carapace_top` (3942), `hollow_bone` (3959), `hollow_bone_top` (3972),
  `hollow_flesh` (3991), `hollow_resin` (4008), `hollow_deck` (4028), `hollow_grate` (4029), `hollow_glass` (4036),
  `hollow_lamp` (4046), `hollow_vein` (4066), `hollow_conduit` (4085), `hollow_bars` (4096), Seal-Door `hollow_door_lo/up`
  (4114-4144), `hollow_spines` (4145), `hollow_pad` (4160), belt `top/side/front` (4175-4205), gullet (4218-4230), ossuary
  `hollow_vault(_top/_front)` (4237-4266).
- Device anchors (4268-4445): `HDEV_SIGIL[kind](shape)` (4273-4330: pod, ribcage+gland, rooted shell, weave, eye under
  needles, pipes, wheel, jaw, bell, closed eye, glyph ring); `hdevPlate(t, kind)` (4332: deck, bone ring, chitin, the sigil in
  `hiveGlow`; an unknown kind falls back to `rest`'s sigil); `hangCord` (4345, chain shapes: columns 15-16); `P.hdev_top(t,
  kind)` (4352: special cases cradle/vine (cleared but a cord stub), loom seat, memory seat, skinvat fluid, dynamo); 
  `P.hdev_side(t, kind)` (4380: cradle/vine item-icon pictures + cord, loom stool sides, memory chair back, dynamo coil,
  skinvat window, else a chitin edge with a green seam in rows 28-31 - only rows 30-31 show on a carpet).

### 14.2 Blocks and shapes

`HOLLOW_DEVICE_DEFS` (`blocks.py:823-838`): `(kind, label, shape, colour, light)`; the loop (840-848) appends
`hdev_<kind>` blocks with `pass: cutout`, textures `hdev_top:<kind>`/`hdev_side:<kind>`/`hollow_deck`, `furniture: 'hdev'`,
tags `["hollow","alien","device","hollow_device",kind]`, `value 25`, `solid: False` for `chain`. The comment at
`blocks.py:763-764`: ids are appended and never move - append new kinds at the END of the list. Usable shapes (client
`shapes.js` boxes): `carpet` (1/16 slab: a socket plate on the floor), `plate` (3/16), `stool`, `chair` (facing meta),
`chain` (non-solid hanging cord), `cube` (axle, vat), `bench`, `table`, `pipe`, `slab`... (`shapes.js:86-149, 180-222`).
The client never draws anything of the anchor itself - the chunk mesher does, from the textures.

### 14.3 Icons (`icons.js`)

Hollow icons: `hive, ufo, crown, tether, pod, gland, cocoon, organ, wheel, maw, bell, cradle, memory, vine, sigil, gem, unlock`
(gradients `ch`, `ag`, `lv`, `am`); `icon(name)` logs an error and shows `info` for an unknown name (`icons.js:604-611`);
`tests/test_hud.py:243-245` checks the Hollow set. The device panel uses `station` for every kind today.

---------------------------------------------------------------------------------------------------------------------------

## 15. Content boundaries: where the client enforces them (and where it cannot)

| rule | client side | enforced by |
|---|---|---|
| nothing sexual | poses.js header (4-10): fixed neutral poses; no mode/expression is sexual | review + `test_hollow_people.py` pose checks; `tests/test_hollow.py` scans server strings only |
| adults only | none (the server never puts a minor in a device: `target_ok`, `hollow/__init__.py:62-65`; entry `devices.py:445-446`) | server |
| items, never clothing | person.js draws her own clothes always; fx `hollow_strip` only shows sparks from hands/hips/chest positions for items | server `units.strip_items` |
| intimate parts never touched | devices.js/tether.js attach only to head/face/throat/scalp/forearms/wrists/ankles/shoulder tops/back; ropes use body solids so they never pass into the body | review; server `touches` filtered by `_INTIMATE` (`devices.py:47-51, 882`; `life/body.py` chest, pelvis, buttocks are intimate) |
| device poses neutral | legs together (`hipZ` within +-0.07), arms at sides/crossed/forward; cradle curled; berth supine; nothing spread | `test_hollow_people.py:443-481` (per pose numbers) |
| panel never starts/intensifies harm | devpanel renders whatever `actions`/`fields` arrive - no allow-list | server `Kind.actions/act/fields` (today: free, halt, jam; cosmetic fields). Consider a client allow-list of verbs (free/halt/jam/...) and cosmetic field keys as defence in depth |
| no device kills | visual only | server (frame stops at 0.32 blood loss etc.) |

---------------------------------------------------------------------------------------------------------------------------

## 16. How to add one more device kind - the complete checklist

Server prerequisites the client depends on (summary; the server map has the details):
- `sentient/world/blocks.py:823-838`: append `("<kind>", "<Label>", "<shape>", (r,g,b), light)` at the END.
- `sentient/hollow/dev_basic.py`: a `Kind` subclass (`kind`, `label`, `describe`, `pose` = the `hold.k` the client poses,
  `slots`, `free_label`, `touches` (non-intimate), `body_at`, flags); `dev_<kind>.py` for `st0`, `work`, `tick`, `snap`,
  `actions`/`act` (one-way levers only), `fields`/`clean_cfg` (cosmetic), `vitals`.
- `captive_mind.py` `KIND_MODES[kind]` (+ `SPEC` modes mapping to docs modes), `captive_lines.py`, `hive_gen.py` placement.
- (Recommended) the `hdev` branch in `chunk.client_tile` (section 1.3).

Client:
1. `devices.js`: `KIND.<kind> = {at, low?, ownGlow?, parts, build, frame}` before `DEVICE_KINDS` (line 1577). Constants for
   positions other modules need (like `GLAND_C`, `HALO_C`) at module level. New smoothed keys: init in `build` or add to
   `_track`'s `sm` literal (1735). New shared shapes: `S.g.<name>` in `_makeShared` (1672-1712; disposed automatically). A new
   look: a new `*_FRAG` + `S.m.<name> = mk(FRAG, {per-device defaults}, {transparent, side, blending, fixed})` (1630-1670).
   Optional sound: an entry INSIDE the `const SOUNDING = {...}` literal (2380-2450; it is declared after the kinds).
2. `poses.js`: a `case '<pose>'` in `holdPose` (101-247) using `stand/seat/arms`, `sg`/`sa`/`t`/`ph`; add to `HOLD_KINDS` (23);
   `HEAD` (69) if the device holds the head; `LYING` (25) + `entities.js:856` + `game.js:576` if she lies; `holdGroup` (267)
   if the figure must be turned (and reset on null); `holdSpeed` (291) if she walks in place. New modes -> `MODES` (32-65).
3. `tether.js` if ropes/needles/cables run to her (section 9).
4. `devpanel.js`: `DESC` (18), a `_state` case (153-178), `OWN` (46) for the kind's own vital (server `vitals` key),
   `MODE_WORDS` (35) for new modes, `IMG_WORDS` if relevant; icon per verb in `_actions` (241) for new action verbs.
5. `fx.js`/`audio.js` for new `hollow_*` effects (13.3), or `DeviceVisuals.onFx`.
6. `textures.js`: `HDEV_SIGIL.<kind>` (4273) and, for a non-carpet shape, cases in `P.hdev_top` / `P.hdev_side` (4352-4445).
7. `icons.js` an icon if the panel/menu should show one.
8. Tests: `tests/test_hollow_devices.py` - `ST.<kind>` state (149-151), hanging kinds' placement y and occupant offsets
   (194, 199), multi-slot `hold` list (198), the line layout (193; use a grid past ~25 kinds), meters/fields expectations if a
   panel spec is tested; `tests/test_hollow_people.py` - a `pose('<pose>', {...})` (126-157) and a check (443-481); registry
   fallback names list (`test_hollow_devices.py:489-491`). Tools: `tools/hollow_devices_gallery.mjs` (`ST` 152, `HANG` 155,
   occupant spots 185-200), `tools/hollow_tour.mjs` (`CAM` 98), `tools/hollow_people_gallery.mjs` (`HOLDS` ~117-136).
9. Docs: `docs/hollow.md` (blocks 68-74, hold table 118-131, st list 144-149, device list 151-179, panel 181-190, fx 201-210,
   kinds table 779-792), `docs/client.md:508-546`, `docs/testing.md`.
10. Verify: `python tests/test_hollow_devices.py`, `python tests/test_hollow_people.py`, `python tests/test_hud.py`,
    `python tests/test_hollow_ufo_client.py` (if ropes/fx), then `node tools/hollow_devices_gallery.mjs --kinds <kind>` (GLSL,
    looks, panel PNGs) and `node tools/hollow_tour.mjs --only <kind>` in a live hive.

---------------------------------------------------------------------------------------------------------------------------

## 17. Worked example: the "harp" (Spine Harp) - modelled on frame + organ

Theme: she stands with her back to a harp-frame of bone; six sinew strings run from its pegs into her upper back (the
`back` region: not intimate); beads of lumen climb the strings while it draws (`st.draw`). Panel: halt ("Still the strings")
and free ("Unhook the strings"); a cosmetic glow colour. Pose: upright, arms a little out, shoulders drawn back toward the
frame, head bowed.

### 17.1 Server shape the client expects

```python
# blocks.py, appended at the END of HOLLOW_DEVICE_DEFS
("harp",    "Spine Harp",              "carpet", (60, 70, 64),    5),
# dev_basic.py
@register
class Harp(Kind):
    kind = "harp"; label = "Spine Harp"; noun = "the spine harp"; pose = "harp"
    describe = "A harp of bone behind her; sinew strings in her upper back draw lumen from her nerves."
    touches = (("back", "pain", 0.35), ("neck", "pressure", 0.2))
    free_label = "Unhook the strings"; free_s = 3.0; draw = 0.02
# dev_harp.py: st0 -> {"draw": 0.0, "on": True}; actions -> [{"a": "halt", "label": "Still the strings", "slot": None,
#   "enabled": on, "why": None if on else "The strings are still."}]; fields -> [{"k": "glow", "type": "color", ...}];
#   vitals -> {"lumen": 0..1}
```
(`slot: None` keeps the device-level action in the general row: pitfall 21.)

### 17.2 devices.js

```js
// --- harp: a bone harp-frame behind her, six sinew strings from its pegs into her upper back, beads of lumen climbing them
const HARP_N = 6;
const PEG_X = (k) => -0.3 + k * 0.12;                         // the pegs along the neck (local x)
KIND.harp = {
  at: [0, 1.2, 0.3],
  parts() {
    const bone = [], chitin = [], glow = [];
    chitin.push(box(1.3, 0.1, 0.45, [0, 0.05, 0.62]));       // the sill behind her (+z is behind: she faces -z)
    bone.push(tube([[-0.58, 0.08, 0.62], [-0.62, 1.2, 0.66], [-0.42, 2.1, 0.62], [0, 2.38, 0.55], [0.42, 2.1, 0.62],
      [0.62, 1.2, 0.66], [0.58, 0.08, 0.62]], 0.055, 0.055, { knot: 0.22, radial: 8 }));
    for (let k = 0; k < HARP_N; k++) chitin.push(sph(0.035, [PEG_X(k), 2.18, 0.58], [1, 1.4, 1], 6, 5));
    glow.push(tube([[-0.4, 2.27, 0.56], [0, 2.33, 0.55], [0.4, 2.27, 0.56]], 0.008, 0.008, { radial: 4 }));   // a lumen seam
    return { base: { bone, chitin, glow } };
  },
  build(D, dev, v) {
    v.strings = D._inst(D.S.g.unitCyl, D.S.m.sinew, dev.u, HARP_N, v.att);                 // one draw
    v.beads = D._inst(D.S.g.sphere, D.S.m.glow, { uColor: dev.u.uGlowC, uI: 0 }, HARP_N, v.att, true);   // one draw
    v.beadDv = v.beads.userData.dv;
    v.beadT = Float32Array.from({ length: HARP_N }, (_, i) => i / HARP_N);
    if (dev.sm.draw === undefined) dev.sm.draw = 0;                                        // (pitfall 8)
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0], on = st.on !== false && st.on !== 0;
    sm.draw += ((on && e ? c01(st.draw, 0.5) : 0) - sm.draw) * (1 - Math.exp(-f.dt * 1.2));
    const m = f.full && D._model(e);
    v.strings.visible = v.beads.visible = !!m;
    if (!m) return;
    D._raise(m, 0.15 + 0.25 * sm.draw * dev.pwK);
    const M = D._m, q = D._q.identity(), sc = D._v[5], B = m.B;
    for (let k = 0; k < HARP_N; k++) {
      const a = D._toWorld(dev, D._v[0].set(PEG_X(k), 2.14, 0.58));
      // her upper back: skin px in the chest joint (the model faces -z, so her back is +z)
      const b = m.j.chest.localToWorld(D._v[1].set((k - (HARP_N - 1) / 2) * B.chestW / (HARP_N + 1), B.chestH * 0.7, B.chestD / 2 + 0.3));
      D._spanM(M, a, b, 0.006); v.strings.setMatrixAt(k, M);
      v.beadT[k] = (v.beadT[k] + f.dt * (0.15 + 0.5 * sm.draw)) % 1;
      const p = D._v[2].copy(b).lerp(a, v.beadT[k]);                       // climbing from her back to the frame
      v.beads.setMatrixAt(k, M.compose(p, q, sc.setScalar(0.014)));
      v.beads.setColorAt(k, D._col.setScalar(Math.sin(v.beadT[k] * Math.PI) * sm.draw));   // in and out: smooth (< 0.05/frame)
    }
    v.strings.instanceMatrix.needsUpdate = v.beads.instanceMatrix.needsUpdate = true;
    if (v.beads.instanceColor) v.beads.instanceColor.needsUpdate = true;
    v.beadDv.uI = toward(v.beadDv.uI, 1.4 * dev.glowK, 0.2);              // light rule
  },
};

// optional, INSIDE the `const SOUNDING = {...}` literal at the end of the file (devices.js:2380-2450) - a statement
// `SOUNDING.harp = ...` placed up here would throw (the const is not initialised yet when the kinds are defined):
//   harp(D, d, au, k, f) {             // a soft pluck now and then while it draws (one-shot nodes: nothing to stop)
//     if (!(d.sm.draw > 0.05)) return;
//     d._pluck = (d._pluck === undefined ? 1 : d._pluck) - f.dt;
//     if (d._pluck > 0) return;
//     d._pluck = 1.6 + Math.random() * 2.4;
//     au._tone(196 * [1, 1.19, 1.5, 1.78][Math.floor(Math.random() * 4)], 1.2, 0.03 * k * d.sm.draw, 'triangle', 0.98);
//   },
```
Expected cost: base 3 draws (bone, chitin, glow) + 2 att = 5 draws. `frame` allocates nothing. The base 'glow' part is
driven automatically (no `ownGlow`).

### 17.3 poses.js

```js
case 'harp': {
  // upright, her back to the harp-frame, the strings in her upper back: arms hanging a little out, the shoulders drawn back
  // toward the frame, the head bowed; a struggle rolls the shoulders against the strings, sagging bends the knees
  stand(p); arms(p, 0.12, 0.08); p.hipLZ = -0.04; p.hipRZ = 0.04;
  const w = Math.sin(t * 2.3 + ph);
  p.chestX += 0.06 + sg * 0.05 * Math.max(0, w);
  p.shLX -= 0.05 + sg * 0.1 * w; p.shRX -= 0.05 - sg * 0.1 * w;
  p.knL -= sa * 0.25; p.knR -= sa * 0.25;
  p.headX = (p.headX || 0) + 0.15 + sa * 0.3;
  o.follow = true;
  break;
}
// HOLD_KINDS: add 'harp'
```

### 17.4 devpanel.js

```js
DESC.harp = 'Sinew strings in her upper back draw lumen from her nerves into the harp; the longer it plays the emptier she feels.';
// in _state():
case 'harp': line('Draw', on && (n('draw') || 0) > 0 ? 'drawing (' + pct(c01(n('draw'))) + ')' : 'still'); break;
OWN.harp = ['lumen', 'Lumen drawn', '#5dff8a', 'depleted', (v) => v > 0.7];      // server vitals key 'lumen'
```

### 17.5 textures.js

```js
HDEV_SIGIL.harp = (sh) => {     // two posts, the neck over them, six strings
  sh.rect(8, 9, 9, 26, 1); sh.rect(23, 9, 24, 26, 1);
  for (let i = 0; i <= 16; i++) { const a = Math.PI + (i / 16) * Math.PI; sh.disc(16 + Math.cos(a) * 7.8, 10 + Math.sin(a) * 4, 0.75, 1); }
  for (let k = 0; k < 6; k++) sh.rect(11 + k * 2, 11, 11 + k * 2, 24, 1);
};
```
(Carpet shape: `hdevPlate` draws it; nothing else needed.)

### 17.6 Verified

The example above was run against the real modules in a scratch copy (not the repo): `KIND.harp` builds occupied and empty,
5 draws (3 grp + 2 att), 3580 triangles, 898 static vertices, no `_fail`; with the hive's power and `st.draw`/`st.on`
toggling every 1.5 s the largest per-frame change of any watched glow was 0.20 (rule: <= 0.25) and no material or geometry
was made while animating. The pose: finite, upright (`lie 0`), legs together (`hipLZ -0.04`), at rest `shLX -0.02`,
`chestX 0.075`, head pitch 0.43; struggling the shoulders swing (range 0.20); sagging the knees bend (`knL -0.28`) and the
head bows to the clamp (0.6).

### 17.7 Tests and tools

- `test_hollow_devices.py`: `ST.harp = { draw: 0.7, on: 1 }`; it is placed like the frame (standing occupant at y+0.06);
  the kinds/meshes/alloc/flash/dispose checks then cover it.
- `test_hollow_people.py`: `H.harp = pose('harp', { m: 'endure' })` and `pose('harp', { m: 'struggle', sg: 1 })`, with checks
  (upright `lie < 0.05`, `|hipLX| < 0.1`, `shLX < 0` at rest, the struggle's shoulder range > 0.1, finite).
- `hollow_devices_gallery.mjs`: `ST.harp`, an occupant spot like the frame's; run `--kinds harp`.
- docs/hollow.md rows for `harp` in every table listed in 16.9.

---------------------------------------------------------------------------------------------------------------------------

## 18. Pitfalls (consolidated)

1. Tiles not in chunk payloads/`blocks` edits (`chunk.py:31-53`) - defaults until a push (1.3).
2. Panel refresh rebuilds controls and disarms "free" (`devpanel.js:94-112, 233, 250-289`; server re-sends on every push
   `devices.py:409-411`); a dragged field can be left showing its default with `dragKey` stuck (0.3 #2).
3. Frame panel meter inverted (`devpanel.js:47` vs `devices.py:1084`, `dev_frame.py:438`).
4. Light rule (<= 0.25/frame, tested; use `toward(.., .., 0.2)`; pulses <= 2 Hz +-22 %; `flickerAt` for faltering).
5. No allocations in `frame()`; per-device geometry only via `_points` (or extend `_freeVis`, which disposes only
   InstancedMesh and Points' geometry - `devices.js:2118`).
6. Test layout in a line (FREE_R sweep) - re-grid for 44+ kinds (`test_hollow_devices.py:193-202`).
7. `f.occ` dense and sorted by `hold.s`, not by slot; only people within 72 m of the player; `dev.occ` truncated to 8
   (`devices.js:1761`) and absent until a push. For per-slot attachments use `e.last.hold.s`.
8. `dev.sm` fixed keys -> NaN for new ones unless initialised.
9. Shared materials: write per-device values only into dv objects; dv values are taken by reference.
10. `parts()` material keys must be lit materials or `'glow'`; extra parts must be instanced by `build()`; uvs in metres.
11. `at` drives distance/LOD/light/sound for the WHOLE device; radii are global (64/72/48/80) - huge devices need an `at` at
    their visual centre or per-kind radii; hanging/pit devices need `low` for the cutaway.
12. Far devices animate every third frame with dt up to 0.3 s - integrate with dt, not per frame.
13. No build budget for devices; the first device of a kind merges its static geometry (hitch with many new kinds).
14. Draw calls linear in devices and people; `uniformsNeedUpdate` per draw; InstancedMesh/Points never frustum-culled.
15. Device meshes are not pickable; anchors are tiny (carpet/chain); a person on the anchor takes the click.
16. Player cannot move with a panel open (`uiMode`); the panel auto-close (9 m) needs `DeviceVisuals` alive (its `update`
    calls `tick`).
17. The panel renders any action/field (no allow-list): the harm rule lives on the server only.
18. Client tables duplicate server data (`DESC` vs `describe`, `MODE_WORDS` vs `words`, `OWN` vs vitals keys).
19. Actions with a slot number go into that occupant's block (frame halt, dynamo jam use slot 0) - use `slot: None` for
    device-level verbs.
20. Shaders compiled by no automated test - run the gallery tool; GLSL3/WebGL2 only.
21. Unknown pose -> standing default; unknown mode -> neutral; lying kinds in three places; turned figures must reset on null.
22. tether.js re-derives device geometry from `hold.at/f` with literal offsets that must match devices.js constants.
23. DeviceVisuals has no `onFx`; fx.js ignores unknown `hollow_*` kinds silently.
24. Aliens' `anim:'work'` is not drawn (person.js has no case).
25. Block ids: append new kinds at the end of `HOLLOW_DEVICE_DEFS`; `test_hollow_devices.py` fails if any `hdev_` block has
    no client kind (`missing`).
26. World height 128 (`devices.js:25`, `world.js`): every level of a multi-deck factory must fit in y 1..127.
27. Sound: only the 3 nearest sounding devices within 18 m; persistent nodes must live in `d.snd = {gain, nodes}`.
28. `_raise` only raises a person's light (max 1.1) - devices cannot darken her.
29. Canvas textures (`S.tex.*`) are null in Node; never assume a texture exists in `build()` logic.
30. `hdev_state` for an unloaded chunk is accepted (device tracked) and validated later; a state for a cell whose block is
    another kind is ignored (`devices.js:1848-1849`).

---------------------------------------------------------------------------------------------------------------------------

## 19. Line index (quick reference)

- `devices.js`: constants 25-41; shaders 68-372 (`GL_COMMON` 68, `VERT` 95, `LIT_FRAG` 131, `GLOW_FRAG` 189, `GLASS_FRAG` 200,
  `MEMB_FRAG` 221, `GLAND_FRAG` 243, `RESIN_FRAG` 260, `CRYST_FRAG` 292, `TREAD_FRAG` 310, `TEX_FRAG` 332, `PTS_*` 345-372);
  `APPLY` 376; geometry kit 385-493; canvas 495-575; kinds 582-1575 (berth 585, frame 669, cocoon 776, loom 865, memory 955,
  cradle 1046, organ 1092, dynamo 1158, maw 1260, echo 1336, vine 1387, skinvat 1472, rest 1526, nexus 1546);
  `DEVICE_KINDS` 1577; class 1580; `_ids` 1611; `_makeShared` 1625; `_kg` 1716; `_track` 1729; `_place` 1743; `_fromTile`
  1755; `_tileOf` 1772; `onChunk` 1776; `_onBlock` 1818; `onState` 1838; `preview` 1862; `devAt` 1871; `powerNear` 1873;
  `update` 1891; `_shared` 1914; `_indexOcc` 1927; `_validate` 1944; `_updateDev` 1984; `_buildVis` 2026; `_static` 2045;
  `_mesh` 2056; `_inst` 2065; `_points` 2078; `_freeVis` 2111; helpers 2122-2199; belts 2202-2279; gullets 2281-2307;
  sounds 2312-2347; `dispose` 2357; `SOUNDING` 2380.
- `devpanel.js`: `DESC` 18, `MODE_WORDS` 35, `OWN` 46, `IMG_WORDS` 51, constructor 61, `refresh` 94, `onState` 115, `_state` 145,
  `_occupants` 182, `_doing` 220, `_actions` 230, `_fields` 250, `_act` 304, `_edit` 332, `_flush` 346, `tick` 356, `dispose` 377,
  CSS 391.
- `poses.js`: `HOLD_KINDS` 23, `LYING` 25, `MODES` 32, `HEAD` 69, helpers 72-85, `holdPose` 91, `holdGroup` 267, `holdSpeed` 291.
- `person.js`: hollow imports 31-32, `_measure` 440, `build` 504, joints 529-546, `setLight` 693, `collarPoint` 748,
  `crownPoint` 756, `gripPoint` 763, gear 775-869, `holdPlace` 872, `_gear` 875, `update` 956 (hold 963, holdPose 1156,
  follow 1182, joints 1196-1209, look 1218-1234, face 1241-1270).
- `entities.js`: `_step` 656 (hold 663-664, wheel 726), `_holdPlace` 733, pick 846-862, `holdOf` 867.
- `game.js`: hub made 69, hooks 257-271, `_fx` routing 369, frame order 613-616, `openWin` 432, `_nearestLooked` 565-586.
- `index.js`: whole file (91 lines).
- `tether.js`: `RANGE` 23, `update` 141, `_item` 184, `_lead` 205, `_feed` 297, `_body` 358, `_crown` 385, `onFx` 439, `_needles`
  449, `_dev` 480.
- `fx.js`: kit 19-231, `HEAR` 278, `GEMS` 281, `onFx` 387, `_onFx` 392, `_sound` 480, `_add` 504, `update` 579, `_step` 597,
  `_sparks` 735, `_flakes` 779, `_dust` 799.
- `displaymenu.js`: 13-19 constants, `refresh` 49, `onState` 68, `_build` 98, `_slider` 179, `_check` 201, `_colour` 208,
  `_values` 230, `_header` 258, `_edit` 296, `_flush` 311, `_faceMe` 323, `_reset` 333, presets 345-374, `_release` 377,
  `tick` 399, `dispose` 419.
- Server touchpoints: `chunk.py:31-53` (client_tile), `devices.py` (PANEL_R/USE_R/PUSH_MIN 42-44, `Kind` 99-206, `tile`
  380, `touch` 385, `push` 394, `_on_chunk` 413, `snap` 991, `panel_spec` 1067, `on_message` 1127), `hooks.py:187-226`,
  `captive_mind.py:142-198`, `blocks.py:823-848`, `dev_basic.py` (kinds' bones, `pose`).
