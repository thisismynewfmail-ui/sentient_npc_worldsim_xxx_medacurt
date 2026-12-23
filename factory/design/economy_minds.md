# Economy & Minds: the factory's ledger, the per-kind contract, the Cantor v2, the castes' work, the captive mind v2

The ECONOMY & MINDS design for the Hollow's underground factory (33 new device kinds, 47 in all, three decks). It is
binding for the implementers of its parts, built on the safety layer already on branch `hollow-factory` (wave 0, commit
`7f1df70`: the verb guard, the vital floor, fed workers, the one door to a body part), and written so that nothing has to be
guessed: every record shape, formula, number, function, file and test is given.

Read with: `decisions.md` (binding), `selection.md` / `selection.json` (the 33 kinds, binding), `architecture_brief.md`
(contracts, budgets), `map_economy.md`, `map_minds.md`, `map_framework.md`, `map_tests.md`. Repository references are at
`6405742` unless they say `hollow-factory` (wave 0). The numbers below were tuned with a working model of the factory
(`/tmp/claude-0/s/700943689241/scratchpad/factory/sys/eco_model.py`, results in `eco_results.txt` beside it; section 10).

Conventions: `gh` = a game hour = `GAME_HOUR` 50 clock s; a game day = 24 gh = 1200 clock s. `pu` = a power unit (the unit
`Kind.draw` is already in: a frame draws 0.02 pu). Rates are per gh of clock time per **occupied slot** unless written
"per device" or "idle". `S[x]` = `hive["eco"]["stock"][x]`, `L[x]` = `hive["eco"]["line"][x]`, `P[d]` = deck d's power
bank. "In the world" = a live NPC; "out of the world" = record + index only. `clamp` = clamp to 0..1.

---------------------------------------------------------------------------------------------------------------------

## 0. The design in one page

1. **One registry, one declaration per kind.** `sentient/hollow/kindspec.py` holds a `KindSpec` (a validated plain dict)
   for all 47 kinds: block, slots, poses, deck and hall, the economy (draw, makes, eats, stores), sessions and rotation
   (exit, rested, fit), med fields and their recovery, body (touches, temperature band, feeding), chores, verbs with
   safety classes, the mind (modes mapped to the 32 documented `hold.m`, events, will channels with what the device reads,
   lines keys), recovery role, doctrine weights and counts. The ~15 sites that name kinds today read it (section 4.5).
   The 14 existing kinds have rows that reproduce today's tables exactly, so v1 hives behave as before. A registry-sync
   test proves blocks, server kinds, specs, browser kinds, poses, mind tables, lines, panel tables and docs agree.
2. **A real ledger, settled once a beat per hive** (`sentient/hollow/economy.py`): 15 utility lines (5 stored, 10
   instantaneous), 24 stocks with caps contributed by the devices that bank them, knowledge, and per-captive state. Every
   producer and consumer is declared in the registry; the settle is closed form in `dtc` and rations a short stock fairly
   with **care first** (feeding, drinking, warmth, recovery power never fail for a held woman: a shortfall becomes a debt
   that drives the hive, never a death).
3. **Power v2**: one bank per deck, a conduit trunk, generation by walkers and strings, lumen as a real battery
   (proportional, rate-limited discharge, 0.05 pu-gh a cell; recharged from surplus by the Galvanic pile), care-first
   allocation, and five graded bands per deck (full, dim, shed, release, failed + black start). No single cliff.
4. **The Cantor v2** allocates by **need x fit**: a need vector from every line and stock (targets, pipelines,
   anticipation), wants per kind weighted by doctrine, fit per woman from the ledger (the Carousel's grades), her
   condition and her history; a bounded greedy assignment within the movers' budget, with hysteresis, care-critical
   overrides and a recovery reserve. **Labour runs on the shift clock** (three shifts of 8 gh: work, sleep in the
   Somnarium, off), stored lines (sap, pneuma, water, charge) run in batches when their store is low; appointments (the
   Thorn's press, the Bloom's collection, the Heart's handover, the Carousel's re-grading) are scheduled.
5. **Castes work from a chore index** (`sentient/hollow/chores.py`): devices declare chores (`ChoreSpec`); the index keeps
   "who needs what" so Wrights, Drones, Keepers and Sentinels never scan every device; one generic `HollowTend` effect
   dispatch by `kind_ext(kind, job)`; an unseen fallback in `work()` for every chore. Keepers scale per deck and hand
   women over at Throatway stations; out of the world an order completes after its legs' time.
6. **The captive mind v2**: every new kind has 4-7 modes mapped onto the 32 documented `hold.m` (no new browser modes),
   every resisting mode writes a will flag **the device reads** (none is theatre), every event word is in `EVENTS`, and the
   factory reaches her mind through an **ambient channel** per deck (the heartbeat, the breath, the bells, the haze, the
   Murmur, the dark, a breath strike, a relay scream, the shift). **Social life** (`sentient/hollow/social.py`): ties,
   whisper chains along tiers and rows, rumours (a weak door, a route, kin, help), solidarity at the String and the Yoke,
   collusion at the Lattice and the Ganglion, breath strikes, and escape plans that wait for a window.
7. **The vital floor meets rotation**: per kind a strict ladder (device stop < Cantor exit < floor soft < floor hard <
   lethal), recovery kinds chosen by the failing vital (`KindSpec.recovery.treats`), new med fields with recovery in and
   out of every recovery kind, and a fuzz over all 47 kinds.
8. **The background is amortised**: a device-work cursor, an I/O queue capped per beat, pending moves with ETAs, three
   cadence tiers, and one rule: the watched and the unwatched hive follow the same decisions.
9. **A tuning harness** (`tools/hollow_economy.py`) runs a headless factory for game days on the real registry and the
   real formulas and checks: no starvation, no runaway, every line producing, every resource consumed, no vital floor in
   normal work, recovery not a permanent bottleneck, movers within capacity. Tuning targets: section 10.2.

**Interfaces I assume from the other three designs** (stated so each owner can confirm):

| from | what I read | shape I assume |
|---|---|---|
| LAYOUT | the plan's decks, halls, devices, alcoves, portals | `plan["decks"] = [{"id": 1, "floor": -15, "feet": -14}, ...]`; each device spec carries `"deck": 1..3` and `"hall": "<room key>"` (the room's deck); `plan["alcoves"] = [{"id", "deck", "hall", "kinds": [...], "a", "f", "stand", "cells"}]` (dormant shells); `plan["gullets"] = [{"deck", "a"}]`, `plan["stations"]` (Throatway stations with `deck`); the runtime router `H.legs(hive, from_cell, to_cell) -> [{"kind": "walk"|"capsule"|"stair", "from", "to", "deck", "est_s"}]` and `H.deck_of(hive, pos) -> 1..3 or 0 (surface)`; `H.grow_device(hive, alcove_id, kind) -> dev record or None` (wakes a dormant shell, indexes it, pushes its tile) |
| LAYOUT | per-kind placement counts | the plan builder reads `KindSpec.place["counts"]` and `["plus"]` (section 4.4 R8) and may cap a count by geometry, recording the built count in the plan |
| CONTROLS | the verbs and their effects | `Kind.verbs = {verb: class}` (wave 0) filled from `KindSpec.verbs`; CONTROLS owns verb names, sequences, widgets and `act()` panel logic; every economic or mind effect of a verb is applied through the economy API of section 2.9 with the effect keys of section 2.11 (`ECO.sabotage(...)`, `ECO.take_loot(...)`) and the alarm through `alien_mind.on_alarm(..., by=player)` |
| CLIENT | pose names, tile fields | `hold.k` = `KindSpec.pose` (per slot when a tuple); the tile `st` keys listed per kind in section 4.4 R2; the occupancy-look fields of the tile are CLIENT/LAYOUT's and are not read here |

**What I export to them**: the registry (`kindspec.SPECS`, dumped to JSON by `tools/dump_kindspec.py --out <path>` for the
browser tests), the per-kind `st` keys, the economy API (section 2.9), the chore index API (section 6.1), the ambient record
(section 7.5) and the Cantor's view for panels (`cantor.view(hive)`, section 5.12).

---------------------------------------------------------------------------------------------------------------------

## 1. Files, records, versions

### 1.1 File plan (new modules are `[a-z_]+.py` in `sentient/hollow/`; none starts with `dev_` unless it is a kind)

| file | what | depends on |
|---|---|---|
| `kindspec.py` (new) | `SPECS`, the schema validator `_K(**fields)`, the predicate DSL (`test(rule, ctx)`), accessors (section 4) | nothing in the package (pure data; importable by tests and tools without a world) |
| `economy.py` (new) | the ledger: `init_eco(hive, plan)`, `settle(H, hive, dtc, now)`, `power_settle`, `lines_settle`, `stocks_settle`, `draw(hive, res, amount, care=False)`, `put(hive, res, amount)`, `level(hive, line, dev=None)`, `power_at(hive, dev)`, `band(hive, dev)`, `mult(hive, dev, kind)`, the needs vector `needs(H, hive)` | `kindspec` |
| `logistics.py` (v2 additions) | trays, deck gullets, goods capsules, the Vault Hall mirror and reconcile, the hoard and its router, `stock_items(hive, key, n)` / `take(hive, key, n)` (the vault-read API) | `economy`, `kindspec` |
| `cantor.py` (v2 additions, v1 path kept) | `decide` dispatches on `hive.get("gen", 1)`: v1 keeps today's `_stock/_staff/_missions` (reading the registry rows that reproduce them); v2 calls `alloc.py` | `alloc`, `kindspec`, `economy` |
| `alloc.py` (new) | the Cantor v2's pure parts: `need_vector`, `wants`, `fit`, `allocate(...) -> [Move]`, `shift_targets`, `rosters`; no world access (fed snapshots) so the harness and tests call it directly | `kindspec` |
| `chores.py` (new) | `ChoreSpec` evaluation, the chore index on `Devices`, `offer(H, ctx, n, caste)`, `do(H, hive, dev, job, by)` | `kindspec` |
| `growth.py` (new) | wear, faults, repair, regrowth, growth into alcoves, upgrades, decline | `economy`, `kindspec` |
| `social.py` (new) | ties, rumours, whisper transmission (world and background), solidarity, collusion, plans | `kindspec` |
| `ambient.py` (new) | the per-deck ambient record and its event words to minds | `economy` |
| `background.py` (new) | the device-work cursor, the I/O queue, pending moves, cadence tiers | - |
| `dev_<kind>.py` x 33 (new) | each kind's procedure (`st0`, `tick`, `ease`, `bg`, `work`, `on_free`, `vitals`, `snap`, panel hooks by CONTROLS) reading its `KindSpec` | `kindspec`, `economy` |
| `captive_mind.py` | tables extended from `KindSpec.mind` (section 7); `_context` reads the new med fields and the ambient record | `kindspec`, `ambient` |
| `captive_lines.py` | lines and thoughts for every new key (section 7.7) | - |
| `alien_mind.py`, `alien_actions.py` | caste candidates from the chore index; `HollowTend._do` -> `chores.do`; new actions `HollowCall` (Keeper at the Carillon), `HollowHandoff` (Keeper at a station) | `chores` |
| `manager.py` | `_found` inits the v2 records; `_hive_beat` dispatches on gen; v2 beat order (section 2.4) | all of the above |
| `tools/hollow_economy.py` (new) | the tuning harness (section 10) | `kindspec`, `economy`, `alloc` |
| `tools/dump_kindspec.py` (new) | `--out <path>`: the registry as JSON (for Node tests and docs) | `kindspec` |

### 1.2 Versions: what v2 changes and what it never touches

* A hive is v2 when `hive["gen"] == 2` (LAYOUT writes it in `_found`). Everything in sections 2, 3, 5, 6.4, 9 runs only
  for v2 hives. A v1 hive keeps the v1 beat (`manager._hive_beat_v1`, today's code verbatim, including the lumen cover
  arithmetic) and the v1 Cantor; it reads the registry only through rows that reproduce today's tables, and a test
  (`test_hollow_registry.py` R-V1) proves the v1 decisions are unchanged on fixtures.
* The new kinds never appear in v1 hives (their records are fixed). The wave-0 safety layer applies to both.
* Captive-mind changes (new kinds' tables, the ambient channel, social life) apply wherever their kinds exist: the
  ambient record of a v1 hive is built from its single deck (`deck 1`), and social life runs in both (it reads only
  occupancy, modes and positions).

### 1.3 The hive record v2 (new keys; initialised in `_found`, every reader uses `.get(k, default)`)

```python
hive["gen"] = 2                                       # LAYOUT
hive["eco"] = {                                       # economy.init_eco(hive, plan)
  "v": 1,                                             # schema version of this block
  "line": {"torque": 0.5, "sap": 0.7, "water": 0.6, "pneuma": 0.6, "rhythm": 0.6, "flow": 0.7, "temper": 0.3,
           "charge": 0.5, "brine": 0.6, "heat": [0.8, 0.8, 0.8], "nerve": [1.0, 1.0, 1.0], "calm": [0.3, 0.3, 0.3]},
  "power": {"bank": [1.0, 1.0, 1.0], "band": ["full", "full", "full"], "need": [0.0, 0.0, 0.0], "gen": 0.0,
            "lumen_f": 0.0, "failed": [False, False, False], "fail_t": [None, None, None]},
  "water_u": 30.0,                                    # cistern units (L["water"] = water_u / cap)
  "stock": {"haem": 8.0, "clotsilk": 6.0, "ichor": 400.0, "serum": 6.0, "towndust": 2.0, "bloom": 1.0, "salt": 6.0,
            "resin": 4.0, "designs": 0.0, "gel": 8.0, "food": 6.0, "plates": 10.0, "silk": 8.0, "gems": 4.0, "geodes": 2.0,
            "crowns": 8.0, "tools": 0.0, "medicine": 0.0},          # lumen stays in hive["lumen"] (int, v1 key)
  "debt": {},                                         # res -> amount care drew that the stock did not have (section 2.10)
  "study": {"reflex": 0.0, "anatomy": 0.0, "mimic": 0.0, "reckon": 0.0, "medicine": 0.0, "gel_q": 0.0, "designs_p": 0.0,
            "lexicon": {}, "home": {}, "hands": {}},     # lexicon/home: {town_id: 0..1}; hands: {skill: 0..1}
  "amb": [{}, {}, {}],                                # ambient per deck (ambient.py; runtime-shaped, saved small)
  "shift": {"n": 0, "t": 0.0, "cut": False, "roster": {}},   # the shift clock and the labour rosters (section 5.6)
  "growth": {"queue": [], "grown": [], "wear_t": 0.0, "plan": None},      # section 3
  "decline": {"dark_t": [0.0, 0.0, 0.0], "idle_t": 0.0, "dormant": False},
  "missions_v2": {"serum_need": 0.0, "launch_plan": None},
  "stats": {}                                         # eco counters: made/used per resource (the harness reads them)
}
hive["ledger"] = {}       # nid -> {"bt", "hb", "plt", "plasma", "titre", "marrow", "hyg", "tone", "hush", "g": {...}, "t", "sus"}
hive["census"] = {}       # band id -> {"nid", "col", "deck", "dev", "pos", "t", "dim": bool}
hive["social"] = {"rum": {}, "plans": {}, "n": 0}     # section 7.6 (bounded: 32 rumours, 8 plans)
hive["moves"] = []        # pending out-of-world moves with ETAs (section 9.4)
hive["notes"] = {}        # nid -> the Cantor's history of her (section 5.11), bounded 12 keys each
```

Per captive (record `n.d` and index mirror `sm`, both JSON): `med` gains `tone`, `hb`, `plt`, `titre`, `dose`, `mob`,
`grade`, `band`, `calls` (section 8.3); `sm["soc"] = {"know": {rid: s}, "ties": {nid: w}}` (section 7.6). Device
records gain `dev["deck"]` (1..3, from the spec), `dev["wear"]` (0..1), `dev["fault"]` (bool), `dev["broken_t"]`,
`dev["up"]` (upgrades, 0..2), `dev["flaw"]` (a pending flaw: `{"t": due, "by": nid}`), `dev["tray"]` (`{res: n}`),
`dev["wt"]` (clock time of its last `work`, for the cursor) and `dev["ch"]` (its open chores, section 6.1).

Sizes (measured on the model's record shapes): `eco` 1.6 KB, `ledger` ~90 B a captive, `census` ~70 B a band, `social`
<= 6 KB, `notes` <= 120 B a captive: a large v2 hive adds ~30 KB to `hollow.json` (with ~190 device records at ~420 B:
~110 KB a hive in all). Bounded everywhere (section 9.6).

---------------------------------------------------------------------------------------------------------------------
## 2. The resource ledger v2

### 2.1 Four classes, one place each

| class | where | range | read by | written by |
|---|---|---|---|---|
| **line** | `L[key]` (hive), or a list per deck `L[key][d-1]` (heat, nerve, calm), or per device `dev["st"]` (mainspring: per Shelf Ward tier; light: per Vigil) | 0..1 | devices (rates, thresholds), the Cantor (needs), minds (ambient) | `economy.lines_settle` from the devices' `makes`; stored lines integrate, instantaneous lines are recomputed each beat |
| **stock** | `S[key]` (hive), `hive["lumen"]` (int, the battery), cistern units `eco["water_u"]` | 0..cap | consumers in `work()` through `economy.draw`, the Cantor, Wrights' chores | producers through trays and `economy.put`; caps from `stores` (section 2.2) |
| **knowledge** | `eco["study"]`, `hive["ledger"]`, `hive["census"]`, `hive["known"]`, `hive["known_places"]`, `hive["lures"]`, `hive["faces"]` | per key | the Cantor (fit, missions), devices (yields), Masks | knowledge kinds (Carousel, Lattice, Mimic, Lexicon, Lathe, Mirror Hands, Palate, Memory Loom, Echo, Tally, Vigils) |
| **per captive** | `med` (lasting), `ah` (this hold), `sm["soc"]`, `hive["notes"][nid]` | per field | the Cantor (exit, fit), her mind, the vital floor | devices (`tick`/`bg`), the drift, social life |

### 2.2 The catalogue: every resource, its producers, consumers, storage, flow, shortage and fallback

Rates are per gh at full satisfaction and multiplier 1. "Short" is what a consumer does below its need; "fallback" is what
keeps the factory moving; "target" is the Cantor's (section 5.2). Every row has a tier-A producer and a tier-A consumer
(the no-dead-ends proof, section 2.12).

**Stored lines** (an integrator: `x += (made - used) x h`, clamped 0..1, closed form for constant flows):

| key | made by | used by | short | fallback | target |
|---|---|---|---|---|---|
| `sap` (the main's pressure) | Galley: +0.055 a rower x tone_f x grip_f | leak 0.025; rams held 0.0004 a held captive; +0.02 while alarm >= 0.4 (doors held locked); a seal-door cycle 0.003; a grille lift 0.002 a niche; an iris 0.001 a dock | < 0.5 doors unlock slowly (2 s); < 0.25 a seal-door can be forced (6 s of work), grilles cannot lift for a call, irises stick (capsules wait) | Wrights crank a grille by hand (8 s); Keepers open doors | 0.6 (0.8 at alarm >= 0.4) |
| `pneuma` (the Lung's sacs) | Choir Lung: +0.042 a pacer | leak 0.02; a capsule trip 0.02; the goods post 0.004 a crate | < 0.3: capsules coast to the nearest station and open; goods wait at the gullets | Keepers walk the legs; Drones carry crates by the stairs | 0.6 |
| `water` (cisterns, units; `L["water"]` = units / cap) | Twin Yoke: +8 units a beam (both ends occupied) x (0.7 + 0.3 bond) x (0.7 + 0.3 tone_mean) | drinking 0.03 a held captive, 0.01 a loose/pen one (never short); processes: Orchard 0.1 a couch, Galvanic 0.1 a string, vines 0.05 each, Bellows' drip 0.04, Palate rinse 0.05 a fold, Lung's vine beds 0.05, Thorn's leaf mist 0.02, Vigil spout 0.005, Shelf spouts (counted in drinking) | processes stop at the reserve (15% of cap) in this order: vines, Thorn mist, Palate, Galvanic, Lung beds, Bellows, Orchard; drinking never | Drones carry water by hand (a chore when < 0.25); the gel's hydration covers drinking for the fed | 0.55; care-critical under 0.25 |
| `charge` (the spire's pile) | Spark Gallery: +0.125 a woman x (0.6 + 0.4 calm_i), only with torque >= 0.3 | leak 0.02; a launch 0.6; a black start 1.0; a Galvanic restart 0.2 | no launch under 0.6; a failed deck stays dark | walkers spin a dead deck's wheel (section 2.5 FAIL) | 0.4; 0.65 by dusk when a launch is planned; 1.0 while any deck is under 0.15 |
| `brine` (conductance) | a Wright's `brine` chore: +0.3 for 1 salt + 2 water units | drains 0.02 | trunk losses rise (T = 0.92 + 0.06 brine) | none needed | 0.6 |

**Instantaneous lines** (recomputed each beat from who is working now; smoothed toward the new value with `tau` to avoid
jumps: `x += (want - x) x min(1, dtc / tau)`):

| key | made by | read by | short | tau |
|---|---|---|---|---|
| `torque` (the line shaft) | Endless Stair: 0.15 a climber x tone_f x grip_f (sum, clamp 1) | belts on every deck (speed 0.4 + 1.0 x torque b/s), the Carousel's wheel, the Drover's boom, the Lavage floor, the Spark belt | < 0.3: belts stop (Drones carry trays), a Keeper hand-turns the Carousel at a third of the pace, the Ring and the Lavage floor stop (walk on foot), no charge builds | 30 clock s |
| `rhythm` | Choir Lung: mean over pacers of (0.4 + 0.6 nerve_i x (1 - fear_i)) x min(1, pacers / 4) x sync; sync = 1 - 0.6 x (striking pacers / pacers); floor 0.3 with nobody | every device's output x (0.85 + 0.25 rhythm); belt speed x (0.9 + 0.1 rhythm); the Organ's chord; wear x (1 + 0.5 (1 - rhythm)) | stutters: each beat with rhythm < 0.45 a device in a working hall faults with p = 0.002 x dtc_gh | 60 clock s |
| `flow` | Inmost Heart: 0.4 + 0.6 x calm x (1 - fear) x rested of her; empty: 0.25 for 60 clock s after a handover, else 0.1 (the heart stopped) | heat delivery to every deck (section 2.6) | the processes above cool | 30 clock s |
| `temper` | Inmost Heart: her alertness, toward 0.2 + 0.8 x (fear + alarm heard) / 2, smoothed | every caste's decision interval x (1.2 - 0.4 temper); hearing x (1 + 0.2 temper) | - (a calm heart: a slow hive) | 120 clock s |
| `nerve[d]` | Ganglion relays on deck d: mean over staffed relays of alert_i x (1 - noise_i); 1.0 where no relay is built; 0.5 where relays are built and none is staffed | crown grip x (0.7 + 0.3 nerve) on that deck; Wright restarts by order (delay 4 s x (2 - nerve)); Vigil sightings delay 3-6 s x (2 - nerve) | crowned workers break through more | 20 clock s |
| `calm[d]` | Murmur Conduit: +0.4 x voice_q to every deck its veins reach (all three by default; a vein cut by sabotage removes a deck), minus 0.25 x hope slipped; Lull Censer haze: +0.3 on its deck while it breathes; Consoler: +0.05 each occupied | fear-sensitive yields x (0.8 + 0.2 calm): gem quality, the Orrery's draw, the chord, the pacers, the Heart; struggle and escape scores x (1 - 0.3 calm) | ward disquiet stays high: the Cantor's need for calm | 60 clock s |
| `heat[d]` | see 2.6 | consumers' heat factor | see 2.6 | 120 clock s |
| `light` (per Vigil) | the Vigil's woman: 11 calm, 7 asleep, 6 despairing, 8-14 flickering with fear or hope; 0 empty or shaded | perception (sight in the dark) in its 8-block reach; the only light in a power failure | dark junction (stealth) | 2 clock s (smoothed in the browser too) |
| `mainspring` (per Shelf Ward tier, `st.wind`) | +0.004 a woman moving in her niche (pace, knock, stand) | 0.1 of wind holds the tier's grilles a game hour after a power failure | grilles fail open at the next power failure | - |

**Stocks** (`S[x]`; cap = base + per-device banks, recomputed when devices are built, broken or grown):

| key (item) | made by | used by | cap | short | target |
|---|---|---|---|---|---|
| `haem` (haem_flask = 1 unit) | Haem Orrery 0.58 units a gh x (0.8 + 0.2 calm) x anatomy_f | perfusion: 0.25 unit a game day per **occupied** flesh device (frame, cocoon, cradle, organ, bellows, bloom, lung, inmost) + 0.25 per vine; Orchard transfusion 1 unit (only to a donor with hb > 0.15 or plasma > 0.4, at most 1 a stay, only while S >= 5) | 6 + 6 an Orrery | perfusion = clamp(S / need_2days): flesh outputs x (0.85 + 0.3 perfusion) | 0.25 x occupied flesh x 2 + 4 |
| `clotsilk` (clot_silk) | Clot Spinneret 0.667 bobbins a gh | Wright repairs: a fault 1, a torn tube 1, a flesh wall 1, a broken device's regrowth 2; Arbour dressing 1; growth binding 0 (see bloom) | 6 + 8 a Spinneret | faults stay unmended (output halved), broken stays broken | 2 x faults + 3 x broken + 4 |
| `ichor` (ichor_vial = 50 ml) | Ichor Bellows 35 ml a gh | rest niches 10 ml a mend-hour (an alien mends x1.6); Spinneret gland 20 ml a bobbin; Root Bloom 60 ml a cycle; Arbour resin 10 ml a cast; a blighted unit drinks x2 | 300 + 300 a Bellows | aliens mend at x1.0; Spinneret and Bloom wait | 100 + 10 x wounded mend-hours + 60 x bloom cycles planned + 20 x spinneret runs |
| `serum` (serum_vial) | Fever Thorn's press: 3 x titre doses a 3-gh session | one dose a unit a mission (Seekers, Reapers, Pilots, Masks, ship crews) | 6 + 6 a Thorn | an undosed unit returns blighted (section 2.3) | doses for the next 2 game days of missions + 2, pipeline counted (section 5.2) |
| `towndust` (none) | +0.5 a unit home from a town; +0.2 a newcomer graded at the Carousel | Fever Thorn: 0.25 a dose | 12 | no doses | samples for the next doses |
| `bloom` (bloom_flask) | Root Bloom: 1 a cycle (48 gh mobilising + 4 gh collecting) | growth 3; regrowth of a broken device 1; a dead gland regrown 1 | 2 + 3 a Bloom bed | no growth, no regrowth | 3 x growth planned + broken |
| `salt` (salt) | Palate: 0.03 a fold a gh while the gut runs (x0.5 without a taster) + 0.03 a food item digested | Orrery wash 0.01 a gh drawing; Orchard saline 0.005 a couch; Galvanic brine 0.02 a string running; brine chore 1 | 10 + 6 a fold | Orrery draws at x0.5; Galvanic troughs dry (strings at x0.7); conductance falls | 2-day use + 4 |
| `resin` (hush_resin) | Hush Cradle condensate 0.02 a gh an occupied cradle (scraped by a Wright, a chore) | Lull Censer: 0.25 a breath (at most 6 breaths a day) | 6 + 6 a Censer | no haze: the Cantor turns to voice (Murmur, Consoler) | 2-day censer use + 2 |
| `designs` (design_slate) | Mind's-Eye Lathe: +0.15 a gh x (0.5 + mind) x (1 + 0.3 craft) (1.0 = a design) | an upgrade 1; a growth plan 1 | 3 | upgrades wait; growth uses the Cantor's own plan at x1.5 materials | 1 while a bottleneck or a growth is queued |
| `gel` (hollow_gel = 0.2 pod) | Nutrient Vines: 0.35 a vine x (1 + min(1, 0.12 x pacers)) x (0.6 + 0.4 heat) x (0.85 + 0.3 perfusion); Palate: 0.04 a nutrition point of food digested (bread 6: 0.24) x (1 + 0.5 gel_q) | every fed held captive 0.025 (care: never short); Orchard 0.05 a couch; bowls and basins 0.2 a portion; crowned workers fed at their places (wave 0 `_feed`) | 10 + 4 a vine | vines' pods refill slower; pens wait for bowls | 1-day use |
| `food` (the hoard's food items) | strips (pockets), raids (carts: 2-4 items a raid), the vaults' spoilage, the player dropping food into the gut | Palate 4 items a gh a fold | 60 items | the gut idles (the vines still feed) | - |
| `plates` (chitin_plate) | Labor Loom: 0.5 of its parts | repairs 1; growth 6; capsule repairs 1 per 40 trips; walls 1 | vaults (99) | repairs wait | 6 + faults + 6 x growth queued |
| `silk` (neural_silk) | Labor Loom: 0.3 of its parts | crowns 3; growth 2; repairs of neural kinds 1 (Ganglion, Lattice, Lathe, Mirror Hands, Memory Loom, Vigil) | vaults (99) | no crowns | 2 + 3 x crowns needed |
| `lumen` (lumen_cell; `hive["lumen"]`, int + `power.lumen_f`) | frame +1 a gem; Bellows +1 a 150 ml; Loom 0.2 of its parts; Vigil +0.125 a gh (a cell a shift); Inmost tap +0.125 x flow a gh; the Galvanic pile from surplus (section 2.5) | the deficit discharge (section 2.5); a crown 1; a launch: range cells; a skin-vat face 1 | 40 + 20 a Galvanic String | power bands fall sooner | 24 (+ a launch's range) |
| `crowns` (thrall_crown, inert) | a Wright's `crown` chore in the Loom Hall: 3 silk + 1 lumen, 0.5 gh | one a crowned worker put on; worn out after 10 game days on a head (1/240 a gh each); lost when prised off | 2 + crowned slots | crowned slots stay empty | crowned slots wanted + 2 |
| `gems` (gem_*) | frame: a gem per 250 ml (v1 rule; quality by calm, hygiene, anatomy); Arbour: none | growth core 1; coil and glass repairs 1 (Dynamo, Galvanic, Spark, Vigil, Orrery rings); a Mask's lure bait 1 a lure; the cover purse | vaults (99) | repairs of glass kinds wait | 4 |
| `geodes` (large gem_*) | Lithic Cocoon: 1-4 a crack (growth x (0.6 + 0.4 heat)) | Arbour: 1 a fracture (bone dust); growth core (instead of a gem) | vaults (99) | fractures set without dust: knit x0.5 | 2 + fractures waiting |
| `tools`, `medicine` (hoard items) | strips and hauls, routed by the Lexicon Well (section 2.8) | Lathe: 1 tool a design (worn); Arbour: 1 medicine an injury (x1.3 knit) | hoard | x1.0 | - |
| `faces` (`hive["faces"]`, v1) | Memory Loom +1 a session | Skin Vat 1 a face (a face wears x1.5 undosed, x(1 - 0.4 mimic) tell) | - | Masks wait | - |
| `reach` (`hive["reach"]`, v1) | Choir Organ voices, x (0.85 + 0.15 rhythm) x (0.8 + 0.2 calm) in v2 | ship range, raid odds, crown grip (v1 formulas) | - | - | 0.7 |

**Knowledge** (each decays toward 0 at its rate unless refreshed; read by its consumers through `economy.study(hive, key,
sub=None)`):

| key | made by | decays | read by |
|---|---|---|---|
| `ledger[nid]`, `grade` | Grading Carousel (a 1-gh grading) | stale after 3 game days (2 in archive hives): an old entry reads as the population mean +- 0.2 noise | the Cantor's fit (every kind) |
| `census[band]` | Tally Spindle (bands from the Carousel's bander) | dim after 60 clock s without a band reading in the world, 1 game day out of it | Keeper rounds, the Carillon's lists, the missing alarm, the allocator between gradings |
| `reflex` | Carousel: +0.04 a new subject | 0.1 a game day | a Reaper's freeze threshold x (1 - 0.3 reflex), lash reach +0.4 m x reflex |
| `anatomy` | Carousel: +0.06 x novelty (a body type unseen in the last 20 subjects) | 0.02 a game day | body kinds' yields x (1 + 0.1 anatomy), inside their own safeties |
| `mimic` | Mimic Glass: +0.06 a gh | 0.05 a game day | a Mask's tell x (1 - 0.4 mimic); a town's suspicion growth x (1 - 0.25 mimic) |
| `lexicon[town]` | Lexicon Well: +0.08 a gh of answers for her town | 0.05 a game day | a Mask's slips x (1 - 0.6 lexicon); lure willingness +0.1 x lexicon |
| `reckon` | Reckoning Lattice: +0.05 a mind-gh of consensus | 0.2 a game day | raid odds x (1 + 0.5 reckon); lure odds x (1 + 0.3 reckon); stalk and launch timing |
| `hands[skill]` | Mirror Hands: +0.25 a gh x fidelity | 0.02 a game day | looms x (1 + 0.3 hands[crafting]); a fine plate at 0.1 x crafting; Arbour and cradle mending x (1 + 0.3 hands[medicine]); the Palate's recipe +0.5 x hands[cooking] |
| `medicine` | Mending Arbour with a healer: +0.02 a gh | 0.02 a game day | Arbour knit x (1 + 0.5 medicine); cradle mending x (1 + 0.3 medicine) |
| `gel_q`, `home[town]` | Palate with a taster: +0.02 a gh; home +0.05 a gh for her town | 0.02 a game day | gel refusal: disgust -0.4 x gel_q; a portion's nutrition x (1 + 0.3 gel_q); home gel hush +0.02 a meal |
| `seen` | Vigil Lanterns (sightings) | 60 clock s | Sentinels converge; the alarm (`on_alarm("seen")`) |
| `designs_p` | Mind's-Eye Lathe progress toward the next design | - | - |
| `known_places` (v1, now read) | Memory Loom | entries older than 20 game days pruned (cap 64) | Reckoning Lattice (its sums), raid targets |

### 2.3 The aliens' own needs (the hive's units are consumers too)

| need | unit state | consumed | effect when short |
|---|---|---|---|
| mending | a wounded unit at a rest niche (`HollowRest`) | ichor 10 ml a mend-hour (x2 blighted) | mends x1.0 instead of x1.6 (25% hp/h base, v1) |
| sickness | `unit.hollow.blight = {"until": t}` after a mission without a dose | none (it is the shortage) | mends x0.5 for a game day; a Mask's face wears x1.5; the unit's decisions x1.2 slower |
| a face | a worn Mask | faces, a skin-vat start, lumen 1 | the Mask waits at home (no lures) |
| warmth | rest niches, the Skin Vat | heat on their deck | mending and face growth x (0.6 + 0.4 heat) |
| alertness | every caste | temper (Heart), nerve (Ganglion) | decision interval x (1.2 - 0.4 temper); crown grip x (0.7 + 0.3 nerve) |
| flight | Pilots | charge 0.6 a launch; lumen cells for range | no launch tonight |
| passing among people | Masks | mimic, lexicon, serum | tells and slips: town suspicion grows faster (town_watch) |
| repair, growth | the hive's flesh | clot-silk, plates, bloom, gems, designs | faults stay, nothing grows (decline) |

### 2.4 The beat v2 and the settle (`manager._hive_beat_v2` -> `economy.settle`)

Order (each step guarded; `dtc` <= a game day):

```
1  econ = economy.settle(H, hive, dtc, now)          # 2.4.1: demand, power, lines, stocks (one pass; fair rationing)
2  reach (v1 formula x the v2 chord factors); alarm decay (v1)
3  devices.work(hive, dtc, now)  -> through background.cursor (section 9.2): each device's work with its own dtc;
   occupants out of the world: k.bg
4  growth.step(H, hive, dtc, now)                    # wear, faults, unseen repairs, growth progress, decline (section 3)
5  cantor.advance / alien_mind.bg_hive              # missions over the land, the people out of the world (v1)
6  background.moves(H, hive, now)                    # pending out-of-world moves whose ETA came (section 9.4)
7  cantor.decide (every CANTOR_EVERY = 30 clock s; the shift change on the clock, section 5.6)
8  ambient.update(H, hive, now) ; social.bg(H, hive, dtc, now)     # sections 7.5, 7.6
9  gallery (v1), drift and escapes (v1 step 8, unchanged; drift uses OUT v2, section 8.3)
```

#### 2.4.1 `settle(H, hive, dtc, now)`: one pass, closed form, a one-beat lag on satisfaction

The settle never calls a device. It reads the occupancy and the shown state (`dev["occ"]`, `dev["st"]`, the occupants'
`med` through the index mirror), computes what every device **would** make and eat in `dtc` at full satisfaction, rations
each short resource, and stores per device a satisfaction `dev["sat"] = {res: 0..1}` and the multiplier `dev["mx"]`.
`work()`, `tick()` and `bg()` then scale their rates by `economy.rate(hive, dev, k)` = min over the device's `eats` of
`sat[res]` x power factor x `mx`, as this beat's settle (step 1 of the beat) left them; the stock it rationed is what the
producers put during the previous beat's `work()` (a one-beat lag: at most a second near, 20 s far; it removes every
ordering cycle between producers and consumers, and is exact when flows are steady).

```python
def settle(H, hive, dtc, now):
    h = dtc / GAME_HOUR
    eco = hive["eco"]
    occ = occupancy(hive)                     # {dev_id: [(slot, nid, med) ...]} from dev["occ"] and the index mirror
    # 1. demand: what every device would eat in h, split into care (absolute) and the rest
    demand = defaultdict(lambda: [0.0, 0.0])   # res -> [care, other]
    held, loose = held_fed(hive, occ), loose_or_penned(hive)   # the universal care draw: every held captive of a fed kind
    demand["gel"][0] += 0.025 * held * h                      # (the spouts, the fed clamp, the crowned workers' basin)
    demand["water"][0] += (0.03 * held + 0.01 * loose) * h    # (cistern units; loose and penned eat from bowls: v1)
    for dev in devices(hive):
        sp = SPECS[dev["kind"]]
        for res, rate in sp["eats"].items():
            n = active_slots(dev, sp, res, occ)            # occupied slots; per-device rates count 1; tick-gated rates (a
            q = rate * n * h                               # Thorn dose, a Bloom cycle) use the device's last `pend` record
            demand[res][0 if sp["care"] or res in CARE_RES.get(dev["kind"], ()) else 1] += q
    # 2. power (2.5) and the stored and instantaneous lines (2.2) - their own functions, same pass
    power_settle(H, hive, occ, h, now)
    lines_settle(H, hive, occ, h, now)
    # 3. stocks: supply this beat = stock now (+ what producers delivered last beat, already put in); ration
    for res, (care, other) in demand.items():
        have = stock_of(hive, res)
        c = min(have, care)
        if care > have:
            eco["debt"][res] = round(eco["debt"].get(res, 0.0) + (care - have), 4)  # care never fails: booked as debt
        left = have - c
        share = 1.0 if other <= 1e-9 else min(1.0, left / other)
        take(hive, res, c + share * other)
        eco.setdefault("share", {})[res] = round(share, 3)                    # every non-care consumer of res gets this
    # 4. satisfaction and multipliers per device (read by rate() next beat)
    for dev in devices(hive):
        sp = SPECS[dev["kind"]]
        dev["sat"] = {res: (1.0 if sp["care"] else eco["share"].get(res, 1.0)) for res in sp["eats"]}
        dev["mx"] = round(mult(hive, dev, sp), 3)                             # 2.7
    # 5. caps (stores) and stats
    for res, cap in caps(hive).items():
        if stock_of(hive, res) > cap:
            spill(hive, res, stock_of(hive, res) - cap)     # (wasted: counted as eco.stats[res+"_spill"]; the harness reads it)
```

Producers do not put into `S` in `settle`: they put in their own `work()` (`economy.put(hive, res, amount, dev)` - to the
device's tray when the kind keeps one, else straight into the bank; section 2.8). Debts are paid first from the next
production (`put` pays `debt[res]` before adding to `S`) and raise that resource's need to 1.0 while unpaid.

**Closed form.** Every rate is linear in `h` within a beat; caps and floors are applied at the end of the beat (a
producer that would cross a cap mid-beat is clipped: the clipped amount is the spill). The test (section 11, E1) runs
one 1200 s beat against 1200 one-second beats for a fixed occupancy and requires every stock and stored line within 0.01
(relative 1%) and every band transition on the same side.

### 2.5 Power v2 (per deck; `economy.power_settle`)

Constants (`economy.py`): `BASE = {"small": 0.05, "medium": 0.08, "large": 0.10}` pu a deck (hall lamps, irises, pumps);
`TAU_P = 300` clock s (a bank at 1.0 empties in 6 gh at a 1.0 pu deficit, as v1); `CELL_E = 0.05` pu-gh a lumen cell;
`DIS_MAX = 0.10 + 0.05 x strings` pu (the pile's rate); `CHG_EFF = 0.6`; trunk efficiency `T = 0.92 + 0.06 x brine`.

```python
def power_settle(H, hive, occ, h, now):
    pw = hive["eco"]["power"]
    need = [BASE[size]] * 3 ; care = [0.0] * 3
    for dev in devices(hive):
        sp = SPECS[dev["kind"]]; d = dev["deck"] - 1
        if band_idle(pw, d, sp):                                      # shed this beat (SHED band): draws nothing
            continue
        x = sp["draw"] * occupied(dev) + sp["idle"] + heat_backup(hive, dev, sp)   # (2.6: lamps when heat is short)
        need[d] += x
        if sp["care"]:
            care[d] += x
    gen = 0.0
    for dev in devices_of(hive, "dynamo"):                            # walkers on their feet (v1 st.spin rule)
        gen += 0.35 * sum(tone_f(w) * grip_f(hive, dev, w) for w in walkers(dev))
    for dev in devices_of(hive, "galvanic"):                          # a string: its closed cells in series (2.5.1)
        gen += string_output(hive, dev)
    tot = sum(need)
    lack = tot - gen * T
    dis = 0.0
    if lack > 0 and hive["lumen"] + pw["lumen_f"] > 0:                 # the battery: proportional, rate-limited, exact
        dis = min(lack, DIS_MAX, (hive["lumen"] + pw["lumen_f"]) * CELL_E / h)
        spend_cells(hive, dis * h / CELL_E)                           # fractional part kept in lumen_f
    avail = gen * T + dis
    alloc = care_first(avail, need, care, doctrine_weights(hive))     # care in full if it can; the rest in proportion
    surplus = max(0.0, avail - sum(alloc))
    if surplus > 0 and strings(hive):                                 # the pile charges cells from what is left over
        add_cells(hive, surplus * h * CHG_EFF / CELL_E)               # (cap: S cap of lumen)
    for d in range(3):
        pw["bank"][d] = clamp(pw["bank"][d] + (alloc[d] - need[d] + surplus / 3.0) * h * GAME_HOUR / TAU_P)
        pw["need"][d] = round(need[d], 4)
        pw["band"][d] = band_of(pw, d)                                # FULL / DIM / SHED / RELEASE / FAILED
    pw["gen"] = round(gen, 4)
    hive["power"] = round(sum(pw["bank"]) / 3.0, 4)                   # (legacy readers: map, debug, v1 helpers)
```

`care_first`: if `avail >= sum(care)`, each deck gets its care in full and the rest of `avail` splits in proportion to
`(need[d] - care[d]) x w[d]` (capped at each deck's need), `w[d] = 1.2` on the deck holding most of the doctrine's WANTS
kinds, else 1.0; if `avail < sum(care)`, care splits in proportion to `care[d]` and nothing else is fed.

**Bands per deck** (read through `economy.band(hive, dev)`; every powered kind reads its deck's bank `P = P[d]`):

| band | P | what happens (deck d only) |
|---|---|---|
| FULL | >= 0.6 | rates x 1 |
| DIM | 0.3 - 0.6 | rates x P / 0.6 (the power factor of `economy.rate`); lamps dim (the tile's `pw`); crowns grip x clamp(P / 0.3) below 0.3 (v1 rule, per deck) |
| SHED | 0.15 - 0.3 | kinds with `shed` <= 2 (plus the doctrine's adjustment, below) idle: their procedure runs `ease()` (no draw, no output; their occupants stay); the rest at P / 0.6 |
| RELEASE | 0.05 - 0.15 | kinds with `shed` <= 4 let their occupants go **one device a beat, lowest `shed` first** (to recovery or a ward, `devices.release(n, "power")`/`release_record`, the Cantor gets the women back); care kinds (`shed` 5) and spring-held niches hold |
| FAILED | < 0.05 (crossing down) | `devices.power_fail(hive, deck=d)`: every `needs_power` device on d releases (v1 semantics, per deck); crowns on d go slack; `pw["failed"][d] = True`, `fail_t` stamped. The bank cannot climb past 0.05 again until a **black start** (a Wright's `spark` chore at the deck's conduit trunk: charge 1.0 spent, the bank set to 0.2) **or** walkers on deck 3's wheel lift deck 3 by themselves (the Dynamo needs no power: when `failed[2]` and the wheel makes more than deck 3's need, the bank climbs and the deck un-fails at 0.1; decks 1 and 2 then need the trunk: they un-fail when their bank passes 0.1 after the black start or when deck 3 has stood un-failed 1 gh) |

`shed` per kind (registry): 1 knowledge and craft (Lattice, Mimic, Lexicon, Lathe, Mirror Hands, Memory Loom, Echo,
Skin Vat, Consoler, Murmur), 2 herd-keeping (Carousel, Lavage, Drover, Palate, Spark Gallery unless a launch is planned
within 6 gh, Tally's rounds, Carillon), 3 production (Frame, Orrery, Spinneret, Thorn, Bellows, Bloom, Loom, Organ,
Vigil 0 draw anyway, Ganglion), 4 transit and holding (Throatways, Shelf Ward lamps (the springs hold), Inmost Heart, Lung,
Stair, Galley), 5 care (Hush Cradle, Orchard, Arbour, Somnarium, Transport Rack berth). The doctrine's own WANTS kinds
count one band higher (they shed last within their band: harvest's blood kinds, labour's lines, archive's minds,
transport's holding and transit, choir's Lung, Heart, Murmur, Consoler, Ganglion, Organ).

#### 2.5.1 The Galvanic String

`string_output(dev)` = 0.075 x n x q_min x (0.85 + 0.15 nerve[3]) x salt_f, where n = closed cells (an occupied seat whose
woman is not shunted; an **empty seat is bridged by default**: the Wright's bypass plate, so a string runs with any number
of women; a seat whose woman's will opened it (`ah["open"] > 0.5`, section 7) drops the whole string for that beat unless
the seat is bridged by the player's care verb), q_i = (0.4 + 0.6 stamina_i) x (1 - clamp((strain_i - 0.5) / 0.2)), and her
cell shunts itself at strain 0.7 (n - 1, the string runs on). salt_f = 0.7 when salt is short. The String's women share:
a woman in mode `share` takes 20% of the weakest neighbour's strain rate onto her own (solidarity, section 7.6), so
q_min rises - shown on the panel.

#### 2.5.2 Release priority and the Cantor

In RELEASE the order within a band is: the device whose occupants are nearest their own exit first (their rotation was
due anyway), then the newest occupant. Every release in a brown-out is logged (`H.log`) and raises `need[power]` to 1.0
for that deck; the Cantor's next decision staffs the wheel and the String from the released women first (section 5.5).

### 2.6 Heat (per deck), delivered by the Heart

```
made     = 0.04 x (walkers + climbers + rowers) + 0.08 x yoke beams + 0.05 x (Galvanic cells / 8)       # deck 3 labour
         + 0.05 x (Thorn chairs with a fever)                                                          # deck 2
need[d]  = sum over heat consumers on deck d of their `heat` weight (registry R2) when working
deliver  = made x min(1, flow / 0.6)            # the Heart's beat moves it; a fluttering heart delivers less
share[d] = need[d] / sum(need)                  # it goes where it is needed
heat[d]  = clamp(deliver x share[d] / need[d])  (1.0 where need[d] = 0)
```

Consumers read `heat_f = 0.6 + 0.4 x heat[d]` (growth: Cocoon geodes, Skin Vat faces, vines' gel, Bloom flasks, Arbour
resin cure, rest niches' mending) or a comfort rule: the Shelf Wards (18 C or more), the Orchard's couches, the
Somnarium, the Consolers' effigies and the Lavage's warm arches **must** stay warm (care): when `heat[d] < 0.7` their
floor lamps draw power instead (`heat_backup`: +0.002 pu a niche, +0.004 a couch or bed, +0.01 a Lavage arch row,
+0.005 an effigy) - a heat shortage becomes a power cost on that deck, never a cold captive.

### 2.7 Multipliers (`economy.mult(hive, dev, sp)`), the product clamped to 0.6..1.4

| factor | value | applies to (registry `mult`) |
|---|---|---|
| rhythm | 0.85 + 0.25 rhythm | every device with an output |
| perfusion | 0.85 + 0.3 clamp(S["haem"] / haem_need_2d) | flesh kinds: frame, cocoon, cradle, organ, vine, bellows, bloom, lung, inmost |
| tone | 0.7 + 0.3 tone (dynamo, stair, galley, yoke); 0.8 + 0.2 tone (loom) | labour (per worker, inside the output sum) |
| anatomy | 1 + 0.1 anatomy | body kinds' yields (frame, orrery, spinneret, bellows, bloom, thorn press) inside their own stops |
| hands | 1 + 0.3 hands[crafting] (looms); 1 + 0.3 hands[medicine] (arbour, cradle mending) | as written |
| upgrade | 1 + 0.1 x dev["up"] (0..2) | the upgraded device |
| calm | 0.8 + 0.2 calm[d] | fear-sensitive: frame gem quality, orrery, organ chord, lung pacers, inmost |
| heat | 0.6 + 0.4 heat[d] | growth processes (2.6) |
| fault | 0.5 while `dev["fault"]` | the device |
| grip | 0.85 + 0.15 nerve[d] | crowned labour (inside the output sum) |

### 2.8 Logistics v2: trays, belts, gullets, capsules, the Vault Hall, the hoard

**Two kinds of goods.** Fungible hive products are **counts** in `S` (the truth for the economy). Real things taken from
people (strips, hauls, raids: a named ring, a loaf, a knife) are **items** in the **hoard**, `hive["vault_q"]` generalised:
a bounded list (`Q_MAX` 400 stacks) of item dicts with their identity (`owner`, `from`). The physical vault chests in the
Vault Hall (deck 1) are a **mirror** of both, for the player to see and loot.

**Trays.** A solid product is made into its device's tray first: `dev["tray"] = {res: n}`, at most `TRAY_MAX` (bobbins 6,
vials 12, flasks 3, salt 10, slates 1, resin 4, parts 4 as v1). The tray empties into the deck's gullet when the belt
carries it (torque >= 0.3: within the beat, `economy.put` to `S`), or when a Drone collects it (`collect` chore), or by
itself after `TRAY_H` = 2 gh out of the world (the unseen fallback; v1 loom uses 3 gh, kept). Fluids (haem, ichor) go by
vein straight into their bank; the device shows a local flask level (`st.fl`) the player can loot (a Haem Flask taken = 1
unit out of `S["haem"]`). Gel goes into the vines' pods (`st.pods`, v1) and the gut's tank (`S["gel"]`); a pod below 1
draws from `S["gel"]` at its refill rate first, then refills itself.

**Gullets and capsules.** One gullet per deck (`plan["gullets"]`); goods reaching a gullet ride a goods capsule up the
Spine to the Vault Hall when pneuma >= 0.3 (pneuma 0.004 a crate; within the beat); else they wait at the gullet (a
counter `eco["gullet"][d]`, Drones carry them by the stairs: a `haul` chore, 1 crate a trip). The Cantor counts goods
waiting in trays and gullets as "in transit": visible in its needs (`pipeline`), not drawable.

**The Vault Hall mirror** (`logistics.mirror(hive)`, every 5 real s while the player is within 96 m of the Vault Hall's
anchor, else nothing):
1. For each vault chest tile (stable order of `hive["a"]["vaults"]`), the contents it should show: a fixed layout of
   stock keys (`VAULT_LAYOUT`: chest 0 gems and geodes, 1 parts, 2 vials and flasks, 3 salt, resin, slates, bobbins,
   4.. the hoard FIFO), one stack per key of `min(stock, stack size)` items (`I.make(key)`; gems by the quality mix the
   frame made, recorded in `S` as a sub-dict `S["gems_q"] = {key: n}`).
2. Write the chest's `inv` if it differs from what it holds now **and** what it holds now equals what was last written
   (`tile["mir"]`, a list of `[key, n]`).
3. Reconcile: if the chest holds fewer of a key than `tile["mir"]` says, the difference was taken - by the player (the
   only one who opens hive chests: captives never pick hive goods, `hooks.item_ok`): `S[key] -= taken` (for the hoard:
   the items by identity), `eco["stats"]["looted"][key] += taken`, and `alien_mind.on_alarm(H, hive, "loot", None,
   by=player, pos=chest)` once per 30 s. Anything the player put in becomes hoard (food into the gut's queue).
Out of the player's reach nothing is written: the mirror costs nothing far away.

**The hoard's router (the Lexicon Well).** `logistics.route(hive, n)`: the Lexicon Well, while a woman answers, routes up
to 10 hoard items a gh: food -> `S["food"]` (its nutrition kept), tools -> `S["tools"]`, medicine (salves, bandages, potions
whose effects heal) -> `S["medicine"]`, coins -> `hive["money"]` (the Masks' cover purse), valuables (gems, rings,
trinkets) -> a Mask's lure bait (the hoard keeps them tagged `bait`). Without a Lexicon Well (small hives may not build
it) a Drone's `sort` chore at the Vault Hall routes 3 items a gh with no study. Every route keeps the item's identity in
`eco["stats"]["routed"]` (bounded) so a looted Lexicon tray can return a person's thing to them.

**Vault-read API** (`logistics.py`, all on the game thread, O(keys)):

```python
def stock_items(hive, key) -> int            # S[key] (+ hoard count for hoard keys)
def take(hive, key, n, why) -> int           # remove up to n (hoard: FIFO by identity); returns how many
def put(hive, key, n, dev=None)              # = economy.put: tray first if the kind keeps one, else the bank; pays debt
def hoard_add(hive, items, why)              # strips and hauls (v1 store() becomes this)
def hoard_route(hive, n_max) -> list         # the Lexicon Well's or the Drones' routing (above)
def mirror(hive) ; def reconcile(hive)       # the Vault Hall view (player-near only)
```

### 2.9 The economy API other modules call (CONTROLS, CLIENT, devices)

```python
ECO.level(hive, "sap")                 # a hive line;  ECO.level(hive, "heat", dev) a per-deck line at dev's deck
ECO.power_at(hive, dev) -> 0..1        # dev's deck bank (v1 hives: hive["power"])
ECO.band(hive, dev) -> "full"|"dim"|"shed"|"release"|"failed"
ECO.rate(hive, dev, k) -> 0..1.4       # satisfaction x power factor x multiplier: every v2 procedure scales by this
ECO.put(hive, res, amount, dev=None) ; ECO.draw(hive, res, amount, care=False) -> got
ECO.sabotage(H, hive, dev, what, by)   # a verb's lasting effect on a line or stock (CONTROLS calls; table 4.4 R7)
ECO.take_loot(H, hive, dev, key, by)   # a loot verb: from the tray/flask, counted, the alarm through on_alarm(by=player)
ECO.needs(H, hive) -> {res: 0..1}      # the Cantor's need vector (also for panels: "the hive needs ...")
ECO.view(hive) -> dict                 # lines, banks, bands, stocks with caps, debts (for panels and the map)
```

### 2.10 The care floor (why the economy can never kill)

Care consumption (registry `care = True` kinds, and the `CARE_RES` of others: drinking water, the fed clamp's gel, a
care device's power, the comfort warmth) is drawn **first and in full**; if the stock lacks it, the difference is booked
as `debt[res]` (the woman still gets it: wave 0's fed clamp holds her hunger and thirst under FED_MAX whatever the
stock), the resource's need is 1.0 until the debt is paid, and **non-care consumers of the same resource get nothing**
that beat. A debt older than a game day (`debt_t`) makes the Cantor (a) stop takings (`next_take` pushed a day), (b) move
women from berths to Shelf Wards or vice versa toward whichever is cheaper in the short resource, (c) staff the line that
pays it as care-critical (fit thresholds relaxed to the kind's own floors, section 5.5). The vital floor (wave 0) stays
the last guarantee for bodies; the economy never puts a body near it on its own.

### 2.11 Sabotage and loot: their lasting effects (applied by `ECO.sabotage` / `ECO.take_loot`)

Each player verb is CONTROLS' (names, sequences, `act()`); its economic effect is one of these, by key (registry R7):

| effect key | does | until |
|---|---|---|
| `stop` | the device's `st.on = False` (idle; occupants stay; no output) | a Wright's `restart` chore |
| `jam` | as stop, and `dev["jam"] = True`: a Wright's `unjam` (5 s) | unjam |
| `line_zero:<line>:<h>` | the line held at its floor for h game hours (e.g. `line_zero:pneuma:2` the Lung stilled, `line_zero:sap:1` relief valve) | h, or a Wright's chore |
| `stock_spoil:<res>:<n>` | n of a stock lost (a cracked reservoir, a flooded column, a soured crop) | - |
| `stale:<what>` | knowledge made stale (cloud a ledger entry: her `ledger[nid]["t"] = 0`; salt the record: the last hour of lexicon; smear a slate: designs progress 0; scramble a spool) | - |
| `lockout:<h>` | a Throatway station or a Carillon pattern refused for h game hours | h |
| `false_sum` | the Lattice's next sum false: the next mission fails | the next mission |
| `nerve_zero:<d>:<h>` | a Ganglion grounded: nerve[d] 0, crowns on d slack, no restarts by order | h |
| `break` | `dev["broken"] = True` (only with nobody held or after a safe release; the guard checks) | regrowth |

Every effect raises the alarm through `alien_mind.on_alarm(H, hive, "sabotage", None, by=player, pos=dev["a"])` (creative
mode silent) with the level the verb declares, logs once, and opens the repair chore. Loot removes the counted amount
from its stock (`take`) and gives the item.

### 2.12 No dead ends (the proof, and the test that keeps it)

`kindspec.flow_graph(tier="A")` builds the bipartite graph resource <-> kind from `makes` and `eats` (plus the knowledge
readers) restricted to tier-A kinds and the 14 existing kinds; the test E-ND requires: every resource in `RESOURCES` has
>= 1 producer and >= 1 consumer among tier-A kinds (or the hive's units for `serum`, `ichor`, `charge`, `towndust`),
every tier-B/C kind's resources too within the kinds a large hive builds, and no resource is produced only by kinds a
small hive never builds unless a fallback producer exists (`gel`: vines; `salt`: Palate is tier A; `designs`: the
Cantor's own plan at x1.5 materials). It also requires every old dead end to have a consumer now:

| old dead end | its sink now |
|---|---|
| gems, geodes | growth cores, coil and glass repairs, the Arbour's bone dust, lure bait |
| parts (`hive["parts"]`) | repairs, growth, crowns, capsules (and `hive["parts"]` becomes a mirror of plates + silk) |
| money (`hive["money"]`) | the Masks' cover purse: a lure mission spends 2-6 coins (town_watch `trade lure`), a Mask's lodging |
| stolen goods | the Lexicon Well's router: food, tools, medicine, coins, bait |
| `known_places` | the Reckoning Lattice's sums and raid targets (pruned at 20 days, cap 64) |
| `stats` | the harness and `ECO.view` (still not a decision input: they are counters) |

---------------------------------------------------------------------------------------------------------------------
## 3. Repair, growth and decline (`sentient/hollow/growth.py`)

### 3.1 Wear, faults, broken

```python
WEAR_DAYS = 12.0                       # active game days from new to a fault (tuned: ~1 fault/device/12 active days)
def wear_step(hive, dev, sp, h):
    if dev.get("broken") or dev.get("fault"):
        return
    active = occupied(dev) / max(1, dev["slots"]) if sp["slots"] else (1.0 if dev_working(dev) else 0.0)
    rate = (0.3 + 0.7 * active) * (1.0 + 0.5 * (1.0 - L["rhythm"])) / (WEAR_DAYS * 24.0)
    dev["wear"] = round(min(1.0, dev.get("wear", 0.0) + rate * h), 4)
    if dev["wear"] >= 1.0 or flaw_due(dev, now):           # a designer's flaw surfaces as a fault (section 7.4)
        dev["fault"] = True ; dev["fault_t"] = now ; open_chore(dev, "repair")
```

* A **fault** halves the device's output (`mult` x0.5), shows on its panel and tile (`st.fault = 1`) and opens a Wright
  `repair` chore: 1 clot-silk + 1 chitin plate (+ 1 gem for glass and coil kinds: Dynamo, Galvanic, Spark Gallery, Vigil,
  Orrery; + 1 neural silk for neural kinds: Ganglion, Lattice, Lathe, Mirror Hands, Memory Loom, Vigil); 6 s in the world
  (`HollowTend`), 0.2 gh unseen; wear back to 0. Without the materials the chore waits (the need for clot-silk/plates is
  then 1.0).
* A **break**: a fault left 2 game days (`now - fault_t >= 2 GAME_DAY`), or a sabotage `break` (empty device only - the
  verb guard and CONTROLS' sequence check), or the anchor block broken (v1 `on_block_broken`). `dev["broken"] = True`,
  `dev["broken_t"] = now`, occupants released `"gone"` (v1). **Never broken forever in a v2 hive**: a Wright's `regrow`
  chore: 1 bloom + 2 clot-silk, 0.5 game day of work at the device (the Wright stands at it in the world for 20 s and the
  regrowth then runs in `work()`: `st.regrow` 0 -> 1 over 0.5 day); at 1 the device is new (`broken` False, `on` True,
  wear 0), its anchor block re-placed by a tracked edit if missing (`World.set` with cause `("hollow", "regrow")` - a
  touched chunk; LAYOUT confirms the edit path), `index_hive` refreshed. v1 hives keep `broken` forever.
* Walls: a broken hive block (v1 `on_block_broken` non-device) adds `{"cell", "bid", "meta", "t"}` to
  `eco["growth"]["walls"]` (cap 64); a Wright's `wall` chore puts it back with 1 plate (a tracked edit).

### 3.2 Growth into reserved alcoves (v2 only)

LAYOUT reserves alcoves in the plan (`plan["alcoves"]`: dormant pre-stamped shells, each with the kinds it can take) and
provides `H.grow_device(hive, alcove_id, kind)`. The economy decides **what** grows and **when**, and pays for it:

```
eco["growth"]["queue"] = [{"alc": "<alcove id>", "kind": k, "t": queued, "paid": False, "prog": 0.0, "by": nid|None}]
cost  = 3 bloom + 6 plates + 2 silk + 1 core (a gem or a geode) + 1 design (the Lathe's plan) -- without a design:
        the Cantor's own plan: x1.5 plates and silk, and it may only pick from the kinds already built in this hive
time  = 1 game day of a Wright's work (prog 0..1 in growth.step while a Wright is assigned; unseen: any Wright of the hive)
cap   = small 4, medium 6, large 8 grown devices a hive (eco["growth"]["grown"])
```

**What grows** (`growth.plan(H, hive)`, called by the Cantor every game day): the kind with the highest **persistent
bottleneck** score over the last 3 game days = mean over the beats of `need[r]` for the resources r it makes, x (1 + 0.5
if the hive's doctrine wants it), restricted to kinds an alcove can take (`alcove["kinds"]`) on any deck, and to kinds
with fewer than `CAP_GROW[kind]` (2 each). A design from the Mind's-Eye Lathe names the kind and the alcove
(`designs` 1 spent); the hive's own plan picks the same way. The queue holds at most 2 entries. When paid (all materials
taken at once when available), the Wright's `grow` chore runs; at 1.0 `H.grow_device` wakes the shell (record, tile,
index) and the caps of its stores are recomputed. Growth is logged and shown on the Root Bloom's panel ("next: a second
Haem Orrery, west hall").

### 3.3 Upgrades (designs)

A design may instead **upgrade** the bottleneck device (the device of the bottleneck kind with the most use): `dev["up"]`
+1 (max 2): output x1.1 each. A Wright's `upgrade` chore, 0.5 gh, 1 design + 1 plate. A design carries its designer's
flaw (her will `flaw`, section 7.4): `dev["flaw"] = {"t": now + U(2, 5) game days, "by": nid}` - the fault surfaces then.

### 3.4 Decline and dormancy

Decline is the sum of real shortfalls, not a script. The hive's **capacity and reach shrink** when:

| cause | effect |
|---|---|
| unmended faults (clot-silk or plates short) | output halved per faulted device; after 2 days they break |
| no serum | blighted units: missions slower, Masks' faces fail, more ichor drunk (section 2.3) |
| no charge | no launches, no black starts |
| a deck failed for a game day (`decline.dark_t[d]`) | its holds stay released (the women go to the other decks' wards, or pens, by the Cantor); its devices take wear x2 (damp, cold) |
| a heart left stopped (no woman in the Inmost Heart for a game day) | flow 0.1: every heat process at x0.64; the hive stumbles (decisions x1.2) |
| the Cantor dead with no Keeper to succeed (v1 `_succession` finds none) | reach sinks to 0.1; crowns slack; no orders: the background moves nobody |
| captives fewer than 10% of capacity for 3 game days | takings speed up to `TAKE_GAP` min 0.5 game day; nothing else changes |

A hive with **no units, or no captives and nothing running** (no device working for 3 game days: `decline.idle_t`), goes
dormant: `hive["dead"] = True` (finally written), its devices `on = False`, its beat skipped, its map marker greyed
(`hive_list` alive False). A dormant hive is never woken by the economy (a later design may let a ship re-found it).

---------------------------------------------------------------------------------------------------------------------
## 4. The per-kind contract: the KindSpec registry (`sentient/hollow/kindspec.py`)

### 4.1 What it is and how the code reads it

One plain-dict declaration per kind, validated at import by `_K(**fields)` (unknown field -> `ValueError`; missing field ->
the default below), JSON-serialisable (tuples become lists in the dump), no code objects: behaviour that needs code lives
in the kind's `dev_<kind>.py` and is **named** here (a hook name, a DSL rule). `kindspec.py` imports nothing from the
package, so a test, a tool or the browser harness can load it without a world.

```python
from .kindspec import SPECS, spec            # spec(kind) -> dict (KeyError for an unknown kind: never silently empty)
class Kind:                                   # devices.py (wave 0 attributes kept)
    @property
    def sp(self): return SPECS.get(self.kind)        # None for "base"
```

The bones in `dev_basic.py` take `label`, `noun`, `describe`, `pose`, `slots`, `touches`, `free_label`, `free_s`, `draw`,
`warmth`, `exertion`, `fed`, `stasis`, `holds`, `capacity`, `recovery`, `verbs`, `needs_power`, `med_drift`,
`conscious_floor` **from the spec** (`dev_basic.from_spec(cls)`, a class decorator), so the registry is the single source
and `Kind`'s class attributes are a cache of it. The existing 14 kinds' rows hold today's values (they are copied from
`dev_basic.py` and the v1 tables at the time of the change; the sync test R-V1 compares).

### 4.2 The schema (every field; default; owner; read by)

| field | type, default | owner | read by |
|---|---|---|---|
| `key`, `name`, `noun`, `describe`, `alien` | str | ECON (from selection) | panel, logs, lines `{device}`, docs |
| `gen` | tuple of hive generators that build it, `(2,)` for new kinds, `(1, 2)` for the 14 | ECON | blueprint, tests |
| `module`, `hooks` | `"dev_<key>"`; a tuple of the procedure's extension methods the framework, the castes and the Cantor call by name (`restart`, `unjam`, `collect`, `turn`, `elute`, `cut`, `scores`, `feel`, `body_text`, `rotate`, `string_output`...): each must exist on the registered kind (R-2) | ECON | `kind_ext`, `chores.do`, `captive_mind`, the sync test |
| `tier` | `"A" \| "B" \| "C" \| "old"` | ECON | the doctrine table |
| `deck`, `hall` | `1\|2\|3\|"every"\|"surface"`, room key str | LAYOUT (values here are the selection's; LAYOUT confirms names) | plan builder, `dev["deck"]`, the ambient record |
| `place` | `{"counts": (s, m, l), "plus": {doctrine: n}, "large_only": bool}` | ECON proposes, LAYOUT caps by geometry | plan builder; blueprint test |
| `block` | `{"label", "shape", "rgb": (r,g,b), "light"}` | LAYOUT (shape, light) / CLIENT (rgb) | `blocks.HOLLOW_DEVICE_DEFS` row (appended in registry order, section 4.6) |
| `slots`, `holds`, `capacity` | int 1, True, True; fixtures `0, False, False` | ECON | framework, capacity, the Cantor |
| `pose` | str or tuple of str per slot | CLIENT | snapshot `hold.k`, `poses.js` |
| `crowned` | bool False | ECON | `devices.CROWNED` (derived: `tuple(k for k in SPECS if SPECS[k]["crowned"])`), every site of map_economy 5.4 |
| `recovery` | None or `{"treats": (vitals and med keys), "prio": 1..3, "rates": {med: per gh}}` | ECON | the vital floor's choice (section 8.2), the Cantor's exits |
| `care` | bool False | ECON | power care-first, stock care-first, shed band 5 |
| `draw`, `idle`, `needs_power`, `shed` | float pu a slot, float pu a device, True, 1..5 | ECON | power v2 |
| `makes` | `{res: rate}` (+ `"_how"`: a hook name when the rate is not a plain per-slot rate) | ECON | settle (pipeline), the Cantor's wants, the no-dead-ends graph |
| `eats` | `{res: rate}` | ECON | settle (demand, rationing) |
| `stores` | `{res: cap contributed}` | ECON | caps |
| `heat` | float: heat need weight when working | ECON | heat (2.6) |
| `mult` | tuple of factor names (2.7) | ECON | `economy.mult` |
| `tray` | `{res: TRAY_MAX}` | ECON | logistics (2.8), loot |
| `st` | `{key: step}`: the tile's shown state and its push steps (`shown()`) | ECON (keys) / CLIENT (use) | the browser's visuals, the panel |
| `session` | `{"cap_h", "min_h", "kind": "session"\|"shift"\|"stay"\|"pass"\|"appointment"\|"hold"\|"transit"}` | ECON | the Cantor's rotation, the vital floor |
| `exit` | list of `(rule, to_kinds, why)` - DSL (4.3) | ECON | `cantor` exits (v1 `_stock` rows and v2) |
| `entry` | DSL rule: the woman may be put in (her condition) | ECON | the Cantor's fit gate, `first_station` filter |
| `fit` | `{"apt": [(term, weight)], "hist": history keys}` | ECON | `alloc.fit` |
| `med` | `{field: {"in": rate a gh, "cap": max}}`: what it raises | ECON | the procedure (rates), the fuzz bounds |
| `stops` | DSL rule list: the device's own floors (it eases itself) | ECON | the procedure (`ease` gate), the ladder test (8.1) |
| `body` | `{"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7), "touches": [(part, kind, i)], "stasis": False, "conscious_floor": 0.0}` | ECON | framework `_body` (temp_band replaces the fixed clamp), G1 |
| `chores` | list of ChoreSpec (6.3) | ECON | the chore index |
| `verbs` | `{verb: class}` | CONTROLS | wave 0 guard (`Kind.verbs`), G2 |
| `effects` | `{verb: effect key}` (2.11) | CONTROLS fills from ECON's list | `ECO.sabotage`, `take_loot` |
| `mind` | MindSpec (7.1) | ECON | `captive_mind` |
| `social` | `{"adjacent": "row"\|"ring"\|"tier"\|"pair"\|"string"\|None, "range": m, "channel": "whisper"\|"knock"\|"tap"\|...}` | ECON | social.py |
| `amb` | ambient contributions `{"sound": name, "light": name}` | ECON / CLIENT | ambient.py, fx |
| `doctrine` | `{"wants": {doctrine: weight}, "gate": gate name}` | ECON | the Cantor, intake |

### 4.3 The predicate DSL (exit, entry, stops) - data, testable, JSON

A rule is a list of clauses, ANDed; a clause is `[path, op, value]`; a list of rules in `"any"` is ORed:

```python
["med.plasma", ">=", 0.55]                 # her lasting med (index mirror or record)
["body.blood_loss", ">=", 0.12]            # her live body (in the world only; out of it the clause is False)
["ah.sess", ">=", 2.9]                     # her hold record (session counters the procedure keeps)
["dev.st.press", "==", True]               # the device's shown state
["hive.alarm", ">=", 0.4] ; ["held_h", ">=", 8]   # hive fields; hours in this device (the v1 'since', now used)
{"any": [rule, rule]}                      # OR
```
`kindspec.test(rule, ctx)` with `ctx = {"med", "body" (or None), "ah", "dev", "hive", "held_h", "now"}`; missing paths read
as the field's documented default (`med.hb` 0, `med.tone` 0.8, ...); unknown paths raise at import (the validator walks
every rule against `PATHS`). The v1 exit rules become rows, e.g. the frame: `[[["med.plasma", ">=", 0.55]], ["cradle",
"berth"], "drained"]` (v1) and `["orchard", "cradle", "berth"]` in v2 hives (`exit_v2` overrides `exit` for gen 2).

### 4.4 The registry, by aspect

The tables below are the registry's values (the selection's numbers, refined where the economy model required it; each
refinement is marked `*` with its reason in section 10.3). The four aspects that belong to the minds and the castes are
in section 7 (R5: MindSpec) and section 6 (R6: chores).

#### R1 - identity, placement, slots, poses, roles

Hall keys are the selection's halls as room keys (LAYOUT confirms the names). `pose` names are proposals for CLIENT
(`hold.k`; a tuple is per slot). Block shapes: `carpet` walk-on, `stool`/`chair` seats, `chain` hanging, `cube` machine
(LAYOUT confirms with the stand cells).

| key | name | deck / hall | tier | slots | pose (hold.k) | crowned | recovery | block |
|---|---|---|---|---|---|---|---|---|
| `carousel` | Grading Carousel | 1 / intake_hub | A | 6 | `carousel` (standing on a turning plate) | - | - | cube 7 |
| `tally` | Tally Spindle | 1 / count_room | A | 0 fixture | - | - | - | cube 9 |
| `shelfward` | Shelf Ward (a tier of ten) | 1 / shelf_wards | A | 10 | `niche` (free: sit, lie, curl, stand at the grille - by her mode) | - | - | cube 4 |
| `censer` | Lull Censer | 1 / shelf_wards (over a gallery) | A | 0 fixture | - | - | - | chain 5 (+ a floor console cube) |
| `carillon` | Calling Carillon | 1 / bell_well | B | 0 fixture | - | - | - | cube 6 |
| `lavage` | Lavage Colonnade | 1 / intake_lane | B | 4 | `lavage` (walking the moving floor) | - | - | carpet 6 |
| `drover` | Drover's Ring | 1 / paddock | B | 6 | `drover` (walking at an arm; the weak at the bar) | - | - | chain 5 |
| `consoler` | Consoler | 1 / ward and hub alcoves | C | 1 | `consoler` (seated, her left hand under its fingers) | - | - | stool 5 |
| `mimic` | Mimic Glass | 1 / atelier_faces | C | 1 | `mimic` (seated upright facing the glass) | - | - | chair 5 |
| `lexicon` | Lexicon Well | 1 / atelier_faces | C | 1 | `lexicon` (seated at a lectern-chair) | - | - | chair 5 |
| `ignition` | Spark Gallery | 1 / flight_works | A | 4 | `ignition` (standing, hands on a globe) | - | - | cube 8 |
| `lung` | Choir Lung | 1 / breath_hall (column head) | A | 6 | `lung` (reclined throne, mask) | - | - | cube 6 |
| `orrery` | Haem Orrery | 2 / sanguine_hall | A | 1 | `orrery` (reclined 35 degrees) | - | - | chair 6 |
| `spinneret` | Clot Spinneret | 2 / mill_gallery | A | 1 | `spinneret` (standing, arms low and out) | - | - | carpet 5 |
| `thorn` | Fever Thorn | 2 / warm_gallery | A | 1 | `thorn` (reclined in the trunk's chair) | - | - | chair 6 |
| `bellows` | Ichor Bellows | 2 / lower_ward | A | 1 | `bellows` (lying supine, sleeves) | - | - | carpet 5 |
| `bloom` | Root Bloom | 2 / root_hall | A | 1 | `bloom` (lying supine, trough-bed) | - | - | carpet 6 |
| `orchard` | Replenishment Orchard | 2 / recovery_wing | A | 6 | `orchard` (reclined 30 degrees) | - | water, food, blood (haem), cold; prio 1 | cube 6 |
| `arbour` | Mending Arbour | 2 / recovery_wing | A | 2 | (`arbour`, `healer`) - patient reclined; healer at the board | - | injury (bleeding, fracture); prio 1 for blood when a part bleeds | carpet 6 |
| `inmost` | Inmost Heart | 2 / column_mid | A | 1 | `inmost` (reclined in the hammock) | - | - | cube 8 |
| `lattice` | Reckoning Lattice | 2 / choir_crown | C | 6 | `lattice` (seated upright, filaments on the hair) | - | - | cube 7 |
| `murmur` | Murmur Conduit | 2 / choir_crown | C | 1 | `murmur` (seated in the cowl) | - | - | chair 5 |
| `galvanic` | Galvanic String | 3 / coil_hall | A | 8 | `galvanic` (seated, forearms in troughs) | - | - | cube 8 |
| `stepmill` | Endless Stair | 3 / mill_hall | A | 6 | `stepmill` (climbing in place) | yes | - | cube 6 |
| `galley` | Galley | 3 / galley_hall | A | 8 | `galley` (seated rowing) | yes | - | cube 6 |
| `yoke` | Twin Yoke | 3 / well_hall | A | 2 | `yoke` (standing, the bar across the shoulders) | - | - | cube 5 |
| `palate` | Palate | 3 / gut_hall | A | 1 | `palate` (reclined, head on a rest) | - | - | chair 5 |
| `somnarium` | Somnarium | 3 / night_ward | A | 4 | `somnarium` (lying supine) | - | energy, strain (labour) ; prio 1 for spent workers | cube 4 |
| `mindseye` | Mind's-Eye Lathe | 3 / wrights_studio | C | 1 | `mindseye` (reclined 30 degrees) | - | - | chair 6 |
| `mirrorhands` | Mirror Hands | 3 / atelier_hands | C | 1 | `mirrorhands` (seated, forearms forward) | - | - | stool 5 |
| `throatway` | Throatway station | every / stations | A | 1 | `capsule` (curled in the capsule) | - | - | cube 7 |
| `vigil` | Vigil Lantern | every / long_throat | A | 1 | `vigil` (standing in the glass) | - | - | carpet 11 |
| `ganglion` | Ganglion relay | every / column_landing (+ hall knots) | B | 1 | `ganglion` (seated, palms on plates) | - | - | chair 7 |
| `berth` | Transport Rack Berth | 1 / racks (beside the wards) | old | 1 | `berth` | - | last resort: any vital (stasis stops her clock); prio 3 | carpet 4 |
| `frame` | Harvest Frame | 2 / sanguine_hall | old | 1 | `frame` | - | - | carpet 5 |
| `cocoon` | Lithic Cocoon | 3 / deep_rock | old | 1 | `cocoon` | - | - | carpet 4 |
| `loom` | Labor Loom | 3 / loom_hall | old | 1 | `loom` | yes | - | stool 3 |
| `memory` | Memory Loom | 1 / atelier_faces | old | 1 | `memory` | - | - | chair 5 |
| `cradle` | Hush Cradle | 2 / recovery_wing | old | 1 | `cradle` | - | every vital (sedation, x3 mending); prio 2 | chain 6 |
| `organ` | Choir Organ alcove | 2 / choir_crown | old | 1 | `organ` | - | - | carpet 6 |
| `dynamo` | Lumen Dynamo | 3 / coil_hall | old | 3 | `wheel` | yes | - | cube 8 |
| `maw` | Sorting Maw | surface / hood | old | 1 (no capacity) | `maw` | - | - | carpet 5 |
| `vine` | Nutrient Vine | 1 / breath_hall, 3 / gut_hall | old | 0 fixture (1 in v1 specs) | - | - | - | chain 5 |
| `echo` | Echo Cistern | 1 / atelier_faces | old | 1 | `echo` | - | - | carpet 5 |
| `skinvat` | Skin Vat | 1 / atelier_faces | old | 0 fixture | - | - | - | cube 7 |
| `rest` | Rest Niche | 2 / mending_hall, surface quarters | old | 0 fixture | - | - | - | carpet 3 |
| `nexus` | Cantor's Dais | 2 / choir_crown | old | 0 fixture | - | - | - | carpet 9 |

The Arbour's second slot is the **healer's**: a captive with healing skill works at the board (working pose, not held by
force: soft loops, she may stop); the patient slot is the arbour's procedure. `capacity` excludes `maw`, `throatway`
(transit), `carousel`, `lavage`, `drover`, `consoler`, `orchard`, `somnarium`, `arbour` (passes and recovery are not where
the hive keeps stock): takings are gated by the holding capacity, as the selection's "Shelf Ward niches are the one
pen-capacity definition" intends (with berths, pens and the production slots).

#### R8 - doctrine, counts, wants, gates (the per-doctrine x size table LAYOUT's plan builds)

Counts are devices (small, medium, large) before the doctrine's PLUS; a kind of tier B is built in a small hive only when
its doctrine names it, a tier-C kind in a medium hive only when named; a large hive builds all 33. `W` = the doctrine's
want weight (1.3 for its WANTS kinds, 1.0 otherwise; the identity floor 0.3, section 5.3).

| key | counts s/m/l | harvest | labor | archive | transport | choir | named by (order) |
|---|---|---|---|---|---|---|---|
| throatway | 4/6/8 | | | | +2 | | |
| vigil | 6/10/14 | | | +4 | | | |
| lung | 1/1/1 | | | | W | W | |
| inmost | 1/1/1 | | | | | W | |
| carousel | 1/1/1 | | | regrade 2 days | W | | |
| tally | 1/1/1 | | | | | | |
| shelfward | 2/4/6 tiers | | | | +2, W | | |
| censer | 1/2/2 | +1 | | | +1 | | |
| ignition | 1/1/1 | | | | +1 (large), W | | |
| orrery | 1/2/3 | +2, W | | | | | |
| spinneret | 1/2/2 | +1, W | | | | | |
| thorn | 1/2/3 | +2, W | | | +1 | | |
| bellows | 2/3/4 | +2, W | | | | | |
| bloom | 1/1/2 | +1, W | | | | | |
| orchard | 1/1/2 | +1 | | | | | |
| arbour | 1/1/2 | | +1 | | | | |
| galvanic | 1/1/2 | | +1, W | | | | |
| stepmill | 1/1/1 | | +1, W | | | | |
| galley | 1/1/1 | | +1 (large), W | | | | |
| yoke | 1/2/2 | | +1, W | | | | |
| palate | 1/2/3 folds | | | | | | |
| somnarium* | **2/3/5** rows | | +1 | | | | |
| carillon | 1/1/1 (B) | | | | | | transport 1 |
| drover | 1/1/1 (B) | | | | | | labor 1 |
| lavage | 1/1/2 (B) | | | | | | harvest 1 |
| ganglion | 3/3/5 (B) | | | | | +2, W | choir 2 |
| murmur | 1/1/2 (C) | | | | | +1, W | harvest 3, labor 4, choir 1 |
| consoler | 2/3/4 (C) | +1 | | | | +2, W | harvest 2, transport 4, choir 3 |
| lattice | 1/1/1 (C) | | | W | | | archive 1, choir 4 |
| mimic | 1/1/2 (C) | | | +1, W | | | archive 2, transport 3 |
| lexicon | 1/1/1 (C) | | | W | | | archive 3, transport 2 |
| mindseye | 1/1/1 (C) | | | W | | | harvest 4, labor 3, archive 4 |
| mirrorhands | 1/1/1 (C) | | | | | | labor 2, archive 5 |
| frame, cocoon, loom, organ, cradle, memory, dynamo, berth, echo | v1 COUNTS / PLUS | frame, cocoon | loom, dynamo | memory, echo | berth | organ | (v1 DOCTRINE_WANTS order kept for v1 hives) |

`*` the Somnarium: the selection's 1/2/3 rows of 4 cannot bed the labour shifts the model needs (a bed per worker on
the sleeping shift: 8-20 workers a shift, section 10.3); 2/3/5 rows (8/12/20 beds) plus labor's +1.

Gates (intake: `first_station` v2 = the Carousel's out-gate by the allocator, the gate breaking ties): harvest the
blood gate (deck 2), labor the works gate (deck 3), archive the atelier gate (deck 1), transport the ward gate (deck 1),
choir the quiet gate (deck 2).

#### R2 - economy: draw, makes, eats, stores, heat, multipliers, tray, shown state

Per occupied slot per gh at full satisfaction unless written otherwise. `st` lists the tile's shown keys with their push
steps (`dev_cradle.shown` semantics: 0 = any change) - CLIENT animates from these; the panel reads them too.

| key | draw / idle pu, shed, care | makes | eats | stores | heat | mult | tray | `st` (step) |
|---|---|---|---|---|---|---|---|---|
| carousel | 0.01 / 0, 2 | ledger + grade per woman graded (1 gh); towndust +0.2 a newcomer; reflex +0.04 a new subject; anatomy +0.06 x novelty; a band | torque >= 0.3 (else 1/3 pace) | - | - | rhythm | bands 12 | on 0, ang 0 (0..5), gate 0 (6 ints), bell 0, jam 0, tq 0 |
| tally | 0 / 0.005, 2 | census, round lists, missing alarm | - | - | - | - | bands 12 | glyph 0.25, lit 5, dim 1 |
| shelfward | 0.001 / 0, 4 | holding; mainspring +0.004 a woman moving; disquiet; miasma | sap 0.002 a grille lift (her gel and water are the universal care draw of 2.4.1, delivered by the spouts - not counted again) | - | 0.002 a niche (comfort) | - | - | wind 0.05, lift 0, dq 0.1, mia 0.1, lamp 0, open 0 (10 bools) |
| censer | 0 / 0.005, 2 | calm[d] +0.3 while breathing (2 clock min a breath) | resin 0.25 a breath | resin 6 | - | - | resin 4 | haze 0.1, ch 0.25, swing 0 |
| carillon | 0 / 0.005, 2 | called walks (section 6.4); stillness 30 s in an alarm | sap 0.002 a grille opened by a call | - | - | - | - | call 0, ph 0.125, wedge 0 |
| lavage | 0.004 (its vapour is lumen-warmed) / 0, 2 | hygiene +0.55 a pass (0.5 gh), infect -0.1 every part, miasma down | torque >= 0.3 (the floor); **no water**: a warm, dry antiseptic vapour and warm air, absorbed and gone (the binding amendment) | - | 0.01 (warm arches, comfort) | - | - | on 0, ph 0.1, vap 0, tq 0 |
| drover | 0.002 / 0, 2 | tone +0.08 a gh to 1.0 (+0.1 to 0.7 at the bar); hope +0.02 a gh (daylight) | torque >= 0.3 | - | - | - | - | on 0, spd 0.1, arms 0 (6 ints) |
| consoler | 0.005 / 0, 1 | on her: fear -0.15 (floor 0.2), stress -0.1, hush +0.02 a gh; calm[d] +0.05 | a kept voice (echo lure with voice) or a plain hum | - | 0.005 (comfort) | - | voice-reed 1 | hum 0, hand 0 |
| mimic | 0.01 / 0, 1 | mimic +0.06 a gh; a reel a session | a Mask at the glass; lexicon[town] (better talk) | - | - | - | reel 1 | rec 0.1, mask 0 |
| lexicon | 0.01 / 0, 1 | lexicon[town] +0.08 a gh; routes 10 hoard items a gh | hoard items | - | - | - | tray: the item in hand | item 0, rec 0.1 |
| ignition | 0.01 / 0, 2 | charge +0.125 a woman x (0.6 + 0.4 calm_i) | torque >= 0.3 | charge (the pile) | - | rhythm | - | ch 0.05, belt 0, arc 0 |
| lung | 0.004 / 0.004, 4 | pneuma +0.042 a pacer; rhythm (2.2); vines x (1 + 0.12 a pacer, max x2) | water 0.05 (vine beds) | - | - | perfusion | - | br 0.1, pn 0.1, rh 0.1, sync 0.1, still 0 |
| orrery | 0.02 / 0, 3 | haem 0.58 units | salt 0.01 | haem 6 | 0.01 | rhythm, perfusion, calm, anatomy | flask 3 (bank view) | spin 0.1, bowl 0.1, fl 0.1 |
| spinneret | 0.01 / 0, 3 | clotsilk 0.667 bobbins | ichor 13.3 ml (20 a bobbin) | clotsilk 8 | - | rhythm, anatomy | bobbins 6 | spin 0.1, bob 1, thr 0.1 |
| thorn | 0.01 (0.025 pressing) / 0, 3 | serum 3 x titre doses a 3-gh press; deck-2 heat 0.05 a fever; titre course on her | towndust 0.25 a dose; water 0.02 (leaf mist) | serum 6 | - | rhythm, anatomy | vials 12 | ph 0 ("idle","dose","fever","press"), fv 0.1, load 0.1, bound 0 |
| bellows | 0.005 / 0, 3 | ichor 35 ml; lumen +1 a 150 ml | water 0.04 (her drip) | ichor 300 | 0.005 | rhythm, perfusion, anatomy | flasks 6 (bank view) | wave 0.1, fl 0.1 |
| bloom | 0.02 / 0, 3 | bloom 1 a cycle (collect 4 gh at marrow >= 0.8) | ichor 60 ml a cycle | bloom 3 | 0.02 | perfusion, heat, anatomy | flasks 3 | fl 0.1 (5 floats), ph 0 |
| orchard | 0.005 / 0.004, 5, care | recovery (8.3); transfusion | gel 0.05, salt 0.005, water 0.1 a couch; haem 1 a transfusion | - | 0.004 a couch (comfort) | - | drip flasks 6 | drip 0.1 (6 floats), pump 0.1 |
| arbour | 0.005 / 0, 5, care | fracture set at once, knit 0.133 a gh to 0.8 (6 gh); bleeding -80%; infect -0.08; bone +0.02; medicine +0.02 with a healer | geodes 1 a fracture, clotsilk 1 a dressing, ichor 10 ml a cast, medicine 1 an injury (optional, x1.3) | - | 0.01 (resin cure) | hands | splints 2, dressings 4 | set 0.1, cage 0, heal 0 |
| inmost | 0.02 / 0, 4 | flow, temper (2.2); lumen +0.125 x flow a gh | (the engine deck's waste heat: it moves it) | - | - | perfusion, calm | lumen cell 1 (the tap) | bpm 0 (band 0..4), fl 0.1, stop 0 |
| lattice | 0.005 / 0.005, 1 | reckon +0.05 a mind-gh of consensus | known towns and places (reads) | - | - | rhythm | - | sph 0.1, cons 0.1 |
| murmur | 0.005 / 0, 1 | calm[d] +0.4 x voice_q to each deck reached (-0.25 x hope slipped) | - | - | - | - | - | talk 0, veins 0 (3 bools) |
| galvanic | 0 / 0, - (makes power) | power 0.075 a closed cell x q_min (2.5.1); pile charges cells from surplus | salt 0.02, water 0.1 a running string; charge 0.2 a restart | lumen 20 | 0.05 a string (made, not needed) | rhythm, grip | lumen cells (pile view) | n 1, v 0.05, run 0, open 0, pile 0.1 |
| stepmill | 0.005 / 0, 4 | torque 0.15 a climber x tone_f x grip_f; waste heat 0.04 | crowns (one a climber) | - | - | rhythm, tone, grip | - | spin 0.1, jam 0 |
| galley | 0.005 / 0, 4 | sap +0.055 a rower x tone_f x grip_f; waste heat 0.04 | crowns | - | - | rhythm, tone, grip | - | stroke 0.1, sap 0.1, relief 0 |
| yoke | 0 / 0, - | water +8 units a beam (both ends) x (0.7 + 0.3 bond) x (0.7 + 0.3 tone_mean); waste heat 0.08 | - | water cap +20 a beam | - | rhythm | - | stroke 0.1, lock 0, bias 0.25 |
| palate | 0.005 / 0, 2 | gel 0.04 a nutrition point digested (4 items a gh a fold) x (1 + 0.5 gel_q); salt 0.03 a fold-gh (x0.5 without a taster) + 0.03 an item; gel_q +0.02, home[town] +0.05 a gh with a taster | food items; water 0.05 | salt 6, gel 10 | - | heat | gel portions 4, salt 10 | peri 0.1, cup 0, batch 1 |
| somnarium | 0.005 / 0, 5, care | recovery (8.3); `shift` clock (the first built keeps it) | - | - | 0.004 a bed (comfort) | - | - | shift 0, canopy 0.1, cut 0 |
| mindseye | 0.02 / 0, 1 | designs +0.15 x (0.5 + mind) x (1 + 0.3 craft) | tools 1 a design | designs 3 | - | rhythm | slate 1 | prog 0.1, slab 0 |
| mirrorhands | 0.01 / 0, 1 | hands[skill] +0.25 x fidelity | - | - | - | - | spool 1 | rec 0.1, sk 0 |
| throatway | 0 / 0.002, 4 | transit (5-20 clock s a trip) | pneuma 0.02 a trip; sap 0.001 a dock; plates 1 a 40 trips | - | - | - | goods capsule (lootable) | dock 0, who 0, press 0.25, lock 0 |
| vigil | 0 / 0, - | light 6-14; sightings; lumen +0.125 a gh (a cell a shift) | water 0.005 (her spout), heat (warm vent: comfort 0.002) | - | 0.002 | - | lumen cell 1 | lt 1, av 0, relay 0, shade 0 |
| ganglion | 0.01 / 0, 3 | nerve[d] | (the Vigils' relays pass through) | - | - | - | - | ng 0.1, feel 0, spark 0, ground 0 |
| berth | 0.01 / 0, 5, care | holding (stasis) | - | - | - | - | - | fog 0.05, on 0 (v1) |
| frame | 0.02 / 0, 3 | plasma -> a gem a 250 ml, lumen +1 a gem (v1) | - | - | - | rhythm, perfusion, calm, anatomy | gems (v1 belt) | v1 |
| cocoon | 0.005 / 0, 3 | geodes 1-4 a crack after <= 48 held h x heat_f (v1 + heat) | - | - | 0.02 | perfusion, heat | - | v1 |
| loom | 0.005 / 0, 3 | parts 1 a seat-gh x eff: plates 0.5, silk 0.3, cells 0.2 (v2 split; v1 0.35/0.45/0.2) | crowns | - | - | rhythm, tone, hands, grip | parts 4 (v1) | v1 |
| memory | 0.03 / 0, 1 | known towns, places, lures, faces (v1) | - | - | - | - | - | v1 |
| cradle | 0.005 / 0, 5, care | recovery (v1, 8.3); resin condensate 0.02 a gh | - | - | 0.004 (comfort) | perfusion, hands | resin 4 | v1 |
| organ | 0 / 0, 3 | reach (v1) x (0.85 + 0.15 rhythm) x (0.8 + 0.2 calm) | - | - | - | perfusion | - | v1 |
| dynamo | 0 / 0, - | power 0.35 a walker x tone_f x grip_f (v2); waste heat 0.04 | crowns | - | - | tone, grip | - | v1 |
| maw | 0.01 / 0, 2 | intake -> the Surface Lock capsule (v2) | - | - | - | - | - | v1 |
| vine | 0 / 0, - | gel 0.35 a vine x lung x heat_f x perfusion (v2; v1: free refill) | water 0.05 | gel 4 | 0.01 | perfusion, heat | pods (v1 st) | v1 |
| echo | 0.01 / 0, 1 | voices (v1) | - | - | - | - | - | v1 |
| skinvat | 0 / 0.01 (growing), 1 | faces (v1) x heat_f | faces, lumen 1 a face | - | 0.02 | heat | - | v1 |
| rest | 0 / 0, - | mending of units (v1) x1.6 with ichor | ichor 10 ml a mend-hour | - | 0.01 | heat | - | v1 |
| nexus | 0 / 0, - | the Cantor's dais (v1) | - | - | - | - | - | v1 |

The stores' base caps (hive, before devices): haem 6, clotsilk 6, ichor 300, serum 6, bloom 2, salt 10, resin 6, lumen 40,
gel 10, towndust 12, food 60, designs 3; plates, silk, gems, geodes, crowns, tools, medicine: 99 (the Vault Hall).

#### R3 - sessions, exits, entry gates, fit

`session.kind`: `session` (a stay with a cap), `shift` (labour by the clock: 8 gh, the roster, section 5.6), `stay` (until
recovered), `pass` (a short procedure that delivers her on), `appointment` (scheduled by the Cantor), `hold` (holding:
she stays until the allocator moves her), `transit`. Exits go to the first kind in `to` with a free slot on her deck,
then any deck (the floor's and the Cantor's choice, section 8.2). Entry gates are DSL rules (abbreviated here); `fit` is the
aptitude the allocator multiplies (section 5.4).

| key | session | exit rules -> to (why) | entry gate (all must hold) | fit aptitude |
|---|---|---|---|---|
| carousel | pass 1 gh | graded -> the allocator's out-gate (graded) | newcomer, or ledger older than 3 days (2 archive); not in a session | - |
| shelfward | hold | the allocator | any held captive | - |
| lavage | pass 0.5 gh | pass done -> the Carousel (newcomers) or her niche (washed) | hygiene < 0.35, or a newcomer | - |
| drover | session 4 gh | tone >= 0.9 or 4 gh -> her niche (walked) | tone < 0.55; energy >= 0.4 | low tone first |
| consoler | session 2 gh | fear < 0.25 or 2 gh -> her next device (`order.after`) or niche (calmer) | fear >= 0.6 (in the world), or a seat before a donor, pacer or heart turn | fear (the frantic first) |
| mimic | session 2 gh | 2 gh -> niche (recorded) | rested; a Mask at the glass; her town is a Mask's target | 0.4 + 0.6 grade.mind; her town = the Mask's |
| lexicon | session 3 gh | 3 gh or hoarse >= 0.6 -> niche (answered) | rested; hoarse < 0.3; her town known | lexicon[her town] low |
| ignition | session 4 gh | 4 gh, strain >= 0.4 or a heart rate over 130 twice -> niche (spent) | rested; energy >= 0.6 | nerve x calm |
| lung | session 8 gh (shift-aligned) | 8 gh -> niche; fear >= 0.6 for 60 s (the mask lifts) -> Consoler, else niche (unsteady) | rested; nerve grade >= 0.4; strike history < 2 | nerve x (1 - fear) |
| orrery | session (<= 5 gh) | drawn 2.9 units, hb >= 0.25, blood loss >= 0.12, consciousness < 0.6, or heart rate over 130 for 60 s -> orchard, cradle, berth (drained) | hb < 0.06; plasma < 0.25; hunger < 0.4; no frame, orrery or press draw today | hb grade x (0.8 + 0.2 calm) |
| spinneret | session | plt >= 0.35, blood loss >= 0.1, consciousness < 0.7 -> orchard, cradle (spun) | plt < 0.08; plasma < 0.25; hb < 0.15 | plt grade |
| thorn | appointment: dose 6 gh (the fever watch), press 3 gh | dose watched -> niche (primed); pressed -> orchard (pressed); a reaction -> arbour, bars her (barred) | dose: dose.n < 3, 72 gh since the last, no fever, plasma < 0.2, not barred; press: titre at peak +-12 gh, no draw today | titre grade (her ledger) |
| bellows | session (<= 300 ml) | 300 ml, plasma >= 0.45, thirst >= 0.7, systolic < 95 -> orchard (filtered) | plasma < 0.1; hb < 0.15 | plasma grade |
| bloom | appointment: collect 4 gh | collected -> orchard (collected); an ache under the left ribs -> orchard, bars her | mob started >= 48 gh ago (marrow >= 0.8); plasma < 0.2; no fever; mob.n < 3; 20 days since the last; not barred | marrow readiness (ledger) |
| orchard | stay (<= 20 gh) | plasma < 0.12, hb < 0.08, plt < 0.1, hunger < 0.3, thirst < 0.3, energy > 0.6 -> niche or her planned device (replenished); 20 gh -> niche | care: any drained, hungry, thirsty or cold captive | the most depleted first |
| arbour (patient) | stay | knit >= 0.8 and bleeding 0 -> niche (mended; the splint goes with her) | a fracture or an open wound | the worst first |
| arbour (healer) | session 4 gh | 4 gh or strain >= 0.4 -> niche | rested; a healing trade (ledger skill) | healing skill |
| inmost | appointment + session (<= 12 gh, handover) | 12 gh, energy < 0.3, or fear > 0.7 for 2 gh -> orchard or somnarium (relieved, by a handover) | rested, fed, warm; nerve grade >= 0.5; held >= 2 game days | nerve x calm x rested |
| lattice | session 4 gh | 4 gh, energy < 0.15, head pain >= 0.4 -> niche or somnarium (spent) | rested; energy >= 0.6; not suspected of collusion (3 days) | grade.mind |
| murmur | session 3 gh | 3 gh, hoarse >= 0.6 -> niche (hoarse); halls restless 1 gh -> niche (replaced) | fear < 0.4; hoarse < 0.3 | grade.voice x nerve |
| galvanic | shift | shift end, strain >= 0.6, energy < 0.12 -> somnarium (spent) | rested: strain < 0.25, energy > 0.7 | stamina x tone |
| stepmill | shift | as galvanic | as galvanic | stamina x tone |
| galley | shift | as galvanic | as galvanic | stamina x tone |
| yoke | shift (a pair) | shift end, either's energy < 0.1 (the beam locks first) -> both somnarium | both rested; a tie >= 0.5 or kin | bond x mean tone |
| palate | session 4 gh | 4 gh, nausea >= 0.4 -> niche | rested | a cook, baker or farmer; home[her town] not learned |
| somnarium | stay | strain < 0.2 and energy > 0.85, or the shift change -> off (niche) | a worker off her shift | - |
| mindseye | session 3 gh | 3 gh, energy < 0.25 -> niche | rested | grade.mind x (1 + 0.3 craft) |
| mirrorhands | session 3 gh | 3 gh, strain >= 0.4 -> niche | rested; a trade skill not yet taken | her trade skill |
| throatway | transit | arrival -> the order's next leg | an order across decks or > 40 blocks | - |
| vigil | shift (8 gh) | shift end, energy < 0.15, eye strain >= 0.6 -> niche or somnarium | rested; nerve grade >= 0.3 | nerve |
| ganglion | shift (8 gh) | shift end, nerve strain >= 0.6, energy < 0.2 -> niche or somnarium | rested; energy >= 0.7 | nerve x grade.mind |
| frame | session (v1 800 ml) | v1: plasma >= 0.55 -> cradle, berth; v2: -> orchard, cradle, berth (drained) | v2: plasma < 0.12; hb < 0.15 | plasma grade x calm |
| cocoon | session (<= 48 h) | bone <= 0.72 -> cradle, berth (v1); v2: orchard, cradle (leached) | bone >= 0.9 | stamina |
| loom | v1: until strain 0.85; v2: shift | v1: strain >= 0.85 -> cradle, berth (spent); v2: as galvanic | v2: rested | stamina x tone (+ crafting) |
| organ | session | hoarse >= 0.85 -> cradle, berth (voiceless) | hoarse < 0.2 | grade.voice x calm |
| dynamo | v1: until strain 0.85; v2: shift | as loom | as loom | stamina x tone |
| memory, echo, cradle, berth, maw | v1 rows (read, voice kept, rested, needed, intake) | v1 rows | v1 | v1 |

#### R4 - med fields raised, the device's own stops, touches, body

"Stops" are the device's own floors: past one, its procedure runs `ease()` (wave 0: the framework calls `ease` instead of
`tick` while `ah["ease"]` is set; a kind sets `ah["ease"] = "<why>"` itself on its own stop and clears it when the stop
clears). Every stop lies below the Cantor's exit and both below the vital floor's soft marks (the ladder, section 8.1).
Touches never name an intimate part (G1); a direct part write goes through `devices.ache`/`sense` (wave 0).

| key | med / body raised (per gh while working) | the device's own stops (it eases) | touches (part, kind, intensity) | body: fed, warmth, exertion, temp band |
|---|---|---|---|---|
| carousel | grade, band (on grading); a fingertip drop (hand ache 0.15) | the breath horn at SpO2 94; any faint stops the wheel | l_hand prick 0.2, r_hand prick 0.2, l_forearm pressure 0.15, r_forearm pressure 0.15 | fed, 0.9, 0.08, hall |
| shelfward | tone -0.1 a day while still (her mode), stays while she paces | - (no restraint; the grille only) | - | fed, 1.0 (18 C or more), 0.05-0.2 by mode, hall |
| lavage | body hygiene +0.55 a pass; infect -0.1 | the floor stops if anyone falls, stands still 3 s or drops under consciousness 0.6; the loop slackens | r_forearm pressure 0.1 (the loop) | fed, 1.1 (a warm dry vapour and warm air, at most 45 C at the arches: her clothes are never wet or damp at any point), 0.2, hall |
| drover | tone +0.08 (+0.1 to 0.7 at the bar) | pace <= 1.1 m/s and to her energy; the boom stops for a stumble; the clutch slips over 15 kg | r_forearm pressure 0.1 (the cuff) | fed, 1.0, 0.35, hall |
| consoler | hush +0.02 | its hand lifts when she pulls away | l_hand touch 0.15 | fed, 1.2, 0.03, hall |
| mimic | - | 2 gh; the filaments never touch her face | l_forearm pressure 0.12, r_forearm pressure 0.12 | fed, 0.9, 0.05, hall |
| lexicon | hoarse +0.08 | hoarse 0.6 | l_forearm pressure 0.12, r_forearm pressure 0.12 | fed, 0.9, 0.05, hall |
| ignition | strain +0.02 | no discharge while any of them is over heart rate 130; one discharge in 90 s; never through her | l_hand pressure 0.2, r_hand pressure 0.2, l_hand tingle 0.05 | fed, 0.9, 0.12, hall |
| lung | - (calm, rested) | the mask lifts at fear 0.6 or nausea 0.4; SpO2 floor 94 (a relief valve); 8 gh | head pressure 0.15 (the mask), l_forearm pressure 0.1, r_forearm pressure 0.1 | fed, 1.1, 0.03, hall |
| orrery | med.hb +0.069 a unit drawn (~0.04 a gh) | hb 0.25; blood loss 0.12 (the bowl's 250 ml counted, rinsed back on any stop); consciousness 0.6; heart rate 130; 2.9 units a session | l_forearm pain 0.2 (the line), r_forearm pain 0.2, back pressure 0.15 | fed, 1.1, 0.03, hall |
| spinneret | med.plt +0.08 | plt 0.35 (her own clotting safe); any open bleed; blood loss 0.1; consciousness 0.7 | l_forearm pain 0.2, r_forearm pain 0.2, back pressure 0.15 | fed, 1.0, 0.06, hall |
| thorn | med.titre (course), med.dose; temp +1.4 C over the fever day; press: plasma +0.04 | 38.0 C the leaves fan cool mist, 38.3 C the gall's sap (-1 C); a reaction (2% a dose) stops and bars her; one dose in 3 game days, three a course; the press never on a day of a frame or Orrery draw, <= 1.5 plasma volumes | l_upper_arm prick 0.3, r_upper_arm prick 0.3 (through the sleeve), l_forearm pain 0.15 (press days) | fed, 1.0, 0.03, **(35.9, 38.5)** |
| bellows | med.plasma +0.024; thirst +0.04 (the drip gives back 0.04) | thirst 0.7; plasma 0.45; systolic under 95; 300 ml a session | l_forearm pressure 0.25, r_forearm pressure 0.25, l_upper_arm pressure 0.2, r_upper_arm pressure 0.2, l_shin pressure 0.2, r_shin pressure 0.2, l_forearm pain 0.1 | fed, 1.1, 0.02, hall |
| bloom | med.mob (marrow 0 -> 1 over 48 gh after the tonic; back ache 0.2-0.35, eased by vapour); collect: plasma +0.025 | an ache under the left ribs (1% a gh collecting) stops and bars her; never two cycles in 20 days, three in all | l_forearm pain 0.2, r_forearm pain 0.2, back pressure 0.2 | fed, 1.1, 0.02, hall |
| orchard | recovery (8.3) | the line seals if she pulls it; the couch never above 38 C; a transfusion only to a matched type, never past her full volume | l_forearm pain 0.1 (the drip line) | fed, 1.3, 0.02, **(36.6, 37.7)** |
| arbour | patient: fracture knit, bleeding down, infect down, bone +0.02 | sedation <= 0.3; the cage's pressure capped; limbs only (never the chest or hips) | the injured limb's part pressure 0.2 (a non-intimate limb only) | fed, 1.1, 0.02, hall |
| inmost | - (a rested woman, kept warm) | fear > 0.7 for 2 gh, energy 0.3, 12 gh: a handover | l_forearm pressure 0.1, r_forearm pressure 0.1 (pulse cuffs that only read) | fed, 1.3, 0.02, hall |
| lattice | head ache <= 0.4 | energy 0.15; head pain 0.4; 4 gh | head pressure 0.1 (resting on the hair), l_forearm pressure 0.1, r_forearm pressure 0.1 | fed, 0.9, 0.05, hall |
| murmur | hoarse +0.08 | hoarse 0.6; she may fall silent (no stop needed) | l_forearm pressure 0.1, r_forearm pressure 0.1 | fed, 0.9, 0.03, hall |
| galvanic | strain +0.06 (the drain) | the draw tapers above strain 0.5; at 0.7 her cell shunts itself; the troughs' warmth capped | l_forearm pressure 0.2, r_forearm pressure 0.2, l_hand pressure 0.15, r_hand pressure 0.15 | fed, 1.2, 0.15, hall |
| stepmill | strain +0.07; energy -0.06; feet ache 0.1 + 0.4 strain | her stall stops at energy 0.08; a jam brakes smoothly | l_hand pressure 0.15, r_hand pressure 0.15 (rail loops) | v2 fed by wave 0 `_feed`, 0.9, 0.55, hall |
| galley | strain +0.065; energy -0.055; forearm ache 0.08 + 0.4 strain | at energy 0.08 she slumps and the oar unships itself; an uncoupled crank is never pulled | l_hand pressure 0.2, r_hand pressure 0.2, back pressure 0.15 | wave 0 `_feed`, 0.9, 0.45, hall |
| yoke | strain +0.05; energy -0.05 | the beam locks level when either's energy is under 0.1; water always at hand; 8 gh | back pressure 0.3 (the bar), l_hand pressure 0.15, r_hand pressure 0.15 | fed, 0.9, 0.4, hall |
| palate | nausea (body) from tasting; hush +0.02 a home-gel meal | the cup withdraws above nausea 0.4; she can always turn her head away | l_forearm pressure 0.1, r_forearm pressure 0.1 | fed, 1.0, 0.02, hall |
| somnarium | recovery (8.3) | no sedation; woken gently | l_shin pressure 0.05, r_shin pressure 0.05, l_upper_arm pressure 0.05, r_upper_arm pressure 0.05 | fed, 1.2, 0.0, hall |
| mindseye | head ache <= 0.35 | 3 gh; energy 0.25 | head pressure 0.1 (whiskers at the temples), l_forearm pressure 0.1, r_forearm pressure 0.1 | fed, 0.9, 0.04, hall |
| mirrorhands | strain +0.03; hands ache 0.05 + 0.3 strain | strain 0.4; 3 gh | l_forearm pressure 0.15, r_forearm pressure 0.15 (sleeves over her sleeves) | fed, 0.9, 0.12, hall |
| throatway | - | no launch unsealed or while her nausea is over 0.5; fail-open on pressure loss; docking deceleration capped; fresh air | back pressure 0.1, l_shin pressure 0.1, r_shin pressure 0.1 | fed, 1.0, 0.0, hall |
| vigil | energy -0.05; eye strain `ah.eye` +0.075 (-0.075 during each 60 s blink-rest a gh) | dark at energy 0.15 or eye strain 0.6; the perch takes her weight when tired | l_forearm pressure 0.1, r_forearm pressure 0.1, neck pressure 0.1 | fed, 1.1, 0.1 (0.04 on the perch), hall |
| ganglion | energy -0.06; nerve strain `ah.ns` +0.075; head ache <= 0.25 | nerve strain 0.6; she can faint (conscious_floor 0) | l_hand pressure 0.15, r_hand pressure 0.15, head pressure 0.1 (on the scalp) | fed, 1.0, 0.05, hall |

The temperature band replaces wave 0's fixed hall clamp `(35.9, 37.7)` in `Devices._body` for the kind
(`SPECS[k]["body"]["temp_band"]`); the vital floor's `heat` soft mark (39.5 C) lies above the Thorn's ceiling (38.5 C) and
its `cold` soft mark (35 C) below every band's floor.

#### R7 - the verbs' economic and mental effects (provisional names; CONTROLS owns names, sequences and widgets)

Classes per wave 0: `info`, `care`, `sabotage`, `release`, `loot`, `cosmetic`; the hive's own as `hive`. The effect keys are
section 2.11's. Every `release` is the framework's `free` (per slot) or a CONTROLS sequence ending in it; every `care`
verb moves a rate toward a floor or gives back (never above the current rate: CONTROLS' guard); hive levers (`restart`,
`unjam`, `rebalance`, `rethread`, `unbind`, `regrow`, `spark`, `refill`) are `hive` and only chores call them.

| key | care -> effect | sabotage -> effect (alarm) | loot -> stock taken |
|---|---|---|---|
| carousel | halt -> stop; mute the bell (no reflex study, fear spike gone); calibrate down -> grade noise +0.1 toward the gentlest default | jam the ratchet -> jam (0.1); cloud a ledger entry -> stale:ledger (0.05) | a spare band -> band |
| tally | - | dim a vial -> a false missing alarm (Keepers drawn to the last place) (0.05); tangle the spindle -> rounds stop 1 gh (0.1); silence a freed woman's vial -> no missing alarm for her | spare bands |
| shelfward | warm the ward -> heat backup on; open the spouts -> a drink and a portion now | bleed the springs -> mainspring 0 (grilles fail open at the next power failure) (0.05); jam a grille open | - |
| censer | purge (20 s) -> haze 0; raise the threshold -> fewer breaths | cap the censer -> stop (0.05); crack the reservoir -> stock_spoil:resin:all (0.1) | the resin canister -> resin (material) |
| carillon | - | wedge the striker -> stop: no calls (0.05); muffle a chime -> that pattern noise; scramble the drum -> lockout:24 (hushed stop answering for a game day) (0.1) | - |
| lavage | warm the vapour, widen the warm arches, slow or halt the floor | jam the floor -> jam (0.1); vent the vapour -> stop (0.05) | - |
| drover | pace down; ease her down (she sits); rest at the bar | jam the hub -> jam (0.1) | - |
| consoler | plain hum (no kin's voice); silence; lift its hand; speak through it (fixed phrases: hope +0.15) | - | the voice-reed -> voice_reed |
| mimic | cover the glass; dim the booth | wipe the reel -> stale:reel (that Mask's tell up) (0.05) | the reel -> mimic_reel |
| lexicon | rest her voice; water | salt the record -> stale:lexicon (0.05) | items from the tray -> the hoard item itself |
| ignition | ground a globe (that pedestal builds none) | slip the belt -> stop (0.1); bleed the whole charge -> line_zero:charge:0 (0.15) | - |
| lung | ease the lung (slower, deeper: rhythm x0.9, pacers calmer); follow their pace; unmask one | still the lung -> line_zero:pneuma:2 and rhythm to its floor 2 gh (0.2) | - |
| orrery | ring governor down; return the bowl | shift the counterweight -> jam (empty bowl, no circuit only) (0.1) | a Haem Flask -> haem 1 |
| spinneret | draw clamp; lower the spars; brake the spindles | seal the gland -> jam (no silk until regrown: regrow, 1 bloom) (0.1); snarl the spool -> stock_spoil:clotsilk:tray (0.05) | bobbins -> clotsilk |
| thorn | fan the canopy; gall of ease; skip her dose; press flow down | bind the thorns -> jam (0.1); drain the thorns -> stock_spoil:towndust:2 (0.05); flood the column -> the session's serum lost (0.1) | serum vials -> serum |
| bellows | pressure governor down; slow the sleeves; return the last draw | puncture the ichor tank -> stock_spoil:ichor:150 (0.1); back-flush (line withdrawn only) -> break of the flasks: stock_spoil:ichor:tray (0.1) | ichor vials -> ichor 50 ml each |
| bloom | draw clamp; ease the ache; cancel the collection | wither a flask -> the cycle's bloom lost (0.1); chill the flasks -> stop and the bloom dies (0.1) | a ripe Bloom Flask -> bloom 1 |
| orchard | open a drip to full; warm (to 36.9); return fluids (a transfusion while haem is banked) | - | a Drip Flask (food and water) -> gel 0.2 + water 0.3 units; salt |
| arbour | guide the set (alignment: halves the pain spike); ease pain (a draught from the vaults: medicine 1); warm; ease the cage | - | a splint; dressings -> clotsilk |
| inmost | speak to her (fixed phrases: fear -0.1); warm the chamber | bleed the main -> flow 0.2 for 2 gh (0.2) | tap the conduit -> lumen 1 |
| lattice | pause the ring; lift the filaments; ease a seat | inject a false sum -> false_sum (0.1) | - |
| murmur | water; rest her voice | cut a vein -> that deck hears nothing (calm[d] from it 0) (0.05) | - |
| galvanic | warm the troughs; bridge her cell (the string stays closed: she is no longer drawn) | open the string -> stop: power from it 0 until a Wright restarts (charge 0.2) (0.15) | tap the pile -> lumen cells (the draw on the women never rises) |
| stepmill | slow the drum; stop a stall | jam the drum -> jam (0.1) | her inert crown (on release) |
| galley | ship her oar; slow the stroke | open the relief valve -> line_zero:sap:1 (sap 0.2) (0.15); uncouple the crank -> stop (0.1) | her inert crown |
| yoke | ease the bias; lock the beam level; draw water | foul the check valve -> stop (the reserve stays) (0.1) | - |
| palate | withdraw the cup; rinse; feed the gut (your own food: gel and gel_q up) | sour the homecoming -> stale:home (0.05) | gel portions; 'Gel of <town>'; salt |
| somnarium | dim the canopy; warm | cut the shift clock -> shift cut (staffing by orders only) (0.1) | - |
| mindseye | rest | smear the slate -> stale:designs (0.05) | the Design Slate (the deck plan on the map) |
| mirrorhands | rest her hands; warm the sleeves | scramble the spool -> stale:hands (0.05) | the Hand-Pattern Spool |
| throatway | - | bleed the line -> line_zero:pneuma:0 (every capsule coasts and opens) (0.15); lock out a station -> lockout:2 (0.1) | a goods capsule -> its crates |
| vigil | lower the perch; a warm vent; water; hood her eyes (she reports nothing) | lower the shade (dark junction); loop the frame -> 2 gh of an empty picture (0.05 when found); blind the relay (found at once: 0.1) | her charge -> lumen 1 |
| ganglion | damp the crown (less strain, less fidelity); shunt the junction; tap a pattern (she may pass it on: a rumour) | ground the knot -> nerve_zero:d:1 (0.2) | - |
| (14 existing) | wave 0 rows: frame halt; dynamo jam | | |

### 4.5 The sites that name kinds today, and what each reads instead

| site (6405742 / hollow-factory) | today | after |
|---|---|---|
| `manager._prefill` fav (`:497-498`) | a hard tuple per doctrine | `kindspec.prefill_fav(doctrine, gen)`: v1 rows' tuple; v2: the doctrine's WANTS kinds weighted by their counts, then tier-A holding kinds |
| `manager.first_station` (`:844-858`) | hush < 0.3 -> cradle; doctrine lists | v1: `kindspec.first_station_v1(doctrine)` (the same lists); **both** filter by the kind's `entry` gate on her med (the condition-aware fallback the minds map asked for); v2: `alloc.place_one(H, hive, nid, "intake")` |
| `manager._hive_beat` (`:1044-1062`) | dynamo makes power; organ voices make reach | v1 unchanged (frozen `_hive_beat_v1`); v2 `economy.settle` (the producers are `makes` rows); reach from `kindspec.kinds_making("reach")` |
| `cantor.DOCTRINE_WANTS` (`:148-154`) | tuples | `kindspec.doctrine_wants(doctrine, gen)` (v1: the same tuples, kept in `V1["wants"]`) |
| `cantor._stock` (`:199-233`) | an if/elif chain | v1: a loop over `kindspec.exit_rules(kind, gen=1)` with the wave-0 "failing" first; v2: `alloc.exits(...)` |
| `cantor._staff` (`:236-255`) | dynamo and loom | v1: `V1["staff"]` rule; v2: the shift rosters (5.6) |
| `cantor._rested` (`:258-282`), `gallery._rested` (`:100-109`) | med limits | `kindspec.rested(med, for_kinds)` (the union of the entry gates; v1 rows reproduce the limits) |
| `cantor._order` crowned kinds (`:120`) | ("loom", "dynamo", "vine") | `kindspec.CROWNED + ("vine",)` |
| `holds._work_devs`, `_task_ok`, `_assign` | loom/dynamo by name | `kindspec.CROWNED` in `kindspec.crown_order(power)` (v1: looms, the wheel first under 0.6); v2: the roster's device |
| `devices.CROWNED`, `update_held` flags (`sitting`, `working`) | names | `CROWNED` derived; flags from `SPECS[k]["body"]["posture"]` |
| `alien_mind._wright/_drone/_keeper` | per-kind branches | the chore index (6.1) |
| `alien_actions.HollowTend.begin/_do` | durations and effects by job | `ChoreSpec.dur/anim`, `chores.do(H, hive, dev, job, by)` -> `kind_ext(kind, job)` |
| `alien_actions.HollowLead._route` fallback, `_arrive`, `alien_mind._bg_orders` | `first_station` (condition-blind) | `kindspec.fallback_for(med, order)`: the order's `fb` list (her exit's `to` or the recovery kinds treating her worst), then `first_station` filtered by entry gates |
| `captive_mind` tables and kind lists (`:187-203`, `:213-292`, `:661-836`, `:896-960`, `:1221-1233`, `:1924-2154`) | per-kind dicts and branches | `MindSpec` (section 7): the tables are built at import from `SPECS[k]["mind"]` for every kind that has one; the 10 v1 kinds keep their branches (their MindSpec rows name the v1 branch) |
| `captive_lines` keys; `tests/test_hollow_lines.py` `DEVICE_MODES` | hand lists | `MindSpec.lines`; the test builds `DEVICE_MODES` from the dump |
| browser `KIND`, `holdPose`, `HOLD_KINDS`, `DESC`, `OWN`, `MODE_WORDS`, `HDEV_SIGIL`, `fx.js`, `tether.js:157` | hand lists | unchanged code; the sync test compares their keys with the dump (R-7) |
| `hive_gen` v1 tables | frozen | v1 frozen (`hive_gen_v1.py`, LAYOUT); the v2 plan builder reads `place` |
| docs (`docs/hollow.md` kinds table, `hold.k`, modes) | hand | the sync test compares (R-9) |

### 4.6 The registry-sync test (`tests/test_hollow_registry.py`, no world, < 3 s with one Node run)

| # | check |
|---|---|
| R-1 | `set(B.HOLLOW_DEVICE) == set(SPECS)`; each new block's label, shape and light equal `SPECS[k]["block"]`; the new ids are appended after 484 in `kindspec.BLOCK_ORDER` (a frozen list: never reordered; a test pins it) |
| R-2 | `set(D.KINDS) == set(SPECS)`; for every kind the class attributes (label, noun, slots, pose, draw, fed, stasis, holds, capacity, recovery, verbs, needs_power, med_drift, conscious_floor, touches) equal the spec; `type(KINDS[k]).__module__ == "sentient.hollow.dev_" + k` for every non-fixture new kind |
| R-3 | every spec validates: fields, DSL paths (`kindspec.PATHS`), resources in `RESOURCES`, verb classes in `VERB_CLASSES + ("hive",)`, effects keys known, poses non-empty for holding kinds, `slots == len(pose)` when a tuple |
| R-4 | no dead ends (2.12) |
| R-5 | for every holding kind: `KIND_MODES[k] == mind["modes"]`; every `mind["hm"][m]` in `DOC_MODES` (parsed from `docs/hollow.md`); every event word the kind declares in `EVENTS`; every will flag has a reader in the kind's module (`kindspec.WILL_READS[k][flag]` names the function; `inspect.getsource` contains `will(ah, "<flag>"`) |
| R-6 | `captive_lines.LINES` has every `mind["lines"]` key with >= 4 unique pairs <= 110 chars; `THOUGHTS` >= 3 per key; the word scans |
| R-7 | Node (one run, the `test_hollow_devices.py` harness): `DEVICE_KINDS` ⊇ every spec with a block; `HOLD_KINDS` ⊇ every pose; `DESC` ⊇ every holding spec; `HDEV_SIGIL` ⊇ every spec; `OWN[k][0]` (when present) in the kind's `vitals` keys |
| R-8 | `build_hive_v2` for every doctrine x size: built counts == `place` (or the plan's recorded geometry cap, never 0 for tier A), tier rules, all 33 in large, >= 80% of 47 in large |
| R-9 | `docs/hollow.md` device-kinds table rows == `SPECS` keys; its `hold.k` table ⊇ poses; `DOC_MODES` parsed from it equals the test copy |
| R-10 | `devices.CROWNED == kindspec.CROWNED`; v2 `CAPTIVE_KINDS == [k for k in SPECS if holds and capacity]` |
| R-11 | v1 equivalence on 12 recorded fixture hives: `_stock`, `_staff`, `first_station`, `_prefill` through the registry give the same orders and choices (seeded) as `tests/fixtures/cantor_v1.py` (a frozen copy of today's functions) |
| R-12 | `tools/dump_kindspec.py --out <tmp>` round-trips (`json.loads(dump) == normalised SPECS`) |

---------------------------------------------------------------------------------------------------------------------
## 5. The Cantor v2 (`cantor.py` v2 path + `alloc.py`)

### 5.1 What it knows, when it decides

The Cantor decides every `CANTOR_EVERY` = 30 clock s (v1 cadence; far hives 40 s as today) and at every shift change.
It knows, as the Choir: the hive record, every line, stock and debt (`ECO.view`), every device's state and occupancy,
every captive's `med` through the index (the devices report it), her **grade only through the ledger** (the Carousel's
measurement: stale after 3 game days, then the population mean with seeded noise +-0.2 - it can be wrong about her, and
her resistance at the Carousel makes it wrong on purpose), the census (where her band was last read: a dim vial means
"missing"), its own history notes of her (5.11), the movers it has (5.10), and the shift clock. It does not read her
mode or will directly - it reads their **traces**: the stutter log, a breath strike's first pacer, a parted pair, a
false sum found, a flaw traced, a hall that does not calm.

`alloc.py` is pure: `allocate(snapshot, now, rng) -> [Move]` over a `snapshot` dict the Cantor builds (needs, devices with
free slots, candidates with their med/ledger/notes/position, movers), so the harness and the tests call it without a
world. `rng = random.Random(hash64(hive["seed"], "cantor", int(now // 30)))` - and every shuffle uses it (the v1 global
`random.shuffle` in `_free_dev` goes: the allocation is reproducible from the seed).

### 5.2 The need vector (`economy.needs(H, hive)`; each 0..1; `T` targets from section 2.2)

```
stock s:   need = clamp((T_s - (S_s + 0.8 x pipeline_s)) / T_s)    pipeline = in trays and gullets + what scheduled
                                                                   sessions will make (the Thorn's primed titre x 3,
                                                                   the Bloom's mobilising women x 1)
           a debt on s -> need 1.0 ; S_s >= 0.9 cap -> need 0 (and its producers' identity floor 0, below)
power:     max over decks of clamp((0.75 - P_d) / 0.75),
           and the anticipation clamp((need_pu - gen_pu) / need_pu) x (0.35 + 0.65 x clamp((24 - lumen) / 24))
torque:    by day (06-22 h) clamp((0.5 - torque) / 0.5); by night x0.2 (belts may stop: Drones carry)
sap:       clamp((T - sap) / T), T = 0.6 (0.8 while alarm >= 0.4)
water:     clamp((0.55 - level) / 0.4); x2 and care-critical under 0.25
pneuma:    clamp((0.6 - pneuma) / 0.5)
rhythm:    clamp((0.65 - rhythm) / 0.35)
flow:      1.0 with no heart (care-critical: a handover is arranged at once), else clamp((0.7 - flow) / 0.5)
charge:    clamp((T - charge) / T), T = 0.65 with a launch planned in 12 gh (x1.5), 1.0 while any deck < 0.15, else 0.4 (x0.4)
calm[d]:   clamp(disquiet[d] - calm[d])            (disquiet: section 7.5)
light:     share of dark junctions on decks with alarm >= 0.2 or P_d < 0.3 or night (x0.4 by day)
nerve[d]:  clamp((0.7 - nerve[d]) / 0.7) where crowned work runs on d, else 0
heat[d]:   clamp((0.8 - heat[d]) / 0.8)
reach:     clamp((0.7 - reach) / 0.7)
knowledge: reckon 0.6 x (missions planned in 2 days > 0); mimic 0.5 per Mask going out in 2 days; lexicon[town] 0.5 for
           a target town; gel_q 0.4 while pens or niches refuse gel; hands 0.3 while looms run without a pattern;
           medicine 0.3 while the Arbour mends; reflex and anatomy 0.1; ledger: 1 for a newcomer, staleness / 3 days else
```

### 5.3 Wants per kind

`want[k] = max over r in makes(k) of need[r] x share_kr x W[doctrine][k]`, where `share_kr` = 1 for the kind's main product
and 0.6 for a by-product (the Thorn's fever heat, the Bellows' lumen), `W` = 1.3 for the doctrine's WANTS kinds and
1.0 otherwise. **Identity floor**: a WANTS kind whose product is below 90% of its cap has want >= 0.3 - the doctrine runs
its own lines even when nothing is short (a harvest hive's blood line runs hot; its surplus goes to the vaults as
spill and loot). Kinds whose `session.kind` is `shift` are staffed by the rosters (5.6), never by `allocate`.
Recovery kinds are destinations of exits, never wanted.

### 5.4 Fit: a woman for a kind (`alloc.fit(c, k, ctx)`)

```
fit = gate(c, k) x apt(c, k) x hist(c, k) x stay(c, k) x move(c, k)
gate   = 0 unless: target_ok (sex, age, alive) - checked again here, every pick (boundary 3); the kind's `entry` DSL on her
         med; not barred (med.dose.bar for the Thorn, med.mob.bar for the Bloom); not on a roster (unless the move is the
         roster's); not in an appointment; her energy >= the kind's floor; she is not in a session whose `min_h` has not
         passed; for the Yoke: a partner (5.7)
apt    = the registry's `fit.apt` terms from her **ledger** (stale: the mean +- noise seeded by hash64(nid, day)):
         e.g. orrery hb_grade x (0.8 + 0.2 calm); lattice grade.mind; mirrorhands her trade; galvanic stamina x tone_f
hist   = prod over the kind's history keys of (1 - 0.35 x min(2, notes[nid][key])) ; x1.15 if notes.best == k
stay   = 1.15 for the device she is in (hysteresis: she is not moved for a small gain); 0.6 within 2 gh of her last move
move   = 1 - cost: same hall 0, same deck 0.05, another deck 0.12 (0.25 if pneuma < 0.3: the capsules coast)
```

Care-critical overrides (water under 0.25, no heart, a deck in RELEASE or FAILED with walkers wanted, a care debt older
than a day): the entry gate relaxes to the kind's own **stops** (R4) - any woman whose body is not past a stop may be
used - and `apt` floors at 0.3.

### 5.5 The allocation (`alloc.allocate`), bounded and deterministic

```python
def allocate(snap, now, rng):
    moves = []
    budget = dict(snap["movers"])                    # {"world": n, "calls": n, "bg": n} (5.10)
    # 0. the vital floor's asks and the exits (prio 3, 2): they are moves already decided
    for ex in sorted(snap["exits"], key=lambda e: -e["prio"]):     # from kindspec.exit_rules on every occupant
        dest = best_dest(ex["to"], ex, snap)          # the first kind with a free slot: her deck first, then any deck
        if dest and spend(budget, ex):                # (no free destination: she stays; asked again next decision)
            moves.append(Move(ex["nid"], dest, ex["why"], prio=ex["prio"], fb=ex["to"]))
    # 1. appointments (prio 2): presses at peak, collections, a heart's handover, a re-grade
    for ap in snap["appointments"]:
        ...same...
    # 2. needs: greedy over (candidate, free slot) pairs of wanted kinds
    wants = {k: w for k, w in snap["wants"].items() if w >= 0.08}
    cands = top_candidates(snap, 60)                  # holding (niches, berths, pens) and finished sessions; at most 60
    while wants and budget_left(budget):
        best = None
        for k, w in wants.items():
            for c in cands:
                f = fit(c, k, snap)
                if f <= 0:
                    continue
                sc = w * f
                if best is None or sc > best[0]:
                    best = (sc, c, k)
        if best is None or best[0] < 0.08:
            break
        sc, c, k = best
        dest = free_slot(snap, k, near=c)             # the nearest free slot of k (her deck first)
        if dest is None or not spend(budget, c):
            wants.pop(k, None) if dest is None else None
            cands.remove(c)
            continue
        moves.append(Move(c["nid"], dest, "need:" + k, prio=1, fb=fallback(c)))
        cands.remove(c)
        wants[k] *= 0.85                              # diminishing: spread the women over the wants
    return moves
```

Bounds: at most 60 candidates x 47 kinds x 6 passes per decision; measured on the model ~0.6 ms. A move to a device in
the world becomes an order (5.8); out of the world a pending move with its ETA (9.4). The Cantor never moves a woman for a
gain under 0.08, never twice within 2 gh unless an exit or the floor asks, and never out of an active session whose
`min_h` has not passed.

**Recovery reserve.** Before starting new draws (Orrery, Spinneret, Bellows, Thorn press, Bloom, frame) the allocator
keeps `free recovery slots >= expected releases in the next 4 gh` (the draws' sessions ending, each counted once): if
not, those kinds' wants are x0.3 this decision. Recovery is the bottleneck the selection names; this rule makes the
competition visible instead of piling drained women in the wards.

### 5.6 The shift clock and the labour rosters (the Somnarium)

`eco["shift"]`: `n` = int(now / (8 x GAME_HOUR)) (three shifts of 8 gh a game day: A 00-08, B 08-16, C 16-24 hive time);
the first Somnarium built keeps it (`st.shift`); with no Somnarium, or its clock cut by sabotage (`shift.cut`), staffing
falls back to orders only (labour exits on its own stops, like v1's 0.85 strain, and the allocator fills labour like any
want - slower and worse; the panel shows it).

At each change (`cantor.shift_change(H, hive, now)`):
```
targets = shift_targets(snap)          # workers wanted this shift on each labour line (below)
for k in labour kinds:                 # stepmill, galley, galvanic, yoke, dynamo, loom (v2)
    ro = roster[k] = [A, B, C]          # lists of nids
    drop the dead, the gone, the injured, the barred from every group
    working = ro[n % 3] ; sleeping = ro[(n - 1) % 3]
    sleeping (last shift's workers still at k) -> the Somnarium (order prio 2, why "to sleep"; the Carillon calls the hushed)
    working[:] = working[:targets[k]]  + fill from the pool by fit (rested, not on another roster) up to targets[k]
    working -> k (order prio 2, why "to work"; the Carillon calls the hushed)
    the third group is off: their niches, the Drover's Ring, the Lavage, the Orchard - the allocator may use them for
    light passes only (a grading, a wash, a walk), never for a draw (they are a roster's: the gate refuses)
```

`shift_targets`:
```
power:    lump = sum(need_pu) x 1.05 (x1.4 when any deck < 0.6; x0.75 when lumen > 30 and every deck > 0.8)
          walkers = min(3 x dynamos, ceil(lump / 0.3)); cells = min(8 x strings, ceil(max(0, lump - 0.3 x walkers) / 0.065))
torque:   by day 4 climbers (min stalls); by night 0 - or 2 while newcomers wait at the Carousel, a launch is planned
          (the Spark belt), or the alarm is >= 0.2 (the Carousel's wheel must turn for the out-gates)
sap:      0 while sap > 0.75, else min(8, ceil((T_sap + 0.15 - sap) / (0.055 x 4)))      (refill within ~4 gh)
water:    pairs = 0 while level > 0.7, 1 while > 0.4, else every beam (care-critical under 0.25)
loom:     1 + (2 in a labour hive) + (2 while plates or silk < 10) + (1 a growth queued)
```
The Lung, the Heart, the Vigils and the Ganglion run on **their own 8-gh sessions** (pacers 4, or 6 while rhythm < 0.5 or
pneuma < 0.4; all Vigils at night 20-06 h and while alarm >= 0.2 or any deck < 0.3, else the gate, the Vault Hall and
the stations; a relay per deck landing with crowned work, every knot while alarm >= 0.2) - chosen by the allocator as
wants with `session.kind == "session"` and re-chosen at their session ends, aligned to the shift clock so their changes
happen with the shift's (one heartbeat of movement, not a constant churn).

### 5.7 Special allocations

| kind | how the Cantor chooses and moves |
|---|---|
| Inmost Heart | the next heart is chosen 1 gh before the session cap (or at once when the floor asks): best `nerve x calm x rested`; ordered to the Consoler alcove beside the Lung's ring (prep, prio 3), then a **handover**: the outgoing woman released `"handover"` (the heart idles on its own beat: flow 0.25 for 60 clock s), the new one put in. Cut down without a handover (the player's release, a rescue, the floor's hard mark): `heart_stop` - every unit in the world freezes 3 s (interrupt `heart`: `Idle` 3 s), decisions x1.2 for 1 gh (`hive["eco"]["stumble_t"]`), flow 0.1 until a new heart beats; the Cantor's need for flow is 1.0 and care-critical. With the alarm >= 0.6 it posts a Sentinel at the column (a guard spot, alien_mind) |
| Choir Lung | pacers by `nerve x (1 - fear)`; a known striker (notes.strike >= 2) x0.3; the stutter log names the first pacer to break rhythm in a strike (`notes.strike += 1`) |
| Twin Yoke | pairs from ties: candidate pairs (a, b) both rested, a tie >= 0.5 or kin (`social.tie`), sorted by `bond x mean tone`; target_ok on both; a pair defiant for 1 gh of a shift (both in `defy`) is **parted**: `notes[a]["defy_with"] += [b]` and vice versa (never paired again), both to their niches, the beam's water need rises - the cascade the selection names |
| Galvanic String | eight by stamina; a woman who opened the string twice (notes.open >= 2) x0.3; the String is filled from the shift's roster |
| Reckoning Lattice | six by `grade.mind`; a found colluder (notes.collude, 5.11) is barred 3 game days (sus_t) |
| Grading Carousel | newcomers first (from the Lavage, which washes them first when it exists), then the stalest ledgers (> 3 days; 2 in archive), as wheel cradles free up; torque < 0.3 -> a Keeper's `turn` chore at a third of the pace |
| Fever Thorn | doses by the serum need with the pipeline (5.2): the eligible with the best titre grade; the press is an appointment at her peak (+-12 gh) |
| Root Bloom | when `need["bloom"] > 0` and fewer women mobilise than free bed cycles in the next 3 days: the best marrow grade among the eligible gets a **tonic visit** (0.2 gh at the Bloom: the prick through the sleeve), then returns; at marrow >= 0.8 (48 gh) the collection appointment |
| Consoler | the frantic (fear >= 0.6) in the world near an alcove; and **prep seats**: a donor, a pacer or the next heart before her turn (`order.after` = the device she goes to next) |
| Vigil, Ganglion | shifts aligned with the clock; a relay whose deck screamed (5.11) is replaced at once |

### 5.8 Orders v2 (in the world: for Keepers; `hive["orders"]`, one per captive)

```python
{"id": nid, "to": dev_id | "pen" | "maw" | "niche" | "stand:x,y,z", "why": str, "t": clock, "prio": 0..3,
 "fb": [kind, ...],              # condition-aware fallback (her exit's `to`, or the recovery kinds treating her worst)
 "after": dev_id | None,         # a prep seat (the Consoler) then this
 "legs": [...] | None,           # LAYOUT's router: filled when a Keeper takes it (H.legs)
 "call": pattern | None,         # she is hushed (hush >= 0.35) and knows the pattern: the Carillon calls her instead
 "by": unit, "bt": clock, "holder": unit}         # v1 fields kept
```

* `prio` 3: the vital floor's ask (wave 0 `cantor.ask`, now with the registry's recovery choice) and a heart's handover;
  2: shift changes, appointments, exits; 1: needs; 0: routine (re-grades, washes, walks). A higher-prio order replaces a
  lower one for the same woman (v1 kept the first: a stale gallery order blocked a rotation).
* Keepers take orders by `prio` first, then distance (`alien_mind._keeper` v2, section 6.2); an order whose `to` is on
  another deck is split by the router into legs: walk -> station -> capsule -> station -> walk; the far deck's Keeper
  meets her at the station (`HollowHandoff`, 6.4).
* Hushed women with a learned call walk themselves (`"call"`): the Carillon's next round includes her; a Keeper is
  needed only for the unhushed, the frantic and the sedated.
* Stale after a game day (v1) or 2 gh for prio >= 2 (re-decided at the next decision). Fallbacks (`HollowLead._route`,
  `_arrive`, `_bg_orders`) go through `fb` first, then `first_station` filtered by the entry gates: a drained woman is
  never led onto a frame because her cradle filled.

### 5.9 Missions v2 (needs-driven; v1 `_missions` kept for v1 hives)

| part | v2 rule |
|---|---|
| takings rate | `TAKE_GAP` (0.8-2.2 game days, v1) x (0.5 + 0.5 x fill), fill = held / (0.7 x capacity), clamped 0.3..1.5; x0.7 while any roster is short by 20% for a game day; +1 day while a care debt is older than a day; `MISSIONS_MAX` 2/3/4 (v1) |
| serum | a unit leaves with a dose when `S["serum"] >= 1` (taken at departure, `stats.dosed`); without one it waits up to a game day for the press, unless the mission's need is >= 0.6 (then it goes undosed and comes home blighted, 2.3) |
| charge | a ship launch needs charge >= 0.6 (spent at launch); the Cantor plans at noon (`missions_v2.launch_plan = {"t": dusk, "town"}`) when reach > 0.35, a Pilot is free and a town is known: the plan raises `need["charge"]` |
| reckon | raid odds x (1 + 0.5 reckon), lure odds x (1 + 0.3 reckon); a false sum (the Lattice's collusion, or the player's) makes the next mission fail: the unit returns empty, the town's alert unchanged |
| towndust, food | a unit home from a town +0.5 towndust; a raid brings 2-4 food items (carts) into the hoard; strips put pockets' food in the hoard (v1 `logi.store` -> `hoard_add`) |
| lures | a Mask's lure needs a face (v1), takes a valuable as bait (`gems` 1 or a hoard valuable) and spends 2-6 coins (`hive["money"]`) |

### 5.10 Movers: the budget the allocator spends

```
world  = sum over decks of free Keepers on that deck in the world (not on an order, not fighting) x 1      (an order
         each; a Keeper takes ~60-90 clock s an order: ~0.7 an hour)
calls  = while the Carillon is unwedged and sap >= 0.25: up to 6 hushed women a call, one call a decision
bg     = background.IO_MOVES = 6 a decision out of the world (each a put_record at its ETA: 9.3)
```
A move's cost: an in-world woman without a call -> `world` 1; with a call -> `calls` 1; out of the world -> `bg` 1. The
allocator stops when its budget is spent; what it could not move waits for the next decision (the movers are the
throughput limit the selection names, now enforced instead of piling stale orders).

### 5.11 History: what the hive learns about each woman (`hive["notes"][nid]`, bounded 12 keys)

| key | incremented when | the hive's answer |
|---|---|---|
| `strike` | the stutter log names her first in a breath strike | Lung fit x0.65 a count; to crowned labour (the crown damps will) |
| `open` | she opened the Galvanic String (her will `open`) | String fit x0.65 a count |
| `defy_with` | a Yoke pair defied together a shift | never paired with them again |
| `collude` | a Lattice cross-check found her false (p = 0.15 x colluders / 6 a sum) | barred 3 days (`sus_t`); fit x0.65 |
| `falter` | the Carousel's re-test of a suspected grade (her will `falter`) shows a higher grade than measured | re-graded sooner (2 days); her ledger trust x0.8 |
| `lie` | a Mask slips in her town (town_watch) after a Lexicon session with her answers | Lexicon fit x0.65 |
| `flaw` | a flaw surfaced in a device built from her design (3.3) | Lathe fit x0.5; the device's history records her |
| `scream` | a relay scream on her deck while she sat in the knot | relays fit x0.5; she is replaced at once |
| `escape` | caught loose and returned | holding: berths before niches (no grilles to lift) |
| `best` | the kind where she yielded best (rolling) | fit x1.15 there |
| `restless_h` | hours her halls stayed restless while she murmured | replaced; Murmur fit x0.7 |
| `sus_t` | clock time a suspicion lasts | - |

Notes are dropped when she leaves the hive (escape, rescue, death); the panel's "Read her" (CONTROLS) shows the hive's
verdict from them.

### 5.12 The Cantor's view (for panels and debug)

`cantor.view(hive) -> {"needs": top 6 (res, need), "decks": {d: {"P": bank, "band", "staffed": {kind: [n, slots]},
"short": [kinds], "keepers": n}}, "shift": {"n", "group", "next_t"}, "queue": {"moves": n, "orders": n}, "plan": growth
plan}` - pure, from the record; CONTROLS shows parts of it on the Nexus, the Tally and the Somnarium panels.

---------------------------------------------------------------------------------------------------------------------
## 6. The castes' work v2 (`sentient/hollow/chores.py`; `alien_mind`, `alien_actions` changes)

### 6.1 ChoreSpec and the chore index

```python
# a ChoreSpec in SPECS[k]["chores"] (plain dict)
{"job": "repair", "caste": ("wright",), "when": [["dev.fault", "==", True]],      # DSL on dev / hive / occupants
 "w": 1.3, "dur": 6.0, "anim": "work", "needs": {"clotsilk": 1, "plates": 1},     # materials taken at completion
 "fn": "repair",                     # the effect: kind_ext(kind, fn) or chores.GENERIC[fn]; signature (H, hive, dev, by, **kw)
 "unseen_h": 1.0,                    # game hours open before the kind's own work() does it unseen (None: never)
 "claim": "dev", "ttl": 60.0}        # claim key "dev:<id>" (or "slot:<id>:<n>", "hive:<job>")
```

* **The index** (`Devices.chores = {job: set(dev_id)}`, `dev["ch"] = [job, ...]`): `chores.refresh(H, hive, dev)`
  evaluates the device's ChoreSpecs' `when` and updates both; called by the framework after each `work()` and on every
  `touch()` that changes `st` (cheap: one device). Castes read `H.devices.chores_open(hive, caste, deck=None)` -> `[(dev,
  spec)]` instead of scanning every device (v1 scanned ~100 devices a decision per Wright; v2 reads a set).
* **The doing** (`HollowTend._do` -> `chores.do(H, hive, dev, job, by)`): refuses unless `devices.hive_hand(H, hive, by)`
  (wave 0); takes `needs` through `economy.draw` (all or nothing: missing materials -> the chore stays open and its
  materials' need is 1.0); calls the effect guarded (`AA.call`); `True` only when the effect returned True (v1's "did not
  raise" is not "done"); refreshes the index; counts `eco["stats"]["chores"][job]`.
* **Unseen**: in `Devices.work` (v2): for each open chore whose `unseen_h` has passed (`dev["ch_t"][job]`), if the device is
  unseen (`dev_cradle.unseen`: > 80 m from the player **or** on another deck than the player's) and `has_caste(hive,
  caste)`, the kind does it itself with `by = "hive"` (wave 0's hive hand). Every chore has an unseen path except the ones
  that need a body in the world (`turn`: a Keeper hand-turning; `meet`: a handoff - their unseen fallback is the
  background move itself).

### 6.2 Each caste's candidates v2 (`alien_mind`)

| caste | v2 candidates (scores; v1 rules kept unless replaced) |
|---|---|
| Wright | the best two open chores of caste wright on its home deck (distance penalty `min(0.3, d / 200)`, x3 across decks), weight `w x (0.6 + 0.6 tend)`; v1 jobs (restart, crack, collect, unjam, skin) are now ChoreSpecs of their kinds; `study` and `inspect` (v1) kept |
| Drone | loose items (v1); hauls and deposits (v1); open drone chores (collect, carry, feed the gut, fruit, spout water, goods at a gullet with no pneuma); post at its deck's gullet |
| Keeper | v1 alarm and recapture candidates; **orders by prio, then distance** (5.8), on its deck first; `HollowHandoff` for a capsule docked at its deck's station with an order for it (score 1.2 + 0.4 obey); `HollowFeed` generalised to niches (`bowl` chore) and pens; **perceived distress** (6.5); a round among the stock (v1 post) |
| Sentinel | v1; `answer` a Vigil's sighting on its deck (`hive["eco"]["seen"]`, converge 1.55 + 0.2 obey); a slack door (sap < 0.25) on its deck: post at it (0.9); the column when alarm >= 0.6 (the Heart) |
| Cantor (body) | v1 (dais, screeches); speaks at the Nexus when the Lattice finishes a sum (glyphs) |
| Pilot | v1; a launch needs charge >= 0.6 (the ship's `launch` reads `L["charge"]` and spends it) |
| Mask | v1; `seat` behind a Mimic Glass when a session is scheduled for its face (Mask candidate 0.8 while integrity >= 0.5 and a lure in 2 days) |
| Reaper, Seeker | v1 (missions); bring towndust and food home (the mission's return) |

### 6.3 R6 - the chores (the registry's `chores`, by job; generic ones first)

| job | caste | kinds | when | w | dur s | needs | effect | unseen |
|---|---|---|---|---|---|---|---|---|
| repair | wright | every v2 kind | `dev.fault` | 1.3 | 6 | clotsilk 1, plates 1 (+ gem: dynamo, galvanic, ignition, vigil, orrery; + silk: ganglion, lattice, mindseye, mirrorhands, memory, vigil) | `growth.repair` | 1 gh |
| regrow | wright | every v2 kind | `dev.broken` (v2) | 1.2 | 20 | bloom 1, clotsilk 2 | `growth.regrow_start` (then 0.5 day in work) | 2 gh |
| restart | wright | frame, orrery, spinneret, thorn, bellows, bloom, lattice, lung, censer, carillon, ganglion, galvanic (+ charge 0.2), somnarium (clock), mindseye | `st.on == False` stopped by a halt or a sabotage (not its own stop), power band >= dim | 1.25 | 4 | (galvanic: charge 0.2) | `kind.restart` (wave 0 hook, hive hand only) | 3 gh |
| unjam | wright | dynamo, carousel, lavage, drover, stepmill, galley, orrery (rebalance), yoke (valve), throatway (iris), ignition (rethread), spinneret (rethread) | `dev.jam` | 1.6 | 5 | - | `kind.unjam` | 2 gh |
| collect | drone, wright | every kind with a `tray` | tray full, or torque < 0.3 and the tray not empty | 0.9 | 4 | - | `logistics.collect` (into the unit's haul -> its deck's gullet) | `TRAY_H` 2 gh |
| crown | wright | loom (the Loom Hall's crown racks) | `S["crowns"] < crowned wanted + 2` | 1.0 | 10 | silk 3, lumen 1 | `S["crowns"] += 1` | 2 gh |
| spark | wright | ignition (target: a failed deck's trunk) | a deck failed and `L["charge"] >= 1.0` | 2.0 | 8 | charge 1.0 | black start: that deck's bank 0.2, failed False | 1 gh |
| brine | wright | galvanic (the conduit trunk) | `L["brine"] < 0.5` | 0.6 | 6 | salt 1, water 2 units | brine +0.3 | 3 gh |
| turn | keeper | carousel | torque < 0.3 and cradles occupied | 0.9 | while needed (re-chosen every 30 s) | - | `st.hand = True`: the wheel at a third of the pace | none (the background grades at a third of the pace) |
| scrape | wright | cradle | its resin tray >= 1 | 0.5 | 4 | - | collect resin | 2 gh |
| refill | wright | censer (resin), thorn (antigen) | censer charge < 0.25; thorn dose charges < 1 | 0.8 | 6 | censer: resin 1 (4 breaths); thorn: towndust 1 (4 doses) | charges | 1 gh |
| elute | wright | thorn | a press done (the fronds loaded) | 1.0 | 6 | - | serum vials into the tray | 1 gh |
| cut | wright | bloom | a flask ripe | 1.1 | 6 | - | bloom into the tray | 1 gh |
| tonic | wright | bloom | a tonic appointment waits at the bed | 1.0 | 4 | - | `med.mob` started (48 gh) | 0.5 gh |
| grow | wright | bloom (the growth queue, at an alcove) | a queued growth paid | 1.1 | 20 | (paid at queueing) | `prog` runs 1 day; `H.grow_device` | 4 gh |
| apply | wright | mindseye | a design ready and an upgrade or growth planned | 1.0 | 10 | designs 1 (+ plates 1 for an upgrade) | `growth.upgrade` or the growth plan | 2 gh |
| install | wright | mirrorhands (at the looms) | a new pattern recorded | 0.8 | 6 a loom | - | `hands[skill]` active in the looms | 2 gh |
| resin | wright | arbour | a fracture waiting to be cast | 1.2 | 6 | geodes 1, ichor 10 | the cast set | 1 gh |
| tools | drone | mindseye | a session scheduled and no tool on the shelf | 0.7 | 4 | tools 1 | the shelf stocked | 1 gh |
| carry | drone | lexicon (items to the tray), palate (food to the gut), arbour (dressings), orchard (gel, salt to the fruits: care, w 1.4) | the device's input queue below 2 | 0.8 | 4 | the input | the input placed | 1 gh |
| water | drone | shelfward spouts, vigil spouts | `L["water"] < 0.25` | 1.2 (care) | 8 | water 1 unit | drinking guaranteed | 0.5 gh |
| bowl | keeper | shelfward (a dry spout), pens (v1 HollowFeed) | a woman in the world with hunger >= 0.45 and no gel near | 0.55 + 0.5 tend + 2 (h - 0.45) | v1 | gel 0.2 | v1 | none (out of the world her hunger is frozen, v1) |
| crank | wright | shelfward, seal doors | sap < 0.25 and a grille or door must move | 0.9 | 8 | - | the grille lifted by hand | 1 gh |
| keep | keeper | inmost | every 4 gh (the best-kept woman: water, gel, a blanket) | 0.7 | 6 | gel 0.2 | hunger and thirst to 0.2 | 0.5 gh |
| meet | keeper | throatway | a capsule docked with an order for this deck | 1.2 + 0.4 obey | v1 lead | - | `HollowHandoff` | the background move |
| free_capsule | wright | throatway | a capsule coasted and stuck (pneuma < 0.3 for 1 gh) | 1.0 | 6 | - | it opens at the station | 1 gh |
| goods | drone | throatway (gullet stations) | crates at the gullet and pneuma < 0.3 | 0.6 | 30 (the stairs) | - | one crate carried to the Vault Hall | 1 gh |
| answer | sentinel | vigil | a sighting fresh (60 s) on its deck | 1.55 + 0.2 obey | converge | - | v1 HollowConverge | none |
| wake | keeper | somnarium | a shift change: an unhushed worker to lead | (an order, prio 2) | | | | the background move |
| v1 | | frame restart, cocoon crack, loom collect, dynamo unjam, skin, maw intake, vine bowl | v1 | v1 | v1 | | v1 | v1 |

### 6.4 Keeper throughput: crews per deck, legs, handoffs, the numbers

**Crews** (`_people` v2, LAYOUT places their homes): Keepers 6/9/12, Wrights 5/7/9, Drones 4/5/6, Sentinels 3/5/7 (the
selection's numbers), plus the v1 surface castes (Cantor 1, Masks 1/2/3, Pilots 1/1/2, Seekers 1/2/2, Reapers 2/3/4):
24/35/46 units. Each unit has a **home deck** (`rec["hollow"]["deck"]`, mirrored `sm["hdeck"]`) and a home rest niche on
it; Keepers are spread over the decks in proportion to the held slots on each (at least 1 a deck), Wrights to the
machines, Drones one a gullet + one at the Vault Hall, Sentinels one a Long Throat + the seal-door groups. A unit works
its deck first (x3 distance across decks) and crosses only for its caste's prio >= 2 work.

**Legs.** An order across decks (or longer than 40 blocks) is routed by LAYOUT's `H.legs`: walk to the station, the
capsule (5-20 clock s, pneuma 0.02), the far station, walk. The near deck's Keeper puts her in the capsule
(`devices.put(n, station)` - the capsule is a `throatway` hold, curled, fed, fresh air) and its order is done; the
capsule docks at the far station and the order passes to that deck (`order.legs` advanced, `"by"` cleared): the far
deck's Keeper takes her out (`HollowHandoff`: `release(n, "transfer")`, tether, lead, `put`). A capsule waiting more than
2 gh re-opens the decision (the Cantor re-decides; she stays docked with fresh air meanwhile). With pneuma < 0.3 the legs
are walks by the stairs (the router's fallback) and the order's cost doubles.

**Out of the world** the same order becomes a pending move (9.4) whose ETA is the sum of its legs' `est_s` - the watched and
the unwatched hive move her in the same time.

**The numbers** (the model, section 10.3): a v2 hive makes ~6.5 / 10 / 15 moves a game hour (small / medium / large) - three
moves per woman per cycle (device -> recovery -> niche -> device). In the world a Keeper's move takes 60-90 clock s (~0.7
a gh); with the player in a large hive about 40% of its women are in the world: ~6 moves a gh needed against 12 Keepers x
0.7 = 8.4 - enough only because (a) the Carillon calls the hushed (hush >= 0.35: everyone who has slept in a cradle or
sat with a Consoler recently) - up to 6 a call, (b) the Carousel's out-gates deliver newcomers, (c) the shift changes are
batched, (d) recovery and labour sit on the same deck as their work. The allocator's movers budget (5.10) enforces the
rest; the harness checks `world moves wanted <= 0.9 x world capacity` on average (10.2).

**The called walk (the Carillon).** A move whose woman is hushed carries `call`: at the next round the Carillon plays the
pattern of her destination (`st.call`); every captive in hearing (the Bell-Well's hall and the Shelf Wards; muffled
elsewhere: the deck's ambient `bells`) with `hush >= 0.35` and `calls[pattern] >= 0.3` weighs it in her mind:
`answer = clamp(1.2 x calls[pattern] x (hush - 0.2) - 0.4 x d.resist - 0.3 x F)`; **no pull at all under hush 0.35**. Above
0.3 she answers: her grille lifts (sap 0.002), she is released from the niche with why `"call"` (no reaction, like a
transfer) and walks herself, slow and dazed (`HollowCalled`: 0.8 m/s on LAYOUT's legs, mode `drift`, gaze down, a
`call.walk` thought), and at the destination the device takes her (`devices.put(n, dev, by=carillon, how="call")`); out of
the world it is a pending move with no Keeper cost. Under it she hums (mode `hum`: `calls[pattern] -= 0.05`, `hush -=
0.02`, and her tier's neighbours' `calls` -0.02 each - the humming spreads), which costs her nothing else. A called walk
never takes an unsafe leg (the router's legs only), stops for an alarm (30 s of stillness, then on), and a wedged striker or
`lockout` means Keepers lead by hand. The player never plays a call (no verb uses the conditioning, CONTROLS).

### 6.5 The castes perceive the captives (opening the unused signals)

The castes v1 never read a captive's mode, fear or will. v2 opens them to scored candidates - still the hive's cold
logic, and every answer is a move or a device, never a new harm:

| signal (in `_look` / the device's state) | who | candidate | what it does |
|---|---|---|---|
| a held woman in the world in an URGENT mode (panic, claustro, terror) for > 20 s, in the Keeper's sight | Keeper | `HollowOrder` (synthesised order, why "frantic", prio 1) | to the nearest free Consoler (`after` = back to her device) - else a Censer breath over her ward (`breathe` chore) |
| a ward's disquiet >= 0.6 (Shelf Ward `st.dq`) | Keeper | `breathe` (0.8) at the Censer | the Censer breathes now (within its limits: R4) |
| a pacer or a relay whose will flag rose (strike, scream) | the Cantor (no body needed) | - | history notes (5.11): moved at the next decision |
| a woman resisting at a crowned device (`ah["resist"] > 0.5` for 60 s) | Wright nearby | `inspect` (0.5) | it looks; the crown's grip (nerve) is what answers (v1 pulse) |
| a loose captive near a slack door (sap < 0.25) | Sentinel | v1 subdue + post at the door | the door watched |
| a Vigil's flare (her involuntary hope at a human) | Sentinel | `answer` | converge on what she saw |
| a woman in the world who was caught loose before (`notes.escape`) | Keeper | prefers berths for her holding | (5.11) |

---------------------------------------------------------------------------------------------------------------------
## 7. The captive mind v2

### 7.1 MindSpec (`SPECS[k]["mind"]`) and how `captive_mind` builds its tables from it

```python
"mind": {
  "modes": ("work", "resist", ...),          # KIND_MODES[k]; 4-7 modes
  "hm": {"falter": "resist", ...},           # internal mode -> documented hold.m (DOC_MODES, 32); only new internal modes
  "spec": {"falter": (0.4, 0.1, 1.0, (10, 16), "down", None)},   # SPEC row for a new internal mode: sg, sa, ey, gap, gaze, shout
  "class": {"falter": "resisting"},          # RESISTING / URGENT / QUIET membership (tuples rebuilt at import)
  "scores": "scores",                        # dev_<kind>.scores(c, d, cm, now) -> {mode: score}  (the _kind_scores branch)
  "events": {"bell": ("panic", 3.0, "%s.bell", [("fear", 0.2, "a bell behind me")], None)},   # EVENTS rows (new words only)
  "will": {"falter": "falter"},              # mode -> ah flag (the _will table)
  "reads": {"falter": "grade"},              # flag -> what the device scales (documentation + R-5 static check)
  "bg": {"falter": 0.15},                    # the background's constant for the flag (out of the world)
  "context": ("tone", "hb"),                 # med fields read into c (defaults per kindspec.MED_DEFAULTS)
  "words": {mode: "..."}, "pains": "...", "persona": "...", "body_text": "body_text",   # panel words, PAINS, P_DEVICE, _p_body
  "lines": ("enter", "endure", ..., "bell"), # every key captive_lines must have (>= 4 pairs, >= 3 thoughts)
}
```
At import `captive_mind` extends its tables: `KIND_MODES[k] = mind["modes"]`, `SPEC.update(mind["spec"])` (each row's
hold.m from `hm`), `EVENTS.update(mind["events"])`, `_WILL.append((flag, mode, k))` for each will, `WORDS`, `PAINS`,
`P_DEVICE`, the class tuples; `_kind_scores` asks `KINDS[k].scores` first; `_feelings`/`_p_body` ask `KINDS[k].feel` /
`body_text`. The 10 v1 kinds keep their v1 branches (their rows name them). **No new `hold.m`**: every new internal mode
maps onto the 32 documented modes, so `DOC_MODES`, `poses.js MODES` and the docs list do not change; the visible
difference comes from the kind's pose (`hold.k`) and the device's own state.

**Every will flag is read** (R-5 checks the source; unit test U-W checks the effect) and has a background constant.
`dev_<kind>.py` reads a flag only through `will(ah, flag, bg)` (a helper in `kindspec`: `ah.get(flag)` in the world, the
`bg` constant out of it) - one call site per flag, greppable.

### 7.2 The modes, events and will channels of the new kinds

Hold.m mappings in brackets. "Reads" is what the device scales by the flag (the effect is also visible to others: the
device's `st`, its output, the hive's notes). Scores are each kind's `scores()` built on the v1 drives `d` (resist,
panic, plead, call, endure, watch, despair, weak, numb) and `c`; the dominant terms are given.

| key | modes [hold.m] (dominant score terms) | will flag -> the device reads | bg | events (forced mode s; feelings) |
|---|---|---|---|---|
| carousel | endure, panic, plead, watch, falter [resist] (0.7 resist + 0.3 will + 0.2 courage), whisper [talk] (a fellow on the next plate) | `falter` -> the grade it measures x (1 - 0.35 falter) on stamina, voice, nerve (she reads weaker than she is; a re-test may catch it: notes.falter) | 0.15 | lancet (endure 3; disgust .08), bell (panic 3; fear .2, surprise .4), band (- ; sadness .1, memory "They closed a bracelet round my wrist and a vial lit up for me"), gate (watch 3; fear .1) |
| shelfward | rest [doze], pace [walk], knock [call], whisper [talk], sing [hum], comfort [talk] (a fellow afraid within reach), still [endure] (0.6 resist + 0.4 ties resisting near), despair | `still` -> her treadle winds nothing (the tier's wind falls; a shared stillness lets the springs run down: the grilles fail open at the next power failure); `knock` -> the tier's disquiet +0.1 and the knock channel (7.6) | still 0.1, knock 0.15 | grille (watch 3), bowl (-; the v1 cage.gel lines), call (a Carillon pattern: the conditioned feel the pull - 6.4; others unease .1) |
| lavage | walk [walk], stop [resist] (0.8 resist - 0.4 tired), whisper [talk], endure, panic | `stop` -> the floor stops 3 s each time (a pass +0.1 gh; the Sentinels watch the lane) | 0.1 | vapour (endure 2; discomfort .05: a dry, sharp warmth), warm (- ; contentment .05: the warm arches), loop (- ) |
| drover | walk [walk], sit [resist] (0.6 resist + 0.3 ties sitting), talk [talk], look [watch] (hope + curious: the sky), sag [slump] | `sit` -> her arm stops (no tone for her); three sitting stop the round | 0.15 | daylight (watch 5; hope +0.1, memory once "I saw the sky through a grate"), stumble (resist 3) |
| consoler | rigid [endure], turn [resist] (0.7 resist + 0.4 proud), lean [calm] (0.5 + 0.6 F x (1 - stub)), weep [despair], listen [listen] | `turn` -> its comfort x0.5 and its hush x0.3 for her (its hand lifts and waits: `st.hand` 0) | 0.2 | voice (listen 8; grief .3, memory once "It hummed in the voice of someone I love"), phrase (watch 4; hope +0.15: the player's fixed phrase) |
| mimic | talk [speak], blank [resist], spoil [defiant] (0.6 resist + 0.4 will + 0.2 intellectual), watch, endure | `blank` -> mimic gain x (1 - 0.6 blank); `spoil` -> the reel spoiled: that Mask's tell +0.1 instead of falling | 0.15, 0.05 | reel (- ; disgust .1: "they wear what I gave them") |
| lexicon | answer [speak], lie [defiant] (0.6 resist + 0.3 intellectual + 0.2 kind (it saves people)), silent [silence], endure, hoarse [sag] | `lie` -> a lie share of her town's lexicon (`lexicon_lie[town]`): a Mask's slips there x (1 + 0.6 lie); `silence` -> gain x (1 - 0.7 silence) | 0.1, 0.15 | item (watch 3; sadness .1 when it is a thing she knows: "that was the baker's knife") |
| ignition | endure, calm [calm], fear [panic], unrest [resist] (0.6 resist - 0.3 calm), watch | `unrest` -> her charge build x (1 - 0.5 unrest) | 0.1 | arc (struggle 2; fear .1: the crack and the light), tingle (- ) |
| lung | breathe [calm], strike [break] (0.7 resist + 0.4 x ties striking within 60 s + 0.3 stub), stutter [panic], drift [drift], endure, despair | `strike` -> her breath out of the ring's rhythm (sync x (1 - 0.6 x strikers / pacers)); two striking within 30 s -> a **stutter** hive-wide (rhythm at its floor 60 s, a fault chance) and the stutter log names the first | 0.05 | stutter (watch 4; hope +0.05 for those who know: section 7.6), mask (calm 3: the mask lifted, she breathes the hall's air) |
| orrery | endure, count [count] (watch the bowl), dizzy [sag], faint, plead, struggle, cold [endure] | `tense` (from struggle) -> the draw x (1 - 0.3 tense) | 0.1 | bowl (count 4; disgust .1), dizzy, faint, cold (v1 words) |
| spinneret | endure, whisper [talk] (a fellow in the facing row: x2 rate there), struggle, dizzy [sag], watch (the thread), despair | `slack` (from struggle) -> the thread snarls: silk x (1 - 0.4 slack) | 0.1 | bobbin (watch 3; disgust .08) |
| thorn | endure, fever [sag], plead, watch, struggle, despair | `flinch` (from struggle at a dose) -> the dose misses with p = 0.5 flinch (the antigen lost, re-dosed later) | 0.05 | dose (endure 3; fear .1), fever (sag 10; discomfort .2), press (endure 3), reaction (panic 5; fear .3: barred) |
| bellows | endure, drift, plead (thirst), struggle, despair, watch | `tense` -> ichor x (1 - 0.4 tense) | 0.1 | wave (endure 2), flask (- ) |
| bloom | endure, ache [sag], watch (the flasks: what will grow), plead, struggle, despair | `tense` -> collection x (1 - 0.3 tense) | 0.1 | tonic (endure 3; fear .1), ache (sag 6), flask (watch 4; disgust .1, memory once "Something grows in the glass out of my blood") |
| orchard | rest [drift], talk [talk] (the ring of six), eat [endure], refuse [resist] (0.6 resist + 0.3 proud - 0.5 hunger), despair, sleep [doze] | `refuse` -> she pulls the line (it seals): her drip recovery x0.5 (the framework's fed clamp still holds her - care) | 0.1 | drip (- ), transfusion (watch 4; disgust .1), warm (- ; contentment .05) |
| arbour | patient: endure, pain [sag], calm, watch, plead; healer: tend [work], hide [resist] (0.5 resist + 0.4 kind), talk [talk] | `hide` (healer) -> the hive's medicine gain x0.3 (the patient still mends at the full rate: the healer's place only heals) | 0.2 | set (endure 4; pain spike eased by the alignment), cast (- ) |
| inmost | rest [calm], hold [resist] (0.6 resist + 0.5 will - 0.4 F, only when the alarm is heard), flutter [panic], drift [doze], despair, listen [listen] (the beat) | `hold` -> temper's rise x (1 - 0.7 hold): she keeps the hive slow when it would be sharp | 0.2 | alarm (watch 3; fear .2), handover (- ), phrase (calm 4; fear -0.1, hope +0.1) |
| lattice | reckon [work], collude [defiant] (0.5 resist + 0.4 kind + 0.35 x neighbours colluding), strain [sag], drift, despair | `collude` -> with the ring's sum of collude >= 1.5 the next sum is false (missions misfire); each sum a cross-check finds the colluders with p = 0.15 x colluders / 6 | 0.05 | sum (watch 3), check (panic 3; fear .25) |
| murmur | speak [speak], hope [defiant] (0.5 resist + 0.5 kind + 0.3 hope), silent [silence], hoarse [sag], despair | `hope` -> her calm x (1 - 0.6 hope) and every listener's hope +0.02 a phrase; a `help` rumour (7.6) enters every hall she reaches; `silence` -> no calm from her | 0.1, 0.1 | (none: she speaks) |
| galvanic | endure, share [endure] (0.5 kind + 0.4 tie to the weakest), slump [slump], open [resist] (0.8 resist + 0.2 courage - 0.3 ties on the string), despair, watch (the running light) | `share` -> she takes 20% of the weakest neighbour's strain rate (q_min up); `open` -> her cell opens: the string drops for that beat (notes.open) | 0.15, 0.03 | drop (watch 3; fear .05 for all eight), run (- ) |
| stepmill | climb [walk], resist [resist], stumble [resist], slump [slump], despair | `resist` -> her climbing x0.4 and a crown pulse (v1 loom rule: 8 clock s and 4 real s apart) | 0.15 | pulse, stumble, collapse (v1 words, lines `stair.*`) |
| galley | row [work], resist [resist], slump [slump], whisper [talk] (bench neighbours), despair | `resist` -> her stroke x0.4 and a crown pulse | 0.15 | pulse, stroke (- : the drum) |
| yoke | lift [work], carry [work] (0.4 kind + 0.6 tie x partner tired), rest [endure] (both tired), defy [defiant] (0.5 resist + 0.4 x partner defiant), talk [talk], despair | `carry` -> her strain rate x1.5, her partner's x0.5; `rest` -> both resting lock the beam level; `defy` -> both defiant: the beam stops (water 0); a pair defiant a shift is parted (5.7) | 0.1, 0.05, 0.05 | lock (- ), parted (despair 8; grief .3, memory once "They took her from the other end of the beam") |
| palate | taste [endure], refuse [resist] (0.7 resist + 0.4 disgust - 0.3 hunger), nausea [sag], watch, despair, remember [relive] (home flavour) | `refuse` -> gel_q gain x (1 - 0.7 refuse), home flavour x0.5 | 0.15 | cup (- ; disgust .15), home (relive 6; sadness .3, hope .05) |
| somnarium | sleep [doze], dream [dream], wake [calm], drift [drift], lie_awake [watch] (anxiety + fear) | (no resistance: sleep is hers) - `lie_awake` lowers her energy gain x0.6 (not a will flag: her state) | - | wake (calm 4), shift (- : the bell "to work") |
| mindseye | design [work], flaw [defiant] (0.6 resist + 0.4 intellectual + 0.2 craft), strain [sag], watch, despair | `flaw` -> the next design carries a flaw: the upgraded or grown device faults U(2, 5) days later (notes.flaw when traced) | 0.05 | line (watch 3), slate (- ) |
| mirrorhands | perform [work], spoil [defiant] (0.6 resist + 0.3 proud), tire [slump], watch (the looms through the glass), despair | `spoil` -> fidelity 1 - 0.8 spoil: the looms' parts flawed (a loom fault chance +0.02 a gh while her pattern is installed) | 0.05 | taken (despair 6; sadness .2, memory once "They took the craft out of my hands") |
| throatway | curl [endure], panic [claustro], call [call] (muffled), count [listen] (0.4 intellectual + 0.3 curious + 0.3 will) | `count` -> with p = 0.08 x count a trip she learns a `route` rumour fragment (where the tube went: 7.6) | - (world only) | swallow (claustro 3 if fear > 0.5), dock (- ), coast (watch 3; hope +0.1) |
| vigil | watch [watch], avert [silence] (0.6 resist + 0.5 kind when an intruder is in view), guide [defiant] (0.4 hope + 0.4 courage when the intruder is the player in survival), flare [engaged] (forced, involuntary hope), doze [doze], despair | `avert` -> no sighting of what she averts from (the relay "averted"; a blank eye replaced after 1 gh); `guide` -> a light cue the player can read (`st.av` 2: her light leans toward the way) | 0.05, - | sight (engaged 3; hope +0.2 - the flare the Sentinels read unless she averts within 2 s), blink (- ), dark (- ) |
| ganglion | relay [work], scream [break] (0.6 resist + 0.5 x a known scream time now), tap [talk] (0.5 outgoing + 0.4 hope), drift [doze], fear [panic], despair | `scream` -> with two knots screaming within 20 s the deck's crowns slack 60 s and its orders are lost; `tap` -> a pattern passes along the trunk (a `strike` rumour with a time, across decks: 7.6) | 0.02, 0.1 | glimpse (watch 3; a `route` rumour with p = 0.1 a gh), order (- ; fear .05), scream (- ; hope +0.1) |

Lines (`MindSpec.lines`, section 7.7) cover `enter`, every mode with a line gap and every event word. The prefix is the
kind's key (`LINE_KIND` only where a v1 kind needs it: `dynamo` -> `wheel`; the Stair uses `stair`, the Galley `galley`).

### 7.3 Context and drives v2

`_context` reads, beside v1: `c["tone"]` (med.tone, default 0.8), `c["hb"]`, `c["plt"]` (defaults 0), `c["titre"]`,
`c["fever"]` = max(0, temp - 37.2), `c["calls"]` (the strongest learned pattern), `c["amb"]` (the ambient record of her
deck, 7.5), `c["ties"]` (her ties within her kind's social range: count and the strongest), `c["know"]` (her strongest
rumour's strength and kind), `c["kin_here"]` (a kin in this hive, known: a `kin` rumour or a `kin_seen`).

Drives v2 (additions to v1 `_drives`, all small): `weak += 1.0 hb + 0.5 plt + 0.6 fever`; `tired += 0.3 hb + 0.2 (1 - tone)`;
`resist += 0.2 x share of her neighbours resisting` (solidarity: tie-weighted) `+ 0.15` while she holds a `door` or
`route` rumour >= 0.6 (something to wait for); `despair -= 0.25` while she knows a `help` rumour >= 0.5 or a kin is near;
`numb += 0.5 x calls` (the conditioning). Hope moves (v1 events) plus: dark +0.05 (the thing failed), a scream or a strike
she knew of +0.1, a `help` rumour heard +0.1 (once a rumour), the Consoler's or the Heart's player phrase +0.1-0.15.

### 7.4 Will channels: the master rules

1. A resisting mode writes its flag (v1 `_will` formula: `0.25 + 0.4 will + 0.15 courage + 0.2 stub - 0.4 quell - 0.3
   tired - 0.2 ex`, decaying x0.6 a tick out of the mode).
2. The device reads it only through `will(ah, flag, bg)` and scales a named rate (7.2); its effect shows in `st` and/or the
   output within a beat (never theatre: U-W).
3. The hive notices only traces (5.11); its answers are moves (parting, replacing, re-grading, berths for escapers) or the
   crown's v1 pulse on crowned kinds - **never a new harm**.
4. Collective channels (the strike, the scream, the sit-down, the shared stillness, the colluding ring) count flags
   within the device's adjacency (`kindspec.social["adjacent"]`) and fire on a threshold; they are where women who have
   never met must agree - and how they learn to is social life (7.6).

### 7.5 How the factory reaches her mind: the ambient record (`sentient/hollow/ambient.py`)

`ambient.update(H, hive, now)` (each beat, O(devices on the deck) using the index; skipped for far hives) writes
`eco["amb"][d-1]`:

```python
{"bpm": 0..4, "steady": 0..1,          # the Heart's beat as heard on the deck (louder toward the column)
 "breath": 0..1, "stutter_t": clock,   # the Lung's rhythm; the last stutter
 "bell": {"pat": name, "hall": room, "t": clock},   # a Carillon call playing (deck 1; muffled on 2 and 3)
 "haze": [room, ...],                  # halls a Censer's haze lies over
 "murmur": {"calm": 0..1, "hope": 0..1},   # what the Murmur's voice carries into this deck now
 "alarm": 0..1, "band": "full"|..., "dark_t": clock, "light_t": clock,      # power: the deck's band and its last change
 "strike_t": clock, "scream_t": clock, "stop_t": clock, "shift_t": clock,   # the last of each hive event
 "sights": {room: [kind, ...]}}        # the spectacle kinds working in each hall (for first sights)
```

**Events to minds** (`ambient.tell(H, hive)`, each beat): every captive **in the world** on deck d whose last ambient word
was >= 20 real s ago gets at most one word, in this order of precedence:

| word | when | forced mode s | feelings / hope | line key |
|---|---|---|---|---|
| `heart_stop` | `stop_t` within 60 s (any deck: the beat everyone hears stops) | watch 6 | fear .2, hope +0.05 | `amb.heart_stop` |
| `dark` | her deck's band became `failed` within 30 s | panic 4 (or watch for the brave) | fear .15, hope +0.05 ("the thing failed") | `amb.dark` |
| `light` | her deck un-failed within 30 s | - | hope -0.05 | `amb.light` |
| `strike` | `strike_t` within 30 s and she is on deck 1 or knows a `strike` rumour | watch 3 | hope +0.1 for those who know, fear .05 else | `amb.strike` |
| `scream` | `scream_t` within 30 s on her deck | watch 3 | hope +0.1 (crowned: a breakthrough chance +0.3 once) | `amb.scream` |
| `bells` | a call in her hall or an adjacent one within 10 s | (the conditioned: the pull, 6.4) | unease .1 (fear .05) | `amb.bells` |
| `haze` | her hall under a haze | (the Censer sedates bodies itself, R4) | fear x0.7 (applied by the Censer) | `amb.haze` |
| `shift` | `shift_t` within 10 s and she is on a roster | - | - | `amb.shift` |
| first sight | a spectacle kind working in her hall she has not seen this hold (`ah.fl`) | watch 5 | fear .1, disgust .05; a memory once ("I saw women turned on a wheel like beads") | `sight.<kind>` (carousel, shelfward, lavage, lung, orrery, bellows, galley, stepmill, inmost, throatway, vigil, ganglion) |

Out of the world nothing is told (no mind runs); the record is still written so a captive coming back reads the last
events in `on_return` (a stopped heart while she was away: a memory if she knew it, nothing else). Loose and penned
captives read the same record through `captive_mind.candidates` (v1 path) for hope and fear only. Cost: one dict read
per mind tick; the update is O(devices in the hive index for the deck).

### 7.6 Social life (`sentient/hollow/social.py`)

**Ties.** `sm["soc"]["ties"] = {nid: w}` (cap 12, the strongest kept): seeded from kin and friends in her relations (0.8)
and townswomen held here (0.3); growing while two women are within their kinds' social range and awake: `w += (1 - w) x
(1 - exp(-0.02 h))`; fading 0.01 a game day apart; +0.1 for a comfort, +0.2 for a shared strike, a shared stillness or a
carried shift at the Yoke. Ties feed the Yoke's pairing, solidarity, contagion and plans.

**Rumours.** `hive["social"]["rum"][rid] = {"k": kind, "at": cell or dev id, "deck": d, "t": clock, "src": nid, "true":
bool, "until": clock}` (cap 32, the oldest dropped):

| kind | born of | true? | what it is good for |
|---|---|---|---|
| `door` | a rower (sap low for 1 gh: "the doors go slack"), a loose captive who saw a door open | yes while sap < 0.25 at that place | a plan's trigger and goal |
| `route` | a capsule passenger counting turns (7.2), a relay's glimpse, a woman shown the Design Slate's deck plan, a Vigil who sees the gate | yes (a fragment: a station and the next) | a plan's goal (the path from her deck to the Surface Lock or the gate) |
| `help` | someone from outside seen (v1 `rescuer_seen`), the Murmur's slipped hope, the Consoler's or the Heart's player phrase | as heard | despair down, hope up |
| `kin` | `kin_seen`, a kept voice recognised at the Consoler | yes | ties; a plan includes the kin |
| `strike` | a tap along the Ganglion's trunk, a pacer's whisper | a time and a sign | the strike and the scream coordinate |
| `count` | the Lavage's hiss, the spinners' rows: a Sentinel's round timing | yes for a game day | a plan's timing (night windows) |

**Knowing.** `sm["soc"]["know"] = {rid: s}` (cap 8, the strongest kept; s fades 0.05 a game day unless refreshed).

**Transmission in the world** (once a real second, inside `captive_mind.tick` for a captive in a whispering mode: talk,
whisper, knock, sing, comfort, tap): to every awake captive within her kind's social range (R1 `social`: a tier's ten
niches 3 m (knock codes: the whole tier, rate x0.3), the Spinneret's facing rows 4 m (rate x2), the Galley's bench 2 m,
the Lattice and the Orchard rings 3 m, the String's neighbours 2 m, the Yoke's partner, the Drover's ring 6 m, the
Lavage's line 3 m, the Ganglion's trunk (`tap`: every relay on any deck, rate x0.5)): for each rumour she knows with s >=
0.3, `p = 0.05 x openness x (0.5 + tie) x (1 - 0.8 quell_listener)` a second; the listener's `s = max(s, 0.6 x s_speaker)`.
**In the background** (each beat, `social.bg`): for each device group with an adjacency, each pair passes a rumour with
`q = 1 - exp(-0.6 x tie x h)` (seeded `hash64(hive seed, "soc", beat)`), so the unwatched hive whispers too.

**Plans.** `hive["social"]["plans"][pid] = {"m": [nids <= 4], "rid": rid, "ready": 0..1, "trig": "power"|"sap"|"release"|
"night"|"capsule", "t": clock}` (cap 8). A plan forms when two or more captives with a tie >= 0.5 both know a `door` or
`route` rumour at s >= 0.6; `ready += 0.1 x h x mean((courage + hope) / 2)`. When `ready >= 0.7` and its window opens -
the deck in RELEASE or FAILED (grilles fail open where the springs are bled or run down, devices let go), sap < 0.25 at
the rumour's door, a member released (freed, set down by the floor), night with a member loose, a capsule coasted open
with a member in it - each member who is loose (or becomes so) takes `HollowEscape(mode="plan", goal=the rumour's place)`
with +0.6 and the others follow the first (`follow` target). A plan dissolves when a member is moved off the deck or
caught; the Sentinel who caught them notes every member it saw (`notes.escape`); a woman in two dissolved plans is held
in berths (no talk in stasis) by the Cantor's holding choice.

**Solidarity, collusion, contagion** (the collective channels of 7.4): a resisting flag in a device group raises the
same mode's score of her neighbours by `0.4 x tie` for 60 s (the strike, the sit-down, the shared stillness, the colluding
ring); `share` and `carry` move strain between women who care (the String, the Yoke); comfort at the bars (v1
`HollowComfort` extended to niches: the neighbour's fear x0.85, hope +0.05). Kin: the Yoke pairs kin first; a kin rumour
makes a plan include her; the Consoler's kept voice tells a listener a kin is held here.

**Bounds.** Rumours 32, plans 8, ties 12 and knowing 8 a captive; transmission O(captives in the world x neighbours) a
second (neighbours <= 9); background O(device groups) a beat. Social life never moves a body by itself: only through
her own scored actions (escape) and the devices' own rules.

### 7.7 Lines (`captive_lines.py`)

Every key in every new kind's `MindSpec.lines` (enter, each mode with a line gap, each event word) has >= 4 `(plain,
strong)` pairs, unique, <= 110 characters, plain pre-modern speech, only the fields `{name} {rel} {full} {first} {town}
{captor} {kin} {device} {job}`, nothing sexual (the three scans), women never "girls"; `THOUGHTS` >= 3 a key; plus
`amb.*` (8 keys) and `sight.<kind>` (12 keys). About 300 kind keys, 1,300 pairs and 950 thoughts: the content work of
the waves, each wave writing its kinds' lines with them. A device that speaks for her (none of the 33 does; the Murmur
and the Lexicon are her own voice) calls `captive_mind.spoke(H, n)` (wave 0).

---------------------------------------------------------------------------------------------------------------------
## 8. The vital floor, rotation and recovery

### 8.1 The ladder: who acts first (per kind, per quantity)

For every quantity a device can move, five lines in strict order - the device's own stop, the Cantor's exit, and wave 0's
three floor marks - so that in normal work only the first two ever act:

```
device stop (R4: the kind eases itself)  <  Cantor exit (R3: moved at the next decision, <= 30 s)
   <  floor soft (wave 0: eased + cantor.ask)  <  floor hard (let go to recovery)  <  lethal (never: the step guard)
```

| quantity | device stops (examples) | Cantor exits | floor clear / soft / hard / lethal |
|---|---|---|---|
| blood loss | Spinneret 0.10, Orrery 0.12 (its bowl counted), Bloom and Bellows <= 0.08 (one line, returned), frame 0.32 (`STOP_LOSS`) | frame plasma 0.55; the draws' sessions | 0.33 / 0.36 / 0.40 / 0.50 |
| dehydration | fed kinds clamp `dehyd <= 0.2` (wave 0 `_feed`); Bellows stops at thirst 0.7 (its drip) | - | 0.15 / 0.25 / 0.50 / 1.0 (the fed clamp holds it under clear) |
| starvation | the same clamp (`starve <= 0.2`) | - | 0.15 / 0.25 / 0.50 / 1.0 |
| oxygen (98 - SpO2) | the Lung's mask: SpO2 94 (4) with a relief valve; the Carousel's breath horn 94 | - | 10 / 13 / 23 / 48 |
| cold (37 - core) | bands: halls 35.9 (1.1); the Orchard 36.6 | - | 1.5 / 2.0 / 3.0 / 9.0 |
| heat (core - 37) | the Thorn's mist at 38.0, its gall at 38.3, band ceiling 38.5 (1.5) | - | 2.0 / 2.5 / 3.5 / 6.0 |
| energy (not a floor vital) | labour stalls at 0.08-0.12; minds at 0.15-0.25; the Vigil dark at 0.15 | shift end; sessions | - (the body collapses at 0 and recovers; kinds stop well before) |
| hb, plt, plasma, tone, strain, hoarse, titre (med, not lethal in the body model) | Orrery hb 0.25; Spinneret plt 0.35; Bellows plasma 0.45; labour strain 0.6 (shunt 0.7 at the String) | R3 exits at the same marks | - (their body effects stay bounded: hb lowers energy to <= 1 - 0.6 hb and raises faint chances; plt raises a wound's bleeding x (1 + plt): both stop at the device's mark) |

`test_hollow_floor2.py` F-L (section 11) checks, for every kind, that each stop is strictly below its exit and every exit
strictly below the soft mark of the vital it touches, from the registry's numbers.

### 8.2 Recovery kinds v2: which device the floor and the exits send her to

Wave 0's `RECOVERY = ("cradle", "berth")` becomes registry-derived: `kindspec.recovery_for(vital_or_med)` -> kinds with a
`recovery` row that treat it, by `prio`:

| need | first | then | then |
|---|---|---|---|
| water, food (dehydration, starvation, hunger, thirst) | orchard (prio 1) | cradle | berth |
| blood (loss) | arbour if a part bleeds (prio 1), else orchard (a transfusion while haem >= 5) | cradle | berth |
| cold | orchard (its band 36.6-37.7) | cradle | berth |
| heat (fever) | cradle (sedated, cooled to the hall band) | orchard | berth |
| air | cradle | (set down: fresh air) | - |
| plasma, hb, plt (Cantor exits) | orchard | cradle | berth |
| strain, energy (labour) | somnarium | cradle | niche |
| hoarse | cradle | niche | - |
| injury (fracture, wound) | arbour | cradle | - |

`Devices._let_out` v2 (wave 0's function, its candidate list replaced): candidates for the failing vital, **same deck
first**; in the world a `transfer` only to a device within 24 m (the same hall or the next) - farther, or on another deck,
she is set down beside the device (`release(n, "floor")`) and a prio-3 order is posted to the best free recovery device
(a Keeper leads or slings her: v1 sling for the senseless); the step guard's lethal case still sets her down at once in
every kind. Out of the world: `put_record` to the best recovery device anywhere (nothing to see). Recovery kinds are never
eased or let out by the floor (wave 0 rule, now for orchard, arbour and somnarium too; the somnarium is `recovery` for
labour only, so a failing *vital* is never sent there).

### 8.3 The new med fields: recovery in and out of every recovery kind

Rates per game day unless written per gh; `drift` (v1 `dev_cradle.drift`) carries the outside rates (`OUT` v2) for
everyone not in a `med_drift` kind; each recovery kind applies its own rates in its `tick`/`bg` (`IN_<KIND>` tables in
`dev_cradle.py` and the new modules). Every field is in `vitals` (the panel; CONTROLS shows it) and in `_context`.

| field | range, default | raised by | OUT (anywhere) | cradle | orchard | somnarium | other | exit at | rested (entry) |
|---|---|---|---|---|---|---|---|---|---|
| `tone` | 0..1, 0.8 at taking | (falls) still devices -0.1/day; labour -0.02/day | -0.05/day in a niche not pacing; 0 pacing | -0.1/day | -0.1/day | -0.02/day | Drover +0.08/gh (+0.1 to 0.7 at the bar) | - | labour entry `tone_f` only |
| `hb` | 0..1 deficit, 0 | Orrery +0.069 a unit; Bloom +0.02 a cycle | -0.06 | -0.12 | -0.18 (+ a transfusion -0.07 a unit) | -0.06 | berth 0 (stasis) | Orrery 0.25 | < 0.06 Orrery; < 0.15 other draws |
| `plt` | 0..1 deficit, 0 | Spinneret +0.08/gh | -0.25 | -0.5 | -0.5 | -0.25 | - | 0.35 | < 0.08 |
| `plasma` (v1) | 0..1 deficit | frame, Bellows +0.024/gh, Thorn press +0.04/gh, Bloom +0.025/gh | -0.25 (v1) | -0.75 (v1) | -0.75 (+ -0.03 a transfusion unit) | -0.25 | - | frame 0.55, Bellows 0.45 | v1 |
| `strain` (v1) | 0..1 | labour, Galvanic, Spark, Mirror Hands | -0.2 (v1) | -0.6 (v1) | -0.2 | -0.06/gh* | - | 0.6 (labour v2), v1 0.85 | < 0.25 labour |
| `hoarse` (v1) | 0..1 | Organ, Murmur, Lexicon +0.08/gh | -0.2 | -0.6 | -0.2 | -0.2 | - | 0.6 / 0.85 | < 0.3 |
| `hush` (v1) | 0..1 | cradle +0.04/gh; Consoler +0.02/gh; home gel +0.02 a meal | -0.15 | +0.96 (v1) | 0 | 0 | - | - | - |
| `calls` | {pattern: 0..1} | cradle +0.04/gh for the patterns played near the cradles; Consoler +0.02/gh; home gel +0.02 | -0.15 each (gone within ~3 days of release) | as raised | 0 | 0 | humming over the bells -0.05 a bell | - | - |
| `titre` | 0..1, 0 | the Thorn's course: dose 1 -> 0.5 at day 5; a booster -> 0.9 at day 3 | after the peak -0.05/day | - | - | - | - | - | press at peak |
| `dose` | `{"n", "t", "peak", "press", "bar"}` | the Thorn | - | - | - | - | - | - | n < 3, 72 gh apart, not barred |
| `mob` | `{"t", "n", "last", "bar"}` (marrow = clamp((now - t) / 48 gh) while mobilising) | the Bloom's tonic | - | - | - | - | - | - | n < 3, 20 days apart, not barred |
| `grade` | `{"build", "stamina", "voice", "nerve", "mind", "t", "sus"}` | the Carousel (measured; the ledger keeps the hive's copy) | - | - | - | - | - | - | - |
| `band` | str or None | the Carousel's bander | removed by release when the player takes it (`hive_band` item) | - | - | - | - | - | - |

`*` the Somnarium's strain recovery: the selection's "x2" read as twice the cradle's per-gh rate during sleep, so a
worker's 8-gh shift (strain ~0.55) clears in her 8-gh sleep (section 10.3).

The **body** fields each recovery kind moves (in its `tick`; `catch_up` applies the same in closed form): **Orchard** -
hunger and thirst toward 0.2 at 0.15 a gh, starvation and dehydration healed x3 (toward 0 at 3 x the body's own rate), the
core held at 36.6-37.7 C (its band), energy +0.06 a gh; **Somnarium** - natural sleep (no sedation), energy +0.3 a gh,
stamina to 1, the mind's stress -0.04 a gh, woken gently at the shift change; **Hush Cradle** - v1 (energy +0.098 a gh,
parts mend, hunger and thirst toward 0.25, sedation 0.7); **Mending Arbour** - a fracture set and knit 0.133 a gh to 0.8,
bleeding -80%, infection -0.08 a gh, bone +0.02 a gh, through `devices.body_parts` only (never an intimate part);
**Transport Rack** - stasis (v1: her clock stops).

Her **true aptitudes** (what the Carousel measures, with noise and her `falter`) derive from her record:
`stamina = clamp(0.5 endurance + 0.3 strength + 0.2 agility)`, `voice = clamp(0.5 charisma + 0.5 skills.get("singing",
skills.get("music", 0)))`, `nerve = clamp(0.4 courage + 0.3 self_control + 0.2 willpower + 0.1 [calm tag])`, `mind =
clamp(0.6 intelligence + 0.2 perception + 0.2 [curious or intellectual tag])`, `build` from height and mass (normalised
to the population); trades from `profession` and `skills` (weaver, tailor -> crafting; cook, baker, farmer -> cooking;
healer, herbalist, physician, nurse -> medicine; carver, smith, carpenter -> crafting; musician ->
music) - a fixed map `kindspec.TRADES`, reviewed against the word scans.

### 8.4 The recovery reserve and the floor's asks in the Cantor

The floor's soft mark calls `cantor.ask` (wave 0); v2 `ask` uses `recovery_for(vital)` and the movers' prio-3 budget, and
replaces any lower-prio order for her. The allocator's recovery reserve (5.5) keeps enough recovery slots free for the
draws it starts, so the floor rarely meets a full recovery wing; when it does, the set-down path and the order stand.

### 8.5 The fuzz over every kind (`test_hollow_floor2.py`, extending wave 0's `floor_fuzz`)

For each of the 47 kinds that holds (33 new + v1), a woman put in from each of the wave-0 profiles (normal, pale,
parched, anaemic, dehydrated, starving, cold, exhausted, sedated, all at once) plus three v2 profiles (hb 0.3, plt 0.4,
febrile 38.4 C), held 2 game days at 40x and at 200x clock: no death ever; no vital past its hard mark while held in a
working device; from a normal body neither the floor nor any stop of another kind's quantity triggers; the device's own
stops act before its exits and both before the floor's soft marks (the ladder); no intimate part touched; every release
lands on a recovery device of the right `treats` or beside the device with a prio-3 order posted.

---------------------------------------------------------------------------------------------------------------------

## 9. Background simulation (far hives and out-of-world occupants)

### 9.1 Cadence tiers (`background.tier(H, hive)`)

| tier | condition | beat | the Cantor | ambient, social |
|---|---|---|---|---|
| near | the player within the hive's extent + 60 blocks horizontally (LAYOUT's `bounds`) | every ~1 real s (v1 `NEAR_EVERY`) | 30 clock s | full |
| far | within 1,000 blocks | every 20 clock s (v1) | 40 clock s (v1) | ambient off; social background on |
| remote | beyond 1,000 blocks | every 120 clock s | 120 clock s | off (rumours and plans frozen) |

Every rate is closed form in `dtc` (capped at a game day as v1), so the tiers change cost, not outcomes (E1).

### 9.2 The device-work cursor (`background.cursor`)

`devices.work(hive, dtc, now)` v2 works a **slice** of the hive's devices a beat in round-robin order (`hive["_cur"]`
index into the stable `index_hive` list), each with its own `dtc_dev = now - dev["wt"]` (capped at a game day), and every
device at least once every `CURSOR_FULL` = 20 clock s near (so `work` sees every device several times a game hour) and
once a far beat far. Slice size: `ceil(N x beat_dt / CURSOR_FULL)` near (a large hive of ~190 devices: ~10 a near beat),
all of them far and remote. Occupants out of the world (`bg`) follow their device's slice. Producers' outputs and
consumers' draws land in the beat's settle with the device's own `dtc_dev`, so the ledger is exact.

### 9.3 The I/O queue

Record loads and writes on the game thread (`load_record` + `json.loads`; `_write`) are the far beat's cost (map_economy
4.2: 14.7 ms spikes today). v2: `background.io` queues them: at most `IO_LOADS = 4` loads and `IO_WRITES = 4` writes a hive
a beat; `put_record`, `release_record`, `_finish_record` (memory, echo), `intake_record`, `pen_put_record`,
`abduct_record` go through the queue when called from the background (the world's own calls stay direct). A queued move
keeps its target slot reserved (`dev["res"][slot] = nid`, cleared when done) so nobody else takes it. The allocator's `bg`
budget (5.10) is set to what the queue can do.

### 9.4 Pending moves (out of the world, after their legs' time)

`hive["moves"] = [{"id": nid, "to": dev_id, "why", "eta": clock, "prio", "fb"}]` (cap 64; one a captive): a move out of the
world completes at `eta = now + sum(legs est_s)` (LAYOUT's router, or 30 clock s a deck crossed + 1 s a block walked by
the hive's estimate) through the I/O queue; until then she stays in her old device or niche (her old place released at
completion, so nobody is ever nowhere). If she comes into the world first, the move becomes an order for a Keeper (5.8)
with the remaining legs. So the watched and the unwatched hive take the same time to move someone.

### 9.5 The same rules watched or not

v1 differed (pens emptied and the wheel staffed only out of the world). v2: the allocator decides for everyone, the
moves differ only in **how** they are carried out (an order for a Keeper, a call, a pending move); pens and niches are
emptied by the same wants; labour is staffed by the same rosters. Test B-EQ (section 11) runs a hive twice from the same
seed - once with the player inside (all in the world it can hold), once far - for 3 game days and requires the same
staffing per line within 10% and the same stocks within 15%.

### 9.6 Cost targets and bounds

| what | target |
|---|---|
| near `_hive_beat_v2` (large hive) | <= 3 ms mean, <= 8 ms max (settle 0.4, cursor slice 1.0, ambient 0.2, social 0.3, the Cantor's decision 1-2 ms every 30 s) |
| far beat | <= 4 ms mean, <= 12 ms max (I/O capped) |
| the Cantor v2 decision | <= 3 ms (60 candidates x 47 kinds) |
| a held captive's mind tick (v2 context, ambient, social) | <= 0.05 ms (v1 measured 0.006) |
| `hollow.json` a large v2 hive | <= 140 KB (devices ~110, eco 2, ledger 15, census 10, social 6, notes 15) |
| bounded lists | hoard 400 stacks, rumours 32, plans 8, moves 64, growth queue 2, walls 64, notes 12 keys, ties 12, knowing 8, `known_places` 64 |

---------------------------------------------------------------------------------------------------------------------
## 10. The balance-tuning harness (`tools/hollow_economy.py`)

### 10.1 What it is

A headless factory run for game days on the **real** registry and the **real** code paths that run out of the world:

```
PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_economy.py --size large --doctrine labor --days 30 --seed 3 \
        --out /tmp/.../eco [--scenario steady|decline|surge|blackout:3|no_heart|sabotage:<kind>:<effect>:<day>] [--dt 50]
```

* **The hive**: `kindspec.SPECS` + `place` counts for the doctrine x size (+ PLUS), device records with `deck` and slots
  (no blocks, no world), the v2 hive record from `economy.init_eco`. The 14 v1 kinds use their v1 counts.
* **The women**: a seeded population of `capacity x U(0.38, 0.45)` (the v2 prefill), records built by the same
  `derive_stats` the game uses (`life/npc.py`), index mirrors with `med`; takings by the v2 mission rate (5.9).
* **A stand-in `H`** (the `tests/test_hollow_safety.py` stand-in grown: `devices` with the real `Devices.work` and the
  index, `s.npcs.index`, a clock, a logger, `logi` with the real trays/hoard but no chunks): every occupant is out of the
  world, so each device runs its real `work()` and every occupant its real `bg()`; the beat is the real
  `_hive_beat_v2` with `dtc = --dt` (one game hour by default); the Cantor is the real `alloc` (moves applied through the
  real pending-move path at their ETA, the router replaced by the hive's estimate).
* **Missions** are abstract (the v1 `cantor.advance` rates): serum taken at departure, towndust and food home, blight.
* **Output** (never into the repository): `<out>/eco_<size>_<doctrine>_<seed>_<scenario>.json` (every check with its
  value and pass/fail) and `.csv` (per game hour: banks and bands per deck, every line, every stock and debt, occupancy by
  kind, moves wanted and done, orders and their ages).

`tests/test_hollow_balance.py` runs it for 3 game days on (small, medium, large) x two doctrines in < 10 s with the
short-run checks; the full 30-day matrix (3 sizes x 5 doctrines x 3 seeds, ~3 min) is the tuning tool, run after every
wave and before calling a wave done.

### 10.2 The checks and the tuning targets

| id | check (30-day steady runs) | target | the prototype (10 hives, 30 days) |
|---|---|---|---|
| H1 no starvation | care debts never older than a game day; every consumer kind's mean satisfaction while it ran | 0 debts > 1 day; >= 0.85 | 0 starved hours; met |
| H2 no runaway | every stock <= cap (by construction); spill over the run | spill <= 25% of production; <= 60% for the doctrine's WANTS products | harvest hives spill haem, silk, serum, ichor at cap (identity floor) - within 60% |
| H3 every line producing | each tier-A producer kind active | >= 5% of game hours (tier B/C built: >= 3%) | met after the injury, hygiene and grading rules gave the Arbour, Lavage and Carousel work |
| H4 every resource consumed | consumption > 0; consumption / production for stocks with sinks | > 0; >= 30% | met (lumen made ~= lumen spent in every hive) |
| H5 power | each deck's bank >= 0.6; FAILED; RELEASE | >= 85% of hours (small >= 70%); never; <= 1% | power mean 0.90-0.98 large/medium labour-choir, 0.66-0.82 harvest, archive, transport; small 0.68-0.72 (min 0.47); never failed |
| H6 lines | torque >= 0.3 by day; sap >= 0.5; water >= 0.25 (drinking never short); pneuma >= 0.3; rhythm mean | >= 80%; >= 85%; >= 95%; >= 90%; >= 0.5 | sap 0.63-0.82, pneuma 0.93-1.0, water 0.26-0.65 (small labour low: the override rule), rhythm 0.53-0.82; torque by day ~0.45 (mean 0.2-0.26 with nights off) |
| H7 no floor in normal work | exits at their rules; no `failing` asks | 0 | 0 |
| H8 recovery | recovery occupancy <= 95%; a drained woman waiting > 24 gh | >= 80% of hours; 0 | Orchard 54-81%, Somnarium 69-87%, cradles 55-93% |
| H9 movers | moves wanted / capacity (per gh); orders prio >= 2 older than 2 gh | <= 0.9; 0 | 6.5 / 10 / 15 moves a gh (small / medium / large) |
| H10 serum, charge | missions dosed; planned launches flown | >= 70%; >= 70% | dosed ~50-60% outside harvest hives (raise press yield or courses: see 10.3 #16); launches 13-22 a month in most hives, small transport and choir short of charge |
| H11 occupancy | holding share of the hive's women (niches, berths, pens) | 35-65% | 35-58% |
| H12 decline | no deadlock: every line running or its fallback active; no care debt > 1 day | met | the large hive held through a 44% loss; the small one browned out to 0.56 and its cisterns ran dry -> rule #17 |
| H13 step size | `--dt 50` vs `--dt 20`: line and stock means | within 5% | (the harness's own check) |

The prototype's ten hives (the model in the scratchpad: hour steps, a simplified version of the formulas above):

| hive | women/cap | power mean/min | torque | sap | water | pneuma | rhythm | lumen | haem | silk | serum | moves/gh | holding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| large labor | 138/243 | 0.98/0.82 | 0.26 | 0.78 | 0.61 | 0.95 | 0.68 | 18 | 20 | 7 | 1.6 | 15.7 | 44% |
| medium harvest | 105/165 | 0.94/0.71 | 0.23 | 0.80 | 0.61 | 0.97 | 0.59 | 16 | 28 | 28 | 23.9 | 10.8 | 35% |
| small transport | 84/100 | 0.72/0.47 | 0.20 | 0.71 | 0.63 | 1.00 | 0.77 | 11 | 10 | 4 | 1.6 | 6.5 | 48% |
| large choir | 134/227 | 0.92/0.79 | 0.26 | 0.80 | 0.62 | 0.99 | 0.62 | 13 | 20 | 5 | 1.8 | 15.1 | 48% |
| medium archive | 111/167 | 0.79/0.52 | 0.24 | 0.82 | 0.65 | 0.96 | 0.67 | 9 | 14 | 5 | 1.3 | 9.8 | 57% |
| small labor | 84/105 | 0.68/0.47 | 0.20 | 0.72 | 0.26 | 0.99 | 0.53 | 12 | 10 | 5 | 1.5 | 6.9 | 56% |
| large harvest | 145/234 | 0.66/0.58 | 0.26 | 0.79 | 0.58 | 0.96 | 0.67 | 27 | 34 | 28 | 28.0 | 15.3 | 43% |
| small choir | 80/102 | 0.70/0.55 | 0.21 | 0.63 | 0.43 | 1.00 | 0.67 | 13 | 11 | 5 | 1.6 | 6.5 | 58% |
| medium transport | 112/174 | 0.82/0.52 | 0.25 | 0.80 | 0.64 | 0.98 | 0.82 | 10 | 14 | 6 | 1.3 | 10.3 | 48% |
| large archive | 141/228 | 0.90/0.80 | 0.26 | 0.80 | 0.64 | 0.93 | 0.69 | 10 | 17 | 5 | 1.2 | 13.9 | 51% |

(power: the minimum deck bank; the hive's banks are per deck. Small hives run near the DIM line on purpose: the tension
the graded bands make visible.)

### 10.3 What the model changed (the refinements this design commits, with the reason)

1. **Stored lines** (sap, pneuma, water, charge) are integrators run in batches when their store is low; running every
   labour line around the clock needed three gangs a line (~75 women in a large hive): power collapsed in five of six
   hives and dragged the blood line with it.
2. **The shift clock** for labour (three 8-gh shifts: work, sleep, off) and the Somnarium at **2/3/5 rows** (a bed for
   each worker of the sleeping shift); its strain recovery **-0.06 a gh** during sleep, so a shift's strain clears in a
   night.
3. **Base loads** 0.05 / 0.08 / 0.10 pu a deck (hall lamps, irises, pumps): without them one walker covered a whole factory
   and the Galvanic String never ran; with 0.15 the dynamo and a string could not keep up and decks failed.
4. **Lumen** 0.05 pu-gh a cell, the discharge proportional and capped at 0.10 + 0.05 a string, recharged by the pile from
   surplus (60%): lumen from blood is a buffer, labour the supply.
5. **Wants are need-gated**; the only floor is the doctrine's identity (0.3 below 90% of cap): a "keep every line ticking"
   floor overproduced ichor, gems and clot-silk and drained donors for nothing.
6. **Transfusions** one a stay, only to a donor with hb > 0.15 or plasma > 0.4, only while haem >= 5 (unlimited
   transfusions ate the bank).
7. **Perfusion** counts occupied flesh devices (and vines).
8. **Loom split** plates 0.5 / silk 0.3 / cells 0.2 in v2 (silk overflowed, plates ran short).
9. **Salt** 0.03 a fold-gh + 0.03 an item; the Orchard's saline 0.005 a couch (salt ran out or piled up otherwise).
10. **Hush resin** 0.02 a gh an occupied cradle.
11. **Vines** 0.35 pod a gh base; feeding 0.025 pod a gh a held woman.
12. **Water in units** (a beam 8 units a gh, cisterns 40 + 20 a beam, drinking 0.03 a held woman).
13. **Lavage** 0.5 gh a pass; **grading** 1 gh; **injuries** about one per 600 labour hours (one per 150 swamped one Arbour).
14. **Press appointments** are not gated by the serum need (a pipeline-gated need starved the presses: serum fell to 0).
15. **Recovery reserve** in the allocator (5.5).
16. Serum coverage sits at 50-60% outside harvest hives in the model: the waves tune toward 70% with the press yield (3 ->
    3.5 x titre) or a second press at a booster peak - the harness's H10 decides.
17. **Care-critical overrides** (5.4): in the decline run a small hive of 29 women ran its cisterns dry because nobody
    "rested" was free for the beam.

### 10.4 Scenarios the harness runs (and what each must show)

| scenario | applied | must show (the cascades of selection 6, no script) |
|---|---|---|
| `sabotage:stepmill:jam:5` | the Stair jammed on day 5 until a Wright's unjam | torque 0 -> belts stop (trays wait, Drones collect), the Carousel at a third of the pace, the Ring and the Lavage stop (tone and hygiene fall), the Spark belt stops; the Cantor's torque need 1.0; recovery within a game day |
| `sabotage:lung:still:5` | the Lung stilled 2 gh | pneuma and rhythm to their floors: capsules coast, moves fall back to walks (moves done per gh drop), output x0.925, stutters |
| `sabotage:inmost:bleed:5` | flow 0.2 for 2 gh | heat falls on every deck: backup lamps draw power; growth processes slow |
| `no_heart` | the Heart's woman cut down without a handover | flow 0.1, decisions x1.2 for 1 gh, a new heart within the next decision |
| `sabotage:galley:relief:5` | sap 0.2 for 1 gh | doors forcible (a `door` rumour born), grilles cannot lift for calls (Keepers lead by hand) |
| `blackout:3` | deck 3 forced to FAILED on day 5 | its holds released, labour stops, the other decks fall through DIM on lumen; a black start (charge 1.0) or the wheel's walkers restore it |
| `decline` | no takings for 30 days, a quarter of the women gone on day 10 | no deadlock; graded decline; dormancy only with no units or no captives |
| `surge` | prefill 60% of capacity | holding <= 65%, recovery not swamped, takings slow (fill > 1) |

---------------------------------------------------------------------------------------------------------------------
## 11. Tests

All plain scripts in the project's style (`check(ok, what)`, values in the message, `ALL OK` / exit 1), run with
`PYTHONDONTWRITEBYTECODE=1 python3 -B`, worlds in `tempfile.mkdtemp`, LLM off, seeded, errors checked (`errors._seen`
filtered by `MINE`). Stand-ins grow from `tests/test_hollow_safety.py` (wave 0) and the body/work-device stand-ins.

| suite (new) | layer, time | sections |
|---|---|---|
| `tests/test_hollow_registry.py` | tables + one Node run, < 3 s | R-1..R-12 (4.6) |
| `tests/test_hollow_economy.py` | stand-ins, < 3 s | **E1** closed form: one 1200 s settle = 1200 x 1 s (every stock and stored line within 1%, every band transition on the same side), and 20 x 60 s; **E2** power bands: a deck taken through DIM, SHED (shed <= 2 idle), RELEASE (one device a beat, lowest `shed` first, care holds), FAILED (power_fail on that deck only), black start (charge 1.0 -> 0.2) and the wheel's own climb; care-first allocation; **E3** lumen: discharge proportional to the deficit and capped, cells spent = dis x h / CELL_E exactly (fractional `lumen_f`), recharge from surplus, step-size independent; **E4** rationing: two consumers share a short stock in proportion, care first in full, the debt booked and paid first from the next production, need 1.0 while a debt stands; **E5** heat: made by labour and fevers, delivered by flow, shared by need, the comfort backup's power draw; **E6** stored lines: sap's uses (doors, grilles, irises, alarm), pneuma's (trips), water's reserve (processes stop in order, drinking never), charge's leak; fallbacks (belts stop -> trays wait; pneuma < 0.3 -> legs walk); **E7** multipliers clamp 0.6..1.4; **E8** logistics: trays, belts by torque, gullets per deck, goods capsules by pneuma, the Vault Hall mirror writes only when the chest is as last written, reconcile counts a taken stack and raises `on_alarm("loot", by=player)` (creative silent), the hoard's FIFO and the router (food, tools, medicine, coins, bait), the vault-read API; **E9** every effect key of 2.11 on a stand-in device; **E10** no dead ends (2.12); **E11** v1 hive: `_hive_beat_v1` unchanged (a recorded beat on fixtures, field for field) |
| `tests/test_hollow_cantor2.py` | stand-ins, < 3 s | **A1** the need vector on fixtures (every formula of 5.2, pipelines, anticipation); **A2** wants, doctrine weights, the identity floor (on below 90% of cap, off above); **A3** fit gates: a 17.9-year-old woman and a man in the candidate pool are never picked for any kind (target_ok on every pick); entry gates; bars; rosters; min_h; **A4** allocate: greedy, diminishing x0.85, the 0.08 threshold, the movers budget, hysteresis (no move for a gain < 0.08, none twice in 2 gh), determinism (same seed, same moves; no global `random`); **A5** the recovery reserve; **A6** care-critical overrides (relaxed to the kind's stops, never past them); **A7** the shift change: A/B/C rotation, targets per line (5.6), the Somnarium bed per sleeper, the clock cut -> orders only; **A8** special allocations: a handover (flow 0.25 for 60 s) and a heart cut down without one (`heart_stop`, freeze 3 s, decisions x1.2 for 1 gh, flow 0.1, a new heart next decision); the Yoke's pairs from ties and a defiant pair parted for good; the Lattice's cross-check; the Thorn's press at peak; the Bloom's tonic plan; Consoler prep seats; **A9** orders v2: prio replace, `fb` (a drained woman never led onto a frame), `after`, `call`, staleness; **A10** missions v2: takings rate, serum at departure and the undosed rule, a launch spends 0.6, a false sum fails the next mission; **A11** notes change fit as 5.11; **A12** a decision < 3 ms at 60 candidates x 47 kinds |
| `tests/test_hollow_castes2.py` | one small v2 world, ~60 s | **C1** the chore index refreshes on work and on touch; castes read it (no full scans: a counter on `devices` iteration stays 0 inside `_wright`); **C2** `chores.do`: materials all-or-nothing, the hive's hand only (the player and strangers refused), done only when the effect returns True; **C3** every ChoreSpec's unseen fallback (the player far, the caste present); **C4** a cross-deck order: the near Keeper puts her in a capsule, the far Keeper's `HollowHandoff` takes her out, she arrives; a capsule waiting 2 gh re-opens the decision; **C5** the Carillon: a hushed woman with the pattern walks herself, an unhushed one does not, a wedged striker -> Keepers; **C6** a frantic woman seen by a Keeper -> a Consoler order; a ward's disquiet -> a Censer breath; **C7** crews per deck and home decks; **C8** < 1 ms of mind per alien a tick |
| `tests/test_hollow_minds2.py` | stand-ins < 5 s + a world section ~25 s | **M1** every mode of every new kind reached (`scen()` cases from each MindSpec's `scen` hints, three attempts of 90 s, v1 pattern); **M2** every event word reaches her mind (forced mode when the kind has it, the line, the feelings, the memory once); **M3** U-W for every will flag: the device's documented factor (flag 1.0 vs 0.0 over the same hour within 5%) and its background constant; **M4** every SPEC hold.m in `DOC_MODES`; **M5** the ambient words: precedence, one per 20 real s, only in the world; `on_return` after a stopped heart; **M6** social: ties grow and fade (closed form in the background), rumours pass in the world (rates within 20% over 2,000 s) and in the background (q formula), caps hold, a plan forms, waits for its window, triggers escapes, dissolves when a member is moved; contagion (strike, sit, stillness, collusion); **M7** the word scans (`test_hollow.py`, `test_hollow_lines.py`, `test_hollow_captive_mind.py` lists) over every new string, rumour text and line; **M8** < 0.05 ms a held captive a tick (v2 context, ambient and social included) |
| `tests/test_hollow_floor2.py` | stand-ins + world | **F-L** the ladder from the registry (8.1); **F-R** the recovery choice per vital (8.2), same deck first, the 24 m transfer rule, a prio-3 order otherwise; **F-Z** the fuzz (8.5): 47 kinds x 13 profiles x {40x, 200x}, 2 game days: no death, no hard mark held, no trigger from a normal body, no intimate part; **F-B** every new med field recovers at its rates outside and in each recovery kind and exits at its marks |
| `tests/test_hollow_background.py` | one medium + one large v2 world | **B1** tiers; **B2** the cursor: slices give the same outputs as working every device every beat (within 1% over a game day); **B3** the I/O queue: <= 4 loads and <= 4 writes a hive a beat, queued moves keep their slot reserved; **B4** pending moves complete at their ETA, become Keeper orders if she enters the world first; **B-EQ** the watched and the unwatched hive: staffing per line within 10%, stocks within 15% over 3 game days; **B6** far beat <= 12 ms max, near <= 8 ms max on the large hive |
| `tests/test_hollow_balance.py` | the harness, < 10 s | 3 game days x (small, medium, large) x (labor, harvest): H1, H2, H4, H5 (relaxed: banks >= 0.5 for 80%), H6, H7, H9 short-run forms; plus one 1-day `sabotage:stepmill:jam` and one `no_heart` run with their cascade signatures |

Per-kind unit sections (each wave's group suite, map_tests 9.2's U1-U10) add, for every new kind, the economy and mind
proofs of this design: **U-E** its `makes` and `eats` at the registry's rates within 2% over a game hour at full
satisfaction, scaled by `ECO.rate` when a stock is short or its deck is DIM, nothing in SHED, its stops before its exits;
**U-W** its will flags (M3); **U-C** its chores open and close on their `when`, their effects, their unseen fallback;
**U-M** its modes and events; **U8** `bg` closed form (one 1200 s step = 1200 one-second steps). The group suites:
`test_hollow_engine_devices.py` (wave 1: stepmill, galley, yoke, lung, inmost, galvanic, throatway, vigil, somnarium,
orchard), `test_hollow_herd_devices.py` (wave 2: carousel, tally, shelfward, censer, carillon, drover, lavage, arbour,
consoler), `test_hollow_blood_devices.py` (wave 3: orrery, spinneret, thorn, bellows, bloom, ignition, palate),
`test_hollow_mind_devices.py` (wave 4: murmur, lattice, mindseye, mimic, lexicon, mirrorhands, ganglion).

---------------------------------------------------------------------------------------------------------------------

## 12. Order of work, risks, open items

### 12.1 Order of work (within the selection's waves)

* **Wave 0 (infrastructure, with LAYOUT's generator v2 and CONTROLS' panel v2)**: `kindspec.py` with the schema, the DSL
  and the 14 v1 rows; every site of 4.5 reading it (R-11 proves v1 unchanged); `economy.py` (init, settle, power v2,
  lines, stocks, caps, debts, the API), `logistics.py` v2 (trays, gullets, capsules, the mirror, the hoard and its router),
  `chores.py` (the v1 jobs as ChoreSpecs, the index, `chores.do`), `alloc.py` (needs, wants, fit, allocate, rosters with
  the dynamo and the loom), `background.py` (cursor, I/O queue, moves), `ambient.py`, `social.py` (ties, rumours, plans
  with the v1 kinds' adjacency: looms whisper), `growth.py`, `tools/hollow_economy.py` and `tools/dump_kindspec.py`;
  tests: registry, economy, cantor2, background, balance (v1 kinds only).
* **Waves 1-4 (the selection's)**: each kind lands complete in this order - its spec row (every field) -> its `dev_<kind>.py`
  (`bg` first, so the harness runs it) -> its MindSpec and lines -> its chores -> (CLIENT's model and pose, CONTROLS'
  panel) -> its unit section -> the harness re-run on the full matrix and the targets re-checked. A wave is done when the
  registry test, its group suite, the floor fuzz, the minds suite and the balance suite pass and the 30-day matrix meets
  10.2.

### 12.2 Risks (this design's)

| risk | mitigation here |
|---|---|
| economy deadlock (no torque -> no sorting -> nobody for the stair) | stored lines and batch labour; every line has a fallback (hand-turned wheel, Drones, walking legs, the wheel's own climb, black start); care-first rationing with debts; care-critical overrides; the harness's decline and sabotage scenarios |
| Keeper throughput in the world | the movers budget; calls for the hushed; out-gates; batched shift changes; same-deck recovery; H9 |
| registry drift across server, client, docs, tests | the registry is the source; R-1..R-12 |
| a content boundary slipping through new mind or social content | the hive's answers are moves, never new harm; `target_ok` in every pick (A3); the word scans over every new string (M7); the will channels only ever lower the hive's yield |
| cost at scale | the cursor, the I/O queue, the chore index, bounded lists, the targets of 9.6 checked in B6, C8, M8, A12 |
| the Vault Hall mirror fighting the player's own chest edits | the mirror writes only a chest it last wrote and that is unchanged; reconcile reads differences only; E8 |
| v1 regressions | v1 beat frozen; registry rows reproduce v1 tables; R-11, E11 |

### 12.3 Open items for the other designs (my assumptions; each owner confirms or replies)

* **LAYOUT**: the hall keys and block shapes of R1; the counts of R8 (the Somnarium at 2/3/5 rows; the tier rules); the
  plan keys `decks`, `deck` and `hall` per device spec, `alcoves` (with the kinds each takes), `gullets`, `stations`; the
  runtime `H.legs`, `H.deck_of`, `H.grow_device`; a tracked-edit path for a regrown device's anchor block; crews' home decks
  and niches.
* **CONTROLS**: verb names, classes and sequences per kind against R7's effect keys (calling `ECO.sabotage` /
  `ECO.take_loot`); the vitals widgets for `hb`, `plt`, `tone`, `titre`, `calls`; the Nexus, Tally and Somnarium views of
  `cantor.view`; the fixed phrase lists (Consoler, Heart, Ganglion taps; the Murmur if the player may speak through it).
* **CLIENT**: the pose names of R1, the `st` keys of R2 (and their steps), the ambient sounds and lights (`amb.*`: the
  heartbeat louder toward the column, the breath pulse on the ceilings, the bells, the dark, the stutter, the scream), the
  first-sight moments; the Vigil's light level from `st.lt` under the light rule.
* **Decided here** (the selection left them open): heat per deck; sap one hive-wide main; mainspring per Shelf Ward tier;
  the missing alarm for a carried or dropped band (the band lying in a hall reads as its wearer there; a Keeper's round to
  that place finds the band - then `missing` with no last place, alarm +0.1: the decoy works once).
* **Still open**: riding an empty capsule (LAYOUT/CONTROLS); a Mask's lure bait leaving the hoard into a town's records
  (town_watch decides; here the item leaves the hoard with its identity).

---------------------------------------------------------------------------------------------------------------------

## Appendix A. Constants (economy.py, alloc.py, background.py, social.py)

| constant | value | section |
|---|---|---|
| `BASE` pu a deck | small 0.05, medium 0.08, large 0.10 | 2.5 |
| `TAU_P` | 300 clock s | 2.5 |
| `CELL_E` | 0.05 pu-gh a lumen cell | 2.5 |
| `DIS_MAX` | 0.10 + 0.05 a Galvanic String | 2.5 |
| `CHG_EFF` | 0.6 | 2.5 |
| trunk `T` | 0.92 + 0.06 brine | 2.5 |
| bands | full >= 0.6, dim 0.3, shed 0.15, release 0.05, failed < 0.05 (un-fails at 0.1) | 2.5 |
| `WEAR_DAYS` | 12 active game days | 3.1 |
| a fault left | 2 game days -> broken | 3.1 |
| growth cost | 3 bloom, 6 plates, 2 silk, 1 core, 1 design (x1.5 plates and silk without) ; 1 game day | 3.2 |
| growth cap | 4 / 6 / 8 a hive; 2 a kind | 3.2 |
| upgrades | +0.1 each, 2 at most | 3.3 |
| water | a beam 8 units a gh; cisterns 40 + 20 a beam; drinking 0.03; reserve 15% | 2.2 |
| stored lines' uses | sap leak 0.025, 0.0004 a held, +0.02 at alarm; pneuma leak 0.02, 0.02 a trip; charge leak 0.02 | 2.2 |
| `CANTOR_EVERY` | 30 clock s (40 far, 120 remote) | 5.1, 9.1 |
| allocation | 60 candidates; threshold 0.08; diminishing x0.85; hysteresis 1.15 stay, 0.6 within 2 gh | 5.4, 5.5 |
| shift | 8 gh; A 00-08, B 08-16, C 16-24 | 5.6 |
| movers | world: free Keepers; calls: 6 a call; bg: 6 a decision | 5.10 |
| `IO_LOADS`, `IO_WRITES` | 4, 4 a hive a beat | 9.3 |
| `CURSOR_FULL` | 20 clock s | 9.2 |
| moves | cap 64 | 9.4 |
| social | ties 12 (+0.02/gh near, -0.01/day apart), knowing 8 (-0.05/day), rumours 32, plans 8 (ready +0.1/gh, fires at 0.7), transmission 0.05/s in the world, q = 1 - exp(-0.6 tie h) in the background | 7.6 |
| ambient | one word a captive per 20 real s; heart_stop 60 s, dark 30 s, strike 30 s, scream 30 s, bells 10 s, shift 10 s | 7.5 |
| tray hold before unseen delivery | `TRAY_H` 2 gh (loom v1: 3 gh) | 2.8 |
| hoard | 400 stacks; the Lexicon routes 10 a gh (Drones 3 a gh) | 2.8 |
| notes | 12 keys a captive; suspicion 3 game days | 5.11 |
