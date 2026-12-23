# WP-07 Client split - doc delta (plan 4.6; for the I-A closer)

Package branch `fp/wp07` (commit `71a6d5c`, from `factory` at `2ace123`). Three shared docs name the browser's Hollow
files; each gets the three new modules. Text in the docs' own style. No other doc changes: no test was added or renamed,
no message, field or player-facing string changed.

---------------------------------------------------------------------------------------------------------------------

## 1. `docs/hollow.md`, section `## Files`, the paragraph "Browser, `web/js/hollow/`: ..."

Old text:

```
Browser, `web/js/hollow/`: `index.js` (the hub `Hollow`, created by game.js), `alien.js` (true form, mask tells;
used by person.js and skin.js), `poses.js` (device poses; used by person.js), `devices.js` (device visuals from `hdev`
tiles), `devpanel.js` (the device panel), `ufo.js` (the ship model and beam), `tether.js` (tow tethers, feed tubes,
crown cables, memory needles on the generalised chain), `fx.js` (effects and sounds).
```

New text:

```
Browser, `web/js/hollow/`: `index.js` (the hub `Hollow`, created by game.js), `alien.js` (true form, mask tells;
used by person.js and skin.js), `poses.js` (device poses; used by person.js), `devices.js` (device visuals from `hdev`
tiles: the kinds, the manager, the sounds), built from `biomech.js` (the geometry kit: parts in metres, merged per
material; the value and colour helpers), `bmat.js` (the device shaders, the shared materials and uniforms, the canvas
pictures) and `anchors.js` (import-free constants: the hive's glow, gem and geode colours, the memory panes, each kind's
anchors and profiles), `devpanel.js` (the device panel), `ufo.js` (the ship model and beam), `tether.js` (tow tethers,
feed tubes, crown cables, memory needles on the generalised chain), `fx.js` (effects and sounds).
```

(If WP-09 has already merged its Memory Loom rework, the closer keeps whatever wording WP-09's delta gives the tether.js
entry; this delta changes only the `devices.js` entry and adds the three modules after it.)

---------------------------------------------------------------------------------------------------------------------

## 2. `docs/client.md`, section `## The Hollow's people and machines (\`web/js/hollow/\`)`, the bullet "**Devices**"

Old text:

```
* **Devices** (`hollow/devices.js` `DeviceVisuals`, `hollow/devpanel.js`): every device kind from its anchor's `hdev`
  tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile), the belts' treads and the gullets, shared
  shader materials, LOD like the display stand, the F6 cutaway, power dimming and faltering, quiet sounds near; the
  panel docked on the right (`#hdev-panel`) from the server's spec, `free` asking for a second click.
```

New text:

```
* **Devices** (`hollow/devices.js` `DeviceVisuals`, `hollow/devpanel.js`): every device kind from its anchor's `hdev`
  tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile), the belts' treads and the gullets, shared
  shader materials, LOD like the display stand, the F6 cutaway, power dimming and faltering, quiet sounds near; the
  panel docked on the right (`#hdev-panel`) from the server's spec, `free` asking for a second click. The kinds are
  built from three modules beside it: `hollow/biomech.js` (the geometry kit - `xf`, `box`, `cyl`, `sph`, `torus`,
  `lathe`, `tube`, `merge`, ... in metres, uv in metres - and `num`, `c01`, `toward`, `setHex`, `rawCol`, `hexCol`,
  `seeded`, `hashKey`), `hollow/bmat.js` (every device shader; `makeUniforms`, `makeMaterials`, `shaderMaterial`;
  `APPLY`, which writes a mesh's per-device values before it is drawn; `deviceTextures`, the memory panes and the
  dais's glyphs) and `hollow/anchors.js` (import-free constants: `TAU`, `HIVE_GLOW`, `DIRS`, `GEM`, `GEODE`, `PANES` and
  each kind's anchors and profiles - `GLAND_C`, `HALO_C`, `LOOM_BASES`, `PIPES`, `WHEEL_*`, `COCOON`, `CHRYS`, `BELL`,
  `ARCH`, `VINE` - which tether.js, the panel and the Node tests may import raw).
```

---------------------------------------------------------------------------------------------------------------------

## 3. `docs/testing.md`, section `## The suite`, the row of `python tests/test_hollow_devices.py`

Old text (the start of the third column):

```
(Node) the device visuals (web/js/hollow/devices.js) and the device panel (devpanel.js) on the browser's own code:
```

New text:

```
(Node) the device visuals (web/js/hollow/devices.js with biomech.js, bmat.js and anchors.js) and the device panel (devpanel.js) on the browser's own code:
```

(One line of the table; the rest of the row is unchanged.)
