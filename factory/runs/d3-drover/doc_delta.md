# d3-drover: what the shared documents should say

docs/hollow.md, "`hold.k` kinds and poses", a row after `sling`:

| `drover` | walking on a circle, the right wrist forward in a cuff on a cord; at the bar (`sup`) both forearms on it; `sit`, or a bit of `sat`: seated on the inner kerb, facing the light | c' + (4.0 m, or 3.2 m seated) at the angle `st.a` + slot x 60 deg (`st.rest[slot]` while she sits), y = ay + 0.03; c' = the middle of the track's cells (half a metre off the anchor's) |

docs/hollow.md, "The device kinds (dev_*.py)", a row:

| drover | six walked round under the light shaft at the pace of the slowest (`Drover.speed`: lever 0.9 m/s, never over 1.1; torque and power): `med.tone` +0.08/h (+0.10 to 0.7 at the bar), energy -0.03/h; near her own pace a stumble gathers: the clutch slips at 15 kg, the boom stands 3 s, out cold or on a broken leg she sits at once, hurt legs slow the round; after the second the bar comes down (`stumble`); three sitting stop it (`stall`); daylight +0.02 hope/h (`daylight` once a stay); ends at tone 0.9 or 4 h, a slower round lowers `end_t`, never raises it |

Designs (docs/factory-design/design/), where the code differs:
* integration 2.2, `drover`: two more `st` keys: `louvre` (0/1, step 0: the shaft's shutters, which the player opens and could not see) and `rest` (six angles or null, step 0): where a sitting woman stays while the boom goes on. Without it the browser would slide her along.
* client_arch 6.7 and the budget table: r 4.0 / hub at y 7 (LAYOUT 4.7), 13 draws near, 4 far, 30,000 triangles near (the hero limit is 14 / 4 / 30k), 1,792 far.
* economy_minds R6: modes `walk, sit, whisper, look, slump` (`talk` and `sag` are the framework's own mode names).
* controls 4.1.7: the slot map shows tone and energy a place; the looks are `arms` and `haze`; the console's ring of bone shows both locks' clues (the pad's for the arm passing the desk). `miscount` needs somebody on the round and adds 200 laps to each count.
* The row's `verbs` and `effects` name the generated ones too (`dial`, `override`, `ov_open`, `ov_push`, `retune`, `cell`).
* controls 4.1.7: "salve" is "Ease her feet": a hand under the elbow, dry, over the shoes, nothing drawn; it halves how fast a stumble gathers for two walking hours.
* docs/hollow.md's st table (written by tools/hollow_docs.py): `louvre` 0 and `rest` 0 for the drover.
