# WP-D5.5 doc delta (plan 4.6; shared documents are not edited by this package)

## 1. `docs/factory-design/design/client_arch.md`, three places
**a. The kind table, row 11 `ignition`.** Old text: the end of the row, "| `[2.4 sin f, 0.36, -2.4 cos f, PI - f]`, f = PI/4 + k PI/2 | ignition | 13 / 5 / 24k |"
New text:
```
| about the spire: `[2.83 sin f, 0.64, -2.83 cos f, PI - f]`, f = PI/4 + k PI/2 (`g.var` outer: 4 m, f = k PI/2); the frame is the anchor's, the spire's foot at [2, 0, -2] unless `g.ax` places it | ignition | 11 / 4 / 30k |
```
**b. 6.11 `ignition`**, added at the end of the entry. New text:
```
As built: pedestals 0.64 high (the anchor's stool block is 0.625), globes of radius 0.23. A large transport hive's second ring stands round the same spire and draws no column, spire or bolt. The start at the crack moves arms and head only. One spire sends one bolt, asked of both rings (`also` names the outer anchor). Without power or switched off the belt stands and every light sinks to a quarter.
```
**c. The service table, row `ignition`.** Old text: "| ignition | `belt` (Wright) -> crank @ the lower drum [0.6, 0.5, -0.75], ... |" (the whole row)
New text:
```
| ignition | every job at the Wright's post, a crank on a root of the column, in the model's frame [6.5, 1.08, -1.38] (inner ring), [4.42, 1.08, 1.3] (outer, by `layoutOf`): `unjam`, `restart` crank, `spark` lever, `launch`, `service` tap, else tend |
```

## 2. `docs/factory-design/design/economy_minds.md`, the row for `ignition`
Old text: `charge +0.125 a woman x (0.6 + 0.4 calm_i)`
New text:
```
charge +0.125 a woman x (0.6 + 0.4 calm_i) x (1 - 0.5 unrest), calm_i = 1 - her fear
```

## 3. `docs/hollow.md`, the list of devices (the closer picks the anchor)
Old text: (none - a new entry)
New text:
```
**Spark Gallery** (`ignition`, deck 1): four women on pedestals round a spire gather the hive's `charge`; a launch spends 0.6, a dark deck lit again 1.0. See `docs/hollow-kinds/ignition.md`.
```
No published `st` key was added, renamed or dropped. One event more than the stub: `grounded`.
