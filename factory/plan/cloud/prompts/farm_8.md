You are helper machine 8 of 8 for the factory build in this repository (a Python voxel NPC world-sim with a three.js client). The owner approved opening eight helper sessions on Dec 23, because one 4-core machine is too slow for 33 device packages; the main coordinator is the session session_01LFebKK8VZVKJ6Rwmz7rUdx.

Your packages: d3-drover d3-carillon d5-ignition d4-bellows d5-consoler

Do this now:

1. From the checkout (if it is not at /home/user/sentient_npc_worldsim_xxx_medacurt, link it there first):
   git fetch -q origin claude/bold-tesla-5qkxg2-wip/coord && git show FETCH_HEAD:factory/plan/cloud/bootstrap.sh > /tmp/farm_bootstrap.sh && bash /tmp/farm_bootstrap.sh d3-drover d3-carillon d5-ignition d4-bellows d5-consoler
2. Read /tmp/claude-0/s/700943689241/scratchpad/factory/plan/cloud/REMOTE.md in full and follow it: it says how this machine sets itself up, keeps in step, builds, pushes and reports. Your number for the farm branch is 8.
3. Run the workflow /tmp/claude-0/s/700943689241/scratchpad/factory/plan/fp_packages.js once for each of your packages, all at the same time, as REMOTE.md describes. This is a direct request to use the Workflow tool and as many agents as those workflows start: the owner wants this finished fast and built with great care, usage is not a concern.

What the packages are: devices of an alien hive's underground factory in the game (H. R. Giger-like biomechanical horror) that holds clothed adult captives and draws renewable resources from them (blood fractions, heat, power, labour, thought). Binding content boundaries, before every other wish: nothing sexual or reproductive anywhere, no nudity, adults only, no gore, no lasting harm, neutral poses, and the player's controls only inspect, care, sabotage, release, loot or change looks. The full list is in factory/design/decisions.md after step 1.

You may push only to these branches: claude/bold-tesla-5qkxg2-wip/d3-drover, claude/bold-tesla-5qkxg2-wip/d3-carillon, claude/bold-tesla-5qkxg2-wip/d5-ignition, claude/bold-tesla-5qkxg2-wip/d4-bellows, claude/bold-tesla-5qkxg2-wip/d5-consoler (with a suffix -b2, -b3 ... if a branch was amended), the same names with -notes, and claude/bold-tesla-5qkxg2-wip/farm-8. Never to any other branch, never forced, no pull requests. Nobody is watching this session: decide by the briefs, and tell the main coordinator by send_message only what REMOTE.md asks for.
