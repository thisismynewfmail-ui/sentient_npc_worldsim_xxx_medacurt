# d2-palate notes (WP-D2.3 `palate`)

## Checklist
- [x] coordinator notes, EARLY_START, LESSONS (2), plan section + 2.0 + 0-0.4 + 4 + 5 + 9 + App B/C, decisions
- [x] selection palate, CONTROLS 4.3.5 (+ json), CLIENT 6.27/5.3/6.0/6.0b/7/8, integration row 27, ECONOMY 2.2/2.8/R/6/7.2, LAYOUT 3.1/6.1
- [x] code: kindspec, devices, panel, panel_text, panel_math, economy (settle, water, rate), logistics, captive_mind, captive_lines, dev_basic/cradle/echo, runner interface, kinds_common, biomech
- [ ] code: bmat, devices.js KIND contract, poses, standins, chores.js, fx, audio, galleries, client tests
- [ ] design.md
- [ ] drafts of the seven files (draft/)
- [ ] stubs landed -> ff, lay drafts over (`git cat-file -e factory-next:sentient/hollow/dev_palate.py`)

## Facts I rely on (with where)
- Clock: game hour 50 clock s, game day 1200 clock s. Kind frame: origin = anchor cell's floor centre, -z the way it faces, +x its right.
- Folds stand on the ring at the Vital Column's foot (deck 3, feet y -36), backs to the core: right behind her chair is the column's core well (R 4.75 / 3.1) behind BARS 2 high. **The gut hall is the core's floor: nobody
  else draws the coiled gut, my kind must** (`g.ax` = the gut's centre [30,-36,30]; `g.seg` 0/1/2 = var; `g.chute` 1 on the fold nearest the gut annex's door, SE). `devices.TILE_V2` is False until the chunk hand-off:
  the pushed tile carries no `g`/`lk` in this base, the client must cope without.
- Settle rations a row's `eats` itself each beat: q = rate x workers x h, or `dev["pend"][res]` x h; `dev["sat"][res]` = share got. `workers()` counts occupied places of a slotted kind unless the kind defines
  `eco_units(self, hive, dev, res, occ_list) -> number|None` -> that is how "the gut runs without a taster". My `work()` must never take food again; it `put`s what it makes (`economy.put/learn/study`, `logistics.put` for salt in the tray).
- `body.nausea` decays by itself 0.2 a game hour (0.004 a clock s), retching only above 0.85: a sip must be an event that adds nausea, clamped at 0.4.
- Captive mind's context `c` has no hunger or disgust: write them in `feel()` (same dict reaches `scores` that tick).
- `logistics.hoard_route` banks food as a count and remembers each item by identity: `eco["stats"]["routed"]` = last records `{k,n,to,t,by,owner?,from?}` -> whose bread, which town (the home flavour's true source).
- Loot: `economy.take_loot(... "take:home_gel:1")` is called by the panel only when the verb's `do_` returns no items: `do_homegel` must take it itself and return `Done(items=[{"k":"home_gel","n":1,"name":"Gel of <town>","town":tid}])`.
- Guard order: empty place, broken, the care reserve (`ITEM_RES`) come before the kind's `when` ("The hive keeps that for its captives' care." precedes "No spare gel.").
- `st.clue` = `PANEL.ensure_clues(H, hive, dev)`; `panel_math IN["palate"]` = nausea, hush (missing hush reads 1.0: always give both in `vals()`).
- Wrong lock answers have no noise hook in the framework -> needs.md.
- U8 (runner): `bg` + `work` in one 1200 s step equal 1200 one-second steps within 0.01 -> closed form / event loop over batch boundaries. U-E: makes/eats at the row's rates within 2 %.
- G9 envelope for the pose; the cup never nearer than 0.04 m to her lips, stops at 0.25 m when her mode refuses.
- biomech signatures in short: `F/runs/devkit/scratch/look/biomech_sigs.txt`.

## Traps
- Large command outputs are cut: read files in parts of <= 350 lines.
- TaskCreate/TaskUpdate are the coordinator's: never use them.
- Another machine may be given this package (resume_note.md): before the first commit check that fp/d2-palate has not moved.
