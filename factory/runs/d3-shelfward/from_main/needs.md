# needs.md - WP-D3.3 shelfward (first builder, main machine; read in the code at f43b66c, none of it reproduced by a run yet)

## For everyone
1. The generator's places win over CLIENT section 6's numbers: check your kind's real pitch and cells in `sentient/hollow/hive2/deck*.py` and `fp/wp31r:tests/kinds/specs.json` before you draw (the Shelf Ward's niches stand 2 m apart, not 1).
2. Kinds with many places on two facing walls: put `origin` at the seats' centroid and read a slot's local x from `dev.g.sc` (the east wall numbers its places the other way round); then one model fits both walls without a variant.
3. `onFx(D,dev,v,m)` is called only for an fx within 4 m of `dev.mid` or the anchor: a long device sends its fx at the anchor and puts the place into the message.

## Shared code
1. **panel.py: a `Lock(on="slot")` is one lock for the whole device.** `lock_epoch(dev,lid)`, `lock_answer(hive,dev,lock,epoch)`, `_lockrt(D,dev,lid,epoch)` and `clue_st` are keyed by the lock id only: all ten niches share one pattern, one
   count of tries and one open state (CONTROLS 4.1.3 and integration 2.2 want "ten niche locks (`clue`)"). Proposed: for a slot lock key the epoch, the runtime and the answer by `lid + ":" + slot`, and give the client a clue per place
   (`st.clue[lid] = [per slot]`). Work-round inside the kind's own files: the lock's `verb` (`tumble`) records the open niche in `dev["proc"]["tum"]` with the clock, `free.when` reads that niche only, and the pattern of a niche is the
   tier's pattern rotated by the niche's number (so each lintel shows its own three glyphs).
2. **economy.py `running(dev)`: any truthy `st["jam"]` means "not running"**; the Shelf Ward's `jam` is a mask of ten niches (integration 2.2). Proposed: `jam` counts only where the row's `st` default is a plain 0/1 flag, or let the kind's
   `eco_units` decide. Work-round: the kind never asks `running`, and gives `eco_units`.
3. **fp/wp31r tests/kinds/__init__.py: `Bed.release`/`Bed.act` answer a glyph argument with `[0]*n`** (`an_arg`): a pattern lock is never solved by the generic "panel" way out (this kind, and every kind with `ArgSpec.glyphs`).
   Proposed: for a verb that is a `Lock.verb`, use `panel.lock_answer(hive, dev, lock, epoch)`.
