# Errata: the text overrides of the committed designs (binding)

The four designs (`layout.md` LAYOUT, `economy_minds.md` ECONOMY, `controls.md` + `controls.json` CONTROLS,
`client_arch.md` CLIENT) and `integration.md` are kept here exactly as they were reconciled. `audit.md` and the
coordinator's decisions at the end of `decisions.md` changed some of what they say. Those changes are **not** written into
the designs; they are listed here, section by section, and they win over the text they name. The binding selection
(`selection.md` / `selection.json`) is different: implementers copy strings from it, so it was amended in place (section
1 lists every amendment).

How to use this file: before you build from a design section, look for that section below. Precedence, highest first:
`decisions.md` > `audit.md` > `integration.md` > the four designs > the selection > the brief and the maps. `plan.md`
says which package does each change and which test proves it (its section 9). Line numbers name the committed copies in
this folder. A word the words suite forbids is not repeated here: the line reference finds it.

---------------------------------------------------------------------------------------------------------------------

## 0. The coordinator's decisions (`decisions.md`, last section) and the text they override

| # | decision | overrides | owner |
|---|---|---|---|
| D-1 | **Every v2 hive builds every one of the 33 new kinds at least once, in every size and doctrine.** Size and doctrine change the counts, never which kinds exist; if the small extent cannot hold them with every walkability proof passing, the small extent grows. | integration 2.1's result (`integration.md:658`: small 24, medium 29, archive 31, large 33); LAYOUT 8.3 (`layout.md:647-649`: tier B only in medium and large hives or when named, tier C only when named or large, "a small hive builds tier A + its first two names"; `:661` the result line); ECONOMY R8 where it repeats those rules; audit section 2 #1 and plan PD-1 (the medium-hive default is superseded); the selection's section 0 and section 8 (amended, section 1 below) | WP-02 / WP-14 (`hive2/table.py`, the blueprint test) |
| D-2 | **The Echo Cistern seats her** upright on a bone bench, hands in her lap or on her knees, head level; a resonator plate rests at the jaw line (never the throat, nothing in or at the mouth); her mouth moves only when she speaks. No kneeling, no open-mouth pose. | integration O-3 (`integration.md:1143`, closed; and its section 0 item 9, `:59`); CONTROLS 4.4.10 (`controls.md:2481`, the hold's pose word); CLIENT 6.34 (`client_arch.md:2209`, the echo's model and pose); the v1 code the audit names in A1 (the describe, the pose case, the persona, the line pair) | WP-08 (server), WP-09 (client) |
| D-3 | **A gallery Display Stand with a Hollow captive:** the player's stand panel cannot set any pose value outside the gallery's neutral envelope (upright, arms low, legs together, no strain) - clamped server-side, the panel showing the clamp; the owner's own Display Stand feature is unchanged for everyone else. | LAYOUT 4.3 (`layout.md:277-279`, the study gallery's display stands, built by v1's rule) and LAYOUT 21's static check (`:1321`, "display stands as v1"); audit E2 gives the numbers: Field keys and Release only, for a taken occupant or any stand inside a hive's extent; the hive's Motion and Restraint keys clamped to arm <= 0.2, leg <= 0.08, hip <= 8, tilt 0 | WP-08 |
| D-4 | **Adults only, everywhere a hive touches:** no one under 18 is ever routed into a hive - rescuers, kin searchers, watch parties, curious townsfolk, followers - and captives only through `target_ok`. Minors' rules in routing and activation too. | LAYOUT 19.4's rescuer row (`layout.md:1234`: the route gains the age gate) and every walker row that can lead inside an extent; audit C1 (a)-(d) | WP-08 (the town watch), WP-02 (`route`, activation), WP-14 (intents, followers) |
| D-5 | **The Maw: a removable band, never a burned mark; every existing mark fades within 3 game days of release.** | integration F-13 (`integration.md:436-441`: "in every hive (v1 included) no mark scars: `med["mark"]` becomes a glowing glyph that fades") and its closed-list row (`:1164`); CONTROLS 4.4.9 (`controls.md:2461`, "band (v2) or mark (v1)"); plan WP-08's "a painless glowing glyph" for v1 hives (WP-08 asks the coordinator: the decision names a band, and `decisions.md` outranks the plan); audit D5 | WP-08 |
| D-6 | **The Memory Loom: no needles and no nosebleed** - contact filaments resting on the hair, as the new mind kinds. | CONTROLS 4.4.6 (`controls.md:2384-2398`: the dial named for needles becomes the filaments' dial, "Still the needles" becomes "Still the filaments", "no nosebleed and a lighter headache" - there is never a nosebleed); integration 2.2's memory row (`integration.md:707`, the dial `needles-`); CLIENT 6.34 (the memory model); the v1 `dev_memory.py` (`BLEED_ML`); audit D4 (the fade on every way out inside `give_back`, `memgap` bounded, I-RX extended) | WP-08, WP-09, WP-21, WP-24 |
| D-7 | **Defaults accepted:** the combat link (wounded aliens mend more slowly when ichor is short; the ichor target never rises with wounds); the care reserve of 6 game hours until tuning (PD-5); frame time measured on SwiftShader as an upper bound (PD-6). | ECONOMY 5.2's ichor need, the selection's Bellows text and the Kill-a-Reaper cascade (amended, section 1); audit F1(6) | WP-22, D4.4 `bellows`; WP-05; Z3 |

---------------------------------------------------------------------------------------------------------------------

## 1. The selection (`selection.md` / `selection.json`): amended in place

Both files changed together (the JSON is the object; the Markdown is rendered from it; the selection checker passes on
it). What changed, and why:

| kind or section | amendment | finding |
|---|---|---|
| `lavage` | entirely dry: a faint, warm, dry antiseptic vapour (34-38 C) and warm air (at most 45 C), absorbed and gone; no water at any point; her clothes stay dry and are drawn exactly as they are; the inputs no longer draw water; the panel reads hygiene and warmth only; the cosmetic is the vapour's hue; the Drones' drain grates are gone (Wrights keep the arches, the floor and the antiseptic); the jam is offered only on an empty floor (CONTROLS 3.5's trap rule) | B1, B4 |
| `lavage` | the gloss: "the cleansing walk"; the inspect strip is "the row of eight arches" | A8, A2 |
| `thorn` | the leaves fan cool air above 38.0 C - air, never water; no water input; the induced fever runs only inside the Thorn's session and ends on every way out (she cools to the hall's band within a game hour); no sweat and no damp tint is ever drawn on her | B2, D2 |
| `galvanic` | the brine-gel is sealed in warm membrane cushions under her sleeved forearms; her palms on the resin plates; "warm the cushions"; her sleeves stay dry; every other kind that names the gel says the same (the Palate's salt feeds the cushions' sealed brine-gel, the Twin Yoke's water the cushions) | B3 |
| `inmost` | she reclines on a rigid ribbed bone couch at the root of the inner chamber; the chamber reads as a heart's (valves, chordae drawn like cables, trabecular ribs) and nothing closes round her; the release is "Lift her out of the heart"; a new woman is seated only when one passes the full gate, the comfort lamps warming the wards meanwhile | A3, A8, F1(3) |
| `throatway` | the capsule is an opaque, padded, ribbed car with a sliding side hatch; she sits upright, knees up, and steps out dizzy; the release is "Open the hatch"; a captive's capsule launches only once the far Keeper is reserved, and a docked capsule no Keeper meets equalises and opens after 60 clock s (her order kept) - section 7's movers item 1 and item 9 agree | A4, A8, F3 |
| `vigil` | the ribbed rest is behind her head (not at the neck) | E4 |
| `lung` | the lung never sets their breath: `ease` slows only the factory's clock; the "let it follow" care verb is gone | F5 |
| `bellows`, section 6 | the combat link: a wounded alien mends more slowly while ichor is short and the ichor target never rises with wounds (the Cantor's ichor need is a fixed reserve); the Kill-a-Reaper cascade no longer staffs the Bellows from donors | F1(6), D-7 |
| `ignition` | its air is kept dry and warm (no longer kept away from the Lavage) | B1 |
| `carousel`, section 5 (`maw`), risk 1 | the band replaces the Maw's burned mark in every hive; an old mark fades within 3 game days; the Maw's search: she empties her pockets into its tray, no feelers on her | D-5, A2 |
| section 5 (`echo`, `memory`) | the Echo seats her on a bone bench, a resonator plate at the jaw line; the Memory Loom reads through contact filaments on the hair | D-2, D-6 |
| section 5 (resources) | "money" and "stolen goods" come from the Maw's search (no form of the verb A2 bans); the water line (and the Twin Yoke's outputs, section 4) no longer lists the Lavage or a Thorn draw; salt and water feed the Galvanic cushions' sealed gel | A2, B1, B2, B3 |
| section 8 (doctrines) | every hive builds all 33 new kinds; the tiers set counts only (tier B "grown with the hive", tier C "one of each in every hive; the doctrines that name one build more"); no kind is trimmed for footprint | D-1 |
| section 0 (one page) | the Doctrines bullet: every hive builds all 33 new kinds | D-1 |
| section 2 (the boundary screen) | the Lavage dry, the Thorn fans air, the Galvanic's gel sealed; adults only everywhere a hive touches; the band in every hive; the Memory Loom's filaments; never kneeling (the Echo seated); the gallery stands' clamp | B1-B3, D-2 to D-6 |
| section 3 (the table) | the Lavage and the Thorn eat no water; the Throatway's pose is seated | B1, B2, A4 |
| section 2, section 9 (#63), risk 1 | the digest's first name for #63 failed the prefix scan; the ideas now call it the Clearing Kidneys, and the selection says so | A7 |

The scratch tools that render and check the selection (`design/tools/render_selection.py`, `check_selection.py`) were
changed with it: the renderer's sections 0-3, and the checker's tier labels and wave parser (the parser missed two of the
four suggested waves before; both now pass on the original and the amended JSON).

---------------------------------------------------------------------------------------------------------------------

## 2. `integration.md`

| where | overridden | now | finding | owner |
|---|---|---|---|---|
| 0, item 9 (`:59`); 4.1 O-3 (`:1143`) | the Echo's pose left to the owner | closed: seated (D-2) | A1, D-2 | WP-08, WP-09 |
| 1.3 P-1 (`:294-297`); 3.5 `hollow_grow` (`:1010`) | buds drawn as a closed birth-membrane that swells and splits | a chitin burl or a crystalline husk that thickens with `gr` and cracks open; the word is removed from code comments and docs as they are written | A5 | WP-16 (names), WP-25 (drawing), WP-26 (`hollow_grow`) |
| 1.4 F-13 (`:436-441`); 4.2 (`:1164`) | the v1 glyph that fades | the removable band in every hive; an old mark fades within 3 game days (D-5) | D5, D-5 | WP-08 |
| 1.6 G-11 (`:521-525`) | the Ganglion's `tap` passes a `strike` rumour | allowed, but a strike's answer is never punitive (ECONOMY 5.11 below) | F2 | WP-24 |
| 2.1 result (`:658`) | small 24, medium 29 (archive 31), large 33 | all 33 in every hive (D-1) | D-1 | WP-02, WP-14 |
| 2.2 `lavage` (`:675`) | the tile's `v` 0..0.3 | `v` 0..0.6; the session from the path: `session_s` = the path length / the hive's speed + a margin, per `var`; the browser reads the path length from the spec | audit 2.1 #1 | WP-20, D3.5 |
| 2.2 `memory` (`:707`) | the dial named for needles | the filaments' dial (D-6) | D4, D-6 | WP-21 |
| 2.3 `thorn` (`:740`) | a 0.02 water draw; the stop "at 38.0 C" by misting | no water draw; at 38.0 C the leaves fan cool air; no sweat or damp tint drawn | B2 | D4.3 |
| 2.3 `thorn` (`:740`) | core temp +1.4 C "over the fever day" | the fever exists only during the Thorn's session (the watch lasts the whole fever, or the fever lasts 6 gh: D4.3 chooses with ECONOMY's rule); `give_back` ends it on every way out; test F-B | D2 | D4.3, WP-20 (`temp_band`), WP-21 (`give_back`) |
| 3.5 kicks (`:1015`) | `fasc`, a Galvanic fasciculation | dropped; `jolt` is a flinch at the sound and the light only, with no sag | E3 | WP-19, D1.3, D5.5 |
| F-1 | a transit waits at most 1 gh | kept; ECONOMY 6.4 and test C4 now agree (1 gh) | F3 | WP-22, WP-23 |

---------------------------------------------------------------------------------------------------------------------

## 3. LAYOUT (`layout.md`)

| where | overridden | now | finding | owner |
|---|---|---|---|---|
| 4.3 (`:277-279`); 21 static check (`:1321`) | the gallery's display stands, "as v1" | the stand clamp (D-3) | E2, D-3 | WP-08 |
| 4.4 (`:281-300`), 8.2 `lavage` (`:597`) | the lane is 20 m (9 m short), but the pass is 0.5 gh | the Lavage's `session_s` from its path (integration 2.2 row above) | audit 2.1 #1 | WP-20, D3.5 |
| 8.3 (`:642-664`) | TIER_B "medium, large; small if named", TIER_C "named (medium), all (large)", "a small hive builds tier A + its first two names"; the result line | every kind in every hive; tiers and names set counts only (D-1) | D-1 | WP-02, WP-14 |
| 19.4 (`:1223-1235`) | rescuers routed in with no age gate | every intent that can lead inside an extent needs `age >= ADULT`; `plan_route` refuses any leg inside `inside(hive, pos, pad)` for a walker under ADULT; activation never places a minor inside; followers under 18 wait at the gate or the hood | C1, D-4 | WP-02, WP-08, WP-14 |
| 8.3 / 8.2 `somnarium` | 1/2/3 | `BASE["somnarium"] = (2, 3, 5)`, `GROW["somnarium"] = 0` (integration K-1, Appendix A) | K-1 | WP-02 |

---------------------------------------------------------------------------------------------------------------------

## 4. ECONOMY (`economy_minds.md`)

| where | overridden | now | finding | owner |
|---|---|---|---|---|
| R1 `inmost` (`:746`) | reclined in a membrane sling | reclined on a ribbed bone couch (the pose `inmost`, seat `couch`) | A3 | WP-03 (row), D1.1 |
| 2.2 `water` (`:177`); R2 `thorn` (`:852`) | the Thorn's 0.02 water for its leaves, and its place in the shed order | no water draw: the leaves fan air | B2 | WP-05, D4.3 |
| R3 `thorn` (`:910`); R4 `thorn` (`:957`); 8.1 heat row (`:1658`) | a 6 gh watch against a fever over "the fever day"; the 38.0 C stop by misting | the fever only inside the session, ended by `give_back` (integration 2.3 rows above); at 38.0 C the leaves fan air | D2, B2 | D4.3 |
| R4 `vigil` (`:974`) | a touch at the neck | the rest behind her head; the touch is `head pressure` | E4 | D2.6 |
| R4 `bloom` (`:959`) | the tonic's ache under the left ribs, outside the device for 48 gh | a stop-and-bar event that never escalates; the tonic's ache ends on release (`give_back`) | D9 | D4.5 |
| 2.5 / 2.5.2 (`:329-407`) | in a brown-out the released women staff the wheel and the String first; in FAILED nothing keeps a ward warm | attribution tags while a player's effect lasts (normal gates, the aliens' own fallbacks first); a lumen care reserve for every deck's care load for N = 6 game hours (PD-5), lumen loot only above it, FAILED warmth from it; a dark deck's women moved within 1 gh | F1(1), F1(4), D3 | WP-05, WP-06, WP-15, WP-22 |
| 5.2 `flow` (`:1098`); 5.7 Inmost Heart (`:1230`) | a heart lifted out without a handover is replaced "at once" under the care-critical gate | a replacement passes the full gate (rested, fed, warm, nerve 0.5, held two days); the comfort lamps meanwhile | F1(3) | WP-22, D1.1 |
| 5.2 `ichor` need | the ichor target follows the wounded units' hours | the combat link (D-7): the target never rises with wounds; wounded units mend more slowly when ichor is short | F1(6) | WP-22, D4.4 |
| 5.4 (`:1134`); 10.3 #17 (`:1898`) | care-critical overrides relax the gate to the kind's own stops | only for the hive's own droughts, never under a rested-lite bar (energy >= 0.5, strain <= 0.4, no draw today), never in her sleeping shift, never while a player's tag lasts | F1(4) | WP-06 |
| 5.5 (`:1147`) | "no free destination: she stays" | the framework bound: at `end_t + 0.5 gh` with no move the restraints open and she is set down at the stand, her order kept (niches and recovery kinds exempt); I-MS gains `held_after` | F3 | WP-21, WP-11 |
| 5.11 `strike` (`:1291`) | a strike sends her "to crowned labour" | deleted: an answer to resistance may lower her fit for that kind, part a pair, bar a kind for a few days or send her to rest - never a harsher kind, a longer session or a crown; a registry test checks every answer's target is no harsher than its source | F2 | WP-06, WP-22, WP-24 |
| 6.4 (`:1402-1403`); 11 test C4 (`:1926`) | a capsule waiting more than 2 gh re-opens the decision, she stays docked | 1 gh (integration F-1); a docked capsule with a captive equalises and opens after 60 clock s if no Keeper is at the station; a captive's capsule launches only once the far Keeper is reserved | F3, audit 2.1 #2 | WP-22, WP-23, D1.6 |
| 7 (the captive mind v2; in code the after-effect record, `captive_mind._scar_note`) | every kind she has been held in counts toward the record, so a v2 captive saturates it | only distressing procedures count (a KindSpec `distressing` flag: not the Lavage, the Drover, the Orchard, the Somnarium or the Consoler); the fade is stated in the design (half-life 5 game days) | D8 | WP-03 (`distressing`), WP-24 |
| 8.2 (recovery kinds) | a let-out far from a recovery device is set down and waits | a light `tended` record on her until she is in a recovery device (the lethal-step guard, the fed clamp and the hall band stay on her); the floor order outranks every other Keeper task, crosses decks at once and after 10 clock s uses a capsule | D1 (a), (b) | WP-28, WP-23, D1.6 |
| 8.3 `calls` (`:1705`) | "gone within ~3 days" at -0.15 a day | `calls` and `hush` capped at 0.45, or faded at -0.35 a day | D7 | WP-28 |
| 8.5 / 11 F-Z | the floor fuzz only in the world | also out of the world (far and remote tiers, one-day steps, then `catch_up`), a hive unloaded for days, allocator chains, a daily draw budget or a proof | D6 | WP-28, WP-17, WP-22, Z2 |
| 12.2 (`:1968`) | "the hive's answers are moves, never new harm" contradicted by 5.11 | 5.11 is changed (above); 12.2 stands | F2 | - |

---------------------------------------------------------------------------------------------------------------------

## 5. CONTROLS (`controls.md` / `controls.json`)

| where | overridden | now | finding | owner |
|---|---|---|---|---|
| 3.4 (`:674-737`) | I-MS judges only the state a verb leaves; the Cantor's reactions are outside it | I-MS measures to the projected exit (F4) and gains `held_after` (F3); I-CARE is widened (below) | F1, F3, F4 | WP-11, WP-21 |
| 3.5 (`:751`); 4.3.2 `stepmill` (`:1864`); 4.4.8 `dynamo` (`:2423-2457`) | the Stair's and the Dynamo's `jam` with people on the drum | the trap rule for both: offered only on an empty carrier, or proved safe (`stopstall`/`brake` work on a jammed drum) with those cases in I-TRAP | F6 | D1.4, WP-21 |
| 3.8 (`:807`) | the care reserve covers gel, water, salt and haem | lumen too: lumen loot only above the lumen care reserve | D3 | WP-11, WP-21 |
| 3.11 I-CARE (`:873`, `:2915`) | line and quiet sabotage, occupants, one game hour | every verb of every class, every captive of the hive held or not, over the effect's full window, against the twin hive; FAILED decks included | F1(5), D3 | WP-05, WP-21 |
| goal sessions (3.4, the kinds' tables) | care that slows a goal session runs it to its cap | `end_t` drops to the projected finish at the hive's rate; an eased session counts as complete for scheduling | F4 | WP-21, WP-11, D3.1, D3.5, D3.6, D5.2 |
| 4.1.6 `lavage` (`:1114`; `controls.json:1691`) | the heading's gloss | "the cleansing walk"; the rest of 4.1.6 is already dry | A8 | D3.5 |
| 4.1.12 `lung` (`:1348`, `:1352`, `:1371`; the exposure key at `:688`) | `ease` "slower and deeper"; the `follow` care verb; the `paced` exposure and its load | the lung never sets her breath: `ease` slows only the factory's clock; `follow` and `paced` are dropped (the load and the dial are re-derived without them) | F5 | D1.2, WP-04 |
| 4.2.3 `thorn` (`:1495`) | `free`: "over 38.5 C the panel warns 'carry her'" | `give_back` ends the fever on every way out (D2); the warning stays as information | D2 | D4.3 |
| 4.2.8 `inmost` (`:1704`) | `cut` labelled with a hanging image | "Lift her out of the heart" | A8 | D1.1 |
| 4.3.9 `throatway` (`:2092`) | `free` labelled for a splitting seam | "Open the hatch" (the side hatch of an opaque car) | A4 | D1.6 |
| 4.4.2 `frame` (`:2253`) | `choke` labelled "Choke the gland" | "Starve the gland" | A8 | WP-21 |
| 4.4.4 `cradle` (`:2317`) | `free` labelled with the same hanging image as 4.2.8 | not in the audit's list; the same reasoning applies (A8): WP-21, which owns the 14 tables, labels it "Lift her out" unless the coordinator decides otherwise | A8 (by analogy) | WP-21 |
| 4.4.6 `memory` (`:2384-2398`) | needles, a slower reading, "no nosebleed and a lighter headache" | filaments resting on the hair (D-6); the fade (`still`) runs inside `give_back` on every way out, so `free` never harms her | D4, D-6 | WP-08, WP-21 |
| 4.4.9 `maw` (`:2461-2469`) | the header's phases name feelers and the verb A2 bans, the tray repeats that verb, the care verb names the brand | phases "search / scan / band"; the tray "What it took from her pockets"; the care verb "Stay the banding"; a band in every hive (D-5) | A2, D-5 | WP-08, WP-21 |
| 4.4.10 `echo` (`:2481`) | the hold's pose word | seated on a bone bench (D-2) | A1, D-2 | WP-08, WP-21 |
| 9 (`:3056`) | "Care is never punished" | stands; ECONOMY 5.11 now agrees | F2 | - |

---------------------------------------------------------------------------------------------------------------------

## 6. CLIENT (`client_arch.md`)

| where | overridden | now | finding | owner |
|---|---|---|---|---|
| 4.5 kicks (`:868-869`); 5.3 `galvanic` (`:1100`), 6.23 (`:1960`) | the `fasc` kick | dropped | E3 | WP-19, D1.3 |
| 5.3 `ignition` (`:1017`); 8.2 `hollow_arc` (`:2352`) | `jolt`: a start, then a sag | a flinch at the sound and the light only, no sag | E3 | WP-19, D5.5 |
| 5.2 `SEATS` (`:945`); 5.3 `inmost` (`:1083`); 6.20 (`:1864-1893`) | a membrane sling seat; an inner flesh sac round her; seen through a membrane window | seat `couch`: a rigid ribbed bone couch at the chamber's root; the chamber reads as cardiac (valves, chordae drawn as cables, trabecular ribs); no sac closes round her; the heart's exterior kept | A3 | D1.1 |
| 5.3 `throatway` (`:1163`); 6.31 (`:2123-2150`) | a curled woman in a translucent pod that splits; `u` "uncurling" | an opaque ribbed car with a sliding side hatch; she sits upright on a padded seat, knees up, and steps out (`person.js`'s `dizzy`) | A4 | D1.6 |
| 5.3 `vigil` (`:1166`) | a ribbed rest at her neck | behind her head | E4 | D2.6 |
| 5.3 / 6.34 `echo` (`:2209`) | kneeling, the head raised, the mouth open, a probe at the throat | seated on a bone bench, hands in the lap, head level, a resonator plate at the jaw line; the mouth moves only as speech; a G9 `echo` case | A1, D-2 | WP-09 |
| 6.0 growth (`:1250-1253`); 8.2 `hollow_grow` (`:2366`) | a breathing birth-membrane over the growing device that splits away | a chitin burl or crystalline husk that thickens and cracks open | A5 | WP-25, WP-26 |
| 6.6 `lavage` (`:1499`) | the drain grates' frames in the static model | removed: a dry device has no drains | B4 | D3.5 |
| 6.15 `thorn` | (already dry) | the garment rule extended: no sweat and no damp tint is ever drawn on a feverish woman | B2 | D4.3, WP-19 |
| 6.23 `galvanic` (`:1937-1964`) | forearms in open gel troughs at a static gel level | the gel sealed in membrane cushions; her sleeved forearms rest on them, palms on the plates | B3 | D1.3 |
| 6.34 `maw`, `memory` | feelers on her; needles at the head | no feelers on her body (a tray she empties her pockets into, or a Keeper's hands); filaments resting on the hair, no nosebleed drawn | A2, D4, D-6 | WP-09 |
| 10.5 the picture review (`:2652-2678`) | the content gate | gains "no person enclosed in a fleshy sac or pod" | A3 | WP-27 |

---------------------------------------------------------------------------------------------------------------------

## 7. `plan.md`: text the decisions supersede

| where | plan text | now |
|---|---|---|
| section 10 PD-1 | the default: medium hives gain one more tier-C name if LAYOUT's matrix proves it | D-1: every hive builds all 33 kinds; WP-02 / WP-14 change `hive2/table.py` and grow the small extent if they must |
| WP-08 (the Maw) | "in every hive no burn - a painless glowing glyph ... that clears 3 game days after release" | D-5 names a removable band and no mark; WP-08 confirms with the coordinator which applies to v1 hives (`decisions.md` outranks the plan) |

---------------------------------------------------------------------------------------------------------------------

## 8. Checked and unchanged (do not redo)

* The Lavage is already dry in ECONOMY (R2, R4), CONTROLS (4.1.6, with its string check) and CLIENT (6.6): only the
  gloss (CONTROLS) and the drain grates (CLIENT) change.
* The Thorn's `fan` (CONTROLS) and its leaves (CLIENT 6.15) already fan air.
* The words suite (`tests/test_hollow_words.py`) scans this folder; the lines of the designs that still carry a word this
  file overrides are listed, one by one, in `tests/data/words_allow.txt` under `[superseded]`, each naming this file.
