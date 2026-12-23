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

## Closed
- [x] seven files committed, signed; merged factory-next d6a9bea
- [ ] live=True: waits for needs.md items 1-3
