# WP-D4.2 spinneret: checklist and findings (first builder, main machine; last edit Dec 23 09:4x UTC)

- [x] coordinator notes, EARLY_START, decisions, plan 0/2.0/4/5/9/App B,C and the D4.2 section
- [x] selection, CONTROLS 4.2.2 (md + json), CLIENT 6.14/5.3/6.0/6.0b/2.4/3.1, integration row 14 + 3.1 + 1.4/1.5, ECONOMY rows
- [x] code read: kindspec, devices (Kind), panel (Controls), panel_math, economy, logistics, captive_mind, social, klines format, dev_frame, dev_cradle, hive2 placement,
      kinds_common, biomech, bmat, poses, devices.js helpers, the devkit demos, wp31r/interface.md
- [ ] still to read: dev_basic (from_spec), panel_text (WHY/DONE/LOG/LABELS), cantor/alloc draw gates, background med rows, kinds_works.js, chores.js service tables, fx.js, both galleries, the suites
- [ ] design.md  - [ ] needs.md  - [ ] drafts in draft/  - nothing committed on fp/d4-spinneret (tip f43b66c = factory-next)

## State of the package
`F/plan/cloud/machines.json` gives d4-spinneret to helper machine 6 and `resume_note.md` says the package moved; the first builder on the main machine was still running when that was written. Only this folder was written to.

## Findings (all read in the code of f43b66c; check what you rely on)
**Placement (hive2/deck2.py).** Medium/large: `spots = ((80,13),(80,16),(80,19),(80,22),(85,14),(85,17))[:cap]`, x 80 faces EAST, x 85 WEST, stand = the cell in front, `fp = [x, F2+1, z-1, x, F2+3, z+1]`: 3 wide x 1 deep.
Small: (64|67, F2, z 8) facing SOUTH in the Sanguine Hall - the cell BEHIND it is the wall. Growth alcoves are 3 x 3 x 4.
- `cap("spinneret")` = 2 small / 4 medium / 4 large, so the first four spots are all the x 80 row: **the facing row (x 85) never gets a device** in any generated hive. The concept ("the facing rows") needs the spots
  interleaved: (80,13),(85,14),(80,16),(85,17),(80,19),(80,22). In needs.md.
- Consequence for the model: stay within local x +-1.45 (devices stand 3 m apart), z <= +0.5 (wall), height <= 3.9; the stand cell (z -0.5..-1.5, |x| < 0.5, up to 2 m) stays free for a unit or the player.
  CLIENT 6.14's trough (z -0.6), uprights and rotors (z -0.9) stand in it: design.md moves them.
**Social range.** `_groups` (out of the world) pairs same-kind same-hall devices with dist <= range + 1.0 and applies the "facing" rate x2; in the world `_neighbours` uses the distance <= range and no channel rate. Same side: 3 m
  (in range 4); facing: 5.10 / 5.39 m (out of 4 both ways). With the spots interleaved the range should be 5.5.
**Row.** A live row needs every STRICT field; `verbs["free"] == "release"`; chore `fn` = a method name on the Kind called `fn(self, H, hive, dev, by=None)`; per-place process values live at `dev["proc"]["s"][str(slot)]`.
**Care verbs.** `_act_kept` undoes any `st` value a care verb raises unless `harsh` says it goes "down": `spars` raises `st.rest`, so `harsh["rest"] = "down"`.
**panel_math.** `spinneret` reads clamp/power/end_t/now by name but `plt` and `braked` need `toll={"plt": "med.plt", "braked": ...}`; load = 0 if braked else clamp x power_f; SPIN_PLT 0.08, stop 0.35; pass `held_for`.
**Loot.** `clot_silk` = ("tray|stock", "clotsilk", 1.0): it takes the hive's bank when the tray is empty, so the `bobbin` verb's `when` must require rk >= 1.
**Clue lock.** `seal`: test vector `h1:spinneret:1`/`seal`/0 with seed 7741 -> [1, 2, 0].
**Sum (by head).** 200 ml circuit + (120 - 80) ml/gh x 4.4 gh = 0.094 of 4000 ml: the platelet stop (0.35 after 4.4 gh) comes just before the blood-loss stop 0.10.
**Checks.** U8 (bg + work in one 1200 s step = 1200 one-second steps within 0.01) wants closed forms; whole bobbins are events: read in wp31r/interface.md how a row marks event-made rates.
**Pose.** +x is her right. A pose imports only ./poses.js; helpers called with computed numbers box them: write the arithmetic out. The devkit's `demo/look/pose_demo.js` has a closed-form `reach()` that puts a hand on a point.
