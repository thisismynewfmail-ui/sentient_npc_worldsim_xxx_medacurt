import json, re, sys
src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src))
K = {k["key"]: k for k in d["kinds"]}

GLANCE = {  # key: (makes, eats)
 "carousel": ("ledger, grades, bands, reflex, anatomy, town-dust", "torque, power"),
 "tally": ("census, rounds, missing alarm", "bands"),
 "shelfward": ("capacity, mainspring, disquiet, miasma", "gel, water, sap, heat"),
 "censer": ("ward calm", "hush resin"),
 "carillon": ("called walks", "hush, sap"),
 "lavage": ("hygiene", "torque, heat"),
 "drover": ("tone", "torque"),
 "consoler": ("calm, hush", "kept voices, heat"),
 "mimic": ("mimic (a Mask's tell)", "a Mask, lexicon"),
 "lexicon": ("lexicon; routed stolen goods", "vault items"),
 "ignition": ("charge (launch, black start)", "torque"),
 "lung": ("rhythm, pneuma, vine refill", "calm women, water"),
 "orrery": ("haem", "salt, heat"),
 "spinneret": ("clot-silk", "ichor"),
 "thorn": ("serum, fever heat", "town-dust"),
 "bellows": ("ichor, lumen", "water"),
 "bloom": ("bloom (growth)", "ichor, heat"),
 "orchard": ("fed, refilled stock", "gel, salt, water, haem"),
 "arbour": ("mended stock, medicine", "geodes, clot-silk, ichor, stolen medicine"),
 "inmost": ("flow (heat delivery), temper", "engine heat, a rested woman"),
 "lattice": ("reckon", "known towns and places"),
 "murmur": ("calm (or hope) per deck", "-"),
 "galvanic": ("power, lumen cells, heat", "salt, water, charge"),
 "stepmill": ("torque, heat", "crowns"),
 "galley": ("sap, heat", "crowns"),
 "yoke": ("water, heat", "a bonded pair"),
 "palate": ("gel, gel quality, salt", "food items, water"),
 "somnarium": ("rested workers, shift clock", "-"),
 "mindseye": ("designs, growth plans", "stolen tools"),
 "mirrorhands": ("hand-pattern library", "-"),
 "throatway": ("transit of people and goods", "pneuma, sap, plates"),
 "vigil": ("light, sightings", "nothing from the grid"),
 "ganglion": ("nerve per deck", "relays, power"),
}
EVERY = ("throatway", "vigil", "ganglion")
SHORT_HALL = {"carousel": "Intake Hub", "tally": "count-room off the Intake Hub", "shelfward": "Shelf Wards (Catacomb)",
 "censer": "over the Shelf Wards and pens", "carillon": "Bell-Well", "lavage": "Intake Lane", "drover": "the Paddock",
 "consoler": "alcoves at the wards and the hub", "mimic": "Atelier of Faces", "lexicon": "Atelier of Faces (under the Vault Hall)",
 "ignition": "Flight Works", "lung": "Breath Hall (the column's head)", "orrery": "Sanguine Hall", "spinneret": "Mill Gallery",
 "thorn": "Warm Gallery", "bellows": "Lower Ward", "bloom": "Root Hall", "orchard": "Recovery Wing", "arbour": "Recovery Wing",
 "inmost": "the column's middle", "lattice": "Choir Crown (Cognition Vault)", "murmur": "Choir Crown", "galvanic": "Coil Hall",
 "stepmill": "Mill Hall", "galley": "Galley Hall", "yoke": "Well Hall", "palate": "Gut Hall (the column's foot)",
 "somnarium": "Night Ward", "mindseye": "Wrights' Studio", "mirrorhands": "Atelier of Hands",
 "throatway": "the Spine and stations", "vigil": "Long Throats, junctions", "ganglion": "column landings, hall knots"}
DECKS = [(1, "Deck 1 (local -15): The Fold"), (2, "Deck 2 (local -26): The Sanguine Works"),
         (3, "Deck 3 (local -37): The Engine Deck")]

def short_pose(p):
    p = p.split(" (")[0]
    return "free in a niche" if p.startswith("free in her niche") else p

def _label_end(body):
    depth = 0
    for i, ch in enumerate(body):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            for sep in (": ", ". ", " - "):
                if body.startswith(sep, i):
                    return i
            if ch == ":" and i == len(body) - 1:
                return i
    return None


def block(text):
    """Render one of the long sections: keep bullets and numbered items, bold a leading CAPS label."""
    outl = []
    for line in text.split("\n"):
        m = re.match(r"^(- |\d+\. )?(.*)$", line)
        pre, body = m.group(1) or "", m.group(2)
        i = _label_end(body)
        if i:
            lab = body[:i]
            letters = re.sub(r"[^A-Za-z]", "", re.sub(r"\([^)]*\)", "", lab))
            if len(letters) >= 4 and letters.upper() == letters:
                line = f"{pre}**{lab}**{body[i:]}"
        outl.append(line)
    return "\n".join(outl)


L = []
A = L.append
A("# Selection: the factory's new device kinds (binding)")
A("")
A("The merged, binding selection of new device kinds for the Hollow's underground factory. It reconciles the two "
  "independent selections - `select_factory.md` (the factory as a machine: 35 kinds) and `select_spectacle.md` (a "
  "stunning horror spectacle: 36 kinds) - into **33 new kinds**, each screened again against the content boundaries. "
  "Every later designer and implementer works from this document.")
A("")
A("Read with: `decisions.md` (binding: the request, the content boundaries, generator v2 for new hives, three decks at "
  "local -15/-26/-37, the per-doctrine x size table, safe verbs, the vital floor, the economy, new items, poses, Keeper "
  "throughput), `architecture_brief.md` (the system, the per-kind contract 2.9, budgets, the economy and its gaps), "
  "`ideas/digest.md` (concept numbers `#n`; full write-ups in `ideas/ideas_<lens>.md`) and `docs/hollow.md` (the 14 "
  "existing kinds). `selection.json` beside this file is exactly the structured object behind this document: the kinds "
  "(section 4) and the six long sections (5-10). Sections 0-3 add the overview, the merge reasoning, the boundary screen "
  "and a table.")
A("")
A("Conventions: rates are per game hour of clock time unless noted (`GAME_HOUR` 50, `GAME_DAY` 1200 clock s); "
  "'line' = a hive utility line 0..1 (`hive['lines']`), 'stock' = a capped hive count (`hive['stock']`); every rate is "
  "indicative and tuned with the economy model (section 10, risk 2).")
A("")
A("---")
A("")
A("## 0. The selection in one page")
A("")
A("* **33 new kinds** (47 with the 14 existing). Deck 1 (local -15) **The Fold** - receiving, grading, holding, "
  "herd-keeping, the Masks' craft, flight: 12 kinds. Deck 2 (local -26) **The Sanguine Works** - blood, recovery, the "
  "Cantor, the heart: 10 kinds. Deck 3 (local -37) **The Engine Deck** - power, motion, pressure, water, the gut, works, "
  "sleep: 8 kinds, the largest machines, beside the existing dynamos, looms and cocoons. Three run through every deck: "
  "the **Throatways** (transit), the **Vigil Lanterns** (light and sight) and the **Ganglion** (the nerve).")
A("* **The Vital Column** is the spine of the layout and of the economy: a lined shaft through all three decks holding "
  "the **Choir Lung** (its head, deck 1), the **Inmost Heart** (its middle, deck 2) and the **Palate's gut** (its foot, "
  "deck 3), with every trunk line in its wall - the Throatway Spine, the Ganglion's trunk, the line shaft, the sap, "
  "water and heat mains, the conduit trunk. The heartbeat is heard everywhere and the Lung's breath runs along the "
  "ceilings: the player always knows where the centre is.")
A("* **A closed economy**: fourteen new utility lines (torque, sap, water, pneuma, rhythm, heat, flow, temper, nerve, "
  "mainspring, charge, calm, light, brine) and nine new stocks (haem, clot-silk, ichor, serum, town-dust, bloom, salt, "
  "hush resin, designs) beside the rewired power, lumen, gems, parts, crowns, gel, faces, reach and alarm - every one "
  "with producers and consumers. Every old dead end (gems, geodes, parts, money, stolen goods, `known_places`) gets a "
  "sink, and the aliens' own needs (mending, sickness, repair, growth, warmth, alertness, passing among people) are among "
  "the consumers.")
A("* **The Cantor allocates by need x fit**: shortfalls set the weights, the Carousel's ledger sets the fit; six blood "
  "products, five labour lines and a dozen mind-kinds compete for the same women, so its choices are hard and visible.")
A("* **The factory moves its people itself**: Throatway capsules between decks and wings, the Carillon's calls for the "
  "hushed, process lanes (the Lavage floor, the Carousel's wheel and out-gates, the Drover's boom), wards that feed "
  "themselves, a live census, a shift clock, and crews that scale per deck.")
A("* **Repair, growth and decline are real**: wear and faults mended with clot-silk and plates, broken devices regrown "
  "with bloom, new devices grown into reserved alcoves from the Lathe's plans; a hive that runs dry declines.")
A("* **Doctrines**: every hive builds all 33 new kinds (all 47 with the 14 existing) - size and doctrine change how "
  "many of each are built, never which kinds exist: a 22-kind spine built in the largest numbers, 4 kinds grown with "
  "the hive, and 7 doctrine kinds that the doctrines naming them build more of (section 8).")
A("")
A("```")
A(" SURFACE  gate . pad (the Spark spire beneath) . quarters . pens . courtyard (the Paddock's light-shaft grate)")
A("          the MAW -> Surface Lock (Throatway)")
A("                                                 the VITAL COLUMN: Spine (Throatways), Ganglion trunk, line shaft,")
A("                                                 sap / water / heat mains, conduit trunk, spiral stair")
A(" DECK 1 -15  THE FOLD                             [ CHOIR LUNG - the Breath Hall, vine beds ]")
A("   Intake Lane: Fold station -> Lavage Colonnade -> Intake Hub: Grading Carousel (+ Tally Spindle) -> 6 out-gates")
A("   Shelf Wards (Catacomb): Shelf Ward tiers, Lull Censers, Calling Carillon (Bell-Well), Consolers; racks, pens")
A("   The Paddock: Drover's Ring          Atelier of Faces: Memory Loom, Echo, Skin Vats, Mimic Glass, Lexicon Well")
A("   Flight Works: Spark Gallery         Long Throat I: Vigils, stations, a Ganglion relay")
A(" DECK 2 -26  THE SANGUINE WORKS                   [ INMOST HEART ]")
A("   Sanguine Hall: Frames, Haem Orreries; Mill Gallery: Clot Spinnerets; Lower Ward: Ichor Bellows + Mending Hall")
A("   Warm Gallery: Fever Thorns -> Root Hall: Root Bloom   Recovery Wing: Orchard, Mending Arbour, Hush Cradles")
A("   Choir Crown: Nexus, Organs, Reckoning Lattice, Murmur Conduit, the Ganglion's root")
A(" DECK 3 -37  THE ENGINE DECK                      [ the PALATE's gut at the column's foot ]")
A("   Coil Hall: Dynamos, Galvanic Strings   Mill Hall: Endless Stair   Galley Hall: Galley   Well Hall: Twin Yokes")
A("   Loom Hall: Looms, Mirror Hands, Mind's-Eye Lathe   Deep Rock: Cocoons   Night Ward: Somnarium   Gut Hall: vines")
A("```")
A("")
A("---")
A("")
A("## 1. How the two selections were merged")
A("")
A("| | kinds |")
A("|---|---|")
A("| chosen by both, kept (23) | carousel, shelfward, censer, carillon, lavage, drover, mimic, ignition (spark), lung "
  "(pacemaker; spectacle's merged lung), orrery, spinneret, thorn (both kept the serum line: titre / thorn), bellows, "
  "bloom, orchard, arbour, lattice, galvanic, galley, yoke, palate, throatway (throat), vigil |")
A("| factory only, kept (7) | tally, lexicon, murmur, mindseye (lathe), stepmill, somnarium, mirrorhands |")
A("| spectacle only, kept (3) | consoler, inmost (heart), ganglion |")
A("| factory only, not kept | chute (its doses move to the Fever Thorn and the Root Bloom's bed), clarifier (the sedative "
  "loop moves to the Hush Cradle's condensate), sudarium and shroud (boundary); breathmill and pacemaker are one kind now, "
  "the Choir Lung; titre is the Thorn's root-press |")
A("| spectacle only, not kept | anatomy (a Carousel station now), dilemma, lachrymatory, lamp, alembic, forge (distress "
  "as the product), nightmill and roost (boundary), weir (no consumers left), bier (implementation risk: reserve 1) |")
A("")
A("The choices, and why:")
A("")
A("1. **The Vital Column (spectacle) is the layout's spine, and it carries the factory's trunk lines (factory).** Three "
  "hero organs - breath at the head, the heart in the middle, the gut at the foot - give the factory a body the player "
  "can walk through and a centre they can always find, and the column is where the line shaft, the mains and the "
  "Throatway Spine run anyway.")
A("2. **One Choir Lung instead of a Pacemaker Lung and a Breath Mill.** Two rows of masked breathers would share one "
  "silhouette; one organ makes three products (rhythm, pneuma, the vines' exhaust). Temper moves to the Heart.")
A("3. **The Inmost Heart is kept, reworked.** The spectacle's quickening (images to frighten her before a raid) is gone. "
  "Her beat pumps strongest when she is calm, so the hive's interest is her rest; her alertness, which follows the alarm "
  "she hears, becomes the castes' temper. Heat is the engine deck's waste heat (factory), and the Heart's beat moves it "
  "(the Systole Bank's role) - the Shiver Roost is not needed.")
A("4. **The serum line is one Fever Thorn tree with its root-press (spectacle)** instead of a Gentling Chute and a "
  "Titre Press (factory): one striking device, the same multi-day schedule, and its fever warms the Warm Gallery.")
A("5. **The sedative loop runs on the Hush Cradle's condensate (spectacle)** instead of the Glass Kidneys' dross "
  "(factory): it wires an existing kind in and saves a fourth lying blood circuit. Salt comes from the Palate's gut crust "
  "(spectacle) instead of the Brine Sudarium.")
A("6. **The emotion harvesters are dropped (factory's judgement).** Physical labour and bounded physiology are the "
  "factory's register; torment engineered as the product is not (section 2).")
A("7. **The census is its own fixture (factory's Tally Spindle) with the spectacle's vial-wall image**, so the "
  "Carousel's panel stays about the procedure and the Tally's about finding people.")
A("8. **Two voices of calm, both kept**: the Murmur Conduit (factory: one captive's voice to every deck, who may slip "
  "hope) and the Consoler (spectacle: one effigy, one woman, a kin's kept voice from the existing Echo Cistern). With the "
  "Censer's haze the Cantor has three routes to quiet, each with a different cost.")
A("9. **The Ganglion is added** (spectacle; the factory's strongest later candidate), reworked so she is never kept "
  "awake: the crowns' grip and the relays' scream make the crowned economy depend on women who must agree.")
A("10. **The Twin Yoke is uncrowned** (digest, spectacle): its lever is the bond itself - pairs who care lift most, and "
  "a defiant pair is parted.")
A("11. **The Shelf Ward keeps the factory's fixed catwalks and treadle floors at the spectacle's scale** (two tiers a "
  "wall, three in large hives): nav-safe, and the springs are wound by her own free movement (no Night Mill).")
A("12. **The factory's mind kinds are kept**: the Lexicon Well (the stolen-goods router: a sink for every dead-end item), "
  "the Mind's-Eye Lathe (growth plans and sabotage by flaw), Mirror Hands (a captive's trade installed in the looms).")
A("13. **Slots are fixed per kind** (one `SLOTS` table, as today); hive size changes how many devices are built.")
A("14. **Keys were checked against the repository**: `throatway` (not `throat`: a body-part and attachment word used "
  "about 85 times), `ignition` (not `spark`: an icon name), `inmost` (not `heart`: a body organ key), `mindseye` (not "
  "`lathe`: a geometry helper in devices.js), `shelfward` (not `shelf`), `vigil` (not `lantern`: a block). None is an "
  "existing kind or block name; none contains a banned fragment.")
A("")
A("---")
A("")
A("## 2. The boundary screen as applied")
A("")
A("Every kind was re-checked against the seven content boundaries of `decisions.md`; its own rework is in its entry "
  "(section 4). Applied across all of them:")
A("")
A("* **Nothing concerning reproduction or the parts the framework never touches**, in mechanics or in words. Names "
  "were run through the tests' prefix word scans (`tests/test_hollow.py:43-45`, `tests/test_hollow_lines.py:87-91`, "
  "`tests/test_hollow_captive_mind.py:51-53`), which match at the start of any word, so compounds fail too (the "
  "digest's first name for #63 did, and was replaced; that kind is dropped anyway). #12 and #7 were renamed Root Bloom and Ichor Bellows so "
  "nothing suggests extraction from bone or lymph vessels; no farm word for offspring appears anywhere.")
A("* **Clothing is never taken, and everything stays dry.** The Lavage is entirely dry: a warm, dry antiseptic vapour and "
  "warm air, absorbed and gone, and her clothes stay dry; sleeves, cushions, nets and bands lie over the clothes; the "
  "Galvanic String's brine-gel is sealed in cushions and the Fever Thorn fans air, never water. The hot-fog Sudarium "
  "was dropped: a hall of sweating women risks a titillating read.")
A("* **Adults only, everywhere a hive touches.** Every put goes through `target_ok`, and so does every new selection "
  "path: the Carousel's routing, the Yoke's pairing, the Cantor's allocation, the choice of the Heart's woman. No one "
  "under 18 is ever routed into a hive - rescuers, kin searchers, watch parties, townsfolk, followers - and routing "
  "and activation refuse minors inside its extent.")
A("* **Nothing cuts, scrapes, grafts, marks or removes tissue.** A needle line, a fingertip drop or a prick through the "
  "sleeve is the most invasive act anywhere; every draw is draw-and-return with its circuit rinsed back on any stop; no "
  "bone, spine or lymph puncture (the Root Bloom collects from the blood; ichor is a plasma filtrate); the band replaces "
  "the Maw's burned mark in every hive, and an old mark fades within 3 game days of release.")
A("* **No lasting harm to memory or mind.** Hush, the learned calls and the home-gel comfort fade within days after "
  "release; the Ganglion's glimpses stop within a game hour; the Lethe Sluice was dropped; the v1 Memory Loom reads "
  "through contact filaments resting on the hair - no needles and no nosebleed.")
A("* **Distress is never the product.** The five emotion harvesters (#17, #22, #6, #76, #23) and the cold Roost were "
  "dropped; the Heart lost its quickening; the Mimic Glass talks with her and never shows images of fear or grief. Labour "
  "and bounded physiology remain - the register is the machines, the scale, the cold purpose, and her fear and resilience.")
A("* **No device kills.** Every new body field sits under the framework's vital floor (soft floor: ease to idle and ask "
  "for a rotation; hard floor: release to recovery); every draw has a floor and a session cap; moving devices stop for a "
  "stumble and never drag; sessions are capped.")
A("* **Poses neutral**: standing, seated, reclined, lying, curled, walking, working at a station, free in a niche - legs "
  "together, arms at the sides, forward or on rests; never kneeling - the v1 Echo Cistern too seats her upright on a "
  "bone bench, hands in her lap, a resonator plate at the jaw line, her mouth moving only when she speaks.")
A("* **The player's controls only inspect, care, sabotage, release, loot or change cosmetics.** Every dial moves only "
  "toward less harm; no verb starts or intensifies a procedure, lengthens a hold or moves anyone into a device (so 'hold "
  "her here', 'let her sleep on' and 'mark her for rest' were removed, and the player can never play the Carillon); "
  "sabotage that would break a device needs it empty or safely released first; player phrases come from fixed lists; "
  "every reaction to the player goes through `on_alarm(..., by=player)`, so creative mode stays silent. A gallery "
  "Display Stand holding a Hollow captive takes only its Field keys and Release from the player; its pose stays "
  "clamped to the neutral envelope, server-side.")
A("")
A("---")
A("")
A("## 3. The kinds at a glance")
A("")
A("| # | key | name | deck / hall | slots | pose | makes | eats | cx |")
A("|---|---|---|---|---|---|---|---|---|")
order = [k for dk, _ in DECKS for k in d["kinds"] if k["deck"] == dk and k["key"] not in EVERY] + \
        [K[x] for x in EVERY]
for i, k in enumerate(order, 1):
    hall = SHORT_HALL[k["key"]]
    deck = "every" if k["key"] in EVERY else str(k["deck"])
    mk, ea = GLANCE[k["key"]]
    cx = {"low": "L", "low-medium": "LM", "medium": "M", "medium-high": "MH", "high": "H"}[k["complexity"]]
    A(f"| {i} | `{k['key']}` | {k['name']} | {deck} / {hall} | {k['slots']} | {short_pose(k['pose'])} | {mk} | {ea} | {cx} |")
A("")
A("cx: L low, M medium, H high (LM, MH between). Slots are fixed per kind; a Shelf Ward device is one tier of ten niches.")
A("")
A("---")
A("")
A("## 4. The kinds")
A("")
A("Each entry: deck and hall; source concepts; what the hive uses her for and what it yields; inputs and outputs; slots "
  "and pose; the player's controls by theme (inspect / care / sabotage / release / loot / cosmetic); who tends it; "
  "complexity; the boundary rework applied.")
def entry(k):
    A(f"#### `{k['key']}` - {k['name']} ({k['alien_name']})")
    A("")
    A(f"- **Deck / hall:** {('every deck (listed on deck ' + str(k['deck']) + ')') if k['key'] in EVERY else k['deck']} - {k['hall']}")
    A(f"- **Sources:** {k['sources']}")
    A(f"- **Concept:** {k['concept']}")
    A(f"- **Inputs:** {k['inputs']}")
    A(f"- **Outputs:** {k['outputs']}")
    A(f"- **Slots / pose:** {k['slots']} - {k['pose']}")
    A(f"- **Controls:** {k['controls']}")
    A(f"- **Tended by:** {k['castes']}")
    A(f"- **Complexity:** {k['complexity']}")
    A(f"- **Boundary rework:** {k['rework']}")
    A("")
for dk, title in DECKS:
    A(f"### {title}")
    A("")
    for k in d["kinds"]:
        if k["deck"] == dk and k["key"] not in EVERY:
            entry(k)
A("### Every deck")
A("")
for x in EVERY:
    entry(K[x])
A("---")
A("")
for n, (title, key) in enumerate([
        ("The resource catalogue (no dead ends)", "resources"),
        ("Lines, halls and the flows between them", "lines"),
        ("People-moving and herd-keeping (Keeper throughput)", "movers"),
        ("Doctrines and the size table", "doctrines"),
        ("Rejected, merged and in reserve", "rejected"),
        ("Risks, decisions left open and suggested waves", "risks")], 5):
    A(f"## {n}. {title}")
    A("")
    A(block(d[key]))
    A("")
    A("---")
    A("")
open(out, "w").write("\n".join(L).rstrip("-\n ") + "\n")
print("wrote", out, len("\n".join(L)), "chars")
