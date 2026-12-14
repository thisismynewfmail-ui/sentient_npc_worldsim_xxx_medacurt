# The Hollow's factory: working design documents (in progress)

These are the working documents for expanding the Hollow's hive into a vast multi-deck underground factory with 33 new
device kinds. They are kept here so the work is safe; when the factory is built, what a player or a developer needs is
folded into `docs/hollow.md` and this folder can go.

| file | what it is |
|---|---|
| `architecture_brief.md` | the system as it stands, the contract every new device kind must meet, constraints, risks, the bugs fixed first |
| `maps/map_*.md` | six detailed maps of the code (layout and stamping, the device framework, the client, the minds, tests, economy and budgets), with file:line references at commit 6405742 |
| `design/decisions.md` | the binding decisions: the request, the content boundaries, the answers to the open questions, the amendments |
| `ideas/` | 80 device concepts from five design lenses (fluids, mind, energy, husbandry, study) and a digest |
| `design/select_factory.md`, `design/select_spectacle.md` | two independent selections (factory coherence; spectacle) |
| `design/selection.md` / `.json` | the binding selection: 33 kinds, their decks and halls, the economy, the doctrines |
| `design/controls.md` / `.json` | panel v2 and every kind's controls (inspect, care, sabotage, release, loot, cosmetic only) |
| `design/client_arch.md` | the rendering architecture: the part library, models, poses, stand-ins, budgets, tooling |
| `design/economy_minds.md` | the resource economy, the per-kind contract, the Cantor and castes v2, the captives' minds v2 |
| `design/layout.md` | the three-deck factory and generator v2: halls, the Vital Column, stair towers, placement tables, siting, stamping, routing, with ASCII plans of every deck |

Still to come: the reconciliation of the four designs and the implementation plan, then the build itself (on the
`hollow-factory` work branch, merged here wave by wave).
