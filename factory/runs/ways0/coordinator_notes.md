# WAYS0: the eight works kinds and the litter as stubs (small, urgent: nine builders wait for it)

## Read first
1. `F/design/transport.md` (F = /tmp/claude-0/s/700943689241/scratchpad/factory): the binding design of the whole transport system ("the Ways"). There is no section in plan.md for it: that file is your plan section. The
   owner asked for it in capitals on Dec 23; read the quotation at its head and measure your work by it.
2. `F/design/decisions.md` (content boundaries: they override everything), `F/runs/devkit/LESSONS.md` (what sixty builders found out; the numbers after 128 say what is new in factory-next).
3. The parts of `F/design/layout.md`, `economy_minds.md` 2.8, `client_arch.md` 3 and 8 that your part touches.
Where the design and the code disagree on a detail, find the best solution yourself, say so in your report and in `F/runs/<your id>/interface.md`; do not stop to ask. The exact field and function names of design section 3 and
10 are a contract between five packages that are built at the same time: keep them; when you must change one, write it at the TOP of your `interface.md` the same minute (the others read it).
Base: `factory-next` (edca05b or newer; NOT 4d83f02, b7de72e, f8acb99). Run owncheck with --base factory-next. Commit early, signed. `F/runs/<your id>/READY.md`: one line per finished, green, signed commit that may be merged.

## Your job (about an hour; quality, but no more than a stub needs)
Nine new device kinds exist in the registry as stubs, exactly in the way WP-31 made the 33 (read its commits: git log --oneline --all -- sentient/hollow/kspec/ganglion.py; the stub rows' form: kspec/ganglion.py as it was before its builder, web/js/hollow/kind_ganglion.js,
docs/hollow-kinds/, tests/kinds/, textures' sigils of fp/wp31s): `shunt`, `hoist`, `reacher`, `stacks`, `decanter`, `sorter`, `packer`, `press` (slots 0, tier "B", nobody in them) and `litter` (slots 1, session kind `transit`).
Names, halls, jobs: design section 6 and 7. Labels: The Shunt, Marrow Hoist, Reacher, Ossuary Stacks, Decanter, Sorting Crown, Packer, Husk Press, Litter.
- Blocks 519-527 in this order (518 is hollow_socket and stays): append only. The registry's rule "FIRST_ID + index" holds for the first 47 kinds; let the rest be found by name (B.bid("hdev_" + key)) - say how in the docstring, keep every pin of the old ids.
- A tuple of their own (`WORKS_KEYS`) beside FACTORY_KEYS (which stays the 33: counts and texts that say 33 stay true); every aggregator knows them: kspec/__init__, klines/__init__ (litter only), panel_math.py/js names and sigil tables, kinds registry on the client
  (new group file web/js/hollow/kinds_yard.js, imported where kinds_every.js is), poses_all.js (litter), textures.js (hdev_top/side of each: a sigil of its own in the line of the others), alloc.py / growth.py lists (stacks, decanter, shunt may grow), tools (gallery, dump_kindspec, hollow_docs).
- `live=False` rows, lenient check; `makes`/`eats` as the design's section 6 says (small numbers), `needs_power`, `shed`, chores left to the builders.
- NOT yours: hive2/table.py, spots.py, any placement (ways1 does that); nothing may change in a built hive: the v2 plan pins stay green untouched.
- Tests that count kinds or walk the registry (test_hollow_registry, _factory_client, _decks, _panel_math, _economy, _cantor2 ...): make them true for 47 + 9 without weakening anything. The devkit runner and gallery accept `--kind shunt`.
Files yours: the nine kinds' stub files (seven each less the pose and the klines for the eight), web/js/hollow/kinds_yard.js, and the hunks named above (allow.txt lists them all).
Deliver: READY.md the moment it is green (registry, factory_client, panel_math, decks, hollow_kind --live, dump_kindspec --check if there is one); I merge it within minutes.

**Dec 23, 15:35 (coordinator): the block numbers in this paper are old. The preview contains main now; the nine stubs get 597-605, appended after the socket (596). See runs/RESUME_NOW.md, section 0.**
