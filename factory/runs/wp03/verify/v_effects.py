"""Verifier probe: every effect key integration.md 2.2 writes for the 47 kinds, through kindspec.check_effect."""
import re, sys
sys.path.insert(0, ".")
sys.dont_write_bytecode = True
from sentient.hollow import kindspec as K
text = open("/tmp/claude-0/s/700943689241/scratchpad/factory/design/integration.md", encoding="utf-8").read()
sec = text[text.index("### 2.2 The tile's state"):text.index("### 2.3 Chores")]
bad, ok = [], 0
for line in sec.splitlines():
    if not line.startswith("| `"):
        continue
    cols = [c.strip() for c in line.strip().strip("|").split("|")]
    kind = cols[0].strip("`")
    eff = cols[-1]
    for part in re.split(r";\s*", eff):
        m = re.match(r"^([a-z_, ]+):\s*([^\s(]+)", part)
        if not m:
            continue
        key = m.group(2).rstrip(".,")
        for verb in m.group(1).split(","):
            try:
                K.check_effect("%s.%s" % (kind, verb.strip()), key)
                ok += 1
            except ValueError as e:
                bad.append((kind, verb.strip(), key))
print("accepted %d; refused %d: %s" % (ok, len(bad), bad))
