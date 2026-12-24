R="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/"
p="docs/hollow-kinds/galvanic.md"; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,a[:60]; s=s.replace(a,b)
r("Eight women sit in them, their sleeved forearms on sealed brine cushions\nand their palms on resin plates.","Eight women sit in them, a knuckled\narm of bone at either side of each, on it a quilted, sealed brine cushion for her sleeved forearm and a resin plate for\nher palm.")
r("| the light on the cord | the current (`cur`); it runs up to the first open cell and stands dull there |","| the light on the cord | the current (`cur`); it runs up to the first open cell and stands dull there; with nobody in circuit or the switch up there is none |")
r("No light is ever drawn at her, in her or on her, and nothing in her pose follows the current.","""No light is ever drawn at her, in her or on her, and nothing in her pose follows the current. What her pose shows is what
she does: refusing, she draws her hands back into her own lap and lifts her head; sharing, she turns to the neighbour whose
weight she takes; spent, she sinks.

Two colours are the player's to set under Looks: the cable's glow (cord, columns, shells, pile, membranes) and the arcs'.
A cable left at its default takes the device's own glow colour.""")
r("times salt, the nerve relays and the hive's rhythm\n","times salt, water, the nerve relays and the hive's\n  rhythm ")
r("  (`panel_math.galvanic_power`). A perfect string gives 0.6.","  (`panel_math.galvanic_power`). A perfect string gives 0.6.\n* **Water**: what the cisterns leave it (they serve it only over their reserve) is a factor of its own. Under 5 % the gutters\n  are dry and the string stands open until they are back over 30 %; dry, it still asks for its water.")
r("it stays dark for another game hour.","it stays dark for another game hour.\n  The others see and hear the light go out; she who did it is not told of it, so her own act never frightens her out of it.")
r("refusals cost 3 % on the whole.","refusals cost 3 % on the whole. A woman let\n  go out of the world is as tired as one let go in it: her hours are kept and settled when she is met.")
r("seeds itself after six game hours, so a hive","seeds itself after six game hours; the chore is not offered while the switch could not catch. So a hive")
open(p,"w").write(s)
open(R+"doc_delta.md","a").write("""
## After the first check
* **economy_minds.md 2.5.1**: water is a factor of the power (the share of its need the cisterns serve), dry under 5 %, wet again over 30 %; a dry string goes on asking for water. The refuser gets neither `drop` nor `run`.
* **The row, chore `restart`**: offered only while the hive has the 0.2 of charge or the pile has seeded itself (`dev.proc.seeded`).
* **client_arch.md 6.23**: `cable` and `arc` colour the string's light and the arcs; a default cable follows the device's glow (`lk_hue`). hx carries `off`, `drn`, `nb` (the side of the neighbour she helps).
* **controls.md 4.3.1**: the third bar of "What it asks, what she is" is called "Bears".
""")
open(R+"needs.md","a").write("""
## After the first check (state of 6197211b, on factory-next edca05be)
Put right by others since, struck out here: 4 (the panel suite replaces gate.py), 5 and 6 (captive_mind and minds2 pass), 7, 8 (factory_client passes), 9, 12 (`layoutOf`; used now), "runner 1".
Still there: 1 (economy suite: the stand-in named galvanic; now only a line, the suite passes), 2, 3 (also in test_hollow_panel_kind: 5 lines), 10, 15 (safety: this branch now has the three failures factory-next has), 16, 17, 18, "runner 2, 3, 4 / 21".
22. **test_hollow_kind.py --world** is described in its help text and refused by its own parser ("unrecognized arguments: --world", log 115510): no real session of this kind was run by it.
23. **The runner's five red lines are its own: `runner.patch` (beside this file) turns all of them green**, tried in a private tree (log 115447: rc 0, 0 failures): whole-machine units through `eco_units` for heat, salt and water; `water` not looked up in the stock that was spent; `Bed.woman` drops age and sex when it calls REACH "woman". With it, tests/kinds/galvanic.py wants one more REACH line: `"woman": lambda bed, her, t: her.set(grade={"stamina": 1.0}),` - not committed, because without the patch it breaks G4.
24. **Looms (20)**: two changes to alloc.py tried in private trees, `days` of test_hollow_ground:
    | tried | harvest: bank / looms | archive: bank / looms | small labor looms |
    |---|---|---|---|
    | as it is | 0.23 / 0 of 37 | 0.56 / 0 | 15 |
    | rosters fill the shortest target first | 0.23 / 0 | 0.56 / 0 | 15 |
    | `alloc_floor.patch` (beside this file): with no rosters running, a labour kind whose places all stand empty is wanted at 1.0 | 0.09 / 13 | 0.83 / 22 | 24 |
    The second is the right place (these hives have no Somnarium, so orders staff labour, not rosters) and turns the archive green, but costs the harvest hive's bank, which is red without this kind too (0.12). A decision for the allocator's or the balance package.
25. **devices.py, a release out of the world** has no hook before her record is closed (`_body_told`): energy she spent since the last settle is lost there. This kind keeps the debt itself (`proc.owed`); by reading, loom and dynamo have the same loss. A hook `on_release(H, hive, dev, slot, n)` would serve all.
26. **The seat's block is drawn as a solid cube 0.625 m each way** (web/js/shapes.js, 'stool'). A long skirt at 1.50 m meets it: check_fit on the bare cube alone gives 351 cm2 (side) and 118 cm2 (back). So no hull over it can be clear of the cloth and no waist can be cut into a stalk. A `carpet` block for the String (blocks.py, textures.js HDEV_BODY) would allow both.
27. **kindspec._event imports sentient.life.mind** (also told by palate and bloom): registry's "clean interpreter" line is red with any live row that has mind events.
""")
open(R+"notes.md","a").write("""
## Repair after the first check (19 findings)
- [x] 1 refusal  - [x] 2 looms: tried, needs.md 24  - [x] 3 energy  - [x] 4 water  - [x] 5 restart chore  - [x] 6 shared suites, needs.md 22-27
- [x] 7 crack at her neighbours  - [x] 8 empty string  - [x] 9 broken  - [x] 10 looks  - [x] 11 switch up  - [x] 12 forearm  - [x] 13 loose ends
- [x] 14 fit (body green; cloth: the world's cube)  - [x] 15 near parts  - [x] 16 open, share  - [x] 17 layoutOf  - [x] 18 shots tool  - [x] 19 bar label
""")
open(R+"sheets/review.md","a").write("""

## After the first check: sheets/repair
| sheet | what it shows | verdict |
|---|---|---|
| close | arm, cushion, plate, seat, tail and pile, tail's root, a refusal, a share, the whole by day | forearms lie on the cushion or within 2 cm of it, no open ends left; the seat's hull is still a block under its bone, because the world draws a cube there |
| states | running; broken straight after; running again; nobody; switch up; fifth woman refuses; power 0 and 0.15; the default look; violet; lk_hue red; cable red with blue arcs | dark where it must be, the refusal's light stops where she sits, every colour does what it says |
| gallery | the framework's own twelve cells | all gates pass: 11 draws, 29,942 triangles, glow step 0.126 |
| panel_held | her tab | "Bears" stands clear of "Quality" |

`_shots.mjs` is now the checker's tool: it sets the tile's power, jam, sabotage and looks, which mine did not. What s2-s8 say of states with the power low was never seen in them.
In the pictures the women look at the camera (the tool's look-at), so the turn of a share shows only in the chest; measured on the model her head turns 47 degrees to the weaker neighbour.
""")
t=open(R+"report.md").read()
for a,b in ((t[t.index("* Client: 11 draws"):t.index("\n",t.index("* Client: 11 draws"))],"* Client: 11 draws, 29,942 triangles near, nothing allocated a frame, glow at most 0.126 a frame."),):
    t=t.replace(a,b)
i=t.index("## Known remainder"); j=t.index("## Slips")
t=t[:i]+"""## After the first check
Nineteen findings, all confirmed; commits eacf3430 (server), 4872233b (client), 6197211b (its lights checked) and the last one (docs, a label).
* A refusal lasts as long as she means it (median 11 s, was 1 s); hours are paid by a woman let go out of the world; water limits
  the power; the restart is offered only when it can catch; the arc's crack reaches every seat of the row.
* Dark with nobody on it, with the switch up, broken, and with an empty pile (the last found by the new check). Cable and arc colours work.
* An arm of bone with a quilted cushion under each forearm; the tail is one ridged spine whose sting stands in the pile's dish; no open ends.
* Refusing, her hands lie in her lap; sharing, she turns to the woman she helps.
* Eleven new checks on the real device in tests/kinds/galvanic.py; five client mutations and five server mutations each turned them red.

## Known remainder
* **Looms unstaffed in medium hives** (needs.md 24): the allocator's rule. Two changes tried, one helps; it is not this package's file. ground: 4 lines red.
* **Her long skirt meets the seat's block** (needs.md 26): check_fit's cloth line stays red, 128 + 105 cm2; the world's bare cube alone gives 351 + 118. Her body: clear.
* Suites red here and green on factory-next, all read as the suite's own assumption (needs.md 3, 16, 17, 22-27): kind (5 lines; 0 with runner.patch),
  panel_kind (5), controls_fuzz (5 + `_fail`), registry (1), chores (1), work_devices (8, the gallery). Not made to pass.
* Bridging a woman who shares raises her neighbour's draw by what she carried (the coordinator's open point; form of LESSON 21 kept).
* No real session through the runner: `--world` is not in its parser.
* 29,942 of 30,000 triangles.

"""+t[j:]
open(R+"report.md","w").write(t)
