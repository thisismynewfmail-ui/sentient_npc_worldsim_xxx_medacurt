# The gate pass 095349_6909_gate.log is not valid: run it again
At 09:53:35 UTC the d6-mindseye builder deleted /tmp/claude-0/s/066931837401/scratchpad/tree by mistake, unpacked f43b66c there again and had its own edits partly in it while this gate ran (rc=0, fails=0). The two runs before it had 5 and 3 fails: do not assume those are fixed.
1. Make a fresh tree in /tmp/claude-0/s/066931837401/scratchpad/d5-ganglion/, lay draft/ over it, rerun the gate there.
2. Hand edits made in the old tree and not in draft/ are lost: redo them.
3. tests/kinds/__init__.py and specs.json in the old tree came from d6-mindseye (wip/wp31r, unchanged).
