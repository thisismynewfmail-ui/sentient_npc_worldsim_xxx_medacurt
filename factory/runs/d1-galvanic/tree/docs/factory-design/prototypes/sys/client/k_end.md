
---------------------------------------------------------------------------------------------------------------------

## 12. Order of work, risks, appendices

### 12.1 Order of work (each step lands with its tests and its pictures read)

| step | content | proves it |
|---|---|---|
| C0a | split `devices.js`: the kit to `biomech.js`, the shaders and materials to `bmat.js`, constants to `anchors.js`; the 14 kinds draw exactly as before | `test_hollow_devices.py` green; the gallery's `--compare` against a run made before the split shows no flagged cell |
| C0b | the KIND v2 contract and `kindMeta`; per-kind radii and the L0-L3 tiers; the build queue and warm-up; `_f` and scratch reuse; the bio array and the lit v2 shading | 11.1 #1-#5 and #7 for the 14 kinds; 11.2 |
| C0c | batches, impostors, deck culling with the browser plan [I-1], `hub.hides` in entities, tether and fx | 11.1 #6, #8; tour `deck*` groups on the first v2 hive |
| C0d | looks [I-5], the crowd, stand-ins for the 14 holding kinds, the crowd LOD for far captives, carried holds, hold extras, kicks | 11.1 #9, #10; 11.3 crowd agreement; gallery `standins` |
| C0e | the panel v2 renderer (v1 specs through it first, then the CONTROLS design's first v2 kinds) | 11.1 #14; `panel_*.png` |
| C0f | the tools v2 (path rules, sheets, report, compare, tour groups) | they run on the 14 kinds |
| C1 | wave 1 kinds (stepmill, galley, yoke, lung, inmost, galvanic, throatway, vigil, somnarium, orchard) + conduits and the living hall (world.js) + the landmarks + the Vigils' lamps | per kind: 11.1 #3, its pose in 11.3, its sheets and tour shots read |
| C2 | wave 2 (carousel, tally, shelfward, censer, carillon, drover, lavage, arbour, consoler) + `chores.js` and person.js `tend` for every kind so far | as above + 11.1 #11 |
| C3 | wave 3 (orrery, spinneret, thorn, bellows, bloom, ignition, palate) | as above |
| C4 | wave 4 (murmur, lattice, mindseye, mimic, lexicon, mirrorhands, ganglion) | as above; the full tour of a large hive of each doctrine |

A kind is done on the client when: its `KIND` entry has every v2 field; its pose case, `HOLD_KINDS`, `HEAD`, `RECLINE` /
lying / speed entries; its sigil (Appendix B) and non-carpet anchor textures; its `SOUNDING` entry, its `service` table,
its fx hooks; `demo`, `view`, `detail`, `cam`; every test of 11.1-11.3 green; its gallery sheet, row sheet, panel and tour
shots read and ticked (10.5).

### 12.2 Risks (ranked)

| # | risk | mitigation |
|---|---|---|
| 1 | the people dominate draw calls in full halls (15-20 a person) | the crowd LOD per kind (`lod.crowd` 14-28 m), stand-ins for the out-of-world, deck culling of everyone on other decks (3.10's arithmetic: every hall under 650) |
| 2 | a moving device and its live occupant out of step (snapshots at 10 Hz, device state at >= 1.2 s) | carried holds: the browser places her by the device's own frame; extrapolated phases corrected over 1 s; a 20 s refresh of moving kinds' phases [I-4] |
| 3 | interfaces from the other designs arrive late or differ (plan, looks, `tend`, `st` keys, panel schema) | every one degrades to today's behaviour; kinds are built against `demo` states first; `SCHEMA` and the `service` tables adapt names; the registry-sync test lists the differences |
| 4 | deck culling hides something seen through an opening nobody listed | wells and portals from the plan; a kind flag `span`; the tour's deck shots and an F6 overlay (`D.debugDecks`) that tints devices by their deck |
| 5 | shader compile hitches and SwiftShader slowness | <= 32 programs compiled asynchronously at start; galleries limited by `--kinds` and groups; fps 6 for tours |
| 6 | a content slip in a picture (a garment drawn as skin, a sheen at the Lavage, an attachment too close, a pose outside the envelope, a client string) | the garment rule in the crowd (tested over all looks), the Lavage's dryness asserted, attachment distance checks, G9, the client half of the word scan, and the content gate in every review |
| 7 | the light rule broken by new glow channels | every channel named `uI/uGlowI/uInner` or added to the watch list (batch column, lamps, impostors); ramps for every event |
| 8 | per-frame allocation creeping in through 33 kinds | the counting three, typed-array counters and the heap measure (11.1 #4) on every run |
| 9 | the stand-in's pose drifting from the live pose | one `holdPose` for both; the 2 cm agreement test per kind |
| 10 | person.js changes (chores, props, band) regress people | `test_hollow_people.py` as today plus the chore checks; chores only when `s.tend` is present |

### 12.3 Appendix A - constants

| name | value | where |
|---|---|---|
| `BUILD_MS`, `BUILD_N` | 3 ms, 6 | devices.js |
| `WARM_R` | 160 m | devices.js |
| tier radii `{build, full, any, free, imp, crowd}` | hero 96/60/110/120/180/28; standard 64/48/72/80/120/28; row 64/40/72/80/140/20; fixture 72/48/90/100/160/- | devices.js (`TIER_LOD`) |
| tier hysteresis | 2 m | devices.js |
| `CROWD_FIG`, boxes a figure | 256, 16 (17 crowned) | standins.js |
| crowd cadence | every frame <= 16 m, every 2nd <= 36 m, every 4th beyond | standins.js |
| `IMP_MAX`, impostor update | 1024 points, every 0.25 s | devices.js |
| `LAMPS` | 6 nearest Vigils | bmat.js / devices.js |
| sparks, capsules | <= 32 a deck, <= 16 capsules in transit | conduits.js |
| plan radius | 220 m (sent and kept) | decks.js |
| deck hysteresis | 1.5 m (2.5 to leave) | decks.js |
| look cache | 512 strings | standins.js |
| item mesh cache | 16 keys | devices.js |
| programs | <= 32 | bmat.js |
| panel | 392 px; cfg throttle 160 ms; `hdev_ui` <= 4 Hz; hold 1200 ms; arm 3 s | devpanel.js / widgets.js |
| landmarks | Heart 90 m, Lung 60 m, -6 dB (x 0.5) per deck boundary | devices.js (sounds) |

### 12.4 Appendix B - sigils (`HDEV_SIGIL`, 32 x 32 masks drawn with `textures.js`'s `Shape` primitives)

| kind | sigil |
|---|---|
| carousel | a ring of six small plates round a hub, one notch for the pawl |
| tally | a tall oval drum with rows of dots |
| shelfward | a 2 x 5 grid of tall niches, each with three bars |
| censer | an urn hanging from a chain over three short curls |
| carillon | a ring with hanging tubes of falling lengths |
| lavage | three arches in perspective over a striped floor |
| drover | a hub with six bent legs |
| consoler | two ovals side by side joined by a small arc |
| mimic | an oval of glass with a fine veil of vertical lines |
| lexicon | a horn's bell over a small tray |
| ignition | a twisted spire with a zigzag bolt over it |
| lung | two lobes inside a cage of ribs |
| orrery | three crossing rings round a dot |
| spinneret | two spindles with a thread between them |
| thorn | a twisted trunk with a claw-branch and two thorns |
| bellows | a ribbed sleeve of segments |
| bloom | five flasks hanging under an arch |
| orchard | a tree with six hanging fruits |
| arbour | an arch with five hanging finger-lines |
| inmost | an anatomical heart - a lumpy mass with vessels and bands (never the love-heart shape) |
| lattice | a sphere with six fingers curving to it |
| murmur | a hood with a horn before it |
| galvanic | eight cells in a row linked to a stack of discs |
| stepmill | a drum with paddles under a rail |
| galley | an oar crossing a ribbed hull |
| yoke | a long beam on a skull |
| palate | a coiled loop with a small cup |
| somnarium | four parallel beds under arcs |
| mindseye | a slab with a line drawing on it |
| mirrorhands | two parallel tubes with fine lines inside |
| throatway | a ribbed tube ending in an iris |
| vigil | a tall cylinder with a lens on top |
| ganglion | a knot with branching lines |

Non-carpet anchors (`P.hdev_top` / `P.hdev_side` cases): chairs (mimic, lexicon, murmur, mindseye, palate, ganglion) reuse
the memory loom's chair painting with their sigil inlaid in the back; cubes (carousel's hub, ignition's base, the yoke's
skull) a ribbed bone column with the sigil on each side; chains (lung, inmost) the cradle's cord picture; the stool
(mirrorhands) the loom's stool.

### 12.5 Appendix C - every message and field the client reads or sends (new in this design)

| direction | message / field | section |
|---|---|---|
| in | `{t:'hollow', kind:'plan', ...}` | 0.3 I-1, 3.7, 3.9 |
| in | `tile.g`, `tile.lk`, `tile.occ` (16), `tile.st` keys of 6.0b | 0.3, 4.1, 6.0b |
| in | snapshot `hold.k` per slot, `tend: {k, j, at}`, optional `called`, `band` | 0.3, 7.1, 4.6, 6.1 |
| in | `fx` kinds of 8.2 | 8.2 |
| in | `hdev_open` v2 (`sig`, `head`, `tabs`, `val`, `occ[].since`, `actions[].cls/hold/arm`, `presets`), `hdev_ui` | 9.1 |
| out | `hdev_act {pos, a, slot, arg?}`, `hdev_cfg`, `hdev_preset {pos, op, name}`, `hdev_close` | 9.1 |
| tools | `/api/hollow/plan`, `/api/hollow/activate`, `hollow_admin {op: 'hive_found', size, doctrine}`, `{op: 'power', v}` | 10.4 |
