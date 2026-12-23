# WAYS2: the living server of the ways

## Read first
1. `F/design/transport.md` (F = /tmp/claude-0/s/700943689241/scratchpad/factory): the binding design of the whole transport system ("the Ways"). There is no section in plan.md for it: that file is your plan section. The
   owner asked for it in capitals on Dec 23; read the quotation at its head and measure your work by it.
2. `F/design/decisions.md` (content boundaries: they override everything), `F/runs/devkit/LESSONS.md` (what sixty builders found out; the numbers after 128 say what is new in factory-next).
3. The parts of `F/design/layout.md`, `economy_minds.md` 2.8, `client_arch.md` 3 and 8 that your part touches.
Where the design and the code disagree on a detail, find the best solution yourself, say so in your report and in `F/runs/<your id>/interface.md`; do not stop to ask. The exact field and function names of design section 3 and
10 are a contract between five packages that are built at the same time: keep them; when you must change one, write it at the TOP of your `interface.md` the same minute (the others read it).
Base: `factory-next` (edca05b or newer; NOT 4d83f02, b7de72e, f8acb99). Run owncheck with --base factory-next. Commit early, signed. `F/runs/<your id>/READY.md`: one line per finished, green, signed commit that may be merged.

## Your job: design sections 3.2-3.7 and the doors of section 10
Files yours: `sentient/hollow/ways.py` (new), `sentient/hollow/klines/ways.py` (new: what the women notice), `tests/test_hollow_transit.py` (new), hunks in `logistics.py` (trays -> rides, `serves` instead of torque alone, two ways up, pipeline), `manager.py` (the message, its tick, save), `chores.py` (rack, grease, unjam at a way),
`cantor.py` (the need `ways`), `ambient.py` or `captive_mind.py` (one small hook), `economy.py` only if a cap factor needs a door (`ways.mult`), `docs/hollow.md` section "The ways", `docs/hollow-kinds/ways.md` (server half).
Other teams are changing the same shared files right now: kits (logistics, economy, cantor, chores), kitd, kitw, wp23 (castes, chores), wp30 (manager). Read their F/runs/<id>/READY.md, interface.md; keep your hunks small, at the seams, and let ways.py hold the logic. Merge factory-next often.
- The plan's shape comes from ways1 (branch fp/ways1, `F/runs/ways1/fixture_*.json`, `interface.md`, `ways_path.py`). Until it is there, work on a small synthetic plan of your own (one ring, one hall loop with two stations, one hoist).
- Everything closed form over long steps; every function survives junk saves, a hive without a plan, a v1 hive (never touched), a plan that changed (a grown device, a removed way).
- Prove with numbers: conservation (what leaves a tray arrives or is looted or stands on a rack: nothing made, nothing lost) over a random year of halts, jams, saves, loots, power failures; the near and the far course agree within 5 %; a jam is felt (trays fill, the Cantor's need rises, a Wright goes) and mended; creative mode: no alarm, no count.
- `tests/test_hollow_logistics.py`, _economy, _chores, _cantor2, test_hollow.py stay green; a v1 hive byte for byte as before.
- The mind: at least 60 lines of klines/ways.py worth reading (counting racks, naming them, betting on them, the silence when it stands, what hangs there: "That is my mother's coat."), by mode and temper, true to the way's real state; never a line that sounds like a system message.

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways2/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).
