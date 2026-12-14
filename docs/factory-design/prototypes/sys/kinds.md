### 4.1 Deck 1 (local -15): The Fold

#### 4.1.1 `carousel` - Grading Carousel (Ithaerek-Varr, 'the turning that weighs')

- **Holds** 6 (standing; slotmap `ring6`); **where** deck 1, the Intake Hub; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Trip her cuffs".
- **Header gauge** `pace` gauge "Wheel" - st.pace: ratchet swings a game hour, 0-12 - marks 4 'hand-turned' (torque under 0.3); lamp words turning / halted / jammed / hand-turned.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | The ring | per cradle: name, station (glyph + word), bound-for gate, vial tone | ring of 6, rotating with st.angle; empty cradles dim |
| held | `station` | lamp | Station | s.station: plate / lancets / horn and grip / bell / pane / bander | a line of what it is doing to her now |
| held | `card` | bars | Grade card | med.grade: build, stamina, voice, nerve, mind (0-1) + s.verdict | each bar shows its confidence as a hatched tail; verdict: 'bound for the blood gate (Haem Orrery)' |
| held | `ledger` | readout | Ledger entry | ledger[nid]: blood type, Hb, platelets, titre, marrow, hygiene, tone, hush | 'read 2 days ago' - a stale entry is drawn as a guess (italic, +-) |
| held | `read` | readout | Read her | fn:read_her - home town; kin held here and where (up to 4 rows) | a lead for the player; rows name the device and room, never a guess |
| machine | `ring` | ring | Stations | st.angle, st.halt, st.jam; per station: which cradle, what it tests | the six stations round the wheel as a ring diagram |
| machine | `torque` | meter | Line shaft | line.torque (0-1) | mark 0.3: a Keeper hand-turns it below |
| machine | `bands` | readout | Bander | st.bands spare bands in the magazine |  |
| hive | `gates` | readout | Out-gates | st.sent: today's count per gate (ward, blood, quiet, works, atelier, rest) |  |
| hive | `reflex` | meter | What it teaches | study.reflex, study.anatomy (0-1) | tooltip: every new subject teaches the Reapers how people flinch |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `lancet` | Lancets | device | drops | 5 | 1 | 1 | down only (floor 1) | fewer fingertips pricked a test; the blood readings carry less confidence |
| `horn` | Breath horn | device | x | 1 | 0.4 | 0.1 | down only (floor 0.4) | a shorter breath test (it still stops at SpO2 94); stamina reads uncertain |
| `grip` | Grip bulb | device | x | 1 | 0.4 | 0.1 | down only (floor 0.4) | a lighter pull; stamina reads uncertain |
| `bell` | Startle bell | device | x | 1 | 0.2 | 0.1 | down only (floor 0.2) | a softer sound: her fear spike x bell; nerve reads uncertain |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `halt` | care | device | Halt the wheel | the wheel turns, not jammed (else: "The wheel is still.") | st.halt: it stops at the next station; every test pauses; a Keeper re-engages it on its round (no alarm: care) | - | - |
| `mute` | care | device | Mute the startle bell | not muted (else: "The bell is muted.") | st.mute: no startle for anyone; nerve unread (the Cantor's gentlest default); a Wright unmutes it | - | - |
| `cloud` | sabotage | slot | Cloud her ledger entry | occ and her entry is under 3 game days old (else: "Her entry is already old.") | ledger[nid].t -= 3 game days: stale, read as a guess; the Cantor falls back on its gentlest default for her | found +0.05 when she is re-graded | - |
| `jam` | sabotage | device | Jam the ratchet | empty and not jammed (else: "Someone stands on the wheel: it must be empty.") | st.jam: no grading until a Wright frees it | +0.10, noise 0.8 'bang' | - |
| `lock` | release | device | Lock the ratchet | the wheel not locked (else: "The ratchet is locked.") | st.locked: the wheel swings to its next rest (up to 4 s) and locks; every test stops | - | - |
| `cuffs` | release | slot | Open her cuffs | occ, ratchet locked, cuffs shut (else: "Lock the ratchet first.") | s.cuffs = open | - | - |
| `free` | release | slot | Lower her plate | occ, cuffs open (else: "Open her cuffs first.") | she steps down onto the hub floor (free_slot_by) | freed +0.35 | - |
| `band` | loot | device | Take a spare band | st.bands >= 1, fewer than 4 taken this game day (else: "The magazine is empty.") | st.bands -= 1 [gives `hive_band`] | - | - |

- Sequence `out` (release, per slot) "Let her down":
  1. `lock`; done when st.locked; runs: 'swinging to rest' while the wheel finishes its swing
  2. `cuffs`; done when s.cuffs is open; interlock: ratchet locked
  3. `free`; done when she is out; interlock: cuffs open

- **Looks**: `pane` color "Lantern-pane colour" (default #7fe0d0); `arms` range "Arm glow" (default 0.6, 0-1 step 0.05).
- **Built-in presets**: "Hive" {pane: #7fe0d0, arms: 0.6}; "Cold glass" {pane: #a8c8ff, arms: 0.35}; "Ember" {pane: #ffb070, arms: 0.5}.
- **Exposure** (`Kind.exposure` keys): `lancet`, `spo2`, `grip`, `fear`, `held_s`. **Load on her** (the `toll` gauge, shared maths): (lancet/5 + horn + grip + bell) / 4, x0 while halted or locked.
- **Log keys**: `graded` "{name} graded: bound for the {gate} gate"; `startle` "The bell behind {name}: she settled in {s} s"; `stale` "A ledger entry clouded"; `handturn` "Torque low: a Keeper turns the wheel"; `halt` "The wheel halted at {station}".
- Calibration dials never re-route anyone to harder work: an uncertain reading makes the Cantor use its gentlest default (ECONOMY & MINDS: `fit` treats a reading with confidence under 0.5 as unknown).
- Jam needs the wheel empty (the trap rule, 3.5): a jammed wheel would keep six women standing on it.

#### 4.1.2 `tally` - Tally Spindle (Nyrouss-Esk, 'the count that does not sleep')

- **Holds** nobody (a fixture); **where** deck 1, the count-room off the Intake Hub; **panel opens from** the anchor block; **tabs** `find`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `census` gauge "Census" - census banded / held in this hive, and st.missing - a red lamp beside it while any vial is dark (missing).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| find | `find` | find | Find someone | hdev_find over hive.census (by name, town or kin of a named person) | rows: name, town, vial tone, deck, place, 'seen N min ago'; row buttons Mark (client: map_marker), Dim, Silence |
| machine | `vials` | bars | Vials | census counts by tone: green, amber, red, violet, dim |  |
| machine | `drum` | lamp | Spindle | st.tangle_until: turning / tangled (until) |  |
| machine | `spare` | readout | Spare bands | st.spare |  |
| hive | `rounds` | list | Rounds | census rounds the Keepers walk now: what, who, to where | max 8 rows |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `dim` | sabotage | row | Dim her vial | the row is a woman held in this hive; none dimmed in 10 clock min (else: "Too soon: the Keepers are still looking.") | a false missing alarm at her last place: Keepers go there [arg: a band offered on the last page; cooldown 10 clock min] | on_alarm 'missing' at her place (by the player), +0.05 | - |
| `tangle` | sabotage | device | Tangle the spindle | not tangled (else: "The spindle is already tangled.") | st.tangle_until = now + a game hour: the census freezes (call lists, missing alarm); care rounds fall back to the Keepers' own eyes | found by a Keeper +0.05 | 2 |
| `silence` | sabotage | row | Silence her vial | the row is a woman no longer held (freed, escaped, loose) (else: "She is still held here.") | census[band].silent: no missing alarm for her, ever [arg: a band offered on the last page] | found +0.05 | - |
| `bands` | loot | device | Take spare bands | st.spare >= 1 (else: "No spare bands.") | st.spare -= min(2, spare) [gives `hive_band`] | - | - |

- **Looks**: `palette` enum "Vial palette" (default hive, hive / ember / frost); `glyph` range "Glyph glow" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {palette: hive, glyph: 0.6}; "Ember" {palette: ember, glyph: 0.5}; "Frost" {palette: frost, glyph: 0.8}.
- **Log keys**: `missing` "{name}'s vial went dark at {place}"; `round` "Round called: {what} to {place}"; `resort` "The Cantor re-sorts the ledger"; `tangle` "The spindle stopped".
- Find is info: the query reads only what the bands report (a dropped band reads where it lies). 'Mark' is the client's own `map_marker` message with the row's position - no server verb.
- Tangle never stops care: red, amber and foul still reach a Keeper through `alien_mind`'s own checks (interface to ECONOMY & MINDS, section 8).

#### 4.1.3 `shelfward` - Shelf Ward (Azoul-Oss, 'the shelving of the stock')

- **Holds** 10 (free in a niche; slotmap `tier10`); **where** deck 1, the Shelf Wards (the Catacomb); **panel opens from** the grille board at each gallery head (a console cell naming every tier of the gallery) and each tier's anchor; **tabs** `held`, `machine`, `find`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `spring` gauge "Mainspring" - st.wind 0-1 - marks every 0.1 = a game hour of lock after a power failure.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Niches | per niche: name, mood glyph, hunger, vial tone, grille (shut / up / jammed) | a row of 10; a client-side filter box (name, town, kin names carried in each entry) |
| held | `mood` | readout | Her | mode words; hunger, thirst; how long shelved |  |
| held | `whisper` | log | Along the tier | fn:whispers - the last 8 lines passed along the tier (captive lines) |  |
| machine | `spouts` | lamp | Spouts | st.spout_gel, st.spout_water: running / dry |  |
| machine | `lamp` | gauge | Floor lamps | st.temp C (16-24) | mark 18: the hive's floor |
| machine | `sap` | meter | Grille lifts | line.sap | mark 0.25: grilles cannot lift below |
| machine | `disq` | meter | Disquiet | st.disquiet | read by the Censer |
| machine | `miasma` | meter | Miasma | st.miasma | brings a Lavage round |
| find | `find` | find | Find in this gallery | hdev_find over the gallery's tiers (name, town, kin of) | a row on this tier focuses its niche; others name tier and niche |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `lamp` | Floor lamps | device | C | 18 | 22 | 0.5 | up only (cap 22) | the niches warm; costs heat (never below the care floor) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spouts` | care | device | Open the spouts | the hive holds spare gel and water; not opened this game hour (else: "The spouts are dry.") | every niche's basin fills: hunger and thirst eased to 0.3 [cooldown 1 game hour] | - | - |
| `jam_open` | sabotage | slot | Jam the grille open | the niche is empty and its grille shut (else: "Someone is in it: use the tumblers.") | the niche can hold nobody until a Wright mends it | found +0.03 | - |
| `bl_open` | sabotage | device | Open the spring housing | not open, not bled | st.housing = open | - | 1 |
| `bl_pawl` | sabotage | device | Pull the pawl | housing open (else: "Open the housing first.") | st.wind = 0, st.bled: the springs cannot wind; the grilles fail open at the next power failure | found +0.05 | 2 |
| `tumble` | release | slot | Turn the tumblers | occ, grille shut, the lock not shut out | the lock's input (3 glyphs) [arg: [g0, g1, g2], each 0-5] | - | - |
| `free` | release | slot | Raise the grille | the lock is open (right tumblers or the sigil) (else: "Set the tumblers first.") | the grille rises: she is free to climb out | freed +0.35 | - |
| `sigil` | release | slot | Use the sigil | occ, the player carries a hive_sigil (else: "You have no sigil.") | the lock opens for her niche [needs: hive_sigil] | - | 1 |
| `open_tier` | release | device | Open the tier | the player carries a hive_sigil; anyone held (else: "You have no sigil.") | every grille of this tier rises (a mass release) [needs: hive_sigil] | +0.35 + 0.10 a woman after the first | 3 |

- Sequence `bleed` (sabotage, per device) "Bleed the springs":
  1. `bl_open`; done when housing open
  2. `bl_pawl`; done when st.bled
- Sequence `out` (release, per slot) "Raise her grille" - or `sigil` in place of step 1:
  1. `tumble`; done when the lock is open
  2. `free`; done when she is out

- Lock `grille` (match, per slot) "Niche tumblers": 3 bone tumblers, 6 glyphs each; clue: the composite glyph on the niche's lintel (drawn on the device and in the panel); right: the grille's lock opens; wrong: a dry clack (noise 0.15); tries 3, then shut 30 s; input verb `tumble`.

- **Looks**: `hue` color "Floor-lamp hue" (default #ffb36b).
- **Built-in presets**: "Hive" {hue: #ffb36b}; "Embers" {hue: #ff7a3a}; "Pale" {hue: #e8e0c8}.
- **Exposure** (`Kind.exposure` keys): `cold`, `hunger`, `thirst`. **Load on her** (the `toll` gauge, shared maths): max(cold/2, hunger, thirst).
- **Log keys**: `knock` "Knocking along tier {tier}"; `song` "A song along the tier"; `dry` "The spouts ran dry"; `grille` "A grille raised at niche {n}".
- A care kind: the ward is where the herd lives; nothing here may be overloaded and no lever cools it.
- `open_tier` is a mass release (as the Lavage's catch, the Drover's sigil and the Yoke's both): the alarm table (3.9) adds 0.10 a woman after the first, capped at 1.

#### 4.1.4 `censer` - Lull Censer (Vohra-Iru, 'the slow breath')

- **Holds** nobody (a fixture); **where** deck 1, hanging over each Shelf Ward gallery; **panel opens from** the chain-pull console on the floor under it; **tabs** `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `disq` gauge "Disquiet" - the ward's disquiet 0-1 (the tines' tremor) - a live mark at the breath threshold (p.thr).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `haze` | strip | Haze | per tier in reach: haze density 0-1 | the gallery as a strip of tiers |
| machine | `loud` | list | Loudest niches | the 4 niches adding most disquiet: tier, niche, name, mode |  |
| machine | `charge` | meter | Charge | st.charge resin breaths (0-24) |  |
| machine | `breaths` | readout | Breaths | today x/6; the next at disquiet >= threshold |  |
| machine | `swing` | lamp | Swing | swinging / braked / capped |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `thr` | Breath threshold | device | disquiet | 0.6 | 0.95 | 0.05 | up only (cap 0.95) | it breathes only above this: fewer breaths |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `purge` | care | device | Purge the haze | any haze in reach (else: "There is no haze.") | fresh-air vents clear the haze in 20 clock s | - | - |
| `brake` | sabotage | device | Brake the swing | not braked (else: "The swing is braked.") | st.braked | noise 0.3 'chain' | 2 |
| `cap` | sabotage | device | Slide the cap over the gills | braked, not capped (else: "Brake the swing first.") | st.capped: no breaths until a Wright uncaps it | found +0.05 | 1 |
| `crack` | sabotage | device | Crack the reservoir | st.charge > 0 and not breathing now (else: "It is breathing: wait.") | st.charge = 0 (the hive's resin lost) | +0.05, noise 0.5 'crack' | - |
| `canister` | loot | device | Take the resin canister | st.charge >= 4 (else: "Too little resin.") | st.charge -= 4 [gives `hush_resin`] | - | - |

- Sequence `capseq` (sabotage, per device) "Cap the censer":
  1. `brake`; done when st.braked
  2. `cap`; done when st.capped

- **Looks**: `haze` color "Haze tint" (default #c9a8e8); `ember` range "Ember glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {haze: #c9a8e8, ember: 0.5}; "Smoke" {haze: #9a9a9a, ember: 0.3}; "Amber" {haze: #e8c08a, ember: 0.7}.
- **Log keys**: `breath` "It breathed: disquiet {d} ({why})"; `purge` "The vents cleared the haze"; `capped` "The censer capped".
- No player verb makes it breathe; the haze's effect on the ward's women is their own exposure (`sed`), which `purge` and a higher threshold only lower.

#### 4.1.5 `carillon` - Calling Carillon (Vesirn-Ohm, 'the bells that move them')

- **Holds** nobody (a fixture); **where** deck 1, the Bell-Well; **panel opens from** the rim console on the Bell-Well's balcony; **tabs** `hearing`, `machine`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `next` readout "Next call" - st.next: the pattern, where it calls them, when - and how many would answer.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| hearing | `cond` | list | In hearing | per captive in hearing: name, hush, calls she knows, would answer | sorted by hush; max 12 rows |
| machine | `drum` | pins | Score-drum | st.rows: each pattern's row of pins and its name | read-only display |
| machine | `chimes` | strip | Chimes | per tube: glow, muffled | 12-16 tubes |
| machine | `striker` | lamp | Striker | swinging / wedged |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spindle` | sabotage | device | Lock the spindle | not wedged | st.spindle_locked | - | 1 |
| `wedge` | sabotage | device | Slide a wedge under the striker | spindle locked (else: "Lock the spindle first.") | st.wedged: no calls; Keepers lead by hand | noise 0.4, found +0.05 | 2 |
| `muffle` | sabotage | device | Muffle a chime | an unmuffled chime (else: "Every chime is muffled.") | every pattern using it becomes noise [arg: a chime index from the offered set] | found +0.03 | - |
| `pins` | sabotage | device | Set the pins | the drum lock not shut out | the drum lock's input (a 3x6 grid of pins) [arg: 18 booleans] | - | - |

- Sequence `wedgeseq` (sabotage, per device) "Wedge the striker":
  1. `spindle`; done when st.spindle_locked
  2. `wedge`; done when st.wedged

- Lock `drum` (pins, per device) "Scramble the drum": 3 rows x 6 pins (the hive's three most-used patterns); clue: the rows as they stand; right: every row differs from its old self in >= 2 pins, no two rows alike, each keeps >= 2 pins: the hushed stop answering for a game day; wrong: the drum clunks back (noise 0.2); tries 3, then shut 30 s; input verb `pins`.

- **Looks**: `glow` color "Tube glow" (default #a8ffd0); `peal` range "Peal volume (what you hear)" (default 0.7, 0-1).
- **Built-in presets**: "Hive" {glow: #a8ffd0, peal: 0.7}; "Bone" {glow: #f0e6d0, peal: 0.5}; "Hush" {glow: #8fa8c8, peal: 0.3}.
- **Log keys**: `call` "Called '{pattern}': {n} answered"; `noise` "A pattern rang as noise"; `wedged` "The striker stopped".
- No control plays a call or uses anyone's conditioning: the panel shows the calls and only breaks them.
- Wedging never stops food or water: the troughs' call falls back to the Keepers and the spouts (interface, section 8).

#### 4.1.6 `lavage` - Lavage Colonnade (Sseithl-Rau, 'the rinsing walk')

- **Holds** 4 (walking; slotmap `strip4`); **where** deck 1, the Intake Lane; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `warm` gauge "Vapour warmth" - st.vap_c C (30-40) - band 34-38 drawn as the safe band.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Walkers | per walker: name, arch (1-8), hygiene, warmth | a strip of 8 arches |
| held | `hyg` | meter | Hygiene | her body hygiene 0-1 | mark 0.95: where a pass ends |
| machine | `strip` | flow | The arches | 8 arches (5 antiseptic vapour, 3 warm air) with walkers as tokens |  |
| machine | `floor` | meter | Floor | st.floor m/s (0-0.6) |  |
| machine | `air` | gauge | Warm-air arches | st.air_c C (30-45) | mark 45: the cap |
| machine | `torque` | meter | Line shaft | line.torque | mark 0.3: below it they walk it on foot |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `vap` | Vapour warmth | device | C | 35 | 38 | 0.5 | up only (cap 38) | a warmer vapour (never past 38 C) |
| `air` | Warm-air arches | device | x | 0.6 | 1 | 0.05 | up only (cap 1) | warmer air in the last three arches (1.0 = 45 C, the cap) |
| `floor` | Floor pace | device | m/s | 0.5 | 0.2 | 0.05 | down only (floor 0.2) | a slower floor: a gentler walk |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `halt` | care | device | Halt the floor | the floor moves (else: "The floor is still.") | st.halt: the floor stops | - | - |
| `vent` | sabotage | device | Vent the vapour | not vented (else: "It is vented.") | the arches breathe plain warm air: no antiseptic until a Wright refills it | found +0.03 | - |
| `jam` | sabotage | device | Jam the floor | empty, not jammed (else: "Someone is on the floor: it must be empty.") | st.jam until a Wright frees it | +0.10, noise 0.6 | - |
| `catch` | release | device | Open the rail catch | halted, anyone held (else: "Halt the floor first.") | every loop slides off the rail: all four free | +0.35 + 0.10 a woman after the first | 1 |
| `free` | release | slot | Slip her loop | occ, halted (else: "Halt the floor first.") | her loop slips off the rail | freed +0.35 | - |

- Sequence `out` (release, per slot) "Let her off":
  1. `halt`; done when the floor is still
  2. `free`; done when she is out
- Sequence `group` (release, per device) "Let them all off":
  1. `halt`; done when the floor is still
  2. `catch`; done when every loop off

- **Looks**: `hue` color "Vapour hue" (default #cfe8d8); `arch` range "Arch glow" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {hue: #cfe8d8, arch: 0.6}; "Warm" {hue: #f0d8b0, arch: 0.8}; "Pale" {hue: #e8eef0, arch: 0.4}.
- **Exposure** (`Kind.exposure` keys): `held_s`, `energy`, `heat`. **Load on her** (the `toll` gauge, shared maths): 0.6 x floor/0.5 + 0.4 x max(0, air_c - 40)/5, x0 while halted.
- **Log keys**: `still` "{name} stood still: the floor stopped"; `pass` "{name} passed: hygiene {h}"; `foot` "Torque low: they walk it on foot".
- Entirely dry (decisions, amendments): a warm, dry antiseptic vapour and warm air; no word in its panel suggests otherwise (the checker scans its strings).
- Jam needs the floor empty (the trap rule); halting is care and keeps her end time (the session clock).

#### 4.1.7 `drover` - Drover's Ring (Zhouveth-Kael, 'the round')

- **Holds** 6 (walking; slotmap `ring6`); **where** deck 1, the Paddock; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring every cuff".
- **Header gauge** `pace` gauge "Pace" - st.speed m/s (0-1.1) - mark 1.1: the cap.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Arms | per arm: name, tone, energy, laps, at the bar | a ring of 6 |
| held | `tone` | meter | Tone | med.tone 0-1 |  |
| held | `talk` | log | The walkers' talk | fn:talk - the last 8 lines they traded |  |
| machine | `ring` | ring | The hub | st.angle; per arm: cord, clutch engaged / slipping |  |
| machine | `torque` | meter | Line shaft | line.torque |  |
| machine | `sky` | lamp | The shaft | daylight / night / snow on the grate |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pace` | Pace lever | device | m/s | 0.9 | 0.3 | 0.05 | down only (floor 0.3) | slower for every arm (still paced to each one's energy) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ease` | care | slot | Ease her down | occ, walking (else: "She is resting.") | her arm stops, the cord lowers: she sits | - | - |
| `bar` | care | slot | Rest her at the bar | occ, walking (else: "She is resting.") | her arm stops: she stands with her forearms on the padded bar | - | - |
| `jam` | sabotage | device | Jam the hub | empty, or every cuff open (else: "Someone is cuffed to an arm.") | st.jam: the Ring stops until a Wright frees it | +0.10, noise 0.8 'bang' | - |
| `lock` | release | device | Lock the hub's ratchet | not locked | the boom stops and locks | - | - |
| `pin` | release | device | Pull the clutch pin | locked, pin in (else: "Lock the ratchet first.") | the arms swing free | - | 1 |
| `free` | release | slot | Open her cuff | occ, pin out (else: "Pull the clutch pin first.") | her cuff opens | freed +0.35 | - |
| `all` | release | device | Open every cuff with the sigil | pin out, anyone held, the player carries a hive_sigil (else: "You have no sigil.") | every cuff opens [needs: hive_sigil] | +0.35 + 0.10 a woman after the first | 2 |

- Sequence `out` (release, per slot) "Free her":
  1. `lock`; done when st.locked
  2. `pin`; done when the pin is out
  3. `free`; done when she is out

- **Looks**: `arms` color "Arm glow" (default #9fe8b0); `haze` range "Shaft haze" (default 0.4, 0-1).
- **Built-in presets**: "Hive" {arms: #9fe8b0, haze: 0.4}; "Dawn" {arms: #ffd8a0, haze: 0.6}; "Clear" {arms: #c8f0ff, haze: 0.1}.
- **Exposure** (`Kind.exposure` keys): `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): speed/1.1 x (1.3 - tone), x0 while she rests.
- **Log keys**: `stumble` "{name} stumbled: the boom stopped"; `sit` "They sat down on the track together"; `lap` "{name}: {n} laps".

#### 4.1.8 `consoler` - Consoler (Nyrehhl-Nai, 'the soft one')

- **Holds** 1 (seated); **where** deck 1, alcoves at the gallery heads and the hub; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `fear` gauge "Her fear" - her fear 0-1 (live) - mark 0.2: the floor it works toward.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `fear_t` | spark | Fear | her fear, a sample every 2 real s, 60 samples |  |
| held | `stress_t` | spark | Stress | her stress, the same |  |
| held | `voice` | readout | Whose voice | fn:voice_of - 'her sister Anna's (kept by the Echo Cistern) - Anna is held here: Shelf Ward 2, niche 4' | a lead |
| machine | `hum` | lamp | Hum | kin's voice / plain hum / silent |  |
| machine | `hand` | lamp | Its hand | resting on hers / lifted |  |
| held | `speak` | phrases | Speak through it | the fixed phrases help, hold, name, look | cooldown shown as a ring |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `plain` | care | device | Change to a plain hum | a kin's voice is in use (else: "It hums plainly already.") | a voice that is no one's: less grief | - | - |
| `silence` | care | device | Silence the hum | humming (else: "It is silent.") | no hum | - | - |
| `lift` | care | device | Lift its hand from hers | its hand rests on hers (else: "Its hand is lifted.") | its hand lifts and waits | - | - |
| `speak` | care | device | Speak through it | occ and in the world (else: "She is beyond your sight.") | the event word `phrase` on her next tick (2.14): her MindSpec's hope +0.15 (help, look), calm (hold), will (name) [arg: one of help, hold, name, look; cooldown 60 clock s; 6 a game hour] | - | - |
| `free` | release | slot | Open the cuff | occ | the cuff opens | freed +0.35 | 1 |
| `reed` | loot | device | Take the voice-reed | a kin's kept voice in use (else: "No kept voice is in it.") | it falls back to a plain hum until the Echo Cistern grows another reed [gives `voice_reed`] | found +0.03 | - |

- **Looks**: `inner` color "Inner-light hue" (default #ffbf70); `hum` range "Hum volume (what you hear)" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {inner: #ffbf70, hum: 0.6}; "Candle" {inner: #ffd9a0, hum: 0.4}; "Cold" {inner: #b0c8ff, hum: 0.5}.
- **Exposure** (`Kind.exposure` keys): `hush`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hush rate / 0.02 x (0.5 if plain, 0 if silent).
- **Log keys**: `leaned` "{name} leaned on it"; `turned` "{name} turned away"; `spoke` "Through it: '{phrase}'".
- Phrases are keys from panel_text.PHRASES (fixed text, word-scanned); never free text.

#### 4.1.9 `mimic` - Mimic Glass (Zheisk-Esk, 'the glass that learns faces')

- **Holds** 1 (seated); **where** deck 1, the Atelier of Faces; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `reel` gauge "Reel" - st.reel 0-1 (this session) - tone amber when she spoils it.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `face` | face | The expression | st.face: brow, eyes, mouth activity 0-1 each | a face diagram |
| held | `blank` | meter | Her blanking | ah.spoil (her will) 0-1 |  |
| held | `session` | meter | Session | held time / 2 game hours |  |
| machine | `masks` | list | Masks | which Masks rehearsed, and when they go out |  |
| machine | `drum` | lamp | Reel drum | the drum's turn (the timing catch's clue) | a ring pulsing 0.42 Hz |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `booth` | Booth light | device | x | 1 | 0.2 | 0.1 | down only (floor 0.2) | a dimmer booth |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cover` | care | device | Cover the glass | occ, not covered (else: "It is covered.") | recording pauses; she rests from the Mask's eyes | - | - |
| `wipe` | sabotage | device | Wipe the reel | st.reel > 0 (else: "The reel is blank.") | the session's reel is lost | found +0.05 | - |
| `veil` | release | slot | Lift the veil | occ, veil down | the filament veil rises | - | - |
| `free` | release | slot | Open the cuffs | occ, veil up (else: "Lift the veil first.") | she is out | freed +0.35 | - |
| `catch` | loot | device | Catch the reel | a reel on the drum, the lock not shut out (else: "No reel on the drum.") | the timing lock's input (judged on the server's clock) [gives `mimic_reel`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `veil`; done when veil up
  2. `free`; done when she is out

- Lock `drum` (timing, per device) "The drum's turn": a ring dimming and brightening, period 2.4 s; clue: press at its dimmest (phase 0.5 +- 0.22); right: the reel comes free: a Mimic Reel naming its Mask; wrong: the reel snaps back (noise 0.1); tries 3, then shut 30 s; input verb `catch`.

- **Looks**: `tint` color "Glass tint" (default #203830).
- **Built-in presets**: "Hive" {tint: #203830}; "Smoke" {tint: #303030}; "Sea" {tint: #183048}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0.5 x booth + 0.5 x (0 if covered else 1) while the session runs.
- **Log keys**: `reel` "A reel for {mask}"; `spoiled` "{name} spoiled the reel".

#### 4.1.10 `lexicon` - Lexicon Well (Ithaex-Venn, 'the well of words')

- **Holds** 1 (seated); **where** deck 1, the Atelier of Faces under the Vault Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `learned` gauge "Learned" - study.lexicon[her town] 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hoarse` | meter | Hoarseness | med.hoarse | mark: the floor where the session ends |
| held | `answers` | log | What she named | fn:answers - the last 8 ('the mill on Ashford road: Haller's mill') |  |
| machine | `queue` | tray | On the tray | st.queue: item, its owner's name, where it will go | row button: Take |
| machine | `route` | readout | Routed today | food to the Palate, tools to the Lathe, medicine to the Arbour, coins, valuables |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | device | Rest her voice | occ, not resting (else: "She is resting.") | the horn asks nothing for a game hour | - | - |
| `water` | care | device | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `salt` | sabotage | device | Salt the record | anything recorded this game hour (else: "Nothing new to spoil.") | the last game hour's words spoil | found +0.05 | - |
| `free` | release | slot | Open the cuffs | occ | she is out | freed +0.35 | - |
| `take` | loot | device | Take it from the tray | an item queued (else: "The tray is empty.") | the item, to carry back to its owner [arg: a queue index from the offered set; gives `(stolen items)`] | - | - |

- **Looks**: `horn` color "Horn glow" (default #d8c898).
- **Built-in presets**: "Hive" {horn: #d8c898}; "Ash" {horn: #a8a8a0}.
- **Exposure** (`Kind.exposure` keys): `hoarse`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hoarse rate / 0.06, x0 while resting.
- **Log keys**: `named` "She named {thing}: '{word}'"; `routed` "{item} routed to the {where}".

#### 4.1.11 `ignition` - Spark Gallery (Azaesh-Kael, 'the raised field')

- **Holds** 4 (standing; slotmap `row4`); **where** deck 1, the Flight Works under the pad; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `charge` gauge "Charge" - line.charge 0-1 - marks 0.6 'a launch', 1.0 'a black start'.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Pedestals | per pedestal: name, field, heart rate, grounded | a row of 4 |
| held | `field` | meter | Her field | s.field 0-1 (the hair-rise gauge) |  |
| machine | `belt` | meter | Belt | belt speed from line.torque |  |
| machine | `next` | readout | Next launch | the Pilots' next launch (time, ship) |  |
| hive | `arcs` | log | Arcs | the spire's discharges |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ground` | care | slot | Ground her globe | occ, not grounded (else: "Her globe is grounded.") | its chain lowers: her pedestal bleeds its charge with a soft fizz and builds none | - | - |
| `slip` | sabotage | device | Slip the belt | the belt runs (else: "The belt is off.") | no charge builds until a Wright re-threads it | noise 0.3, found +0.05 | - |
| `chain1` | sabotage | device | Lower the first chain | the first chain up | pedestal 1 grounded | - | 1 |
| `chain2` | sabotage | device | Lower the second chain | chain 1 down | pedestal 2 grounded | - | 1 |
| `chain3` | sabotage | device | Lower the third chain | chain 2 down | pedestal 3 grounded | - | 1 |
| `chain4` | sabotage | device | Lower the fourth chain | chain 3 down | pedestal 4 grounded: the whole charge bleeds into the rods (no launch tonight) | found +0.05 | 1 |
| `free` | release | slot | Lift the straps | occ, grounded, her field under 0.05 (else: "Ground her globe first.") | she steps down | freed +0.35 | - |

- Sequence `bleed` (sabotage, per device) "Bleed the whole charge":
  1. `chain1`; done when chain 1 down
  2. `chain2`; done when chain 2 down
  3. `chain3`; done when chain 3 down
  4. `chain4`; done when line.charge = 0
- Sequence `out` (release, per slot) "Free her":
  1. `ground`; done when grounded; runs: 'her charge bleeds away' (5 clock s)
  2. `free`; done when she is out; interlock: her field under 0.05

- **Looks**: `corona` color "Corona hue" (default #b8d8ff); `horn` range "Horn glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {corona: #b8d8ff, horn: 0.5}; "Violet" {corona: #c8a8ff, horn: 0.6}; "Dim" {corona: #a0b8c8, horn: 0.2}.
- **Exposure** (`Kind.exposure` keys): `field`, `held_s`. **Load on her** (the `toll` gauge, shared maths): her field rate (0 grounded).
- **Log keys**: `arc` "The spire arced: {why}"; `grounded` "Pedestal {n} grounded"; `start` "A deck black-started".
- The arc never runs through anyone; the panel shows it holds at heart rate 130 (a lamp).

#### 4.1.12 `lung` - Choir Lung (Azuul-Ohm, 'the lung of the choir')

- **Holds** 6 (reclined; slotmap `ring6`); **where** deck 1, the Breath Hall at the column's head; **panel opens from** the pacers' ring console on the deck-1 landing; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Lift every mask".
- **Header gauge** `mult` gauge "Throughput" - pm:throughput(line.rhythm) = 0.85 + 0.25 x rhythm (x0.85-x1.10) - a second needle: line.pneuma.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Pacers | per seat: name, breaths a minute, pulse, in sync | a ring of 6 |
| held | `breath` | wave | Her breath | s.breath: her breaths a minute and depth, as the Lung's procedure works them out from her fear and the lung's pace (the body keeps no breath rate); shape 'breath' |  |
| held | `pulse_t` | spark | Pulse | her heart rate, 60 samples |  |
| machine | `lung` | wave | The lung | st.rate breaths/min, st.depth; shape 'breath' |  |
| machine | `sync` | meter | Synchrony | st.sync 0-1 |  |
| machine | `pneuma` | gauge | Pneuma | line.pneuma 0-1 | mark 0.3: capsules coast below |
| hive | `stutter` | log | Stutters | what caused each (a pacer's panic, a breath strike) |  |
| hive | `vines` | readout | Vine beds | refill x(1 + 0.12 a pacer), at most x2 |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `ease` | Ease the lung | device | x | 1 | 0.6 | 0.05 | down only (floor 0.6) | slower and deeper: calmer pacers, a slower factory |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `follow` | care | device | Let it follow their breath | it sets the pace (else: "It follows them.") | the lung follows the pacers' own mean breath | - | - |
| `unmask` | care | slot | Unmask her | occ, masked (else: "Her mask is off.") | she breathes the hall's air | - | - |
| `decouple` | sabotage | device | Decouple the masks | any mask on | every mask lifts (the first step of stilling it) | - | - |
| `valve1` | sabotage | device | Close the first hose valve | masks decoupled (else: "Decouple the masks first.") |  | - | 1 |
| `valve2` | sabotage | device | Close the second hose valve | valve 1 shut |  | - | 1 |
| `valve3` | sabotage | device | Close the third hose valve | valve 2 shut | rhythm and pneuma fall to their floors for 2 game hours | +0.10 (every unit feels the rhythm fall) | 1 |
| `free` | release | slot | Open her cuffs | occ, unmasked (else: "Lift her mask first.") | she is out | freed +0.35 | - |

- Sequence `still` (sabotage, per device) "Still the lung":
  1. `decouple`; done when every mask off
  2. `valve1`; done when valve 1 shut
  3. `valve2`; done when valve 2 shut
  4. `valve3`; done when st.still_until > now
- Sequence `out` (release, per slot) "Free her":
  1. `unmask`; done when mask off
  2. `free`; done when she is out

- **Looks**: `membrane` color "Membrane glow" (default #c8b0b8); `breath` color "Breath-pulse hue (ceilings)" (default #9fffc0).
- **Built-in presets**: "Hive" {membrane: #c8b0b8, breath: #9fffc0}; "Dusk" {membrane: #a88898, breath: #ffc89f}; "Pale" {membrane: #e0d8d8, breath: #d8f0ff}.
- **Exposure** (`Kind.exposure` keys): `paced`, `held_s`. **Load on her** (the `toll` gauge, shared maths): |lung pace - her own| / her own, x0 unmasked or following.
- **Log keys**: `stutter` "{name} broke rhythm: {cause}"; `strike` "A breath strike: {n} pacers"; `stilled` "The lung stilled".
- The breath pulse on the ceilings stays a slow, smoothed glow whatever the hue (the light rule, 5.4).

### 4.2 Deck 2 (local -26): The Sanguine Works

#### 4.2.1 `orrery` - Haem Orrery (Morauveth-Ulm, 'the turning red')

- **Holds** 1 (reclined); **where** deck 2, the Sanguine Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Trip the bands".
- **Header gauge** `draw` gauge "Draw" - pm:orrery_rate(p.gov, power): ml a game hour (0-60) - marks 58 'the hive's rate', the live dial value as a ghost needle while dragging.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hb` | gauge | Haemoglobin | med.hb g/dL (9-15) | mark 11.0: the floor where the draw stops |
| held | `bowl` | meter | The bowl | s.bowl_ml (0-250): her blood outside her | tone amber over 1 ml while she is freed |
| held | `session` | meter | Session | s.ml / 290 ml cap |  |
| held | `proj` | note | At this setting | pm:orrery_proj(p.gov, med.hb, s.ml, s.end_t): 'Hb 12.4 at the end, 2 h 10 min left' | recomputed in the browser while the dial is dragged |
| machine | `rings` | readout | Rings | st.rpm of the three rings, st.sep (separation %) |  |
| machine | `bank` | meter | Haem bank | stock.haem units (0-cap) |  |
| hive | `perf` | flow | Perfusion | the flesh devices it feeds and their perfusion (1.0-1.15, 0.85 without) |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `gov` | Ring governor | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | draw rate x gov; the session's remaining volume shrinks so her end time never moves later (3.4) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ret` | care | slot | Return the bowl | occ and s.bowl_ml > 1 (else: "The bowl is empty.") | the draw clamps; the bowl drains back into her over 20 clock s | - | - |
| `clamp` | release | slot | Clamp the draw | occ, not clamped (else: "The draw is clamped.") | s.clamp: nothing more is drawn | - | - |
| `withdraw` | release | slot | Withdraw the lines | clamped and s.bowl_ml <= 1 (else: "Return the bowl first.") | the lines slide out (the elbow sealed) | - | 1 |
| `free` | release | slot | Open the bands | lines out (else: "Withdraw the lines first.") | she is out | freed +0.35 | - |
| `weight` | sabotage | device | Shift the counterweight | the bowl empty and no circuit running (clamped or empty) (else: "Only with the bowl empty and the draw clamped.") | the rings brake with a shriek: dead until a Wright rebalances them | +0.10, noise 0.9 'shriek' | - |
| `flask` | loot | device | Take a Haem Flask | st.rack >= 1 (flasks waiting for a Drone) (else: "The rack is empty.") | st.rack -= 1 [gives `haem_flask`] | - | - |

- Sequence `out` (release, per slot) "Let her up":
  1. `clamp`; done when s.clamp
  2. `ret`; done when s.bowl_ml <= 1; runs: 'returning' (the bowl's gauge falls over 20 s)
  3. `withdraw`; done when lines out; interlock: clamped and the bowl empty
  4. `free`; done when she is out

- **Looks**: `ring` color "Ring tint" (default #2f7a52); `spoke` range "Spoke glow" (default 0.6, 0-1).
- **Built-in presets**: "Hive" {ring: #2f7a52, spoke: 0.6}; "Garnet" {ring: #6a2030, spoke: 0.5}; "Smoked" {ring: #303830, spoke: 0.3}.
- **Exposure** (`Kind.exposure` keys): `draw_ml`, `held_s`. **Load on her** (the `toll` gauge, shared maths): draw ml/h / 58 (x0 clamped).
- **Log keys**: `floor` "The draw stopped at her floor (Hb {hb})"; `unit` "A unit of haem to the bank"; `ret` "The bowl returned".
- Every exit returns the bowl first (the RX rule, 3.7): a freed, overridden, powered-down or moved woman never leaves blood in the rings.

#### 4.2.2 `spinneret` - Clot Spinneret (Thyssa-Kael, 'the binding thread')

- **Holds** 1 (standing); **where** deck 2, the Mill Gallery; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the spars".
- **Header gauge** `silk` gauge "Bobbin" - st.bobbin 0-1 (a bobbin each 1.5 game hours) - and st.tension as a second needle.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `plt` | gauge | Platelets | med.plt (x10^9/L, 100-400) | mark: the floor where the draw stops |
| held | `circuit` | meter | Circuit | s.circuit_ml (0-200): her blood outside her |  |
| held | `bleed` | lamp | Bleed watch | any open bleed on her: stops it |  |
| held | `arms` | lamp | Her arms | spars raised / lowered |  |
| machine | `spindles` | readout | Spindles | st.rpm, st.gland drip (ichor ml) |  |
| machine | `bobbins` | readout | Bobbins | st.bobbins on the rack |  |
| tamper | `pulses` | strip | The gland's pulses | lock.seal clue: the glyph pulse order | pulses 0.8 s each, 1.6 s dark |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `clamp` | Draw clamp | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | draw rate x clamp (end time kept: 3.4) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spars` | care | slot | Lower the spars | occ, spars raised (else: "Her arms rest already.") | her arms rest low at her sides | - | - |
| `brake` | care | device | Brake the spindles | spinning (else: "The spindles are still.") | the strand gels and is wasted; the draw pauses | - | - |
| `toggle` | sabotage | device | Throw the toggles | the seal lock not shut out, not sealed | the seal lock's input (3 toggles in order) [arg: an order of the 3 toggles] | - | - |
| `snarl` | sabotage | device | Snarl the spool | st.bobbin > 0.1 (else: "Nothing on the spool.") | the bobbin is ruined | found +0.03 | - |
| `rinse` | release | slot | Rinse and return | occ, circuit > 1 ml (else: "The circuit is empty.") | the draw stops; the circuit rinses back into her over 15 clock s | - | - |
| `withdraw` | release | slot | Withdraw the lines | circuit <= 1 ml (else: "Rinse the circuit first.") | lines out | - | 1 |
| `free` | release | slot | Release the spars | lines out (else: "Withdraw the lines first.") | she is out | freed +0.35 | - |
| `bobbin` | loot | device | Take the bobbins | st.bobbins >= 1 (else: "No bobbins.") | every bobbin on the rack [gives `clot_silk`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `rinse`; done when circuit <= 1 ml; runs: 'rinsing' (15 s)
  2. `withdraw`; done when lines out
  3. `free`; done when she is out

- Lock `seal` (order, per device) "Seal the gland": 3 bone toggles; clue: the order of the gland's glyph pulses; right: st.sealed: no silk until a Wright regrows the gland (found +0.05); wrong: only the trough gels (nothing to her); tries 3, then shut 30 s; input verb `toggle`.

- **Looks**: `sheen` color "Thread sheen" (default #f0b8a0); `gland` range "Gland glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {sheen: #f0b8a0, gland: 0.5}; "Rose gold" {sheen: #e8a890, gland: 0.7}.
- **Exposure** (`Kind.exposure` keys): `plasma_ml`, `held_s`. **Load on her** (the `toll` gauge, shared maths): draw rate / the hive's rate (x0 braked).
- **Log keys**: `bobbin` "A bobbin wound"; `stop` "The draw stopped: {why}".

#### 4.2.3 `thorn` - Fever Thorn (Iraeth-Nai, 'the kindling tree')

- **Holds** 1 (reclined); **where** deck 2, the Warm Gallery; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the chair".
- **Header gauge** `temp` gauge "Fever" - her core temperature C (36-40) - a red band over 38.5; mark 38.0: the leaves fan.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `titre` | curve | Titre | pm:titre_curve(dose times, now): days 0-12, today marked | the peak day marked |
| held | `course` | readout | Course | doses given, the next dose, the peak day, press day? |  |
| held | `press` | meter | Press | on press days: plasma ml / 1.5 volumes |  |
| machine | `serum` | meter | Serum | stock.serum doses |  |
| machine | `antigen` | readout | Thorns | antigen per thorn; reaction lamp |  |
| hive | `heat` | meter | Fever heat | W sent to the Warm Gallery |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `flow` | Press flow | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | the root-press draws slower (press days) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `fan` | care | slot | Fan the canopy | occ, not fanned (else: "The canopy fans.") | the leaves fan cool air: target -0.5 C | - | - |
| `gall` | care | slot | Give a gall of ease | occ, temperature over 37.2 (else: "She is not feverish.") | an antipyretic sap: -1 C [cooldown 2 game hours] | - | - |
| `skip` | care | slot | Skip her dose | a dose is due within a game day (else: "No dose is due.") | her next dose is cancelled (the course waits 3 game days) | - | - |
| `latch` | sabotage | device | Latch the branch | not bound | st.latched | - | 1 |
| `pin` | sabotage | device | Drive the bone pin | latched (else: "Latch the branch first.") | st.pinned | - | 2 |
| `glyph` | sabotage | device | Turn the lock glyph | pinned, the lock not shut out (else: "Drive the pin first.") | the bind lock's input (3 rings) [arg: [g0, g1, g2]] | - | - |
| `drain` | sabotage | device | Drain the thorns | antigen in the thorns (else: "The thorns are empty.") | the antigen spoils: no doses until refilled | found +0.05 | - |
| `flood` | sabotage | device | Flood the column | a press is running (else: "No press is running.") | the session's serum to the drain - nothing to her | found +0.05 | - |
| `ret` | release | slot | Return the plasma | occ, plasma in the press > 1 ml (else: "Nothing to return.") | the press's plasma flows back into her (15 clock s) | - | - |
| `withdraw` | release | slot | Withdraw the line | occ, line in, nothing in the press (else: "Return the plasma first.") | line out | - | 1 |
| `free` | release | slot | Unbind her | line out (or no line today) (else: "Withdraw the line first.") | she is out; over 38.5 C the panel warns 'carry her' | freed +0.35 | - |
| `vials` | loot | device | Take serum vials | st.rack >= 1 (else: "No vials on the rack.") | up to 3 [gives `serum_vial`] | - | - |

- Sequence `bind` (sabotage, per device) "Bind the thorns":
  1. `latch`; done when latched
  2. `pin`; done when pinned
  3. `glyph`; done when st.bound
- Sequence `out` (release, per slot) "Free her":
  1. `ret`; done when nothing in the press; runs: 'returning'
  2. `withdraw`; done when line out
  3. `free`; done when she is out

- Lock `bind` (match, per device) "The bind glyph": 3 rings, 6 glyphs each; clue: the composite glyph cut into the trunk; right: st.bound: no doses until a Wright unbinds them (found +0.05); wrong: the pin springs back (noise 0.2); tries 3, then shut 30 s; input verb `glyph`.

- **Looks**: `ember` color "Root ember hue" (default #ff8a3a); `leaf` range "Leaf glow" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {ember: #ff8a3a, leaf: 0.5}; "Coal" {ember: #c04020, leaf: 0.3}.
- **Exposure** (`Kind.exposure` keys): `fever`, `plasma_ml`, `dose`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max((temp - 37.5)/1.0, press rate/hive's, a dose due within the hour).
- **Log keys**: `dose` "A dose for {name}"; `press` "Pressed: {n} doses"; `reaction` "A reaction: she is barred".

#### 4.2.4 `bellows` - Ichor Bellows (Uloura-Seth, 'the breathing sleeves')

- **Holds** 1 (lying); **where** deck 2, the Lower Ward; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the latches".
- **Header gauge** `ichor` gauge "Ichor" - s.ichor_ml this session (0-300).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `limbs` | bars | Sleeve pressure | four limb pressures 0-1 (left arm, right arm, left leg, right leg) |  |
| held | `bp` | gauge | Blood pressure | vit.bp systolic (70-160) | mark 95: the stop |
| held | `thirst` | meter | Thirst | her thirst | mark 0.7: the stop |
| held | `bladder` | meter | The bladder | s.bladder_ml in the circuit (0-120) |  |
| machine | `wave` | readout | Wave | the sleeves' wave rate (a minute) |  |
| machine | `flasks` | bars | Flasks | the crown of flasks, fill 0-1 each |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `press` | Pressure governor | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | the sleeves press lighter |
| `wave` | Sleeve wave rate | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | slower waves; the draw slows with them |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `retlast` | care | slot | Return the last draw | occ, bladder > 1 ml (else: "The bladder is empty.") | the bladder drains back into her (20 clock s) | - | - |
| `valve` | release | slot | Open the bleed valve | occ, valve shut (else: "The valve is open.") | the draw stops; the bladder starts to empty | - | - |
| `withdraw` | release | slot | Withdraw the line | bladder <= 1 ml (else: "Wait for the bladder to empty.") | line out | - | 1 |
| `free` | release | slot | Open the four limb latches | line out (else: "Withdraw the line first.") | she is out | freed +0.35 | 2 |
| `puncture` | sabotage | device | Puncture the ichor tank | stock.ichor > 0 (else: "The tank is dry.") | the hive loses 150 ml of ichor | noise 0.3 'hiss', found +0.05 | - |
| `backflush` | sabotage | device | Back-flush the pump | nobody's line in (empty, or withdrawn) (else: "Only with the line withdrawn.") | the pump runs backward: the flasks burst | +0.05, noise 0.7 | - |
| `vials` | loot | device | Take ichor vials | a flask full (else: "No flask is full.") | up to 2 [gives `ichor_vial`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `valve`; done when valve open
  2. *wait*; done when bladder <= 1 ml; runs: 'the bladder empties' (20 clock s, a gauge)
  3. `withdraw`; done when line out
  4. `free`; done when she is out

- **Looks**: `glow` color "Sleeve and flask glow" (default #7affb0).
- **Built-in presets**: "Hive" {glow: #7affb0}; "Bile" {glow: #c8e070}; "Glass" {glow: #a8f0e8}.
- **Exposure** (`Kind.exposure` keys): `plasma_ml`, `pressure`, `thirst`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(draw rate/hive's, press x wave).
- **Log keys**: `stop` "The sleeves stopped: {why}"; `flask` "A flask filled".

#### 4.2.5 `bloom` - Root Bloom (Oruiranx-Arath, 'the root of the hive')

- **Holds** 1 (lying); **where** deck 2, the Root Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the trough".
- **Header gauge** `phase` readout "Cycle" - s.phase: mobilising (day 1 or 2) / collecting (h of 4) / resting.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `mob` | curve | Mobilisation | pm:bloom_curve(tonic time, now) | now marked |
| held | `ache` | meter | Bone ache | s.ache 0-1 | marks: eased, the stop |
| held | `yield` | meter | Yield | s.yield 0-1 of a flask set |  |
| machine | `flasks` | bars | Flasks | five flasks, growth 0-1 each (ripe at 1) |  |
| machine | `plan` | readout | What grows next | the growth plan: 'next: a second Haem Orrery, west hall' |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `clamp` | Draw clamp | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | collection draws slower (end time kept) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ease` | care | slot | Ease the ache | occ, ache > 0.1 (else: "She feels no ache.") | analgesic vapour: ache -50% for 2 game hours [cooldown 2 game hours] | - | - |
| `cancel` | care | slot | Cancel the collection | occ, mobilising or collecting (else: "Nothing to cancel.") | the cycle is wasted; she is spared it (her session ends now) | - | - |
| `wither` | sabotage | device | Wither a flask | a flask growing (else: "No flask grows.") | that flask's growth -0.5 [arg: a flask index from the offered set] | found +0.03 | - |
| `chill` | sabotage | device | Chill the flasks | any flask growing (else: "Nothing to chill.") | every flask's bloom dies and the draw stops | found +0.05 | - |
| `ret` | release | slot | Return the circuit | occ, circuit > 1 ml (else: "The circuit is empty.") | it flows back into her (15 s) | - | - |
| `withdraw` | release | slot | Withdraw the lines | circuit <= 1 ml (else: "Return the circuit first.") | lines out | - | 1 |
| `free` | release | slot | Release her | lines out (else: "Withdraw the lines first.") | she is out | freed +0.35 | - |
| `flask` | loot | device | Take a ripe Bloom Flask | a ripe flask (else: "No flask is ripe.") | that flask [arg: a ripe flask index; gives `bloom_flask`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `ret`; done when circuit <= 1 ml; runs: 'returning'
  2. `withdraw`; done when lines out
  3. `free`; done when she is out

- **Looks**: `flask` color "Flask glow" (default #9fe0a0); `coral` color "Coral tint" (default #f0ece0).
- **Built-in presets**: "Hive" {flask: #9fe0a0, coral: #f0ece0}; "Blood-root" {flask: #e08080, coral: #f8e0d8}.
- **Exposure** (`Kind.exposure` keys): `plasma_ml`, `ache`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(draw rate/hive's, ache).
- **Log keys**: `ripe` "A flask ripened"; `grown` "Grown into {where}: {kind}"; `barred` "An ache under the ribs: she is barred".

#### 4.2.6 `orchard` - Replenishment Orchard (Kaeul-Nai, 'the refilling grove')

- **Holds** 6 (reclined; slotmap `ring6`); **where** deck 2, the Recovery Wing; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `bank` gauge "Haem bank" - stock.haem units - transfusions are drawn from what lies above the care reserve.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Couches | per couch: name, drip, hunger, thirst, temperature, plasma deficit | a ring of 6 |
| held | `drip` | meter | Drip | s.ml / s.cap (the cap 1.5 L) |  |
| held | `needs` | bars | Her needs | hunger, thirst, plasma deficit (0-1) |  |
| machine | `fruit` | bars | Fruit | gel, salt, water levels |  |
| machine | `trunk` | lamp | Trunk | the gel swell climbing |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `warm` | Couch warmth | slot | C | 36.6 | 36.9 | 0.1 | up only (cap 36.9) | her couch warms her toward this (never past 36.9) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `full` | care | slot | Open her drip to full | occ, under the cap, the hive holds spare gel (else: "The hive holds no spare gel.") | her drip runs at full: she refills faster | - | - |
| `transfuse` | care | slot | Return fluids | occ, her type known and matched in the bank, blood loss > 0.05 (else: "No matched haem above the reserve.") | a transfusion: never past her full volume | - | - |
| `close` | release | slot | Close the valve | occ, valve open | the drip stops | - | - |
| `easeout` | release | slot | Ease the line out | valve shut (else: "Close the valve first.") | the line seals | - | 1 |
| `free` | release | slot | Open the cuffs | line out (else: "Ease the line out first.") | she is out | freed +0.35 | - |
| `dripflask` | loot | device | Take a Drip Flask | st.rack >= 1 (else: "The rack is empty.") | food and water for a weak captive [gives `drip_flask`] | - | - |
| `salt` | loot | device | Take salt | spare salt above the reserve (else: "No spare salt.") | one [gives `salt`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `close`; done when valve shut
  2. `easeout`; done when line out
  3. `free`; done when she is out

- **Looks**: `fruit` color "Fruit glow" (default #d8c890); `veins` range "Trunk veins" (default 0.5, 0-1).
- **Built-in presets**: "Hive" {fruit: #d8c890, veins: 0.5}; "Moon" {fruit: #e8e8f8, veins: 0.3}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (a care kind: the gauge shows her needs instead).
- **Log keys**: `refilled` "{name} refilled"; `transfusion` "A unit returned to {name}".
- No player verb slows her recovery or keeps her longer; release is always offered.

#### 4.2.7 `arbour` - Mending Arbour (Thovaul-Ulm, 'the knitting lattice')

- **Holds** 2 (reclined (patient) / working at a station (healer); slotmap `pair`); **where** deck 2, the Recovery Wing (the Mending Row); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `knit` gauge "Knit" - the patient's worst break, knit 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Board and healer | slot 0 the patient, slot 1 the healer |  |
| held | `bones` | bones | Bone lantern | her bones: breaks bright with knit progress, wounds dark with infection | limbs and skull only: no outline, no torso |
| held | `skill` | meter | Healer's skill | study.medicine and her skill | slot 1 |
| machine | `fingers` | lamp | The fingers | idle / setting a break / dressing |  |
| machine | `cage` | meter | Cage | s.cage pressure 0-1 |  |
| held | `guide` | dial | Guide the set | two alignment rings (0-1 each) and the target window | live only while setting |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `cage` | Ease the cage | slot | x | 1 | 0.5 | 0.05 | down only (floor 0.5) | the cage holds lighter (never too light to hold the splint) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `guide` | care | slot | Guide the set | the fingers are setting her break (else: "Nothing is being set.") | two values line the rings up: within 0.1 of the break's line the pain spike halves; a poor line is merely no faster [arg: [a1, a2], each 0-1] | - | - |
| `draught` | care | slot | Ease her pain | occ, stolen medicine in stock (else: "The vaults hold nothing for pain.") | pain -50% for a game hour (one stolen medicine used) [cooldown 1 game hour] | - | - |
| `warm` | care | slot | Warm her | occ, under 36.9 C (else: "She is warm.") | the resin's warmth: toward 36.9 C | - | - |
| `bands` | release | slot | Loosen the bands | the patient held, bands tight | bands loose | - | - |
| `fingers` | release | slot | Lift the fingers clear | bands loose, no set in progress (else: "The fingers are setting: wait.") | the fingers lift | - | - |
| `free` | release | slot | Open the cage | fingers clear (patient) / always (healer) (else: "Lift the fingers first.") | she is out; the splint goes with her; an unknit limb is flagged 'escort her' | freed +0.35 | - |
| `splint` | loot | device | Take a splint | st.splints >= 1 (else: "No splints.") | one [gives `splint`] | - | - |
| `silk` | loot | device | Take dressings | st.dressings >= 1 (else: "No dressings.") | one [gives `clot_silk`] | - | - |

- Sequence `out` (release, per slot) "Free the patient" - the healer (slot 1): `free` alone:
  1. `bands`; done when bands loose
  2. `fingers`; done when fingers clear
  3. `free`; done when she is out

- Lock `set` (align, per slot) "Guide the set": 2 rings, 0-1 each; clue: the break's line, drawn on the bone lantern; right: the pain spike halves; wrong: no worse than unguided; tries 99, then shut 0 s; input verb `guide`.

- **Looks**: `resin` color "Resin glow" (default #ffbf50).
- **Built-in presets**: "Hive" {resin: #ffbf50}; "Honey" {resin: #e8a830}.
- **Exposure** (`Kind.exposure` keys): `pain`, `sed`, `pressure`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(cage pressure, sedation/0.3).
- **Log keys**: `set` "A break set ({quality})"; `knit` "{name}'s {part} knit to {pct}%".
- `guide` is the one dial-like care verb with a target: the shared maths scores the alignment the same in both languages, and the guard checks it never makes the spike larger than not guiding (monotone).

#### 4.2.8 `inmost` - Inmost Heart (Ithouveth-Ohm, 'the heart within the heart')

- **Holds** 1 (reclined); **where** deck 2, the middle of the Vital Column; **panel opens from** the railed landing console on deck 2 (and deck 3); **tabs** `held`, `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `flow` gauge "Flow" - line.flow 0-1 - a second needle: line.temper.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `beat` | wave | Her beat | her heart rate, shape 'beat' | the calm band 55-90 bpm marked |
| held | `temper` | readout | Temper | line.temper and what it does: 'Sentinels hear at x1.12', 'units decide every 1.6 s' |  |
| held | `session` | meter | Session | held time / 12 game hours | the handover mark |
| held | `speak` | phrases | Speak to her | breathe, hold, name, help |  |
| machine | `main` | flow | The heat main | engine halls -> heart -> each deck's processes, heat delivered on each edge |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `warm` | Warm the chamber | device | C | 36.6 | 36.9 | 0.1 | up only (cap 36.9) | the chamber warms her toward this |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `speak` | care | device | Speak to her | occ, in the world (else: "She is beyond your sight.") | the phrase's effect (2.14); her calm holds more easily, and so does the beat [arg: one of breathe, hold, name, help; cooldown 60 clock s; 6 a game hour] | - | - |
| `cock` | sabotage | device | Open the air cock | cock shut, not bled | the sap starts to froth | - | 1 |
| `closecock` | sabotage | device | Close the cock | the sap frothed (8 clock s) (else: "Wait for the sap to froth.") | flow 0.2 for two game hours: the processes cool (care never below its floor) | noise 0.3 'hiss', found +0.05 | - |
| `cut` | release | slot | Cut her down | occ | she is out; the heart stops: every unit freezes a few seconds, then the hive stumbles for a game hour | freed +0.35, a stopped heart +0.30 | 3 |
| `tap` | loot | device | Tap the conduit | not tapped this game day (else: "Tapped already today.") | a lumen cell [gives `lumen_cell`] | - | - |

- Sequence `bleed` (sabotage, per device) "Bleed the main":
  1. `cock`; done when cock open
  2. *wait*; done when the sap froths; runs: 8 clock s
  3. `closecock`; done when st.bled_until > now

- **Looks**: `artery` color "Artery glow" (default #7aff9a); `beat` range "Beat volume (what you hear)" (default 0.7, 0-1).
- **Built-in presets**: "Hive" {artery: #7aff9a, beat: 0.7}; "Deep" {artery: #4ac070, beat: 0.9}; "Quiet" {artery: #6ad08a, beat: 0.3}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): held time / 12 h.
- **Log keys**: `handover` "A handover: {name} in"; `flutter` "The beat fluttered: {why}"; `stopped` "The heart stopped".
- Not overloaded and not jammed: its only sabotage is the bleed; the plan cutting her down is a release (3 s hold), with its consequences shown before the hold starts.

#### 4.2.9 `lattice` - Reckoning Lattice (Kaeyrek-Tesh, 'the ring that counts')

- **Holds** 6 (seated; slotmap `ring6`); **where** deck 2, the Choir Crown (the Cognition Vault); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Lift every net".
- **Header gauge** `cons` gauge "Consensus" - st.consensus 0-1 - a second needle: study.reckon.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Thrones | per throne: name, contribution, strain, a falsifier's jitter | a ring of 6 |
| held | `headp` | meter | Head pain | her head pain | mark 0.4: she drops out |
| held | `energy` | meter | Energy | her energy | mark 0.15: she drops out |
| machine | `sum` | readout | The sum | st.sum in plain words: 'Next taking: Eastford, the mill road, two hours after dusk - 0.71' |  |
| tamper | `rings` | lock | Glyph rings | the false-sum lock |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `pause` | care | device | Pause the ring | running (else: "It is paused.") | every mind rests for a game hour | - | - |
| `lift` | care | slot | Lift her filaments | occ, filaments on (else: "Her filaments are off.") | she rests; her thread goes slack | - | - |
| `easeseat` | care | slot | Ease her seat | occ | she drops out gently: her session ends now | - | - |
| `housing` | sabotage | device | Open the housing | shut | st.housing open | - | 1 |
| `rings` | sabotage | device | Turn the glyph rings | housing open, the lock not shut out (else: "Open the housing first.") | the false-sum lock's input [arg: [g0, g1, g2]] | - | - |
| `closeh` | sabotage | device | Close the housing | the rings set right (else: "Set the rings first.") | the next mission miscalculates and fails (never turned on anyone else) | found +0.10 when it fails | - |
| `free` | release | slot | Open the cuffs | occ, filaments off (else: "Lift her filaments first.") | she is out | freed +0.35 | - |

- Sequence `false` (sabotage, per device) "Inject a false sum":
  1. `housing`; done when open
  2. `rings`; done when set right
  3. `closeh`; done when st.false_sum
- Sequence `out` (release, per slot) "Free her":
  1. `lift`; done when filaments off
  2. `free`; done when she is out

- Lock `false` (match, per device) "The falsifier's pattern": 3 glyph rings; clue: the jitter on the falsifying mind's thread (or the sphere's dead glyph when nobody falsifies); right: the sum is false; wrong: the rings slip back (noise 0.1); tries 3, then shut 30 s; input verb `rings`.

- **Looks**: `sphere` color "Sphere hue" (default #c0e8ff).
- **Built-in presets**: "Hive" {sphere: #c0e8ff}; "Gold" {sphere: #ffe0a0}.
- **Exposure** (`Kind.exposure` keys): `head`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(head pain/0.4, (1 - energy)/0.85).
- **Log keys**: `sum` "A sum: {words}"; `collusion` "The cross-check failed".
- 'Copy the sum' is the browser's own: a button by the sum pushes its words into the Journal (`game.journal`, as news is) - no server verb, nothing in the hive changes.

#### 4.2.10 `murmur` - Murmur Conduit (Arehhl-Iru, 'the soft throat')

- **Holds** 1 (seated); **where** deck 2, the Choir Crown; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `calm` bars "Calm" - line.calm per deck (3 bars).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `says` | readout | What she says | st.says: the script, or her own words of hope |  |
| held | `hoarse` | meter | Hoarseness | med.hoarse |  |
| machine | `veins` | flow | Speaking-veins | each hall's vein: calm there, cut or whole |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `water` | care | device | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `rest` | care | device | Rest her voice | occ, speaking (else: "She is silent.") | she rests a game hour | - | - |
| `cut` | sabotage | device | Cut a vein | a vein whole (else: "Every vein is cut.") | that hall hears nothing until mended [arg: a vein id from the offered set] | noise 0.2, found +0.03 | - |
| `cowl` | release | slot | Lift the cowl | occ, cowl down | the cowl lifts | - | - |
| `free` | release | slot | Open the cuffs | cowl up (else: "Lift the cowl first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `cowl`; done when cowl up
  2. `free`; done when she is out

- **Looks**: `vein` color "Vein glow" (default #c8d8ff).
- **Built-in presets**: "Hive" {vein: #c8d8ff}; "Rose" {vein: #ffc8d8}.
- **Exposure** (`Kind.exposure` keys): `hoarse`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hoarse rate / 0.06 (x0 resting).
- **Log keys**: `phrase` "Through the veins: '{words}'"; `hope` "Hope in the halls: {hall}".
- Decision (open in selection.md): the player does not speak through the Murmur. Its veins reach every holding hall, crowned workers' among them; raised hope there means more resistance, which the crowns answer with pain - a lever whose effect the boundary forbids. Her own voice stays the conduit's point.

### 4.3 Deck 3 (local -37): The Engine Deck, and the three kinds on every deck

#### 4.3.1 `galvanic` - Galvanic String (Khaessa-Iru, 'the strung')

- **Holds** 8 (seated; slotmap `series8`); **where** deck 3, the Coil Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Throw her bypass".
- **Header gauge** `power` gauge "Power" - the string's power against the hive's need (0-1) - pm:galvanic_power(cells) = 0.075 x closed cells x the weakest cell's quality.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | The string | per cell: name, quality, drain, brine, contact light, bridged | eight boxes in series |
| held | `drain` | meter | Her drain | s.drain 0-1 | marks 0.5 'tapers', 0.7 'shunts itself' |
| machine | `series` | series | Series | voltage V, current I (set by the weakest cell), each cell's share |  |
| machine | `pile` | meter | The pile | st.pile lumen charge 0-1 |  |
| machine | `trough` | gauge | Troughs | st.trough_c C (30-40) |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `warm` | Warm the troughs | device | C | 34 | 38 | 0.5 | up only (cap 38) | warmer brine-gel troughs (capped) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cover` | care | slot | Open the bypass cover | occ, not bridged (else: "Her cell is bridged.") | the cover swings up | - | 1 |
| `lay` | care | slot | Lay metal across the bypass | cover open (else: "Open the cover first.") | the metal stays in the bypass [needs: a metal item or a chitin_plate (used up)] | - | - |
| `closec` | care | slot | Close the cover | metal laid (else: "Lay metal across first.") | she is bridged: no longer drawn on, the string stays closed - no alarm | - | - |
| `lift` | release | slot | Lift her hands | bridged (else: "Bridge her cell first.") | her hands out of the troughs | - | - |
| `free` | release | slot | Unstrap her | hands lifted (else: "Lift her hands first.") | she is out | freed +0.35 | - |
| `open` | sabotage | device | Open the string | the string closed (else: "The string is open.") | the knife-switch: all eight stop; the pile spends itself into its own rod; power falls | +0.05, noise 0.6 'clack' | - |
| `tap` | loot | device | Tap the pile | st.pile >= 0.25 (else: "The pile is low.") | a lumen cell (the pile -0.25); the draw on the women never rises [gives `lumen_cell`] | - | - |

- Sequence `bridge` (care, per slot) "Bridge her cell":
  1. `cover`; done when cover open
  2. `lay`; done when metal laid
  3. `closec`; done when s.bridged
- Sequence `out` (release, per slot) "Free her":
  1. *bridge*; done when s.bridged
  2. `lift`; done when hands lifted
  3. `free`; done when she is out

- **Looks**: `cable` color "Cable glow" (default #80ffb0); `arc` color "Arc colour" (default #a0ffd0).
- **Built-in presets**: "Hive" {cable: #80ffb0, arc: #a0ffd0}; "Violet" {cable: #b090ff, arc: #d0b0ff}.
- **Exposure** (`Kind.exposure` keys): `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): her drain rate (0 bridged).
- **Log keys**: `open` "Cell {n} opened: the string dropped"; `shunt` "{name}'s cell shunted itself"; `share` "They share the load".

#### 4.3.2 `stepmill` - Endless Stair (Voira-Esk, 'the climb without end')

- **Holds** 6 (walking; slotmap `row6`); **where** deck 3, the Mill Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her stall".
- **Header gauge** `torque` gauge "Torque" - line.torque 0-1 - mark 0.3: belts stop below.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Stalls | per stall: name, energy, strain, crown grip | a row of 6 |
| held | `strain` | meter | Strain | med.strain | mark 0.55: her shift ends |
| machine | `map` | flow | Torque map | what each deck's machines get: belts, the Carousel, the Ring, the Lavage floor, the Spark belt |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `drum` | Drum speed | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | a slower climb for every stall |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `stopstall` | care | slot | Stop her stall | occ, climbing (else: "Her stall is still.") | she stands on a still step | - | - |
| `jam` | sabotage | device | Jam the drum | turning (else: "The drum is jammed.") | it brakes smoothly to a stop (nobody stumbles) | +0.10, noise 0.7 | - |
| `crown` | release | slot | Prise the crown off | her stall still, crowned (else: "Stop her stall first.") | the crown comes off inert: yours [item: thrall_crown] | - | 2 |
| `free` | release | slot | Open the stall | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `stopstall`; done when her stall still
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `drum` color "Drum light" (default #a8ffc0).
- **Built-in presets**: "Hive" {drum: #a8ffc0}; "Forge" {drum: #ffb070}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): drum x (strain rate), x0 her stall still.
- **Log keys**: `cascade` "Torque {t}: {what} stopped"; `slump` "{name} slumped: her stall stopped".
- The jam is allowed with climbers on it: it is a stop that brakes smoothly, and her end time (the session clock) does not move.

#### 4.3.3 `galley` - Galley (Kaeirax-Rau, 'the rowing dark')

- **Holds** 8 (working at a station; slotmap `rows2x4`); **where** deck 3, the Galley Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her loops".
- **Header gauge** `sap` gauge "Sap" - line.sap 0-1 - marks 0.5 'doors hold', 0.25 'doors can be forced'.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Benches | per oar: name, energy, strain, crown grip | two rows of 4 |
| held | `strain` | meter | Strain | med.strain | mark 0.55: her shift ends |
| machine | `stroke` | readout | Stroke | the stroke rate and its source (the Lung's rhythm) |  |
| machine | `main` | flow | The sap main | what it holds: seal-doors, grille lifts, irises |  |
| tamper | `valve` | meter | Relief valve | st.valve 0-1 open; the hiss |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `stroke` | Stroke rate | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | a slower stroke for every bench |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `ship` | care | slot | Ship her oar | occ, rowing (else: "Her oar is shipped.") | she rests | - | - |
| `crack` | sabotage | device | Crack the relief valve | shut | st.valve = 0.25: a hiss | - | - |
| `openv` | sabotage | device | Open it fully | cracked and the hiss steady (6 clock s) (else: "Wait for the hiss to steady.") | sap 0.2 while it stays open: the seal-doors can be forced | noise 0.5 'hiss'; found when sap stays under 0.25 (+0.10) | 1 |
| `uncouple` | sabotage | device | Uncouple the crank | coupled (else: "The crank is free.") | the oars swing free and stop | noise 0.4 | - |
| `crown` | release | slot | Prise the crown off | her oar shipped, crowned (else: "Ship her oar first.") | the crown comes off inert: yours [item: thrall_crown] | - | 2 |
| `free` | release | slot | Slip the loops | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |

- Sequence `relief` (sabotage, per device) "Open the relief valve":
  1. `crack`; done when valve 0.25
  2. *wait*; done when the hiss steadies; runs: 6 clock s
  3. `openv`; done when valve 1.0
- Sequence `out` (release, per slot) "Free her":
  1. `ship`; done when oar shipped
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `drum` color "Drum glow" (default #ff9a6a); `sap` color "Sap hue" (default #ffc040).
- **Built-in presets**: "Hive" {drum: #ff9a6a, sap: #ffc040}; "Dark" {drum: #803020, sap: #c08020}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): stroke x strain rate, x0 shipped.
- **Log keys**: `slack` "Sap {s}: the doors go slack"; `unship` "{name}'s oar unshipped itself".

#### 4.3.4 `yoke` - Twin Yoke (Eshoul-Kael, 'the two who lift')

- **Holds** 2 (standing; slotmap `pair`); **where** deck 3, the Well Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `cistern` gauge "Cisterns" - line.water 0-1 - mark 0.4: the drinking reserve (no shortfall reaches it).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | The pair | each: name, energy, strain, fear, who carries | two ends of the beam |
| held | `bond` | meter | Their bond | the bond between them 0-1 (kin, a friend from her town) |  |
| machine | `stroke` | readout | Stroke | strokes a minute; the beam level or rocking |  |
| machine | `check` | lamp | Check valve | sound / fouled |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `bias` | Ease the bias | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | a lighter beam for both |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `level` | care | device | Lock the beam level | rocking (else: "The beam is level.") | both rest | - | - |
| `drink` | care | slot | Draw water for her | occ | thirst -0.4 [cooldown 15 clock min] | - | - |
| `foul` | sabotage | device | Foul the check valve | sound (else: "It is fouled.") | the pump lifts nothing; the reserve stays | found +0.05 | - |
| `free` | release | slot | Unyoke her | occ, the beam level (else: "Lock the beam level first: the other must never carry alone.") | she steps out | freed +0.35 | - |
| `both` | release | device | Release both | the beam level, both held (else: "Lock the beam level first.") | both step out | +0.45 | 3 |

- Sequence `out` (release, per slot) "Unyoke her":
  1. `level`; done when the beam level
  2. `free`; done when she is out

- **Looks**: `cistern` color "Cistern glow" (default #80e0c0).
- **Built-in presets**: "Hive" {cistern: #80e0c0}; "Deep" {cistern: #4090a0}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): bias x stroke rate, x0 level.
- **Log keys**: `carry` "{name} carries for both"; `defy` "They stopped together"; `parted` "A pair parted for defiance".

#### 4.3.5 `palate` - Palate (Ulehhssa-Oss, 'the tasting fold')

- **Holds** 1 (reclined); **where** deck 3, the Gut Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `gelq` gauge "Gel quality" - stock gel_q 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `nausea` | meter | Nausea | her nausea | mark 0.4: the cup withdraws |
| held | `hunger` | meter | Hunger | her hunger |  |
| held | `recipe` | readout | The recipe | flavour notes the hive is learning |  |
| machine | `home` | list | Home flavours | per town: how near the gel tastes of it |  |
| machine | `queue` | readout | Batches | the batch queue; the gut's fill; salt crust |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cup` | care | device | Withdraw the cup | the cup at her lips (else: "The cup is withdrawn.") | it stays withdrawn this session | - | - |
| `rinse` | care | device | Rinse | occ | water: thirst -0.3, nausea -0.1 [cooldown 15 clock min] | - | - |
| `feed` | care | device | Feed the gut | the player carries food (else: "You carry no food.") | your food goes in: better gel for every captive (gel quality up) [arg: a food item key from the offered set] | - | - |
| `crop` | sabotage | device | Close the crop valve | open | st.crop shut | - | 1 |
| `valves` | sabotage | device | Turn the crop's valves | crop shut, the lock not shut out (else: "Close the crop valve first.") | the sour lock's input (3 valves in order) [arg: an order of 3] | - | - |
| `lift` | release | slot | Lift the cup | occ, cup at her lips | the cup swings away | - | - |
| `free` | release | slot | Open the cuffs | cup away (else: "Lift the cup first.") | she is out | freed +0.35 | - |
| `gel` | loot | device | Draw a portion of gel | spare gel above the care reserve (else: "No spare gel.") | one [gives `hollow_gel`] | - | - |
| `homegel` | loot | device | Draw a Gel of her town | the gut makes her town's flavour (else: "It makes no home flavour.") | proof to her family that she lives [gives `home_gel`] | - | - |
| `salt` | loot | device | Take salt | spare salt (else: "No spare salt.") | one [gives `salt`] | - | - |

- Sequence `sour` (sabotage, per device) "Sour the homecoming":
  1. `crop`; done when crop shut
  2. `valves`; done when st.soured
- Sequence `out` (release, per slot) "Free her":
  1. `lift`; done when cup away
  2. `free`; done when she is out

- Lock `sour` (order, per device) "The crop's valves": 3 valves; clue: the order of the crop's glyph pulses; right: st.soured: the home flavour and its hush stop; nutrition unchanged (found +0.05); wrong: the crop gurgles (noise 0.1); tries 3, then shut 30 s; input verb `valves`.

- **Looks**: `gut` color "Gut glow" (default #a8e070).
- **Built-in presets**: "Hive" {gut: #a8e070}; "Amber" {gut: #e0c070}.
- **Exposure** (`Kind.exposure` keys): `nausea`, `hush`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(nausea/0.4, home hush rate).
- **Log keys**: `batch` "A batch tasted: {notes}"; `refused` "{name} refused the cup"; `home` "It tastes of {town}".
- Not overloaded: the gut makes the herd's food.

#### 4.3.6 `somnarium` - Somnarium (Morahnn-Ithe, 'the shut eye')

- **Holds** 4 (lying; slotmap `row4`); **where** deck 3, the Night Ward; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `shift` readout "Shift clock" - hive.shift: which shift works, the next change.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Beds | per bed: name, sleep stage, energy, strain | a row of 4 |
| held | `stage` | spark | Sleep | her sleep stage (0 awake .. 3 deep), 60 samples |  |
| machine | `canopy` | lamp | Canopy | its pulse (slow, at sleep rhythm) |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `dim` | Dim the canopy | device | x | 1 | 0.1 | 0.1 | down only (floor 0.1) | the filaments glow dimmer |
| `warm` | Warmth | device | C | 36.6 | 36.9 | 0.1 | up only (cap 36.9) | warmer beds |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `cutclock` | sabotage | device | Cut the shift clock | the clock runs (else: "It is cut.") | staffing falls back to orders only (her own wake time stands) | found +0.05 | - |
| `wake` | release | slot | Wake her gently | occ, asleep (else: "She is awake.") | she wakes over 20 clock s | - | - |
| `free` | release | slot | Lift the bands | awake (else: "Wake her first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `wake`; done when awake; runs: 'waking' (20 clock s)
  2. `free`; done when she is out

- **Looks**: `canopy` color "Canopy colour" (default #90a8ff).
- **Built-in presets**: "Hive" {canopy: #90a8ff}; "Moon" {canopy: #d0d8f0}; "Ember" {canopy: #ffb080}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (a care kind).
- **Log keys**: `shift` "Shift {n} woke"; `woken` "{name} woken".

#### 4.3.7 `mindseye` - Mind's-Eye Lathe (Vesisk-Ithe, 'the slate that imagines for us')

- **Holds** 1 (reclined); **where** deck 3, the Wrights' Studio; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `design` gauge "Design" - st.design 0-1 (1.0 a design).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `headp` | meter | Head pain | her head pain | mark: the stop |
| held | `slab` | readout | On the slab | the design in progress: 'an upgrade for Clot Spinneret 2: its spindle bearings' |  |
| machine | `queue` | list | Growth queue | kind and alcove per planned growth |  |
| machine | `carries` | list | Her designs | devices that carry designs from her |  |
| machine | `tools` | readout | Reference shelf | stolen tools and their wear |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | device | Let her rest | occ, working (else: "She is resting.") | the slab dims for a game hour | - | - |
| `smear` | sabotage | device | Smear the slate | st.design > 0 (else: "Nothing on the slate.") | the design is lost | found +0.05 | - |
| `whiskers` | release | slot | Lift the whiskers | occ, whiskers on | they lift from her temples | - | - |
| `free` | release | slot | Open the cuffs | whiskers off (else: "Lift the whiskers first.") | she is out | freed +0.35 | - |
| `slate` | loot | device | Take a Design Slate | st.slates >= 1 (else: "No finished slate.") | the hive's plan of its halls [gives `design_slate`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `whiskers`; done when off
  2. `free`; done when she is out

- **Looks**: `slate` color "Slate glow" (default #e0f0ff).
- **Built-in presets**: "Hive" {slate: #e0f0ff}; "Chalk" {slate: #f0ece0}.
- **Exposure** (`Kind.exposure` keys): `head`, `held_s`. **Load on her** (the `toll` gauge, shared maths): head pain rate (0 resting).
- **Log keys**: `design` "A design: {what}"; `flaw` "A plan finished".

#### 4.3.8 `mirrorhands` - Mirror Hands (Thaesk-Venn, 'the kept hands')

- **Holds** 1 (working at a station); **where** deck 3, the Atelier of Hands; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `fid` gauge "Fidelity" - s.fidelity 0-1 (1 - 0.8 x her will to spoil).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hand` | meter | Hand strain | her hand strain | mark: the stop |
| held | `taken` | readout | Taken from her | skills and how much of each |  |
| machine | `library` | bars | Library | hands[skill] levels |  |
| machine | `looms` | list | Used by | the looms using her patterns |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | device | Rest her hands | occ, working (else: "Her hands rest.") | a game hour's rest | - | - |
| `warm` | care | device | Warm the sleeves | not warmed (else: "The sleeves are warm.") | warmer sleeves (ease the strain) | - | - |
| `scramble` | sabotage | device | Scramble the spool | anything taken this game hour (else: "Nothing new on the spool.") | the last game hour's pattern is lost | found +0.05 | - |
| `sleeves` | release | slot | Draw the sleeves back | occ, sleeves on | her forearms free | - | - |
| `free` | release | slot | Free her | sleeves back (else: "Draw the sleeves back first.") | she is out | freed +0.35 | - |
| `spool` | loot | device | Take a Hand-Pattern Spool | st.spools >= 1 (else: "No spool.") | a valuable spool [gives `hand_spool`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `sleeves`; done when back
  2. `free`; done when she is out

- **Looks**: `sleeve` color "Sleeve glow" (default #c0f0ff).
- **Built-in presets**: "Hive" {sleeve: #c0f0ff}; "Pearl" {sleeve: #f0e8f8}.
- **Exposure** (`Kind.exposure` keys): `hand`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hand strain rate (0 resting).
- **Log keys**: `pattern` "Taken: {skill}"; `spoiled` "A spoiled pattern".

#### 4.3.9 `throatway` - Throatways (Kheissa-Tesh, 'the swallowing ways')

- **Holds** 1 (curled); **where** every deck: the Spine and each station; **panel opens from** the switchboard at every station; **tabs** `board`, `held`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `pneuma` gauge "Pressure" - line.pneuma 0-1 - mark 0.3: capsules coast below.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| board | `map` | map | Switchboard | decks stacked, tubes, stations, capsules as moving lights (amber a captive: who; green goods) | hover or keyboard-select a capsule: who or what |
| board | `goods` | tray | Docked goods | the goods capsule at this station: its items | row button: Take |
| held | `capsule` | readout | The docked capsule | sealed / equalising / open; who; fresh air |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `reroute` | release | device | Reroute her capsule | a captive's capsule in flight or waiting (else: "No captive in the tubes.") | her capsule goes to the Surface Lock or here and opens (an unordered arrival draws a Sentinel in 20 s) [arg: [capsule id from the offered set, 'lock' or 'here']] | freed +0.35 when it opens | - |
| `equalise` | release | slot | Equalise the capsule | a captive docked here (else: "No capsule is docked.") | it hisses open-ready (5 clock s) | - | - |
| `free` | release | slot | Split the seam | equalised (else: "Equalise it first.") | she climbs out | freed +0.35 | - |
| `bleed` | sabotage | device | Bleed the line | pressure > 0.3 (else: "The line is down.") | every capsule coasts to its nearest station and opens | +0.10 (the hive feels its capsules stop) | - |
| `wheels` | sabotage | device | Turn the valve wheels | the lock not shut out | the lockout lock's input (3 wheels in order) [arg: an order of 3] | - | - |
| `goods` | loot | device | Take from the goods capsule | a goods capsule docked here (else: "No goods capsule here.") | an item from it (gems, parts, vials) [arg: an item index from the offered set; gives `(stolen items)`] | found +0.05 | - |

- Sequence `out` (release, per slot) "Let her out":
  1. `equalise`; done when equalised; runs: 5 clock s
  2. `free`; done when she is out

- Lock `lockout` (order, per device) "Lock out the station": 3 valve wheels; clue: the order of the glyphs over the iris; right: it refuses the hive's capsules for two game hours (trips not yet launched only; found +0.05); wrong: the wheels jam a moment (noise 0.2); tries 3, then shut 30 s; input verb `wheels`.

- **Looks**: `tube` color "Tube and iris glow" (default #ffd890).
- **Built-in presets**: "Hive" {tube: #ffd890}; "Bile" {tube: #d0f080}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (her trip is seconds; the panel shows her air).
- **Log keys**: `trip` "A capsule: {from} to {to}"; `coast` "Pressure low: capsules coast".
- Decision (open in selection.md): the player does not ride capsules in this design - a moving player inside a capsule is a new kind of hold for the player's body and a fast-travel exploit; reroute and vent are the rescue tools.
- A lockout affects trips not yet launched: no capsule already carrying someone is sent the long way round.
- Overload here needs the station empty in the strict sense: no capsule docked and none in flight bound for it.

#### 4.3.10 `vigil` - Vigil Lantern (Ithirn-Esk, 'the lamp that sees')

- **Holds** 1 (standing); **where** every deck: the Long Throats, junctions, the gate and the pad; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `light` gauge "Her light" - st.light 6-14 - and a lamp: sending / averted / blind / hooded / looped.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `flicker` | spark | Flicker | her light, 60 samples |  |
| held | `sees` | list | What she sees | who and what, with distances |  |
| held | `eye` | meter | Eye strain | s.eye | mark 0.6: her light goes dark |
| held | `energy` | meter | Energy | her energy | mark 0.15 |
| machine | `reports` | log | Her reports | each report and which Sentinel it sent |  |
| tamper | `pulse` | lamp | Junction ring | the loop lock's clue (a pulsing ring) |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `perch` | care | slot | Lower the perch | occ, perch up (else: "She is seated.") | she sits | - | - |
| `vent` | care | slot | Open the warm vent | occ, vent shut (else: "The vent is open.") | warm air at her feet | - | - |
| `water` | care | slot | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `hood` | care | slot | Hood her eyes | occ, not hooded (else: "Her eyes are hooded.") | she rests and reports nothing; the hive notices a blank eye only after a while | - | - |
| `shade` | sabotage | device | Lower the shade | shade up (else: "The shade is down.") | her light is hidden: the corridor darkens | found +0.03 | - |
| `junction` | sabotage | device | Open the junction | shut | the junction box open | - | 2 |
| `catch` | sabotage | device | Catch the frame | junction open, the lock not shut out (else: "Open the junction first.") | the timing lock's input | - | - |
| `seal` | sabotage | device | Seal the junction | the frame caught (else: "Catch the frame first.") | two game hours of a still picture of the empty hall | found +0.05 | - |
| `blind` | sabotage | device | Blind the relay | the stalk whole (else: "The relay is cut.") | the stalk is cut: noticed at once | +0.10 'blind' at the place | - |
| `seal1` | release | slot | Break the first seal | occ |  | - | 1 |
| `seal2` | release | slot | Break the second seal | seal 1 broken |  | - | 1 |
| `free` | release | slot | Open the glass | seal 2 broken (else: "Break the seals first.") | she steps out; the lantern goes dark (the next unit to pass notices) | freed +0.35 | 1 |
| `cell` | loot | device | Take the charge | her charge full (else: "Her charge is not full.") | a lumen cell [gives `lumen_cell`] | - | - |

- Sequence `loop` (sabotage, per device) "Loop the frame":
  1. `junction`; done when open
  2. `catch`; done when caught
  3. `seal`; done when st.loop_until > now
- Sequence `out` (release, per slot) "Free her":
  1. `seal1`; done when broken
  2. `seal2`; done when broken
  3. `free`; done when she is out

- Lock `loop` (timing, per device) "Catch the frame": a ring pulsing, period 2.4 s; clue: press at its dimmest; right: the frame is caught; wrong: the picture jumps (noise 0.1); tries 3, then shut 30 s; input verb `catch`.

- **Looks**: `glass` swatch "Glass tint" (default #1e4a32, 6 swatches; never her light level).
- **Built-in presets**: "Hive" {glass: #1e4a32}; "Smoke" {glass: #2a2a2a}; "Amber" {glass: #4a3a18}.
- **Exposure** (`Kind.exposure` keys): `eye`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): max(eye rate, energy drain) (0 hooded).
- **Log keys**: `seen` "Seen: {who} at {place}"; `sent` "Sentinel {unit} sent"; `averted` "She looked away".

#### 4.3.11 `ganglion` - Ganglion (Sseitesh-Esk, 'where the will passes')

- **Holds** 1 (seated); **where** every deck: a relay niche on each column landing; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `nerve` gauge "Nerve" - line.nerve on this deck 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `feeling` | lamp | The knot | her feeling as its colour: white fear, red-violet anger, green calm |  |
| held | `fid` | meter | Fidelity | s.fidelity |  |
| held | `strain` | meter | Nerve strain | s.nerve | mark 0.6: rotation |
| held | `taps` | phrases | Tap a pattern | hope, together, wait |  |
| machine | `map` | map | The nerve | decks and the trunk, sparks labelled with the orders they carry |  |
| machine | `crowned` | list | Crowned on this deck | name, device, grip |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `damp` | Damp the crown | device | x | 0 | 1 | 0.1 | up only (cap 1) | less strain for her, less fidelity for the hive |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `shunt` | care | slot | Shunt the junction | occ, not shunted (else: "It is shunted.") | the signal routes round her with loss: she rests | - | - |
| `tap` | care | slot | Tap a pattern on her palm plate | occ, in the world (else: "She is beyond your sight.") | she feels it - hope - and may pass it on along the trunk [arg: one of hope, together, wait; cooldown 60 clock s] | - | - |
| `cap` | sabotage | device | Unscrew the cap | the player carries a metal tool (else: "You need a metal tool.") | the cap off; the plates go dark (2 clock s) [needs: a metal tool] | - | 2 |
| `rod` | sabotage | device | Touch the rod to the core | cap off and the plates dark (else: "Wait for the plates to go dark.") | the deck's nerve is silent for a game hour: its crowns slack, nothing restarts by order [needs: a metal tool] | +0.15 (every crown on the deck slackens) | 3 |
| `filaments` | release | slot | Lift the filaments | shunted (else: "Shunt the junction first.") | the filaments lift | - | - |
| `free` | release | slot | Free her palms | filaments off (else: "Lift the filaments first.") | she is out | freed +0.35 | - |

- Sequence `ground` (sabotage, per device) "Ground the knot":
  1. `cap`; done when cap off
  2. *wait*; done when the plates dark; runs: 2 clock s
  3. `rod`; done when st.silent_until > now
- Sequence `out` (release, per slot) "Free her":
  1. `shunt`; done when shunted
  2. `filaments`; done when off
  3. `free`; done when she is out

- **Looks**: `glow` color "Nerve glow hue" (default #e8f0ff).
- **Built-in presets**: "Hive" {glow: #e8f0ff}; "Ice" {glow: #b0e0ff}.
- **Exposure** (`Kind.exposure` keys): `nerve`, `head`, `held_s`. **Load on her** (the `toll` gauge, shared maths): nerve strain rate x (1 - damp) (0 shunted).
- **Log keys**: `order` "An order passed: {words}"; `scream` "A relay screamed"; `tap` "A pattern passed along the trunk".
- Grounding runs through the knot's own rod: the plates go dark first (the step waits for it), never through her.

### 4.4 The fourteen existing kinds

#### 4.4.1 `berth` - Transport Rack

- **Holds** 1 (supine (berth)); **where** the racks (v1) / beside the Shelf Wards (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `stasis` readout "Stasis" - held still since (game hours); the mist on / off (power 0.15 / 0.2).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `frozen` | note | Held still | her body as it was when the mist rose (the vitals block greys) |  |
| held | `fog` | meter | Lid fog | st.fog 0-1 |  |
| machine | `field` | lamp | Mist | on / off; the rack's power draw |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `wake` | release | slot | Wake her gently | occ, in stasis (else: "She is awake.") | the mist thins: she wakes over 20 clock s | - | - |
| `free` | release | slot | Open the pod | occ (awake, or the plain way) | she is out | freed +0.35 | - |
| `drain` | sabotage | device | Drain the pod's charge | empty (else: "Someone is in it.") | the mist cannot rise in it until a Wright recharges it: the hive cannot park anyone here | found +0.03 | - |

- Sequence `out` (release, per slot) "Let her out" - `free` is offered at any time too: opened asleep she wakes inside it, as today:
  1. `wake`; done when awake; runs: 'waking' (20 clock s)
  2. `free`; done when she is out

- **Looks**: `fog` range "Lid fog" (default 0.6, 0-1 step 0.05 (existing)); `glow` color "Underside glow" (default #5dff8a, existing).
- **Built-in presets**: "Hive" {fog: 0.6, glow: #5dff8a}; "Clear lid" {fog: 0.1, glow: #5dff8a}; "Frost" {fog: 0.9, glow: #b0e0ff}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 (a care kind).
- **Log keys**: `wake` "{name} woke in the pod".

#### 4.4.2 `frame` - Harvest Frame

- **Holds** 1 (upright (frame)); **where** the hall (v1) / the Sanguine Hall (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring the clamps".
- **Header gauge** `draw` gauge "Draw" - ml a game hour (0-300) - mark 250: the hive's rate (x1.2 in a harvest hive).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `deficit` | meter | Plasma deficit | vit.deficit | mark 0.55: the Cantor's rotation |
| held | `gland` | meter | The gland | s.fill ml of her blood in it (0-350) |  |
| held | `session` | meter | Session | ml / 800 |  |
| machine | `gem` | meter | Gem | st.gem 0-1 and st.gk |  |
| machine | `flow` | meter | Flow | st.flow |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pumps` | Ease the pumps | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | the draw slows (end time kept) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `halt` | sabotage | device | Halt the draw | drawing (else: "The draw is stopped.") | the pumps stop; a Wright restarts it | +0.05 (existing) | - |
| `rinse` | care | slot | Rinse the gland back | halted, the gland holds > 1 ml (else: "Halt the draw first.") | the gland's blood flows back into her (15 clock s) | - | - |
| `free` | release | slot | Unclamp her | halted and the gland <= 1 ml (or nobody drawing) (else: "Rinse the gland back first.") | she is out | freed +0.35 | - |
| `choke` | sabotage | device | Choke the gland | nobody drawing (empty, or halted and rinsed) (else: "Halt and rinse first.") | no gem grows until a Wright clears it | found +0.05 | - |
| `gem` | loot | device | Prise the half-grown gem | st.gem >= 0.5 (else: "Nothing to prise.") | its gem; the gland starts again [gives `gem_*`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Unclamp her":
  1. `halt`; done when st.on is False
  2. `rinse`; done when the gland <= 1 ml; runs: 'rinsing'
  3. `free`; done when she is out

- **Looks**: `glow` color "Gland glow" (default #5dff8a, existing).
- **Built-in presets**: "Hive" {glow: #5dff8a}; "Amber" {glow: #ffbf50}.
- **Exposure** (`Kind.exposure` keys): `draw_ml`, `held_s`. **Load on her** (the `toll` gauge, shared maths): draw ml/h / 250 (0 halted).
- **Log keys**: `gem` "A gem: {k}"; `faint` "{name} fainted"; `halted` "The draw halted".
- v2 change (the RX rule): every way out returns the gland's blood to her; today a free leaves it in the gland.

#### 4.4.3 `cocoon` - Lithic Cocoon

- **Holds** 1 (sealed (cocoon)); **where** the gallery (v1) / Deep Rock (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `grow` gauge "Geodes" - st.grow 0-1 (st.cr crystal clusters).

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `bone` | gauge | Bone | med.bone (0.6-1.0) | marks 0.72 the rotation, 0.6 the floor |
| held | `nausea` | meter | Nausea | her nausea (the leach's) |  |
| machine | `resin` | lamp | Resin | sealed / scored |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `leach` | Slow the leach | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | bone leached x leach; the geodes grow slower |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `water` | care | slot | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `score` | release | slot | Score the shell | occ, not scored | the shell scored round her | - | 2 |
| `free` | release | slot | Prise the shell open | scored (else: "Score the shell first.") | she is out; ripe geodes fall at the stand | freed +0.35 | 3 |
| `sour` | sabotage | device | Sour the resin | empty (else: "Someone is in it.") | this shell grows nothing until re-poured | found +0.03 | - |
| `geode` | loot | device | Break off a ripe geode | st.grow >= 0.95 (else: "Nothing is ripe.") | one gem; growth -0.25 [gives `gem_*`] | found +0.03 | - |

- Sequence `out` (release, per slot) "Cut her out":
  1. `score`; done when scored
  2. `free`; done when she is out

- **Looks**: `amber` color "Resin hue" (default #e8a040).
- **Built-in presets**: "Hive" {amber: #e8a040}; "Honey" {amber: #f0c060}.
- **Exposure** (`Kind.exposure` keys): `bone`, `nausea`, `held_s`. **Load on her** (the `toll` gauge, shared maths): leach x bone rate / 0.03.
- **Log keys**: `crack` "A shell cracked: {n} geodes".
- No overload: it holds without power (the resin).

#### 4.4.4 `cradle` - Hush Cradle

- **Holds** 1 (curled (cradle)); **where** the cradles (v1) / the Recovery Wing (v2); **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** a care kind (nothing here takes from the herd; never overloaded).
- **Header gauge** `hush` gauge "Hush" - med.hush 0-1 - mark 0.35: 'rested' needs it.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `sed` | meter | Sedation | her sedation |  |
| held | `rested` | readout | When she is moved on | the Cantor's rested test: plasma, bone, strain, hoarse, hush - each met or not |  |
| held | `mend` | readout | Mending | the parts mending |  |
| machine | `vapour` | lamp | Vapour | on / off (power 0.1) / purged for her |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `purge` | care | slot | Purge the vapour | occ, vapour on (else: "Her air is clean.") | clean air for her stay: sedation fades, no hush gained; mending goes on at half | - | - |
| `free` | release | slot | Cut her down | occ | she is out (sedation lingers 60-120 s unless purged first) | freed +0.35 | - |
| `resin` | loot | device | Scrape hush resin | st.resin >= 1 (else: "No resin yet.") | the condensate [gives `hush_resin`] | - | - |

- Sequence `out` (release, per slot) "Bring her down" - `free` alone is offered too:
  1. `purge`; done when purged and sedation under 0.3; runs: 'clearing'
  2. `free`; done when she is out

- **Looks**: `glow` color "Chrysalis glow" (default #b388ff).
- **Built-in presets**: "Hive" {glow: #b388ff}; "Pale" {glow: #e0d0ff}.
- **Exposure** (`Kind.exposure` keys): `hush`, `sed`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hush rate (0 purged).
- **Log keys**: `woke` "{name} stirred".
- Purging must not lengthen her stay: the hive's 'rested' test waives its hush mark for a woman whose vapour was purged (today `cantor._stock` needs hush >= 0.35 to move her on - an interface to ECONOMY & MINDS, section 8).

#### 4.4.5 `loom` - Labor Loom

- **Holds** 1 (seated (loom), crowned); **where** the Loom Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her sleeves".
- **Header gauge** `parts` gauge "Parts" - her part progress 0-1; st.tray.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `strain` | meter | Strain | med.strain | mark 0.85: rotation |
| held | `energy` | meter | Energy | her energy |  |
| held | `grip` | meter | Crown grip | the crown's grip (nerve, power, reach) |  |
| machine | `tray` | tray | Tray | st.tray parts |  |
| machine | `pattern` | readout | Pattern | the Mirror Hands pattern in use |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pace` | Slow the shuttle | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | slower hands: strain rises slower |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | slot | Rest her hands | occ, working (else: "Her hands rest.") | the sleeves still for a game hour | - | - |
| `still` | release | slot | Still the sleeves | occ, sleeves moving | the sleeves stop | - | - |
| `crown` | release | slot | Prise the crown off | sleeves still, crowned (else: "Still the sleeves first.") | yours, inert [item: thrall_crown] | - | 2 |
| `free` | release | slot | Draw her arms free | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |
| `snap` | sabotage | device | Snap the shuttle | empty or the sleeves still (else: "Still the sleeves first.") | no parts until a Wright mends it | noise 0.4 | - |
| `tray` | loot | device | Empty the tray | st.tray >= 1 (else: "The tray is empty.") | the parts [gives `(loom parts)`] | - | - |

- Sequence `out` (release, per slot) "Free her":
  1. `still`; done when still
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `weave` color "Weave glow" (default #5dff8a).
- **Built-in presets**: "Hive" {weave: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): pace x strain rate (0 resting).
- **Log keys**: `part` "A part: {k}"; `pulse` "The crown pulsed".

#### 4.4.6 `memory` - Memory Loom

- **Holds** 1 (seated reclined (memory)); **where** the Atelier of Faces; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `read` gauge "Reading" - progress 0-1 - marks 0.15 home, 0.40 places, 0.65 kin, 0.85 face.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `headp` | meter | Head pain | her head pain |  |
| held | `shield` | meter | Holding back | ah.shield |  |
| held | `taken` | readout | Taken | what has been taken: her town, places, kin, a face |  |
| machine | `cloud` | readout | The light cloud | st.img words |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `needles` | Slow the reading | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | a slower reading (end time kept) |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `still` | care | slot | Still the needles | occ, reading (else: "The needles are still.") | the reading fades out over 10 clock s; lifted after it: no nosebleed and a lighter headache | - | - |
| `scramble` | sabotage | device | Scramble the reading | progress > 0.05 (else: "Nothing read yet.") | this session's reading is lost to the hive | found +0.05 | - |
| `free` | release | slot | Lift the halo | occ | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Lift it gently" - `free` alone is offered too (today's after-effects):
  1. `still`; done when still for 10 clock s; runs: 'fading'
  2. `free`; done when she is out

- **Looks**: `halo` color "Halo glow" (default #9fe8ff).
- **Built-in presets**: "Hive" {halo: #9fe8ff}.
- **Exposure** (`Kind.exposure` keys): `reading`, `head`, `held_s`. **Load on her** (the `toll` gauge, shared maths): needles x reading rate (0 still).
- **Log keys**: `taken` "Taken: {what}".

#### 4.4.7 `organ` - Choir Organ

- **Holds** 1 (upright (organ)); **where** the Choir Crown; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `chord` gauge "Chord" - st.hum 0-1; st.brk.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `hoarse` | meter | Hoarseness | med.hoarse | mark 0.85: rotation |
| machine | `voices` | readout | Voices | st.n in the chord; the hive's reach |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `rest` | care | slot | Rest her voice | occ, humming (else: "She is silent.") | she stops for a game hour; the chord thins | - | - |
| `water` | care | slot | Give her water | occ | thirst -0.3 [cooldown 20 clock min] | - | - |
| `free` | release | slot | Unfasten her | occ | she is out; the chord breaks | freed +0.35, on_alarm 'chord' (existing) | - |
| `crack` | sabotage | device | Crack a pipe | empty (else: "Someone sings in it.") | this alcove's voice is lost until mended | noise 0.6 | - |

- **Looks**: `pipe` color "Pipe glow" (default #5dff8a).
- **Built-in presets**: "Hive" {pipe: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `hoarse`, `thirst`, `held_s`. **Load on her** (the `toll` gauge, shared maths): hoarse rate / 0.06 (0 resting).
- **Log keys**: `broke` "The chord broke".

#### 4.4.8 `dynamo` - Lumen Dynamo

- **Holds** 3 (walking (wheel), crowned; slotmap `row3`); **where** the Coil Hall; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty); override: "Spring her off".
- **Header gauge** `power` gauge "Power" - the power its walkers make against the need.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `slots` | slotmap | Walkers | per place: name, energy, strain, on her feet |  |
| held | `strain` | meter | Strain | med.strain | mark 0.85 |
| machine | `spin` | readout | Wheel | st.spin rad/s; walkers |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `pace` | Ease the wheel | device | x | 1 | 0.4 | 0.05 | down only (floor 0.4) | slower walking for every place |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `jam` | sabotage | device | Jam the axle | turning (else: "The axle is already jammed.") | v2: it brakes over 2 s (smooth) and locks | +0.10, noise 0.85 'bang' (existing) | - |
| `brake` | release | device | Brake the wheel | turning (else: "The wheel is still.") | a smooth stop over 3 s | - | - |
| `crown` | release | slot | Prise the crown off | occ, the wheel still (else: "Brake the wheel first.") | yours, inert [item: thrall_crown] | - | 2 |
| `free` | release | slot | Step her off the wheel | crown off (else: "Prise the crown off first.") | she is out | freed +0.35 | - |

- Sequence `out` (release, per slot) "Free her":
  1. `brake`; done when still; runs: 'braking' (3 s)
  2. `crown`; done when crown off
  3. `free`; done when she is out

- **Looks**: `coil` color "Coil glow" (default #5dff8a).
- **Built-in presets**: "Hive" {coil: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `strain`, `energy`, `held_s`. **Load on her** (the `toll` gauge, shared maths): pace x strain rate.
- **Log keys**: `stumble` "{name} stumbled"; `jam` "The axle jammed".
- `unjam` stays the hive's own (declared "hive", never offered).

#### 4.4.9 `maw` - Sorting Maw

- **Holds** 1 (maw); **where** the surface, under its hood; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `phase` readout "The Maw" - feelers / strip / scan / band (v2) or mark (v1) / through.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `took` | tray | What it took | the items stripped from her, still in its crop | row button: Take back |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `stay` | care | slot | Stay the brand | occ, before the band or mark step (else: "Too late.") | the band or mark step is skipped for her | - | - |
| `free` | release | slot | Pull her out | occ | she is out | freed +0.35 | - |
| `back` | loot | device | Take back what it took | items in its crop (else: "Its crop is empty.") | an item of hers (to give back to her) [arg: an item index from the offered set; gives `(her own items)`] | - | - |
| `jaw` | sabotage | device | Jam the jaw | empty (else: "Someone is in it.") | intake stops until a Wright frees it | +0.05, noise 0.7 | - |

- **Looks**: `throat` color "Throat glow" (default #5dff8a).
- **Built-in presets**: "Hive" {throat: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `held_s`. **Load on her** (the `toll` gauge, shared maths): 0 after the strip; her seconds left.
- **Log keys**: `intake` "{name} taken in".

#### 4.4.10 `echo` - Echo Cistern

- **Holds** 1 (kneeling (echo)); **where** the Atelier of Faces; **panel opens from** the anchor block; **tabs** `held`, `machine`, `hive`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `voice` gauge "Her voice" - progress 0-1 to keeping it.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| held | `silence` | meter | Her silence | ah.silence |  |
| held | `said` | log | What it made her say | the forced lines |  |

One-way dials (`dial` widgets; the guard takes a value only between the limit and the current setting):

| id | label | on | unit | hive's setting | limit | step | safe way | effect |
|---|---|---|---|---|---|---|---|---|
| `bell` | Muffle the bell | device | x | 1 | 0.3 | 0.05 | down only (floor 0.3) | fewer forced lines; slower keeping |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `reed` | sabotage | device | Crack the bell's reed | a session running (else: "Nothing to spoil.") | her voice is not kept this session | found +0.05 | - |
| `free` | release | slot | Lift the bell | occ | she is out | freed +0.35 | - |

- **Looks**: `bell` color "Bell glow" (default #5dff8a).
- **Built-in presets**: "Hive" {bell: #5dff8a}.
- **Exposure** (`Kind.exposure` keys): `voice`, `held_s`. **Load on her** (the `toll` gauge, shared maths): bell x forced-line rate.
- **Log keys**: `spoke` "She was made to speak".

#### 4.4.11 `vine` - Nutrient Vine

- **Holds** nobody (a fixture); **where** the halls and the Gut Hall; **panel opens from** the anchor block; **tabs** `machine`, `looks`.
- **Header gauge** `pods` gauge "Pods" - st.pods 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `q` | readout | Gel | quality (the Palate's), refill rate |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `bowl` | loot | device | Squeeze a pod into a bowl | st.pods >= 0.4 (else: "Too little left: the herd needs it.") | pods -0.2 [gives `hollow_gel`] | - | - |

- **Looks**: `pod` color "Pod glow" (default #9fd08a).
- **Built-in presets**: "Hive" {pod: #9fd08a}.
- No sabotage: it feeds the captives.

#### 4.4.12 `skinvat` - Skin Vat

- **Holds** nobody (a fixture); **where** the Atelier of Faces; **panel opens from** the anchor block; **tabs** `machine`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `grow` gauge "The face" - st.grow 0-1.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `for` | readout | For | which Mask, and the town's culture of the face |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `spoil` | sabotage | device | Spoil the face | st.grow > 0 (else: "Nothing grows.") | the Mask waits a game day for another | found +0.05 | - |

- **Looks**: `fluid` color "Fluid hue" (default #c8e0b0).
- **Built-in presets**: "Hive" {fluid: #c8e0b0}.

#### 4.4.13 `rest` - Rest Niche

- **Holds** nobody (a fixture); **where** the quarters, the Mending Hall; **panel opens from** the anchor block; **tabs** `machine`, `tamper`, `looks`; **framework verbs** overload allowed (needs it empty).
- **Header gauge** `mend` readout "Mending" - who of the Hollow mends here now, and the ichor it drinks.

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `foul` | sabotage | device | Foul the niche | clean (else: "It is fouled.") | no mending here until a Drone cleans it | found +0.03 | - |

- **Looks**: `glow` color "Niche glow" (default #5dff8a).
- **Built-in presets**: "Hive" {glow: #5dff8a}.

#### 4.4.14 `nexus` - The Cantor's Dais

- **Holds** nobody (a fixture); **where** the Choir Crown; **panel opens from** the anchor block; **tabs** `machine`, `hive`, `tamper`, `looks`.
- **Header gauge** `will` readout "Its will" - the Cantor's top need x want now.

| tab | id | type | label | shows (source) | notes |
|---|---|---|---|---|---|
| machine | `needs` | bars | Needs | the hive's shortfalls per line and stock |  |
| machine | `alloc` | list | Planned moves | who it means to move where, and why |  |
| hive | `orders` | log | Orders | the last orders sent |  |

| verb | class | on | label | offered when (else: why) | does | alarm, noise | hold s |
|---|---|---|---|---|---|---|---|
| `smear` | sabotage | device | Smear the glyph ring | not smeared this game hour (else: "It is smeared.") | the Cantor's next allocation is lost | found +0.05, noise 0.2 | - |

- **Looks**: `ring` color "Ring hue" (default #5dff8a).
- **Built-in presets**: "Hive" {ring: #5dff8a}.
- No overload: breaking the dais would end the hive's allocation outright - the Cantor's death is the way to do that.
