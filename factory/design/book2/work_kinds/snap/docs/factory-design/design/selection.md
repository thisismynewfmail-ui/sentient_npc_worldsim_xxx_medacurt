# Selection: the factory's new device kinds (binding)

The merged, binding selection of new device kinds for the Hollow's underground factory. It reconciles the two independent selections - `select_factory.md` (the factory as a machine: 35 kinds) and `select_spectacle.md` (a stunning horror spectacle: 36 kinds) - into **33 new kinds**, each screened again against the content boundaries. Every later designer and implementer works from this document.

Read with: `decisions.md` (binding: the request, the content boundaries, generator v2 for new hives, three decks at local -15/-26/-37, the per-doctrine x size table, safe verbs, the vital floor, the economy, new items, poses, Keeper throughput), `architecture_brief.md` (the system, the per-kind contract 2.9, budgets, the economy and its gaps), `ideas/digest.md` (concept numbers `#n`; full write-ups in `ideas/ideas_<lens>.md`) and `docs/hollow.md` (the 14 existing kinds). `selection.json` beside this file is exactly the structured object behind this document: the kinds (section 4) and the six long sections (5-10). Sections 0-3 add the overview, the merge reasoning, the boundary screen and a table.

Conventions: rates are per game hour of clock time unless noted (`GAME_HOUR` 50, `GAME_DAY` 1200 clock s); 'line' = a hive utility line 0..1 (`hive['lines']`), 'stock' = a capped hive count (`hive['stock']`); every rate is indicative and tuned with the economy model (section 10, risk 2).

---

## 0. The selection in one page

* **33 new kinds** (47 with the 14 existing). Deck 1 (local -15) **The Fold** - receiving, grading, holding, herd-keeping, the Masks' craft, flight: 12 kinds. Deck 2 (local -26) **The Sanguine Works** - blood, recovery, the Cantor, the heart: 10 kinds. Deck 3 (local -37) **The Engine Deck** - power, motion, pressure, water, the gut, works, sleep: 8 kinds, the largest machines, beside the existing dynamos, looms and cocoons. Three run through every deck: the **Throatways** (transit), the **Vigil Lanterns** (light and sight) and the **Ganglion** (the nerve).
* **The Vital Column** is the spine of the layout and of the economy: a lined shaft through all three decks holding the **Choir Lung** (its head, deck 1), the **Inmost Heart** (its middle, deck 2) and the **Palate's gut** (its foot, deck 3), with every trunk line in its wall - the Throatway Spine, the Ganglion's trunk, the line shaft, the sap, water and heat mains, the conduit trunk. The heartbeat is heard everywhere and the Lung's breath runs along the ceilings: the player always knows where the centre is.
* **A closed economy**: fourteen new utility lines (torque, sap, water, pneuma, rhythm, heat, flow, temper, nerve, mainspring, charge, calm, light, brine) and nine new stocks (haem, clot-silk, ichor, serum, town-dust, bloom, salt, hush resin, designs) beside the rewired power, lumen, gems, parts, crowns, gel, faces, reach and alarm - every one with producers and consumers. Every old dead end (gems, geodes, parts, money, stolen goods, `known_places`) gets a sink, and the aliens' own needs (mending, sickness, repair, growth, warmth, alertness, passing among people) are among the consumers.
* **The Cantor allocates by need x fit**: shortfalls set the weights, the Carousel's ledger sets the fit; six blood products, five labour lines and a dozen mind-kinds compete for the same women, so its choices are hard and visible.
* **The factory moves its people itself**: Throatway capsules between decks and wings, the Carillon's calls for the hushed, process lanes (the Lavage floor, the Carousel's wheel and out-gates, the Drover's boom), wards that feed themselves, a live census, a shift clock, and crews that scale per deck.
* **Repair, growth and decline are real**: wear and faults mended with clot-silk and plates, broken devices regrown with bloom, new devices grown into reserved alcoves from the Lathe's plans; a hive that runs dry declines.
* **Doctrines**: every hive builds all 33 new kinds (all 47 with the 14 existing) - size and doctrine change how many of each are built, never which kinds exist: a 22-kind spine built in the largest numbers, 4 kinds grown with the hive, and 7 doctrine kinds that the doctrines naming them build more of (section 8).

```
 SURFACE  gate . pad (the Spark spire beneath) . quarters . pens . courtyard (the Paddock's light-shaft grate)
          the MAW -> Surface Lock (Throatway)
                                                 the VITAL COLUMN: Spine (Throatways), Ganglion trunk, line shaft,
                                                 sap / water / heat mains, conduit trunk, spiral stair
 DECK 1 -15  THE FOLD                             [ CHOIR LUNG - the Breath Hall, vine beds ]
   Intake Lane: Fold station -> Lavage Colonnade -> Intake Hub: Grading Carousel (+ Tally Spindle) -> 6 out-gates
   Shelf Wards (Catacomb): Shelf Ward tiers, Lull Censers, Calling Carillon (Bell-Well), Consolers; racks, pens
   The Paddock: Drover's Ring          Atelier of Faces: Memory Loom, Echo, Skin Vats, Mimic Glass, Lexicon Well
   Flight Works: Spark Gallery         Long Throat I: Vigils, stations, a Ganglion relay
 DECK 2 -26  THE SANGUINE WORKS                   [ INMOST HEART ]
   Sanguine Hall: Frames, Haem Orreries; Mill Gallery: Clot Spinnerets; Lower Ward: Ichor Bellows + Mending Hall
   Warm Gallery: Fever Thorns -> Root Hall: Root Bloom   Recovery Wing: Orchard, Mending Arbour, Hush Cradles
   Choir Crown: Nexus, Organs, Reckoning Lattice, Murmur Conduit, the Ganglion's root
 DECK 3 -37  THE ENGINE DECK                      [ the PALATE's gut at the column's foot ]
   Coil Hall: Dynamos, Galvanic Strings   Mill Hall: Endless Stair   Galley Hall: Galley   Well Hall: Twin Yokes
   Loom Hall: Looms, Mirror Hands, Mind's-Eye Lathe   Deep Rock: Cocoons   Night Ward: Somnarium   Gut Hall: vines
```

---

## 1. How the two selections were merged

| | kinds |
|---|---|
| chosen by both, kept (23) | carousel, shelfward, censer, carillon, lavage, drover, mimic, ignition (spark), lung (pacemaker; spectacle's merged lung), orrery, spinneret, thorn (both kept the serum line: titre / thorn), bellows, bloom, orchard, arbour, lattice, galvanic, galley, yoke, palate, throatway (throat), vigil |
| factory only, kept (7) | tally, lexicon, murmur, mindseye (lathe), stepmill, somnarium, mirrorhands |
| spectacle only, kept (3) | consoler, inmost (heart), ganglion |
| factory only, not kept | chute (its doses move to the Fever Thorn and the Root Bloom's bed), clarifier (the sedative loop moves to the Hush Cradle's condensate), sudarium and shroud (boundary); breathmill and pacemaker are one kind now, the Choir Lung; titre is the Thorn's root-press |
| spectacle only, not kept | anatomy (a Carousel station now), dilemma, lachrymatory, lamp, alembic, forge (distress as the product), nightmill and roost (boundary), weir (no consumers left), bier (implementation risk: reserve 1) |

The choices, and why:

1. **The Vital Column (spectacle) is the layout's spine, and it carries the factory's trunk lines (factory).** Three hero organs - breath at the head, the heart in the middle, the gut at the foot - give the factory a body the player can walk through and a centre they can always find, and the column is where the line shaft, the mains and the Throatway Spine run anyway.
2. **One Choir Lung instead of a Pacemaker Lung and a Breath Mill.** Two rows of masked breathers would share one silhouette; one organ makes three products (rhythm, pneuma, the vines' exhaust). Temper moves to the Heart.
3. **The Inmost Heart is kept, reworked.** The spectacle's quickening (images to frighten her before a raid) is gone. Her beat pumps strongest when she is calm, so the hive's interest is her rest; her alertness, which follows the alarm she hears, becomes the castes' temper. Heat is the engine deck's waste heat (factory), and the Heart's beat moves it (the Systole Bank's role) - the Shiver Roost is not needed.
4. **The serum line is one Fever Thorn tree with its root-press (spectacle)** instead of a Gentling Chute and a Titre Press (factory): one striking device, the same multi-day schedule, and its fever warms the Warm Gallery.
5. **The sedative loop runs on the Hush Cradle's condensate (spectacle)** instead of the Glass Kidneys' dross (factory): it wires an existing kind in and saves a fourth lying blood circuit. Salt comes from the Palate's gut crust (spectacle) instead of the Brine Sudarium.
6. **The emotion harvesters are dropped (factory's judgement).** Physical labour and bounded physiology are the factory's register; torment engineered as the product is not (section 2).
7. **The census is its own fixture (factory's Tally Spindle) with the spectacle's vial-wall image**, so the Carousel's panel stays about the procedure and the Tally's about finding people.
8. **Two voices of calm, both kept**: the Murmur Conduit (factory: one captive's voice to every deck, who may slip hope) and the Consoler (spectacle: one effigy, one woman, a kin's kept voice from the existing Echo Cistern). With the Censer's haze the Cantor has three routes to quiet, each with a different cost.
9. **The Ganglion is added** (spectacle; the factory's strongest later candidate), reworked so she is never kept awake: the crowns' grip and the relays' scream make the crowned economy depend on women who must agree.
10. **The Twin Yoke is uncrowned** (digest, spectacle): its lever is the bond itself - pairs who care lift most, and a defiant pair is parted.
11. **The Shelf Ward keeps the factory's fixed catwalks and treadle floors at the spectacle's scale** (two tiers a wall, three in large hives): nav-safe, and the springs are wound by her own free movement (no Night Mill).
12. **The factory's mind kinds are kept**: the Lexicon Well (the stolen-goods router: a sink for every dead-end item), the Mind's-Eye Lathe (growth plans and sabotage by flaw), Mirror Hands (a captive's trade installed in the looms).
13. **Slots are fixed per kind** (one `SLOTS` table, as today); hive size changes how many devices are built.
14. **Keys were checked against the repository**: `throatway` (not `throat`: a body-part and attachment word used about 85 times), `ignition` (not `spark`: an icon name), `inmost` (not `heart`: a body organ key), `mindseye` (not `lathe`: a geometry helper in devices.js), `shelfward` (not `shelf`), `vigil` (not `lantern`: a block). None is an existing kind or block name; none contains a banned fragment.

---

## 2. The boundary screen as applied

Every kind was re-checked against the seven content boundaries of `decisions.md`; its own rework is in its entry (section 4). Applied across all of them:

* **Nothing concerning reproduction or the parts the framework never touches**, in mechanics or in words. Names were run through the tests' prefix word scans (`tests/test_hollow.py:43-45`, `tests/test_hollow_lines.py:87-91`, `tests/test_hollow_captive_mind.py:51-53`), which match at the start of any word, so compounds fail too (the digest's first name for #63 did, and was replaced; that kind is dropped anyway). #12 and #7 were renamed Root Bloom and Ichor Bellows so nothing suggests extraction from bone or lymph vessels; no farm word for offspring appears anywhere.
* **Clothing is never taken, and everything stays dry.** The Lavage is entirely dry: a warm, dry antiseptic vapour and warm air, absorbed and gone, and her clothes stay dry; sleeves, cushions, nets and bands lie over the clothes; the Galvanic String's brine-gel is sealed in cushions and the Fever Thorn fans air, never water. The hot-fog Sudarium was dropped: a hall of sweating women risks a titillating read.
* **Adults only, everywhere a hive touches.** Every put goes through `target_ok`, and so does every new selection path: the Carousel's routing, the Yoke's pairing, the Cantor's allocation, the choice of the Heart's woman. No one under 18 is ever routed into a hive - rescuers, kin searchers, watch parties, townsfolk, followers - and routing and activation refuse minors inside its extent.
* **Nothing cuts, scrapes, grafts, marks or removes tissue.** A needle line, a fingertip drop or a prick through the sleeve is the most invasive act anywhere; every draw is draw-and-return with its circuit rinsed back on any stop; no bone, spine or lymph puncture (the Root Bloom collects from the blood; ichor is a plasma filtrate); the band replaces the Maw's burned mark in every hive, and an old mark fades within 3 game days of release.
* **No lasting harm to memory or mind.** Hush, the learned calls and the home-gel comfort fade within days after release; the Ganglion's glimpses stop within a game hour; the Lethe Sluice was dropped; the v1 Memory Loom reads through contact filaments resting on the hair - no needles and no nosebleed.
* **Distress is never the product.** The five emotion harvesters (#17, #22, #6, #76, #23) and the cold Roost were dropped; the Heart lost its quickening; the Mimic Glass talks with her and never shows images of fear or grief. Labour and bounded physiology remain - the register is the machines, the scale, the cold purpose, and her fear and resilience.
* **No device kills.** Every new body field sits under the framework's vital floor (soft floor: ease to idle and ask for a rotation; hard floor: release to recovery); every draw has a floor and a session cap; moving devices stop for a stumble and never drag; sessions are capped.
* **Poses neutral**: standing, seated, reclined, lying, curled, walking, working at a station, free in a niche - legs together, arms at the sides, forward or on rests; never kneeling - the v1 Echo Cistern too seats her upright on a bone bench, hands in her lap, a resonator plate at the jaw line, her mouth moving only when she speaks.
* **The player's controls only inspect, care, sabotage, release, loot or change cosmetics.** Every dial moves only toward less harm; no verb starts or intensifies a procedure, lengthens a hold or moves anyone into a device (so 'hold her here', 'let her sleep on' and 'mark her for rest' were removed, and the player can never play the Carillon); sabotage that would break a device needs it empty or safely released first; player phrases come from fixed lists; every reaction to the player goes through `on_alarm(..., by=player)`, so creative mode stays silent. A gallery Display Stand holding a Hollow captive takes only its Field keys and Release from the player; its pose stays clamped to the neutral envelope, server-side.

---

## 3. The kinds at a glance

| # | key | name | deck / hall | slots | pose | makes | eats | cx |
|---|---|---|---|---|---|---|---|---|
| 1 | `carousel` | Grading Carousel | 1 / Intake Hub | 6 | standing | ledger, grades, bands, reflex, anatomy, town-dust | torque, power | H |
| 2 | `tally` | Tally Spindle | 1 / count-room off the Intake Hub | 0 | none | census, rounds, missing alarm | bands | M |
| 3 | `shelfward` | Shelf Ward | 1 / Shelf Wards (Catacomb) | 10 | free in a niche | capacity, mainspring, disquiet, miasma | gel, water, sap, heat | M |
| 4 | `censer` | Lull Censer | 1 / over the Shelf Wards and pens | 0 | none | ward calm | hush resin | M |
| 5 | `carillon` | Calling Carillon | 1 / Bell-Well | 0 | none | called walks | hush, sap | MH |
| 6 | `lavage` | Lavage Colonnade | 1 / Intake Lane | 4 | walking | hygiene | torque, heat | H |
| 7 | `drover` | Drover's Ring | 1 / the Paddock | 6 | walking | tone | torque | M |
| 8 | `consoler` | Consoler | 1 / alcoves at the wards and the hub | 1 | seated | calm, hush | kept voices, heat | M |
| 9 | `mimic` | Mimic Glass | 1 / Atelier of Faces | 1 | seated | mimic (a Mask's tell) | a Mask, lexicon | LM |
| 10 | `lexicon` | Lexicon Well | 1 / Atelier of Faces (under the Vault Hall) | 1 | seated | lexicon; routed stolen goods | vault items | M |
| 11 | `ignition` | Spark Gallery | 1 / Flight Works | 4 | standing | charge (launch, black start) | torque | MH |
| 12 | `lung` | Choir Lung | 1 / Breath Hall (the column's head) | 6 | reclined | rhythm, pneuma, vine refill | calm women, water | MH |
| 13 | `orrery` | Haem Orrery | 2 / Sanguine Hall | 1 | reclined | haem | salt, heat | MH |
| 14 | `spinneret` | Clot Spinneret | 2 / Mill Gallery | 1 | standing | clot-silk | ichor | M |
| 15 | `thorn` | Fever Thorn (and its Root-Press) | 2 / Warm Gallery | 1 | reclined | serum, fever heat | town-dust | MH |
| 16 | `bellows` | Ichor Bellows | 2 / Lower Ward | 1 | lying | ichor, lumen | water | M |
| 17 | `bloom` | Root Bloom | 2 / Root Hall | 1 | lying | bloom (growth) | ichor, heat | H |
| 18 | `orchard` | Replenishment Orchard | 2 / Recovery Wing | 6 | reclined | fed, refilled stock | gel, salt, water, haem | M |
| 19 | `arbour` | Mending Arbour | 2 / Recovery Wing | 2 | reclined | mended stock, medicine | geodes, clot-silk, ichor, stolen medicine | M |
| 20 | `inmost` | Inmost Heart | 2 / the column's middle | 1 | reclined | flow (heat delivery), temper | engine heat, a rested woman | H |
| 21 | `lattice` | Reckoning Lattice | 2 / Choir Crown (Cognition Vault) | 6 | seated | reckon | known towns and places | M |
| 22 | `murmur` | Murmur Conduit | 2 / Choir Crown | 1 | seated | calm (or hope) per deck | - | M |
| 23 | `galvanic` | Galvanic String | 3 / Coil Hall | 8 | seated | power, lumen cells, heat | salt, water, charge | MH |
| 24 | `stepmill` | Endless Stair | 3 / Mill Hall | 6 | walking | torque, heat | crowns | M |
| 25 | `galley` | Galley | 3 / Galley Hall | 8 | working at a station | sap, heat | crowns | M |
| 26 | `yoke` | Twin Yoke | 3 / Well Hall | 2 | standing | water, heat | a bonded pair | M |
| 27 | `palate` | Palate | 3 / Gut Hall (the column's foot) | 1 | reclined | gel, gel quality, salt | food items, water | M |
| 28 | `somnarium` | Somnarium | 3 / Night Ward | 4 | lying | rested workers, shift clock | - | M |
| 29 | `mindseye` | Mind's-Eye Lathe | 3 / Wrights' Studio | 1 | reclined | designs, growth plans | stolen tools | H |
| 30 | `mirrorhands` | Mirror Hands | 3 / Atelier of Hands | 1 | working at a station | hand-pattern library | - | M |
| 31 | `throatway` | Throatways | every / the Spine and stations | 1 | seated | transit of people and goods | pneuma, sap, plates | H |
| 32 | `vigil` | Vigil Lantern | every / Long Throats, junctions | 1 | standing | light, sightings | nothing from the grid | M |
| 33 | `ganglion` | Ganglion | every / column landings, hall knots | 1 | seated | nerve per deck | relays, power | H |

cx: L low, M medium, H high (LM, MH between). Slots are fixed per kind; a Shelf Ward device is one tier of ten niches.

---

## 4. The kinds

Each entry: deck and hall; source concepts; what the hive uses her for and what it yields; inputs and outputs; slots and pose; the player's controls by theme (inspect / care / sabotage / release / loot / cosmetic); who tends it; complexity; the boundary rework applied.
### Deck 1 (local -15): The Fold

#### `carousel` - Grading Carousel (Ithaerek-Varr ('the turning that weighs'))

- **Deck / hall:** 1 - The Fold - the Intake Hub, a domed round hall at the end of the Intake Lane with six out-gates in its wall (the Tally Spindle's count-room opens off it)
- **Sources:** #49 Grading Carousel + #14 Assay Pillar (the lancet station and the ledger) + #28 Reflex Harp (the startle bell) + #66 Anatomy Lantern (the lantern pane, as a station)
- **Concept:** The factory's sorting brain, made visible. Every newcomer - and every captive again after three game days in rotation (two in archive hives) - stands on one of six cradle-plates round the rim of a wheel 5 m across that turns in heavy ratchet swings past six stations whose bone arms unfold from the dome: the plate (height and weight: build); the lancet hollows (a drop from each fingertip climbs a glass thread: blood type, haemoglobin, platelets, titre, marrow readiness); the breath horn and grip bulb (stamina, voice); the startle bell (a sharp sound behind her and how fast she settles: nerve - and every new subject teaches the Reapers how people flinch); the lantern pane (a schematic of her bones and heartbeat drawn on glass beside her: the anatomy study); the bander (a chitin bracelet over her sleeve, twin to a vial on the Tally Spindle). What it learns is the ledger the Cantor allocates by; the wheel then delivers her to the out-gate of the work she fits, doing a Keeper's sorting walk itself. Her resistance bites: a weak grip or a short breath, whispered from cradle to cradle, lowers her grade, and the hive learns to re-test the suspected.
- **Inputs:** newcomers from the Lavage Colonnade; captives whose ledger entry is stale; torque from the line shaft (under 0.3 a Keeper hand-turns it at a third of the pace); power 0.01 a slot
- **Outputs:** med.grade {build, stamina, voice, nerve, mind} and hive.ledger[nid] {bt, hb, plt, plasma, titre, marrow, hygiene, tone, hush, t} (staleness-aware: an old entry is a guess with noise) - the Cantor's fit for every kind; study.reflex (+0.04 a new subject, decays 0.1 a game day: a Reaper's freeze and lash); study.anatomy (+0.06 x novelty a new body type: body kinds yield up to +10% inside their own safeties); towndust +0.2 a newcomer (the germs of her town, for the Fever Thorn); a band (the census); delivery to six out-gates (the ward gate, the blood and quiet gates, the works gate, the atelier gate, the rest gate)
- **Slots / pose:** 6 - standing (back to a ribbed cradle-plate on the turning wheel, wrists in loose cuffs at her sides, feet on the weighing plate; positions turn with the wheel's angle)
- **Controls:** inspect: the ring (each cradle's station and bound-for gate), her grade card with the hive's verdict, her ledger entry, 'Read her' (home town; kin held here, and where). care: halt the wheel; mute the startle bell; calibration dials that turn only down (lighter tests, a gentler grade). sabotage: jam the ratchet; cloud a ledger entry (it goes stale: the Cantor falls back on its gentlest default for her). release: lock the ratchet, open the cuffs, lower the plate (at an out-gate). loot: a spare band. cosmetic: lantern-pane colour, arm glow.
- **Tended by:** Keepers (load at the hub, receive at the out-gates), Wrights (lancets, bells, re-tests), the Cantor (reads the ledger)
- **Complexity:** high
- **Boundary rework:** Fingertip drops only, no lasting mark; the startle is a sound, never a blow, a touch or a jet at the face; the anatomy schematic is drawn on a pane beside her and shows bones, vessels, heart and lungs only - never her surface or outline (no separate see-through lantern is built); the breath horn stops at SpO2 94; nothing touches the torso; the band is a removable bracelet over the sleeve, and it replaces the Maw's burned mark in every hive (never a burn; an old mark fades within 3 game days of release).

#### `tally` - Tally Spindle (Nyrouss-Esk ('the count that does not sleep'))

- **Deck / hall:** 1 - The Fold - the Keepers' count-room, a high niche off the Intake Hub whose glow is seen across the hub
- **Sources:** #50 Tally Spindle (its Banding Lectern moved into the Carousel's bander) + the Ledger Wall image of the spectacle selection
- **Concept:** A fixture: a tall drum of hundreds of glass vials turning slowly on a bone spindle, each vial the twin of a band and glowing with its wearer's live state - green well; amber hungry, thirsty, cold or foul; red drained, injured or feverish; violet sedated or asleep; dim out of reach - while glyph swarms crawl over it like insects whenever the Cantor re-sorts. It is the hive's live and fallible census between gradings: it knows only what the bands report. Keepers' rounds are called from it (amber to a bowl or the Orchard, foul to the Lavage, low tone to the Drover's Ring, red to the Arbour), the Carillon's calls follow it, the allocator reads it between gradings, and a vial going dim raises the missing alarm with her last place.
- **Inputs:** bands (from the Carousel's bander); power 0.005 (idle draw)
- **Outputs:** hive.census {band: nid, colour, deck, place, t}; Keeper round candidates; the Carillon's call lists; on_alarm('missing', last place) (silent for the creative player)
- **Slots / pose:** 0 - none (a fixture; holds nobody)
- **Controls:** inspect: find anyone by name, town or kin - her deck, device and state (the player's best tool for finding kin); the rounds the Keepers are walking. sabotage: dim a vial (a false missing alarm draws Keepers away from where they were); tangle the spindle (rounds stop for a game hour); silence a freed woman's vial (no missing alarm for her). loot: spare bands. cosmetic: vial palette, glyph glow.
- **Tended by:** Keepers (read it, walk its rounds), the Cantor
- **Complexity:** medium
- **Boundary rework:** The band is a removable chitin bracelet over the sleeve: nothing on the body. A carried or dropped band reads where it is (a decoy); what the missing alarm makes of it is decided later.

#### `shelfward` - Shelf Ward (Azoul-Oss ('the shelving of the stock'))

- **Deck / hall:** 1 - The Fold - the Shelf Wards (the Catacomb): two long vaulted galleries 8-10 high joined at their heads by the Bell-Well; two tiers a wall (three in large hives) on fixed bone catwalks and stairs
- **Sources:** #58 Shelf Ward + #48 Treadle Pens (the sprung floors)
- **Concept:** The herd's home between stations - cheaper than a berth (no stasis power) and quieter than a pen. Each device is one tier of a gallery wall: ten niches cut into ribbed bone, 2 high, 1 wide, 2 deep, each shut by a black ribbed grille that slides up on sap; tendon feed-tubes ripple along the tier and drip gel and water into a basin in every niche. Hundreds of faces at grilles, tier above tier - the factory's overwhelming image of scale - and its richest social space: whisper chains along a tier, knocking codes, songs at night, a hand through the bars toward the next niche. Every niche floor is a sprung treadle: each step she takes winds the ward's grille springs, so the herd's own restlessness holds the grilles shut through a power failure - and stillness, chosen together, lets the springs run down.
- **Inputs:** gel 0.02 pod an occupant-hour and water to the spouts (vines, Palate, cisterns); sap (grille lifts); heat (floor lamps hold it at 18 C or more); power 0.001 a niche
- **Outputs:** holding capacity (one a niche: the single definition of pen capacity); mainspring (+0.004 a game hour per woman moving; 0.1 of wind holds the grilles a game hour after a power failure); disquiet (summed from occupants' modes: read by the Censer, the Murmur, the Consoler and the Cantor); miasma (crowding x (1 - mean hygiene): brings a Lavage round); a rested herd (plasma, strain and hoarseness recover at the outside rates; tone falls 0.1 a game day)
- **Slots / pose:** 10 - free in her niche - sitting, lying flat, curled, or standing at the grille (the pen's loose mind: knock, whisper, sing, comfort through the bars)
- **Controls:** inspect: the grille board at each gallery head (who, mood, hunger, vial colour; filter by name, town, kin), the whisper log, the springs' wind. care: warm the ward; open the spouts. sabotage: bleed the springs (the grilles fail open at the next power failure); jam a grille open. release: per niche, turn three bone tumblers to the glyph on its lintel (or use a hive sigil) and raise the grille; 'Open the tier' with a sigil (a mass release; the alarm rises by the count). cosmetic: floor-lamp hue.
- **Tended by:** Keepers (orders in and out; bowls when the spouts run dry), Sentinels (the gallery heads), Drones (the spout lines), the Cantor (reads disquiet and miasma)
- **Complexity:** medium
- **Boundary rework:** No restraint at all; every niche long enough to lie flat; held at 18 C or more; the springs are wound only by her own free movement; fixed, railed catwalks and stairs instead of a moving gantry (nav-safe); no ward illness - miasma only lowers hygiene-linked yields.

#### `censer` - Lull Censer (Vohra-Iru ('the slow breath'))

- **Deck / hall:** 1 - The Fold - hanging 6-8 blocks up over each Shelf Ward gallery and over the deep pens (a chain-pull console on the floor)
- **Sources:** #59
- **Concept:** A tall thurible-organ of black chitin and smoked glass swinging slowly on a chain of vertebrae; a crown of bone tines quivers with the ward's noise - their tremor is the disquiet. When disquiet rises its ribs contract and a pale violet-amber haze billows from gill-slits and sinks over the tiers: fear dulled, bodies slowed, songs stopping mid-line. Cheap quiet at a price: sedated blood sets cloudy gems and poorer cells and a hazed mind reads slowly, so the Cantor must choose between a quiet ward and clear stock - or quiet it by voice (the Murmur, the Consoler) instead. Its charges are the Hush Cradles' own condensate: the hive wastes nothing.
- **Inputs:** hush resin (the Hush Cradles' condensed vapour, scraped by Wrights: a charge per four breaths); the ward's disquiet; power 0.005 (idle draw)
- **Outputs:** a haze over a radius of about 10 for about 2 clock minutes: sedation at most 0.35, fear x0.7, stress -0.05, knocking stops; disquiet down; calmer donors and voices downstream; a stillness breath in an alarm
- **Slots / pose:** 0 - none (a fixture; acts on a ward)
- **Controls:** inspect: the disquiet needle and its loudest niches, the haze map, the breath log (when and why), the charge. care: purge (fresh-air vents clear the haze in 20 s); raise the threshold (fewer breaths). sabotage: cap the censer (brake the swing with the chain, then slide the cap over the gills); crack the reservoir. loot: the hush-resin canister (a material only). cosmetic: haze tint, ember glow.
- **Tended by:** Wrights (refill), Keepers (call a breath when a ward riots), the Cantor (reads disquiet)
- **Complexity:** medium
- **Boundary rework:** Never above sedation 0.4 from all sources together; no breath while anyone in reach is under consciousness 0.5 or SpO2 94 or already over sedation 0.35; at most 6 breaths a game day; the Hollow immune; it clears in minutes; the resin is never usable on a person as an item.

#### `carillon` - Calling Carillon (Vesirn-Ohm ('the bells that move them'))

- **Deck / hall:** 1 - The Fold - the Bell-Well between the Shelf Ward galleries: a round light-well 5x5 and 9 high with a railed balcony at its rim (muffled through the decks)
- **Sources:** #62
- **Concept:** The herd moves at bells. A peal of 12-16 hollow bone tubes hangs from a ring of vertebrae; a knuckled chitin striker sweeps round the ring like a clock hand, played by a pinned score-drum. Each pattern - to the troughs, to the arches, to the ring, to the station, to sleep, to work, stillness - was taught to the hushed while they lay in the Hush Cradles; a loose captive with hush 0.35 or more who knows the pattern (an open grille on a round, a pen door, a hall) walks there herself, slow and dazed, on the portal graph. Rounds and shift changes happen without a Keeper's hand: the most chilling sight in the Catacomb. Humming over the bells is learned coping that unconditions her, one woman's humming spreads along a tier, and a friend's voice or the Murmur's slipped hope breaks the pairing.
- **Inputs:** hush and learned pairings (med.hush, med.calls: the Hush Cradle, the Consoler, the Palate's home gel); the Tally's round lists and the Somnarium's shift clock; sap (grilles open for a round); power 0.005 (idle draw)
- **Outputs:** called walks (self-moving stock) to the Lavage, the Drover's Ring, the troughs, the stations and back; Keeper-hours saved (stats.called); 30 s of stillness in an alarm
- **Slots / pose:** 0 - none (a fixture; its effect is the called walk: walking)
- **Controls:** inspect: the score-drum as rows of pins with their names, who is in hearing and how many would answer, the Cantor's next call, each captive's conditioning. sabotage: wedge the striker (no calls: Keepers must lead by hand); muffle a chime (every pattern using it becomes noise); scramble the drum (a pin puzzle: the hushed stop answering for a game day). cosmetic: tube glow, peal volume. The player can never play a call: no control uses the conditioning on anyone.
- **Tended by:** the Cantor (schedules calls), Keepers (receive the walkers), Wrights (free the striker, tune the tubes)
- **Complexity:** medium-high
- **Boundary rework:** No pull at all under hush 0.35; resisting costs her nothing (humming only lowers hush); never sends anyone along an unsafe path; hush and the learned calls fade after release (to nothing within a few game days); the player's 'play a call' is removed.

#### `lavage` - Lavage Colonnade (Sseithl-Rau ('the cleansing walk'))

- **Deck / hall:** 1 - The Fold - the Intake Lane between the Fold station and the Intake Hub (a short second colonnade at the Shelf Wards' head in large hives)
- **Sources:** #52
- **Concept:** Herd hygiene as a conveyor. A moving floor of overlapping black scales walks a line of four through eight ribcage arches: five breathe a faint, warm, dry antiseptic vapour from lamprey-mouth nozzles - lumen-warmed, absorbed and gone before it settles - and three breathe warm air and glow dull orange; the ribs flex in a peristaltic wave from entry to exit and the wrist loops glide on an overhead rail. Foul stock is what infects at the needle lines and clouds the gems, so newcomers and every foul ward pass through before the blood line. The hiss hides whispers - a place to pass news - and stopping dead stops the floor: a small, real resistance the Sentinels learn to watch.
- **Inputs:** no water (the antiseptic vapour is dry and lumen-warmed); torque from the line shaft (the floor; under 0.3 they walk it on foot); heat (the warm arches); power 0.002 a slot
- **Outputs:** hygiene +0.55 a pass (to 0.95); infect -0.1 on every part; a ward's miasma down; the clean-stock factor read by the frames' gem quality and by every needle-line kind's infection chance
- **Slots / pose:** 4 - walking (on the moving floor, a loose loop at the right wrist on a cord sliding along the overhead rail; positions move with the floor's phase)
- **Controls:** inspect: the row of eight arches with each walker's place, hygiene and warmth. care: warm the vapour, widen the warm arches, slow or halt the floor (dials only toward comfort, inside the safe bands). sabotage: jam the floor (only when it is empty); vent the vapour. release: halt the floor and open the rail catch - all four free, a group rescue point - or one walker's loop. cosmetic: vapour hue, arch glow.
- **Tended by:** Keepers (lines of four in, out to the Carousel), Wrights (arches, floor, the vapour's antiseptic)
- **Complexity:** high
- **Boundary rework:** Entirely dry and always clothed: a faint, warm, dry antiseptic vapour (34-38 C) and warm air (at most 45 C), absorbed and gone - no water at any point; her clothes stay dry and are drawn exactly as they are; no scrubbing and no touch; the floor stops if anyone falls, stands still 3 s or drops under consciousness 0.6, and the loop slackens (nobody dragged).

#### `drover` - Drover's Ring (Zhouveth-Kael ('the round'))

- **Deck / hall:** 1 - The Fold - the Paddock, a round hall under the courtyard with a grated 2x2 light-shaft to the surface (the factory's only daylight; a window onto it from the Intake Hub)
- **Sources:** #54 Drover's Ring + #64 Marionette Frame (the supported arm)
- **Concept:** A horse-walker for people. A great bone hub like a shoulder socket hangs at the light-shaft's foot and swings six long ribbed chitin arms like a spider's legs, each trailing a soft cord to a woman's wrist, round a worn track under the only sky in the hive; the weakest walk at a supported arm, forearms on a padded bar, her steps guided. Stock kept still for days - in cocoons, cradles, frames, niches - loses tone, and tone is what the labour halls run on (the wheel, the stair, the oars, the beam). It is also where the herd talks, looks up at the light, trades plans - and sits down on the track together to stop the round.
- **Inputs:** torque from the line shaft (the boom); the still (low tone) by order, round or Carillon call; power 0.002
- **Outputs:** med.tone +0.08 a game hour to 1.0 (+0.1 to 0.7 at the supported arm); stamina recovery; hope from the daylight. Tone pays the hive: the dynamo's spin per walker x(0.7 + 0.3 tone), the loom's part rate x(0.8 + 0.2 tone), the stair's, the oars' and the beam's yields alike; fewer stumbles
- **Slots / pose:** 6 - walking (a circle 4 m round, a soft cuff over the sleeve on a 1.5 m cord; the weak with forearms on a padded bar)
- **Controls:** inspect: the ring dial (each walker's name, tone, energy, laps), 'Read the walkers' talk' (the last lines they traded). care: pace lever (down only); 'Ease her down' (stop her arm, lower the cord: she sits); a rest at the bar. sabotage: jam the hub (Keepers must walk the still by hand). release: lock the hub's ratchet, pull the clutch pin, open a cuff (all six with a sigil). cosmetic: arm glow, shaft haze.
- **Tended by:** Keepers (rounds), Wrights (the clutch), the Carillon (calls the hushed to it)
- **Complexity:** medium
- **Boundary rework:** No harness on the body (the Marionette's harness replaced by a padded forearm bar); the clutch slips at any pull over 15 kg (nobody dragged); never faster than 1.1 m/s and paced to her energy; the boom stops for anyone who stumbles; the cuff is over the sleeve.

#### `consoler` - Consoler (Nyrehhl-Nai ('the soft one'))

- **Deck / hall:** 1 - The Fold - alcoves (2x2) at the Shelf Ward gallery heads and off the Intake Hub, one beside the Choir Lung's ring
- **Sources:** #65
- **Concept:** The hive measured that fear spoils its products - cloudy gems, broken chords, stuttering pacers, a fluttering heart, escapes - and that a frightened woman calms beside someone who holds her hand and hums. It grew the someone: a faceless effigy of warm, cloudy resin, amber light moving inside it like blood, sits on a bench grown from the wall; its over-long jointed fingers rest over her hand while its throat-reeds hum in the kept voice of someone she loves, taken by the Echo Cistern. Comfort she knows is false - the most haunting coping in the hive: rigid at first, then sagging, at last leaning on it, or turned away to the end. The Cantor seats donors, pacers and the Heart's next woman here before their turn.
- **Inputs:** kept voices (the Echo Cistern's lure profiles with a voice); warmth (the heat main); power 0.005
- **Outputs:** fear -0.15 a game hour (floor 0.2), stress -0.1 a game hour, hush +0.02 a game hour (comfort conditions too: the Carillon's input) - calm donors (gem quality, the Orrery's draw), steady voices (the Organ's chord), calm pacers (the Lung's rhythm), a calm heart (the Inmost Heart's flow)
- **Slots / pose:** 1 - seated (on the bench, a soft cuff at the left wrist; otherwise free to turn away)
- **Controls:** inspect: her fear and stress traces, whose voice is in use (a lead: that kin is held here, and where). care: change to a plain hum (no kin's voice: less grief); silence the hum; lift its hand from hers; 'Speak through it' - one of a fixed set of phrases in a voice that is no one's ('Help is coming', 'Hold on', 'Remember your name', 'Your people are looking for you'): hope rises. release: open the cuff (1 s). loot: the voice-reed (plays the kept voice once: proof for her family of where she went). cosmetic: inner-light hue, hum volume.
- **Tended by:** Keepers (bring the frantic; seat donors and pacers before their turn), the Cantor (orders it)
- **Complexity:** medium
- **Boundary rework:** It never grips; only her hand is touched; nothing is done to her body; she may pull away (its hand lifts and waits); hush fades after release; the player speaks only from a fixed list, never free text.

#### `mimic` - Mimic Glass (Zheisk-Esk ('the glass that learns faces'))

- **Deck / hall:** 1 - The Fold - the Atelier of Faces, the glass booths along the Masks' corridor (each booth's back is a Mask's seat)
- **Sources:** #32 Mimic Glass (with the aim of #71 Stride Mirror: a Mask learning to pass among people)
- **Concept:** A grown face does not know how to move - it stares, blinks wrong, smiles late: the tell. She sits before a tall oval of dark glass; behind it a Mask in its human face talks with her in her town's words (the Lexicon Well's), and a veil of filaments a hand's breadth from her face records every movement - recognition, doubt, a held-back smile - into reels the Masks wear. Through the glass the Mask's face mirrors hers half a second late, then less late. Her will is her weapon: a blank face or deliberately wrong expressions spoil the reel and make a Mask slip in town.
- **Inputs:** a Mask at the glass; lexicon (better talk, more expressions); power 0.01
- **Outputs:** study.mimic +0.06 a game hour (decays 0.05 a game day): a Mask's tell x(1 - 0.4 mimic), the growth of a town's suspicion of it x(1 - 0.25 mimic); a reel a session (a spoiled reel raises that Mask's tell instead)
- **Slots / pose:** 1 - seated (upright facing the glass, wrists in soft cuffs on the armrests)
- **Controls:** inspect: the expression being recorded (a face diagram), the reel's progress, which Masks rehearsed and when they go out. care: cover the glass (rest); dim the booth. sabotage: wipe the reel. release: lift the veil, open the cuffs. loot: the Mimic Reel (a timing catch at the drum's turn; shown to a town's watch it raises suspicion of that Mask). cosmetic: glass tint.
- **Tended by:** Masks (sit behind it), Wrights (the reel drums)
- **Complexity:** low-medium
- **Boundary rework:** She is talked with, never shown images of fear or grief; the filaments never touch her face, eyes or mouth; sessions at most 2 game hours.

#### `lexicon` - Lexicon Well (Ithaex-Venn ('the well of words'))

- **Deck / hall:** 1 - The Fold - the Atelier of Faces, directly under the Vault Hall (stolen goods come down a chute)
- **Sources:** #25
- **Concept:** Where the vault's dead goods become economy. Tendrils set one stolen thing at a time on a chitin tray before a seated woman and a bone horn records what she calls it - streets, mills, tools, dishes, the greeting at the baker's - so a Mask working her town talks like its men. Then the Well routes the item on: food by goods capsule to the Gut (the Palate), tools to the Wrights' Studio (the Mind's-Eye Lathe), stolen medicine to the Mending Arbour, coins to the Masks' cover purse, valuables as a Mask's lure-trade bait. Her lies (a wrong name for a street) become a Mask's slips in town: resistance in the hive saving people outside.
- **Inputs:** vault items (a new vault-read API in logistics); power 0.01
- **Outputs:** study.lexicon[town] +0.08 a game hour of answers (decays 0.05 a game day): a Mask's slips x(1 - 0.6 lexicon), its small talk fits (lure willingness +0.1 x lexicon); the vaults' goods routed to their sinks (food to the Palate, tools to the Lathe, medicine to the Arbour, coins to the purse, valuables to the Masks)
- **Slots / pose:** 1 - seated (a lectern-chair, wrists in soft cuffs on the armrests)
- **Controls:** inspect: what has been learned per town, the item queue and each item's owner. care: rest her voice; water. sabotage: salt the record (the last hour's words spoil). release: open the cuffs. loot: take items from the tray (and carry them back to their owners). cosmetic: horn glow.
- **Tended by:** Drones (carry from the vaults), Masks (listen at the horn), Wrights
- **Complexity:** medium
- **Boundary rework:** No procedure on the body; sessions at most 3 game hours (a hoarseness floor).

#### `ignition` - Spark Gallery (Azaesh-Kael ('the raised field'))

- **Deck / hall:** 1 - The Fold - the Flight Works: the Ignition Ring directly under the harrow pad, its twisted spire rising through a lined shaft into the pad's underside
- **Sources:** #36
- **Concept:** A lumen factory needs one great spark, twice over: to ignite a harrow-ship's drive at launch, and to black-start the coils after a power failure. Four women stand on insulated resin pedestals with their hands on waist-high glass globes while a pale resin belt, turned by the line shaft, loops humming through the columns; the charge builds on them, their hair lifts strand by strand, sparks crawl to the glass and corona creeps along the chitin horns, and at the arc a bolt climbs the bone-and-glass spire into the pad. They learn that their own bodies light the raids. A calm woman holds charge best, and the gallery's air is kept dry and warm.
- **Inputs:** torque (the belt); dry air; power 0.01
- **Outputs:** charge 0..1 (full in about 2 game hours): a launch spends 0.6 (no charge, no launch); a black start spends 1.0 (after a power failure a deck cannot climb past 0.05 until sparked, unless walkers spin the wheel)
- **Slots / pose:** 4 - standing (on a round pedestal, both hands resting on the globe under soft straps)
- **Controls:** inspect: the charge meter marked at 0.6 and 1.0, belt speed, each woman's field (a hair-rise gauge) and heart rate, the next launch. care: ground a globe (its chain lowered: that pedestal bleeds its charge with a soft fizz and builds none). sabotage: slip the belt (no charge until a Wright re-threads it); bleed the whole charge (no launch tonight). release: once her pedestal is grounded, lift the straps. cosmetic: corona hue, horn glow.
- **Tended by:** Pilots (launch), Wrights (belt, black start), Keepers
- **Complexity:** medium-high
- **Boundary rework:** The charge discharges only through the spire and the ground rods, never through a person - a tingle at most; at most one discharge every 90 s and none while any of them is above heart rate 130; at the arc they flinch at the crack and the light, nothing more; the arc's light ramps (no flash).

#### `lung` - Choir Lung (Azuul-Ohm ('the lung of the choir'))

- **Deck / hall:** 1 - The Fold - the Breath Hall at the Vital Column's head: the lung hangs in the column, seen through railed grates from every landing; its pacers' ring sits on the deck-1 landing, Nutrient Vine beds round its foot
- **Sources:** #30 Pacemaker Bellows + #39 Breath Mill + #9 Exhalarium (one breathing organ, three products)
- **Concept:** The factory's breath. A pair of huge sacs of veined grey membrane in a cage of black ribs rises and falls in the column; six pacers recline in a ring of throne-like seats round its foot, masks on ribbed tracheal hoses, breathing with it. A factory's pumps, belts and glands must move in one rhythm or they fight, and the Hollow found no steadier clock than calm human breath: the pacers' calm and synchrony set the pace of every device (rhythm). Their breath, caught in the sacs, pressurises the pneumatic main the Throatways run on (pneuma); the spent breath, warm and wet, is blown through the vine beds and the pods swell faster - the herd's breath feeds the herd. The breath strike - all of them breaking rhythm together - is the hive's most visible collective resistance: the factory stutters, and the Cantor learns who started it.
- **Inputs:** calm, rested women (nerve grade; the Consoler's and the Murmur's calm help); water for the vine beds; power 0.02
- **Outputs:** rhythm 0..1 (the pacers' mean calm x synchrony): every device's output x(0.85 + 0.25 rhythm), belt speed, the Choir Organs' chord steadiness; a pacer's panic is a stutter (a fault chance) in the lines. pneuma 0..1 (about 0.12 a pacer): Throatway trips and the goods post (under 0.3 capsules coast to stations and Keepers walk). Vine refill x(1 + 0.12 a pacer, at most x2)
- **Slots / pose:** 6 - reclined (deep throne-seats, a breathing mask over nose and mouth on a hose, soft pulse-cuffs at the wrists)
- **Controls:** inspect: the lung's waveform and the hive's throughput multiplier, each pacer's breath and pulse, synchrony, the stutter log (what caused each), the pneuma gauge. care: ease the lung (a slower factory clock - their breath stays their own); unmask one (she breathes the hall's air). sabotage: still the lung (the masks decouple first, then three hose valves closed in order: rhythm and pneuma fall to their floors for 2 game hours - belts slow, capsules coast to stations and open). release: per pacer, lift the mask, open the cuffs. cosmetic: membrane glow, the breath-pulse hue along the ceilings.
- **Tended by:** the Cantor (chooses pacers by calm), Wrights (free a stilled lung), Keepers
- **Complexity:** medium-high
- **Boundary rework:** The mask follows her natural breath and never sets its pace or adds resistance - the lung's rhythm is their own calm and synchrony; it lifts at fear 0.6 or nausea 0.4; SpO2 floor 94 with a relief valve; sessions at most 8 game hours; the breath pulse on the ceilings stays a slow, smoothed glow.

### Deck 2 (local -26): The Sanguine Works

#### `orrery` - Haem Orrery (Morauveth-Ulm ('the turning red'))

- **Deck / hall:** 2 - The Sanguine Works - the Sanguine Hall, in a row under a catwalk beside the Harvest Frames on the belt
- **Sources:** #1 Haem Orrery + the bank of #13 Concordance
- **Concept:** The factory's flesh is half alive - glands, membranes, tendril pipes, the Lung, the Heart - and flesh needs red cells the Hollow cannot make. Three concentric rings of dark green glass tube counter-rotate over a reclined woman; her blood circles in them and separates into a red outer band and a straw-gold inner one; the packed cells are kept, the plasma and a saline wash go back into her. Red veins carry the cells through the walls to every living device - every glowing vein in the factory carries women's blood - and a bank keeps a reserve the Orchard gives back to drained donors. It competes with the Harvest Frame, the Spinneret, the Thorn's press, the Bellows and the Bloom for the same women.
- **Inputs:** a rested, fed donor (ledger: haemoglobin high, type known); salt (the saline wash); power 0.02
- **Outputs:** haem, a unit per 100 ml (58 ml a game hour, at most 290 ml a session): perfusion - a unit per four occupied flesh devices a game day keeps their output at 1.0-1.15 (0.85 without): the frames' glands, cocoons, cradles, organ pipes, vines, the Bellows, the Bloom's flasks, the Lung, the Heart; the Orchard's transfusion bank
- **Slots / pose:** 1 - reclined (35 degrees on a bone couch, a line in each inner elbow through the sleeve)
- **Controls:** inspect: her haemoglobin gauge, the bowl's volume (her blood outside her), the rings' speed, the bank and the perfusion map. care: ring governor down (the draw eases toward its floor); return the bowl (it drains back into her). sabotage: shift the counterweight (only with the bowl empty and no circuit running: the rings brake with a shriek, dead until rebalanced). release: clamp the draw, return the bowl, withdraw the lines, open the bands (an interlocked sequence). loot: a Haem Flask. cosmetic: ring tint, spoke glow.
- **Tended by:** Wrights (rebalance, restart - hive-only), Drones (flasks), Keepers, the Cantor (who donates where)
- **Complexity:** medium-high
- **Boundary rework:** Needle lines only; only the bowl's 250 ml is ever outside her, rinsed back on any stop or power loss; the draw stops at a haemoglobin floor, blood loss 0.12, consciousness 0.6 or heart rate 130, and at the session cap; only a rested, fed donor.

#### `spinneret` - Clot Spinneret (Thyssa-Kael ('the binding thread'))

- **Deck / hall:** 2 - The Sanguine Works - the Mill Gallery off the Sanguine Hall: two facing rows of four to six under a low ribbed arch
- **Sources:** #2
- **Concept:** Every repair the factory makes costs silk. A tall frame of bone like a spinning wheel: two great chitin spindles whirl with flyers orbiting at the spars' ends while her platelet-rich plasma, set by a dripping gland's broth of ichor, is spun into pink-gold fibrin thread that visibly tightens as it sets - clot-silk. Wrights spend it on faulted and broken devices, breached walls and torn tubes; the Arbour dresses wounds with it. The whirr covers low voices: the facing rows are the hive's best place to plan an escape, and the plan spreads.
- **Inputs:** a donor (ledger: platelets); ichor for the gland (20 ml a bobbin); power 0.01
- **Outputs:** clotsilk, a bobbin per 1.5 game hours (about 120 ml of platelet-rich plasma a game hour, the rest returned): repairs (a fault 1, a broken device's regrowth 2 with a bloom, a torn tube 1, a flesh wall 1), the Arbour's dressings, growth binding
- **Slots / pose:** 1 - standing (back to a curved resin board, arms low and a little out on bone spars, lines in the inner elbows)
- **Controls:** inspect: platelet gauge, thread tension, bobbins, gland drip, a bleed-watch lamp. care: draw clamp (eases); lower the spars to rest her arms; brake the spindles. sabotage: seal the gland (three bone toggles in the order of its glyph pulses: no silk until a Wright regrows it - a wrong order only gels the trough); snarl the spool. release: rinse and return, withdraw the lines, release the spars. loot: Clot-Silk Bobbins. cosmetic: thread sheen, gland glow.
- **Tended by:** Wrights (its users: re-thread, regrow, take bobbins), Drones (bobbins to the Wrights' rack), Keepers
- **Complexity:** medium
- **Boundary rework:** Draw-and-return; a 200 ml circuit rinsed back on any stop; it stops at a platelet floor so her own clotting stays safe, at any open bleed, at blood loss 0.1 or consciousness 0.7.

#### `thorn` - Fever Thorn (and its Root-Press) (Iraeth-Nai ('the kindling tree'))

- **Deck / hall:** 2 - The Sanguine Works - the Warm Gallery: a grove of trees in a warm, dim hall whose floor is veined ember-orange, the Root Hall at its far end
- **Sources:** #3 Fever Thorn + #4 Titre Press (the press is a glass bole in the trunk)
- **Concept:** The Hollow are sterile and have no immunity; every Seeker, Reaper, Pilot and Mask that walks the surface brings its sicknesses home, and the Masks' grown faces rot. The hive borrows human immunity. A trunk of black chitin twisted like a spine lowers bone branches like a slow claw and taps amber-tipped glass thorns into her upper arms through the sleeve - killed germs ground from the town-dust its units carry home; membrane leaves fan as a mild fever climbs, and the root-veins pulse ember-orange with her warmth, heating the gallery. Over days her body raises antibodies; on her peak day (the Cantor's schedule) she is brought back and the root-press in the trunk's glass bole draws her plasma through coral fronds that turn from grey to gold as they load, and returns the rest. Eluted, it is serum: black vials a unit takes before going out. Missions bring home town-dust, dust becomes doses, doses titre, titre serum, serum sends missions out - a loop of days only the Cantor's planning keeps full.
- **Inputs:** towndust (units home from towns; the Carousel's drops from newcomers); a healthy captive (no fever, plasma deficit low); power 0.01 (0.025 while pressing)
- **Outputs:** med.titre (a first dose to 0.5 peaking on game day 5, a booster to 0.9 on day 3, falling 0.05 a game day after); serum, 3 x titre doses a press session (3 game hours): a dosed unit stays well on the surface, an undosed one comes home blighted (mends x0.5 for a game day, drinking more ichor) and a Mask's face wears x1.5; fever heat (60-120 W a tree) into the Warm Gallery (the Root Bloom's flasks and the gallery's processes grow faster)
- **Slots / pose:** 1 - reclined (in a chair grown from the trunk under the canopy; a line in the inner elbow on press days)
- **Controls:** inspect: a 36-40 C dial, the predicted titre curve and peak day, the serum stock, who is primed. care: fan the canopy (it cools her); a gall of ease (an antipyretic sap: -1 C); skip her dose; press flow down. sabotage: bind the thorns (branch latch, bone pin, lock glyph: no doses until a Wright unbinds them); drain the thorns (the antigen spoiled); flood the column (the session's serum to the drain - nothing to her). release: return the plasma, withdraw the line, unbind (over 38.5 C the panel warns: carry her). loot: Serum Vials. cosmetic: root ember hue, leaf glow.
- **Tended by:** the Cantor (schedules doses, boosters and the press on the peak day), Seekers, Reapers, Pilots and Masks (bring town-dust, take doses), Wrights (refill the thorns, elute), Drones (vials)
- **Complexity:** medium-high
- **Boundary rework:** A needle through the sleeve only; the fever mild and bounded (ceiling 38.5 C: above 38.0 the leaves fan cool air over her - air, never water - and the gall's sap acts at 38.3); the induced fever runs only while she is in the Thorn's session and ends on every way out (she cools to the hall's band within a game hour); no sweat and no damp tint is ever drawn on her; one dose per 3 game days, at most three a course; any reaction stops it at once and bars her (no weals, no mark); the press is draw-and-return (at most 1.5 plasma volumes a session) and never runs on the day of a frame or Orrery draw.

#### `bellows` - Ichor Bellows (Uloura-Seth ('the breathing sleeves'))

- **Deck / hall:** 2 - The Sanguine Works - the Lower Ward off the Sanguine Hall, beside the aliens' Mending Hall (rest niches): rows of six to ten beds head to head
- **Sources:** #7 (the Lymph Bellows, reworked and renamed)
- **Concept:** The Hollow mend in a bath of ichor - the clear fraction of human plasma, carrying a trace of lumen. Rows of women lie on open ribbed beds while segmented sleeves of dark membrane over bone hoops - like huge ribbed caterpillars - breathe in slow travelling waves from wrist to shoulder and from ankle to knee, over the clothes; a single fine line in the inner elbow draws plasma that a membrane filters into ichor, the rest returned, and glinting droplets race up hair-fine capillaries into a crown of faintly green flasks at the bed's head. Rows of beds pulsing out of step: a hall that breathes. The aliens' own healing, the Spinneret's gland, the Bloom's flasks and the Arbour's resin drink it; a wounded alien mends more slowly while ichor is short, and the hive's ichor target never rises with its wounds - fighting the Hollow never draws more from the women.
- **Inputs:** a donor (plasma deficit low); cistern water (a drip at her lips gives back what the draw takes); power 0.005
- **Outputs:** ichor about 35 ml a game hour (at most 300 ml a session): the aliens' rest niches mend x1.6 while it lasts (10 ml a mend-hour), the Spinneret's gland, the Bloom's flasks, the Arbour's resin; raw lumen +1 per 150 ml
- **Slots / pose:** 1 - lying (supine, a bolster under the knees, arms and lower legs in the sleeves over her clothes)
- **Controls:** inspect: ichor drawn, thirst, plasma, four limb-pressure gauges, blood pressure, wave rate, flask levels. care: pressure governor (down only); slow the sleeves; return the last draw. sabotage: puncture the ichor tank; back-flush (only with the line withdrawn: the flasks burst). release: open the bleed valve, wait for the bladder to empty, open the four limb latches. loot: Ichor Vials (a poultice: a wound heals faster). cosmetic: sleeve and flask glow.
- **Tended by:** Drones (flasks to the niches), Keepers, Wrights; wounded units at the niches
- **Complexity:** medium
- **Boundary rework:** No lymph cannula and no needle fields: one fine needle line in the inner elbow draws plasma that is filtered and returned; the sleeves press only over the clothes and are capped; thirst 0.7, a plasma floor or blood pressure under 95 stops it; renamed from 'Lymph Bellows'.

#### `bloom` - Root Bloom (Oruiranx-Arath ('the root of the hive'))

- **Deck / hall:** 2 - The Sanguine Works - the Root Hall at the far end of the Warm Gallery, where the hive grows (growth alcoves branch from here and from every deck)
- **Sources:** #12 (renamed from 'Marrow Bloom' and reworked)
- **Concept:** The hive is grown, not built - its devices, walls and organs - and growth needs living stem cells the Hollow cannot make. A tonic pricked into her upper arm through the sleeve moves stem cells into her blood over two game days (a dull ache, eased); then she lies four hours in a trough-bed of bone ribs like an opened ribcage while a slow apheresis gathers them into five hanging flasks of living glass, veined red and green, where white coral tissue branches. Three ripe flasks and a Wright grows a new device into a reserved alcove over a game day - what grows is the Cantor's choice from the Lathe's plans and its shortages; one flask regrows a broken device. The factory grows out of its captives' blood, and she can see what will grow next.
- **Inputs:** a mobilised donor (ledger: marrow readiness; plasma deficit low, no fever); ichor (flask broth, 60 ml a cycle); heat; power 0.02
- **Outputs:** bloom, 1 a cycle (2 game days mobilising + 4 hours collecting): growth (3 bloom + 6 chitin plates + 2 neural silk + a gem or geode core = a new device in a reserved alcove), regrowth of a broken device (1 bloom + 2 clot-silk), a dead gland regrown (the Spinneret's, the frame's)
- **Slots / pose:** 1 - lying (supine in the trough-bed, a line in each inner elbow)
- **Controls:** inspect: the mobilisation curve, yield, bone ache, temperature, the five flasks' growth, the growth plan ('next: a second Haem Orrery, west hall'). care: draw clamp; ease the ache (analgesic vapour); cancel the collection (the cycle wasted, she is spared it). sabotage: wither a flask (growth set back); chill the flasks (the bloom dies and the draw stops). release: return, withdraw, release. loot: a ripe Bloom Flask (valuable). cosmetic: flask glow, coral tint.
- **Tended by:** Wrights (cut down flasks, grow devices), the Cantor (chooses what grows), Keepers
- **Complexity:** high
- **Boundary rework:** Blood collection only - no puncture of the bone; the tonic is a needle prick through the sleeve; the bone ache bounded and eased; an ache under the left ribs stops it and bars her; never two cycles within 20 game days, at most three; renamed so nothing suggests extraction from the bone.

#### `orchard` - Replenishment Orchard (Kaeul-Nai ('the refilling grove'))

- **Deck / hall:** 2 - The Sanguine Works - the Recovery Wing beside the Hush Cradles, by its Throatway station
- **Sources:** #51 Replenishment Orchard + #13 Concordance (as transfusion from the haem bank)
- **Concept:** Feeding and refilling by vein. Captives refuse the vine's gel until hunger wins; donors off the frames and the Orrery, workers off long shifts and the sick run dry and cold - and starving, dry stock is damaged stock. A tree of twisted vertebrae arches over six reclined couches, each branch hanging a swollen translucent fruit of grey broth with an amber sediment of salt that drips through a glass chamber into a fine line in her inner forearm, while a peristaltic swell climbs the trunk as the conduit pushes gel up. A drained donor also gets a type-matched transfusion from the haem bank, so she can give again in half the time. Grimly caring, and social: six women facing in, talking across the ring. With the cradles and the Somnarium its couches set how fast the whole blood line turns, and the vital floor's releases land here first.
- **Inputs:** gel 0.05 pod a game hour a couch (vines, Palate); salt (saline); cistern water; haem 1 unit a transfusion; warmth (the heat main); power 0.005
- **Outputs:** hunger and thirst brought to about 0.2; starvation and dehydration harm healed x3; temperature held at 36.6 or more; plasma deficit recovering x2 (x4 with a transfusion); faster frame and Orrery turnaround; the feeding path for unfed labour (the vital floor sends spent workers here)
- **Slots / pose:** 6 - reclined (30 degrees in a couch, forearms in soft cuffs, a fine line in the inner forearm)
- **Controls:** inspect: the ring - per couch a drip gauge, ml against the cap, hunger, thirst, temperature, plasma deficit. care: open a drip to full; warm (up to 36.9 only); return fluids (a transfusion while haem is banked). release: close the valve, ease the line out (it seals), open the cuffs. loot: a Drip Flask from the rack (food and water for a weak captive on the way out); salt. cosmetic: fruit glow, trunk veins.
- **Tended by:** Keepers (bring and take), Drones (gel and salt), the Cantor
- **Complexity:** medium
- **Boundary rework:** A needle line only; transfusion only to a matched type and never past her full volume; the line seals if she pulls it and the bruise fades within 2 game hours; the couch never above 38 C; no player verb slows her recovery or keeps her longer.

#### `arbour` - Mending Arbour (Thovaul-Ulm ('the knitting lattice'))

- **Deck / hall:** 2 - The Sanguine Works - the Recovery Wing, the Mending Row (alcoves along a ward)
- **Sources:** #56 Mending Arbour + #70 Physic Table (the healer's place)
- **Concept:** A broken arm cannot work a loom. The cocoons' leached bones break, recaptured women are lashed, stock falls in the halls. An arbour grown from a ribcage arches over a sloped board; from it hang five or six jointed fingers of bone on tendons - a surgeon's hands made of finger-bones - that set a break and close an external splint cage of glowing amber callus-resin (geode dust set with ichor), dress wounds with clot-silk and stolen bandages, and feed the bone. At its side a captive with healing skill stands at the board: the lattice watches her hands, her care mends faster, and the hive learns medicine - the one place where one captive tends another. It closes the Lithic Cocoon's loop (the cocoon leaches bone; its geodes mend it) and returns broken workers to the halls: gentle machine hands mending a woman so she can be used again.
- **Inputs:** geodes (one a fracture, ground to dust); clotsilk (one a dressing) and stolen medicine (bandages, salves - routed by the Lexicon Well); ichor (the resin); heat (the resin's cure); power 0.005
- **Outputs:** a fracture set at once and knit to 80% in about 6 game hours; bleeding -80%, infect -0.08 a game hour; bone +0.02 a game hour; study.medicine with a healer (the Arbour and the Hush Cradles mend better); mended workers back to the looms, the wheel and the oars
- **Slots / pose:** 2 - reclined (the patient on a sloped board, head raised 20 degrees, the injured limb in the cage); working at a station (the healer, standing at the board)
- **Controls:** inspect: a bone-lantern chart of her (breaks bright with knit progress, wounds dark with infection), the healer's skill. care: guide the set (two dials line the rings up with the break: a good alignment halves the pain spike, a poor one is merely no faster); ease pain with a draught from the vaults; warm; ease the cage. release: loosen the bands, lift the fingers clear, open the cage (the splint goes with her; an unknit limb is flagged: escort her); free the healer. loot: a splint (the existing item), clot-silk dressings. cosmetic: resin glow.
- **Tended by:** Keepers (bring the injured), Wrights (resin), Drones (dressings from the vaults), the Cantor (routes healers)
- **Complexity:** medium
- **Boundary rework:** External splints and dressings only - nothing cuts, nothing is set into the body; limbs only, never the chest or hips (ribs get rest and back support); sedation never above 0.3; cage pressure capped; the healer's place can only heal.

#### `inmost` - Inmost Heart (Ithouveth-Ohm ('the heart within the heart'))

- **Deck / hall:** 2 - The Sanguine Works - the middle of the Vital Column: a heart of flesh about 6 wide and 7 high in the column, its bulk dropping into deck 3; railed landings on decks 2 and 3 look into it; its conduits run up to the Lung and down to the engine halls
- **Sources:** #78 Inmost Heart + #37 Systole Bank (the beat moves the heat main), reworked
- **Concept:** The hive's great heart pumps warm amber sap through every wall - the heat main that carries the engine deck's waste heat up to every process - and it beats with a woman's pulse. She reclines on a rigid ribbed bone couch at the root of its inner chamber - a chamber that reads as a heart's, with valves, chordae drawn taut like cables and trabecular ribs, and nothing closing round her; outside, glistening red-black flesh bound in chitin bands and veined with green arteries contracts at her pulse, bulges travel along the conduits through the decks, and the beat is heard on every deck, louder toward the centre. Through its beat her state becomes the hive's: a steady, calm pulse pumps strongest (warm processes) and makes a slow, patient hive; fear makes the beat flutter - less heat delivered - and the whole hive quick and sharp-eared. So the hive's interest is her rest: she is the best-kept woman in the factory. Holding calm on purpose when the alarm sounds is resistance that slows every unit. The Cantor rotates her by a handover (the heart idles on its own beat for a minute); lifted out without one, the heart stops: every unit freezes for a few seconds, then the hive stumbles until a new heart beats - and a new woman is seated only when one passes the full gate (rested, fed, warm, nerve 0.5, held two days); meanwhile the comfort lamps keep the wards warm.
- **Inputs:** one rested captive (nerve grade); warmth; the engine deck's waste heat; power 0.02
- **Outputs:** flow 0..1 (her beat's steadiness: full at a calm 55-90 bpm, falling with fear and flutter): heat delivered to each deck's processes = heat made x min(1, flow/need) - Lithic Cocoons, the Skin Vat, rest niches, vines, the Bloom's flasks, the Arbour's resin, the Orchard's couches, the Lavage's warm arches, the Shelf Wards' floor lamps, the Consolers' effigies, the Somnarium; temper 0..1 (her alertness, which follows the alarm she hears, smoothed): every caste's decision interval x(1.2 - 0.4 temper), hearing +20% x temper; a lumen tap
- **Slots / pose:** 1 - reclined (on a ribbed bone couch at the chamber's root, arms at her sides, wrists in soft pulse-cuffs that only read her pulse)
- **Controls:** inspect: her vitals, the temper gauge with what it is doing ('Sentinels hear at...', 'units decide every...'), flow, the heat-main schematic (engine halls, heart, each deck's processes). care: speak to her (a fixed set of phrases: she holds calm more easily); warm the chamber. sabotage: bleed the main (open the air cock, wait for the sap to froth, close it: flow 0.2 for two game hours, the processes cool). release: 'Lift her out of the heart' (3 s; the heart-shock follows - plan a mass rescue round it). loot: tap the conduit (a lumen cell). cosmetic: artery glow, beat volume.
- **Tended by:** the Cantor (chooses her; guards the column when the alarm is high), Wrights (bleed the main back, restart the muscle), Keepers (keep her rested, fed and warm)
- **Complexity:** high
- **Boundary rework:** No quickening: nothing is shown or done to frighten her - the hive gains most when she is calm, so its interest is her rest; she rests on a rigid bone couch and nothing closes round her (no sac, no sling); the Systole Bank's limb cuffs are dropped; sessions at most 12 game hours, ended by a handover; the heart-shock is bounded (seconds of freeze, an hour of slower decisions) and touches no captive.

#### `lattice` - Reckoning Lattice (Kaeyrek-Tesh ('the ring that counts'))

- **Deck / hall:** 2 - The Sanguine Works - the Choir Crown: the Cognition Vault off the Cantor's dais (the Nexus), a round room 9 across and 6 high
- **Sources:** #21
- **Concept:** The Cantor's will is slow and narrow; human minds are fast guessers. Six women sit on tall bone thrones in a ring, the thrones' backs curving inward overhead like the fingers of a closing hand, fine filaments resting on their hair; between the fingertips a sphere of light-glyphs turns through the hive's sums - when a town's watch is thinnest, which road is empty at dusk, how far the ship can fly on what it holds. Their consensus sharpens every mission; their quiet collusion (agreeing on wrong answers) saves people outside, at the risk of the hive's cross-check. It is the first reader of the places the Memory Loom drew out of captives.
- **Inputs:** six minds (mind grade); what the hive knows (known towns, known_places, sightings, the alarm, the town watch's alerts, the serum and charge stocks); power 0.03
- **Outputs:** study.reckon 0..1 (+0.05 a mind-game-hour of consensus, decays 0.2 a game day): raid odds x(1 + 0.5 reckon), lure odds x(1 + 0.3 reckon), a Reaper's stalk set on the darkest stretch, a launch at the sleepiest hour; collusion yields false sums (missions misfire)
- **Slots / pose:** 6 - seated (upright on thrones facing inward, wrists in soft cuffs, a frost-fine filament net resting on the hair)
- **Controls:** inspect: the ring diagram (each mind's contribution and strain, a falsifier's jitter on her thread), the current sum in plain words ('Next taking: Eastford, the mill road, two hours after dusk'), consensus - knowledge the player can carry to the town. care: pause the ring; lift the filaments for a rest; ease a seat (one mind drops out gently). sabotage: inject a false sum (open the housing, turn three glyph rings, close: the next mission miscalculates and fails - never redirected at anyone else). release: per throne, lift the filaments, open the cuffs. cosmetic: sphere hue.
- **Tended by:** the Cantor (reads the sums), Wrights, Keepers
- **Complexity:** medium
- **Boundary rework:** Not a Thrall Crown - no commands and no pulses; the filaments rest on the hair; sessions at most 4 game hours; a mind drops out at energy 0.15 or head pain 0.4; headache bounded.

#### `murmur` - Murmur Conduit (Arehhl-Iru ('the soft throat'))

- **Deck / hall:** 2 - The Sanguine Works - the Choir Crown: an alcove off the Cantor's dais; speaking-veins run along the walls to the holding halls of every deck (the Shelf Wards, the pens, the Sanguine Hall, the labour halls)
- **Sources:** #31
- **Concept:** Panic is waste: a frightened donor draws poorly, a frightened voice breaks the chord, a frightened pacer stutters, a frightened ward knocks. Frightened women calm to a calm woman's voice, never to the Hollow's. A soother sits in a narrow alcove in a speaking cowl of thin ribbed membrane open at her face, a bone horn before her mouth, and repeats soft words from the hive's script; the veins carry her voice into the halls. What she says is hers: the script, or hope slipped into it - a name, a rumour of a rescuer, where the lock is - and the hive notices only that the halls do not calm as they should. Her kindness to the frightened is what the hive harvests; her courage is what it cannot.
- **Inputs:** a calm captive (nerve and voice grade); power 0.005
- **Outputs:** calm per deck (each listener's fear -0.02 a phrase, one every 6-10 clock s; panic modes a third less likely; fewer struggles, stutters and faults) or hope (her will 'hope': hope rises in the halls, calm less); her halls' disquiet falls
- **Slots / pose:** 1 - seated (in the alcove, a speaking cowl open at the face, wrists resting in soft cuffs)
- **Controls:** inspect: what she says now, each hall's calm, the script. care: water; rest her voice. sabotage: cut a vein (that hall hears nothing). release: open the cuffs, lift the cowl. cosmetic: vein glow.
- **Tended by:** Keepers; the Cantor (reads calm; replaces a soother whose halls stay restless)
- **Complexity:** medium
- **Boundary rework:** Voice only, nothing on the body; sessions at most 3 game hours (a hoarseness floor); she may stay silent (the Cantor only replaces her); whether the player may speak through it is decided later (a fixed list of phrases if so).

### Deck 3 (local -37): The Engine Deck

#### `galvanic` - Galvanic String (Khaessa-Iru ('the strung'))

- **Deck / hall:** 3 - The Engine Deck - the Coil Hall beside the Lumen Dynamos and the power trunk; a string of eight along each wall
- **Sources:** #34
- **Concept:** Baseload power beside the walking wheel. Each seated woman is a cell: her sleeved forearms rest on warm membrane cushions of sealed brine-gel and her palms on resin plates that draw the faint potential of her nerves through lumen-doped coils, and eight cells are wired in series - the voltage adds, the weakest cell sets the current, one open cell drops the string. Braided black nerve-cables carry a running light cell to cell to a man-high voltaic pile of bone and glass discs crawling with green arcs; when a cell opens the light stops dead and drains away. Eight lives bound together: the weakest woman carries the blame and the care of all eight, the string's women learn to share out the effort - solidarity the panel shows - and it is a natural quiet-rescue puzzle (bridge, then free).
- **Inputs:** eight captives (stamina grade); salt and cistern water (the cushions' sealed brine-gel, topped up by Wrights); charge (a restart after the string is opened)
- **Outputs:** power 0.075 x closed cells x the weakest cell's quality (a fresh string about 0.6, as much as 1.7 dynamo walkers); surplus charges lumen cells in the pile (the hive's battery); waste heat to the heat main
- **Slots / pose:** 8 - seated (upright on a bone stool inside a ribbed half-shell, sleeved forearms resting on the sealed gel cushions, palms on ribbed plates under soft straps)
- **Controls:** inspect: the series diagram (each cell's quality, drain, brine, a contact light), voltage, current, the power it gives against the hive's need, the pile. care: warm the cushions; bridge her cell (open the bypass, lay a metal item or a chitin plate across, close: she is no longer drawn on and the string stays closed - no alarm), then lift her hands. sabotage: open the string (the master knife-switch: all eight stop, the pile spends itself harmlessly into its own rod, power falls). release: bridge, lift her hands, unstrap. loot: tap the pile (lumen cells; the draw on the women never rises). cosmetic: cable glow, arc colour.
- **Tended by:** Wrights (bridge, restart, the pile), Keepers (rotation), the Cantor (staffs it on power shortfalls)
- **Complexity:** medium-high
- **Boundary rework:** The current through her is imperceptible; the draw tapers above drain 0.5 and at 0.7 her cell shunts itself (the string runs at seven-eighths rather than pressing on the others); the brine-gel is sealed in warm membrane cushions (capped) under her sleeved forearms: her sleeves stay dry.

#### `stepmill` - Endless Stair (Voira-Esk ('the climb without end'))

- **Deck / hall:** 3 - The Engine Deck - the Mill Hall at the foot of the line shaft, which rises through the Vital Column to every deck
- **Sources:** #41
- **Concept:** The prison treadwheel made Hollow. A long horizontal drum of paddle-steps turns as crowned women climb it in narrow partitioned stalls - they hear but cannot see each other - hands on a bone rail; its axle is the factory's line shaft, rising through the column to every deck: it turns the belts that carry goods to the gullets, the Grading Carousel's wheel, the Drover's boom, the Lavage floor and the Spark Gallery's belt. When the climbers stop, the factory's mechanical motion stops with them, and a cascade begins (the Cantor pulls rowers to the stair and the doors go slack).
- **Inputs:** six crowned climbers (stamina x tone grade); crowns; power 0.005
- **Outputs:** torque 0..1 (about 0.15 a climber): belts 0.4-1.4 blocks a second (under 0.3 they stop and Drones carry by hand), the Carousel (hand-turned under 0.3), the Ring, the Lavage floor, the Spark belt; waste heat
- **Slots / pose:** 6 - walking (climbing in place on the paddle-steps in a stall, hands on the rail in soft loops)
- **Controls:** inspect: each climber's energy and strain, the torque map (what each deck's machines get). care: slow the drum; stop a stall (she stands on a still step). sabotage: jam the drum (it brakes smoothly to a stop). release: stop her stall, prise the crown off, open the stall. loot: her inert Thrall Crown. cosmetic: drum light.
- **Tended by:** Keepers (crowned gangs), Wrights (unjam - hive-only), the Cantor
- **Complexity:** medium
- **Boundary rework:** Crowned like the wheel and the loom; the pace held to her energy (her stall stops at the energy floor); a jam brakes smoothly so nobody stumbles; the shift ends at strain 0.55; fed (the vine, the Orchard) and slept (the Somnarium) by the vital floor.

#### `galley` - Galley (Kaeirax-Rau ('the rowing dark'))

- **Deck / hall:** 3 - The Engine Deck - the Galley Hall (about 16x7, a hull turned inside out); the sap main leaves it for every deck
- **Sources:** #43
- **Concept:** The Hollow's hydraulics - the seal-doors' rams, the Shelf Wards' grille lifts, the Throatway irises - run on sap pressure. Two banks of crowned women row bone oars through flesh gaskets into a central keel where a crankshaft drives bulbous sap pumps, a membrane drum booming the stroke in time with the Lung's rhythm, amber sap surging in clear pipes overhead. They row in the dark to hold their own prison shut - and when they slow, the doors go slack.
- **Inputs:** eight crowned rowers (stamina x tone grade); crowns; power 0.005
- **Outputs:** sap 0..1 (about 0.11 a rower): at 0.5 or more the seal-doors hold locked; under 0.25 a door's rams go slack and it can be forced (a way through); grilles and irises move; waste heat
- **Slots / pose:** 8 - working at a station (seated rowing on bone benches in two rows facing aft, hands on the oar in soft loops)
- **Controls:** inspect: the sap gauge with the doors-hold line, the stroke rate, each rower's energy, strain and crown grip, what the main holds. care: ship her oar (she rests); slow the stroke. sabotage: open the relief valve (crack a turn, wait for the hiss to steady, open fully: sap 0.2 - the doors can be forced while it stays down); uncouple the crank (the oars swing free). release: ship the oar, prise the crown off, slip the loops. loot: her inert Thrall Crown. cosmetic: drum glow, sap hue.
- **Tended by:** Keepers (crowned gangs), Wrights (valve, crank), Sentinels (answer slack doors), the Cantor (staffs it when the alarm is high: the doors must hold)
- **Complexity:** medium
- **Boundary rework:** Crowned like the wheel; the stroke paced to her energy - at energy 0.08 she slumps and the oar unships itself; an uncoupled crank is never pulled; the shift ends at strain 0.55; soft loops.

#### `yoke` - Twin Yoke (Eshoul-Kael ('the two who lift'))

- **Deck / hall:** 3 - The Engine Deck - the Well Hall over the aquifer (wet green-lit walls, cisterns of translucent bladders); the water main rises through the column
- **Sources:** #44
- **Concept:** The factory's water. A rocking beam 12 blocks long of black bone on a pivot like an animal's skull, a woman at each end with a yoke-bar curved like a jawbone across her shoulders: as one steps down the other rises, and the pivot drives the well's piston into the cisterns. No crown: the hive pairs women by what it knows of their bonds (kin, friends from one town - the Memory Loom's profiles), because pairs who care lift most, and its lever is the bond itself - a defiant pair is parted. When one tires the other may carry for both; both may rest; both may defy. The most sentient machine in the factory: it runs on two women's care for each other.
- **Inputs:** two captives paired by bond (target_ok at pairing; tone); no power
- **Outputs:** water +0.15 a game hour a beam into the cisterns: a drinking reserve no shortfall reaches, and above it the processes (vines, Orchard, the Galvanic cushions' brine-gel, the Bellows' drip, the Shelf spouts, the Lung's vine beds, the Palate's rinse); waste heat
- **Slots / pose:** 2 - standing (at the beam's ends, the yoke-bar across the shoulders, hands on its grips in soft loops, stepping in place, facing each other)
- **Controls:** inspect: the stroke rate, the cisterns and the reserve line, both women's energy, strain and fear, the bond between them, who is carrying. care: ease the bias (lighter for both); lock the beam level (both rest); draw water (a drink for her). sabotage: foul the check valve (the pump lifts nothing; the reserve stays). release: unyoke one (the beam locks level first so the other never carries alone); release both. cosmetic: cistern glow.
- **Tended by:** Keepers (pair them; part a defiant pair), Wrights (the valve), Drones (water carried by hand when it fails), the Cantor (staffs it below cistern 0.4)
- **Complexity:** medium
- **Boundary rework:** No crown - the choice to carry, rest or defy is theirs; the beam locks level when either one's energy falls under 0.1; water always at hand; sessions at most 8 game hours; bonds are kinship and friendship only; every pairing through target_ok.

#### `palate` - Palate (Ulehhssa-Oss ('the tasting fold'))

- **Deck / hall:** 3 - The Engine Deck - the Gut Hall at the Vital Column's foot: a great coiled gut of translucent flesh-resin loops along the deck under the food chute, with tasting folds at intervals
- **Sources:** #80
- **Concept:** At the bottom of the factory the hive digests what it gathers - food taken from pockets, grain from raided carts, the vaults' spoilage - into the grey-green gel of its vines, peristaltic bulges rolling a glowing slurry along the loops. It does not know what people can stomach, so it asks: a woman seated in a fold of the gut tastes each batch from a bone cup on a jointed arm (a spoonful she may refuse) and her face teaches the recipe. Then it learns to make the gel taste of her home - her mother's bread - so the herd stops refusing: comfort used as conditioning. The gut's crust is salt.
- **Inputs:** food items (routed by the Lexicon Well, carried by Drones and food capsules); a taster (a cook, baker or farmer teaches fastest; Mirror Hands' cooking pattern helps); cistern water; power 0.005
- **Outputs:** gel (digested food refills every vine's pods); gel_q (the pens' and niches' refusal ends sooner, each portion eases hunger more); home[town] gel (hush +0.02 a meal for that town's captives); salt (the gut's crust: the Galvanic cushions' sealed brine-gel, the conduits' brine, the Orchard's saline, the Orrery's wash)
- **Slots / pose:** 1 - reclined (in a chair grown into the gut wall, head back on a rest, forearms in shallow troughs with loose cuffs)
- **Controls:** inspect: the recipe as flavour notes, gel quality, home flavour by town, her nausea and hunger, the batch queue. care: withdraw the cup; rinse (water); feed the gut (drop your own food in: better gel for every captive). sabotage: sour the homecoming (a valve sequence on the crop: the home flavour and its hush stop; nutrition unchanged). release: lift the cup, open the cuffs. loot: a portion of gel, or 'Gel of <town>' (proof to her family that she lives); salt. cosmetic: gut glow.
- **Tended by:** Drones (feed the gut from the vaults and gullets), Wrights, Keepers
- **Complexity:** medium
- **Boundary rework:** She may refuse every batch and can always turn her head away; the cup withdraws above nausea 0.4 - never retching; no carrion; the home flavour's hush fades after release.

#### `somnarium` - Somnarium (Morahnn-Ithe ('the shut eye'))

- **Deck / hall:** 3 - The Engine Deck - the Night Ward beside the engine halls (rows of four under one canopy)
- **Sources:** #53
- **Concept:** The engine halls run day and night, and their workers need sleep, not the cradle's drugged hush. Under a canopy of glass filaments pulsing slowly at sleep rhythm, workers off the stair, the oars, the beam, the string and the wheel lie in rows and sleep deep and natural, and are woken gently on the hive's own clock - three shifts of eight game hours - into the Cantor's staffing. The shift change is the factory's visible heartbeat: Keepers and the Carillon's 'to sleep' and 'to work' move whole shifts at once.
- **Inputs:** spent workers; warmth; power 0.005
- **Outputs:** energy +0.3 a game hour, stamina to 1, strain recovering x2, stress -0.04 a game hour; hive.shift (the clock the staffing and the Carillon read)
- **Slots / pose:** 4 - lying (supine, arms at her sides, light membrane bands over the shins and upper arms, the head in a cushioned rest)
- **Controls:** inspect: sleep stage, energy and strain, the shift clock. care: dim the canopy; warm. sabotage: cut the shift clock (staffing falls back to orders only). release: wake her gently, lift the bands. cosmetic: canopy colour.
- **Tended by:** Keepers, the Cantor (the shift clock)
- **Complexity:** medium
- **Boundary rework:** No sedation - natural sleep, woken gently; no verb lengthens her stay.

#### `mindseye` - Mind's-Eye Lathe (Vesisk-Ithe ('the slate that imagines for us'))

- **Deck / hall:** 3 - The Engine Deck - the Wrights' Studio off the Loom Hall, beside the crown racks
- **Sources:** #29
- **Concept:** The Hollow cannot imagine - they grow only what they have grown before. A woman reclines facing a tall slab of pale, clouded resin where fragments of an alien machine glow - the device the Cantor names as its bottleneck; what her mind completes, fine filament whiskers resting at her temples draw out as glowing lines that creep across the slab. Upgrades, the Wrights' speed and the growth plans (which kind grows into which reserved alcove) are designed by captives - and a designer's quiet flaw, built into the plan on purpose, is slow-burning sabotage that surfaces days later as a fault. Stolen tools from the vaults sit on its reference shelf; each wears out a design.
- **Inputs:** a curious or clever mind (mind grade; a craftswoman's skill helps); the bottleneck the Cantor names from its shortages; stolen tools (from the Lexicon Well; one worn a design); power 0.02
- **Outputs:** designs (+0.15 a game hour; 1.0 a design): an upgrade at the bottleneck device (+10%), a growth plan (a kind and a reserved alcove for the Root Bloom's growth), Wrights' repairs x1.3; a flaw (her will 'flaw') becomes a later fault in the upgraded or grown device
- **Slots / pose:** 1 - reclined (30 degrees in a tall chair facing the slab, wrists in soft cuffs on the armrests)
- **Controls:** inspect: the design in progress, the growth queue, which devices carry her designs. care: rest (the slab dims). sabotage: smear the slate (the design lost). release: lift the whiskers, open the cuffs. loot: a Design Slate (the hive's plan of its halls: reveals the deck plan on the map). cosmetic: slate glow.
- **Tended by:** Wrights (apply designs, grow devices), the Cantor (names the bottleneck)
- **Complexity:** high
- **Boundary rework:** The whiskers rest on the skin at the temples, never piercing; sessions at most 3 game hours; headache bounded.

#### `mirrorhands` - Mirror Hands (Thaesk-Venn ('the kept hands'))

- **Deck / hall:** 3 - The Engine Deck - the Atelier of Hands, behind a wall of dark glass at the Loom Hall (she sees the looms; the loom workers see her)
- **Sources:** #69
- **Concept:** The hive copies human skill. A woman good at a trade - weaving, carving, kneading, stitching, setting bones, playing strings - performs it on nothing while long glass sleeves lined with fine filaments record every motion of her hands. The pattern goes into the hive's library, and every Labor Loom moves its crowned workers' hands with it: the factory's parts grow finer and faster with each craft it takes. The purest image of the human farm - a person's craft drawn out of her hands and installed in the machine - and her quiet errors become flaws in the looms' work.
- **Inputs:** a skilled captive (the Memory Loom's reading of her trade; the ledger); power 0.01
- **Outputs:** hands[skill] library (+0.25 a game hour x fidelity, fidelity = 1 - 0.8 x her will to spoil): the looms +30% x crafting and a fine plate at 0.1 x crafting; medicine for the Arbour and the Hush Cradles; cooking for the Palate's recipe; a spoiled pattern makes flawed parts
- **Slots / pose:** 1 - working at a station (seated on a bone bench, forearms forward into the glass recording sleeves)
- **Controls:** inspect: the library, what it has taken from her, which looms use it. care: rest her hands; warm the sleeves. sabotage: scramble the spool (the last hour's pattern lost). release: draw the sleeves back, free her. loot: a Hand-Pattern Spool (valuable). cosmetic: sleeve glow.
- **Tended by:** Wrights (install patterns in the looms), the Cantor (picks the skilled)
- **Complexity:** medium
- **Boundary rework:** The sleeves lie over her own sleeves; nothing pierces or grips; sessions at most 3 game hours (a hand-strain floor).

### Every deck

#### `throatway` - Throatways (Kheissa-Tesh ('the swallowing ways'))

- **Deck / hall:** every deck (listed on deck 1) - Every deck. The Spine: a lined 3x3 shaft from the Surface Lock beside the Maw's hood down through every deck in the Vital Column's wall; a station at each deck's hub (the Fold station on deck 1) and at each wing's head (4/6/8 by size); tubes run along each deck's Long Throat
- **Sources:** #57 Throatways + the goods post of #39 Breath Mill (its pressure comes from the Choir Lung)
- **Concept:** The factory's circulation and the backbone of Keeper throughput. Translucent tubes of ribbed resin two blocks wide run along the walls and down the Spine like enormous tracheae, ringed with cartilage bands; a capsule - an opaque, padded, ribbed car with a sliding side hatch, holding one seated woman or a crate of goods - is swallowed along them by peristalsis, a bulge racing down the tube as the bands contract, an iris of chitin plates dilating at each station. Keepers choose by path cost: an order to another deck, or more than about 40 blocks' walk, becomes a walk to a station, a capsule (5-20 clock s), a handoff at the far station (that deck's Keeper, or the Carillon for the hushed) and a walk to the device. Every deck's gullet sends its goods to the Vault Hall in goods capsules, so Drones never climb. The blindness is the point: she learns no way out. Without pressure the capsules coast to the nearest station and open, and the Keepers walk.
- **Inputs:** pneuma 0.02 a trip (the Choir Lung); sap for the irises (the Galley); chitin plates (capsule repairs); power 0.002 a station
- **Outputs:** people and goods moved between decks and wings in 5-20 clock s (stats.trips); Keeper-hours saved (an inter-deck order becomes two short legs); the Vault Hall filled from every deck's gullet; out of the world an order completes after its legs' time, so the watched and the unwatched hive agree
- **Slots / pose:** 1 - seated (upright on the capsule's padded seat, knees up, hands on her knees or the grab rail; she steps out dizzy through the side hatch; a station holds one docked capsule)
- **Controls:** inspect: the switchboard at every station - a live map of the decks with tubes, stations and capsules as moving lights (amber a captive: who; green goods), the pressure gauge. sabotage: bleed the line (every capsule coasts to its nearest station and opens); lock out a station (three valve wheels turned in the order of the glyphs over the iris: it refuses the hive's capsules for two game hours). release: reroute a captive's capsule to the Surface Lock or to this station; 'Open the hatch' of a docked capsule (equalise, then slide the side hatch open). loot: a goods capsule bound for the vaults (gems, parts, vials). cosmetic: tube and iris glow. Whether the player may ride an empty capsule is decided later.
- **Tended by:** Keepers (send and meet), Drones (goods capsules), Wrights (stations, irises, stuck capsules)
- **Complexity:** high
- **Boundary rework:** An opaque car, never a translucent shell or a pod: she sits upright, knees up, and steps out through the side hatch - nothing splits or opens round her. No launch unsealed, nor while her nausea is over 0.5, nor before the far deck's Keeper is reserved; trips spaced; fail-open on any pressure loss (a capsule coasts to the nearest station and opens itself); docking deceleration capped; fresh air in the capsule and at every station; a docked capsule with a captive that no Keeper meets equalises and opens its hatch after 60 clock s, and she steps out at the station (her order is kept); the player can only send her toward a way out, never into a device.

#### `vigil` - Vigil Lantern (Ithirn-Esk ('the lamp that sees'))

- **Deck / hall:** every deck (listed on deck 1) - Every deck: in pairs along each Long Throat (about every 8 blocks), at stair heads, Throatway stations and seal-door junctions, the gate and the pad (6/10/14 by size)
- **Sources:** #35 Lumen Lanterns + #19 Witness Pillars (one woman in glass both lights the hall and sees for it)
- **Concept:** The factory's lamps and its eyes in one glass. The deep decks have no day; the Hollow see by lumen-light and cannot read human faces or intent. A woman stands in a man-high cylinder of dark green glass at a junction; a net of glowing filaments resting over her sleeves and shoulders turns her bioelectric field into light - a steady 11 when calm, 7 asleep, 6 in despair, a flicker of 8-14 with fear or hope - and an amber lens-hood ringed with tiny wet lenses relays what she sees up a glossy black optic stalk along the ceiling to the Cantor's dais 3-6 s later. The light costs the grid nothing: when the power fails the halls are lit only by women in glass. The hive sees only what she lets it: she can hide an intruder by averting her eyes, guide one with a slide of her gaze, or betray one with a flare of hope she cannot help.
- **Inputs:** one captive a shift (8 game hours; nerve grade); a warm vent and a water spout; no grid power (the relay runs through the Ganglion's trunk)
- **Outputs:** light 6-14 per anchor (server-side, smoothed, read by perception: sight in the dark for Sentinels, Stalkers and the player); sightings into hive.seen (who, where, when) and an eye alarm (on_alarm('seen', place), never for the creative player); a flare cue the Sentinels read; a lumen cell when her charge is full
- **Slots / pose:** 1 - standing (wrists in soft bands at her sides, a ribbed rest behind her head; a perch tilts in behind her when she tires)
- **Controls:** inspect: her light and flicker trace, what she sees now, the relay state (sending, averted, blind), the log of her reports and which Sentinel each sent. care: lower the perch (she sits); a warm vent; water; hood her eyes (she rests and reports nothing; the hive notices a blank eye only after a while). sabotage: lower the shade (her light cut: the corridor darkens - cover); loop the frame (a timing catch: two game hours of a still picture of the empty hall); blind the relay (cut the stalk: noticed at once). release: a three-step seal sequence opens the glass (the lantern goes dark; the next unit to pass notices the gap). loot: the charge (a lumen cell when full). cosmetic: glass tint (never her light level).
- **Tended by:** Sentinels (answer her sightings, patrol the Long Throats), Keepers (shift rotation), Wrights (stalks, glass), the Cantor (reads the relay)
- **Complexity:** medium
- **Boundary rework:** Nothing pierces: the filaments rest over her clothes; the perch takes her weight when she tires; a blink-rest (the hood dims 60 s every game hour); her light goes dark at energy 0.15 or eye strain 0.6; shifts at most 8 game hours and she is never kept awake - dozing only blinds the relay.

#### `ganglion` - Ganglion (Sseitesh-Esk ('where the will passes'))

- **Deck / hall:** every deck (listed on deck 2) - Every deck: a relay niche on each deck's landing of the Vital Column (the trunk's root at the Cantor's dais on deck 2), and branch knots in the big halls (the Sanguine Hall, the Galley Hall, the Shelf Wards) in large hives (3/5 in medium/large hives)
- **Sources:** #79
- **Concept:** The Cantor's will reaches its devices and its Thrall Crowns along a nerve-trunk - a translucent cable-bundle two blocks wide, glowing filaments inside, climbing the column from the dais and branching along every hall's ceiling; every order is a spark running from the dais to its device, so the factory's traffic of commands is visible everywhere. At each junction the signal must pass through a living human mind to be amplified and cleaned, because the hive's own tissue is too slow. A woman sits in a narrow bone seat grown into the knot, palms flat on two glowing plates, glass contact filaments resting on her scalp; her mind leaks into the signal - she glimpses other halls and hears orders as they pass - and the swollen knot flickers with her feeling (white for fear, red-violet for anger, steady green for calm). Her alertness is the deck's nerve, and the crowns grip by it. The relays' coordinated scream - two or three knots at once - slackens every crown on their decks: the most powerful rebellion in the factory, and it needs women who have never met to agree (tapping patterns along the trunk is how they learn to).
- **Inputs:** an alert, rested relay per knot (nerve grade; shifts of 8 game hours); power 0.01; the Vigils' relays pass through the trunk
- **Outputs:** nerve per deck 0..1 (the relays' alertness x (1 - noise)): Thrall Crowns on that deck grip at x(0.7 + 0.3 nerve), so the crowned break through sooner on a weak nerve (the loom, the wheel, the stair, the oars); a Wright's restart by order answers sooner; the Vigils' sightings arrive sooner; a scream (her will): that deck's crowns slack for a minute and its orders are lost
- **Slots / pose:** 1 - seated (in a narrow bone seat, back to a ribbed spine-plate, palms flat on two glowing plates in soft webbing)
- **Controls:** inspect: a live map of the nerve across the decks with the sparks labelled (read the hive's orders as they travel: 'restart frame 3', 'take her to a cradle'), each relay's nerve, feeling and fidelity, the crowned on her deck with their grip. care: damp the crown (less strain, less fidelity); shunt the junction (the signal routes round her with loss: she rests); tap a pattern on her palm plate (she feels it - hope - and may pass it on). sabotage: ground the knot (with a metal tool: unscrew the cap, touch the rod to the core, hold 3 s - the deck's nerve is silent for a game hour, its crowns slack, its devices cannot be restarted by order). release: shunt the junction, lift the filaments, free her palms. cosmetic: nerve glow hue.
- **Tended by:** the Cantor (its will runs through it), Wrights (knots, re-grounding), Keepers (shifts)
- **Complexity:** high
- **Boundary rework:** Contact filaments resting on the scalp only - no needles; she is never kept awake (dozing only makes the deck's nerve noisy) and she can still faint (needs the framework's conscious_floor fix); shifts at most 8 game hours, rotation at nerve strain 0.6; the glimpses stop within a game hour of release; the plates go dark before any grounding, which runs through the knot's own rod, never through her.

---

## 5. The resource catalogue (no dead ends)

**RULES**. Stocks live in hive['stock'][key] (capped counts), utility lines in hive['lines'][key] (0..1; per deck where noted), knowledge in hive['study'][key], hive['ledger'] and hive['census']; all are initialised in _found at working levels (a new hive starts running) and read with defaults (old saves lack them). Producers keep a tray (st.tray) so Drones carry goods and the player can loot; consumers draw from the stock in work(). Every rate is closed form over dtc (one 1200 s step equals 1200 one-second steps). A device short of a line runs at min(1, level/need); shortfalls never reach care (the cisterns' drinking reserve, the power of the cradles, the Orchard and the Somnarium, the Shelf Wards' warmth). The product of the multipliers (rhythm, perfusion, tone, anatomy, hands, designs, nerve) is clamped to 0.6..1.4.

**EXISTING RESOURCES, NOW WITH PRODUCERS AND CONSUMERS (producers -> consumers)**:
- power (per deck): Lumen Dynamo, Galvanic String, lumen discharge (now proportional to the deficit, closed form, no free cover), the Spark Gallery's black start -> every kind's draw, fixtures' idle draw included; brine in the conduit trunk lowers losses (draw x(1 - 0.1 brine)). Graded per deck: 0.6 or more full; 0.3-0.6 rates x power/0.6; 0.15-0.3 the doctrine's shed list idles; under 0.15 releases by priority to recovery (care devices last; the Vigils, the Yokes and the spring-held grilles need no power); under 0.05 the deck fails until a black start (charge 1.0) or walkers spin the wheel.
- lumen (hive['lumen']; item lumen_cell): Harvest Frame gems (+1), Ichor Bellows (+1 per 150 ml), the Galvanic pile's surplus, the looms' cells, a Vigil's full charge, the Inmost Heart's tap -> the deficit discharge, crowns (a cell each), ship launches (range in cells).
- gems and geodes (gem_*): Harvest Frame, Lithic Cocoon -> growth cores (one a grown device), coil and glass repairs (the dynamo, the Galvanic pile, the Spark globes, Vigil glass), the Mending Arbour's bone dust (geodes).
- parts (chitin_plate, neural_silk, lumen_cell): Labor Loom (faster and finer with Mirror Hands) -> repairs (a plate a fault; broken hive blocks), growth (6 plates + 2 silk), crowns (3 neural silk + 1 cell), Throatway capsule repairs.
- crowns (hive['stock']['crowns']; item thrall_crown): a Wright's crown-growing job in the Loom Hall (no captive involved) -> one per crowned worker (loom, dynamo, Endless Stair, Galley), returned at rotation, lost when the player prises one off.
- money: the Maw's search (what she empties from her pockets) -> the Masks' cover purse (coins for trade lures), routed by the Lexicon Well.
- stolen goods (vault items): the Maw's searches and the raids' hauls -> the Lexicon Well, which studies them and routes them: food to the Palate, tools to the Mind's-Eye Lathe, medicine to the Mending Arbour, coins to the purse, valuables as a Mask's lure-trade bait.
- gel (vine pods; item hollow_gel): Nutrient Vines (refill x the Choir Lung's exhaust, x heat, x perfusion), the Palate (digested food) -> pens and Shelf Ward spouts, the Orchard's drips, crowned workers off-device.
- faces: Memory Loom -> Skin Vat -> Masks (a face wears slower with serum; a Mask passes better with mimic and lexicon).
- reach: Choir Organ voices (steadied by rhythm and calm) -> ships, raids, crown grip.
- alarm: existing causes + seen (Vigils), missing (Tally), forced doors (low sap), a stopped heart, a breath strike, a relay scream, every sabotage verb found (on_alarm(..., by=player)) -> decay and behaviour: at 0.4 the Surface Lock refuses outbound capsules and the Carillon stops calls; at 0.6 missions wait and the Galley is staffed so the doors hold; the Inmost Heart's woman hears it (temper up, flow down).
- known towns, lures, kept voices, known_places: Memory Loom, Seekers, the Maw, Echo Cistern -> missions and lures; known_places read at last by the Reckoning Lattice; kept voices by the Consoler.
- capacity: missions, prefill -> devices; Shelf Ward niches are the one pen-capacity definition.
- condition (med): the devices wear it -> the recovery kinds: Hush Cradle, Replenishment Orchard, Somnarium, Mending Arbour, Drover's Ring.
- hush (med): Hush Cradle, Consoler, the Palate's home gel -> the Carillon's called walks, less resistance; it fades outside.

**NEW STOCKS (key: producers -> consumers; item)**:
- haem (units): Haem Orrery -> perfusion of every flesh device (frames' glands, cocoons, cradles, organ pipes, vines, Bellows, Bloom flasks, the Choir Lung, the Inmost Heart: output 0.85 without, up to 1.15 with); the Orchard's transfusions (drained donors back twice as fast). Item haem_flask 'Haem Flask'.
- clotsilk (bobbins): Clot Spinneret -> Wright repairs (a fault 1, a broken device's regrowth 2 with a bloom, a torn tube 1, a flesh wall 1), the Arbour's dressings, growth binding. Item clot_silk 'Clot-Silk Bobbin' (a dressing that stops bleeding).
- ichor (ml): Ichor Bellows -> the aliens' rest niches (mending x1.6, 10 ml a mend-hour), the Spinneret's gland (20 ml a bobbin), the Bloom's flasks (60 ml a cycle), the Arbour's callus-resin. Item ichor_vial 'Ichor Vial' (a poultice: a wound heals faster).
- serum (doses): the Fever Thorn's root-press -> one dose a unit a mission (Seekers, Reapers, Pilots, Masks, ship crews); an undosed unit comes home blighted (mends x0.5 for a game day, drinking more ichor) and a Mask's face wears x1.5 (more Skin Vat faces). Item serum_vial 'Serum Vial' (clears an infection).
- towndust (samples): every unit home from a town; the Carousel's drops from each newcomer -> the Fever Thorn's doses (a sample, four doses). No item.
- bloom (flasks): Root Bloom -> growth (3 a device), regrowth of a broken device (1), a dead gland regrown. Item bloom_flask 'Bloom Flask' (valuable).
- salt (crystals; the existing item salt): the Palate's gut crust -> the Galvanic cushions' sealed brine-gel, the conduit trunk's brine (conductance), the Orchard's saline, the Orrery's wash.
- resin (hush resin): the Hush Cradles' condensed vapour, scraped by Wrights -> the Lull Censers' charges. Item hush_resin 'Hush Resin' (a material only, never usable on a person).
- designs: Mind's-Eye Lathe -> upgrades at the bottleneck, growth plans, repair speed. Item design_slate 'Design Slate' (reveals the hive's deck plan on the map).

**NEW UTILITY LINES (key: producers -> consumers; when short)**:
- torque: Endless Stair (about 0.15 a climber) -> belts on every deck, the Grading Carousel's wheel, the Drover's boom, the Lavage floor, the Spark Gallery's belt; under 0.3 belts stop (Drones carry by hand), a Keeper hand-turns the Carousel, the Ring and the floor stop, no charge builds.
- sap: Galley (about 0.11 a rower) -> seal-door rams, Shelf Ward grille lifts, Throatway irises; under 0.5 doors unlock slowly; under 0.25 a door can be forced and grilles cannot be lifted for a round.
- water (the cisterns): Twin Yoke (+0.15 a game hour a beam) -> vines, Orchard, the Galvanic cushions' brine-gel, the Bellows' drip, Shelf spouts, the Vigils' spouts, the Lung's vine beds, the Palate's rinse; a drinking reserve no shortfall reaches; processes slow in that order.
- pneuma: Choir Lung (about 0.12 a pacer) -> Throatway trips and the goods post; under 0.3 capsules coast to stations and open, Keepers walk, goods wait at the gullets.
- rhythm: Choir Lung (the pacers' calm x synchrony) -> every device's output x(0.85 + 0.25 rhythm), belt speed, the Organ's chord; a pacer's panic is a stutter (a fault chance) in the lines.
- heat (per deck): the engine deck's labour as waste heat (Lumen Dynamo, Galvanic String, Endless Stair, Galley, Twin Yoke) and the Fever Thorns' fevers (the Warm Gallery) -> Lithic Cocoon growth, the Skin Vat, rest-niche mending, vine pods, the Bloom's flasks, the Arbour's resin, the Orchard's couches, the Lavage's warm arches, the Shelf Wards' floor lamps, the Consolers' effigies, the Somnarium; delivered by flow.
- flow: Inmost Heart (her steady beat) -> heat delivered to each deck = heat made x min(1, flow/need); without it heat pools in the engine halls and the processes above cool.
- temper: Inmost Heart (her alertness, which follows the alarm) -> every caste's decision interval x(1.2 - 0.4 temper), hearing +20% x temper.
- nerve (per deck): Ganglion relays -> crown grip x(0.7 + 0.3 nerve), restarts by order, the Vigils' relay delay (1.0 where no Ganglion is built).
- mainspring: Shelf Ward treadle floors (+0.004 a game hour per woman moving) -> the wards' and pens' bolts through a power failure (0.1 = a game hour).
- charge: Spark Gallery -> a ship launch (0.6), a deck's black start (1.0), a Galvanic String's restart after it was opened.
- calm (per deck): Murmur Conduit (voice), Lull Censer (haze), Consoler (one woman at a time) -> fear-sensitive yields (gem quality, the Orrery's draw, chord steadiness, the pacers and the Heart's beat, struggles, faults, escapes) and ward disquiet.
- light (per anchor): Vigil Lanterns -> perception for everyone (Sentinels, Stalkers, the player); the only light in a power failure.
- brine (conductance): salt + water topped up by a Wright -> grid losses x(1 - 0.1 brine).

**NEW KNOWLEDGE (producer -> consumer)**:
- ledger and med.grade: Grading Carousel -> the Cantor's fit for every kind, donor matching, the choice of crowned workers, pacers, relays, Vigils and the Heart (stale entries are guesses with noise).
- census and bands: Tally Spindle -> Keeper rounds, the Carillon's call lists, allocation between gradings, the missing alarm.
- reflex: the Carousel's startle bell -> a Reaper's freeze threshold and lash reach.
- anatomy: the Carousel's lantern pane -> body kinds' yields up to +10% inside their own safeties.
- mimic: Mimic Glass -> a Mask's tell and the growth of a town's suspicion of it.
- lexicon[town]: Lexicon Well -> a Mask's slips and small talk (lure fit).
- reckon: Reckoning Lattice -> raid and lure odds, stalk and launch timing (falsified sums: missions misfire).
- designs and growth plans: Mind's-Eye Lathe -> upgrades, growth, repair speed (and her flaws as later faults).
- hands[skill]: Mirror Hands -> the looms' rate and fine parts, medicine for the Arbour and the cradles, cooking for the Palate.
- medicine: the Arbour's healer -> the Arbour's and the cradles' mending.
- gel_q and home[town]: Palate -> refusal, meal value, home-gel hush.
- seen: Vigil Lanterns -> the alarm and the Sentinels' converge.
- shift: Somnarium -> staffing, the Carillon's 'to work' and 'to sleep'.

**NEW MED FIELDS (each with recovery in the cradle tables, an exit rule, a rested limit, a read in the mind's context and a vitals row)**: tone, hb, plt, titre, marrow (the mobilisation phase), grade, band, calls (learned Carillon patterns), dose (the Thorn's course). Body hygiene and temperature already exist and are read, not added.

**ITEMS THE PLAYER CAN TAKE (13 new keys, each with a sprite)**: haem_flask 'Haem Flask' (valuable), clot_silk 'Clot-Silk Bobbin' (stops bleeding), ichor_vial 'Ichor Vial' (a poultice), serum_vial 'Serum Vial' (clears an infection), bloom_flask 'Bloom Flask' (valuable), hush_resin 'Hush Resin' (a material only), hive_band 'Hive Band' (dropped in a hall, the Tally reads its wearer there: a decoy), mimic_reel 'Mimic Reel' (evidence against a Mask), design_slate 'Design Slate' (the deck plan on the map), hand_spool 'Hand-Pattern Spool' (valuable), drip_flask 'Drip Flask' (food and water: a weak captive can walk out), home_gel 'Gel of <town>' (proof to her family that she lives), voice_reed 'Voice-Reed' (plays a kept voice once: proof of where she went). Reused: lumen_cell, thrall_crown, chitin_plate, neural_silk, gem_*, hollow_gel, salt, splint.

**THE ALIENS' OWN NEEDS**: ichor (their mending), serum (the surface's sicknesses, the Masks' faces), haem (the hive's living flesh), clot-silk and plates (repair), bloom (growth), heat (rest niches, faces, geodes), temper and nerve (alertness, the crowns), reach (the chord), charge (flight), designs (what they cannot imagine), lexicon and mimic (passing among people).

**THE EXISTING 14 KINDS, WIRED IN**:
- berth (Transport Rack): holding at a power cost; the Cantor parks spare stock in berths or in the Shelf Wards by which is scarcer (power, or gel and water); a brown-out wakes berths last.
- frame (Harvest Frame): one of six blood products competing for the same donors; its gland perfused by haem; gem quality read from clean stock (Lavage), calm (Murmur, Censer, Consoler) and anatomy; gems feed growth cores and coil repairs; drained donors go to the Orchard; a dead gland is regrown with bloom.
- cocoon (Lithic Cocoon): geodes grow faster with heat and haem; geodes feed the Arbour's bone dust and growth cores; the bone it leaches is why the Arbour exists; still stock loses tone (the Drover's Ring).
- loom (Labor Loom): parts for repairs, growth, crowns and capsules; its rate and fine parts from Mirror Hands' library, tone and rhythm; its crown grips by the Ganglion's nerve.
- memory (Memory Loom; contact filaments resting on the hair - no needles, no nosebleed): known_places for the Lattice; kin profiles for the Consoler and the Yoke's pairing; trades and skills for Mirror Hands, the Arbour's healer and the Palate's taster; faces for the Skin Vat.
- cradle (Hush Cradle): recovery capacity; hush and the learned calls (the Carillon); its condensed vapour is the hush resin the Censers burn; it mends better with medicine; perfused by haem.
- organ (Choir Organ): reach, its chord steadied by rhythm and calm voices; its pipes perfused by haem.
- dynamo (Lumen Dynamo): power beside the Galvanic String; waste heat; spin x tone; its crown grips by nerve; black-started by charge.
- maw (Sorting Maw): intake - she empties her pockets into its tray (no feelers on her) and it hands each newcomer to the Surface Lock capsule; in every hive a removable band replaces its burned mark (an old mark fades within 3 game days of release).
- vine (Nutrient Vine): pods refill faster with the Lung's exhaust, heat and haem; the Palate's gel and the cisterns' water feed it; it feeds the Shelf spouts, the Orchard and the crowned.
- echo (Echo Cistern; she sits upright on a bone bench, a resonator plate at the jaw line - never kneeling): kept voices for the Consoler as well as for lures.
- skinvat (Skin Vat): sets faces faster with heat; fewer faces needed when serum, mimic and lexicon keep Masks whole.
- rest (rest niches): the aliens mend x1.6 with ichor, slower when blighted or cold.
- nexus (the Cantor's dais): the Lattice's sums, the Vigils' relayed sight, the Tally's census and the Ganglion trunk's root all end here.

---

## 6. Lines, halls and the flows between them

**THE VITAL COLUMN (the spine; every hive)**. A lined round shaft about 12 across (8 in small hives) through all three decks at the centre of the underground footprint, a spiral stair run in its wall (one of at least two stair runs per deck), railed landings and grates on each deck looking in. Top to bottom: the Choir Lung hangs in the deck-1 section (its pacers' ring, the Breath Hall, on the deck-1 landing, vine beds round it); the Inmost Heart fills the deck-2 section, its bulk dropping into deck 3; the Palate's gut coils round the column's foot on deck 3. In its wall run the Throatway Spine, the Ganglion's trunk (a relay niche on every landing), the line shaft (torque) up from the Mill Hall, the sap main, the water main, the heat main the Heart pumps, and the conduit trunk (power, brine). The heartbeat is heard on every deck, louder toward the centre, and the Lung's breath runs as a slow pulse of light along the ceilings: the player always knows where the centre is. Colour-coded veins are wayfinding and the economy made visible: red haem, gold plasma, pink-gold silk broth, green ichor, ember heat, amber sap, clear tracheae (Throatways), black optic stalks (Vigils), the pale nerve trunk with its sparks (Ganglion).

**DECK 1 (local -15) THE FOLD** - receiving, grading, holding, herd-keeping, the Masks' craft, flight.
- Intake Lane: (the Maw on the surface) -> the Surface Lock -> the Spine -> the Fold station -> Lavage Colonnade (a moving floor of four) -> the Intake Hub.
- Intake Hub (domed): Grading Carousel; the Tally Spindle's count-room off it (its vial-drum glowing across the hub); Consoler alcoves; a window onto the Paddock's light-shaft; six out-gates: the ward gate (Shelf Wards), the blood gate and the quiet gate (stations to deck 2), the works gate (a station to deck 3), the atelier gate (the Atelier of Faces), the rest gate (the Recovery Wing for the unfit).
- The Shelf Wards (the Catacomb): two long vaulted galleries of Shelf Ward tiers on fixed catwalks; a Lull Censer over each gallery; the Calling Carillon in the Bell-Well between them; Consoler alcoves at the gallery heads; the Transport Racks (berths) and the deep pens beside. Daily rounds (the Lavage, the Ring, the troughs) are called from the census.
- The Paddock: the Drover's Ring under a grated light-shaft to the courtyard.
- The Breath Hall: the Choir Lung's ring at the column's deck-1 landing; Nutrient Vine beds on its exhaust.
- Atelier of Faces: Memory Loom, Echo Cistern, Skin Vats, the Mimic Glass booths and the Lexicon Well, under the Vault Hall (vaults, the gullet, the goods station); the Masks' corridor to the surface.
- Flight Works: the Spark Gallery under the pad (its spire into the pad's underside).
- Long Throat I: Vigil Lantern pairs, a Ganglion relay at the column landing, Throatway wing stations.

**DECK 2 (local -26) THE SANGUINE WORKS** - blood, recovery, the Cantor, the heart.
- The Sanguine Hall: Harvest Frames over the belt, Haem Orreries in a row under a catwalk; side halls: the Mill Gallery (Clot Spinnerets in facing rows) and the Lower Ward (Ichor Bellows rows) beside the aliens' Mending Hall (rest niches drinking ichor). Belt -> gullet -> goods capsules; red veins out to every flesh device.
- The Warm Gallery: the Fever Thorn grove (fever heat) and at its end the Root Hall (Root Bloom beds), where the growth alcoves branch.
- The Recovery Wing: Replenishment Orchard, Mending Arbour, Hush Cradles and a Throatway station (the drained walk in from the Sanguine Hall; the spent and the injured ride up from deck 3).
- The Choir Crown: the Cantor's dais (Nexus), the Choir Organs, the Reckoning Lattice's Cognition Vault, the Murmur Conduit's alcove (speaking-veins to every deck's holding halls), the Ganglion trunk's root.
- The column middle: the Inmost Heart (railed landings look in); Long Throat II with Vigils and stations.

**DECK 3 (local -37) THE ENGINE DECK** - power, motion, pressure, water, the gut, works, sleep.
- Coil Hall: Lumen Dynamos and Galvanic Strings; the voltaic pile; the conduit trunk up the column.
- Mill Hall: the Endless Stair (the line shaft rises through the column to every deck).
- Galley Hall: the Galley (the sap main to every door, grille and iris).
- Well Hall: the Twin Yokes over the aquifer (the water main; the drinking reserve).
- Loom Hall: Labor Looms; the Atelier of Hands (Mirror Hands) behind dark glass; the Wrights' Studio (the Mind's-Eye Lathe) beside the crown racks.
- Gut Hall: the Palate's folds along the gut at the column's foot; Nutrient Vines on the gel line; the food chute from the vaults.
- Deep Rock: Lithic Cocoons (geodes to the Arbour and to growth).
- Night Ward: Somnarium rows (the shift clock).
- Long Throat III with Vigils, a Ganglion relay and stations. The engine halls' waste heat rises into the heat main.

**EVERY DECK**: Throatway stations (the Spine at the hub, one at each wing's head), Vigil pairs along the Long Throat, a Ganglion relay at the column landing, at least two stair runs to the next deck, loops (no dead ends) so leads, hauls and escapes take different routes under catwalks the player can reach, and reserved growth alcoves (dormant pre-stamped shells).

FLOWS.
- **GOODS**: device tray -> Drone or belt (torque) -> the deck's gullet -> goods capsule (pneuma) -> the Vault Hall (deck 1); vault -> Lexicon Well -> food by capsule to the Gut (deck 3) -> gel and salt; tools -> the Lathe (deck 3); medicine -> the Arbour (deck 2); coins and valuables -> the Masks.
- **STOCKS**: products are hive stock as they are made; consumers draw in work(); the player loots trays, capsules and vaults.
- **LINES**: torque from the Mill Hall up the column's line shaft to every deck's belts, the Carousel, the Ring, the Lavage floor and the Spark belt; sap from the Galley Hall along the sap main; water from the Well Hall along the water main; pneuma from the Lung down the Spine; heat from the engine halls along the Heart's heat main to every deck; power from the Coil Hall up the conduit trunk; rhythm from the Lung to everything; temper from the Heart to the castes; nerve along the Ganglion trunk to the crowns; calm through the Murmur's veins and the Censers.
- **PEOPLE**: intake Maw -> Surface Lock -> Fold station -> Lavage -> Carousel -> out-gates -> stations and wards; the blood kinds (deck 2) -> the Orchard (deck 2, a walk) -> ledger fit -> the next line; labour (deck 3) -> the Somnarium (deck 3) -> the next shift; the injured anywhere -> the Arbour (by capsule); low tone -> the Drover's Ring (called, or by capsule); foul -> the Lavage; every 3 game days -> the Carousel to re-grade; the wards -> daily rounds called by the Carillon.

**THE CANTOR'S ALLOCATION (every 30 clock s; out of the world at once, in the world as Keeper orders split into legs)**:
- need[line] = the shortfall of its stock or line below a target: clotsilk 2 x faults + 3 x broken; serum the doses the next missions need; haem a unit per 4 flesh devices for 2 game days; water 0.4; torque 0.5; sap 0.5 (0.8 when the alarm is high); pneuma 0.4; charge 0.6 by nightfall when a launch is planned; power 0.6 per deck; salt; ichor a fixed reserve (it never rises with wounds); bloom the growth plan; heat the processes' need; calm the wards' disquiet; light the dark junctions; nerve the crowned on each deck.
- want[kind] = the need of its line x the doctrine's weight.
- fit[woman, kind] from the ledger and grade: hb (Orrery), plt (Spinneret), titre (the Thorn's press), marrow readiness (Root Bloom), stamina x tone (crowned labour, the Galvanic String), bond (the Twin Yoke's pairs), nerve (pacers, the Heart, soothers, Vigils, relays), mind (Lattice, Lathe), skill (Mirror Hands, the Arbour's healer, the Palate's taster), voice (Organ, Murmur); 0 when a vital floor or an exit rule says rest; target_ok on every pick.
- Assign greedily by want x fit within free slots, crowns, transit and Keeper capacity and the recovery wing, with hysteresis (nobody is moved for a small gain).

**COMPETITIONS**: one blood budget for six products (plasma and gems, red cells, platelets, antibodies, ichor, stem cells), each leaving her in the Orchard a while; one labour budget for five lines (power, torque, sap, water by bond, and the Lung's breath by calm); one pool of calm, clever and skilled minds wanted by a dozen kinds; quiet by haze (cheap, but cloudy gems and slow minds), by voice (free, but a soother may slip hope) or by an effigy (one woman at a time); recovery capacity as the bottleneck; security (rowers, Vigils, relays) against production; heat against alertness (a calm heart warms the factory, a frightened one watches it); which deck browns out first.

**EMERGENT CASCADES (no script)**:
- Jam the Endless Stair: belts stop (gems pile at the frames, Drones carry by hand); a Keeper hand-turns the Carousel (intake backs into the wards, disquiet rises, the Censers burn resin); the Ring stops (tone falls, labour yields fall); the Lavage floor stops (hygiene falls, needle-line infections rise); the Spark belt stops (no launch). The Cantor pulls rowers to the stair -> sap falls -> doors slacken: the player's way through.
- Kill a Reaper: the alarm rises (the Surface Lock refuses capsules; the Heart's woman hears it - temper up, flow down, the processes cool); the wounded mend more slowly while ichor is short - the ichor target never rises with wounds, so no woman is drawn more for them; a hive that loses units shrinks its missions instead.
- A colluding Lattice: missions misfire -> fewer takings and less town-dust -> fewer doses -> serum runs out -> undosed units come home blighted -> more ichor -> more donors on the Bellows.
- A breath strike at the Lung: rhythm collapses (every line at 0.85 and stuttering) and pneuma falls (capsules coast, Keepers walk) -> orders slow and the allocator throttles to Keeper capacity.
- The relays scream together: every crown on their decks slackens -> climbers and rowers break through -> torque and sap fall -> the doors go slack.
- A Twin Yoke pair parted for defiance: water falls -> vines slow, spouts run dry -> Keepers carry bowls -> rounds late -> disquiet.
- Wards knock -> haze -> sedated donors -> cloudy gems and slow readings -> the Cantor turns to voice (Murmur, Consoler), the Lavage and the Ring, or waits for the haze to clear.
- A Vigil released: the junction goes dark (stealth) and the eye blind until a Keeper brings the next woman.

**REPAIR, GROWTH AND DECLINE**:
- Wear accrues with use (more with rhythm stutters); at 1.0 a fault (output halves) that a Wright mends with clot-silk and a chitin plate; a fault left 2 game days, or an empty device overloaded by sabotage, breaks it; broken is regrown with 1 bloom + 2 clot-silk - never broken forever.
- Walls: a broken hive block is mended by a Wright with chitin plates (a tracked edit in the already-touched chunk).
- Growth: the Lathe's plan names a kind and a reserved alcove (the v2 blueprint pre-stamps dormant shells); 3 bloom + 6 plates + 2 neural silk + a gem or geode core; a Wright grows it over a game day; the hive record keeps it and the stamp compiles it; capped per hive; v2 hives only.
- Decline: unmended faults, no serum (blighted missions), no charge (no launches, no black starts), a deck dark for a game day (its holds released to recovery), a heart left stopped, the Cantor's death without a Keeper - capacity and reach shrink; a hive with no units or no captives and nothing running for several game days goes dormant (hive['dead'] finally written).

---

## 7. People-moving and herd-keeping (Keeper throughput)

The factory moves most of its people itself; Keepers do the last metres and the judgement calls.
1. **THROATWAYS (throatway)**: the long legs. Any order crossing a deck or longer than about 40 blocks is planned on the portal graph as legs: a walk to a station, a capsule (5-20 clock s; a captive's capsule launches only once the far deck's Keeper is reserved), a handoff claimed by that Keeper (or the Carillon for the hushed), a walk to the device. Goods ride their own capsules from every gullet to the Vault Hall, so Drones never climb. Out of the world an order completes after its legs' time, not at once. Pneuma under 0.3 falls back to walking legs.
2. **CALLING CARILLON (carillon)**: the hushed (hush 0.35 or more) walk themselves to bell patterns learned in the Hush Cradles - to the troughs, the arches, the ring, the station, to sleep, to work - on the portal graph; a Keeper goes only for the unhushed, the frantic and the sedated. The player can never play a call.
3. **LANES THAT MOVE PEOPLE AS PART OF A PROCESS**: the Lavage Colonnade's moving floor (four at a time); the Grading Carousel's wheel and its six out-gates (it delivers each woman toward the line she fits, doing a Keeper's sorting walk); the Drover's Ring's boom (six walkers).
4. **HOLDING THAT KEEPS ITSELF**: the Shelf Wards' spouts feed and water without bowls; their treadle floors wind the bolts; the Censers, the Murmur and the Consolers keep the wards quiet (calm stock follow a lead without dragging); grilles open on a called round (sap).
5. **A LIVE CENSUS**: the Tally Spindle sends Keepers only where a vial calls (amber to a bowl or the Orchard, foul to the Lavage, low tone to the Ring, red to the Arbour) and finds a missing woman by her last place.
6. **A SHIFT CLOCK**: the Somnarium wakes whole shifts at once into the Cantor's staffing; the Carillon calls them to work and to sleep.
7. CREWS SCALE PER DECK, each unit homed in a niche on its deck: Keepers = 1 + ceil(held slots on the deck / 24) (about 6/9/12 by size), Wrights = 1 + ceil(machines on the deck / 20) (about 5/7/9), Drones = 1 per gullet + 1 (about 4/5/6), Sentinels one per Long Throat plus the seal-door groups (3/5/7); a capsule handoff splits every inter-deck order into two short legs, so no Keeper spends its life on stairs. Crews are sized against the 88-person activation cap and tuned with the economy model.
8. THE ALLOCATOR LIMITS ITSELF to transit and Keeper capacity, so takings and rotations never outrun the movers; the vital floor's releases go to the nearest free recovery device, by capsule when it is on another deck.
9. **FALLBACKS**: a capsule arriving where no Keeper waits equalises and opens its hatch after 60 clock s (she steps out at the station; her order is kept); under 0.3 torque a Keeper hand-turns the Carousel and Drones carry by hand; a stilled Lung means walking legs; a silenced Carillon means Keepers lead by hand.
**LATER OPTION**: the Bone Bier (#61: insect-legged chairs carrying the limp and the sedated through the halls), built as a construct unit carrying a sling hold on the portal graph, if unconscious captives far from a station prove a bottleneck.

---

## 8. Doctrines and the size table

Every v2 hive builds every one of the 33 new kinds at least once, in every size and doctrine (the coordinator's decision: the owner asked for at least 30 new devices, and every factory a player visits must show them); size and doctrine change how many of each are built, never which kinds exist, and if a small extent cannot hold them with every walkability proof passing, the small extent grows. The blueprint test checks every kind in every hive and this table's counts. Three tiers set the counts:
- TIER A, the spine, every hive (22): throatway, vigil, lung, inmost, carousel, tally, shelfward, censer, ignition, orrery, spinneret, thorn, bellows, bloom, orchard, arbour, galvanic, stepmill, galley, yoke, palate, somnarium. The economy closes on these alone: every line and stock has a producer and a consumer.
- TIER B, grown with the hive (4): carillon, drover, lavage, ganglion.
- TIER C, doctrine kinds (7): murmur, consoler, lattice, mimic, lexicon, mindseye, mirrorhands. One of each in every hive; the doctrines that name one build more of it.
Every hive builds all 33 new kinds (47 of 47 with the 14 existing): a small hive the fewest of each, a large one the most (the counts below); no kind is trimmed for footprint - the extent grows instead.

**PER DOCTRINE (names in order - the doctrine's own tier-C kinds, its emphasis; PLUS = extra devices in medium and large hives; WANTS = cantor.DOCTRINE_WANTS and the _prefill favourites; GATE = the out-gate first_station prefers on a tie)**:
- harvest (the Sanguine Works swell; the blood line runs hot): names lavage, consoler, murmur, mindseye; PLUS orrery +2, thorn +2, bellows +2, spinneret +1, bloom +1, orchard +1, censer +1, consoler +1; WANTS frame, orrery, spinneret, thorn, bellows, bloom; GATE the blood gate.
- labor (the Engine Deck roars): names drover, mirrorhands, mindseye, murmur; PLUS galvanic +1, stepmill +1, galley +1 (large only), yoke +1, somnarium +1, arbour +1; WANTS loom, dynamo, galvanic, stepmill, galley, yoke; GATE the works gate.
- archive (the hive that knows: minds and the Masks' craft): names lattice, mimic, lexicon, mindseye, mirrorhands; PLUS vigil +4, mimic +1, and the Carousel re-grades every 2 game days; WANTS memory, echo, lattice, mimic, lexicon, mindseye; GATE the atelier gate.
- transport (moving and holding stock; ships): names carillon, lexicon, mimic, consoler; PLUS throatway +2 stations, shelfward +2 tiers, ignition +1 (large only), censer +1, thorn +1; WANTS berth, shelfward, lung, ignition, carousel; GATE the ward gate.
- choir (breath, heart, calm, the chord, the nerve): names murmur, ganglion, consoler, lattice; PLUS ganglion +2 knots, consoler +2, murmur +1, organ +2; WANTS organ, lung, murmur, consoler, inmost, ganglion; GATE the quiet gate.

**SUGGESTED COUNTS (devices; small / medium / large, before PLUS)**. Slots are fixed per kind (one SLOTS table, as today); hive size changes how many devices are built.
- Tier A: throatway stations 4/6/8 (a docked capsule each); vigil 6/10/14; lung 1/1/1 (6 seats); inmost 1/1/1; carousel 1/1/1 (6 cradles); tally 1/1/1; shelfward tiers 2/4/6 (10 niches each: 20/40/60); censer 1/2/2; ignition 1/1/1 (4 pedestals); orrery 1/2/3; spinneret 1/2/2; thorn 1/2/3; bellows 2/3/4; bloom 1/1/2; orchard 1/1/2 (6 couches); arbour 1/1/2; galvanic 1/1/2 (8 cells); stepmill 1/1/1 (6 stalls); galley 1/1/1 (8 oars); yoke 1/2/2; palate folds 1/2/3; somnarium rows 1/2/3 (4 beds).
- Tier B (every hive): carillon 1/1/1; drover 1/1/1 (6 arms); lavage 1/1/2 (the second a short colonnade at the wards' head); ganglion 3/3/5 (a relay per deck landing, two hall knots in large hives).
- Tier C (every hive): murmur 1/1/2; consoler 2/3/4 alcoves; lattice 1/1/1 (6 thrones); mimic 1/1/2; lexicon 1/1/1; mindseye 1/1/1; mirrorhands 1/1/1.

**POWER SHED ORDER**: each doctrine sheds its own lines last; care (cradles, Orchard, Arbour, Somnarium, berths) last of all; the Vigils, the Yokes and the Shelf springs draw nothing. Intake: first_station becomes 'the Carousel's out-gate by ledger fit', the doctrine's GATE breaking ties.

---

## 9. Rejected, merged and in reserve

46 of the 80 concepts are used: 33 as the main source of a kind and 13 merged into another kind; 34 are cut. Of the two selections: 23 kinds both chose are kept; 7 come from the factory selection only (tally, lexicon, murmur, mindseye - the Mind's-Eye Lathe -, stepmill, somnarium, mirrorhands) and 3 from the spectacle selection only (consoler, inmost, ganglion); the spectacle selection's Vital Column, its merged Choir Lung and its Fever Thorn with the root-press shape the whole.

**MERGED (their best part lives on)**: #14 Assay Pillar, #28 Reflex Harp and #66 Anatomy Lantern -> stations of the Grading Carousel; #48 Treadle Pens -> the Shelf Ward's sprung floors; #64 Marionette Frame -> the Drover's supported arm (a forearm bar, no harness); #71 Stride Mirror -> the Mimic Glass's aim; #39 Breath Mill and #9 Exhalarium -> the Choir Lung (pneuma, the goods post, the vines' exhaust); #13 Concordance -> the Orrery's bank and the Orchard's transfusions; #4 Titre Press -> the Fever Thorn's root-press; #70 Physic Table -> the Mending Arbour's healer; #37 Systole Bank -> the Inmost Heart's beat moving the heat main (without its limb cuffs); #19 Witness Pillars -> the Vigil Lantern.

**DROPPED AT THE BOUNDARY**:
- #10 Spinal Lyre: a spinal fluid draw is a lumbar puncture; reworked to an arm line it is one more plasma draw.
- #11 Keratin Comb: plucked follicles remove tissue; shed hair alone carries no economy.
- #8 Graft Trellis: grown skin sheets stay on the graft line even reworked, and hanging sheets read as gore; the Skin Vat is not a bottleneck.
- #24 Lethe Sluice: washing out memories is lasting harm to the mind (a passing fog is the most allowed); the hive's secrecy is covered by the Throatways' blindness, sap doors, springs and Vigils.
- #5 Brine Sudarium: women sweating in hot fog in damp clothes risks a titillating read; salt comes from the Palate's gut crust instead.
- #17 Dread Alembic, #22 Lamp of Wanting, #6 Lachrymatory, #76 Dilemma Scale, #23 Will Forge: each makes distress on purpose its product (induced terror, hope shown and withdrawn, grief drawn by images of kin, a cruelty experiment on trust, a will worn down against a crown) - outside the register the decisions set (the machines, the scale, the aliens' cold purpose, the captives' fear and resilience - not torment engineered as the process). Crowns come from a Wright's job with loom parts instead of the Forge; ship range from reach and lumen cells instead of the Lamp.
- #45 Night Mill: a sedated body's legs worked by sleeves - the body used while the mind sleeps, rest that is no rest; the mainspring is wound by the Shelf Ward's treadles (her own free movement) instead.
- #38 Shiver Roost: twelve women chilled to shiver for hours as the product; heat is the engines' waste heat now, moved by the Inmost Heart.
- #15 Twin Couch: an alien lying beside a captive as its living filter - an image to avoid; ichor covers the aliens' mending.
- #16 Unction Shroud: a membrane lying over a still woman's face reads as smothering; scale is shown by the Shelf Wards and the Bellows rows; wear is mended with clot-silk and plates.
- #77 Votive Hall: counterfeit worship - sensitive and off the economy.

**DROPPED AS DUPLICATES OR FOR SCOPE**:
- #60 Gentling Chute: its antigen priming lives on the Fever Thorn, the bloom tonic at the Root Bloom's bed, hush in the Hush Cradle, the Consoler and the Palate's home gel.
- #63 the blood-clearing Kidneys: one more blood circuit; the sedative loop runs on the Hush Cradles' condensate instead (and the digest's first name for it failed the tests' prefix word scan; the ideas call it the Clearing Kidneys now).
- #18 Oneiric Weir: its consumers (the Alembic, the Lamp) are gone; dream-reading under sedation with no product.
- #26 Night-Tide Siphon: the aliens' mending is ichor's; she would wake unrested.
- #27 Vestibule Gyre: a soft ship modifier with the Orrery's silhouette; the Spark Gallery gates launches.
- #20 Auricle Well, #33 Sieve of Intent, #75 Interpreter's Throne: costly hearing, counter-intelligence and speech systems; the Cantor reads measured state; the Murmur, the Consoler and the Ganglion carry voice and will.
- #40 Ballast Cage, #42 Capstan Round, #46 Burrow Winch, #47 Weight-Ram: moving lift cars, a hoisted pad and silo, runtime digging, a moving press - heavy runtime geometry; the Throatways move people and goods between decks, walls are mended with plates, growth goes into reserved alcoves.
- #55 Quarantine Ampoules: a contagion subsystem; hygiene is carried by the Lavage and the Shelf's miasma.
- #61 Bone Litter: a device that walks through the world (a mobile entity, doors, stairs, people in the way) - the biggest single implementation risk; reserve 1.
- #67 Glyph Coffer, #68 Shifting Warren, #72 Habit Theatre, #73 Understudy Glass, #74 Letter Loom: good, but outside the production core or costly.

RESERVE, in order (if a kept kind fails review or a wave has room): #61 Bone Bier (a construct unit carrying a sling hold on the portal graph), #74 Letter Loom, #67 Glyph Coffer.
DROP ORDER if the budget tightens (least loss first; never below 30): consoler (the Murmur and the Censer keep the calm), mirrorhands (looms at their base rate), mindseye (the Cantor plans growth from its shortages).

---

## 10. Risks, decisions left open and suggested waves

1. **CONTENT ENFORCEMENT (rank 1)**. Land the framework guard (verbs offered, enabled and declared in a safe class), the vital floor and the G1-G9 guard tests before the first kind. Fuzz every kind: no parameter the player sets moves toward harm; no verb starts or intensifies a procedure, lengthens a hold or moves anyone into a device (so no 'hold her here' and no 'let her sleep on'). Every new body field sits under the vital floor (hb, plt, plasma, fever and core temperature, nausea, energy, bone ache, SpO2, eye strain, nerve strain). target_ok on every new selection path (the Carousel's routing, the Yoke's pairing, the allocator, the Heart's choice). Run the tests' prefix word scan (tests/test_hollow.py:43-45, tests/test_hollow_lines.py:87-91, tests/test_hollow_captive_mind.py:51-53) over every label, describe, line, DESC, item name and doc row: it matches at the start of any word, so compounds fail too (the digest's first name for #63 did, and was replaced); #12 and #7 were renamed Root Bloom and Ichor Bellows for the boundary's sake, so nothing suggests extraction from bone or lymph vessels. Player phrases (the Consoler, the Ganglion's taps, the Heart, perhaps the Murmur) come from fixed lists, never free text. Every new reaction stays silent for the creative player. The existing Maw burned a mark that scarred after release: decided - a removable band in every hive, never a burned mark, and an old mark fades within 3 game days of release.
2. **ECONOMY DEADLOCK AND BALANCE**. Fourteen lines and nine stocks can starve each other (no torque -> no sorting -> nobody for the stair). Every line has a fallback (a hand-turned wheel, Drones carrying, walking legs, a wheel spun by walkers, a black start); _found starts every stock and line at working levels; tune a headless one-hive economy model (closed-form rates per game hour) before wiring; one 1200 s step must equal 1200 one-second steps for every kind and line; clamp the product of the multipliers to 0.6..1.4; hysteresis in the Cantor's staffing.
3. **SCOPE**. 33 kinds x ~15 sites: land the per-kind contract (brief 2.9) and the registry-sync test first, then shared helpers: seat rows (galvanic, galley, stepmill, lung, lattice, orchard, somnarium, ignition), moving slots (carousel, drover, lavage, throatway capsules), draw-and-return blood bookkeeping (orrery, spinneret, the thorn's press, bellows, bloom, orchard), crowned labour (stepmill and galley join CROWNED and every site that names it), fixtures with idle draw (tally, censer, carillon), loose holding (shelfward), and will channels the device reads for every resisting mode.
4. **MOVING HOLDS**: body_at by phase, snapshots, people stepping on and off moving floors, a capsule crossing the 72 m activation edge between decks; prototype the Throatway capsule first.
5. **SINGLE POINTS**: a stopped heart or a stilled lung touches the whole hive - bound the heart-shock (seconds of freeze, an hour of slower decisions), give the Cantor a handover rotation (the heart idles on its own beat for a minute), and make it guard the column when the alarm is high.
6. **RUNTIME GROWTH**: grown devices live in the hive record and are compiled into the stamp (pre-stamped dormant shells in reserved alcoves that wake), with tracked edits where a chunk is already touched; growth capped per hive; v2 only.
7. **PERFORMANCE**: about 90 new devices in a large hive on top of about 100: a shared biomechanical part library, instancing for rows (orreries, bellows, somnarium beds, galvanic cells, shelf niches, vigils), deck culling, per-kind LOD, a per-frame build budget, a cap on dynamic Vigil lights per frame, tile-borne occupancy looks so far halls are not empty; on the server, lines computed once a beat per deck, a device-work cursor for far hives, the allocator bounded per decision, crews sized against the 88-person activation cap.
8. **NAVIGATION AND TALL VOLUMES**: called walks and every order leg on the portal graph; nav-safe catwalks for the Shelf tiers; moving floors as walkable cells; the Vital Column, the Bell-Well, the Paddock's light-shaft and the Spark spire need lining on every face, rails, walkcheck agreement and light; the light-shaft's mouth needs a grate with a snow sump or a glass cap; a runtime routing test per deck.
9. **DOORS AND LOCKS**: sap-forceable seal-doors and spring-held grilles change the door and power_fail code; decide which doors the sap main serves (never the gate's last lock).
10. **PHOTOSENSITIVITY**: the spark arc, the Lung's breath pulse on the ceilings, Vigil flicker, Ganglion sparks and the Heart's arteries all go through toward(..., 0.2), pulses at most 2 Hz +-22%, no flash; the light perception reads is smoothed alike.
11. **FRAMEWORK ADDITIONS**: a per-kind temperature band (the Thorn's fever; warm couches), the conscious_floor fix (Vigils and relays can faint), per-kind air (the Lung's masks), fixtures' idle draw, a crown stock read by crown_on, a vault-read API (the Lexicon Well), deck-aware activation.
12. **ITEMS**: 13 new keys need sprites, items.py entries and tests; uses stay safe (hush resin is never usable on a person; 'Gel of <town>' needs a per-item name - decide).
**DECIDE LATER**: exact rates, targets and counts; heat per deck or per hall; sap and mainspring per deck or hive-wide; whether the player may ride capsules (fast travel against exploits) and speak through the Murmur; whether a Mask's lure-trade bait (a real stolen valuable) leaves the hive's records into a town; what the missing alarm makes of a carried or dropped band; each doctrine's shed order; pruning known_places once the Lattice reads it; the Mask's seat behind the Mimic Glass as a unit animation; which kinds need new hold.m modes against the 32 documented ones; per-size slot counts (fixed for now).
**SUGGESTED WAVES (each lands server, client, minds and tests)**: (1) utilities, the column and transit - stepmill, galley, yoke, lung, inmost, galvanic, throatway, vigil, somnarium, orchard; (2) herd-keeping - carousel, tally, shelfward, censer, carillon, drover, lavage, arbour, consoler; (3) the blood line, growth, flight and the gut - orrery, spinneret, thorn, bellows, bloom, ignition, palate; (4) minds, the Masks' craft and the nerve - murmur, lattice, mindseye, mimic, lexicon, mirrorhands, ganglion.
