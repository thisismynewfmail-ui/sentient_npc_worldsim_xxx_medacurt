# WP-24 doc delta (plan.md 4.6): the text the I-D closer applies

Two targets: `docs/hollow.md` (the captive's mind; the files list) and `docs/testing.md` (the suites).

## 1. docs/hollow.md - "### The captive's mind (captive_mind.py)"

Anchor: the section `### The captive's mind (captive_mind.py)` (today one paragraph ending "...`ai/trauma.py` is not used (its
test keeps it the Display Stand's).").

Replace, in that paragraph, the sentence

> One voice: a device that speaks for her (the Echo Cistern's probe) says its line and calls
> `captive_mind.spoke(H, n, now)`, so her mind's spacing starts again from it - the `speak` event is her mode and her
> feelings, never a second line in the same breath.

with

> One voice: a device that speaks for her (the Echo Cistern's plate) says its line and calls
> `captive_mind.spoke(H, n, now)`, so her mind's spacing starts again from it - the `speak` event is her mode and her
> feelings, never a second line in the same breath; and her own words wait while the plate's next forced line is due
> (its session on the device record: from its earliest to its latest time), so no line of hers comes two seconds before
> it either. `captive_mind.may_speak(H, n, now)` is the same rule for a device to ask before its line.

Replace "The lasting harm is `n.d["hollow_scar"]` (`sev` halving every 5 game days, `kinds`, `pk`)" with

> The lasting harm is `n.d["hollow_scar"]` (`sev`, `kinds`, `pk`): it counts only the distressing kinds she was held in
> (the KindSpec row's `distressing` flag - never the Lavage, the Drover, the Orchard, the Somnarium or the Consoler, nor
> the hive's own furniture; audit D8) and fades by half every five game days (`SCAR_HALF`) once she is out - from its
> worst (about 0.9) to under 0.1 in about sixteen days. The Memory Loom's gaps reach her persona only through
> `dev_memory.gaps_now` (each name back within one to three game days, never past five; audit D4): she is never told of
> a gap that has closed, and a woman once held is told of names still lost only while they are.

In the same paragraph's list of what she does loose or penned, replace

> `hollow_escape` for the gate, `hollow_flee`, `hollow_hail`).

with

> `hollow_escape` for the gate, `hollow_stay_with` the one who went first, `hollow_flee`, `hollow_hail`).

Append after the paragraph (new subsections of the same section):

> **The factory's minds (economy_minds.md 7; WP-24).** Every kind whose KindSpec row carries a MindSpec
> (`SPECS[k]["mind"]`) has its tables built from it at import (`captive_mind.load_minds`): its modes (`KIND_MODES`), its
> own modes' SPEC rows as per-kind overlays (`KSPEC[(kind, mode)]`; each shown as one of the 32 documented `hold.m` - no
> new `hold.m`), their classes (`KCLASS`: resisting, urgent, quiet), its events (`KEVENTS`, before the shared `EVENTS`),
> its will flags (`_WILL`, `WILL_OF`), its panel words (`WORDS[(kind, mode)]`), and the names of its Kind's hooks (an
> event may force a mode that is not one of the kind's own - the Consoler's phrase her watching, the Thorn's fever a
> sag: `EV_MODES`, `_forceable` -, shown for the event's seconds by its documented `hold.m`, with the kind's own words
> for it when its text module has them, and no routine line): `scores(c, d, cm, now) -> {mode: score}` (`mind.scores`; a
> mode it does not score, or scores with no finite number, is scored from the drives by its `hold.m`), `feel(H, n, ah,
> rt, cm, c, now, dt)` (what its procedure does to her feelings) and the body text (`mind.body_text(n, now)`, for the
> persona). The ten v1 kinds keep their own branches; their rows say `branch: "v1"` and agree with them
> (tests/test_hollow_minds2.py M4). A kind's words live in `sentient/hollow/klines/<key>.py` (`LINES`, `THOUGHTS`,
> `PERSONA`, `WORDS`, `PAINS`, and the panel's `DONE`, `LOG`), merged at import by `captive_lines.load_klines`,
> `captive_mind.load_klines` and `panel_text.load_klines` for every module named in `klines/__init__.py`'s `KINDS`, each
> checked first (its own kind's keys only, one-line strings) and refused with a `ValueError` naming it.
>
> Her context reads, beside v1's, the new med fields - `tone` (default 0.8), `hb`, `plt`, `titre` -, the fever (the body's
> temperature over 37.2), the strongest pattern she was conditioned to (`med.calls`), the ambient record of her deck and her
> social life (below); her drives move a little with them (7.3): `weak += hb + 0.5 plt + 0.6 fever`, `tired += 0.3 hb +
> 0.2 (1 - tone)`, `resist += 0.2 x` the tie-weighted share of her neighbours standing against the machine `+ 0.15` while
> she holds a door or a route rumour at 0.6, `despair -= 0.25` while she knows help is on its way or a kin of hers is held
> here, `numb += 0.5 x calls`. A resisting mode writes its will flag into her hold by one formula for every kind (v1's);
> the device reads it through `kindspec.will(ah, flag, bg)` - in the world her value, out of it the row's background
> constant - always to lower the hive's yield, never as a harm.
>
> **The player's words and taps (integration G-11).** A phrase verb (`panel_text.PHRASES`) or a tap on the Ganglion's plate
> (`TAPS`) sets `ah["phrase_ev"]` / `ah["tap_ev"]`; her next tick hears it as the event word `phrase` / `tap`: its effect by
> key from `captive_mind.PHRASE_FX` (help +0.15 hope, hold -0.10 fear, name +0.05 will - a while's courage, at most 0.15,
> fading 0.05 a game hour -, look +0.15 hope, breathe -0.10 fear and the calm held more easily for a minute) and `TAP_FX`
> (+0.10 hope), halved for every time she heard the same key in the last four game hours (`HEARD_H`) and softened by the
> haze; the kind's own `phrase`/`tap` event row (its mode, its line) when it has one, else a thought. "Help is coming" and
> "your people are looking for you" are a help rumour to her; a tap passes on as a strike's sign along the trunk three
> times in ten.
>
> **The ambient record (ambient.py; economy_minds.md 7.5).** Each near beat of a factory hive (`background.ambient_on`)
> `ambient.update` brings each deck's record `eco["amb"][d - 1]` up to now: its power band and when it went dark or came
> back (`band`, `dark_t`, `light_t`), the alarm, the shift (`shift_t`), the strongest ward disquiet (`disquiet`, the
> Cantor's calm need), the spectacle kinds working in each hall (`sights`; the devices are scanned for these two every 5
> clock s, `SCAN_S`, and at once when the hive's devices change), keeping what others write (the Cantor's `stop_t` on a
> heart cut down; `ambient.event(hive, key, now, deck)` for a kind's strike or scream); a kind that adds to its deck
> (`amb.adds`) writes its keys from its Kind's `amb(H, hive, dev, rec, now)` hook. A v1 hive's record is read from its
> single deck (its power as a band). Once a real second a held woman in the world asks `ambient.word` for the one word
> due (at most one every 20 real s, nothing out of the world), by precedence: a stopped heart (any deck, 60 s), the dark
> (30 s: the brave watch, the timid panic), the light coming back, a breath strike (deck 1, or she knows of it), a
> relay's scream, the bells in her hall or one it opens onto, the haze over her hall, the shift (on a roster), a first
> sight of a spectacle kind in her hall (once a hold, a memory) - its feelings, hope, forced mode, its line
> (`amb.<word>`, `sight.<kind>`). A loose or a penned woman hears the same record for hope and fear only
> (`ambient.loose_word`: no forced mode, no line). A change found after the record was not being kept (`kept_t`,
> `STALE_RS` 10 real s: the hive was far) is no news: it is dated by the economy's own clock when that has it, else not
> at all. Coming back into the world, a heart that stopped while she was away is a memory, if she was awake.
>
> **Social life (social.py; economy_minds.md 7.6).** Ties (`sm["soc"]["ties"]`, cap 12) are seeded at her intake (kin
> and friends held here 0.8, a woman of her town 0.3), grow while two women are within their kinds' social range and
> awake (`w += (1 - w)(1 - exp(-0.02 h))`), fade 0.01 a game day apart (closed form both), +0.1 for a comfort at the
> bars. Rumours (`hive["social"]["rum"]`, cap 32; door, route, help, kin, strike, count) are born of what women see -
> someone from outside, a kin among the held, a door that stood open to her or gave to her weight (kept by the door
> itself, and true while it lets anybody through or the sap is out), the watchers' rounds counted from a device, the
> player's phrases and taps - and known at a strength (`sm["soc"]["know"]`, cap 8, fading 0.05 a game day unless heard
> again). In a whispering mode of her own kind (talk, whisper, knock, sing, comfort, tap) she passes what she knows at
> 0.3 or more to each awake woman in range, p = 0.05 x openness x (0.5 + tie) x (1 - 0.8 quell) a real second, the
> listener knowing it at 0.6 x hers, and the line she whispered goes into `Devices.say` at her device (the panels'
> whisper logs, G-9); in the background (`social.bg`, beat2's step 8: near "full", far "bg", remote frozen -
> `background.social_mode`; a near hive's one-second beats are gathered into one pass every 5 clock s, `STEP_S`, all of
> it closed form) each pair of a device group with an adjacency (a row within range, a ring, a tier with knock codes at
> x0.3, a pair, a string, a trunk) or a pen passes each rumour with q = 1 - exp(-0.6 x tie x h). Two women held in the
> world whisper by their minds instead; a pen's always by this pass, so at one rate watched or not - in the world aloud,
> what is news to her hers to think of, and never to a woman asleep (the hours one of them slept beside the other,
> `hive["social"]["slept"]`, are made up for once both are awake). A v1 hive's social life is stepped by its minds in
> the world every 20 clock s. A neighbour's stand (a resisting mode) raises the same mode of hers by 0.4 x tie for 60 s.
> Plans (`hive["social"]["plans"]`, cap 8, four women each) form between two women tied 0.5 or more who both know the
> same door or route at 0.6 (a kin held here joins), ripen 0.1 a game hour x the members' mean (courage + hope) / 2
> (x1.5 with the watchers' rounds counted), and at 0.7 wait for their window: low sap at a door, the deck's power in
> RELEASE or FAILED, night with a member loose, a member let out (within a game hour of it, in the world or out of it;
> by day one long loose is no window). Then a loose member is offered the plan's escape (`HollowEscape` mode `plan`: to
> the plan's door, then for the gate; +0.6 over her own run); the first of them leads, and the others keep with her
> while she is on her way within 24 m (below), else go by themselves. The window stands as long as its cause does, or
> somebody is on her way. Who ran it and found the way shut - and those of it beside her, who saw it - do not run it
> again for 300 s, unless a better cause comes (the sap over the power over the night and a release). A plan dissolves
> when a member is moved off the deck (one who is loose runs where she likes) or one who was out is caught again - a
> device, a pen, a cord -, and ends when they are all out. Social life never moves a body by itself and never writes the
> Cantor's notes, an order, a move or a device record: no rumour, whisper or shared stand brings a harsher answer on
> anyone (audit F2).
>
> **Beside the one who went first (`HollowStayWith`).** She goes after her on her own feet, along the way she has seen her
> go (its cells, `TRAIL_STEP` at a time, the next bit looked for while she still walks; until she is by it, to where it
> begins by the hive's router), running while she runs, and stands by her when she stops; at a door that holds them she is
> at a leaf of her own, her fists on it beside hers, and when the other gives it up she has seen it hold (and one
> that gives under both their hands, both know for one that gives). A door that has
> shut between them is hers to try by herself: slack, it gives to her weight and she is on after her; held, she has lost
> her. She loses her too - nobody is ever set down beside anybody - when three ways looked for take her nowhere or she is
> 40 m off, and goes her own way. The way found shut is not run again at once, by herself or behind another. A plan's
> place that lies behind her already (`_behind`) is not gone back to: straight on for the gate. Inside a hive the game's
> own `Follow`, which sets a body down beside the one it follows, is put off (`_own_feet`) for the wish to go along with a
> fellow captive's escape too - never for somebody who takes her along (the player's party).
>
> **Their doors, as she finds them.** The gate and the seal-doors are read by their leaves and the lock on them
> (`captive_mind.door_leaves`, `way_open`): one leaf unlocked, standing open or gone lets anybody through; all of them shut
> hold her, she beats on the one she is at, and learns that they open only for them. A seal-door the sap holds (`sap` in the
> plan: never the gate, never a pen's) goes slack when the sap runs out - `hive["doors"][id]["slack"]`, or the line itself
> under 0.25 (`social.sap_out`) - and is hers to force: both hands and her weight against it (`anim` `press`), by her
> strength, her fear and what she has left in her, 3 s for one rested woman of ordinary strength, sooner with somebody at it
> beside her. The leaf she is at stands open then, unlocked, `hive["doors"][id]["forced"]` says when, and the router is told
> (`route.doors_changed`).
>
> **A pen that shuts nobody in.** A pen whose seal-door has fallen, or stands unlocked or open with none of theirs
> within 4 m of it, is no pen (`_pen`): she does not pace it, she takes the way out. (Pressed to the bars of a shut
> one, her feet past its floor's last cell, she is in it still: `_pen_at`.) 1.5 m clear of its floor and its
> door she is loose on record too (`_left_pen`: stage `loose`, off the pen's `occ`, no longer pinned): they look for her
> in their halls, she is free once she is far enough, and a plan of hers finds its window in it.
>
> **Her run for the gate holds.** Inside a hive's walls, while her `HollowEscape` for the gate is under way, it is
> offered at no less than the game's own away-escape (Brain._captive: `0.95 + 0.8 b + 0.4 frantic`) plus `ESC_HOLD`
> (0.45), one of the Hollow close to her or not (`_hold_over`; one within 6 m takes 0.5 off a run not yet begun, never
> off that floor), so an interrupt's forced decision never swaps that plain search - which cannot find its way through a
> hive's decks - in for her run (routed from WP-02, finding G). Keeping with the one who went first holds the same way.

## 2. docs/hollow.md - "## Files"

Anchor: the files table/list under `## Files`. Add:

> * `sentient/hollow/ambient.py` - the factory's ambient record per deck and its words to the held minds.
> * `sentient/hollow/social.py` - ties, rumours, whispers, plans and the stands the held women take together.
> * `sentient/hollow/klines/` - the factory kinds' words, one module a kind (`KINDS` lists them).

(If the list already names `ambient.py` / `social.py` as WP-05's stubs, replace "stub" with the descriptions above.)

## 3. docs/testing.md - the suites table

Anchor: the row of `python tests/test_hollow_captive_mind.py [--no-world] [seed]`. Replace its ending

> then a smoke world near a hive (`--no-world` leaves it out): every held captive changes modes within 30 s, only
> documented modes sent, under 0.25 ms each a tick, no errors |

with

> then a smoke world near a hive (`--no-world` leaves it out): every held captive's mind chooses within 30 s and every one
> changes modes (in the 30 s, or within 90 s more for a mode her mind kept choosing - a crowned walker may walk on), only
> documented modes sent, under 0.25 ms each a tick, no errors |

Anchor: the row of `python tests/test_hollow_lines.py`. After "every key the captive mind, the alien mind and the town watch
ask for" insert ", the device keys built from the KindSpec dump (each MindSpec's lines under its line prefix; asking for
every key the v1 table did), the ambient words (`amb.*`), the whispered rumours and plans (`soc.*`, `plan.*`)" and after
"taken, hive, hope and despair" insert ", the ambient and social keys, the player's phrases and taps heard". To its content
rules add ", no captive speaking or thinking of offspring, hers or anyone's (decisions.md, Dec 19)".

Add a row after `test_hollow_captive_mind.py`:

> | `python tests/test_hollow_minds2.py [--no-world] [seed]` | ~25 s + ~60 s | the captive mind v2 (economy_minds.md 7): a
> synthetic MindSpec kind (a ring of four seats: its own modes, events, will flag, scores, feelings, body text, words
> from a per-kind text module) and the v1 kinds on stand-ins - every mode reached (M1); every event word, the player's
> phrases and taps (weaker when repeated, help a rumour, a tap's strike) (M2); every will flag read, flag 1.0 vs 0.0
> within 5% of the documented factor, the background constant, the v1 devices reading theirs (M3); every hold.m
> documented, the v1 rows agreeing with the v1 tables, the kind's scores hook scoring its modes (a score that is no
> number not taken), the klines loader merging and refusing (M4); the ambient record (near only) and its words
> (precedence, one per 20 real s, in the world only, the brave and the timid, a first sight once, a v1 hive's dark and
> light, on_return after a stopped heart, a change found after the hive was far no news, the loose and the penned
> hearing it for hope and fear only) (M5); social life - ties grow and fade in closed form, seeding, rumours in the
> world (rate within 20% over 2,000 s) and the background (the q formula), the caps (32 rumours, 8 known, 12 ties, 8
> plans - each held to the design's number, not the module's constant), contagion, F2 (no note, order, move or device
> record changed), a remote hive's frozen, a pen's whispers at one rate watched or not, aloud and heard and never to a
> woman asleep; a plan's whole life (every cause of a window, who leads, the way found shut, caught, moved, all out);
> the others keeping with the one who went first on their own feet in a small real world of blocks; their doors - one
> leaf unlocked, open or gone a way out, a slack one forced by strength, by what she has left and by how many they are,
> and a plan run through one up a real factory's decks on foot; a pen whose door has fallen or stands open left, and
> loose on record (M6); the word scans, her closest never a child of hers (M7); <= 0.05 ms a held captive a world tick
> (M8); her run for the gate holding against the game's own away-escape, one of the Hollow near or not (R2); the Memory
> Loom's gaps (D4); the lasting harm by distressing kinds only (D8); then a world with hives (`--no-world` leaves it
> out) |

Also add `tests/test_hollow_minds2.py` to the light gate's unit list (plan 4.3 names `test_hollow_minds2.py (unit)` - its
`--no-world` form) and to the heavy list (the whole suite).
