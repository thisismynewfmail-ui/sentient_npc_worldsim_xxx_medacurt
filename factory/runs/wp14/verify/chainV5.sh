#!/bin/bash
# verifier chain V5: test_hollow_aliens 777 on the factory tip (base) and once more on the branch
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
(cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14-base && $H wp14-vbase heavy 2400 tests/test_hollow_aliens.py)
(cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp14 && $H wp14-v heavy 2400 tests/test_hollow_aliens.py)
echo CHAIN_V5_DONE
