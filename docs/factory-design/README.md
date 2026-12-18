# The Hollow's factory: the committed design set

These are the design documents for expanding the Hollow's hive into a vast multi-deck underground factory with 33 new
device kinds. They are kept here so the work is safe and every implementer reads the same text; when the factory is
built, what a player or a developer needs is folded into `docs/hollow.md` and `docs/hollow-kinds/`, and this folder can
go.

**Precedence** (highest first): `design/decisions.md` (the request, the content boundaries, the decisions, the
amendments and the coordinator's decisions) > `design/audit.md` (its required changes) > `design/integration.md` (the
reconciled contract) > the four designs > `design/selection.md` / `.json` > `architecture_brief.md` and the maps.
`design/errata.md` lists, section by section, where the audit and the decisions override the four designs and
`integration.md`, which are kept as they were reconciled; read it before building from a design section. The selection
was amended in place (its changes are listed in the errata's section 1). `design/plan.md` cuts the work into packages
and says which package makes each change and which test proves it.

| file | what it is |
|---|---|
| `design/decisions.md` | binding: the request, the content boundaries, the answers to the open questions, the amendments, the coordinator's decisions on the plan and the audit |
| `design/audit.md` | the adversarial audit of the designs against the boundaries and the request: findings (BLOCKER / MUST / SHOULD / NIT) and what each requires |
| `design/errata.md` | the text overrides the audit and the decisions make in the four designs and `integration.md`, and the selection's amendments |
| `design/integration.md` | the four designs reconciled into one contract: the conflicts and their resolutions, the canonical per-kind table (47 kinds), the interfaces, the edit list (its Appendix A) |
| `design/plan.md` | the implementation plan: the work packages, the device waves, verification, ownership, the running rules (paths in it name the factory's scratch workspace, not this folder) |
| `design/selection.md` / `.json` | the binding selection: 33 kinds, their decks and halls, the economy, the doctrines (amended: the Lavage entirely dry, the Heart's couch, the Throatway's opaque car, every hive builds all 33 kinds, and the rest of the errata's section 1) |
| `design/layout.md` | the three-deck factory and generator v2: halls, the Vital Column, stair towers, placement tables, siting, stamping, routing, with ASCII plans of every deck |
| `design/economy_minds.md` | the resource economy, the per-kind contract, the Cantor and castes v2, the captives' minds v2 |
| `design/controls.md` / `.json` | panel v2 and every kind's controls (inspect, care, sabotage, release, loot, cosmetic only) |
| `design/client_arch.md` | the rendering architecture: the part library, models, poses, stand-ins, budgets, tooling |
| `design/select_factory.md`, `design/select_spectacle.md` | the two independent selections the binding one merged (factory coherence; spectacle) - superseded inputs, kept as the record: where they differ from `selection.md` and the errata (the Lavage among them), they are not to be built from |
| `architecture_brief.md` | the system as it stood, the contract every new device kind must meet, constraints, risks, the bugs fixed first |
| `maps/map_*.md` | six detailed maps of the code (layout and stamping, the device framework, the client, the minds, tests, economy and budgets), with file:line references at commit 6405742 |
| `ideas/` | the 80 device concepts from five design lenses (fluids, mind, energy, husbandry, study) and a digest; the concepts the selection did not keep are cut to a line that says why (the three in reserve stay whole), and the kept ones follow the boundaries (audit A7) |
| `prototypes/` | the scripts and notes the designers proved their numbers with (a record, not code to run from here) |

**Words.** `tests/test_hollow_words.py` scans every file in this folder, line by line, with the content rules' word
lists, the phrases audit A6 names, the two words audit A3 and A5 ban, and the Lavage's dryness list. Statements of the rules, and the lines
of the designs that still carry a word the errata overrides, are allowed one line at a time in
`tests/data/words_allow.txt`; any other hit fails the suite.

The build happens on the `factory` trunk, package by package (`design/plan.md`), merged into the mainline wave by wave.
