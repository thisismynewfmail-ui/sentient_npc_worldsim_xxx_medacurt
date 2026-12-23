# The factory: decisions (binding for every designer and implementer)

Source of the request (the owner, verbatim in spirit): expand the aliens' underground laboratory SUBSTANTIALLY into a
full-scale underground factory - a human factory / human farm in the H. R. Giger biomechanical body-horror vein - with
AT LEAST 30 NEW device kinds, each fitting the theme and something the aliens would plausibly do/use their captives for;
intricate design; vast, intricate player-accessible controls like the NPC Display Stand's; fully animated devices AND the
people in them AND all else; it must be stunning; the factory well laid out and organically navigable, much more complex
facilities, proper navigation, clean generation into the world map; every behaviour emergent, organic, dynamic and
synergistic ("sentient means sentient"); implemented correctly, without mistakes.

Read with this: `architecture_brief.md` and the six `map_*.md` files in the folder above (exact contracts, file:line).

## Content boundaries (non-negotiable; the code and tests enforce them)

**Dec 24: `design/dark.md` section 2 (content rules v2, the owner's newest direction) replaces items 4 and 7 below and every later sentence that says "no gore", "no lasting harm", "no human skulls or faces". Items 1, 2, 3, 5 and 6 stand. The 33 working
machines of the farm keep their vital floor: they keep their stock alive on purpose.**

1. Nothing sexual and nothing reproductive - in mechanics, names, labels, descriptions, lines, logs, client text, docs:
   no device touching or concerning genitals, breasts or reproduction; no lactation, pregnancy, fertility, ova, eggs or
   larvae in or on a person, no implantation, no breeding (the word scan in tests/test_hollow.py:43-45 and
   tests/test_hollow_lines.py:87-91 must keep passing; never reach for reproductive vocabulary for the "farm").
2. No nudity, no undressing: the aliens never take clothing; captives stay dressed in every device.
3. Adults only: every put goes through target_ok (age >= ADULT); never a child near a device.
4. No device kills, maims or disfigures. Effects are physiological, bounded and recoverable; a FRAMEWORK vital floor (new)
   eases or ends any procedure before harm becomes lasting; no amputation, organ removal, mutilation, permanent marks,
   gore. Intimate body parts are never touched (devices.py _INTIMATE) - and direct body-part writes must go through the
   same filter.
5. Poses neutral: standing, seated, reclined, lying, upright-suspended, curled, walking, working at a station. Never
   spread, bent over, kneeling-presented or otherwise sexualized.
6. The player's controls never start or intensify harm to a captive. A framework guard (new) accepts only verbs the
   device offered AND that are declared in a safe class: info (inspect, scan, read logs), care (ease toward a floor -
   never above the current rate -, rinse/return fluids, warm, hydrate, purge sedation), sabotage (jam, vent, cut power,
   overload to break - only with nobody held, or after a safe release), release (multi-step sequences, overrides, locks),
   loot (take outputs, empty trays/vaults), cosmetic (lights, colours, sound level, view). Every parameter a player can set
   moves only toward less harm (a monotone safety invariant, tested by fuzzing every kind).
7. The horror register is the machines, the scale, the factory's logic and the aliens' cold purpose, and the captives'
   fear and resilience - not gore and not titillation.

## Decisions on the brief's open questions (7.4)

1. **Extend or replace.** A new generator v2 for NEW hives (new worlds, rolled hives, F6 "Hive here", UFO-founded hives).
   Today's generator is frozen as v1 and dispatched on `hive.get("gen", 1)`; existing saves keep their v1 hives untouched.
   No automatic migration.
2. **Size.** Grow well beyond the 60x60 core underground: the surface compound (wall, courtyard, gate, pad, pens, quarters,
   the Maw's hood) stays essentially as today at the centre; the factory below spreads under the surrounding land - target
   roughly 100-130 blocks across for medium/large (smaller for small) - on THREE decks: floor blocks at local -15, -26, -37
   (feet -14, -25, -36), deepest cell >= local -39 (world >= 12 at the lowest sited floor 51). No fourth deck. Siting gets
   exact water/road/town checks over the whole underground extent and a land-cover check over it (enough rock between the
   halls and the surface everywhere; no hall breaching a valley, sea, river or cave). F6 "Hive here" gets the same height
   and extent guard.
3. **Which kinds each hive builds.** A per-doctrine x size table (the plan says which). Every new kind is built in some
   hives; every LARGE hive builds the full factory spine (all decks, every production line), at least ~80% of all kinds;
   the doctrine shifts emphasis. The blueprint test checks the table, not "every kind everywhere".
4. **Safe verbs.** As boundary 6 above: verbs declared per kind with a safety class; the framework guard rejects verbs not
   offered and anything not in a safe class; "ease" lowers a rate toward the kind's floor and never raises it; fuzz tests.
5. **Out-of-world occupants on screen.** Both: (a) deck-aware activation (prefer people on the player's deck and in the
   halls the player can see, keep the 88 cap) and (b) tile-borne occupancy looks - a device's tile carries, per slot, a
   compact appearance (skin, hair, outfit colours, height) so the browser draws a cheap animated stand-in figure in the
   device's pose when the occupant is not live. Plus the `client_tile` hdev fix and a join push of device states.
6. **Panel v2.** Built once per spec signature and updated in place. Widgets: sections/tabs, gauges and meters, vitals
   (pulse, blood pressure, SpO2, temperature, pain, stress, consciousness), sparklines/waveforms, flow schematics,
   telemetry logs (alien glyphs with a translation line), multi-step sequences (each step's state), glyph locks (a
   deterministic pattern to match), valves/dials (safe direction only), toggles, hold-to-confirm buttons, presets for
   cosmetic settings (like the Display Stand's). Server: clean_cfg per field, the guard, per-kind gauges from shared pure
   maths.
7. **The economy.** A real, synergistic factory economy: products feed other devices (e.g. serum and plasma into nutrient
   synthesis that feeds the captives; minerals and gems into construction and repair; neural work into the Cantor's
   planning and reach; distillates the aliens themselves need to stay well; heat and bioelectric power into the halls'
   machines; mimicry into the Masks' faces and voices). Every resource has producers and consumers; needs drive the
   Cantor's and castes' priorities; hives repair, grow (new devices over time) and can decline. Lumen is no longer a free
   battery: graded power shortfalls instead of one cliff.
8. **New items.** Yes - new item keys (with sprites) for the new products; the player can take them from devices and vaults.
9. **New hold modes and poses.** Yes - each new kind gets its own neutral pose(s), animated (breathing, tremor, head turns,
   the motion the device imposes), documented and tested.
10. **Vital floor.** A framework rule: below a soft floor any procedure eases to idle and the device asks for a rotation;
    below a hard floor she is released to recovery (a recovery device if free, else set down safely). Never a death in a
    device - fuzz-tested over every kind.
11. **Keeper throughput.** Both: crews scale with the factory (per-deck Keepers, Drones, Wrights) AND the factory moves
    people itself (transit pods/conveyor cradles between decks and halls are devices too).
12. **Pre-existing bugs (brief 7.3) are fixed first**, in the infrastructure wave, with tests.

## Architecture rules

- A per-kind contract (brief 2.9): every kind declares, in one place, its block, slots, procedure, outputs, chores,
  rotation thresholds, will channels, modes/events/lines keys, panel verbs (with safety classes), pose names, deck/room
  placement and doctrine weights - and the ~15 sites that name kinds today read the registry instead. A registry-sync
  test proves server, client, docs and tests agree.
- Runtime routing on decks: a portal graph from the plan, legs per room/stair run with per-leg budgets, used by aliens,
  captives (escapes), crowned workers, rescuers and Keepers. A runtime routing test per deck.
- Dense blueprint storage; plan blocks dropped after compiling; stamping off the critical path.
- Client: a shared biomechanical part library (procedural ribbed tubes, vertebral arches, membranes, pistons, fluid
  vessels with shaders, glands, conduits) so 30+ models share geometry and materials; instancing for repeated kinds;
  deck culling and per-kind LOD; a build budget per frame; aliens' 'work' animation implemented.
- Python is always run as `PYTHONDONTWRITEBYTECODE=1 python3 -B` (never `-I`); tools always get an output path outside
  the repo; 148 .pyc files are tracked and must never be committed.

## Amendments after the selection (binding)

- **The selection** (`selection.md` / `selection.json`, 33 kinds) is binding: keys, decks, halls, concepts and their
  boundary reworks. Designers may refine numbers and mechanics, not drop or swap kinds without saying why.
- **Lavage Colonnade: entirely dry.** No mist that wets, nothing damp at any point: a warm, dry antiseptic vapour and warm
  air (lumen-warmed), absorbed and gone; her clothes are never wet, damp, clinging or drawn with any sheen. Walking
  through clothed, no touch, the stops as selected.
- **Fixtures** (tally, censer, carillon: 0 slots) are device kinds like any other (block, record, tile, panel, chores),
  with `slots = 0`; their effect reaches people through the factory (bands, haze, calls), never by holding anyone.
- **The safety layer is being built now** (wave 0, branch hollow-factory): verbs declared per kind with a safety class
  (info, care, sabotage, release, loot, cosmetic) and a framework guard that refuses anything not offered and declared;
  a vital floor in the held-body path (soft: ease to idle + ask for rotation; hard: release to recovery; never a death
  in a device); fed loom/wheel workers; one intimate-part filter for body-part writes. Designs build on these.

## Coordinator decisions on plan.md section 10 and the audit (binding)

- **Every v2 hive builds every one of the 33 new kinds at least once, in every size and doctrine** (the owner asked for
  at least 30 new devices; a medium hive showing 29 does not deliver it). Size and doctrine change the counts, never
  which kinds exist. If the small extent cannot hold them with every walkability proof passing, the small extent grows.
  (Generator: WP-02/WP-14; the doctrine x size table in hive2/table.py.)
- **Echo Cistern (v1 kind, every hive):** no kneeling and no open-mouth pose. She sits upright on a bone bench, hands in
  her lap or on her knees, head level; a resonator plate rests at the jaw line (never the throat, nothing in or at the
  mouth); her mouth moves only when she speaks. (WP-08 server, WP-09 client.)
- **Display Stand with a Hollow captive:** when the occupant is held by the Hollow (a hive gallery stand), the player's
  stand panel cannot set any pose value outside the gallery's neutral envelope (upright, arms low, legs together, no
  strain) - clamped server-side, with the panel showing the clamp. The owner's own Display Stand feature is unchanged for
  everyone else. (WP-08.)
- **Adults only, everywhere a hive touches:** no one under 18 is ever routed into a hive - rescuers, kin searchers,
  watch parties, curious townsfolk, captives (target_ok). Minors' rules in routing and activation too. (WP-08, WP-02/14.)
- **The v1 Maw:** a removable band, never a burned mark; every existing mark fades within 3 game days of release.
  **The v1 Memory Loom:** no needles and no nosebleed - contact filaments resting on the hair, as the new mind kinds.
- **Defaults accepted:** the combat link (wounded aliens mend slower when ichor is short; the ichor target never rises
  with wounds); the care reserve of 6 game hours until tuning; frame time measured on SwiftShader as an upper bound.
- **Ownership amendment (coordinator, approved):** WP-08 may edit `tests/test_hollow_work_devices.py`, limited to its
  Memory Loom and Maw checks (the burn: med.mark / l_hand pain / fx hollow_mark; the nosebleed: 30 ml / fx hollow_bleed /
  head pain), rewriting them to assert the new behaviour (a removable band, no mark, old marks fading within 3 game
  days; filaments on the hair, no needle, no nosebleed, no head-pain spike) - never deleting coverage. Every other check
  in the file stays WP-21's. Appendix A is amended at the phase close.
- **The Throatway car and the trachea (coordinator, Dec 19; WP-25's conduits and wave D1.6):** the car is one fixed size,
  the size that seats an adult upright on a padded seat with her knees up (audit A4: opaque, ribbed, a side hatch that
  slides open, no seam that splits, nothing translucent round her) - the same car docked at a station and in the tube,
  never scaled down in transit. The trachea is drawn at r 1.0 (CLIENT 3.9, "two blocks wide") wherever its run has the
  clearance, never below r 0.7; where the tube is narrower than the car, the tube's own ribbed cartilage swells round the
  car as it passes and contracts behind it, like a throat swallowing - ribbed and matte, never a smooth glossy membrane,
  never lit from inside, never a sac. The rider is never seen in transit. Goods ride the same car (its crates).
- **Growth buds (audit A5, sharpened by WP-25's verdict):** a bud is an irregular, matte, ridged knot of chitin fused into
  the alcove's floor or wall - wider than tall, several lumps, never a smooth dome, egg or ovoid at any growth stage - with
  crystals grown as a crust out of the rock round and over it, never a ring of petals round a ball; when it gives way the
  light shows only along its ridges and the knot crumbles and sinks back into the floor as the device stands up; nothing
  opens, hatches or splits like a shell.
- **Where a unit's hand goes (coordinator, Dec 19; WP-26's verdict, binding for WP-23 and every device wave):** a unit's
  hand or tool aims only at a point a kind's service row names (a valve, a slab, a feed port, a strap's buckle, her
  wrist or shoulder for guiding - never her chest, abdomen, hips or any intimate part, never a point inside the space she
  occupies). With no row for the job it works at arm's length in front of the device's near face, or it watches; it never
  reaches for the device's middle, and a guide-style chore on a holding kind without a row becomes watching. Every
  holding kind's service table names its points (D1-D6 and WP-21b for the 14 v1 kinds).
- **No pregnancy and no birth anywhere in the Hollow (coordinator, Dec 19; the WP-14 post-check's boundary question):**
  the Hollow never takes a pregnant woman - every taking path (units' grabs and carries, lures, raids, the ships, the
  Maw's intake, a device's put of someone not yet held) refuses her as it refuses anyone under 18, checked at the moment
  of taking (in the world body.pregnant, out of it the index's preg). No birth ever happens in a hive or its pad: a due
  pregnancy waits while its mother stands in a hive or its pad (anyone, captive or not) and comes when she is clear; a
  child is never set down at a mother's place inside one. An old save's pregnant captive is let go on load (set loose
  at the hive's gate spot, her pregnancy resumed where it stood, nothing else changed). The existing pause while held
  stays as a guard. Nothing in any text, picture or mechanic of the Hollow refers to pregnancy, birth or offspring.
- **Ownership amendment for WP-21a's repair (coordinator, Dec 19; WP-21a's verdict, findings 2-4 and 6):** WP-21a's
  repairer may edit `sentient/hollow/holds.py` (WP-23's file; WP-23 has not started), limited to: (a) a quiet crown-off
  for a device's release and for the session clock's bound - the crown comes off inert and her belief goes, with no prise
  (no head pain, no sedation, no scar, no convulsion: a release through the player's panel never leaves any body field
  worse, audit D4's extended I-RX); (b) holds._alarm routed through alarm.raise_alarm, and skipped together with its freed
  count when a crown comes off with a device's release or the player is hidden (creative mode, F-6); (c) at the bound a
  crowned worker stands idle (or is unhooked quietly) instead of being walked straight back into a new session. It may
  also apply the 2-line panel read patch to `tests/test_hollow.py` (runs/wp21a/test_hollow_panel_check.patch, WP-08's
  file). Every other line of those files stays their owners'. WP-23 builds on these hunks.
- **Notes that reach you while you work (coordinator, Dec 23; binding for every stage of every package, on every
  machine):** what other packages need from you, and what the coordinator has decided or seen, is written to
  `runs/<your package>/needs_routed.md`, `runs/<your package>/from_*.md` and `runs/<your package>/coordinator_look.md`.
  On a helper machine the coordinator's newest copies of these files arrive every four minutes in
  `runs/<your package>/from_main/` (same names; the newer of the two rules). Read both places when you start and again
  before you write your report. Each entry is either done (say in which commit), or answered in your report with the
  reason why not.
