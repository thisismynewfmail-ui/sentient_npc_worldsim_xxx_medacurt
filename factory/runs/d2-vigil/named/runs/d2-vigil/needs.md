# For everyone

1. **The vital floor does not see heat.** `devices.lethal_step` says the core temperature cannot kill because the halls clamp it before and after a step. One body step may be 476 clock seconds long (seen in the panel gate's random walks): at exertion 0.08-0.1 and outfit warmth 1.37 it went 37.2 -> 41.2 in that one step, and past 43 `Body.tick` returned "death" ("a body died in a vigil despite the vital floor (hyperthermia)"). Fix: split the body step to 50 clock s at most in `Devices._body`, or clamp the temperature inside. Until then exertion 0.03 for whoever stands still.
2. **The per-kind runner without `chores.py`**: a kind with its own `service` never closes the chore (U-C), because `tests/kinds/__init__.py do_chore` calls the kind's hook INSTEAD of `_generic_chore`; `chores._effect` calls both. With wp23's `chores.py` laid in, vigil has 162 ok, 0 failed. Fix: call both in the fallback too.
3. **A budget holds in the busiest state** (LESSONS 65): the gallery measures only `demo.st`. Mine was 8294 of 7750 with the shade down. `--sheets device` alone always fails near/far for a `batch` kind (it is not in its batch): use `--sheets all`.
4. **Suites that count kinds**: `test_hollow_factory_client` compares with HOLD_KINDS of poses.js, not poses_all.js (red for each live kind with a registered pose); `test_hollow_chores` line 71 wants 0 named points though a kind may have a service table; `test_hollow_minds2` M4 wants no live kind; `test_hollow_plan_msg` uses the vigil as "a kind with no device"; `test_hollow_captive_mind --no-world` cannot reach avert, guide, flare (they need a stranger in her light: `REACH` in tests/kinds/vigil.py shows how).
5. **`test_hollow_safety`**: line 215 is `st.clue` going from 0 to a pattern when the panel engine first opens the device, nothing of the kind's own; line 230 counts 0 refusals for dynamo/unjam, I think because `devices.REFUSED` is full (cap 500) once a live kind adds verbs - not proven.
6. **Load on her**: `panel_math._l_vigil` is max(eye, drain) and both are 1.0 at the hive's ordinary rate, so a healthy woman reads "1.00 AT THE LIMIT" all shift. Suggest 0.6 x for the ordinary rate. (No local copy made.) A new hold also shows "0.0 BAD" on Her light until the first tick lights it.
7. A chore's `needs` cannot be paid in the `water` LINE (`chores.have` reads it as a stock): the spout's chore has `needs: {}`, the plan says 1 unit.
8. V8 stops inlining `glowStep` in a very long `frame()`: split it (numbers become heap objects). The shared `_lamps` writes `o.want`, 16 B a frame.
9. The tile carries no server time: a timing clue on the machine itself runs on the panel's clock when a panel is open, else on the local one.
10. The effect lists: the panel compiler adds `ov_open` / `ov_push` to a row that has none: declare them. The panel gate cannot fill a tray ("loot cell never offered").
11. The scratchpad is shared by the builders of a machine: one folder each.

# For perception (whoever wires sight in the halls)

`dev_vigil.light_at(H, pos)` gives how bright the hive's Vigils make a place (0..1, falling one level a block); perception reads only block light today, so a dark junction is not yet darker to an eye.

# Added in repair round 2 (Dec 24-25): shared tools the last factory-next left behind (every kind meets them)

12. **`tools/hollow_devices_gallery.mjs` renders nothing**: line 248 `const H = 128`; the world is 192 blocks high now (web/js/shapes.js WORLD_H), so `devAt` is null and every sheet dies with "Cannot read properties of null (reading 'vis')". Fix: `const H = 192` (tried in a copy: the vigil's sheet renders). 
13. **Handbook tools, same cause**: `runs/devkit/demo/client/check.mjs` and `runs/devkit/demo/look/_device.mjs` (`H = 128` -> 192).
14. **Handbook tools copy only `js/` and `js/hollow/`**, but the client now imports `js/kit/`, `js/weapons/`, `js/folk/`: "Cannot find module .../js/kit/paint.js". Fix: `demo/client/run.py start()`: glob `js/**/*.js` recursively; `demo/look/_mods.py copy()`: walk web/js, and let the import pattern take any folder (`(?:[a-z_0-9]+/)*`).
15. `test_hollow_plan_msg` still uses the vigil as "a kind with no device" (see 4).
16. For the clients of `panel_math.timingGlow` / `timingPhase`: called every frame they make boxed numbers (about 60 bytes a frame). `kind_vigil.js` lays the curve out once in a Float32Array (BEAT, clueStep). Same for `x.rotation.y = ...` each frame: write `quaternion._y/_w`.
