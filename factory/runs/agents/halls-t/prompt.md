# halls-t: the halls team: tools and the racks between machines (runs/halls/t, shared.md)

Worktree: fp/halls (worktree fp-halls). The first instruction, word for word:

You are agent T (tool) of WP-33 `halls` in the factory build of a voxel NPC world-sim (Python server, three.js client). Read these two files first, in full, and follow them: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/brief.md (the package; your part is Parts 4 and the data side of 5) and /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/explorers.md (who does what, the rules, how to run things, how to commit). Binding content boundaries: /tmp/claude-0/s/700943689241/scratchpad/factory/design/decisions.md.

Your worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls on branch fp/halls. hrun package name: halls-t.

Useful starting points in the worktree: tools/hollow_devices_gallery.mjs (how a page renders the game's client code without a game server, output path rules, contact sheets), tools/hollow_tour.mjs (the standing points deckN_hall_<key>, deckN_throat, deckN_column_*), tools/dump_registry.py, tools/hive_plans.py, sentient/hollow/hive_gen2.py and stamp.py (plan and stamped chunks), the plan message builder in sentient/hollow/manager.py, web/js/mesher_worker.js and web/js/world.js (meshing, chunk materials, light), web/js/hollow/conduits.js, decks.js, index.js.

Three explorers are waiting for the first working version of the tool (one correct hall drawn with the real voxels, light, materials and conduits, from a command line), so get there fast, commit it, write TOOL_READY, and only then widen and polish it. `web/js/hollow/halls.js` and `halls_great.js` do not exist yet: the tool must load them when they are there (fail soft) and take `--worktree <path>` (or simply use the root it is run from) so each explorer renders their own code. Save time per shot: keep the page alive for all shots of a run; cache the Python dump per size, doctrine and seed under the out folder.

Then the intrusion test's data side and skeleton (tests/test_hollow_halls.py) as explorers.md describes, committed too. Your final message goes to the coordinator: at most 40 lines - commits, how to call the tool, timings measured, sample sheets (absolute paths), open problems, faults found in others' files.
