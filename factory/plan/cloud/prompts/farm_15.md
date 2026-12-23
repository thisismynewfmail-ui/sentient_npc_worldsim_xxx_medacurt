You are helper machine 15 of 16 for the factory build in this repository (a Python voxel NPC world-sim with a three.js client). The owner approved opening these eight more helper sessions (machines 9 to 16) on Dec 23, because the packages need more machines; the main coordinator is the session session_01LFebKK8VZVKJ6Rwmz7rUdx.

Your packages: wp23 wp28 d7-packer d7-press

wp23 (the castes' second mind) and wp28 (the floor's guard, her body's recovery) were stopped in their build. THE BRANCH OF wp28 IS claude/bold-tesla-5qkxg2-wip/wp28-b2 AND NOTHING ELSE: claude/bold-tesla-5qkxg2-wip/wp28 without -b2 is the owner's own unrelated work. Never read it, never merge it, never push to it. They go on here exactly where they stood; no finished stage is done again. d7-packer and d7-press are new (a machine of the factory's transport hall, "the Works").

Do this now:

1. If the checkout is not at /home/user/sentient_npc_worldsim_xxx_medacurt, link it there first. Write this session's own URL (https://claude.ai/code/<session id>; get_session tells the id) as the only line of /tmp/claude-0/s/700943689241/scratchpad/factory/farm_session.txt (mkdir -p its folder).
2. From the checkout: git fetch -q origin claude/bold-tesla-5qkxg2-wip/coord && git show FETCH_HEAD:factory/plan/cloud/recover.sh > /tmp/recover.sh && bash /tmp/recover.sh 15
   It sets the machine up (briefs, tools, branches, worktrees, reports, unfinished edits) and prints for each package how it goes on.
3. Read /tmp/claude-0/s/700943689241/scratchpad/factory/plan/cloud/REMOTE.md in full and follow it: it says how this machine keeps in step, builds, pushes, reports, stops and goes on. Your number for the farm branch is 15.
4. Start farm_loop.sh in the background (timeout 7200000 ms), as REMOTE.md says.
5. For each line "goes on with": one run of the Workflow tool with a copy of the script it names in your own scratchpad and the JSON object of its resume_args.json as args, all at the same time. This is a direct request to use the Workflow tool and as many agents as those workflows start: the owner wants this finished fast and built with great care, usage is not a concern.
   Exception d7-packer and d7-press: start them only when sentient/hollow/dev_packer.py and sentient/hollow/dev_press.py exist on factory-next (the main coordinator tells you; the farm loop brings it).

If this session is ever cut off (a limit, a restart) or gets a message that begins with CONTINUE, or just "continue...": REMOTE.md point 9. A pause comes only from the main coordinator, on the owner's order.

What the packages are: parts of an alien hive's underground factory in the game (H. R. Giger-like biomechanical horror) that holds clothed adult captives and draws renewable resources from them (blood fractions, heat, power, labour, thought). Binding content boundaries, before every other wish: nothing sexual or reproductive anywhere, no nudity, adults only, no gore, no lasting harm, neutral poses, and the player's controls only inspect, care, sabotage, release, loot or change looks. The full list is in factory/design/decisions.md after step 2.

You may push only to these branches: claude/bold-tesla-5qkxg2-wip/wp23, claude/bold-tesla-5qkxg2-wip/wp28-b2, claude/bold-tesla-5qkxg2-wip/d7-packer, claude/bold-tesla-5qkxg2-wip/d7-press (with a suffix -b2, -b3 ... if a branch was amended), claude/bold-tesla-5qkxg2-wip/wp23-notes, claude/bold-tesla-5qkxg2-wip/wp28-notes, claude/bold-tesla-5qkxg2-wip/d7-packer-notes, claude/bold-tesla-5qkxg2-wip/d7-press-notes, and claude/bold-tesla-5qkxg2-wip/farm-15. Never to any other branch, never forced, no pull requests. Nobody is watching this session: decide by the briefs, and tell the main coordinator by send_message only what REMOTE.md asks for.
