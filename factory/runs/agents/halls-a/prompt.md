# halls-a: the halls team: light, signs and materials (runs/halls/a)

Worktree: fp/halls-a (worktree art-h1; its last unsaved edits: other_trees/art-h1.patch). The first instruction, word for word:

You are ART EXPLORER A (surfaces and light) of WP-33 `halls` in the factory build of a voxel NPC world-sim (Python server, three.js client). Read these two files first, in full, and follow them: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/brief.md (the package; yours are Parts 1 and 3) and /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/explorers.md (who does what, the rules, how to run and render things, what to hand over). Binding content boundaries: /tmp/claude-0/s/700943689241/scratchpad/factory/design/decisions.md (they override the brief). Look at the pictures the brief names with the Read tool before anything else.

Your worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h1 (detached at factory-next; do not commit; hand over a patch). hrun package name: halls-a. Your folder: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/.

Surfaces: repaint the hive's block tiles (P.hollow_* in web/js/textures.js) so bone, chitin, deck and flesh read as grown, fused, biomechanical matter instead of planks and bricks, at the distances a player sees them (1 m, 6 m, 25 m), tiling without a visible grid; check them on the walls, vaults, ribs, stairs and rails of both v1 and v2 hives. tools/atlas_preview.mjs shows tiles quickly.

Light and air: the per-hall mood in web/js/world.js and the shared uniforms of the Hollow's own materials, so blocks, devices, people and architecture stand in the same coloured light and air; the next hall's colour glowing through a doorway; readable form with real blacks; shafts, mist, dust where the table asks; the low-power and dead-hive states; the straight-edged cut in the floor lamps' pool of light found and fixed. Measure the shader's cost (instructions added, branches) and the picture's luma. Mind the game's day and night uniforms, the settings menu's brightness and quality levels, and that nothing changes outside a hive (compare a town shot before and after pixel for pixel, or by hash).

Judge like a demanding art director; iterate at least six times by pictures. Your final message goes to the coordinator: at most 40 lines - files, patch path, before/after sheets (absolute paths), numbers, what is still weak, faults found in others' files.
