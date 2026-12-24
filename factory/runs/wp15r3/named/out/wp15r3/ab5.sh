until grep -q "ACCEPT5A DONE" /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/accept5.txt; do sleep 3; done
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/base; for r in 1 2; do /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp15r3 timed 300 tests/test_hollow_background.py; done
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp15r3 light 100 tests/test_hollow_words.py
until grep -q "ACCEPT5 DONE" /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/accept5.txt; do sleep 3; done
sed 's/AFTER4/AFTER5/' /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/after4.sh | bash
