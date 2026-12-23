# ci.sh <message file> <files...>: signed commit of explicit paths
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-mimic; m=$1; shift; cd $W
printf '\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKKjYTpshxeWXmi2kvw\n' >> $m
git add "$@" && git commit -q -F $m
for i in 1 2 3; do git cat-file -p HEAD | grep -q '^gpgsig' && break; git commit -q --amend --no-edit; done
git cat-file -p HEAD | grep -c '^gpgsig'; git log --oneline -1
