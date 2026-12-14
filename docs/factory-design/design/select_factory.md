# Selection: the factory as a machine (35 new device kinds)

Selector's priority: one coherent, synergistic production economy across three decks. Lines feed one another, every
resource has producers and consumers (the aliens' own needs, repair and growth included), the factory moves its people
itself, the Cantor's choices are hard because several lines want the same women, behaviour is emergent from measured
state, and every kind is something the framework (brief 2.9) can carry correctly.

Read with `decisions.md` (binding), `architecture_brief.md` and `ideas/digest.md` (concept numbers `#n` below).

---------------------------------------------------------------------------------------------------------------------

## 0. The shape in one page

* **35 new kinds** (14 existing stay; 49 in all), each drawn from one to four digest concepts (merged or reworked, 48
  of the 80 used, 32 cut - section 9); nothing duplicates an existing kind. Deck 1 (local -15) **The Fold**: intake,
  grading, holding, herd-keeping, the Masks' atelier, the flight works. Deck 2 (local -26) **The Sanguine Works**: the
  blood line, recovery, the quiet halls, the Cantor's cognition, the core. Deck 3 (local -37) **The Engine Deck**:
  power, motion, pressure, water, salt, breath, works, the gut, sleep. Two kinds run through every deck: the
  **Throatways** (transit) and the **Lumen Lanterns** (light and sight).
* **Eight utility lines** made by people and read by machines: power, torque (line shaft), sap (hydraulics), cistern
  (water), pneuma (air pressure), heat, charge (the spark), mainspring (the wards' bolts); plus rhythm/temper (the
  core), calm (per deck) and light (per hall).
* **Ten new hive stocks** with producers and consumers: haem, clot-silk, ichor, serum, bloom, brine, unction, dross,
  town-dust, crowns. Every old dead end gets a sink: gems, geodes, parts, money, stolen goods, `known_places`.
* **The Cantor allocates rested women by need x fit** (section 6): six blood products, five labour lines and seven
  mind-kinds compete for the same bodies; shortages set the weights; the Carousel's ledger sets the fit.
* **The factory moves people**: Throatway capsules between decks, the Carillon's calls for the hushed, conveyor lanes
  (Lavage floor, Carousel out-gates, Chute race, Drover's boom), self-feeding wards, a live census, a shift clock - and
  crews that scale per deck.
* **Repair, growth and decline are real**: wear and faults mended with clot-silk and chitin plates, broken devices regrown
  with bloom, new devices grown into reserved alcoves from the Lathe's plans, and a hive that runs dry declines.

```
 SURFACE  gate . pad . quarters (rest niches) . pens . MAW --+-- Surface Lock (Throatway)
                                                             |  the SPINE (Throatways)  the CORE (line shaft, sap main,
 DECK 1 -15  THE FOLD                                        |                          pneuma main, heat riser, Pacemaker)
   Intake Lane: Lavage Colonnade -> Grading Carousel -> out-gates      Tally count-room
   Shelf Wards (+ Gentling Chute, Lull Censers, Calling Carillon)      The Paddock: Drover's Ring
   Atelier of Faces: Skin Vat, Mimic Glass, Lexicon Well  <- Vault Hall (vaults, gullet, goods station)
   Flight Works: Spark Gallery (under the pad)                         Transport Racks (berths)
 DECK 2 -26  THE SANGUINE WORKS                              |
   The Clearing (Glass Kidneys) -> Sanguine Hall: Harvest Frames, Haem Orreries; Mill Gallery (Clot Spinnerets);
   Serum Room (Titre Presses); Lower Ward (Ichor Bellows) + aliens' Mending Hall; Root Hall (Root Bloom)
   Recovery Wing: Replenishment Orchard, Mending Arbour, Hush Cradles
   Quiet Halls: Choir Organ, Memory Loom, Echo Cistern, Murmur Conduit
   Cognition Vault: Nexus, Reckoning Lattice; Wrights' Studio: Mind's-Eye Lathe;  The Core: Pacemaker Lung
 DECK 3 -37  THE ENGINE DECK                                 |
   Coil Hall: Lumen Dynamo, Galvanic Strings (+ lumen pile)   The Kiln: Brine Sudarium
   Mill Hall: Endless Stair (line shaft foot)                 Galley Hall: Galley (sap pumps)
   Well Hall: Twin Yokes (cisterns)                           Lung Hall: Breath Mill (pneuma main)
   Loom Hall: Labor Looms + Atelier of Hands (Mirror Hands)   Gut and Garden: Palate, Nutrient Vines
   Deep Rock: Lithic Cocoons                                  Night Ward: Somnarium; Long Hall: Unction Shrouds
 every deck: the Long Throat corridor lit by Lumen Lanterns; a Spine station; belts -> gullet -> goods capsules
```

---------------------------------------------------------------------------------------------------------------------

## 1. How the concepts were screened

**Boundary screen** (every kind): nothing sexual or reproductive in mechanics or words; clothes always on (the misting
and sweating kinds keep her dressed); adults only (every put through `target_ok`; every new selection path - the
Carousel's routing, the Yoke's pairing, the Cantor's allocation - calls it again); nothing that cuts, scrapes, grafts or
marks: a needle line, a fingertip lancet or a dose through the sleeve is the most invasive act anywhere; no extraction
from bone, spine or lymph vessels (the bloom is collected from the blood, the ichor is a plasma filtrate); no lasting harm
to mind (hush, learned calls and home-gel comfort fade within days after release); the vital floor caps every new body
field; poses from the neutral list only; player verbs only inspect, care, sabotage, release, loot, cosmetic, each moving
toward less harm (no verb lengthens a hold or starts a draw).

**Machine screen**: a kind earns its place by making a line others need, consuming what another line makes, moving
people, or turning measured state into a decision. Isolated curiosities, soft modifiers with no consumer and concepts
whose product is distress itself were cut or merged (section 9).

Words: the text below avoids the scanned vocabulary; "herd-keeping" replaces the lens name where it would read badly.
Keys were checked against existing quoted identifiers in `sentient/` and `web/js/` (`lantern`, `spark`, `press`,
`hands`, `kidneys`, `ring`, `stair`, `conduit` collide with items, icons, organs, animations or blocks, so the keys are
`vigil`, `ignition`, `titre`, `mirrorhands`, `clarifier`, `drover`, `stepmill`, `murmur`). Names were checked against the
tests' prefix scan (`\b` + word, `tests/test_hollow.py:43-45, 114-129`, and `lust\w*` in
`tests/test_hollow_captive_mind.py:51-53`): the digest's "Lustral Kidneys" would fail it ("lust" at a word start), so the
kind is the **Glass Kidneys**; "Marrow Bloom" became **Root Bloom** for the boundary's sake. Implementers should run the
same scan over every new label, `describe`, line, `DESC` and doc row.

---------------------------------------------------------------------------------------------------------------------

## 2. The kinds at a glance

| # | key | name | deck / hall | slots | pose | makes | eats | cx |
|---|---|---|---|---|---|---|---|---|
| 1 | `throat` | Throatways | all / the Spine + wing stations | 1 a station | curled | transit (people, goods) | pneuma, sap, unction | H |
| 2 | `vigil` | Lumen Lantern | all / Long Throat, stair heads, doors | 1 | standing | light, sightings | - (no grid) | M |
| 3 | `carousel` | Grading Carousel | 1 / Intake Lane hub | 6 | standing | ledger, grade, bands, reflex, anatomy | torque | H |
| 4 | `tally` | Tally Spindle | 1 / count-room | 0 (fixture) | - | census, rounds, missing alarm | bands | M |
| 5 | `shelfward` | Shelf Ward | 1 / Shelf Wards | 12 a wall | free in niche | capacity, mainspring, disquiet, miasma | gel, cistern, sap | M |
| 6 | `chute` | Gentling Chute | 1 / dosing hall | 1 (+queue) | standing | titre priming, bloom tonic, hush/calm | town-dust, dross | M |
| 7 | `censer` | Lull Censer | 1 / over the wards | 0 (fixture) | - | ward calm | dross | M |
| 8 | `carillon` | Calling Carillon | 1 / central light-well | 0 (fixture) | (called: walking) | self-moving stock | hush, sap | MH |
| 9 | `drover` | Drover's Ring | 1 / the Paddock | 6 | walking | tone | torque | M |
| 10 | `lavage` | Lavage Colonnade | 1 / Intake Lane | 4 | walking | hygiene | cistern, torque, heat | H |
| 11 | `mimic` | Mimic Glass | 1 / Atelier of Faces | 1 | seated | mimic (Mask tell) | lexicon | LM |
| 12 | `lexicon` | Lexicon Well | 1 / Atelier of Faces | 1 | seated | lexicon; routes stolen goods | vault items | M |
| 13 | `ignition` | Spark Gallery | 1 / Flight Works | 4 | standing | charge (launch, black start) | torque | MH |
| 14 | `orrery` | Haem Orrery | 2 / Sanguine Hall | 1 | reclined | haem | brine, heat | MH |
| 15 | `spinneret` | Clot Spinneret | 2 / Mill Gallery | 1 | standing | clot-silk | ichor | M |
| 16 | `titre` | Titre Press | 2 / Serum Room | 1 | seated | serum | primed donors, heat | M |
| 17 | `bellows` | Ichor Bellows | 2 / Lower Ward | 1 | lying | ichor, raw lumen | cistern | M |
| 18 | `bloom` | Root Bloom | 2 / Root Hall | 1 | lying | bloom | ichor, heat | H |
| 19 | `clarifier` | Glass Kidneys | 2 / The Clearing | 1 | lying | clear captives, dross | cistern | M |
| 20 | `orchard` | Replenishment Orchard | 2 / Recovery Wing | 6 | reclined | fed, watered, refilled stock | gel, brine, cistern, haem | M |
| 21 | `arbour` | Mending Arbour | 2 / Recovery Wing | 2 | reclined + working | mended stock, medicine | geodes, clot-silk, ichor | M |
| 22 | `murmur` | Murmur Conduit | 2 / Quiet Halls | 1 | seated | calm (or hope) per deck | - | M |
| 23 | `lattice` | Reckoning Lattice | 2 / Cognition Vault | 6 | seated | reckon (missions) | known towns, places | M |
| 24 | `lathe` | Mind's-Eye Lathe | 2 / Wrights' Studio | 1 | reclined | designs (upgrades, growth plans) | stolen tools | H |
| 25 | `pacemaker` | Pacemaker Lung | 2 / the Core | 4 | reclined | rhythm, temper | calm | M |
| 26 | `galvanic` | Galvanic String | 3 / Coil Hall | 8 | seated | power, lumen cells, heat | brine, cistern, charge | MH |
| 27 | `stepmill` | Endless Stair | 3 / Mill Hall | 6 | walking | torque, heat | crowns, unction | M |
| 28 | `galley` | Galley | 3 / Galley Hall | 8 | working (rowing) | sap, heat | crowns, unction | M |
| 29 | `yoke` | Twin Yoke | 3 / Well Hall | 2 | standing | cistern, heat | crowns, unction | M |
| 30 | `sudarium` | Brine Sudarium | 3 / The Kiln | 4 | seated | brine | heat, cistern | MH |
| 31 | `breathmill` | Breath Mill | 3 / Lung Hall | 8 | seated | pneuma; exhaust to the vines | - | M |
| 32 | `mirrorhands` | Mirror Hands | 3 / Atelier of Hands | 1 | working | hand-pattern library | - | M |
| 33 | `palate` | Palate | 3 / Gut and Garden | 1 | reclined | gel, gel quality, home gel | food items | M |
| 34 | `somnarium` | Somnarium | 3 / Night Ward | 4 | lying | rested workers, shift clock | - | M |
| 35 | `shroud` | Unction Shroud | 3 / Long Hall | 1 | lying | unction | heat | LM |

cx: L low, M medium, H high (LM, MH between). Most one-slot blood kinds are built in rows.

---------------------------------------------------------------------------------------------------------------------

## 3. The kinds

Each entry: alien name; deck and hall; source concepts; what the hive uses her for and what it yields; inputs and
outputs (indicative rates, game hours unless noted); slots; pose; the player's controls by theme; who tends it;
complexity; the boundary rework applied.

### Deck 1 (-15): The Fold

**3. `carousel` - Grading Carousel** (Ithaerek-Varr, 'the turning that weighs'). Intake Lane hub. Sources #49 + #14
Assay Pillar + #28 Reflex Harp + #66 Anatomy Lantern.
The factory's sorting brain. Six standing cradles on a disc turned by the line shaft carry every newcomer - and every
captive again after three game days in rotation - past six stations: the plate (height, weight: build), the lancet
hollows (a few drops from a fingertip: blood type, haemoglobin, platelets, plasma, titre, marrow readiness), the breath
bar (grip, a held note: stamina, voice), the startle bell (a sharp sound behind her and how fast she settles: nerve - and
every new subject feeds the hive's reflex study), the lantern (a schematic of her bones and heartbeat drawn beside her:
the anatomy study) and the bander (a chitin band over her sleeve, twin to a bead on the Tally Spindle). Its ledger is
what the Cantor allocates by; its out-gates send her toward the line she fits.
In: torque (under 0.3 a Keeper turns it by hand, slowly), power 0.01 a slot, newcomers and stale ledger entries.
Out: `med.grade` {build, stamina, voice, nerve, mind}; `hive.ledger[nid]` {bt, hb, plt, plasma, titre, marrow, hygiene,
tone, hush, t}; `study.reflex` (+0.04 a new subject: a Reaper's freeze and lash); `study.anatomy` (+0.06 x novelty: body
kinds yield more inside their own safeties); a band.
Slots 6. Pose standing (back to a cradle-plate, wrists in loose cuffs at her sides, feet on the plate).
Controls: inspect (the ledger, each station's reading, her planned route); care (halt the disc, mute the startle bell,
mark her unfit - her next route is rest); sabotage (jam the disc; corrupt a ledger entry - the hive misroutes her toward
lighter work or none); release (unclip a cradle at an out-gate); loot (take a band); cosmetic (the lantern's colour).
Tended by Keepers (load, receive at the gates), Wrights (lancets, bells); read by the Cantor. Complexity high (moving
slots: `body_at` by the disc's angle, station phases).
Rework: fingertip drops only, no lasting mark; the startle is a sound, never a blow or a jet at the face; the anatomy
chart is a schematic beside her, never her body's surface; in v2 hives the band replaces the Maw's burned mark.

**4. `tally` - Tally Spindle** (Nyrouss-Esk, 'the count that does not sleep'). The Keepers' count-room off the hub.
Source #50.
A fixture: a tall turning abacus of lumen beads, each the twin of a band, glowing with its wearer's live state - green
well; amber hungry, thirsty, cold or foul; red drained or injured; violet sedated or asleep; dim out of reach. The hive's
live census between gradings: Keepers' rounds are called from it (amber to the Orchard or a bowl, foul to the Lavage,
low tone to the Ring, red to the Arbour), the Carillon's rounds follow it, the Cantor's allocation reads it, and a bead
going dim raises the missing alarm with her last place.
In: bands, power 0.005. Out: `hive.census` {band: nid, colour, deck, t}; Keeper round candidates; `on_alarm("missing")`.
Slots 0. Controls: inspect (find anyone by name, town or kin: her deck, device and state - the player's best tool for
finding kin); sabotage (dim a bead: a false missing alarm draws Keepers away; tangle the spindle: rounds stop a game
hour); loot (spare bands); cosmetic (bead palette). Keepers, the Cantor. Complexity medium.
Rework: the band is a removable bracelet over the sleeve.

**5. `shelfward` - Shelf Ward** (Azoul-Oss, 'the shelving of the stock'). The Shelf Wards (two galleries).
Sources #58 + #48 Treadle Pens.
The herd's home between stations, cheaper than a berth and colder than a pen: facing walls of bone niches in two tiers
(a fixed bone catwalk to the upper), each shut by a sliding grille, no restraint, spouts dripping gel and water. Every
niche floor is a sprung treadle: each step she takes winds the ward's grille springs, so the herd's own restlessness holds
the grilles shut through a power failure - and stillness chosen together lets the springs run down. Its two ward values
steer the herd-keeping: disquiet (summed from occupants' modes) brings the Censer's haze or the Murmur's voice; miasma
(crowding x (1 - mean hygiene)) brings a Lavage round.
In: gel 0.02 pod an occupant-hour, cistern, power 0.001 a niche, sap (grille lifts). Out: holding capacity (counted with
the pens'); mainspring (+0.004/h per woman moving; 0.1 wind holds the grilles one game hour after a power failure);
disquiet; miasma.
Slots 12 a wall. Pose free in her niche: seated, lying, curled or standing at the grille (the pen's loose mind; knock,
whisper, sing, comfort through the grilles).
Controls: inspect (grille board: who, mood, hunger, bead colour; the whisper log); care (warm the ward, open the
spouts); sabotage (bleed the springs - the grilles fail open at the next power failure; jam a grille open); release (a
niche's tumbler sequence; a whole tier with a sigil, alarm by count); cosmetic (lamp warmth).
Keepers (orders in and out, bowls when the spouts run dry), Sentinels (the floor), the Cantor (reads disquiet, miasma).
Complexity medium.
Rework: no moving gantry (a fixed catwalk with stairs, nav-safe); every niche long enough to lie flat; the ward kept at
18 C or more; the springs are wound only by her own free movement.

**6. `chute` - Gentling Chute** (Skaenn-Arath, 'the narrow'). The dosing hall at the head of the wards. Sources #60 +
#3 Fever Thorn.
The herd's daily dosing race and the first stage of two lines. Each captive walks up a padded chute whose ribs close
evenly on her shoulders and shins while a thorn on a jointed arm doses her upper arm through the sleeve: antigen ground
from the town-dust the units carry home (a day of mild fever, then her titre climbs for the Titre Press, peaking in
about five days), the Root Bloom's mobilising tonic (ready in two days), hush or calm from dross, or an appetite draught.
The schedule is the Cantor's: it primes donors days ahead of the presses and the bloom beds.
In: town-dust (antigen), dross (hush, calm), power 0.005. Out: `med.titre` priming (first dose to 0.5, a booster to
0.9), `med.marrow` (mobilised), hush +0.03 or calm (sedation 0.2 for 20 min), appetite, `med.dose` log.
Slots 1 (a queue rail of six walking up). Pose standing.
Controls: inspect (dose log, queue, her titre and readiness); care (skip her dose; flush - saline instead of hush);
sabotage (spoil the antigen batch; jam the ribs open); release (open the side gate); loot (take a dose case); cosmetic.
Keepers (drive the round), Wrights (the thorn arm), the Cantor (schedule). Complexity medium.
Rework: a needle prick through the sleeve only; the fever mild (<= 38.3 C, one day); the vital floor cancels any dose for
a fevered, weak or sedated woman; no mark.

**7. `censer` - Lull Censer** (Vohra-Iru, 'the slow breath'). Hanging over each ward gallery and the deep pens. Source #59.
A fixture that listens to a ward's disquiet and, when it rises, breathes a sweet haze that dulls fear and slows bodies
for about two clock minutes, each breath spending dross. Cheap quiet at a price: sedated blood sets cloudy gems and
poorer cells, and drugged minds read slowly, until the Glass Kidneys clear them - and the Kidneys' dross is what the
Censer burns.
In: dross (a charge per four breaths), disquiet. Out: haze (radius ~10: sedation <= 0.35 for 120 s, fear x0.7, stress
-0.05; knocking stops); ward calm.
Slots 0. Controls: inspect (charge, disquiet, breaths); care (cap it; purge - fresh-air vents clear the haze three times
faster); sabotage (crack the reservoir); loot (the dross charge); cosmetic (haze tint).
Wrights (refill), the Cantor. Complexity medium.
Rework: sedation capped at 0.35 for two minutes; never on a woman already over 0.5; the Hollow immune.

**8. `carillon` - Calling Carillon** (Vesirn-Ohm, 'the bells that move them'). The Fold's central light-well (muffled
through the decks). Source #62.
The herd moves at bells. Bone chimes ring patterns the hushed were taught while they lay in the Hush Cradle - to the
troughs, to the chute, to the round, to the arches, to the station, to sleep, to work - and a captive with hush >= 0.35
who knows the pattern and is loose (an open grille on a round, a pen door, a hall) walks there herself, slow and dazed,
on the portal graph. Rounds and shift changes happen without a Keeper's hand; humming over the bells, a friend's voice or
the Murmur's slipped hope breaks the pairing.
In: hush and learned pairings (cradles, Chute, Palate's home gel), the Tally's rounds and the Somnarium's shift clock,
sap (grilles open for a round), power 0.005. Out: self-moving stock (a "called" walk); Keeper-hours saved
(`stats.called`).
Slots 0 (the called walk: walking). Controls: inspect (schedule; who answers which call); sabotage (muffle the bells;
crack a chime - one call lost); release (ring "to the lock": the hushed of the deck walk to the Surface Lock, alarm
+0.3); cosmetic (volume).
Keepers (schedule), Wrights (tune), the Cantor. Complexity medium-high.
Rework: hush and pairings fade after release (hush drifts to 0 within days outside, the patterns with it).

**9. `drover` - Drover's Ring** (Zhouveth-Kael, 'the round'). The Paddock, under a grated light-shaft to the courtyard.
Sources #54 + #64 Marionette Frame.
A horse-walker for people. A great boom turned by the line shaft leads six women round a track on soft wrist cords
under real daylight; the weakest walk at a supported arm (forearms on a padded bar, her steps guided). Stock kept still
for days loses tone, and tone is what the labour halls run on: the wheel, the stepmill, the galley and the yoke all
yield by it. It is also where the herd talks, looks up at the sky and hopes.
In: torque, power 0.002. Out: `med.tone` +0.08/h to 1.0 (+0.1/h to 0.7 at the supported arm); stamina; hope.
Slots 6. Pose walking.
Controls: inspect (tone, stamina, pace); care (slow the boom; stop it; a rest at the bar); sabotage (jam the boom);
release (slip the wrist cord: she walks free into the paddock); cosmetic (shaft light).
Keepers, Wrights. Complexity medium (circular moving slots).
Rework: no harness on the body - a padded bar for the forearms; pace capped by her energy; the boom stops for anyone who
stumbles.

**10. `lavage` - Lavage Colonnade** (Sseithl-Rau, 'the rinsing walk'). The Intake Lane between the Surface Lock station
and the Carousel (a short second colonnade at the wards' head in large hives). Source #52.
Herd hygiene as a conveyor. Four women at a time walk a slow scale-floor, turned by the line shaft, through eight ribbed
arches that mist them with warm water, then a warm-air arch dries them; their clothes stay on. Foul stock is what infects
at the needle lines, so newcomers and every foul ward pass through before the blood line.
In: cistern 0.02 a pass (half recovered from the settling sac), torque (floor; under 0.3 they walk it on foot), heat,
power 0.002. Out: hygiene +0.55 a pass (to 0.95), infect -0.1 every part, a ward's miasma down.
Slots 4 (moving along the track). Pose walking (a loose wrist loop on an overhead guide rail).
Controls: inspect (hygiene, wet, temperature per walker); care (warm the mist; halt the line; full dry arch); sabotage
(jam the floor; vent the mist); release (open her loop at the side gate); cosmetic (arch glow).
Keepers (load), Wrights (arches). Complexity high (holds moving along a track; wet/dry pipeline).
Rework: always clothed - a clothed mist and a drying arch, her clothes never removed; no scrubbing contact; the mist warmed.

**11. `mimic` - Mimic Glass** (Zheisk-Esk, 'the glass that learns faces'). The Atelier of Faces beside the Skin Vat.
Source #32 (with #71's aim).
A grown face does not know how to move: it stares, blinks wrong, smiles late - the tell. A Mask sits behind a tall oval
of one-way glass and talks with her in her town's words; a veil of filaments a hand's breadth from her face (never
touching it) records every movement - recognition, doubt, a held-back smile - into reels the Masks wear.
In: a Mask at the glass, lexicon (better talk, more expressions), power 0.01. Out: `study.mimic` +0.06/h (decays 0.05 a
game day): a Mask's tell x(1 - 0.4 mimic), suspicion's growth x(1 - 0.25 mimic); a reel.
Slots 1. Pose seated.
Controls: inspect (what the Mask learns); care (rest; dim the glass); sabotage (scratch the reel); release; loot (take a
reel: shown to a town's watch it raises suspicion of that Mask); cosmetic.
Masks, Wrights. Complexity low-medium.
Rework: no images of fear or grief - she is talked with, not shown distress; nothing touches her face; her will (a
blank face) spoils the reel.

**12. `lexicon` - Lexicon Well** (Ithaex-Venn, 'the well of words'). The Atelier, under the Vault Hall (items come by a
chute). Source #25.
Where the vault's dead goods become economy. Tendrils set one stolen thing at a time on a tray before a seated woman and a
horn records what she calls it - streets, tools, dishes, the greeting at the baker's - so a Mask working her town talks
like its men. Then the Well routes the item on: food by goods capsule to the Gut, tools to the Lathe's reference shelf,
coins to the Masks' cover purse, valuables to the Masks as lure-trade bait. Her lies become a Mask's slips in town.
In: vault items (a vault read), power 0.01. Out: `study.lexicon[town]` +0.08/h (decays 0.05 a game day): slips x(1 -
0.6 lexicon), small talk fits (lure willingness +0.1 x lexicon); stolen goods routed to their sinks.
Slots 1. Pose seated (a lectern-chair).
Controls: inspect (what has been learned; the queue and each item's owner); care (rest her voice; water); sabotage (salt
the record - the last hour's words spoil); release; loot (take items from the tray and return them to their owners);
cosmetic.
Drones (carry from the vaults), Masks (listen to the horn), Wrights. Complexity medium. Rework: none needed.

**13. `ignition` - Spark Gallery** (Azaesh-Kael, 'the raised field'). The Flight Works under the pad; its spire rises
beside the pad. Source #36.
A lumen factory needs one great spark, twice over: to ignite a harrow-ship's drive at launch and to black-start the coils
after a power failure. Four women stand on insulated pedestals, hands on glass globes, while silk-wound rollers on the
line shaft build a static charge in them and in the spire; their hair lifts and the hall crackles. A calm woman holds
charge best; damp air bleeds it (the Kiln and the Lavage must be kept away).
In: torque, dry air, power 0.01. Out: `lines.charge` 0..1 (full in ~2 game hours): a launch spends 0.6 (no charge, no
launch); a black start spends 1.0 (after a power failure a deck cannot climb past 0.05 until sparked, unless walkers spin
the wheel).
Slots 4. Pose standing.
Controls: inspect (charge, each woman's comfort); care (bleed the charge slowly through the rods); sabotage (ground the
globes - no launch tonight); release (lift the hand-straps once bled); cosmetic (spire glow).
Pilots, Wrights. Complexity medium-high (new gates in `ufo.launch` and power recovery).
Rework: the charge discharges only through the spire and ground rods, never through a person; a tingle at most.

### Deck 2 (-26): The Sanguine Works

**14. `orrery` - Haem Orrery** (Morauveth-Ulm, 'the turning red'). Sanguine Hall, beside the frames. Sources #1 + the
bank of #13 Concordance.
The factory's flesh is half alive - glands, membranes, tendril pipes - and needs red cells the Hollow cannot make. Under
great turning rings of glass canisters a reclined woman gives packed red cells while her plasma and a saline wash go
back; the hive's veins carry them through every living device, and a bank keeps a reserve the Orchard can give back to
drained donors. It competes with the Harvest Frame for the same women.
In: a rested donor (ledger: haemoglobin high, type known), brine (the wash), heat, power 0.02. Out: haem, 1 unit per
100 ml (58 ml/h, <= 290 ml a session): perfusion (a unit per four occupied flesh devices a game day keeps their output at
1.0-1.15, without it 0.85); the transfusion bank.
Slots 1. Pose reclined (35 degrees, a line in each inner elbow).
Controls: inspect (haemoglobin, bank, perfusion map); care (ease the draw toward its floor; return the last canister);
sabotage (spin down the rings; crack an empty canister); release; loot (haem flask); cosmetic (ring glow).
Wrights (restart, hive-only), Keepers, the Cantor. Complexity medium-high (new `med.hb`, perfusion multiplier).
Rework: needle lines only; the draw stops at a haemoglobin floor and the session cap; only a rested, fed, cleared donor.

**15. `spinneret` - Clot Spinneret** (Thyssa-Kael, 'the binding thread'). The Mill Gallery off the Sanguine Hall. Source #2.
Every repair the factory makes costs silk. A woman stands in a tall frame, arms low on bone spars, a line in each inner
elbow; platelet-rich plasma, set by a gland's broth of ichor, is spun into fibrin thread that contracts as it sets -
clot-silk. Wrights spend it on faulted and broken devices, breached walls, torn tubes; the Arbour dresses wounds with it.
The two facing rows are a whispering mill where the women talk across.
In: a donor (ledger: platelets), ichor, power 0.01. Out: clot-silk, a bobbin per 1.5 game hours (~120 ml/h
platelet-rich plasma).
Slots 1. Pose standing (back to a curved board, arms low at ~30 degrees on spars).
Controls: inspect; care (ease the draw; lower the spars to rest her arms); sabotage (snarl the spool; foul the gland -
the next bobbins spoil); release; loot (a bobbin: a dressing that stops bleeding); cosmetic.
Wrights, Keepers. Complexity medium (the frame's draw model at another rate; `med.plt`).
Rework: draw-and-return only; stops at a platelet floor so her own clotting stays safe.

**16. `titre` - Titre Press** (Zhouvex-Esk, 'the drinking sponge'). The Serum Room off the Sanguine Hall. Source #4
(with #3's priming moved to the Chute).
The Hollow are sterile and have no immunity; every unit that walks the surface brings its sicknesses home. A woman the
Chute primed days earlier sits in a tall chair while her plasma runs through a column of living sponge that binds her
antibodies and returns the rest; eluted, they are serum - black vials a Seeker, Reaper, Pilot or Mask takes before going
out. Missions bring home town-dust, dust becomes antigen, antigen becomes titre, titre becomes serum, serum sends
missions out: a multi-day loop only the Cantor's planning keeps full.
In: a primed donor (titre >= 0.4), heat, power 0.01. Out: serum, 3 x titre doses a session (3 game hours): a dosed unit
stays well on the surface; an undosed one comes home blighted (mends x0.5 for a game day, so the niches drink more
ichor) and a Mask's face wears x1.5.
Slots 1. Pose seated.
Controls: inspect (titre curves, serum stock, who is primed); care (ease the flow); sabotage (sour the eluate);
release; loot (serum vial); cosmetic.
Wrights (elute), the Cantor (schedule with the Chute), the mission castes (take doses). Complexity medium.
Rework: draw-and-return; <= 1.5 plasma volumes processed a session; the priming fever mild and bounded.

**17. `bellows` - Ichor Bellows** (Uloura-Seth, 'the breathing sleeves'). The Lower Ward, beside the aliens' Mending
Hall. Source #7.
The Hollow mend in a bath of ichor - the clear fraction of human plasma, with a trace of lumen. Rows of women lie on open
ribbed beds while segmented sleeves over their sleeves breathe slowly from wrist to shoulder, and a single line draws
plasma that a membrane filters into ichor, the rest returned. The aliens' own healing, the Spinneret's gland, the Bloom's
flasks and the Arbour's resin drink it: every alien the player wounds becomes a burden on the women.
In: a donor (plasma deficit low), cistern, power 0.005. Out: ichor ~35 ml/h (<= 300 ml a session): rest niches mend x1.6
while it lasts; the gland, the flasks, the resin; raw lumen +1 per 150 ml.
Slots 1 (beds in rows of 6-10). Pose lying (supine, a bolster under the knees, arms at her sides in the sleeves).
Controls: inspect; care (slow the sleeves; return the last draw); sabotage (puncture the ichor tank); release; loot
(ichor vials); cosmetic (sleeve glow).
Keepers, Wrights; wounded units at the niches. Complexity medium.
Rework: the "lymph" is a plasma filtrate drawn through a line in the inner elbow - no cannula into lymph vessels; the
sleeves only press over the clothes.

**18. `bloom` - Root Bloom** (Oruiranx-Arath, 'the root of the hive'). The Root Hall at the far end of the Sanguine Hall.
Source #12 (renamed from "Marrow Bloom").
The hive grows - its devices, walls and organs are grown - and growth needs living stem cells. The Chute's tonic moves
stem cells from her marrow into her blood over two days (a dull ache in the bones, eased); then she lies four hours under
hanging flasks of living glass while a slow apheresis gathers them. Three bloom let a Wright grow a new device into an
unbuilt alcove of the blueprint over a game day (what grows is the Cantor's choice from the Lathe's plans and its
shortages); one bloom regrows a broken device.
In: a mobilised donor (ledger: marrow readiness), ichor (the flasks), heat, power 0.02. Out: bloom, 1 a cycle; growth
costs 3 bloom + 6 chitin plates + 2 neural silk + a gem or geode core; regrowth 1 bloom + 2 clot-silk.
Slots 1 (2-3 beds). Pose lying.
Controls: inspect (cycle phase, flasks, growth queue); care (ease the draw); sabotage (chill the flasks - the bloom dies
and the draw stops); release; loot (bloom flask); cosmetic.
Wrights (grow devices), the Cantor (chooses), Keepers. Complexity high (two-phase schedule; runtime growth).
Rework: peripheral-blood collection only - no puncture of the bone; the tonic is a needle prick at the Chute; the ache
bounded; renamed so nothing suggests extraction from the bone.

**19. `clarifier` - Glass Kidneys** (Thaetesh-Esk, 'the clearing'). The Clearing at the head of the Sanguine Hall.
Source #63.
Drugs spoil the hive's products: a sedated woman's plasma sets cloudy gems, a drugged mind reads slowly under the Memory
Loom, a dulled donor gives poor cells. Two great glass organs packed with grey gill-fronds drink sedatives and toxins
from her blood (out one line, back the other); what they keep crystallises into dross - the very charges the Censer and
the Chute breathe and dose back into the herd, and the Hush Cradle's vapour. Pliant or clear: the Kidneys are the
bottleneck between.
In: a sedated or drugged captive, cistern, power 0.01. Out: a clear captive (sedation and toxin to 0 in ~1 game hour);
dross, 1 crystal a session (8 make a Censer charge set).
Slots 1. Pose lying (supine, arms a little out on armboards).
Controls: inspect; care (rinse the lines; warm); sabotage (clog the fronds - the circuit returns her blood and stops);
release; loot (dross crystals); cosmetic.
Keepers, Wrights (fronds). Complexity medium.
Rework: draw-and-return only; <= 250 ml outside the body at once.

**20. `orchard` - Replenishment Orchard** (Kaeul-Nai, 'the refilling grove'). The Recovery Wing beside the Hush Cradles.
Sources #51 + #13 Concordance (as transfusion from the bank).
Feed, water and refill the herd by vein. Six reclined couches under hanging glass gourds: a fine line in the inner
forearm gives thinned gel, saline and warmth - ending the refusers' and the unfed workers' slide - and, for a donor
drained at the frames or the Orrery, a type-matched transfusion from the haem bank, so she is fit to give again in half
the time. Its capacity, with the cradles', sets how fast the whole blood line turns.
In: gel 0.05 pod/h a couch, brine 0.1/h, cistern, haem 1 unit a transfusion, power 0.005. Out: hunger and thirst to
~0.2, starvation and dehydration harm healed x3, temperature >= 36.6, plasma deficit recovering x2 (x4 with haem).
Slots 6. Pose reclined.
Controls: inspect (each couch's drip, her vitals); care (open a drip to full; warm; return fluids - a transfusion while
haem is banked); release (lift the line); loot (a drip flask - food and water for a weak captive on the way out);
cosmetic (gourd glow).
Keepers (bring and take), Drones (gel and brine). Complexity medium.
Rework: a needle line only; transfusion only to a matched type and never past her full volume.

**21. `arbour` - Mending Arbour** (Thovaul-Ulm, 'the knitting lattice'). The Recovery Wing. Sources #56 + #70 Physic Table.
Repair damaged stock. On a sloped board under a lattice of slow machine hands a fracture is set and held in an external
splint cage of callus-resin (geode dust set with ichor), wounds are dressed with clot-silk, bone fed. A second place at
its side seats a captive with healing skill: the lattice watches her hands, her care mends faster, and the hive learns
medicine (the cradles and the Arbour mend better after). It closes the Lithic Cocoon's loop - the cocoon leaches bone,
its geodes mend it - and returns recaptured and broken workers to the halls.
In: geodes (one a fracture, as dust), clot-silk (one a dressing), ichor (resin), power 0.005. Out: a fracture set at
once and knit to 80% hp in ~6 game hours; bleeding -80%, infect -0.08/h; bone +0.02/h; `study.medicine` with a healer.
Slots 2 (patient; healer). Pose reclined (patient); working at a station (the healer, standing at the board).
Controls: inspect (injury chart; healer's skill); care (ease pain with a draught from the vaults; warm); release (open
the cage - the splint goes with her); loot (the existing `splint` item, clot-silk dressings); cosmetic.
Keepers, Wrights, the Cantor (routes healers). Complexity medium.
Rework: external splints and dressings only - no cutting, nothing set into the body; never the chest or hips; the healer's
place can only heal.

**22. `murmur` - Murmur Conduit** (Arehhl-Iru, 'the soft throat'). An alcove at the hub of the Quiet Halls; speaking-veins
run to the holding halls of every deck. Sources #31 + #65 Consoler.
Panic is waste: a frightened donor draws poorly, a frightened voice breaks the chord, a frightened ward knocks.
Frightened women calm to a calm woman's voice, never to the Hollow's. A soother repeats soft words from the hive's script
and the veins carry her voice into the halls. What she says is hers: the script, or hope slipped into it - a name, a
rumour of a rescuer, where the lock is - and the hive notices only that the halls do not calm as they should.
In: a calm captive (nerve grade; a voice kept by the Echo Cistern helps), power 0.005. Out: `lines.calm[deck]` (each
listener fear -0.02 a phrase, panic modes less likely, fewer struggles and faults) or hope (her will "hope": hope rises,
calm less).
Slots 1. Pose seated (a speaking cowl open at the face).
Controls: inspect (what she says; each hall's calm); care (water; rest her voice); sabotage (cut a vein - that hall hears
nothing); release; cosmetic (vein glow).
Keepers; the Cantor (reads calm, replaces a soother whose halls stay restless). Complexity medium.
Rework: none (voice only); sessions <= 3 game hours (hoarseness floor).

**23. `lattice` - Reckoning Lattice** (Kaeyrek-Tesh, 'the ring that counts'). The Cognition Vault beside the Nexus.
Source #21.
The Cantor's will is slow and narrow; human brains are fast guessers. Six women sit in a ring of bone thrones, fine
filaments resting on their hair, around a floating problem - the hive's sums: when a town's watch is thinnest, which road
is empty at dusk, how far the ship can fly on what it holds. Consensus sharpens every mission; quiet collusion (agreeing
on wrong answers) saves people outside.
In: six minds (mind grade), what the hive knows (towns, `known_places` - its first reader -, sightings, serum and charge
stocks), power 0.03. Out: `study.reckon` 0..1 (+0.05 a mind-game-hour of consensus, decays 0.2 a game day): raid odds
x(1 + 0.5 reckon), lure odds x(1 + 0.3), a stalk set on the darkest stretch, a launch at the sleepiest hour; collusion
-> false sums (missions misfire).
Slots 6. Pose seated.
Controls: inspect (the current problem: the next planned taking, which the player can carry to the town); care (lift the
filaments for a rest); sabotage (feed it a false sum); release; cosmetic.
The Cantor, Wrights. Complexity medium.
Rework: the filaments rest on the hair; sessions <= 4 game hours; headache bounded.

**24. `lathe` - Mind's-Eye Lathe** (Vesisk-Ithe, 'the slate that imagines for us'). The Wrights' Studio off the Cognition
Vault. Source #29.
The Hollow cannot imagine; they grow only what they have grown before. A woman reclines facing a slab of pale, clouded resin where
fragments of an alien machine are shown; what her mind completes, filament whiskers at her temples draw out as glowing
lines. Upgrades, the Wrights' speed and the growth plans are designed by captives - and a designer's quiet flaw is a
slow-burning sabotage.
In: a curious or clever mind, the bottleneck the Cantor names from its shortages, stolen tools as references (from the
Lexicon Well, one worn out a design), power 0.02. Out: `study.designs` (+0.15/h; 1.0 a design): an upgrade at the
bottleneck device (+10%), a growth plan (which kind grows into which alcove), Wrights' repairs x1.3; a flaw (her will
"flaw") becomes a later fault in the upgraded device.
Slots 1. Pose reclined.
Controls: inspect (the design in progress; the growth queue); care (rest); sabotage (smear the slate); release; loot (a
design slate: the hive's plan of its halls); cosmetic.
Wrights (apply designs), the Cantor. Complexity high (designs applied to devices, growth).
Rework: the whiskers rest on the skin at the temples, never piercing; headache bounded.

**25. `pacemaker` - Pacemaker Lung** (Azuul-Ohm, 'the lung of the choir'). The Core shaft through every deck; the
pacers' ring on deck 2. Sources #30 + #78 Inmost Heart.
A factory's pumps, belts and glands must move in one rhythm or they fight. At the core four women breathe in time with a
great bellows-lung; their slow breath and heartbeats set the pace of every belt, pump and gland in the hive, and their
fear becomes the hive's temper: calm pacers, a steady factory and a slow, patient hive; frightened pacers, stutters in
every line and a quick, sharp-eared hive.
In: four calm captives (nerve grade), the Murmur's calm on deck 2, power 0.01. Out: `lines.rhythm` (mean calm x
synchrony): every device's output x(0.85 + 0.25 rhythm); `lines.temper` (mean fear): the castes' decision interval
x(1.2 - 0.4 temper), hearing +20% x temper; a pacer's panic -> a stutter (fault chance) in the lines.
Slots 4. Pose reclined (deep throne-seats; a breathing mask on a hose).
Controls: inspect (the factory's pulse; each pacer's breath); care (warm; let the lung follow their own pace; lift a
mask to rest); sabotage (still the lung - the masks lift, every line drops to 0.85 and stutters); release; cosmetic
(lung glow, sound level).
Wrights, Keepers, the Cantor (picks pacers). Complexity medium (global multipliers).
Rework: the mask follows her natural breath and never paces it faster; free air on any distress.

### Deck 3 (-37): The Engine Deck

**26. `galvanic` - Galvanic String** (Khaessa-Iru, 'the strung'). The Coil Hall. Source #34.
Baseload power beside the walking wheel. Each seated woman is a cell: her forearms rest in warm brine-gel troughs
(sleeves and all), resin plates draw the faint potential of her nerves through lumen-doped coils, and eight cells are
wired in series - the voltage adds, the weakest cell sets the current, one open cell drops the whole string. Surplus
charges lumen cells in the pile, the hive's real battery.
In: eight captives, brine (troughs), cistern, charge (a restart after an open). Out: power 0.075 x closed cells x the
weakest cell's quality (a fresh string ~0.6, as much as 1.7 walkers); surplus -> lumen cells; heat.
Slots 8. Pose seated (a stool in a half-shell, forearms in the troughs).
Controls: inspect (the series panel: each cell, the weakest); care (warm the troughs; bridge a cell so one woman can be
lifted out without dropping the rest); sabotage (open the string - the whole string drops); release (bridge, then free);
loot (charged lumen cells from the pile); cosmetic.
Wrights (bridge, restart), Keepers, the Cantor. Complexity medium-high (series rule, bridging, a series panel).
Rework: the current through her is imperceptible; trough temperature capped; sleeves stay on.

**27. `stepmill` - Endless Stair** (Voira-Esk, 'the climb without end'). The Mill Hall at the foot of the line shaft.
Source #41.
A long drum of paddle-steps turned as crowned women climb it in narrow stalls (they hear but cannot see each other); its
axle is the factory's line shaft, rising through the core to every deck: it turns the belts that carry goods to the
gullets, the Grading Carousel, the Drover's Ring, the Lavage floor and the Spark Gallery's rollers. When the climbers
stop, the factory's mechanical motion stops with them.
In: six crowned climbers (stamina and tone grade), crowns, unction (bearings), power 0.005. Out: `lines.torque` (~0.15 a
climber): belts 0.4-1.4 blocks/s (under 0.3 they stop and Drones carry by hand); the Carousel, the Ring, the Lavage
floor, the rollers; heat.
Slots 6. Pose walking (climbing in place, hands on a rail).
Controls: inspect (energy, strain, the torque map); care (slow the drum; stop a stall); sabotage (jam the drum); release
(prise the crown, open the stall); cosmetic.
Keepers (staff), Wrights (unjam - hive-only; oil), the Cantor. Complexity medium (crowned labour as the wheel).
Rework: crowned like every labour kind; pace held to her energy (the stall stops at the energy floor); shifts end at
strain 0.55; fed after (Orchard), slept (Somnarium).

**28. `galley` - Galley** (Kaeirax-Rau, 'the rowing dark'). The Galley Hall. Source #43.
The hive's hydraulics - the seal-doors' rams, the wards' grille lifts, the Throatway irises - run on sap pressure.
Crowned women row in two facing rows on bone benches; the oars turn a crankshaft of bone that drives the sap pumps. They
row in the dark to hold their own prison shut, and when they slow, the doors go slack.
In: eight crowned rowers, crowns, unction, power 0.005. Out: `lines.sap` (~0.11 a rower): >= 0.5 the seal-doors hold
locked; < 0.25 a door's rams go slack and it can be forced; grilles and irises move; heat.
Slots 8. Pose working at a station (seated rowing).
Controls: inspect (the pressure map of the doors); care (slow the stroke; rest a row); sabotage (open the relief valve -
sap falls, the doors go slack: a way through); release (prise the crown, slip the wrist loops); cosmetic.
Keepers, Wrights, Sentinels (answer slack doors). Complexity medium.
Rework: crowned; stroke paced to her energy; shift ends at strain 0.55; soft wrist loops.

**29. `yoke` - Twin Yoke** (Eshoul-Kael, 'the two who lift'). The Well Hall over the aquifer. Source #44.
The factory's water: a great rocking beam with a woman at each end - as one steps down the other rises - drives the
well's piston into the cisterns. The hive pairs women by what it knows of their bonds (kin, friends from one town),
because pairs who care lift most: when one tires the other may carry for both, or both may stop and wait for a Keeper.
In: two crowned captives paired from the lure profiles and the Memory Loom (`target_ok` at pairing), crowns, unction.
Out: `lines.cistern` +0.15/h a beam (a drinking reserve no shortfall reaches; above it the processes); heat.
Slots 2. Pose standing (stepping; a yoke-bar across the shoulders, hands on its grips).
Controls: inspect (the bond, who carries, the cisterns); care (ease the bias; lock the beam level - both rest); sabotage
(foul the check valve - the pump lifts nothing, the reserve stays); release (unyoke one: the beam locks level first so the
other never carries alone); loot (draw water); cosmetic.
Keepers (pair; part a defiant pair), Wrights, the Cantor (staffs below cistern 0.4). Complexity medium.
Rework: crowned like every labour kind (the crown keeps the rhythm, her care decides who carries); the beam locks level
when either one's energy falls under 0.1.

**30. `sudarium` - Brine Sudarium** (Esheirn-Oss, 'the salt kiln'). The Kiln beside the Coil Hall, on the engines'
waste heat. Source #5.
Lumen runs through the conduits as a charge in salt fluid, and salt is scarce underground. Four women sit on a long
ribbed bench in warm fog; their sweat runs down grooved ribs to pans where it boils down to brine; beside each head a
drip-spout of salted water she may drink. With brine full every device's draw costs less; the Galvanic troughs, the
Orchard's saline and the Orrery's wash come from here. The bench is a social place: songs, counting, refusing the water
together.
In: heat, cistern, power 0.005. Out: brine, a unit a litre of sweat (~0.45 L/h a woman): conductance -> the grid's draw
x(1 - 0.1 cond); troughs; saline.
Slots 4. Pose seated (a bench).
Controls: inspect (core temperature, fluid balance); care (cool the fog; open the spouts; air the kiln); sabotage (crack
the pans); release; loot (brine cake); cosmetic.
Wrights (pans), Keepers. Complexity medium-high (per-kind air temperature and a band).
Rework: dressed in her own clothes (damp, dried after); core temperature held under 38.3 C (the fog cools at once above);
water always at hand; sessions <= 3 game hours.

**31. `breathmill` - Breath Mill** (Oruahl-Ithe, 'the mill of breath'). The Lung Hall at the Spine's foot. Sources #39
+ #9 Exhalarium.
The Throatways need pressure and the Hollow breathe poorly. Eight seated women breathe through valved masks: they draw
fresh air and every breath out is caught in a great lung-sac that keeps the pneumatic main up. The spent breath, warm and
wet, is piped up into the vine garden, where the Nutrient Vines drink it and their pods fill faster: the herd's breath
feeds the herd.
In: eight breathers, power 0.005. Out: `lines.pneuma` (~0.06 a breather): Throatway trips and the goods post (under 0.3
they stall); exhaust -> every vine refills x(1 + 0.12 a breather, <= x2).
Slots 8. Pose seated (a ribbed mask over nose and mouth on a hose).
Controls: inspect (the main's pressure); care (lift a mask - she breathes the hall's air); sabotage (vent the sac -
capsules coast to stations and open); release; cosmetic.
Wrights, Keepers, Drones. Complexity medium.
Rework: no added resistance (valves open at natural breath); the mask lifts on any distress (an SpO2 floor).

**32. `mirrorhands` - Mirror Hands** (Thaesk-Venn, 'the kept hands'). The Atelier of Hands behind dark glass at the Loom
Hall. Source #69.
The hive copies human skill. A woman good at a trade - weaving, carving, kneading, stitching, setting bones, playing
strings - performs it on nothing while long glass sleeves lined with filaments record every motion of her hands. The
patterns go into the hive's library, and every Labor Loom moves its workers' hands with them: the factory's parts grow
finer and faster with each craft it takes. The loom workers see her through the glass, and she them.
In: a skilled captive (Memory Loom reading, ledger), power 0.01. Out: `study.hands[skill]` (+0.25/h x fidelity): looms
+30% x crafting and a fine plate at 0.1 x crafting; medicine -> the Arbour; cooking -> the Palate.
Slots 1. Pose working at a station (seated, forearms forward in the sleeves).
Controls: inspect (the library; what it has taken from her); care (rest her hands; warm); sabotage (scramble the spool);
release; loot (a pattern spool); cosmetic.
Wrights, the Cantor. Complexity medium.
Rework: the sleeves lie over her own sleeves; nothing pierces.

**33. `palate` - Palate** (Ulehhssa-Oss, 'the tasting fold'). The Gut and Garden, under the goods chute. Source #80.
At the bottom of the factory the hive digests what it gathers - food taken from pockets, grain from raided carts, the
vaults' spoilage - into the grey-green gel of its vines. It does not know what people can stomach, so a woman seated in a
fold of the gut tastes each batch (a spoonful she may refuse) and her body's answer tunes the recipe; then it learns to
make the gel taste of her home - comfort used as conditioning.
In: food items (routed by the Lexicon Well, carried by Drones), a taster (a cook, baker or farmer teaches fastest),
power 0.005. Out: gel (digested food refills every vine's pods); `study.gel_q` (the pens' refusal ends sooner, meals ease
hunger more); home-tasting gel (hush +0.02 a meal to that town's captives).
Slots 1. Pose reclined.
Controls: inspect (the recipe, gel quality); care (withdraw the cup; rinse); sabotage (sour the homecoming - the home
flavour and its hush stop, nutrition unchanged); release; loot (a flask of gel of her town - proof to her family that she
lives); cosmetic.
Drones (carry food), Keepers, Wrights. Complexity medium.
Rework: she may refuse every batch; nausea capped (batches skipped above 0.4, never retching); no carrion; the home-gel
hush fades after release.

**34. `somnarium` - Somnarium** (Morahnn-Ithe, 'the shut eye'). The Night Ward beside the engine halls. Source #53.
The labour halls run day and night and their workers need sleep, not the cradle's drugged hush. Under a canopy of glass
filaments pulsing at sleep rhythm, workers off the stepmill, the galley, the yoke and the wheel sleep deep and natural
and are woken on the hive's own clock - three shifts of eight game hours - into the Cantor's staffing. The shift change is
the factory's visible heartbeat: Keepers and the Carillon's "to sleep" and "to work" move whole shifts.
In: spent workers, power 0.005. Out: energy +0.3/h, stamina to 1, strain recovering x2, stress -0.04/h; `hive.shift`
(the clock staffing reads).
Slots 4 (a row). Pose lying.
Controls: inspect (sleep stage, shift time); care (dim the canopy; warm); sabotage (cut the shift clock - staffing falls
back to orders only); release; cosmetic.
Keepers, the Cantor. Complexity medium.
Rework: no sedation - natural sleep, woken gently.

**35. `shroud` - Unction Shroud** (Ssovarn-Ithe, 'the oil shroud'). The Long Hall behind the Night Ward. Source #16.
The Hollow's joints and the factory's moving machines grind without oil, and human skin oil is the oil they take: a fine
membrane shroud over a woman's face and hair - open at the nose and mouth, held off the eyes by a bone frame - drinks it
as she lies still. A vial is some sixty woman-hours: whole halls of still, shrouded women for a few grams a day - the
scale is the dread. Machines oiled with it wear half as fast; Reapers anointed before a raid walk quieter.
In: lying still (hush helps), heat (warm air), power 0.005. Out: unction 0.08 g/h a woman: machine wear (crowned
engines, the Carousel, the Ring, the Throatway seals: fault and jam rates x0.5 with service); Reapers' anoint (footstep
noise x0.6 on a raid).
Slots 1 (slabs in rows of 8-16). Pose lying (supine, the slab tilted 15 degrees).
Controls: inspect; care (lift the shroud for air; warm); sabotage (sour the vial store); release (lift the shroud and the
bands); loot (unction vials: oil a seal-door and it opens without a sound); cosmetic.
Wrights (service), Reapers (anoint), Keepers. Complexity low-medium.
Rework: the membrane never covers the nose or mouth; nothing is applied to her skin; she lies clothed.

### Every deck

**1. `throat` - Throatways** (Kheissa-Tesh, 'the swallowing ways'). The Spine (a shaft beside the Maw down through every
deck), a station at each deck's hub and each wing's head; the Surface Lock beside the Maw. Sources #57 + #39's goods
post.
The factory's circulation. Ribbed resin tubes run up and down the Spine and along each deck's Long Throat; a sealed,
padded amber capsule carries one seated captive, or a crate of goods, station to station in 5-20 clock seconds. Keepers
choose by path cost: an order to another deck, or more than ~40 blocks' walk, becomes walk-to-station, capsule,
meet-at-station (that deck's Keeper, or the Carillon for the hushed). Every deck's gullet sends its goods to the Vault
Hall in goods capsules. Without pressure the capsules coast to the nearest station and open, and the Keepers walk.
In: pneuma 0.02 a trip, sap (irises), unction (seals, one service per 20 trips), power 0.002 a station. Out: people and
goods moved (`stats.trips`); Keeper-hours saved; the vaults filled from every deck.
Slots 1 a station (a docked capsule). Pose curled (seated, knees drawn up, arms round them).
Controls: inspect (the switchboard's live map: tubes, stations, capsules and who rides them, pressure); care (hold a
docked capsule open; delay a launch); sabotage (bleed the line - every capsule coasts and opens; lock out a station for
two game hours by a valve sequence); release (reroute a captive's capsule to the Surface Lock; vent a docked capsule in
two steps); loot (a goods capsule bound for the vaults); cosmetic (iris glow); the player may ride an empty capsule.
Keepers (send, meet), Drones (goods), Wrights (stuck capsules, irises, seals). Complexity high (a network graph, capsules
as holds moving on polylines, route choice).
Rework: no launch unsealed, nor with her nausea over 0.5; trips spaced; fail-open on any pressure loss; docking
deceleration capped; fresh air at every station.

**2. `vigil` - Lumen Lantern** (Ithirn-Seth, 'the lamp-kept'). The Long Throat of every deck, stair heads, stations,
seal-doors. Sources #35 + #19 Witness Pillars.
The factory's lamps and its eyes in one glass. A woman stands in a man-high cylinder of dark green glass at a junction;
a net of filaments over her sleeves turns her bioelectric field into light (a steady 11 when calm, 7 asleep, 6 in
despair, a flicker 8-14 with fear or hope) and a lens-hood relays what she sees to the Cantor's dais 3-6 s later. Light
costs the grid nothing - when the power fails the halls are lit only by women in glass - and the hive sees through her
eyes only what she tells it: her will ("shield") lets an intruder pass, and her gaze can guide one.
In: a captive a shift (8 game hours), vents (air, water). Out: `light` per anchor (server-side, read by perception: sight
in the dark for Sentinels, Stalkers and the player); sightings into `hive.seen` and an eye alarm (`on_alarm("seen")`,
never for the creative player); the flare cue.
Slots 1. Pose standing (wrists in soft bands at her sides; a fold-down seat for fatigue).
Controls: inspect (who she is, what she has reported); care (a warm vent, water, the fold-down seat); sabotage (hood the
lens - the relay goes blind; dim the net); release (a three-step seal sequence); cosmetic (glass tint).
Sentinels (answer sightings), Keepers (shift rotation), the Cantor. Complexity medium (dynamic light per anchor).
Rework: shifts capped at 8 game hours, never kept awake past one; the seat on fatigue (vital floor); the net lies over
her sleeves only.

---------------------------------------------------------------------------------------------------------------------

## 4. The resource catalogue (no dead ends)

Storage: stocks in `hive["stock"][key]` (counts, capped), utility lines in `hive["lines"][key]` (0..1, per deck where it
says so), knowledge in `hive["study"][key]`, `hive["ledger"]`, `hive["census"]`; all initialised in `_found` and read
with defaults (brief 3.5). Producers keep the tray-on-device pattern (`st.tray`) so a Drone's collect moves goods and the
player can loot a tray; consumers draw from the stock in `work()`.

### 4.1 Existing resources, rewired

| key | producers | consumers (new ones in bold) |
|---|---|---|
| power (per deck) | Lumen Dynamo, **Galvanic String**, **lumen discharge** | every kind's draw; **brine conductance lowers draw**; graded shortfall per deck: >= 0.6 full, 0.3-0.6 rates x power/0.6, 0.15-0.3 the Cantor's non-essential list idles, < 0.15 releases by priority (spring-held grilles excepted), < 0.05 the deck fails and waits for a **black start (charge)** |
| lumen (int; item `lumen_cell`) | frame gems (+1), **Ichor Bellows** (+1 per 150 ml), **Galvanic surplus (cells in the pile)**, loom lumen cells | **deficit discharge proportional to the deficit** (`deficit x dtc / 600`, closed form, no free cover); **ship launches (range in cells)** |
| gems (`gem_*`) | Harvest Frame | **growth (a core per grown device)**, **coil repairs** (dynamo, galvanic, spark globes) |
| geodes (large gems) | Lithic Cocoon | **Mending Arbour (bone dust)**, **growth (a core)** |
| parts (`chitin_plate`, `neural_silk`, `lumen_cell`) | Labor Loom (faster with **Mirror Hands**) | **repairs (chitin plates a fault; a broken hive block)**, **growth (6 plates + 2 silk)**, **crowns (3 neural silk + 1 cell)**, **Throatway capsules**, cells -> lumen |
| crowns (int; item `thrall_crown`) | **a Wright's crown-growing job in the Loom Hall** (no captive involved) | **every crowned station holds one while she works** (loom, dynamo, stepmill, galley, yoke); returned at rotation; **lost when the player prises one off** (loot) |
| money | strips | **the Masks' cover purse (20-80 coins a lure mission)** |
| stolen goods (vault items) | strips, hauls | **Lexicon Well (studied, then routed): food -> Palate; tools -> Lathe (one worn a design); coins -> purse; valuables -> a Mask's lure-trade bait** |
| gel (pods; item `hollow_gel`) | Nutrient Vine (refill x**Breath Mill exhaust**), **Palate (digested food)** | pens and **Shelf Ward spouts**, **Orchard drips**, crowned workers off-device |
| faces | Memory Loom | Skin Vat (Masks improved by **Mimic Glass**, **Lexicon Well**) |
| reach | Choir Organ voices (steadied by **rhythm**) | ships, raids, crown grip |
| alarm | existing + **`seen` (vigil)**, **`missing` (tally)**, **slack doors forced**, every player sabotage verb (through `on_alarm(..., by=player)`) | decay; **behaviour: >= 0.4 the Surface Lock refuses outbound capsules and the Carillon stops calls; >= 0.6 missions wait and seal-doors are held at full sap; patrols per deck** |
| known towns, lures, voices, `known_places` | Memory Loom, Seekers, the Maw, Echo Cistern | missions, lures; **`known_places` read at last by the Reckoning Lattice** |
| stock (captives), capacity | missions, prefill | **Shelf Ward niches count in capacity** (one definition, brief 5.3) |
| condition (`med`) | the devices | recovery kinds: Hush Cradle, **Orchard, Somnarium, Arbour, Drover's Ring, Glass Kidneys** |

### 4.2 New stocks

| key | producers | consumers | item (key, name) |
|---|---|---|---|
| haem (units) | Haem Orrery | flesh perfusion (frames' glands, cocoons, cradles, organ pipes, vines, bellows, bloom flasks: output 0.85 without, up to 1.15 with), Orchard transfusions (drained donors x2 faster), Arbour (a bleeder) | `haem_flask` Haem Flask |
| clotsilk (bobbins) | Clot Spinneret | Wright repairs (a fault 1, a broken device's regrowth 2 with a bloom, a torn tube 1, a flesh wall 1), Arbour dressings | `clot_silk` Clot-Silk Bobbin (stops bleeding) |
| ichor (ml) | Ichor Bellows | rest niches (alien mending x1.6, 10 ml a mend-hour), Spinneret gland (20 ml a bobbin), Bloom flasks (60 ml a cycle), Arbour resin (10 ml) | `ichor_vial` Ichor Vial |
| serum (doses) | Titre Press | one dose a unit a mission (Seeker, Reaper, Pilot, Mask; ships' crews), a blighted unit's cure | `serum_vial` Serum Vial |
| bloom (flasks) | Root Bloom | growth (3), regrowth of a broken device (1) | `bloom_flask` Bloom Flask |
| brine (units) | Brine Sudarium | conduit conductance (grid draw x(1 - 0.1 cond)), Galvanic troughs, Orchard saline, Orrery wash | `brine_cake` Brine Cake |
| unction (grams) | Unction Shroud | machine service (crowned engines, Carousel, Ring, Lavage floor, Throatway seals: wear x0.5), Reapers' anoint | `unction_vial` Unction Vial (silences a door) |
| dross (crystals) | Glass Kidneys | Lull Censer charges, Chute hush/calm doses, **Hush Cradle vapour (1 per 6 cradle-hours: sedation is no longer free)** | `dross_crystal` Dross Crystal |
| towndust (samples) | every unit home from a town (Seeker, Reaper, Mask, a ship's crew) | Chute antigen (one sample, four doses) | - |
| crowns | see 4.1 | see 4.1 | `thrall_crown` (existing) |

### 4.3 New utility lines

| key | producers | consumers | when short |
|---|---|---|---|
| torque | Endless Stair (~0.15 a climber) | belts on every deck, Carousel turn, Drover's boom, Lavage floor, Spark rollers | < 0.3: belts stop (Drones carry), the Carousel is hand-turned, the Ring and the floor stop, no charge builds |
| sap | Galley (~0.11 a rower) | seal-doors' rams, Shelf grille lifts, Throatway irises | < 0.5 doors unlock slowly; < 0.25 a door can be forced; rounds cannot open grilles |
| cistern (water) | Twin Yoke (+0.15/h a beam) | vines, Orchard, Lavage, Sudarium spouts, Galvanic troughs, cradle vapour, Shelf spouts, Bellows | the drinking reserve is held back (no shortfall reaches it); processes slow in that order |
| pneuma (air) | Breath Mill (~0.06 a breather) | Throatway trips, the goods post | < 0.3 transit stalls: capsules coast and open; Keepers walk; goods wait at the gullets |
| mainspring | Shelf Ward treadle floors | the wards' and pens' bolts through a power failure | the grilles fail open at the next failure |
| charge (the spark) | Spark Gallery | ship launch (0.6), a deck's black start (1.0) | no launch; a failed deck stays dark until walkers spin the wheel |
| heat (per deck) | the engine deck's labour (dynamo, stepmill, galley, yoke) and the Galvanic String; rises up the core (deck 2 x0.7, deck 1 x0.5) | Sudarium (sweat rate), Lithic Cocoon growth, Skin Vat, Orrery, Titre Press and Bloom cultures, rest niches, Shroud, Lavage mist | stop the engines and the kiln cools, brine falls, the grid's draw rises: a cascade |
| rhythm, temper | Pacemaker Lung | every device's output; the castes' decision interval and hearing | rhythm 0: every line at 0.85 and stuttering |
| calm (per deck) | Murmur Conduit (voice), Lull Censer (haze) | captives' fear: gem quality, chord steadiness, Pacemaker stutters, struggles and faults | knocking, broken chords, cloudy gems |
| light (per hall) | Lumen Lanterns | perception (Sentinels, Stalkers, the player); the halls' light during a power failure | dark halls: stealth for the player, fear for the herd |

### 4.4 New knowledge

| key | producer | consumer |
|---|---|---|
| ledger, `med.grade` | Grading Carousel | the Cantor's allocation (fit per kind), donor matching, crowned and pacer selection |
| census, band | Tally Spindle (bands from the Carousel) | Keeper rounds, Carillon calls, allocation between gradings, the missing alarm |
| reflex | Carousel (startle) | a Reaper's freeze threshold and lash reach |
| anatomy | Carousel (lantern) | body kinds' yield inside their safeties (finer gems, fewer faints) |
| mimic | Mimic Glass | a Mask's tell and the growth of suspicion |
| lexicon[town] | Lexicon Well | a Mask's slips and small talk, lure fit |
| reckon | Reckoning Lattice | raid and lure odds, stalk and launch timing |
| designs, growth plan | Mind's-Eye Lathe | upgrades, growth, repair speed |
| hands[skill] | Mirror Hands | looms (rate, fine plates), Arbour, Palate |
| medicine | Mending Arbour (healer) | Arbour and Hush Cradle mending |
| gel_q, home | Palate | pens' refusal, meal value, home-gel hush |
| seen | Lumen Lanterns | alarm, Sentinels' converge |
| shift | Somnarium | staffing, the Carillon's "to work"/"to sleep" |

New `med` fields (each with recovery in `dev_cradle.OUT`/`IN_CRADLE`, an exit rule, a `_rested` limit, a mind
`_context` read and a `vitals` row - brief K3): `tone`, `titre`, `hb`, `plt`, `marrow` (mobilisation phase), `dose`
(log), `grade`, `band`.

### 4.5 New items (for the player)

`haem_flask` Haem Flask, `clot_silk` Clot-Silk Bobbin (a dressing: stops bleeding), `ichor_vial` Ichor Vial,
`serum_vial` Serum Vial, `bloom_flask` Bloom Flask, `brine_cake` Brine Cake (salt for cooking), `unction_vial` Unction
Vial (oil a seal-door: it opens silently), `dross_crystal` Dross Crystal (a material only - never usable on a person),
`hive_band` Hive Band (dropped in a hall, the Tally reads its wearer there: a decoy), `mimic_reel` Mimic Reel (evidence
that raises a town's suspicion of that Mask), `design_slate` Design Slate (reveals the hive's deck plan on the map),
`hand_spool` Hand-Pattern Spool (valuable), `drip_flask` Drip Flask (food and water for a weak captive), `home_gel` Gel of
<town> (proof to a family that she lives). Existing items reused: `splint`, `lumen_cell`, `thrall_crown`, `chitin_plate`,
`neural_silk`, `gem_*`, `hollow_gel`.

---------------------------------------------------------------------------------------------------------------------

## 5. Lines, halls and the flows between them

### Deck 1 (-15) The Fold
* **Intake Lane**: Maw (surface) -> Surface Lock -> Spine -> Fold station -> **Lavage Colonnade** (moving floor) ->
  **Grading Carousel** (ledger, band) -> out-gates: the ward gate (Shelf Wards), the blood gate (Spine down: deck 2, the
  Clearing first if sedated), the works gate (Spine down: deck 3), the quiet gate (deck 2), the atelier gate (deck 1).
  The **Tally Spindle** count-room opens off the hub.
* **Shelf Wards**: two galleries of **Shelf Ward** walls; the dosing hall with the **Gentling Chute** at their head; a
  **Lull Censer** over each gallery; the **Calling Carillon** in the light-well between. Daily rounds: Chute, Ring,
  Lavage, called from the census.
* **The Paddock**: **Drover's Ring** under the courtyard light-shaft.
* **Atelier of Faces**: Skin Vat, **Mimic Glass**, **Lexicon Well** under the **Vault Hall** (vaults, the gullet, the
  goods station): the vault -> Lexicon -> routing loop.
* **Flight Works**: **Spark Gallery** under the pad (charge -> ships).
* Transport Racks (berths), deep pens; Long Throat I with **Lanterns**; Spine station I.

### Deck 2 (-26) The Sanguine Works
* **The Clearing** (**Glass Kidneys**) at the head of the **Sanguine Hall**: Harvest Frames over the belt, **Haem
  Orreries**; side halls: the **Mill Gallery** (**Clot Spinnerets**), the **Serum Room** (**Titre Presses**), the **Lower
  Ward** (**Ichor Bellows**) beside the aliens' **Mending Hall** (rest niches drink ichor), the **Root Hall** (**Root
  Bloom** beds; the hive's growth alcoves branch from here and from every deck). The belt -> gullet -> goods capsules.
* **Recovery Wing**: **Replenishment Orchard**, **Mending Arbour**, Hush Cradles - the drained walk here from the
  Sanguine Hall; the spent and injured ride up from deck 3.
* **Quiet Halls**: Choir Organ, Memory Loom, Echo Cistern, the **Murmur Conduit** alcove (veins to every deck).
* **Cognition Vault**: Nexus, **Reckoning Lattice**; the **Wrights' Studio** (**Mind's-Eye Lathe**).
* **The Core**: the **Pacemaker Lung**'s pacers' ring; the shaft carries the line shaft, sap main, pneuma main, brine
  trunk and the heat riser between the decks.

### Deck 3 (-37) The Engine Deck
* **Coil Hall**: Lumen Dynamo, **Galvanic Strings**, the lumen pile; the conduit trunk up (brine sets its losses).
* **The Kiln**: **Brine Sudarium** on the Coil Hall's and Mill Hall's waste heat.
* **Mill Hall**: **Endless Stair** (the line shaft rises through the core to every deck's belts and machines).
* **Galley Hall**: **Galley** (sap pumps; the sap main to every door).
* **Well Hall**: **Twin Yokes** over the aquifer (cisterns on each deck filled up the core).
* **Lung Hall**: **Breath Mill** at the Spine's foot (pneuma main up the Spine; exhaust duct to the Garden).
* **Loom Hall**: Labor Looms + the **Atelier of Hands** (**Mirror Hands**) behind dark glass; the crown racks.
* **Gut and Garden**: **Palate** folds along the gut loop under the goods chute; Nutrient Vines on the exhaust.
* **Deep Rock**: Lithic Cocoons (geodes to the Arbour and to growth).
* **Night Ward**: **Somnarium** rows; behind it the **Long Hall** of **Unction Shrouds**.

### The flows

```
GOODS   device tray -> Drone/belt (torque) -> deck gullet -> goods capsule (pneuma) -> Vault Hall (deck 1)
        vault -> Lexicon Well -> food: capsule to the Gut (deck 3) -> gel ; tools: Lathe (deck 2) ; coins, valuables: Masks
STOCKS  vaulted products are hive stock; consumers draw in work(); the player loots trays, capsules and vaults
LINES   torque: Mill Hall -> core -> belts, Carousel, Ring, Lavage, Spark rollers (every deck)
        sap: Galley Hall -> sap main -> doors, grilles, irises ; pneuma: Lung Hall -> Spine ; cistern: Well Hall -> core
        heat: engine deck -> core riser (deck 2 x0.7, deck 1 x0.5) ; power: Coil Hall -> conduit trunk (brine)
PEOPLE  intake: Maw -> Lock -> Spine -> Lavage -> Carousel -> out-gates -> lines
        rotation: frame/orrery/spinneret/titre/bellows (deck 2) -> Orchard (deck 2, walk) -> ledger fit -> next line
                  stepmill/galley/yoke/wheel/galvanic (deck 3) -> Somnarium (deck 3, walk or "to sleep") -> shift
                  injured anywhere -> Arbour ; low tone -> Ring (deck 1) ; foul -> Lavage ; sedated -> Clearing
                  every 3 game days -> Carousel (deck 1, Spine) ; wards -> daily Chute, Ring, Lavage (called)
```

---------------------------------------------------------------------------------------------------------------------

## 6. The Cantor's choices: competing uses of the same women

Every 30 s the Cantor turns measured state into weights and allocates rested women (out of the world at once; in the
world as Keeper orders with legs):

```
need[line]  = shortfall of its stock or line below a target (e.g. clotsilk: 2 x faults + 3 x broken; serum: units the
              next missions need; haem: a unit per 4 flesh devices for 2 days; cistern 0.4; torque 0.5; sap 0.5;
              pneuma 0.4; charge 0.6 by nightfall; power 0.6 per deck; brine 0.6; ichor: wounded units' hours)
want[kind]  = need[line of kind] x doctrine weight[kind]
fit[n,kind] = from her ledger and grade (hb for the Orrery, plt for the Spinneret, titre for the Press, marrow for the
              Bloom, stamina x tone for crowned labour, nerve for pacers and soothers, mind for the Lattice and Lathe,
              skill for Mirror Hands and the Arbour's healer, voice for the Organ) - 0 if any vital floor or exit rule
              says rest
assign greedily by want x fit, bounded by free slots, crowns, transit and Keeper capacity, and the recovery wing
```

The competitions this makes:
* **One blood budget, six products.** A rested donor can give plasma (frame: gems, lumen), red cells (Orrery: perfusion,
  transfusions), platelets (Spinneret: repairs), antibodies (Press: missions), ichor (Bellows: the aliens' mending) or stem
  cells (Bloom: growth) - not all, and each leaves her in the Orchard for a while. Power, repair, missions, the aliens'
  wounds and growth pull on the same arms.
* **One labour budget, five lines.** Fit women and crowns go to power (wheel, string), torque (stepmill), sap (galley),
  water (yoke) or pneuma (breath mill); every shortfall cascades (below). The Somnarium's rows bound how many shifts run.
* **Minds.** The clever, skilled and calm are wanted at once by the Memory Loom, the Lattice, the Lathe, the Lexicon
  Well, the Mimic Glass, Mirror Hands, the Murmur and the Pacemaker - and by the Lanterns.
* **Pliant or clear.** Haze, hush and cradle vapour (all dross) make the herd quiet and callable, but spoil blood and
  minds until the Kidneys clear them; the Kidneys make the dross. Calm by voice (the Murmur) costs no dross but the
  soother may slip hope into it.
* **Recovery is the bottleneck.** Orchard couches, cradles, Somnarium rows, Arbour boards and the Ring's arms set the
  cycle's throughput; the vital floor's releases land there first.
* **Security against production.** Every rower is a donor not drawn; every lantern-woman a pacer not seated; low sap
  frees rowers for the frames and slackens the doors.
* **Which deck goes dark.** A power shortfall makes the Cantor choose a shed order (the doctrine's own lines last).

Emergent cascades (no script):
* Jam the Endless Stair: belts stop (gems pile at the frames, Drones carry by hand), the Carousel stops (intake backs into
  the wards; disquiet rises; the Censer burns dross), the Ring stops (tone falls; labour yields fall), the Lavage floor
  stops (hygiene falls; needle-line infections slow the blood line). The Cantor pulls rowers to the stepmill -> sap falls
  -> doors slacken -> the player's way through.
* Kill a Reaper: the alarm rises (Lock refuses capsules), the wounded drink ichor (Bellows staffed from donors the frames
  wanted) -> lumen falls -> the Galvanic String is staffed -> fewer pacers -> rhythm drops -> every line slows.
* A colluding Lattice: missions misfire -> fewer takings -> town-dust falls -> fewer antigen doses -> serum runs out ->
  undosed units come home blighted -> more ichor demand -> more donors on the Bellows.
* Frightened pacers (a fight near the core): temper rises -> the hive decides faster and hears farther -> harder stealth
  everywhere; the Murmur's calm on deck 2 is the counter, and a soother who slips hope makes the core restless.
* A Twin Yoke pair parted for defiance: water falls -> vines slow -> spouts run dry -> Keepers carry bowls -> rounds late.
* Wards knock -> haze -> sedated donors -> cloudy gems and a Clearing queue -> more dross -> more haze: the Cantor must
  break the loop by voice or by the Lavage and the Ring (lower disquiet).

Repair, growth and decline:
* **Wear**: every moving or flesh device accrues wear with use (x0.5 with unction service, x rhythm stutters); at 1.0 a
  fault (output halves) that a Wright mends with clot-silk and chitin plates; a fault left 2 game days, or sabotage
  overloading an empty device, makes it broken; broken is regrown (1 bloom + 2 silk) - never "broken forever".
* **Walls**: a broken hive block is mended by a Wright with chitin plates (a tracked edit in the already-touched chunk).
* **Growth**: the Lathe's plans name a kind and an alcove (the v2 blueprint reserves alcoves per hall); with 3 bloom, 6
  plates, 2 neural silk and a core, a Wright grows it over a game day; the hive record keeps it and the stamp compiles it.
* **Decline**: unrepaired faults, empty serum (blighted missions), no charge (no launches, no black starts), a deck dark
  for a game day (its holds released), the Cantor's death without a Keeper - capacity and reach shrink; a hive with no
  units or no captives and nothing running for several game days goes dormant (`hive["dead"]` finally written).

---------------------------------------------------------------------------------------------------------------------

## 7. People-moving and herd-keeping (Keeper throughput)

* **Throatways** take the long legs: any order crossing a deck, or longer than ~40 blocks, is planned on the portal graph
  as legs - walk to a station, a capsule, a handoff at the far station (a claim the far deck's Keeper takes), walk to the
  device. Goods ride their own capsules, so Drones never climb. Out of the world the order completes after the legs' time
  (background equivalence), not at once.
* **Calling Carillon**: the hushed walk themselves on rounds and at shift changes; a Keeper goes only for the unhushed,
  the frantic and the sedated.
* **Lanes that move people as part of a process**: the Lavage floor (a conveyor of four), the Carousel's disc and
  out-gates, the Chute's queue rail, the Drover's boom.
* **Holding that keeps itself**: Shelf Ward spouts feed and water without bowls; the treadles keep the bolts wound; the
  Censer and the Murmur keep the wards quiet.
* **A live census**: the Tally Spindle sends Keepers only where a bead calls (amber, red, foul, low tone), and finds a
  missing woman by her last place.
* **A shift clock**: the Somnarium moves whole shifts at once, the Carillon calls them.
* **Crews scale per deck**: Keepers = 1 + ceil(slots held on the deck / 24); Wrights = 1 + ceil(machines on the deck /
  20); Drones = 1 per gullet + 1; Sentinels per seal-door group; each unit's home niche on its deck (a medium hive about
  12 Keepers, 8 Wrights, 6 Drones beside today's other castes).
* **Recovery from transit trouble**: a capsule arriving where no Keeper waits keeps her (sealed, fresh air) until the
  order is reissued; pneuma < 0.3 falls back to walking legs; the Litter idea (#61) is a later-wave option if
  unconscious captives far from a station prove a bottleneck.

---------------------------------------------------------------------------------------------------------------------

## 8. Doctrines

**Spine** (every hive builds these; a large hive builds every kind): throat, vigil, carousel, tally, shelfward, chute,
orchard, arbour, somnarium, drover, carillon (medium up), clarifier, orrery, spinneret, bellows, titre, bloom (medium up),
galvanic, stepmill, galley, yoke, sudarium, breathmill, ignition, pacemaker (medium up).
**Doctrine kinds** (a medium hive builds those its doctrine names; a small hive one or two): lavage, censer, murmur,
lattice, lathe, mimic, lexicon, mirrorhands, palate, shroud.

| doctrine | emphasis | extra counts and doctrine kinds |
|---|---|---|
| harvest | the blood line runs hot | orrery +2, bellows +2, spinneret +1, titre +1, bloom +1, clarifier +1, orchard +1, chute +1; lavage (hygiene before the lines), censer and murmur (calm donors), palate (better gel for the Orchard's drips) |
| labor | the engine deck and its rest | galvanic +1, stepmill +1, yoke +1, somnarium +1, drover +1, arbour +1; mirrorhands, lathe, palate, shroud +4 slabs |
| archive | minds and the Masks' craft | lattice, lathe, lexicon, mimic, murmur, mirrorhands; the Carousel re-grades every 2 game days |
| transport | moving and holding stock, ships | throat +2 stations, shelfward +1, carillon (even small), breathmill +1, ignition +1, titre +1; lexicon, mimic, lattice, censer |
| choir | rhythm, calm, the chord | pacemaker (even small), murmur, censer, carillon, palate, somnarium +1; shroud +2 |

Suggested counts (small / medium / large), before the doctrine's extras.
Spine kinds, every hive: throat stations 4/6/8; vigil 6/10/14; carousel 1/1/1; tally 1/1/1; shelfward walls 1/2/3; chute
1/1/2; orchard 1/1/2; arbour 1/1/1; somnarium rows 1/2/2; drover 1/1/1; carillon 0/1/1; clarifier 1/1/2; orrery 1/2/3;
spinneret 1/2/2; bellows 2/3/4; titre 1/1/2; bloom 0/1/2; galvanic 1/1/2; stepmill 1/1/1; galley 1/1/1; yoke 1/2/2;
sudarium 1/1/1; breathmill 1/1/1; ignition 1/1/1; pacemaker 0/1/1.
Doctrine kinds, when the hive's doctrine names them: lavage 1/1/1; censer 1/1/2; murmur 1/1/1; lattice 0/1/1; lathe
0/1/1; mimic 1/1/1; lexicon 1/1/1; mirrorhands 0/1/1; palate 1/1/1; shroud slabs 4/6/8 - and when it does not: 0/0/1
(shroud 0/0/4). So a large hive builds all 35 (49 of 49 kinds; the ~80% floor is met with room to trim if the footprint
needs it), a medium one the spine plus its doctrine's four to six, a small one a reduced spine plus two or three. The
blueprint test checks this table, not "every kind everywhere".

---------------------------------------------------------------------------------------------------------------------

## 9. Rejected and merged concepts

Merged (their best part lives on): #3 Fever Thorn -> Gentling Chute (antigen priming) + Titre Press; #9 Exhalarium ->
Breath Mill (exhaust feeds the vines); #13 Concordance -> Orrery's bank + Orchard transfusions; #14 Assay Pillar, #28
Reflex Harp, #66 Anatomy Lantern -> Grading Carousel stations; #19 Witness Pillars -> Lumen Lantern; #48 Treadle Pens ->
Shelf Ward floors; #64 Marionette Frame -> Drover's supported arm; #65 Consoler -> Murmur Conduit; #70 Physic Table ->
Mending Arbour's healer; #71 Stride Mirror -> Mimic Glass's aim; #78 Inmost Heart -> Pacemaker's temper.

Dropped at the boundary: #10 Spinal Lyre (a spinal fluid draw is a lumbar puncture; no blood-drawn form exists); #11
Keratin Comb (plucked follicles remove tissue; what remains has little economic weight); #8 Graft Trellis (grown skin
sheets sit too close to the graft line even reworked; the Skin Vat is not a bottleneck); #15 Twin Couch (an alien lying
beside a captive as its filter - an image to avoid; ichor covers the aliens' mending); #17 Dread Alembic, #22 Lamp of
Wanting, #23 Will Forge, #76 Dilemma Scale (their product is induced fear, withdrawn hope, a mind's exhaustion or a
cruelty experiment - distress as the process, outside the horror register of machines and scale); #24 Lethe Sluice (memory
washing; allowed only as a passing fog and its security role is covered by sap, springs and lanterns); #45 Night Mill (a
sedated body worked by sleeves - rest that is no rest, against the recovery economy); #77 Votive Hall (counterfeit
worship: sensitive and off the economy); #6 Lachrymatory (tears drawn by grief images; reworked to reflex tears it only
duplicated the Mimic Glass's role).

Dropped for scope or redundancy (candidates for a later wave): #18 Oneiric Weir (its consumers were dropped); #20
Auricle Well (hearing outside the active world); #26 Night-Tide Siphon (alien mending is ichor's); #27 Vestibule Gyre (a
soft ship modifier; the Spark Gallery gates launches); #33 Sieve of Intent (the Cantor reads measured state instead);
#37 Systole Bank and #38 Shiver Roost (cold stress as production; heat is now the engines' waste heat); #40 Ballast Cage
(a moving lift car in voxels); #42 Capstan Round (a hoisted pad and silo); #46 Burrow Winch (runtime digging; growth goes
into reserved alcoves); #47 Weight-Ram (walls are mended with chitin plates); #55 Quarantine Ampoules (a contagion
subsystem); #61 Bone Litter (a mobile device entity; see 7); #67 Glyph Coffer, #68 Shifting Warren, #72 Habit Theatre,
#73 Understudy Glass, #74 Letter Loom, #75 Interpreter's Throne, #79 Ganglion (good, but outside the production core or
costly; the Letter Loom and the Ganglion are the strongest later candidates).

---------------------------------------------------------------------------------------------------------------------

## 10. Risks and what must be decided later

1. **Economy deadlock and balance.** Twenty new stocks and lines can starve each other (no torque -> no sorting -> nobody
   for the stepmill). Every line needs a fallback (hand-turned disc, Drones carrying, walking legs, a dynamo spun by
   walkers) and `_found` must start the hive running (stocks and lines at working levels). Tune with a headless economy
   model of one hive (closed-form rates per game hour) before wiring; prove one 1200 s step equals 1200 one-second steps.
2. **Scope.** 35 kinds x ~15 sites: land the per-kind contract (brief 2.9), the guard, the vital floor and the
   registry-sync test first, plus shared helpers: seat rows (string, mill, galley, orchard, lattice, pacemaker, sudarium,
   spark, somnarium), moving slots (carousel, drover, lavage, throatway capsules), draw-and-return blood bookkeeping
   (orrery, spinneret, titre, bellows, bloom, clarifier, orchard), crowned labour (stepmill, galley, yoke join `CROWNED` and
   the 5.4 list), fixtures (tally, censer, carillon), loose holding (shelfward).
3. **Moving holds** (carousel, drover, lavage, capsules): `body_at` by phase, snapshots, people stepping on and off moving
   floors, a capsule crossing the 72 m activation edge between decks. Prototype the capsule first.
4. **Runtime growth**: grown devices live in the hive record and must be compiled into the stamp for untouched chunks
   and written as tracked edits in touched ones; cap growth per hive; decide whether only v2 hives grow.
5. **Content enforcement**: every new body field under the vital floor (hb, plt, plasma filtrate, core temperature,
   nausea, energy, fever, bone ache, SpO2); a fuzz test per kind; the guard's safe-verb classes; no verb lengthens a hold
   (checked by test); the band replacing the Maw's burned mark in v2 (decide); hush, calls and home-gel comfort fading
   (decide decay constants); the lantern relay and every new reaction silent for the creative player; `target_ok` on the
   Carousel's routing, the Yoke's pairing and the allocator.
6. **Performance**: ~80 new devices in a large hive on top of ~100: instancing for rows (orrery, bellows, shroud,
   somnarium, galvanic), deck culling, a per-frame build budget, a cap on dynamic lantern lights per frame; per-deck lines
   computed once a beat; a device-work cursor for far hives.
7. **Navigation**: the Carillon's called walks and every order leg on the portal graph; nav-safe catwalks for the Shelf
   Ward's upper tier; moving floors as walkable cells.
8. **Items and sprites**: 14 new item keys (sprites, `items.py`, tests); decide which have uses (clot-silk dressing, drip
   flask, unction on doors, hive band decoy, mimic reel evidence, design slate map) and which are only valuables.
9. **Later decisions**: exact rates; whether the player may speak through the Murmur Conduit and ride capsules (fast
   travel versus exploits); whether a Mask's lure-trade bait (a real stolen valuable) leaves the hive's records into a
   town; heat per deck or per hall; sap and mainspring per deck or hive-wide; the missing alarm's meaning when the player
   carries a removed band; the shed order of a power shortfall per doctrine; whether `known_places` needs pruning once the
   Lattice reads it.

---------------------------------------------------------------------------------------------------------------------

## 11. Suggested waves (each lands server, client, minds, tests)

1. **Utilities and transit** (everything reads them): stepmill, galley, yoke, breathmill, galvanic, sudarium, throat,
   vigil, somnarium, orchard.
2. **Herd-keeping**: carousel, tally, shelfward, chute, carillon, drover, lavage, censer, clarifier, arbour.
3. **Blood line, repair, growth, flight, core**: orrery, spinneret, titre, bellows, bloom, ignition, pacemaker, shroud.
4. **Minds and the Masks' craft**: murmur, lattice, lathe, mimic, lexicon, mirrorhands, palate.
