#!/bin/bash
# my scratch tree: my worktree as it stands, with fp/wp31r's per-kind runner laid in (and body.head_pain measured: needs.md 1)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; T=$F/tmp/d6-lattice/tree; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lattice
mkdir -p $T; rsync -a --delete --exclude .git --exclude __pycache__ --exclude .claude $W/ $T/ 2>/dev/null || { cd $W && tar cf - --exclude=.git --exclude=.claude . | tar xf - -C $T; }
for f in tests/test_hollow_kind.py tests/kinds/__init__.py tests/kinds/specs.json; do git -C $W show fp/wp31r:$f > $T/$f; done
grep -q 'body.head_pain"\] =' $T/tests/test_hollow_kind.py || sed -i 's/^    out\["body.bleeding"\]/    out["body.head_pain"] = float(((j.get("parts") or {}).get("head") or {}).get("pain") or 0.0)\n&/' $T/tests/test_hollow_kind.py
