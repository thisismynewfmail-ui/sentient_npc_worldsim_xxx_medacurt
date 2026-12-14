
---------------------------------------------------------------------------------------------------------------------

## 6. The 33 kinds, model by model

Shared vocabulary for this section: generators are section 1's, materials section 2's (`chitin bone flesh metal sinew
throat resin cart` lit; `glass memb fluid vein glyph haze glow glowSoft cryst tex` special); `S(k)` = a `seat` geometry
of `SEATS[k]`; "skinned" = one mesh whose rigid pieces move by a bone palette (2.3 `SKIN`, below); `B(s)` = the body
accessor of slot `s` (`D._body(dev, s)`: the same `point(joint, [x,y,z] skin px, out)` / `quat(joint, out)` whether she is
a live model or a crowd figure, so every attachment is written once); "cuffs" = `D._cuffs(...)`: soft chitin rings with a
glow seam at the wrists or ankles from `B(s)` (instanced, one draw per device for all its cuffs). Glows are always
`toward(cur, want, 0.2)`; phases are integrated per device (`dev.ph`, `dev.sm.*`) from rates, never read from the clock.

**Rigid skinning (`SKIN`, added to 2.3).** Articulated machines (arms, oars, fingers, branches, blades, a beam and its
piston, drum segments) are built as ONE geometry per material whose vertices carry `aK` = the index of the piece they
belong to; the vertex program does `p = uBones[int(aK + 0.5)] * p; n = mat3(uBones[...]) * n` with `uBones` a per-device
array of 24 `Matrix4` (allocated in `build`, written in `frame`). Six arms of three bones and their six instruments are
then 2 draws (bone, chitin), not 26. Programs: LIT+SKIN (+1; the total stays <= 32).

**Generic states (the manager, for every kind).** `st.fault` (a worn device: its rhythms stutter - the manager runs the
kind's `frame` with `f.dt * (0.55 + 0.45 * DP.flickerAt(t * 0.5, seed))` - and an amber warning ember pulses at `at`,
0.5 Hz +/-22 %); `st.broken` (dark: glows to 0.1, living parts frozen where they stopped, membranes slack at 0.85 scale);
`st.gr` 0..1 while a device grows into a reserved alcove (the Root Bloom's work: its static body drawn at scale
`0.35 + 0.65 * gr` from its root point under a breathing membrane caul (`memb`, BREATHE) that thins and splits away above
0.9; living parts appear at 0.95); `st.dorm` (a dormant shell in a reserved alcove: only the caul, closed and dim). The
selection's repair, growth and decline are seen, not just counted.

### 6.0 Footprints, anchors, seats and budgets [I-2, I-6]

Local frame: origin the anchor cell's floor centre, `-z` the facing, `+x` right, metres. Reserved cells are inclusive
ranges relative to the anchor cell (x, y, z). Seat frames `[x, y, z, yaw]`: yaw relative to the facing (0 faces -z, `PI`
faces +z, `-PI/2` faces +x, `PI/2` faces -x). Budgets: draws near / far, triangles near.

| # | kind | deck | tier | anchor (shape) | reserved cells x / y / z | at | low | lod (overrides) | batch | seats | hold.k | budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | carousel | 1 | hero | the hub (cube) | -3..3 / 0..6 / -3..3 | 0, 1.4, 0 | | build 96, full 60, any 110 | | moving (6.1) | carousel | 10 / 5 / 28k |
| 2 | tally | 1 | fixture | console before the drum (carpet) | -1..1 / 0..4 / 0..2 | 0, 2.2, 1.1 | | any 90 | | - | - | 6 / 2 / 9k |
| 3 | shelfward | 1 | row | niche 0's floor (carpet) | 0..9 / 0..1 / 0..1 | 4.5, 1, 0.5 | | build 72, full 40, any 80, crowd 14 | yes | `[i, 0.06, 0.5, 0]`, i 0..9 | shelfward | 5 / 2 / 8k |
| 4 | censer | 1 | fixture | floor console (carpet) | console 0/0/0 + body round `g.h` | `g.h - [0, 2.6, 0]` | 0 | any 100 | | - | - | 8 / 3 / 10k |
| 5 | carillon | 1 | fixture | drum console on the balcony (carpet) | console + the well (LAYOUT) | `g.c - [0, 1.5, 0]` | `g.c.y - 4.2` | any 110; span well | | - | - | 9 / 3 / 12k |
| 6 | lavage | 1 | hero | the lane's entry (carpet) | -1..1 / 0..3 / -16..0 | 0, 1.3, -8 | | build 96, full 56, any 100 | | moving (6.6) | lavage | 10 / 4 / 20k |
| 7 | drover | 1 | hero | the ring's centre (carpet) | -3..3 / 0..7 / -3..3 | 0, 2.2, 0 | | build 90, full 56, any 100; span well | | moving (6.7) | drover | 9 / 4 / 14k |
| 8 | consoler | 1 | standard | her cell (carpet) | -1..0 / 0..2 / 0..1 | -0.45, 0.9, 0.2 | | | yes | `[0, 0.46, 0.2, 0]` | consoler | 7 / 2 / 7k |
| 9 | mimic | 1 | standard | her seat (chair) | -1..1 / 0..2 / -3..0 | 0, 1.1, -0.9 | | | | `[0, 0.46, 0, 0]` | mimic | 7 / 3 / 7k |
| 10 | lexicon | 1 | standard | her seat (chair) | -1..1 / 0..3 / -1..0 | 0, 1.0, -0.4 | | | | `[0, 0.46, 0, 0]` | lexicon | 8 / 3 / 7k |
| 11 | ignition | 1 | hero | the spire's base (cube) | -3..3 / 0..(3 + g.sp) / -3..3 | 0, 2.5, 0 | | build 96, full 60, any 110; span well | | `[2.4 sin f, 0.36, -2.4 cos f, PI - f]`, f = PI/4 + k PI/2 | ignition | 13 / 5 / 24k |
| 12 | lung | 1 | hero | the column axis under its ceiling (chain) | r <= 3 from the axis, -9..0 + the throne ring | 0, -4.6, 0 | `g.land` | build 110, full 70, any 130, imp 200; span column | | `[R sin f, land + 0.42, -R cos f, PI - f]`, f = PI/6 + k PI/3 | lung | 12 / 5 / 30k |
| 13 | orrery | 2 | standard | the couch (carpet) | -1..1 / 0..3 / -1..1 | 0, 1.3, 0 | | | yes | `[0, 0.55, 0.15, 0]` | orrery | 8 / 3 / 9k |
| 14 | spinneret | 2 | standard | her stand (carpet) | -1..1 / 0..2 / -1..0 | 0, 1.3, -0.4 | | | yes | `[0, 0.06, 0, 0]` | spinneret | 8 / 3 / 8k |
| 15 | thorn | 2 | standard | the chair (carpet) | -2..2 / 0..3 / -1..2 | 0, 1.6, 0.4 | | | yes | `[0, 0.55, 0, 0]` | thorn | 9 / 3 / 12k |
| 16 | bellows | 2 | row | the bed (carpet) | 0 / 0..2 / -1..1 | 0, 0.9, 0 | | crowd 20 | yes | `[0, 0.62, 0.05, PI]` | bellows | 6 / 2 / 7k |
| 17 | bloom | 2 | standard | the trough (carpet) | -1..1 / 0..2 / -2..1 | 0, 1.2, 0 | | | | `[0, 0.5, 0.05, PI]` | bloom | 8 / 3 / 9k |
| 18 | orchard | 2 | hero | the trunk's foot (carpet) | -3..3 / 0..4 / -3..3 | 0, 1.5, 0 | | crowd 20 | | `[1.9 sin f, 0.55, -1.9 cos f, PI - f]`, f = k PI/3 | orchard | 9 / 3 / 14k |
| 19 | arbour | 2 | standard | the board (carpet) | -1..1 / 0..2 / -1..1 | 0, 1.0, 0 | | | | `[0, 0.62, 0.05, PI]`, `[0.85, 0, 0.1, PI/2]` | arbour, healer | 9 / 3 / 10k |
| 20 | inmost | 2 | hero | the column axis under its ceiling (chain) | r <= 3.2, -8..0 | 0, -3.6, 0 | -7.6 | build 110, full 70, any 130, imp 200; span column | | `[0, -3.4, -0.9, 0]` | inmost | 11 / 5 / 30k |
| 21 | lattice | 2 | hero | the vault's centre (carpet) | -4..4 / 0..5 / -4..4 | 0, 2.2, 0 | | | | `[2.6 sin f, 0.62, -2.6 cos f, PI - f]`, f = k PI/3 | lattice | 9 / 4 / 16k |
| 22 | murmur | 2 | standard | her seat (chair) | 0 / 0..2 / -1..0 | 0, 1.1, -0.2 | | | | `[0, 0.46, 0.05, 0]` | murmur | 6 / 2 / 6k |
| 23 | galvanic | 3 | hero | cell 0 (carpet) | 0..9 / 0..2 / -1..0 | 4.3, 1.0, -0.2 | | build 80, full 50, any 90, crowd 20 | | `[i, 0.48, 0.05, 0]`, i 0..7 | galvanic | 9 / 4 / 14k |
| 24 | stepmill | 3 | hero | stall 0 (carpet) | -1..6 / -2..2 / -1..1 | 2.5, 0.8, -0.3 | -1.6 | | | `[i, 0.46, -0.52, 0]`, i 0..5 | stepmill | 8 / 3 / 14k |
| 25 | galley | 3 | hero | the hull's centre (carpet) | -3..3 / 0..4 / -4..4 | 0, 1.2, 0 | | build 90, full 56, any 100 | | `[s 1.3, 0.46, Z, PI]`, s = -1 for i < 4 else 1, Z = (-1.6, -0.55, 0.5, 1.55)[i % 4] | galley | 9 / 4 / 20k |
| 26 | yoke | 3 | hero | the skull pivot (cube) | -6..6 / -1..3 / -2..2 | 0, 1.4, 0 | -1.2 | build 96, full 60, any 110 | | `[-5.6, 0, 0, -PI/2]`, `[5.6, 0, 0, PI/2]` | yoke | 8 / 3 / 14k |
| 27 | palate | 3 | standard | her seat (chair) | -3..3 / 0..3 / -1..1 | 0, 1.4, 0.3 | | | yes (by `g.seg`) | `[0, 0.55, 0.1, 0]` | palate | 8 / 3 / 12k |
| 28 | somnarium | 3 | row | bed 0 (carpet) | 0..3 / 0..2 / -1..1 | 1.6, 1.0, 0 | | crowd 20 | yes | `[1.05 i, 0.62, 0.05, PI]`, i 0..3 | somnarium | 6 / 2 / 8k |
| 29 | mindseye | 3 | standard | her seat (chair) | -1..1 / 0..2 / -2..0 | 0, 1.2, -0.7 | | | | `[0, 0.55, 0.1, 0]` | mindseye | 7 / 3 / 7k |
| 30 | mirrorhands | 3 | standard | her bench (stool) | -1..1 / 0..2 / -1..0 | 0, 1.0, -0.3 | | | | `[0, 0.48, 0.1, 0]` | mirrorhands | 6 / 2 / 6k |
| 31 | throatway | all | standard | the platform (carpet) | -1..1 / 0..2 / -1..1 (+ its run) | 0, 1.0, 0.2 | | | yes | `[0, 0.42, 0.25, 0]` | throatway | 9 / 3 / 10k |
| 32 | vigil | all | row | the glass's floor (carpet) | 0 / 0..2 / 0 | 0, 1.1, 0 | | full 40, any 80, imp 160 | yes | `[0, 0.08, 0.02, 0]` | vigil | 7 / 2 / 5k |
| 33 | ganglion | all | standard | her seat (chair) | -1..1 / 0..3 / 0..2 | 0, 1.5, 0.6 | | | yes | `[0, 0.48, 0.05, 0]` | ganglion | 8 / 3 / 9k |

Anchors on the floor everywhere (the player always has a cell to aim at); the censer, carillon, lung and inmost bodies
also get `pick` boxes (3.12). Every anchor's stand cell (the Keepers' and Wrights' place, server `stand`) is the cell in
front of it unless LAYOUT says otherwise; the chores' service points (section 7) are within 1.3 m of a stand.

### 6.0b The visual state contract [I-4]

The keys the browser reads in `tile.st` (besides the generic `on`, `fault`, `broken`, `gr`, `dorm`), their range and the
step the server quantises them to (a push happens only when a stepped value changes, at most every 1.2 s). Counters
(`#`) increase by one per event and wrap at 1000. Bitmasks are integers. Missing keys read as 0 / off.

| kind | keys (range, step) |
|---|---|
| carousel | `k` wheel step 0..5; `tq` torque 0..1 (0.1); `act` active stations (6 bits); `mute`; `pane` (0/1); `jam`; `lock` |
| tally | `c` [green, amber, red, violet, dim] fractions (0.05 each); `sort` #; `tg` tangled; `dimv` # (a vial dimmed) |
| shelfward | `g` grilles open (10 bits); `w` mainspring 0..1 (0.1); `sp` spouts; `lamp` 0..1 (0.25); `dq` disquiet 0..1 (0.1); `bled`; `jam` (10 bits jammed open) |
| censer | `dq` 0..1 (0.1); `hz` haze 0..1 (0.25); `ch` charge 0..1 (0.1); `cap`; `crack`; `br` # (breaths) |
| carillon | `wedge`; `muf` (16 bits); `scr`; `call` # (the `hollow_peal` fx carries the sequence) |
| lavage | `d` metres moved 0..24 (0.1); `v` m/s 0..0.3 (0.02); `vap` 0..1 (0.25); `ht` 0..1 (0.25); `jam`; `n` walkers 0..4 |
| drover | `a` boom angle at the push (0.01 rad); `w` rad/s 0..0.55 (0.01); `sup` (6 bits); `sat` (6 bits); `jam`; `slip` # |
| consoler | `hum` 0..1 (0.1); `vc` 0 plain / 1 kept voice; `hand` 0 lifted / 1 resting; `ph` # (a phrase spoken through it) |
| mimic | `rec` 0..1 (0.05); `cov`; `dim` 0..1 (0.25); `spoil`; `mask` (a Mask sits behind) |
| lexicon | `it` item key or ''; `rt` -1 / 0..4 route; `q` queue 0..9; `salt` |
| ignition | `ch` charge 0..1 (0.02); `bs` belt 0..1 (0.1); `gnd` (4 bits); `slip`; `bleed` |
| lung | `ph` breath phase at the push 0..1 (0.05); `per` breath period 6..14 s (0.5); `rh` rhythm 0..1 (0.05); `pn` pneuma 0..1 (0.05); `mask` (6 bits worn); `still`; `ease`; `stut` # |
| orrery | `sp` ring speed 0..1 (0.05); `bowl` 0..1 (0.05); `tilt` 0..1 (0.1); `cw` counterweight shifted; `fl` flasks 0..4 |
| spinneret | `sp` 0..1 (0.1); `bob` 0..1 (0.05); `drip` 0..1 (0.1); `ten` 0..1 (0.1); `seal`; `snarl`; `rk` 0..6; `rest` |
| thorn | `tmp` 0..1 = 37.0..38.5 C (0.05); `fan` 0..1 (0.25); `dose` #; `press`; `fr` 0..1 (0.05); `vi` 0..6; `bind`; `gall` 0..1 (0.25) |
| bellows | `wv` wave rate 0..1 (0.1); `pr` 0..1 (0.1); `fl` 0..1 (0.05); `punct`; `back` |
| bloom | `mob` 0..1 (0.05); `col` 0..1 (0.05); `fl` [5] 0..1 (0.1); `sep` 0..1 (0.1); `chill`; `wth` withered flask -1/0..4 |
| orchard | `dr` [6] drip 0..1 (0.25); `fr` 0..1 (0.1); `tx` (6 bits transfusing); `warm` 0..1 (0.25) |
| arbour | `lim` 0..4; `knit` 0..1 (0.05); `cg` cage 0..1 (0.25); `fing` 0..1 (0.25) |
| inmost | `bpm` 40..140 (2); `fl` flow 0..1 (0.05); `tp` temper 0..1 (0.05); `ho` handover; `stop`; `bleed` |
| lattice | `sum` 0..1 (0.05); `cons` 0..1 (0.05); `cnt` # (consensus); `mind` (6 bits); `pause`; `fal` |
| murmur | `ph` # (phrase); `hope` 0..1 (0.25); `cut` (bits per hall vein) |
| galvanic | `cur` 0..1 (0.05); `cells` (8 bits closed); `br` (8 bits bridged); `open`; `pile` 0..1 (0.1); `q` [8] 0..1 (0.1) |
| stepmill | `w` drum rad/s 0..1.2 (0.05); `jam`; `stall` (6 bits stopped); `n` 0..6 |
| galley | `sr` strokes a minute 0..30 (1); `sap` 0..1 (0.05); `ship` (8 bits); `cpl` 0/1; `rel` 0..1 (0.25) |
| yoke | `sr` strokes a minute 0..24 (1); `lock`; `car` 0..2; `cis` 0..1 (0.05); `vlv`; `bias` 0..1 (0.25) |
| palate | `bt` batch 0..1 (0.1); `home`; `cup`; `gel` 0..1 (0.1); `sour` |
| somnarium | `stage` four digits '0'..'3'; `dim` 0..1 (0.25); `warm` 0..1 (0.25); `sh` shift 0..1 (0.05); `wake` (4 bits) |
| mindseye | `des` 0..1 (0.05); `rest`; `smear`; `tools` [<= 4 item keys]; `kind` the bottleneck kind key |
| mirrorhands | `sk` 0..5; `rec` 0..1 (0.05); `scr`; `rest` |
| throatway | `dock` 0 empty / 1 closed / 2 open; `ir` 0..1 (0.25); `pn` 0..1 (0.1); `lock`; `bleed`; `who` 0 / 1 captive / 2 goods |
| vigil | `lt` 6..14 (0.5); `fl` flicker 0..1 (0.1); `rel` 0 sending / 1 averted / 2 blind; `perch`; `shade`; `hood`; `loop`; `open` |
| ganglion | `nv` 0..1 (0.05); `fe` 0 calm / 1 fear / 2 anger / 3 hope; `fid` 0..1 (0.1); `sh` shunted; `gnd` grounded; `damp` |

Every key here has a client reader; the registry-sync test (11.1) fails on a key published by the server but read by no
kind (with a list of server-only keys it may ignore) and on a key the client reads that no server kind publishes.
