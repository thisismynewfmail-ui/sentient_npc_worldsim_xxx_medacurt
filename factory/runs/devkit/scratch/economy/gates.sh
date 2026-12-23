cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
export PYTHONDONTWRITEBYTECODE=1
echo "== registry"; timeout 100 python3 -B tests/test_hollow_registry.py 2>&1 | grep "^FAIL\|ALL OK\|FAILED" | cut -c1-230 | head -16
echo "== twin"; timeout 100 python3 -B tests/hivetwin.py --self-test 2>&1 | tail -2 | cut -c1-200
