# KITS: later finds, in the order of their worth (coordinator, 09:58 UTC). The reports named here lie in runs/<id>/needs.md; nearly all were READ, not run: prove first.

A. **One lock for ten niches** (d3-shelfward 1): `Lock(on="slot")` keys epoch, runtime, tries, answer and clue by the lock id only, so every place of a device shares one pattern and one open state. CONTROLS 4.1.3 / integration 2.2 want one lock per
   place. Key them by lock id + slot for a slot lock, give the client a clue per place, keep v1's saved locks valid.
B. **`economy.running(dev)`: any truthy `st["jam"]` stops the machine** (d3-shelfward 2); there `jam` is a mask of niches. Only a kind's plain 0/1 flag may mean "jammed as a whole".
C. **The crown stays on a woman let go by the floor / power / gone / admin** (d1-stepmill): `devices.CROWN_OFF_WITH`. Prove with a floor release out of a crowned kind.
D. **No gate per place** (d2-arbour 1): `Devices.free_slot`, `background.free_slot`, alloc's `D.free` give out any free place; a place with a role of its own (the arbour's healer) needs an optional kind hook `slot_ok(hive, dev, slot, sm)` read by all three.
E. **`kindspec.recovery_for(need, gen=1)`** offers gen-2 recovery kinds to a v1 hive (d2-arbour 3).
F. **`consoler:4` stands in a mirrored alcove** (d5-consoler 1, MEASURED) and the alcove footprints leave out the effigy's cell (2): `hive2/spots.py`. Together with the spinneret's row (item 10): one commit for the generator's places; then the plan fixtures once.
G. **A knowledge key in an effect cannot name its part** (`stale:hands:<skill>`, `stale:lexicon:<town>` = the last hour's words of that town only; d6-mirrorhands 1, d6-lexicon 3).
H. **Her best skill out of the world** (d6-mirrorhands 3): `npcs._summary` mirrors no skills, so the Cantor cannot pick the skilled in a hive nobody is near: mirror her best skill and level (small, saved, old saves load); a DSL path for "her trade is not
   yet in study.hands" (4).
I. **"A fine plate at 0.1 x hands[crafting]"** is nowhere (d6-mirrorhands 2): with the readers of the studies (item 7).
J. **A public `growth.wear(H, hive, dev, amount, why)`** and "a flaw in another device's work" (d6-mirrorhands 6; the Lathe has the same need).
K. **`panel.rekey` from a kind's own `work()`** when a new round begins (d6-mimic 4): say whether it is allowed, make it safe, and say so in READY.md.
L. **A mode named `talk`** makes a captive choose again at every tick (d6-mimic, "For everyone"): `captive_mind._pick_mode` compares the name. Either reserve the name loudly (the validator refuses it) or compare something that is no name.
M. **Foul women in the niches never get back to the Lavage** (d3-lavage 4): look up what ECONOMY / integration say (hygiene < 0.35) and build the way the Cantor sends her (an appointment like the Carousel's "grade").
N. **Fluids at a tray** (d4-bellows): `logistics.put`/`collect` silently ignore haem, ichor and gel. Say so loudly in the validator (a `collect` chore on a fluid without its own fn is an error).
O. `panel_math.IN["arbour"]["cage"]` seems clamped to >= .5 (d2-arbour 5): check the whole IN table for such triples.
P. **`energy` and `mind` gates**: d3-drover tested N2's effect on its own row: use that as one of N2's checks.
Not for you, passed on elsewhere: injuries to the arbour (wp28), the Mask's seat and willingness (wp23), the runner's gaps (wp31r), service frame and beacons (kitc).

## 10:02 UTC: from the builders on the helper machines (their needs.md lie in farm/<id>/needs.md)
Q. **A lock per place at an EMPTY place** (d1-stepmill 1, d2-yoke 1, d3-drover; found independently by three): `panel.lock_state` answers `st: "shut"` there while `_offers_of` offers nothing ("Nobody is held there."): I-GUARD red for every kind with an on-slot lock, the handbook's demo too
   (`runs/devkit/demo/panel/gate.py --only table,offers,browser`). An empty place's lock answers `st: "none"` (tell `kitc` in READY.md: the browser draws a dash and no live control). Same commit as A. **This one is hot: many of the 33 kinds hit it. Do A + Q first.**
R. `devices.lower_end` rounds to 0.1 s, sometimes UP, so a care dial's held_s can rise by 0.05 s and the monitor undoes the act: floor it (d3-drover).
S. **A verb whose argument is chosen live** (d4-bloom 1: a flask; d5-murmur 2: a deck; others: a woman, a town): `ArgSpec.pick(...)` on a plain button sends nothing. Add a `chips` widget: the server sends `[[value, label, on?], ...]` (at most 12, from the pick's own choices,
   dimmed when not offered), the browser sends the verb with the value (kitc draws it). Fuzz it (stale value, value of another place).
T. `cantor.py` (`c["call"]`, ~line 1011) is True for any non-empty `med.calls`: only patterns of strength >= 0.3 answer: `max(calls.values(), default=0) >= 0.3` (d3-carillon).
U. `tests/test_hollow_minds2.py` M4 asserts that NO factory kind is live: the first live kind turns it red (d4-thorn). Let it check the live kinds' rows the way it checks v1's (hold.m of every live kind among the documented modes), the stubs' only for emptiness.
V. The Lavage promises "a ward's miasma down" and the Shelf Ward makes miasma (`pr.mia`, integration 2.2 / 2.4 of `shelfward`): nothing reads or lowers it. Give it one home: `hive["eco"]`'s ward value (`eco_signal`, your item) that the Shelf Ward's kind raises by foul
   occupants and a Lavage pass or a Censer's haze lowers; read by the Cantor's lavage appointments (M). Write the two calls down in READY.md for d3-shelfward, d3-lavage and d5-censer.

## 10:14 UTC: the next finds (farm/d2-yoke/needs.md, farm/d5-murmur/needs.md, farm/d3-tally/needs.md)
W. **The verb's argument never reaches the economy** (d5-murmur 2): `panel.apply_effect` calls `ECO.sabotage` without `arg`, so `...@deck:0` cuts the device's OWN deck, not the deck the player chose. `apply_effect(..., arg=arg)` -> `eco.sabotage(..., arg=arg)`
   (the economy's function takes it already). The Murmur works round it (no `effect=` on its `cut`, its own call, its row patched after registration): say in READY.md when it can take the workaround out.
X. **`talk` AND `limp`** are the framework's mode names (d2-yoke 3, same as L): `kindspec` refuses both in `mind.modes`, with a message that says why.
Y. **"In the world, held by nothing" and "out of the world" look the same to an entry rule** (d5-murmur 4: `["ah.t","==",0.0]`): a DSL path `world` (0/1), if it is one line; else say no.
Z. `tests/test_hollow_captive_mind.py` `scen()` (d4-thorn): a mode that only the machine's own process brings about is never reached: beside its `dizzy/faint/cold` branch add `elif mode == "fever": b.temp = 38.5`; better, let a kind's module give the cause (`scene = {"fever": fn}`) so
   that no later kind has to touch the suite. The suite asks for every live kind's every mode.
AA. `tests/test_hollow_controls_fuzz.py --kinds <key>` (d4-thorn, d5-censer): F-8's two stand-in dials (`tk_lab`, `tk_ward`) must be in the run whatever the filter; "I-PREFIX ran on 0 prefixes" must not be red for a kind that has no release sequence. (S4's `ECO._fail`: repaired on fp/wp21a.)
BB. A chore's `when` cannot read the player's dial (`dev.p.<dial>`, d5-censer 4): a Keeper walks to a lectern that refuses him. Let the DSL read `dev.p.*`.

## 10:32 UTC: found while the handbook's server chapter was proven (all with a reproduction in `runs/devkit/scratch/server/`: `S`; T = a scene in `S/traps.py`). MEASURED, not read.
CC. **`Devices.release_record` (devices.py:2440): blood given back out of the world never reaches her body** (T1: 3611.9 ml on leaving, 3611.9 ml on return). A care matter: do it early.
DD. **`_update_held` (devices.py:2558): an absence of 25 clock s or less loses what the background did to her** (T2: the loom's strain .0261 back to .0032; organ, dynamo, memory, echo likewise by reading). Breaks "the same life near and far" for every kind.
EE. **A kind whose module fails to import is not registered at all** (devices.py:3415; `S/broken_import2.py broken`): its device is built and answers "it holds nobody" to every put. Either refuse to build it (a dead husk with the admin's note saying why) or say it once a day in the log.
FF. **`ECO.workers` (economy.py:695) trusts `eco_units` without asking whether the machine runs and swallows its exceptions** (T11): a stopped machine can go on making goods. Ask `running(dev)` first unless the kind says it wants to answer itself; make the exception loud (your item 5).
    `ECO.made` also counts a woman past her session's end out of the world (T12).
GG. **`ECO.put` (economy.py:889)**: an instant line is banked as a stray stock; `hands`, `home`, `lexicon` and census-type knowledge are dropped with 0.0 (`S/who_makes.py`). Loud in the validator / one error a kind.
HH. **Junk in a save crashes the load** (T9): `consoles` as a number or bool, a malformed `dev["body"]`.
II. **A literal `%` in an event's memory text loses the whole event** (captive_mind.py:1552; `S/verify3.py`).
JJ. `check_rule` refuses `is False`, `!=`, `not in` on `dev.st.*` / `dev.proc.*` / `dev.p.*` keys the row does not declare (they are TRUE when the key is missing): `["dev.st.on","is",False]` opens a restart chore for ever on every new kind (d3-lavage's draft has it).
KK. The strict row check accepts intimate or unknown touch parts (T8; dropped at run time, so nobody is touched): refuse them loudly. The will-reader check (test_hollow_registry.py:587-592) wants the literal text `ah.get("<flag>"` though `KS.will` is the proper call: accept both.
    `free_s` is mandatory and nothing reads it: use it or drop the duty.
(The registry's word scan that matches inside words, test_hollow_registry.py:1284, is wp31s'.)

## 10:36 UTC: the list is split. YOU KEEP: what you have begun (A + Q in panel.py, N1, N2, W/3: finish and commit them, one READY.md line each), then your items 4, 5, 7-12 and B, F, G, H, I, J, M, N, T, V, FF, GG (economy, cantor, alloc, logistics, growth, hive2/spots).
Taken off you (three new teams, on other machines, from `factory-next`): **kitp** = panel.py / panel_text.py / panel_math.py / widgets.js beyond A + Q + W (6, K, O, S and the panel chapter's bugs); **kitd** = devices.py, background.py, kindspec.py, captive_mind.py's shared parts (C, D, E, L/X, R, Y, BB, CC, DD, EE, HH, II,
JJ, KK); **kitm** = the shared suites (U, Z, AA and every suite that counts on no live factory kind). Do not start those. Commit A + Q + W as soon as it is green and write the READY.md line AT ONCE: kitp builds on it.

## 11:00 UTC (thanks for N1, N2: merged into factory-next as c838d9c). More, small, after your hot ones
LL. **The launch and the black start ask nobody** (d5-ignition 1; `cantor._launch_plan`, `economy.black_start`): charge is drawn with no test for 90 s or a heart over 130, so a ship can be gone before the bolt is seen. Ask each running Spark Gallery an optional `may_arc(H, hive, dev, now)` first (its module has it or gets it: tell its builder in READY.md
    what you call); "no" = the next beat tries again, bounded (after 3 beats it goes without). "Not shed within 6 game hours of a planned launch" (economy_minds): `eff_shed` knows only the doctrine's step.
MM. `cantor.py:1011`: `c["call"]` is True for any non-empty `med.calls`; the strength floor (0.3) is read later by the Keeper: a wasted round. Gate: `max(calls.values()) >= 0.3`.
NN. `economy.settle`'s flow and temper know nothing of a kind's own fear, rest and hold: dev_inmost writes the lines again after each settle (its `work`). If the settle can ask the kind (an optional `line_share(dev, line)`), do it and tell inmost; else leave it and say so.
OO. The fine plate at 0.1 x crafting (Mirror Hands) and `study.hands.cooking` (+0.5 for the Palate's recipe) have no rule: add both.

## 10:56 UTC: red on factory-next c838d9c after your two commits went in (look at it first; the merge itself was clean)
- `tests/test_hollow_ground.py`: "usable ran" dies: `AttributeError: 'NoneType' object has no attribute 'state_src'` (panel.py:2190 `_v_state`, from `P.compiled("loom")` = None at test line 158).
- "days": a medium harvest and a medium archive hive, nobody near, 4 game days: a deck's bank falls to 0.12 / 0.27 (wanted 0.6 from the second day on): is it the new gate that lets the Cantor fill the draws, or the 33 stubs in the registry? Find out which, by running the same scene at 4bf2378 without your commits.
- `tests/test_hollow_cantor2.py` A6 "out of the world refused" and "finding 4: ... the Heart refilled in an unwatched hive" still hold the OLD rule (yours changes both on purpose): new expectations, with the reason in the text.

## 11:03 UTC: thanks for A, Q, W and the reader (merged: 46b0af4; ground "usable", cantor2 A6 and finding 4 are green there; "days" is still red: 0.12 harvest, 0.27 archive)
PP. **The settle reads the row's `stops`** (d6-mindseye, d1-inmost: a worn-out woman goes on being counted, and drawn from, until the Cantor moves her): `ECO.workers` (economy.py:722) leaves out a woman past any of her kind's stops, by the same compiled rule alloc uses (`kd.stops_fn`), for all kinds at once; a kind's own `eco_units` stays free to answer.
    Tell the panel side how to know it (one reader, `economy.at_stop(H, hive, dev, sm)`), so that "resting: she has given enough" is said the same way everywhere. No slower than now for 40 women (time it).
QQ. **A dropped hive's tables are let go** (docz's verifier: docs/hollow.md 1006-1008 promises it, nothing does it): `growth._ORD` / `_HEALED`, `logistics._CLEAN`, `economy._TABS`: one `forget(hid=None)` a module (None = the whole world), idempotent, with a test that drops a hive and unloads a world and finds the tables empty. `kitw` does ambient and social,
    `kitd` background. Write the call list into READY.md: WP-30b puts the calls into the manager.
RR. `test_hollow_cantor2` A12: a decision over 60 women x 47 kinds takes 3.5 to 3.75 ms (fastest rounds 3.0 to 3.2) on this loaded machine against 3.0 ms: the registry grew from 14 to 47 rows. When your hot items are done: profile `Matcher` once and take the cheap things (rules compiled once, masks by need) rather than move the bound.

## 12:05 UTC: DECISION on the shifts (three builders found it: d1-stepmill 1 and 2, d1-galvanic 20, d4-orrery): seats are shared by need, not by order
SS. `alloc.rosters` staffs the labour kinds one after another in `plan.order`, each to its whole target, from one pool. With the Galvanic String, the Stair, the Galley and the Yoke live, the targets of one shift add up to 22-33 seats and three shifts to 66-99 women, in a hive that holds 89: whoever comes last gets nobody
    (looms at 0 of 37 looks, harvest; 4 of 37, archive; the archive's lowest bank from 0.34 to 0.22). The rule from now on, in `rosters()` before its loop (a pure function `share(targets, urg, crew, pool)`, tested by itself):
    1. `pool` = the women who could work this shift (rested, adult, past at least one labour gate, on no other group's roster, not in a session that must run on, no appointment) + the group's own ready workers. Leave a tenth of the hive's women out of labour altogether, always.
    2. `urg[k]` = the need of the line's main product now (need_vector; power counts by the worst deck's bank: under 0.4 it is the most urgent line there is), at least 0.35 for every built line whose target is not 0: no built machine is forgotten for ever.
    3. First the smallest crew that makes the line do anything (row field `crew`, default 1; yoke 2, stepmill 2, galley 2), the most urgent line first, as long as the pool lasts; then every further seat to the line with the largest `urg x (1 - filled / target)`, ties by order; stop at the targets or at the end of the pool. Never above today's targets.
    4. The lines pick their women in the order of urgency (not `plan.order`), each by fit as now; a woman barred from one line may go to the next.
    5. No jitter: a line's cut falls by at most one seat a shift unless its need fell; tags (F1(2)) hold as today; far = near = world.
    Proof: with ALL 33 kinds live (the wip/d* branches merged in a scratch tree: `plan/tools/trial.sh` builds one; or the stand-in rows) over 4 game days, medium harvest, labor, archive: no line with a target stands empty two shifts running while another has more than half of its own; looms staffed in at least 60 % of the looks;
    no deck's lowest bank lower than without the drum; and the sum of all lines' output not lower than now. If women are simply too few for everything, say which numbers (targets, session lengths, `rest`) you would change, with the measured effect, in READY.md: I decide the same hour.
    This comes right after your repair of the loose women: together they are what makes a hive with 33 live machines work at all.
TT. Also from the builders, one line each (they are in the router's list too): `holds._work_devs` names loom and dynamo by hand (a crowned woman walking by herself never chooses the stepmill or the galley): let `KS.crown_order` drive it (tell kitd if it is his file by now).

## 12:18 UTC: from the handbook's economy author (all reproduce at d3bcd13; the proof scripts stand in runs/devkit/scratch/economy/). After the loose women and the shared seats (SS), in this order
UU. **RELEASE does not know the session's end out of the world** (economy.py:2129-2135; `v_release.py`): the woman with 20 gh to go is let out before the one with 2. Order by the time left, near and far alike.
VV. **A line whose only maker is BROKEN freezes for good** (economy.py:1129-1136, 2438-2443; `v_broken_line.py`): 48 gh later torque stands at .6 when the drum is broken and at 0 when it is stopped, so breaking a machine is milder than switching it off. A broken maker counts as a maker of nothing.
WW. **`stale:alloc` never ends** (set economy.py:3821, read cantor.py:1154 and alloc.py:1240, cleared nowhere; `v_builders.py`): give it an hour count like the other tags.
XX. **A machine short of its threshold line goes on eating** salt and water at the full rate, and a woman past her `stops` still counts as working (economy.py:2682-2745, 722; `v_idle_eats.py`; the second half is PP).
YY. **`power_of` ignores `sat`** (economy.py:1397). **A frame halted by `ECO.sabotage "stop"` never restarts by the hive's own hand** (dev_frame.py:358; `v_formula.py`). `lockout` and `freeze:census` have no reader: give them one or take them out of the ledger.
ZZ. **Nerve and `ah.strike` count only in the world** (nerve .40 watched, 1.0 unwatched; economy.py:2452-2503; `v_more.py`): `eco_signal` must carry both, so that a hive does as well far away as near.
AB. `cantor._cand` lacks "preg" for a woman out of the world (kitd's needs 3): the plan may still name her; the door refuses her, but a place stays empty for a decision. Add `not takeable_id(...)`.
AC. Nobody pays a crown out of the stock when a woman is crowned (kitd's needs 4): `stock.crowns` only grows. One crown per crowned woman, back into the stock when it comes off (kitd gives you the moment it comes off).

