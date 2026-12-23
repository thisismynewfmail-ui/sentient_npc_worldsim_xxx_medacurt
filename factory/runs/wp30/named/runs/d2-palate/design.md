# The Palate (WP-D2.3) - design, first builder, main machine (begun 09:47 UTC Dec 23)

State of the work: reading done, NOTHING built or run yet. Every number under "Facts" was read in code or plan; everything under "Design" is a decision still to be proven by the gates.

## 0. In one paragraph
At the foot of the Vital Column the hive digests what it took: the bread out of the captives' own pockets, raided grain, spoiled stores. It cannot tell what people can stomach, so it asks. A woman lies back in a chair grown into
the wall of the gut and is offered a spoonful of every batch in a small bone cup. She may take it, turn her head away, or be ill of it; the hive reads the answer and the gel of the whole factory changes. And because the food was
somebody's, it learns what home tastes like - and starts to use it. She is the only person in the hive who can tell the others what they are eating, and the only one who can lie about it.

## 1. The machine as one organism
**Verb: it swallows along.** The largest moving part is the bulge that travels through the coil; everything else holds, feeds, reads or taps the coil.

- **Spine / root**: a dorsal ridge (`spineColumn`, scale 1 -> .5) grows out of the coil on the core's floor behind the rail, leans over the rail 4-8 degrees off upright and carries the loop over her chair; its last vertebrae are the
  headrest's back plate. If the ridge were taken out, loop, crop and arm would have nothing to hang on.
- **Mass**: one thick conduit of matt `throat` between uneven `cart` rings (06_look 6.6: "cartilage rings, throat", matt). It rises from the coil at x -3, passes behind and over her, goes down at x +3 back over the rail. Three
  segments: 0 rising, 1 level, 2 falling (g.seg). Behind the rail: the coil on the core's floor, thick turns on bone trestles.
- **Windows**: in four of the gaps between rings the wall is clear (fluid mode 2, slurry): that is where the work is seen - brown, green, gold for a taste of home. ONE bright light: the crop. The windows are dim and slow.
- **Crop**: a squat, straight-sided glass drum between bone claws high on her right, NOT a hanging drop: three chitin ring-valves on its neck, one glyph band each (the clue of the lock: the order they pulse in).
- **Cup arm**: three long-bone segments from the ridge ABOVE AND BESIDE her head, never across her body in either standard view; the cup is a shallow bone spoon-bowl. Rests folded against the coil.
- **Hopper** (only the fold with g.chute): a square, plated chitin hopper with straight edges and a sliding shutter, no lips, no throat: food falls in from the hall's side.
- **Salt**: white crust (`coral`, GROW) along the underside of the rings and at the trestles' feet; it is what the Wrights scrape.
- **Seat**: `couch` rc .35 grown out of the conduit's wall; pad in `chitin`/`sinew`, never `flesh`; palm troughs with loose cuffs at x >= .33, y .70; a ribbed foot rail .25 m under the seat's surface at z -.35 (06_look 2.5).
- **Three asymmetries**: one ring split and bound with `tendonWrap`; the hopper on one side only; the ridge leans, the crop's claws are of three lengths; one trestle is a splinted older bone.
- **Silhouette at 30 m**: "thick coils stacked on trestles, looping over a seat": pale cartilage rings are the contour, the coil the dark mass, the crop the one light.
- **Not**: no lipped, puckered or almond openings, no free rounded tube end, no drop with something in it, no sac, no dripping, nothing wet near her; the word is "ring-valve", never anything anatomical below the stomach.

### Motion (three clocks)
breath: rings and wall swell 1-2 % over 7 s. Work: the bulge, .2 Hz at full torque, slower with it, two bulges (PERI uBT/uBT2), phase from g.seg and the device's seed, so that a bulge leaves one fold and enters the next; the
rings lift .15 s after it, the crop's level nods as it passes. Event: the cup (each batch 2-3 times), the hopper's shutter and a soft thud when a load falls, the crop's turn from brown to green at a batch's end.

### What each living part shows (reads = st keys)
| part | st | states |
|---|---|---|
| crop's colour and level | `bt` 0..1 (.1) | brown at 0, green at 1, empties into the coil at the turn |
| crop and windows gold | `home` | a home flavour is in this batch |
| the arm | `cup` | 1: comes to .05 m; her mode refuses: stops at .25 m and goes back; back after 4 s |
| fill of the coil's windows, salt crust | `gel` 0..1 (.1) | the hive's gel stock over its cap |
| crop grey, gold never comes | `sour` | the lock opened: "stale" |
| three glyph bands | `clue` | pulse in the order of the lock |
| generic | on fault broken gr | belts slow, one ring twitches, dark, half grown |

### The origin (IMPORTANT for whoever builds the client)
`devices.js _place` moves the MODEL'S ORIGIN to `g.ax` (for the palate: the gut's centre, the column's axis) less the kind's constant `origin`. The distance chair -> gut centre is not constant: 3, 5 and 6 m were seen in specs
(small, middle, large hives). So a constant `origin` cannot hold the chair at its anchor. Way out inside my own file: `atOf(dev, out, D)` runs after `dev.ox/oy/oz` are set and before matrix, group and light use them: set them
back to the anchor there (`dev.ox = dev.pos[0] + .5; dev.oy = dev.pos[1]; dev.oz = dev.pos[2] + .5`), and use `g.ax` only as the distance D of the coil: `variant(dev)` = `s<seg>d<D>` (+ `c` with the chute). Without `g` (this base:
`TILE_V2 = False`) seg = 1, D = 5. Listed in needs.md as a fault of the shared contract.

## 2. The procedure as a chain of causes (closed form)
Units: gh = 50 clock s. One **batch** = 1 gh at full rate = 4 items = one Drone's load = 24 nutrition points.

    pockets, raids, vaults -> hive food stock -> chute (belts, torque >= .3) or a Drone's back -> hopper q (loads, 0..2)
       -> batch turns brown -> green (bt) -> crop -> three spoonfuls (.3 / .6 / .9 of a batch) -> her face -> gel_q, home[town] -> gel (0.96 a batch x (1 + .5 gel_q)) -> vines, cups, every mouth in the hive
       -> salt on the wall -> tray -> Wright scrapes -> salt stock

- **Rate** r = `economy.rate(hive, dev)` (food and water share x power x heat .6 + .4 heat). No food -> the batch stops where it is; nothing is made of nothing.
- **`eats` is taken by the settle, never by me** (economy `_demand`): row `eats {"food": 4.0, "water": .05}`; `eco_units()` returns 1.0 while the gut runs, taster or not (a slotted kind otherwise counts only occupied places), and that is the
  whole of "the gut runs without a taster". `dev["pend"]["food"]` lowers the chute's share by what a Drone just carried, so the total stays 4 items a gh.
- **Integration**: `work()` walks over batch boundaries inside dt (event loop), never counts calls. `bt = frac(batches)`. One step of 1200 s = 1200 steps of 1 s within .01 (U8).
- **Makes**: gel .96 a gh x (1 + .5 gel_q); salt .03 a gh (x .5 with nobody in the chair) + .03 an item = .15 / .135; gel_q + .02 a gh and home[town] + .05 a gh only while a taster is there and before her session's end.
- **What she does changes it**: `refuse` (will flag): gel_q's gain x (1 - .7 refuse), home x .5. Nausea stop, cup withdrawn or lifted: no learning at all while the gut goes on (the hive makes gel blind).
- **Whose bread it is**: `eco["stats"]["routed"]` remembers the last foods banked with owner and town. A batch's notes = the last routed items not yet digested; if one came from the taster's town, that batch is a HOME batch for her:
  st.home 1, event `home`. When `home[town]` >= .5 the hive can make the taste without the bread. A sour crop (`sour`) blocks both.
- **Spoonful** (event, real-time floor 6 s so that nothing chatters at 60x): st.cup 1 for up to 4 s -> she takes it (nausea + .05 x (1 - .4 gel_q), a home batch + 0) or refuses (nothing enters her; log `refused`). Never above .4: at .4 the cup
  goes back and her session ends early (`lower_end`), exit to a niche. bg: closed form of the same (mean sips), clamped at .4.
- **Hush**: a home meal +.02 through `med.hush` (cap), fades after release by the framework's decay.

## 3. Verbs, effects, clues
| verb | class | effect that lasts | the clue in the world |
|---|---|---|---|
| Withdraw the cup | care | no spoonful for the rest of this session; nausea falls by itself; the hive learns nothing | the arm folds; the crop still turns |
| Rinse | care | nausea -.1, thirst -.3, every 15 clock min | she swallows, her colour comes back |
| Feed the gut | care | your food is a batch's note: bread of HER town makes a home batch - she knows somebody from home is near; gel_q up | thud, crop turns gold |
| Close the crop valve (hold 1 s) | sabotage | pr.crop: the crop stands still, valves can be turned | swirl stops |
| Turn the valves (lock of 3) | sabotage | `stale:home`: the home flavour is gone for every fold, st.sour; nutrition unchanged | grey crop. Clue: the order the three glyph bands pulse in |
| Lift the cup -> Open the cuffs | release | she stands up; rescuers skip the steps | |
| gel / Gel of her town / salt | loot | from the stock above the care reserve (6 gh); "Gel of <town>" carries her town: proof for her family | windows sink |

## 4. Her mind
A cook, a baker, a farmer: she KNOWS food; the hive needs exactly what she is. Modes: taste [endure], refuse [resist], nausea [sag], watch [watch], despair, remember [relive]. Three voices each: *craft* (she cannot help judging it),
*defiance* (she lies about the recipe, turns away, makes it bland on purpose), *home* (bread, kitchen, names). Scores: refuse .7 resist + .4 disgust - .3 hunger; taste rises with hunger and quell; nausea with body.nausea; remember when st.home
and her town, or after `home`; watch when the arm is folded and she is calm. `feel()` puts hunger, disgust, nausea, home, cup into `c`.
Persona: she decides what the others will eat; if she says it is bad they go hungry, if she says it is good she helps the hive. That is her knot, never settled by the machine.

## 5. Emergent scenes (nothing scripted)
1. Her own loaf: taken from her pocket at intake -> routed -> digested -> on her tongue.
2. The player feeds the gut a loaf of her town: a message no guard reads; hope up, `home` line, crop gold in all folds.
3. A refusing taster keeps gel_q low -> the herd refuses more bowls -> hungrier herd -> more Drones at the vines. One woman's turned head is felt two decks up.
4. Belts stall (sabotaged Galley) -> chute silent -> Drones carry; kill the Drones' errand and the gut goes brown and still, vines fall back to their base feed.
5. Sour homecoming -> captives calmed by the taste of home wake from it; nobody goes hungry (that is why it is a clean sabotage).
6. "Gel of <town>" to her family: they taste it and know.
7. The hive is short of salt -> Wrights scrape beside her; she can watch and count them.

## 6. Open questions with my answers
- g.ax and the constant origin: section 1; needs.md.
- U-E "a stops rule that holds stops the making": the Palate's stop only withdraws the cup, the gut goes on (plan). If the runner counts it as a failure: needs.md, not a change of the gut.
- WP-31's stub row has gel .16; the plan says .04 a nutrition point = .96 a gh. Mine: .96, and the runner's rate check follows the row.
- Who decays gel_q/home and who applies gel_q to bowls and refusals: NOT found in this base (grep). needs.md.
- Wrong lock answer cannot make a noise: needs.md; until then the crop's gurgle is `bad_text`.
