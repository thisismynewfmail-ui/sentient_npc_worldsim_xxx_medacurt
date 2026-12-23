#!/bin/bash
# a test tree of the working files + the per-kind runner of fp/wp31r (its four files); never committed
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d5-murmur; T=$F/out/d5-murmur/t3
mkdir -p $T; cd $W
if [ ! -d $T/web ]; then git archive HEAD | tar -x -C $T; git archive fp/wp31r tests/kinds/__init__.py tests/kinds/_broken.py tests/kinds/specs.json tests/test_hollow_kind.py | tar -x -C $T; fi
for f in $(cat $F/runs/d5-murmur/allow.txt); do cp $f $T/$f; done
