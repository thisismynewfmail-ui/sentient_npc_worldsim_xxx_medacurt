# WP-33 `halls`: how the four first agents work together (read runs/halls/brief.md first)

F = /tmp/claude-0/s/700943689241/scratchpad/factory ; REPO = /home/user/sentient_npc_worldsim_xxx_medacurt

- **T (tool)** builds part 4, the hall sheet tool, on branch fp/halls (worktree REPO/.claude/worktrees/fp-halls), commits it as soon as it draws one correct hall, writes
  F/runs/halls/TOOL_READY (one line: the commit, how to call it), then improves it (contact sheets, luma numbers, --compare, --mood) and commits again. Then T builds the skeleton of
  tests/test_hollow_halls.py: the intrusion test's data side (from real plans of the three sizes: walked cells with their 3-high headroom, device footprints and hulls, consoles, stands, doors, capsule
  runs, tanks, buds; as JSON a Node script loads) so that any halls.js can be judged by it.
- **A (surfaces and light)** - worktree REPO/.claude/worktrees/art-h1 (detached, factory-next): parts 1 and 3.
- **B (the halls' architecture)** - worktree REPO/.claude/worktrees/art-h2: part 2 for the halls of all three decks: vaults, buttresses, keels, wall relief, portals, balustrades, the set pieces of the table.
- **C (the great spaces)** - worktree REPO/.claude/worktrees/art-h3: part 2 for the Vital Column with its three landings, the descent (ramp, vestibule, both stair towers), the Long Throat rings and
  spokes, the Catacomb with its catwalks and the Bell-Well, the Choir Crown's dome, the Paddock's shaft: the spaces with height and long views.
B and C write separate modules first (B: halls.js with a clear `dress` function per hall kind; C: halls_great.js the same way) over one shared idea of a bay: agree through
F/runs/halls/shared.md (whoever starts a shared helper writes its signature there first: the voxel profile sampler, the bay list, the pruning mask, the builder and its budget meter). An art director merges both
with A's work afterwards on fp/halls, tests it, and it is then verified adversarially.

Until the tool is ready: read, look at the pictures (F/out/coord/*.jpg, F/out/wp27/tour2/shots/, F/out/wp25/shots3/), sample plans in Python, write the code; a rough check is possible with the live tour on a saved
world: copy F/out/wp27/tour2 (136 MB: once, into your own out folder) and run tools/hollow_tour.mjs --data <copy> --only deck2_hall_sanguine --out <dir> through hrun browser.

## Rules
- Python: PYTHONDONTWRITEBYTECODE=1 python3 -B, never -I. Everything that costs more than a few seconds goes through F/plan/bin/hrun <pkg> <light|heavy|timed|browser> <timeout_s> <script.py|cmd> [args] from the root of your
  worktree (browser = anything with Chromium: two slots for ~70 agents - render few, well-chosen shots; read every one with the Read tool). hrun package names: halls-t, halls-a, halls-b, halls-c.
- The machine has 4 cores and 16 GB for all agents: small, targeted runs; never loops of long ones; no process over 1.5 GB.
- Outputs only under F/out/halls-<x>/ and F/runs/halls/<x>/ (tool copies, notes.md, sheets, patches). Never write into the repository except your worktree. The 148 tracked .pyc files are never committed.
- Explorers do not commit; at the end: git -C <worktree> add -N <new files>; git -C <worktree> diff factory-next > F/runs/halls/<x>/patch.diff. Save a patch after every good step (an interruption must not lose work).
  T commits on fp/halls, signed (check git cat-file -p HEAD | grep -c '^gpgsig' = 1), messages ending with exactly:
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx
- No model names anywhere else. Never push. Never touch another worktree or branch.
- Work by pictures: BEFORE first, then iterate: change, render, read, judge as a hard-nosed art director would ("does this look like a stunning modern game's hero location, or like a tech demo?"); keep what is clearly
  better. At least six iterations. Show scale (long views), silhouettes, depth, rhythm, focal points; check from the player's eye height at a door, mid-hall, and from a corner.
- When done write F/runs/halls/<x>/rationale.md (each change: what, why, cost, verdict; what you rejected; what is still weak) and return a summary of at most 40 lines: the files, the patch path, the
  before/after sheets (absolute paths), the measured numbers, open problems, anything found wrong in others' files.
