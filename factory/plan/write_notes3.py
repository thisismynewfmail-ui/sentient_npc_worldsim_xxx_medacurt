# Writes runs/<id>/coordinator_notes.md for WP-30 (part one) and the 33 device packages (Dec 23). Usage: write_notes3.py [wp30|devices]
import os, sys, json, re
F = '/tmp/claude-0/s/700943689241/scratchpad/factory'
sys.path.insert(0, F + '/runs/launch'); sys.path.insert(0, F + '/plan')
from next_notes import COMMON

PREVIEW = """
## Your base is the integration preview (read this first)
`factory-next` = the trunk `factory` + the current heads of the packages still in their last checks (WP-21a, WP-22, WP-16, WP-24, WP-25, WP-26, v1img,
WP-27, WP-14's births fix){stubs}. Their verifiers may still change details (small repairs on their own branches): build against
their interfaces, not against accidents of their code.
- The coordinator merges finished work into `factory-next` as it lands. Before your final acceptance runs: `git merge --no-ff factory-next` into your branch if it
  moved since (a merge, signed; never a rebase), resolve, re-run what the merge touched.
- Run owncheck with `--base factory-next`.
- A failure that comes from another package's code: prove it on factory-next itself, write it into `F/runs/<your id>/needs.md` (file, function, reproduction,
  the fix you propose) and into your report, and go on. Do not fix it in their files. (`F` = {F}; the package `integ` reconciles the preview's cross-package
  failures: read F/runs/integ/notes.md if it exists.)
"""

WP30 = """
WP-30, PART ONE: the wiring. You make the factory LIVE: everything built so far is called from the game. Today `HollowManager._hive_beat` still runs v1's beat for
every hive, `_found` / `_people` / `_prefill` are v1 style, no v2 hive has a ledger, so in the real game the v2 economy, logistics, growth, the Cantor v2 and the
levels/moves/bud messages are silent. Part two (a later package, `wp30b`: the castes' crews v2, the chore index, `tend`/`called`, the recovery wing, the world
tests at full size) follows WP-23 and WP-28, which are being built beside you right now: leave clean seams for it, and wire what they already
offer if `runs/wp23/interface.md` / `runs/wp28/interface.md` exist by the time you get there.

You are the one owner of `manager.py` and `hooks.py` now (nopreg has a small hunk in manager.py's restore only; wp31s one condition in `_record2` and hive_gen2's
`reserved`: look at their branches and take the same line so the merges stay clean). Files: sentient/hollow/manager.py, hooks.py, hive_gen2.py (`reserved`),
background.py (only the hand-offs below), sentient/sim/interact.py and web/js/player.js (only the hand-offs below; they have no other owner),
tests/test_hollow_factory_world.py (new), tests/test_hive_gen2.py (the reserved view).

Everything routed to you (check each off in your report, with the test that proves it):
1. `_hive_beat` dispatches on `gen`: v1 frozen verbatim as `_hive_beat_v1` (test_hive_v1_pin and the v1 recordings stay green); gen 2 -> `beat2.run`, beaten when
   `background.due(H, hive, now, last)` says so (its tiers' cadences: near / far / remote), staggered over ticks so three hives never beat in the same one.
2. `_found` v2 -> `economy.init_eco(hive, plan)`; a v2 hive of an existing save without `eco` gets one on load (its stocks from its size and doctrine, once),
   never a crash; `Devices` records of older saves topped up (st0).
3. After each v2 beat: `self.logi.beat(hive, now)` if logistics needs it there (read logistics.py: what it says about its callers), then
   `self.logi.after_beat(hive)` at once (runs/wp15/report.md: `looted_short` stays empty with the call - the world test proves it).
4. `_prefill` and `first_station`: v1 -> `kindspec.prefill_fav` / `first_station_v1` with the entry gates (behaviour unchanged); v2 -> `alloc.place_one`.
5. The messages: `levels` flows as soon as a hive has its ledger (WP-14 wired the loop; WP-25 draws it: check it end to end), `bud` through growth's `send_bud`,
   `moves` from `background.moves_msg` near a player - and one EMPTY moves list when the moves end (the client keeps walkers until then).
6. `on_block_broken`: a v2 hive's broken non-device blocks -> `growth.on_block_broken` (runs/wp16/doc_delta.md 3).
7. World unload / shutdown: `economy.forget()`, and clear background's per-hive tables (`_IOQ`, `_BUD`, `_ORD`, `LAST`); a hive caught up after a long gap goes through
   the background's own catch-up, not through thousands of beats.
8. `sm["hl"]` (the look cache the crowd draws from) written at taking, at prefill, and for the held women of an old save (runs/wp13/report.md 254, 305).
9. `strip` / `_stow` pass the person: `hoard_add(hive, items, why, owner=nid, frm=...)`; `interact.open_container` records `p.open['conn'] = conn['id']` (logistics
   honours it); a take from a hive's vault is booked with logistics at the moment it is taken (an identity thing can never be taken twice in one batch of
   messages: runs/wp15/report.md 384, 410, 423); a refresh flag so only an OPEN window refreshes.
10. `background.move` reserves the slot whose occupant has a pending move out (a chained swap: runs/wp22/repair notes) - never two women for one place.
11. The admin `power` op (G-14: the tour's dark shots) under the same rule as the other admin ops.
12. `hooks.snapshot`: `band` exists; send `tend` / `called` when the state exists (WP-23 sets it) at no cost when it does not.
13. `escaped` pops `med.band` and the old "scar" line goes (runs/wp08/report.md 'Residue').
14. A pursuer under 18 stops at a hive's pad (society.py deliver_report -> ai/actions.py Pursue: use route.py's guard from the manager's side).
15. route.py skips a dead hive (growth never lets a hive die with a woman in it): the hunk is yours if it is one condition.
16. The browser's device picking (tall and hanging devices): `web/js/player.js` `_target` calls `g.hollow.pickDevice({origin, direction}, 7)` when the block ray hits
    nothing interactive within 6 m, keeps it as `devPick`, and the use path sends `use_block` at its position (exact text: runs/wp25/report.md section 5;
    runs/wp18/doc_delta.md note 6). Node check + one browser check.
17. The levels' `belt` speed: `logistics.belt_speed(hive)`.
18. `Devices.make` / `remove` / a record replaced bump a generation counter if `economy.scope` offers to use one (runs/econz/report.md row 7) - only if it is cheap.

World test part one (`tests/test_hollow_factory_world.py`, heavy lane, <= 5 min): a small and a large v2 hive with the 14 v1 kinds live, founded through the real
path in a headless world, 2 game days at 40x with a player moving over the decks: the ledger settles (stocks inside their bands, no line dead without
its fallback), the messages arrive (levels, bud, moves, plan), a growth completes in an alcove, watched and unwatched twins of a hive agree (staffing within
10 %, stocks within 15 %), beats inside B6's budget (near <= 8 ms max with three v2 hives close together, far <= 12 ms; measured in CPU time), a save and
reload in the middle, `errors._seen` empty, nobody dead, no hard mark held. Then play it: found one through the F6 path on the real server
(`tests/smoke_server.py` shows how), fly over it, open panels, break a wall, loot a vault, leave for a day and come back.
If the live v2 economy misbehaves in a real world (it has never run there before!), find out why: that is the point of this package. Small wrong numbers in
economy.py / cantor.py / logistics.py go to the owner through needs.md with your measurement; a wiring fault is yours.
"""

# ------------------------------------------------------------------------------------------------- the 33 device packages
DEV_COMMON = """
## The handbook (read it before you write a line; it saves you hours)
`F/runs/devkit/` (F = {F}): `01_server.md` (kindspec row, the Kind hooks, the record, med fields), `02_panel.md` (Controls, verbs, effects,
invariants), `03_economy.md` (lines, stocks, the Cantor, chores, far hives), `04_mind.md` (modes, will, events, every word table), `05_client.md` (the KIND v2 contract,
biomech.js, bmat.js, budgets), `06_look.md` (poses, galleries, art direction), each with a working demo under `F/runs/devkit/demo/`. A section that is not there yet
is still being written: look again a little later. Where the handbook and the code differ, the code is right: say so in your needs.md. `F/runs/devkit/LESSONS.md` (when it exists): what
the builders before you found out; read it before you code and again before your final gate.

## How to work
- If `git cat-file -e factory-next:sentient/hollow/dev_<key>.py` fails, the stubs have not landed yet: follow `F/runs/devkit/EARLY_START.md` (read, design, draft outside the
  repository, then fast-forward). If it succeeds and your branch does not have them, fast-forward or merge `factory-next` first.
- Your seven files, nothing else (allow.txt = exactly those). Order that has worked: the `kspec` row and `st` keys -> the procedure with `bg` -> the panel -> the mind and
  the words -> the kind's own checks -> the model -> the pose -> the pictures -> the page. Commit each part as it works.
- Something you need that the infrastructure lacks, or a bug in it: `F/runs/<your id>/needs.md` (file, function, reproduction, the fix you propose), work round
  it visibly (a line in your report), never edit it. The coordinator routes it the same hour and merges the fix into `factory-next`.
- Gates still being built beside you: the per-kind runner `tests/test_hollow_kind.py` (package wp31r: F/runs/wp31r/interface.md, branch fp/wp31r), the floor suite
  `tests/test_hollow_floor2.py` (wp28: runs/wp28/interface.md), the castes' suite `tests/test_hollow_castes2.py` and `chores.py` (wp23: runs/wp23/interface.md), the harness
  `tests/test_hollow_balance.py` (wp29), the v1 kinds' rich control tables (wp21b, branch fp/wp21b: read its dev_cradle.py, dev_frame.py, dev_memory.py as worked
  examples). When you reach a gate whose suite is not in `factory-next` yet, merge the package's branch into a scratch worktree of your own to run it, or prove the
  same rule in your tests/kinds/<key>.py; list in the report which gates ran in which form. Set `live=True` when everything that can run is green; the wave's
  closer runs the rest.
- The live game around you is being wired by wp30 in parallel: until it lands, a v2 hive in a real world still runs v1's beat. Your proofs run on the stand-in hive
  (`tests/hollowstand.py`) and in the per-kind runner's world mode once it exists.
- `pads` is re-dressing the seat pads (biomech.js `seatGeo`: veined membrane, ribbed quilting, sinew straps instead of glossy upholstery) and `clip` fixes occupants that
  clip their devices: use `SEATS` / `seatGeo` as they are; do not restyle pads locally.
- The machine: 4 cores for some sixty agents. The Node-only and stand-in checks are cheap: run them as often as you like through the light lane. A gallery render of
  one kind takes 10-20 s of the browser lane: render when you have something new to look at, one kind, and read every picture. World suites: once, at the end.

## What makes yours good (the owner reads and plays this)
- "HR Giger, body horror, human factory, human farm ... BE EXTREME", "INTRICATE DESIGN, WELL-DONE VAST INTRICATE PLAYER ACCESSIBLE CONTROLS LIKE THE NPC STAND, FULLY ANIMATED
  DEVICES AND NPCs", "ALL BEHAVIORS MUST BE EMERGENT ... SENTIENT MEANS SENTIENT". The horror is the machine: bone, chitin, tendon, vertebral pipe, a hive that runs on
  people; the person in it is a person (clothed, whole, neutral, thinking).
- One grown organism, not parts standing apart (the art pass's own criticism of its scenes): start from a spine or a root and let everything branch from it with the
  junction generators (`rootFlare`, `boneKnot`, `tendonWrap`, `webbing`, `boneClamp`); a silhouette of its own at 30 m (06_look.md's table gives every kind a different one:
  keep to yours); living parts that show the device's true state (flow, strain, her breath and pulse, power failing, jammed, sabotaged, asleep, empty);
  wear, asymmetry, grime; matte bone and dark lacquer with few warm lights.
- Cause and effect chained and visible: what she does changes the machine (her will flags), what the machine does changes her (rates the panel shows honestly), what
  the hive lacks changes both, what the player does shows in all three and lasts.
- The panel is a machine's own instrument board, vast and usable: every reading true, every control with an effect one can see, hear or read about later; care,
  sabotage, release, loot and looks all reachable; clues to be found by watching the machine.
- Her mind: a named adult with a life, in every mode a different person: afraid, stubborn, joking, bargaining, numb, kind to her neighbour, planning. Lines worth
  reading twice. Never a rating, never a caricature.

## Routed to every device package
- Decisions of Dec 19 (decisions.md, last entries): a unit's hand works only at the named service points of the machine, never on her; nobody pregnant is ever taken;
  buds and growths are ridged chitin knots, never eggs; the Throatway car.
- `med.draw_t` is stamped by every draw (blood, plasma, platelets, marrow) and the daily draw budget (WP-28) gates it; `cantor.note(...)` keys for a noted stop,
  a refusal, an ache (03_economy.md); an eased or paused session never lengthens her stay.
- Hoard things with an identity leave only through `logistics.take` (economy.take_loot `take:hoard`); tray keys other packages read: reeds `voices`, splints `medicine`.
- `panel_math`: pass `held_for` (not `held_s`) and exactly the flags the formula names (care verbs and stops; eased); a wrong formula is a needs.md line, never a local copy.
- Pose helpers called from rarely taken pose cases box their numbers in V8 (the heap bound of test_hollow_standins shows it): pass constants or write the arithmetic out.
- The light rule holds for looks too: `uSheen` / `uTone` only through `bmat.stepSheen` / `stepTone`; no glow steps over the bound, ever, also in fx.
"""

DEV = {
 'inmost': """- The Cantor's side of the heart exists (WP-22): `cantor.heart_flow`, `heart_released`, `heart_stop` (read their docstrings in cantor.py and its tests): call them from the
  procedure and from `on_free`; the replacement always passes the full gate; the comfort lamps are the economy's fallback while nobody qualifies.
- The columns' landmark sound (WP-26) and the living hall's beat (WP-25: `devices.sig` feeds the conduits' and the walls' pulse) come from this device: without a Heart the
  halls stay still on purpose; with yours they must beat with HER heart rate. Check it end to end.
- No mesh, comment or word `sac` / `hammock` / womb image: a chamber of trabecular ribs, valves and chordae drawn as cables, a rigid ribbed bone couch.""",
 'lung': """- F5 is absolute: nothing you write sets, slows or paces HER breath; the mask follows it. The six pacers' synchrony is the hive's rhythm: when they breathe together the
  whole factory breathes (WP-25's halls and conduits read `devices.sig`; WP-26's landmark graph): make that visible and audible.
- Two strikers within 30 s make one stutter (`hollow_strike`): solidarity is the captives' real power here; the social layer (WP-24) spreads it.""",
 'galvanic': """- Electricity you can see without ever showing it pass through her: plates, the pile, membranes arcing between electrocyte columns; no fasciculation, no kick, no wet
  sleeve (sealed brine cushion).
- The black start and the deck's bands are the economy's (WP-05/econz): your cells only close, open, shunt and tire.""",
 'stepmill': """- `crowned=True`: `KIND.crown` gives tether.js its sockets; the crown comes off on every way out (with WP-23's `alarm.raise_alarm` route, not a raw +0.35).
- Torque feeds the whole factory (belts, the Carousel, the Ring, the Lavage floor, the Spark belt): the line shafts of WP-25 turn at your speed.""",
 'galley': """- `crowned=True` as the Stair. The rowing stroke is one shared rhythm: eight women, one stroke, each a little early or late by her tone and will.
- sap feeds doors, grilles and irises; the relief valve makes every seal-door forcible: the player's best friend. Say it in the clue lines.""",
 'throatway': """- The binding ruling on the car (decisions.md, Dec 19): one fixed full size, opaque, ribbed, a side hatch that slides open, an upright seated adult with her knees up;
  the trachea r 1.0 where clear, never < 0.7, swelling round the passing car. `biomech.capsule()` is the car (cabin R 0.85, passing radius 0.925: the iris opens to at
  least passR + 0.03; her seat's origin 0.11 m above the floor; runs/wp10/doc_delta.md 4); a long skirt's hem must not come through the floor.
- WP-25's hooks for a rider: `_capsule`, `tripPath`, `riding(nid)` (hides her own model), `capPos` (runs/wp25/report.md 148 and 330; the bug it names in `_capsule` for a rider
  without a path); the empty moves list ends a walk (WP-30).
- Goods capsules ride `eco["logi"]["fly"]` (up to 4 crates, `fly[i]["crates"]`, WP-15) through the same stations; a station can lose or lend its goods.
- WP-23 gives `HollowHandoff` and the Keeper's reservation (`runs/wp23/interface.md`): F3 needs it; until it lands, code against the interface and prove it on a stand-in.
- A walker under 18 is never routed (route guard). Nobody rides but the hive's captives; the player looks, helps, reroutes, opens.""",
 'yoke': """- Pairs come from the Cantor (WP-22: `alloc` special allocation from ties; `proc.defy` or `cantor.parted` when a pair is parted): never re-paired harsher.
- Two women, one beam: what one does the other feels at once. The best emergent scene of the wave: `carry`, matching steps, talking over the water.""",
 'somnarium': """- The first Somnarium keeps the shift clock (alloc/cantor rosters, WP-22): the shift change A/B/C is the whole factory's tide. Sleepers are not sedated; they dream (the mind's
  memories and hopes), wake one another, whisper.
- WP-28 owns the recovery rates out of and in devices: declare yours in the row, let its ladder read them.""",
 'palate': """- `home_gel` is one item key whose instance carries `name` ("Gel of <town>") and `town`; the taste of home is the strongest thing in this kind: a taster from that town
  recognises it. The cup never nearer than 0.04 m to her lips, withdrawn when she refuses.
- Food reaches you through `logistics.hoard_route` (WP-15); base refill without you is the vines (F-12).""",
 'orchard': """- Recovery: never eased or let out by the floor; the drip seals when she refuses and the fed clamp still holds; `recovery_for` lists it (WP-28, `runs/wp28/interface.md`).
- The gentlest-looking place in the factory, and the most honest about why: the hive repairs what it will use again. Let that show.""",
 'arbour': """- Patient and healer are two slots with two minds: a captive healer who may help, delay, or hide medicine for an escape (`hide`).
- Tray key `medicine` for splints; `resin` in its chores; limbs only through `devices.body_parts`.""",
 'vigil': """- The lantern's timing ring uses the dial profile rule of runs/wp04/doc_delta.md (the timing clue draws with it); `uLamps` has a cap a frame (WP-25); her light `st.lt` moves
  under the light rule; a sighting of the creative player is never relayed (F-6).
- A person as a lamp: what she sees from the gate, whom she lets pass (`avert`, `guide`), is the emergent heart of this kind.""",
 'carousel': """- `cantor`/`alloc.fit` read the ledger's confidence `c` (F-10). Moving hold: `slotFrame` from `tile.g.sc` and the wheel's phase; WP-19 places the crowd's figure by it.
- The hive grading people like stock is the horror; the women hold hands across the rails, answer wrong on purpose, warn the next one.""",
 'tally': """- A fixture (no slot): its `mind` is none, its social effect is every woman it counts. WP-21a's find engine and WP-25's deck-aware markers serve `find` / 'Mark on the map'.
- The census is a stock others read (Keeper rounds, WP-23): a dropped band, a tangle, a woman who hides is a real hole in the hive's knowledge.""",
 'shelfward': """- Ten niches, one batch (WP-18's batches and the crowd's LOD); each niche a person: whispers, hand signs, a lost shoe passed along. WP-24's social layer does the rest.
- `fn:whispers` reads `Devices.say`. Grilles are held by sap and the mainspring: both can fail, and then a tier is simply open.""",
 'carillon': """- WP-23 gives `HollowCall` / `HollowCalled`; WP-26 the peal; `called: 1` and the dazed gait must show (audit 2 #5). Only hush >= 0.35 plus a learned call pulls anybody.
- A fixture: no slot. The Bell-Well is a `wells` entry: seen and heard from every deck below.""",
 'lavage': """- Entirely dry (warm vapour and warm air): the wetness word list is clean over every string of yours, no `fluid` material, haze `uI` <= 0.12. Nobody undresses, nothing clings.
- `session_s` from the path length `tile.g.len` and the floor's speed; moving hold along the lane.""",
 'drover': """- The light shaft is the only daylight below ground (WP-25's `wells`): hope comes from it. Moving holds via `slotFrame` (`a`, `w`); the clutch slips over 15 kg.""",
 'orrery': """- `orrery_proj` takes four arguments (`p.gov, med.hb, s.ml, s.end_t`: runs/wp04/report.md 124). `med.draw_t` stamped. The bowl's blood returns to her on every way out but death.
- Glass, bone and slowly turning rings: the most beautiful and the coldest machine of the blood line. No gore: haem only ever inside closed vessels.""",
 'spinneret': """- `med.draw_t`; the circuit returned on every way out; `unjam` of a sealed gland costs bloom 1. Clot-silk is what repairs the factory: a strike here is felt everywhere.""",
 'thorn': """- `med.dose.peak` is written by you and read by the Cantor's press at peak (WP-22). `give_back` ends the fever on every way out (D2). Fanned dry air only, no sweat, no mist.
- A fever dream is a mind's landscape: use it in the lines and in the fever modes.""",
 'bellows': """- `med.draw_t`; the bladder returned; ichor mends the aliens but wounds never raise the target (F1(6)). Four to eight of them in a row: batch it.""",
 'bloom': """- `med.mob`, `med.draw_t`. Growth costs 3 bloom and the hive's cap today is 2: your row's `stores` raises the cap to 3 or more, which is what lets the factory grow at all
  (runs/wp16/report.md): prove a growth starts because a Bloom is live.
- The ache event stops and bars her and ends at release (D9).""",
 'censer': """- A hanging fixture: the console at the anchor, the body at `tile.g.h`. `breathe` is a Keeper's chore (WP-23); the ambient word `haze` (WP-24). At most 6 breaths a game day.""",
 'consoler': """- `captive_mind.PHRASE_FX` (WP-24) holds the phrases' effects; kept voices come from the Echo Cistern; tray key `voices` for the reeds. The most disturbing kind there is: comfort,
  sincerely meant by a thing that does not understand it. Never touching her.""",
 'murmur': """- Veins to each deck; `calm[d]`; the player can never speak through it; a cut vein stays silent until a Wright mends it.""",
 'ganglion': """- `tap` (a captive passing a rumour down the trunk) and the scream that makes a deck's crowns slack for 60 s are the resistance's tools (WP-24 tap event; cm['scream_heard'] is read by
  holds.py, WP-23). Filaments rest on the scalp; no needles.""",
 'ignition': """- The arc is slow light under the light rule (6 frames up, 1 s down), a crack of sound and a flinch; never through or near a person. A launch spends 0.6 charge, a black start 1.0
  (economy). The spire is a `wells` entry.""",
 'lattice': """- `cantor.cross_check` (WP-22) is what your false sum meets. Six minds in a ring: consensus, collusion, one stubborn dissenter; the false sum makes the next mission fail.""",
 'mimic': """- The Mask in its seat is a Mask of the hive (WP-23's candidate `seat`), drawn as its own `sit`; the timing lock draws the dial profile of runs/wp04/doc_delta.md. The veil never nearer
  than 0.08 m to her face. A town meeting a Mask with your captive's manner is the pay-off: check it reaches the lure code (`mimic` stock -> the tell).""",
 'lexicon': """- `logistics.hoard_route(hive, ROUTE_LEXICON * h, by="lexicon")` (WP-15); `lexicon[town]`; items in hand taken by identity.""",
 'mindseye': """- A flaw she draws on purpose: append `{by, t}` to `eco['growth']['flaws']` (WP-16 reads it: the next design's device faults days later). Tools reach you through the hoard's router.""",
 'mirrorhands': """- `hands[skill]` is read by `economy.mult` for the looms. Only her hands and forearms, over the sleeve. The machine learns her craft while she watches her own hands be copied.""",
}

def write(i, title, body, stubs):
    d = F + '/runs/' + i
    os.makedirs(d, exist_ok=True)
    txt = '# Coordinator notes: %s\n' % title + PREVIEW.replace('{F}', F).replace('{stubs}', stubs)
    txt += body.replace('{F}', F)
    txt += '\n## Common\n' + (COMMON.replace('runs/<id>', 'runs/' + i) if isinstance(COMMON, str) else '') + '\n'
    open(d + '/coordinator_notes.md', 'w').write(txt)
    return d

plan = open(F + '/design/plan.md').read()
KINDS = [(int(m.group(1)), int(m.group(2)), m.group(3), m.group(4).split(' (block')[0].strip()) for m in re.finditer(r'^#### WP-D(\d)\.(\d) `(\w+)` - (.*)$', plan, re.M)]
if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'devices'
    if what == 'wp30':
        write('wp30', 'WP-30 Wiring and world tests (FRAME, I-E), part one', '\n## Your brief\n' + WP30.strip() + '\n', '')
        json.dump({'base': 'factory-next', 'packages': [{'id': 'wp30', 'title': 'WP-30 Wiring and world tests (FRAME, I-E)', 'notes': True}]}, open(F + '/runs/launch/wp30.json', 'w'))
        print('wp30 written')
    else:
        assert len(KINDS) == 33 and set(k for _, _, k, _ in KINDS) == set(DEV), (len(KINDS), set(DEV) ^ set(k for _, _, k, _ in KINDS))
        for w, m, key, name in KINDS:
            i = 'd%d-%s' % (w, key)
            files = ['sentient/hollow/kspec/%s.py', 'sentient/hollow/dev_%s.py', 'sentient/hollow/klines/%s.py', 'tests/kinds/%s.py', 'web/js/hollow/kind_%s.js', 'web/js/hollow/pose_%s.js', 'docs/hollow-kinds/%s.md']
            body = '\n## Your brief: `%s` - %s (plan heading "#### WP-D%d.%d `%s`")\n' % (key, name, w, m, key)
            body += 'Files, exactly these: ' + ', '.join('`' + f % key + '`' for f in files) + '.\n' + DEV[key].strip() + '\n' + DEV_COMMON
            d = write(i, 'WP-D%d.%d `%s` - %s' % (w, m, key, name), body, ' + the 33 kinds\' registry stubs (WP-31)')
            open(d + '/allow.txt', 'w').write('\n'.join(f % key for f in files) + '\n')
            json.dump({'base': 'factory-next', 'packages': [{'id': i, 'title': 'WP-D%d.%d `%s` - %s' % (w, m, key, name), 'device': key, 'notes': True}]}, open(F + '/runs/launch/dev_%s.json' % key, 'w'))
        print(len(KINDS), 'device briefs written')
