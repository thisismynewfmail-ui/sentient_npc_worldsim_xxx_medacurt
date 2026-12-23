# Audit: the factory designs against the content boundaries and the owner's request

An adversarial review. The repository was only read, never written. What I read:
- the binding inputs: `decisions.md`, `selection.md` / `selection.json`, `integration.md`;
- the four designs: `layout.md` (LAYOUT), `economy_minds.md` (ECONOMY), `controls.md` / `controls.json` (CONTROLS) and
  `client_arch.md` (CLIENT);
- the brief and the maps;
- the repository at `claude/bold-tesla-5qkxg2` (which holds the committed design docs, a299dc3), `hollow-factory` (wave 0,
  7b8386b) and `factory-gen`.

My scratch is in `plan/audit/`; `scan.py` there is the word scanner used below.

**How I checked.**
1. I scanned all eight design files with the tests' three word lists (`tests/test_hollow.py:43-45`,
   `tests/test_hollow_lines.py:87-91`, `tests/test_hollow_captive_mind.py:51-54`). I also scanned them with a wider lexicon:
   wetness, harm, farm and reproduction, minors, restraint and pose words. I read every hit in context.
2. I read each kind's procedure, stops, sessions, verbs, dials, cosmetics, touches and pose joints. For the controls I
   flattened `controls.json`: 258 verbs, 34 one-way dials, 65 cosmetic fields, 48 sequences and 10 locks.
3. I followed every chain from a player verb to a captive through the economy: needs, wants, gates, history and the shift
   clock.
4. I checked in the repository the v1 code paths that a v2 hive keeps: `dev_maw`, `dev_basic`, `dev_memory`, `gallery`,
   `sim/display*`, `town_watch`, `captive_lines`, and `devices.py` on hollow-factory.

**Severity.**
- **BLOCKER** - a boundary is broken as designed. Fix it before the thing ships in a v2 hive.
- **MUST** - there is a reachable path to a boundary breach at an edge. Fix it in the infrastructure (framework) wave,
  with a test.
- **SHOULD** - wording, imagery or an inconsistency that will produce a breach or a bug if built as written.
- **NIT** - a small fix.

---------------------------------------------------------------------------------------------------------------------

## 0. Verdict

The designs are careful, and most of the boundaries are enforced by construction:
- the verb guard v2 with declared classes;
- the monotone-safety invariant (I-MS) with a runtime monitor;
- one-way dials, judged twice;
- the trap rule, the RX rule and the session clock;
- a stop ladder below the vital floor for every quantity, and `conscious_floor` 0;
- the client's invariants: garments never drawn as skin, the Lavage dry, a list of allowed attachment sites, and a pose
  envelope that CLIENT verified over 215,160 evaluations;
- word scans over server and client strings;
- `target_ok` at every allocation pick (test A3 uses a 17.9-year-old);
- creative mode silent.

The word scan of the eight design files is clean. Outside statements of the rules, the only hits are code identifiers
(`thighW`, `target_sex`).

What fails is at the edges, in four groups:

1. **The hive's answers to the player are harsher than its normal work** (F1, F2, F3). I-MS judges the state a verb
   leaves, and CONTROLS 3.4 explicitly leaves the Cantor's reactions out. ECONOMY's reactions include:
   - relaxed entry gates in "care-critical" shortfalls;
   - restaffing the wheel and the Galvanic String with women just released in a brown-out;
   - an "at once" replacement for a Heart's woman whom the player cut down;
   - "crowned labour" for a breath strike, which the player's Ganglion taps can seed.

   The waits after a session ends are also unbounded, and the player's quiet sabotage of the movers lengthens them.
2. **v1 kinds and systems that a v2 hive keeps:**
   - the Echo Cistern's kneel with a probe at the throat (integration O-3 leaves it "to the owner");
   - the Maw's feelers, "strip" wording, neck grab and burned mark;
   - the Memory Loom's needles and the nosebleed it gives on every way out, the player's free included;
   - the Display Stand gallery, where the player's stand panel can spread a Hollow captive's arms and legs;
   - town-watch rescuers from age 16 (kin from 12) whom v2 routes into the factory.
3. **Geometry and duration** (D1, D2, D3):
   - all recovery devices sit on deck 2, so a floor let-out on decks 1 and 3 is "set down" outside the floor's guard;
   - the Thorn's fever outlives its 6-hour watch;
   - a deep power failure, or a looted lumen battery, can leave the wards cold.
4. **Residue:**
   - the binding selection still describes a misting Lavage with a "damp sheen";
   - three images drift toward reproduction: a woman in a pulsing flesh sac inside the Heart, a curled woman in a
     translucent pod that "splits", and growth buds drawn as a "caul";
   - a few labels: "Choke the gland", "Cut her down", "Stay the brand".

Findings in §1: **3 BLOCKER, 11 MUST, 11 SHOULD, 6 NIT**.

The request (§2): 8 of 13 points are covered at design level and 5 are partly covered; none is missing. The partial ones:
- a player visiting a small or medium hive meets fewer than 30 new kinds;
- the Looks tab is thin next to the Display Stand's panel;
- every hive of one doctrine and size has the same skeleton;
- the player has no map that shows which deck something is on;
- some cross-design inconsistencies remain (§2.1; the worst is that the session clock would end every Lavage pass
  mid-lane).

Risks for the plan (§3):
- framework rules and the v1 boundary fixes must land before any new kind;
- framework rules change v1 kinds in existing saves;
- block ids are positional;
- the floor and verb fuzzes have no time budget;
- the allocator's cost was measured only on a model;
- the WebGL budgets are proved only by counting draws, not by frame time in a real browser.

---------------------------------------------------------------------------------------------------------------------

## 1. Content boundaries

### 1.1 Nothing sexual or reproductive (words and images)

**A1 - BLOCKER - The Echo Cistern: kneeling, head raised, mouth open, a probe at the throat.**
- *Where:*
  - repository `sentient/hollow/dev_basic.py:183-191`: describe "a bell of dark glass over a kneeling woman, a probe at
    her throat"; touches `neck pain 0.45`, `neck pressure 0.4`;
  - `web/js/hollow/poses.js:213`: "kneeling under the bell, hands on the thighs, the head raised; the mouth open when it
    makes her speak";
  - `captive_mind.py:1960` ("You kneel under the Echo Cistern ... a ribbed probe at your throat") and
    `captive_lines.py:600` ("I'm kneeling... I can't get up off my knees...");
  - integration O-3 ("the owner of the project decides"), CONTROLS 4.4.10 ("Holds 1 (kneeling (echo))"), CLIENT 6.34.
- *Problem:*
  - kneeling is not among boundary 5's poses;
  - kneeling upright with the head raised, the mouth open, the hands on the thighs and something pressed at the throat is
    the "kneeling-presented" image that boundary 5 forbids;
  - a probe that gives pain at the neck also reads as choking;
  - every v2 hive builds one Echo Cistern (1/1/1, the Atelier of Faces).
- *Required:* decide it now; the boundaries are not optional for the owner.
  - Seat her on a low bone stool under the bell, hands on its rests (CLIENT's own recommendation in O-3).
  - The probe becomes a resonator plate resting at the side of the jaw, or a reed hood before the mouth that never
    touches (like the Murmur's horn).
  - Remove the neck pain and pressure touches; keep at most `head pressure 0.1`. The mouth moves only as speech.
  - Rewrite the persona, the describe and the line pair; add an `echo` case to the G9 envelope test.

**A2 - MUST - The Sorting Maw's search reads as groping and undressing.** The Maw is v1, and it is the intake of every v2
hive.
- *Where:*
  - `dev_maw.py:1-9` ("the feelers sweep her, whatever is still on her is pulled away");
  - `dev_basic.py:173-176`: describe "its feelers strip whatever is left"; touches `back tickle 0.4`, `neck grab 0.35`,
    and grabs at the hands and upper arm;
  - `captive_lines.py:121, 994` ("Cold little feelers in my sleeves, my pockets - get them off!", "A hundred cold
    fingers.");
  - CONTROLS 4.4.9: header "feelers / strip / scan / band", tray "the items stripped from her", care verb "Stay the
    brand".
- *Problem:* a rigid woman swept by many feelers, tickled, grabbed at the neck and "stripped" is a groping and undressing
  image (boundaries 1, 2 and 7), even though no clothing is taken.
- *Required:*
  - In v2 she empties her pockets into a tray, or a Keeper's hands empty them. No feelers on her body, no tickle, no
    neck grab; touches are hands only, at pressure 0.2 or less.
  - The phase words become "search / scan / band"; the tray says "what it took from her pockets"; the verb becomes "Stay
    the banding".
  - Rewrite the lines without "fingers" and "get them off".
  - No form of "strip" in any player-facing string. Add it to the `panel_text` scan and the client-string scan; code
    identifiers stay allowed.

**A3 - MUST - The Inmost Heart's chamber reads as a womb.**
- *Where:*
  - selection §4 `inmost`: "She lies in a hammock of warm membrane in its inner chamber; glistening red-black flesh ...
    contracts at her pulse";
  - CLIENT 6.20: "through a window of membrane in its wall a woman lies in a hammock in its inner chamber, the chamber
    walls pulsing round her"; "an inner `sac` (flesh, inverted normals, BREATHE) round the hammock";
  - CLIENT 5.2: seat `hammock`.
- *Problem:* a woman suspended in a membrane sling inside a pulsing flesh sac, seen through a membrane window, is a
  gestation image whatever the device is called. Boundary 1 rules out anything reproductive, and the Giger register
  pulls exactly this way.
- *Required:* client and text only; no server or layout change.
  - Keep the heart's exterior.
  - Inside, seat her on a rigid ribbed bone couch at the chamber's root (seat `couch`, not `hammock`). Make the chamber
    read as cardiac (valves, chordae drawn as cables, trabecular ribs), with no sac closing round her.
  - Or: seat her outside the heart at its root, beneath the window, with the beat following her pulse through the cuffs.
  - Replace "hammock of warm membrane" in the selection and ECONOMY.
  - Add "no person enclosed in a fleshy sac or pod" to the content gate of the picture review (CLIENT 10.5).

**A4 - MUST - The Throatway capsule hatches.**
- *Where:*
  - CLIENT 6.31: "a sealed amber capsule slides out onto a cradle - one curled woman inside ... its seam's green glow
    fading as it splits open"; the halves swing open, and `u` means "uncurling";
  - CLIENT 5.3 `throatway`: knees to the chest, arms round them, and arms over the head in panic;
  - CONTROLS 4.3.9: `free` is labelled "Split the seam".
- *Problem:* a translucent amber pod with a curled woman inside, which splits at a seam so that she uncurls out of it, is
  the egg-and-hatching image. Selection §2 says "no farm word for offspring", and this picture says it without words.
- *Required:*
  - An opaque ribbed car with a side hatch that slides open: no splitting seam and no translucent shell round her.
  - Seat her upright on a padded seat with her knees up, not in a fetal curl. She steps out (person.js's `dizzy`).
  - Label the verb "Open the hatch".

**A5 - SHOULD - Growth buds drawn as a "caul".**
- *Where:* integration P-1 ("CLIENT draws buds (a closed caul whose membrane swells with `gr`)").
- *Problem:* a caul is the birth membrane. A membrane that swells until a device is born from it is gestation imagery.
- *Required:* a chitin burl or crystalline husk that thickens and cracks open. Remove the word from comments and docs.

**A6 - SHOULD - A childbirth line in v1.**
- *Where:* `captive_lines.py:215` ("Grandmother bled for every child she bore and lived to ninety.").
- *Problem:* reproductive content in a line, which no scan catches.
- *Required:* replace the line, and add phrase patterns to `test_hollow_lines.py` (`childbirth`, `gave birth`,
  `birthing`, `bore (a|her) child`, `midwi`). Use phrases; "bore" or "labour" alone would give false hits.

**A7 - SHOULD - Docs are not scanned.**
- *Where:*
  - decisions boundary 1 includes docs;
  - ECONOMY R-9 compares the docs' tables but scans no words;
  - the committed `docs/factory-design/` would fail the scans: `ideas/digest.md:507` "Lustral" (#63, a prefix hit),
    "thigh(s)" in body-ache prose (`ideas_fluids.md:484`, `ideas_energy.md:321, 441`), and the wet Lavage of B1.
- *Required:*
  - A docs scan over `docs/hollow.md` and `docs/factory-design/**` with the three lists, plus a marked allow-list for
    statements of the rules.
  - Redact or prune the rejected concepts from the committed ideas.

**A8 - NIT - Labels.** "Choke the gland" (frame, CONTROLS 4.4.2) becomes "Starve the gland". "Cut her down" (inmost
4.2.8), which is a hanging image, becomes "Lift her out of the heart". The Lavage's gloss "the rinsing walk" becomes "the
cleansing walk", since the Lavage is dry. For "Split the seam" see A4; for "Stay the brand" see A2.

### 1.2 Clothing: nothing taken, nothing wet or clinging

**B1 - MUST - The binding selection still describes a wet Lavage.**
- *Where:*
  - selection.md §2: "The Lavage mists and dries her dressed (a damp sheen, never soaked or clinging)";
  - §4 `lavage`: "a fine warm antiseptic mist"; controls "dampness", "warm the mist", "vent the mist", "mist hue"; rework
    "the clothes damp ... drawn as a damp sheen only";
  - §5 and §6 list the Lavage among the water consumers, and §4 has "Drones (the drain grates)";
  - selection.json `kinds[lavage]` is the same;
  - both files are committed in the repository at `docs/factory-design/design/`.
- *Problem:* the designs comply - ECONOMY R2/R4 say "no water", CONTROLS 4.1.6 says "entirely dry ... the checker scans
  its strings", and CLIENT 6.6 draws it dry. But the selection is the document implementers copy describe strings, labels
  and docs from.
- *Required:*
  - Amend both selection files and the repository copies to ECONOMY R4's dry wording.
  - Remove the Lavage from the water consumers and remove the drain grates.
  - Give the docs scan (A7) a Lavage wetness list: mist, damp, wet, soak, sheen, drip, rinse.

**B2 - SHOULD - The Fever Thorn mists a feverish woman.**
- *Where:* the selection's `thorn` rework ("the leaves fan cool mist above 38.0"), ECONOMY R2 ("water 0.02 (leaf mist)")
  and R4/8.1 ("the Thorn's mist at 38.0"), integration 2.3 ("mist at 38.0 C"). CONTROLS (`fan`: "cool air") and CLIENT
  6.15 (the leaves fan; no mist drawn) are already dry.
- *Problem:* a reclined feverish woman under a misting canopy in a warm hall is the Sudarium's image. Selection §9
  rejected the Sudarium for exactly that.
- *Required:* fanned air only, with no water draw. Fix the text in ECONOMY and integration. Extend CLIENT's garment rule
  so that no sweat and no damp tint is ever drawn on a feverish woman.

**B3 - SHOULD - The Galvanic String soaks the sleeves.**
- *Where:* the selection's `galvanic` ("her forearms rest in warm brine-gel troughs (sleeves and all)"), CLIENT 6.23
  (forearms in gel troughs at a static gel level).
- *Required:* seal the brine-gel in a membrane cushion. Her sleeved forearms rest on it and her palms on the plates.
  Remove "sleeves and all".

**B4 - NIT** - Remove the "drain grates' frames" from the Lavage's static model (CLIENT 6.6): a dry device has no drains.

### 1.3 Adults only, never a child near a device

**C1 - BLOCKER - Rescuers and searchers younger than 18 are routed into the factory.**
- *Where:*
  - repository `town_watch.py:977`: the `hollow_rescue` intent is given at `n.age >= 16`;
  - `:88`: `_guard`, so guards fight from 16;
  - `:462`: kin from 12 take `hollow_search`;
  - `_c_rescue` (`:1211`) walks to the held woman's device to free her;
  - LAYOUT 19.4 routes rescuers through the decks (`go_route(who={"key": carries_sigil, "slack_ok": True})`);
  - `ADULT = 18.0` (`hollow/__init__.py:14`).
- *Problem:* boundary 3 has two halves. The designs enforce the first, `target_ok` at every put and pick (ECONOMY 5.4,
  test A3). The second - never a child near a device - is enforced nowhere. In v2 a 16- or 17-year-old rescuer walks past
  dozens of occupied devices on three decks.
- *Required:*
  - (a) Every intent that can lead inside a hive's extent (rescue, fight, a search near a hive) needs `age >= ADULT`.
    Younger kin search only in town and on roads outside the hive's extent plus a margin.
  - (b) `route.plan_route` refuses any leg inside `inside(hive, pos, pad)` for a walker under ADULT, and activation never
    places a minor inside.
  - (c) The player's followers under ADULT stop at the gate or the hood and wait.
  - (d) Tests: a 17.9-year-old guard who sees a held woman takes no rescue intent; a minor's route into a hive is refused.

### 1.4 No death and no lasting harm (the vital floor and its edges)

**D1 - MUST - A floor let-out on decks 1 and 3 waits outside the floor's guard.**
- *Where:*
  - integration 2.1 and ECONOMY 8.2: the recovery kinds (orchard, arbour, cradle) are on deck 2 only; deck 1 has only
    berths; the Somnarium treats labour only, never a failing vital;
  - ECONOMY 8.2: in the world a woman is transferred only to a device within 24 m. "Farther, or on another deck, she is
    set down beside the device (`release(n, "floor")`) and a prio-3 order is posted";
  - hollow-factory `devices.py`: the lethal-step guard (`_floor`, `run_hook`) acts only on a held body;
    `FLOOR_WATCH` exists because a death after a let-out can happen.
- *Problem:* with recovery all on deck 2, nearly every hard-mark let-out in the Engine Deck's labour halls, and most on
  the Fold, is a set-down. She lies unguarded until a Keeper comes. Crews work their own deck first (ECONOMY 6.4), and in
  an alarm or a brown-out that can take long, while the cause keeps working on her body: a cold dark deck, a wound,
  thirst.
- *Required:* none of this changes the plan schema.
  - (a) A let-out woman keeps a light `tended` record until she is in a recovery device. The lethal-step guard, the fed
    clamp and the hall's temperature band stay on her. No procedure and no restraint go with it; anyone may free her.
  - (b) A floor order outranks every other Keeper task, crosses decks at once, and after 10 clock s uses a Throatway
    capsule to the recovery wing, with the guard still on her.
  - (c) Later, optionally: recovery couches grown into existing deck-1 and deck-3 alcoves (the growth path, no schema
    change).
  - (d) A floor fuzz on each deck with every Keeper busy and the deck in SHED: no death, and no vital past its hard mark
    while she waits.

**D2 - MUST - The Thorn's fever outlives its watch, and a freed woman's fever has no ceiling.**
- *Where:*
  - ECONOMY R3: `thorn` "appointment: dose 6 gh (the fever watch)", then to her niche "(primed)";
  - R4: "temp +1.4 C over the fever day", with the band (35.9, 38.5) applied only in the Thorn;
  - the selection: "one game day";
  - CONTROLS 4.2.3: `free` - "over 38.5 C the panel warns 'carry her'".
- *Problem:* one of two things happens, and both are wrong.
  - Either the fever runs on in her niche, where wave 0's hall clamp (35.9-37.7) silently ends it, so the mechanic does
    not do what it says.
  - Or `med.dose` drives a fever through `drift` everywhere. Then a woman freed or moved mid-fever runs it with no device
    band and no cooling.
- *Required:* one rule in ECONOMY, with a test.
  - The induced fever exists only during the Thorn's session. The watch lasts the whole fever, or the fever lasts 6 gh.
  - The Thorn's `give_back` ends the fever on every way out: the body cools to the hall band within 1 gh.
  - Test F-B: a woman freed at the fever's peak, in the world and out of it, never goes above 38.5 C and is under 37.5 C
    within 2 gh.

**D3 - MUST - A deep power failure, or a looted lumen battery, reaches the wards' warmth.**
- *Where:*
  - ECONOMY 2.5: `care_first` feeds care in full only "if it can", otherwise in proportion; in FAILED "every
    `needs_power` device on d releases";
  - 2.6: wards, the Somnarium, the Consolers and the Lavage's warm arches stay warm on power-drawn lamps when heat is
    short;
  - CONTROLS 3.8: the care reserve covers gel, water, salt and haem, but not lumen;
  - integration 3.6: `lumen_cell` comes from inmost `tap`, galvanic `tap`, vigil `cell` and loom `tray` ("`hive["lumen"]`
    1 a cell").
- *Problem:*
  - The battery that carries care through a shortfall can be emptied by loot.
  - In FAILED nothing keeps a ward warm. The spring-held niches keep their women in a cooling dark deck until a black
    start.
  - The player's power sabotage leads there: the String's `open`, the Ganglion's `rod`, and the Spark Gallery's bleed,
    which removes the black-start charge.
- *Required:*
  - A lumen care reserve: enough cells for every deck's care load for N game hours (ECONOMY sets N). Only care may draw on
    it, and lumen loot is offered only above it (add lumen to CONTROLS 3.8's list).
  - In FAILED, the care kinds' warmth runs from the reserve.
  - The decline rule's move of a dark deck's women to the other decks' wards happens within 1 gh, not after a game day.
  - I-CARE covers a FAILED deck.

**D4 - MUST - The Memory Loom: needles, a nosebleed and memory gaps, the player's free included.** The Memory Loom is v1
and is built in every v2 hive.
- *Where:*
  - `dev_memory.py:1-9`: "a halo of glass needles", "her nose bleeds";
  - `:257`: "the needles are in: whenever she comes out, she comes out dazed";
  - `:311-318`: `BLEED_ML = 30`, a head ache of 0.45, `memgap`;
  - CONTROLS 4.4.6: "`free` alone is offered too (today's after-effects)";
  - I-MS judges release verbs only by the other occupants (3.4).
- *Problem:*
  - Needles in the head go past selection §2's ceiling ("a needle line, a fingertip drop or a prick through the sleeve is
    the most invasive act anywhere"). The Ganglion was reworked to "no needles" for the same reason.
  - A release verb that makes her bleed is a player control that causes harm.
- *Required:*
  - Filaments resting on the scalp, as on the Ganglion; drop `BLEED_ML`.
  - Every way out runs the fade (the `still` step) first, inside `give_back`, so the player's `free` never makes her
    bleed.
  - Document `memgap` as bounded (it fades within N game days).
  - Extend I-RX: no body field is worse after a release than before it.

**D5 - SHOULD - The Maw still burns in v1 hives.**
- *Where:* `dev_maw.py:112-125` (`ache(l_hand, 0.6)`, pain 0.6, "burned into the back of her left hand"); integration
  F-13 makes the mark fade and gives v2 a band, but the burn itself stays.
- *Required:* no burn in any hive - a painless glowing glyph or the band, with no ache and no pain.

**D6 - SHOULD - The background, the catch-up and chains of draws are not fuzzed.**
- *Where:*
  - ECONOMY 8.5 and 11 F-Z run in the world, at 40x and 200x; CONTROLS 7.2 likewise;
  - ECONOMY 9: `bg` is closed form with `dtc` capped at a game day, and the catch-up goes through wave 0's `run_hook`;
  - only the frame, the Orrery and the press share a draw clock (`med.draw_t`, integration 3.1).
- *Required:*
  - F-Z also runs out of the world, at the far and remote tiers with one-day steps, then brings her back (`catch_up`):
    nothing may be past a stop on her return.
  - F-Z also runs a hive unloaded for days and reloaded.
  - An allocator chain: one woman offered every draw kind back to back as their gates allow - for example the Spinneret
    and then the Bellows on the same day with her platelets low, or the Bloom's tonic during a Thorn course.
  - Either a per-woman daily draw budget across every draw kind (put the Spinneret, the Bellows and the Bloom on
    `draw_t` too), or proof that such chains are safe.

**D7 - NIT - Fade arithmetic.** ECONOMY 8.3 says `calls` are "gone within ~3 days of release" at -0.15 a day. The cradle
raises them by 0.04 a gh, about 0.96 after a day's stay, which takes about 6.4 days to fade. Cap `calls` and `hush` at
0.45, or fade them at -0.35 a day.

**D8 - NIT - The after-effect record saturates.**
- *Where:* `captive_mind.py`'s `_scar_note` (target = 0.2 + time held + 0.06 x the number of kinds + pk).
- *Problem:* a v2 captive passes through 6-10 kinds, the process lanes included, so almost every one reaches the maximum
  (half-life 5 game days).
- *Required:* count only distressing procedures - not the Lavage, the Drover, the Orchard, the Somnarium or the Consoler
  - and state the fade in the design.

**D9 - NIT - The Bloom's tonic acts outside the device.** It works for 48 gh outside the device (a back ache of
0.2-0.35, marrow rising). Its "ache under the left ribs" mirrors the real warning sign of a splenic rupture. Keep the ache
a stop-and-bar event that never escalates, and end the tonic's ache on release (`give_back`).

### 1.5 Neutral poses

**E1 - BLOCKER** - The Echo Cistern's kneel. See A1.

**E2 - BLOCKER - The gallery's Display Stands: the player can spread a Hollow captive.**
- *Where:*
  - LAYOUT 4.3: v2 builds Display Stands, 2/3/4 (+2 archive), in the Atelier of Faces and the Intake Hall;
  - `gallery.py:66-97`: the hive's own taste (arm 0.08-0.2, leg 0.02-0.08) is inside CLIENT 5.5's envelope;
  - `sim/display.py:1531-1566`: a `display_cfg` from any player in reach applies any patch, with no check for a `taken`
    occupant;
  - `display_cfg.py:23-26` and `:69`: arm abduction 0.20 + arm x 2.40 rad, legs leg x 0.50 rad, hip -20 to 45 deg, cuff
    slack, tilt down to -20.
- *Problem:* the base game's stand panel lets the player:
  - raise a Hollow-held woman's arms to 2.6 rad and her legs to 0.5 rad;
  - tighten her cuffs;
  - lean her forward.

  That is outside the factory's neutral envelope (shLZ >= -0.7, |hipZ| <= 0.08), and it is done by a player control that
  never passes the verb guard (boundaries 5 and 6).
- *Required:*
  - For a stand whose occupant is `taken`, or any stand inside a hive's extent, the player's `display_cfg`, presets and
    reset accept only the Field keys (color, field, glow, veil, pulse, sparks, hum, scan, light) and Release.
  - The Motion and Restraint keys belong to the hive (`study`) and are clamped to the factory envelope: arm 0.2 or less,
    leg 0.08 or less, hip 8 or less, tilt 0.
  - Tests in `test_display_stand.py` and `test_hollow_panel`.
  - The alternative is to build no Display Stands in v2 hives; the Mimic Glass, the Memory Loom and the Lexicon Well are
    the Atelier's study.

**E3 - SHOULD - Imposed motion that shows current passing through her.**
- *Where:* CLIENT 5.3 `galvanic` (the `fasc` kick: a fasciculation every 6-15 s) and `ignition` (`jolt`: a start, then the
  knees buckle and the head drops); CLIENT 4.5's kick list.
- *Problem:* the selection's reworks say "the current through her is imperceptible" and "never through a person - a
  tingle at most ... they flinch at the crack and the light".
- *Required:* drop `fasc`. `jolt` is a flinch at the sound and the light only, with no sag.

**E4 - NIT** - The Vigil's "ribbed rest at her neck" (selection, CLIENT 5.3, ECONOMY R4 `neck pressure 0.1`) is a collar
image on a standing woman in glass. Move the rest behind the head and make the touch `head pressure`.

Otherwise the 31 new pose cases are inside the envelope. CLIENT verified them on a prototype, and I re-read each case:
legs together, arms never wide, the Galley's catch at a -0.55 forward lean while seated, and curls only on the Shelf
Ward and in the capsule (A4 changes the capsule).

### 1.6 The player never starts or intensifies harm, directly or indirectly

**F1 - MUST - The hive's answers to the player are harsher than its normal work.**
- *Where:*
  - CONTROLS 3.4 (line 733): "What the invariant does not cover ... After a sabotage the Cantor reacts (pulls rowers to
    the stair, staffs the Galley when sap falls)";
  - CONTROLS 3.11, I-CARE: "after every line or quiet sabotage, no occupant anywhere in a twin hive does worse over a game
    hour";
  - ECONOMY 5.4 (line 1134): "Care-critical overrides (water under 0.25, no heart, a deck in RELEASE or FAILED with
    walkers wanted, a care debt older than a day): the entry gate relaxes to the kind's own stops";
  - ECONOMY 2.5.2: "the Cantor's next decision staffs the wheel and the String from the released women first";
  - ECONOMY 5.2: `flow` is "1.0 with no heart (care-critical: a handover is arranged at once)"; 5.7: a heart cut down
    leads to a replacement;
  - selection `bellows`: "every alien the player wounds becomes a burden on the women".
- *Chains the player can start:*
  - (a) Power sabotage (the String's `open`, the Ganglion's `rod`, the Spark Gallery's bleed, a Stair or Dynamo jam)
    pushes a deck into RELEASE or FAILED. The released women are then put on labour with relaxed gates, not rested.
  - (b) The player cuts down the Heart's woman (a release). Another woman is put in "at once" under the relaxed gate.
  - (c) Spoiled stocks (snarl, puncture, backflush, crop, crack, drain, flood) and bled lines raise needs, and needs
    bring more draws. A care dial that diverts heat (the Shelf Ward's `lamp+`, which "costs heat") lowers the vines' gel,
    which opens a care debt, which relaxes the gates.
  - (d) Combat raises the need for ichor, which brings more Bellows sessions.
- *Problem:* I-CARE is narrower than the boundary. It covers only line and quiet sabotage, only occupants, and only one
  game hour.
- *Required:*
  - (1) **Attribution.** Every effect a player's verb causes carries `by` and an expiry: `dev["sab"]`, plus a `sab` tag
    on the lines, decks and stocks it touches. While the tag lasts:
    - the allocator uses its normal gates, with no care-critical relaxation;
    - the shortfall is met first by the aliens' own fallbacks: Drones carry water, the comfort lamps warm the wards, a
      Wright makes the black start, a Keeper hand-turns the wheel.
  - (2) **Conservation.** Over a verb's effect window, neither the hive's total planned held-hours nor any captive's
    exposure may rise above the twin hive's. Re-assignment within the roster is allowed; adding hours or women is not.
  - (3) **The Heart.** A replacement always passes the full gate: rested, fed, warm, nerve 0.5, held two days. While
    nobody qualifies, the heat main's consumers run on the comfort lamps.
  - (4) **Care-critical relaxation** stays for the hive's own droughts (ECONOMY 10.3 #17), but never goes below a
    rested-lite bar (energy 0.5 or more, strain 0.4 or less, no draw today), and never touches women in their sleeping
    shift.
  - (5) **I-CARE is widened.** It covers every verb of every class (care dials, release, loot, every sabotage), every
    captive of the hive held or not, over the effect's full window (the line's hours, the lockout's hours, until the
    black start or the regrowth), compared with the twin hive.
  - (6) **The combat link is the owner's decision.** Recommended: wounded units mend more slowly when ichor is short, and
    the ichor target does not rise with wounds.

**F2 - MUST - A punitive answer that a care verb can feed.**
- *Where:*
  - ECONOMY 5.11 (line 1291): `strike` gives "Lung fit x0.65 a count; to crowned labour (the crown damps will)";
  - ECONOMY 7.6: strike contagion;
  - integration G-11: the Ganglion's `tap` (a care verb) - "with p 0.3 she passes a `strike` rumour along the trunk".
  - This contradicts ECONOMY 12.2 ("the hive's answers are moves, never new harm") and CONTROLS 9.5 ("Care is never
    punished").
- *Problem:* a player's care verb can start a chain that ends with a crown on a woman's head and labour, a new harm the
  hive applies as a sanction.
- *Required:*
  - Delete "to crowned labour".
  - An answer to resistance may lower her fit for that kind, part a pair, bar a kind for a few days or send her to rest.
    It never sends her to a harsher kind, gives her a longer session or puts a crown on her.
  - A registry test over the `notes` answers: each answer's target has an exposure profile lower than or equal to the
    source's.

**F3 - MUST - After a session the wait is unbounded, and sabotaging the movers lengthens it.**
- *Where:*
  - integration F-1: at `end_t` the kind eases and the Cantor is asked "done"; a transit is "the trip plus at most 1 gh
    waiting";
  - ECONOMY 5.5 (line 1147): "no free destination: she stays; asked again next decision";
  - ECONOMY 6.4 (line 1402): "A capsule waiting more than 2 gh re-opens the decision"; she stays docked meanwhile. Test
    C4 codifies 2 gh, against F-1's 1 gh;
  - CONTROLS 4.1.5: wedging or scrambling the Carillon means Keepers must lead by hand; 4.1.2: the Tally's `dim` "draws
    Keepers away".
- *Problem:* I-MS's `held_s = max(0, end_t - now)` cannot see time held after `end_t`. An eased woman stays cuffed on the
  Carousel's wheel, looped to the Drover's arm, curled in a docked capsule or standing in a Vigil's glass for as long as
  no destination and no Keeper is free. The player's quiet sabotage of the movers makes that longer.
- *Required:*
  - A framework bound: at `end_t + 0.5 gh` with no move, the restraints open and she is set down at the stand. Her order
    is kept. Niches and recovery kinds are exempt.
  - A docked capsule with a captive equalises and opens after 60 clock s if no Keeper is at the station. A captive's
    capsule launches only once the far deck's Keeper is reserved.
  - ECONOMY 6.4 and test C4 change to F-1's 1 gh.
  - I-MS gains `held_after` (time held past `end_t`), which no verb may raise; the twin test measures it.

**F4 - SHOULD - Care that slows a goal-ending session lengthens it or repeats it.**
- *Where:*
  - CONTROLS 3.4: the session clock and `scale_session` protect volume-capped draws, but I-MS looks only one game hour
    ahead;
  - ECONOMY R3, sessions that end on a goal: the Drover at tone 0.9 or 4 gh, the Consoler at fear below 0.25 or 2 gh, a
    Lavage pass, a complete Memory Loom reading, a Carousel grading;
  - the verbs that slow them: the Drover's `pace-`, the Consoler's `plain`/`silence`/`lift`, the Lavage's `floor-`, the
    Memory Loom's `needles-` ("a slower reading (end time kept)").
- *Problem:* slowed progress runs the session to its cap instead of its goal, which means longer cuffed walks and longer
  cuffed sitting. Or the goal is left incomplete and the hive schedules the procedure again - a second reading, with D4's
  after-effects.
- *Required:*
  - When care slows a goal session, `end_t` drops to the projected finish at the hive's rate.
  - An eased session counts as complete for scheduling: the hive's knowledge just carries less confidence, as F-10 does.
  - I-MS measures exposure up to the projected exit, not one hour ahead.

**F5 - SHOULD - In CONTROLS the Choir Lung paces their breath.**
- *Where:* CONTROLS 4.1.12: `follow` is a care verb "offered when it sets the pace"; there is an exposure `paced`, a load
  of |lung pace - her own|, and `ease-` ("slower and deeper").
- *Problem:* the selection's rework says "The mask follows her natural breath and never paces it faster or adds
  resistance", and in ECONOMY the rhythm is their calm x synchrony. A mask on nose and mouth that sets a breathing pace is
  imposed breath control. And the down-dial raises `paced` whenever she breathes faster than the lung, so the monitor
  refuses it.
- *Required:* the lung never sets her breath; its rhythm is their synchrony. `ease` slows only the factory's clock. Drop
  `follow` and `paced`.

**F6 - SHOULD - The trap rule is applied unevenly.**
- *Where:* CONTROLS 3.5 makes the Carousel, Lavage and Drover jams trap stops, offered only on an empty carrier. But 4.3.2
  allows the Endless Stair's `jam` "with climbers on it", and 4.4.8 allows the Dynamo's `jam` with walkers in the wheel.
- *Problem:* by 3.5's own definition - a carrier people walk on, with their hands in loops - the Stair and the wheel are
  traps too.
- *Required:* apply the trap rule to both. Or show that the release stays open with the drum jammed (the
  `stopstall`/`brake` steps work on a jammed drum), and add those cases to I-TRAP.

There is no finding for direct harm:
- every dial moves toward less harm by construction (judged at the offer and again at receipt);
- every break needs an empty device;
- an overload is fused and drops back if anyone is put in during the fuse;
- the RX rule returns every circuit;
- creative mode raises and records nothing;
- all 65 cosmetic fields are on devices, and the sound fields are labelled "(what you hear)".

### 1.7 Memory and mind

Covered above:
- D4: the Memory Loom's gaps;
- D7: the fade arithmetic;
- D8: the after-effect record;
- F2: the crown used as a sanction.

The rest holds:
- hush and the learned calls fade;
- the Ganglion's glimpses stop within a game hour;
- the Carillon has no pull under hush 0.35, and the player can never play it;
- the Murmur may stay silent;
- the persona test iterates `CM.KIND_MODES`, so every new kind is checked against the 18+ rule automatically
  (`test_hollow_captive_mind.py:718`).

---------------------------------------------------------------------------------------------------------------------

## 2. The request, point by point

| # | the owner asked | verdict | evidence | to add |
|---|---|---|---|---|
| 1 | at least 30 new devices | covered overall; **partly** per hive | 33 new kinds (30 that hold people, 3 fixtures; 47 with v1). Per hive (integration 2.1): small 24, medium 29 (archive 31), large 33 | A player meets fewer than 30 new kinds in every small hive and in four of the five medium doctrines. If "a factory he visits" is meant: medium to 30 or more (one more tier-C name in medium), or found large by default; say which in the docs |
| 2 | each fits the theme; something the aliens would do with or use captives for | covered | Every kind has a use in the economy: blood products, labour, sensing, minds, herd-keeping, transit (selection §4-6) | - |
| 3 | intricate design | covered | Per kind: procedure, stops, session, exits, entries, mind, chores, panel, model, sound (integration 2.1-2.3) | - |
| 4 | vast, intricate controls like the Display Stand's | covered in depth; **partly** in Looks | 258 verbs, 214 widgets, 34 one-way dials, 48 sequences, 10 glyph locks, find, logs, phrases, presets, a `toll` gauge from shared maths. Looks: 65 fields, 1-2 a kind, against about 20 on the Stand's panel | Per-kind Looks sections like the Stand's Field section: light hue and intensity (under the light rule), glow pulse rate, haze density, membrane translucency, vein colour, spark density, sound levels "(what you hear)"; hall lighting from the consoles. All in `cfg` and checked by I-QUIET. Never Motion or Restraint analogues |
| 5 | fully animated devices AND people AND all else | covered, with gaps | CLIENT 6.x "Living" for all 33; poses with breath, modes and kicks; stand-ins; chores (7.x); conduits, capsules, belts, buds; the aliens' work animation (wave 0) | Tanks are static by default (O-5): make them live. Moves out of the world are invisible, so people pop between halls: draw pending moves on the player's deck as stand-ins walking their legs. The called walk's gait (I-11) is optional: make it required |
| 6 | stunning Giger body-horror human factory and farm | covered by design, not yet proved | The part library, 32 shader programs, the Vital Column, landmarks and sightlines, the picture review (CLIENT 10.5) | A3, A4 and A5 keep the register away from gestation. The proof is the tour's pictures, read |
| 7 | a full-scale underground factory | covered | LAYOUT: 98x91 / 116x103 / 121x103 blocks, three decks, 120-246 devices, all measured | - |
| 8 | well laid out, organically navigable | **partly** | The Vital Column, the heartbeat, the sightlines (LAYOUT 10.3). But the skeleton is a fixed cross plan, the same for every hive of a doctrine and size; only dressing and rotation vary (LAYOUT 10.5) | Seeded variants from a set that is proved: sector-hall permutations, two or three proved variants per hall, a meandering Long Throat segment, each in the proof matrix. Do this after the spine lands, not now (it would cost G1/G2 rework) |
| 9 | much more complex facilities | covered | About 80 rooms, 165-181 segments, 478-508 portals | - |
| 10 | proper navigation | covered for NPCs; **partly** for the player | The portal graph, legs and budgets, with tests (LAYOUT 19, 21.3). For the player, `map_marker` is two-dimensional, and over three stacked decks it is ambiguous | A per-deck map layer from the plan message (halls, stairs, portals), markers that carry their deck, and lit glyph plaques with the translation line at junctions |
| 11 | clean generation into the world map | covered | Siting v2 with exact water, road and town checks; the cover sweep; the F6 guard; the stamp queue; v1 pinned by sha1 | - |
| 12 | emergent, organic, dynamic, synergistic | covered | The needs-driven Cantor, rosters, history, will channels, social life, contagion, growth and decline, B-EQ (same rules watched or not) | F1 and F2, so that emergence never runs through harsher treatment |
| 13 | correct, without mistakes | **partly** | Integration resolves over 40 conflicts; §2.1 lists what is left | §2.1 |

### 2.1 Correctness residue (cross-design mistakes integration did not catch)

1. **The Lavage cannot finish a pass.**
   - The path is 20 m (LAYOUT 4.4, `path` z 25..44), or 9 m for the short colonnade; CLIENT 6.6 assumes 16 m.
   - The hive's floor speed is 0.5 m/s (CONTROLS 4.1.6), but the tile's `v` range is 0..0.3 (CLIENT 6.0b, integration
     2.2).
   - ECONOMY's pass is 0.5 gh, which is 25 clock s at GAME_HOUR 50, while the lane takes 40 s at 0.5 m/s. Under F-1's
     session clock every pass would end mid-lane.
   - Fix: `session_s` = the path length / the hive's speed + a margin (per `var`); the tile's `v` range 0..0.6; CLIENT
     reads the path length from the spec.
2. **A capsule's wait:** integration F-1 says 1 gh; ECONOMY 6.4 and test C4 say 2 gh (F3).
3. **The Lung's pacing:** CONTROLS against the selection and ECONOMY (F5).
4. **The Thorn's fever window:** a 6 gh watch against a fever day (D2).
5. **The selection's stale Lavage text** (B1).
6. **Fade claims against the fade rates** (D7).
7. **The trap rule** for the Stair and the Dynamo (F6).
8. **ECONOMY 12.2's "never new harm"** against 5.11's crown (F2).
9. **The Galvanic and Spark kicks** against their reworks (E3).
10. **Integration O-3 left open** although boundary 5's list is exhaustive (A1).

---------------------------------------------------------------------------------------------------------------------

## 3. Risks the plan must handle

### 3.1 Order of work

1. **The infrastructure wave, on hollow-factory after wave 0, before any new kind:**
   1. *The v1 boundary fixes:* the Echo's seat and probe (A1); the Maw's search and burn (A2, D5); the Memory Loom (D4);
      the gallery-stand guard (E2); the town-watch ages and the route guard for minors (C1); the childbirth line (A6).
      These change v1 behaviour and v1 tests. Landing them first means the fuzzes run over clean v1 kinds.
   2. *Framework rules:*
      - the session clock, with the bound after a session ends (F3) and the goal-session rule (F4);
      - the RX rule, extended to after-effects (D4);
      - attribution tags (F1);
      - the `tended` let-out (D1);
      - `temp_band`, and the `give_back` pattern for induced effects (D2);
      - `recovery_for`;
      - the lumen care reserve (D3).
   3. *The hive-level twin harness* (ECONOMY's settle on stand-ins), with the widened I-CARE (F1). It is the only test
      that sees indirect harm, so build it before the first kind that carries an economy.
   4. *The registry and the panel:* the KindSpec registry and the R-tests; panel v2, the guard v2 and the I-MS monitor;
      the docs scan (A7); the amended selection (B1).
2. **Generator v2 stays as it is.** No change in this audit alters LAYOUT's plan schema: A3, A4 and A5 are client and
   text; D1 uses a hold record and capsules; E2 lives in `sim/display`; C1 is in the routing API and `town_watch`. Keep
   integration K-1's `table.py` change. Layout variants (§2 #8) wait until the spine is proved.
3. **The client:** split `devices.js` first (C0a, against the gallery's `--compare`). Redesign the Heart, the capsule and
   the buds (A3-A5) before C1, because wave 1 draws the Heart and the Throatways.
4. **The waves follow the selection, with one condition.** Wave 1 includes the Heart, the Lung and the Throatways, so F1
   (the Heart's replacement), F3 (the capsule's wait) and F5 (pacing) must land before wave 1.

### 3.2 Existing saves

- v1 hives stay v1 (the `gen` dispatch). But the framework rules change v1 kinds in existing saves:
  - held women have no `ah["end_t"]`. Set it at load to now plus the remaining `session_s`, never to 0; 0 would rotate
    everyone at once on load;
  - `med["mark"] == "scar"` must read as faded (F-13 says so; test it on a fixture save);
  - the frame's gland now always gives its blood back;
  - the `dev["proc"]` / `dev["p"]` / `dev["locks"]` / `dev["sab"]` split (F-14) meets v1 records that keep private keys in
    `st`: migrate them on load, or read both places;
  - v1 kinds gain verbs (CONTROLS 4.4).
- **Block ids are positional.** `blocks._add` sets `bid = len(BLOCKS)` (`blocks.py:39-40`), and LAYOUT and integration
  name ids 485-518. If any branch appends a block before the factory merges, every id shifts, and chunk data in saves
  made between the two merges is corrupted. Today no branch adds blocks (all six branches have 107 `_add` calls).
  - Never hardcode an id; read `HOLLOW_DEVICE[kind]`.
  - Append all the factory's rows in one commit.
  - Add a test that pins the 485 existing ids.
- Each large v2 hive adds about 110 KB to `hollow.json`. The 13 new item keys need sprites; old saves are unaffected.
- E2's guard also covers v1 stands that hold Hollow women; no migration is needed.
- An old world never shows the factory: only new hives get it (a new world, a rolled hive, F6 "Hive here", a UFO
  founding). Say so in the docs and in the tour.

### 3.3 Existing tests and suite time

- **Tests that change by design:**
  - `test_hollow_safety.py` (`sec_verbs` for the 14 kinds);
  - `test_hollow_devices.py` (the grid, the panel);
  - `test_hollow_people.py` (the Echo's pose);
  - `test_hollow_captive_mind.py` (the Echo's persona);
  - `test_hollow_lines.py` (the Maw, Echo and childbirth lines);
  - `test_display_stand.py` (E2);
  - `test_hollow.py` (the Maw's mark, end to end);
  - `test_hud.py` (sigils);
  - the town-watch tests (C1).

  `test_hive_gen.py` stays pinned.
- **Suite time.** F-Z ("47 kinds x 13 profiles x {40x, 200x}, 2 game days") and CONTROLS' verb fuzz state no budget; run
  in the world they could take hours. Give each a budget: stand-ins stepped directly, a rotating seed per kind in CI, and
  the full matrix nightly.
- **Python style.** Every new tool and test keeps `PYTHONDONTWRITEBYTECODE=1 python3 -B`, writes its output outside the
  repository, and never commits the 148 tracked `.pyc` files.

### 3.4 Performance

- **The allocator.** "60 candidates x 47 kinds x 6 passes, about 0.6 ms" was measured on the model, without the DSL
  gates. Compile the DSL to closures once, cache gate results per candidate per decision, and measure on the real
  registry (A-tests) before wave 2.
- **Server load.** A large hive has about 240 devices and 300 captive slots. Measure B6 (near beat at most 8 ms) with
  three v2 hives close together, whose far tiers overlap, and with the player inside one of them.
- **The client.** 650 draw calls and 1.2 M triangles in the busiest hall are proved only by counting, in Node and
  SwiftShader. Measure frame time in a real GPU browser during the tour - the full Catacomb, the Coil Hall, the column
  from a landing - and keep a fallback LOD step.
- **Founding.** It runs in a worker. Check the process-pool pickling path in CI; the daemon-thread fallback hides
  pickling failures.

### 3.5 Branches and coordination

- `hollow-factory` (wave 0) and `factory-gen` (G1/G2) both touch `manager.py` (founding, activation) and `devices.py`
  (wave 0's guard and floor, and the plan's `Devices.make` transforms). Fix the merge order, rebase once, and run the full
  suite after each merge.
- The fixes in this audit that touch LAYOUT are routing (C1) and nothing in the plan schema, so G1/G2 keep working.
- Integration's open items O-1, O-2 and O-4 to O-9 can stay open; O-3 is closed by A1.

---------------------------------------------------------------------------------------------------------------------

## Appendix: checked and clean (do not redo)

- **Word scans:** the tests' three lists over the eight design files show no hit outside statements of the rules and
  code identifiers.
- **The Lavage is dry** in ECONOMY (R2/R4), CONTROLS (4.1.6, with a string check) and CLIENT (6.6, with a `fluid` and
  `uI` test). Only the selection is stale (B1).
- **Cosmetics:** 65 fields, all on devices, none on a body or its clothing; the volumes read "(what you hear)"; I-QUIET.
- **Touches** of the 33 kinds (ECONOMY R4): forearms, hands, the outer upper arms, shins, back, head, temples and scalp,
  and the neck (the Vigil only, E4). Never the chest, pelvis or buttocks. CLIENT 0.2's list of attachment sites matches.
- **Poses:** all 31 new cases are inside CLIENT 5.5's envelope. The curls (shelf, capsule) are the only flexed-hip poses
  besides seats. The lying kinds keep their legs together.
- **Direct verb safety:** declared classes; one-way dials judged twice; breaks only on an empty device; the overload fuse
  drops back if anyone is put in; I-OUT, I-RX, I-PREFIX, I-TRAP (with F6), I-ALARM; creative mode silent.
- **Adults at every put and pick:** `target_ok` in `alloc.fit`, test A3 with a 17.9-year-old. What is missing is the
  proximity rule (C1).
- **Stops below the floor:** the ladder of ECONOMY 8.1 with integration F-3; `conscious_floor` 0, validated (F-4); the
  per-kind temperature band (F-9). The gaps are D1-D3 and D6.
- **The persona rule:** Hollow personas never receive `rating.persona_rule`, and the test iterates every kind's modes.
