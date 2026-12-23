# ci.sh "<message>" files...
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d2-orchard; m="$1"; shift; git add -- "$@"
printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKLg2Qt8rtaEfsLsQH1\n' "$m" | git commit -q -F -
for i in 1 2 3; do git cat-file -p HEAD | grep -q '^gpgsig' && break; git commit -q --amend --no-edit; done
git cat-file -p HEAD | grep -q '^gpgsig' && echo signed; git log --oneline -1
