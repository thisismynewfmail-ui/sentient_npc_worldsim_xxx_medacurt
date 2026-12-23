# d2-arbour: working notes and checklist

## State
- [ ] stubs landed in factory-next (background wait running); then `git merge --ff-only factory-next`
- [ ] design.md
- [ ] drafts in runs/d2-arbour/draft/
- [ ] kspec row
- [ ] procedure + bg
- [ ] panel (Controls)
- [ ] mind + klines
- [ ] tests/kinds/arbour.py
- [ ] model (kind_arbour.js)
- [ ] poses (pose_arbour.js)
- [ ] pictures read
- [ ] docs page
- [ ] gates; live=True; owncheck; report.md; doc_delta.md; builder_report.json

## Findings while reading (exact facts, file:line)

### Body model (sentient/life/body.py)
- `p["frac"]` is a BOOL: +0.15 raw pain a fracture, part pain does not decay while frac, hp heals x0.3 while frac. No natural healing of a
  fracture except potions `set_fracture` (life/body.py:337) and immortals. `bleed` clots alone (0.012/s, 0.06/s dressed); infect +0.00002/s undressed.
- body.effects entries [name, mag, secs]; sedation = max of the "sedation" effects.

### devices.py (1700-3430)
- place flow: put -> _put -> run_hook on_enter -> CM.on_enter -> Held; release -> _let_go -> _leftovers (look, give_back, on_free) ->
  hold_marks(hard=False) round the whole release; release_record for out of the world (n None).
- update_held at 10 Hz; k.tick once a clock second; `rt["ev"]` faint; catch_up after > 0.5 gh away (recovery kinds: whole time away).
- recovery kinds: never eased by the floor, never let out, never session-clocked (_session_over returns None,None).
- `_mend_record`: a failing woman out of the world in a recovery kind: her saved body mended once a gh (mend_saved_body).
- `touches` drawn at random from k.touches (row's) -> give the limb's touch from tick with devices.sense.
- work(): k.work each device, then k.bg for each occupant not in the world.
- new_session(hive, dev, slot, med): restart the clock.

### panel.py API
- Controls(head, tabs{held,machine,hive,tamper,find}, dials, verbs, seqs, locks, cos, presets, logs, exposure, procedure, override, overload,
  find, toll{input: src}, vit, looks, state, slotmap{layout, fields[(k,label,fmt,src)], names}, states).
- sources: st. pr. s.(proc["s"][slot]) tray. ah. med. vit. p.<dial> stock. study. ledger. hive.(alarm power band shift) dev. line.<k>[@deck] fn:<name> pm:f(..) now rt x census 'lit' number callable(c).
- a gauge/meter/etc. scope auto: s./med./vit./ah./ledger. = slot; fn: and callables = DEVICE unless scope="slot" given.
- lock_try for `align` returns PM.align_quality(pat, arg) as the arg do_<verb> gets. Pattern = PM.lock_pattern(seed, dev id, lock id, epoch):
  a new break -> panel.rekey(H, hive, dev, "set") (epoch + 1, st.clue rewritten).
- do_<verb>(H, hive, dev, slot, arg, by, conn) -> None/True/Done(text, items) done; False nothing; str = precondition why.
- when(c): None/True offered, else a why (str). c.n, c.sm, c.ah, c.med, c.nid, c.slot, c.v[key] (vals, s., pr., st, dials, dev), c.at(slot).
- monitor: exposure comps must not rise; held_s; flags in `procedure` must not go false->true; body marks not worse.
- free needs a release seq ending in `free` on slot if it has a `when`.
- labels <= 40, tips <= 140, ids <= 24; no info/cosmetic verbs; `gives` sets effect take:<item>:<n>.

### Kit now there (09:26 UTC): LESSONS.md, demo/economy/demo_kind.py (row+class), demo/client/{run.py,check.mjs} (`run.py --kind arbour --tree <W>`: one kind's
client gate in seconds, Node only), demo/look/{check_pose.py --name healer, check_pose.mjs, pose_demo.js (reach() IK for a hand on a point)};
runs/wp31r/interface.md (ctx/bed API for tests/kinds/arbour.py; checks U1-U9,U-E,U-W,U-C,U-M,G1,G4,G5; REACH). halls package draws rooms: no walls/lamps from me.

### Routing (alloc/cantor/background)
- alloc: recovery kinds are never `wantable`; women come only by exits' `to`, asks "failing:<vital>" (NEEDS has "injury"), place_one("failing..."). Nobody
  in the code asks "failing:injury"; the floor's vitals are blood/water/food/air/cold/heat -> the arbour must call for the hurt itself.
- BG.move(H,hive,nid,to_dev_id,why,prio,fb,now): in the world an order for a Keeper, out of it a pending move with a reserved slot; returns dict or a refusal str
  ("a move stands" only for a HIGHER prio: check orders/moves first). free_slot = first slot free and not reserved for another.
- CANTOR.ask(H,hive,dev,nid,"done") -> remembered, next decision sends her to rest (rest_for kind). `H.devices._ask_done(hive,dev,nid,now,rec)` spaces it.
- reservations (BG.reserve(dev,slot,nid)) are swept each beat unless a move/order for (nid, dev) stands -> no standing marker for "healer's place only".
- session_s(H,hive,dev,slot,med) is per slot: 4 gh for slot 1 -> ah.end_t / taken.end_t; alloc reads end_t<=now as "done". recovery kinds are never eased/bounded
  by the framework: the healer's end is mine (stop work, ask done, bound 0.5 gh -> release "bound").
- the Cantor's snapshot counts slot 1 as a free arbour place: a second hurt woman can be sent to the healer's stand -> handle in the kind (she waits, seated,
  dressed; goes to the board when it is free by D.transfer(n, dev_id, 0)); needs.md: a per-slot gate.
- put_record has no kind hook and gives no record: wounds of a woman brought in out of the world are unknown unless the arbour charted her before.
- tick may release/transfer her itself (`if n.d.get("ahold") is not ah: return`).
- body: `splint` item = potion set_fracture (frac False, pain x0.5). _immortal rule: frac cleared at hp >= 0.8 max -> same rule for the knit.

## Economy, mind, chores (read 09:40 UTC)
- numeric `eats` rates are drawn by the settle PER HEAD-HOUR x occupancy (care kind: `n = n_end`, all occupants) and make a DEBT when short (care). So the arbour's per-event eats must be `0.0` / "_how" strings, or dev["pend"]={res: per gh} (q = pend*h, care -> debt). Per-event draws: chore `needs` (resin: geodes 1 + ichor 10 paid by chores._pay after the effect said True) and `ECO.draw(hive,res,n,care,now)` in the kind (care=True books a debt and returns the full amount; care=False only above reserve and with no debt).
- `sat` for a care kind is always 1.0; `ECO.rate(hive,dev)` = 1 x care_f x mx (mx = clamp(prod(mult),0.6,1.4); hands: x(1+0.3 hands.medicine), heat: 0.6+0.4 heat). So knit rate = 0.133 x (1+0.5 study.medicine) x ECO.rate(...).
- nothing decays study.medicine anywhere (only alloc.py:517 reads arbour_mends) -> arbour's own work() decays it 0.02 a game day (idempotent if several arbours: stamp hive["eco"]["study_t"]? better a per-hive stamp in dev proc of the FIRST arbour) - check with WP-29.
- service chore (chores._service): k.retune (dials back to hive), ALARM.found (rekey of forced locks), ECO.mend; svc every 48 gh. resume(dev, by, hive) = restart mark clearing.
- take_loot("take:splint:1") takes dev["tray"]["medicine"] >= 1 only (src "tray": no stock). "take:clot_silk:1": tray clotsilk, else stock above reserve.
- MIND: Kind.scores hook (row mind.scores name) (c, d, cm, now) -> {mode: score}; `feel(H,n,ah,rt,cm,c,now,dt)`; c has F Ag X S Cu pain energy sed con loss plasma strain cold courage will selfc kind shy anxious calm curious... stub held_d held_a days new quell tired night st al hu fel al_d for_me hope amb ties know kin_here nres door help. No `ah` in c! -> her slot must be known by scores(): cm is n's captive memory; feel() gets ah and can write cm["arb_slot"] (feel runs before _pick_mode). Mode "talk" is every kind's player talk (engaged) - a kind mode named talk exists too.
- will: ah[flag] = clamp(0.25+will*0.4+courage*.15+stub*.2-quell*.4-tired*.3-ex*.2) while the mode is on, x0.6 a tick after. For a non-resisting flag (`hide`) same formula.
- mode spec row (sg, sa, ey, (gap lo, hi)|None, gaze|None, shout|None); gaze words: alien dart human down up fellow player None (+ others? see _gaze).
- event words: forced mode, secs, line key, feels, memory(text with %(noun)s %(town)s %(kin)s, valence, importance) once a hold (flag ev:<ev>).
- klines keys must start with "arbour." or be "sight.arbour"; LONGEST chars; WORDS <= 80; PAINS <= 110; PERSONA <= 1200 one paragraph.
- CHORES (fp/wp23 chores.py): rule compiled from `when`; `_true` for rules on her (`med.`..) any occupant; effect `fn(H,hive,dev,by=None,now=..,out=..)` = method on the kind; must return True; needs paid after. unseen: `unseen_h` after opened, out of sight (80 m/deck), by chores.beat ITSELF -> my work() must not do it a second time (guard: if hive has the chores index, leave it? the rule is closed after either, so harmless).
- test_hollow_castes2 --kind: a NEW device must have no chore open at birth; the rule's clauses alone (make_true sets dev.st/dev.proc/dev.tray/dev.p keys; dev.occ puts a rested woman w1 in slot 0 with hold_in) must be enough for the effect to say True and close the rule; needs exactly spent; `do` refused to p/None/captive/stranger.
