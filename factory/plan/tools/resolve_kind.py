#!/usr/bin/env python3
"""resolve_kind.py : during a merge of a machine's branch into factory-next: the only expected conflict is the block's number (main's blocks came in between).
kspec/<kind>.py and docs' <kind>.md: the branch's version with factory-next's number. Any other conflict is left and named (rc 1)."""
import re, subprocess, sys
def g(*a): return subprocess.run(["git", *a], capture_output=True, text=True).stdout
left = []
for p in g("diff", "--name-only", "--diff-filter=U").split():
    m = re.search(r"kspec/(\w+)\.py$|/(\w+)\.md$", p)
    if not m: left.append(p); continue
    key = m.group(1) or m.group(2); spec = f"sentient/hollow/kspec/{key}.py"
    new = re.search(r'"id": (\d+)', g("show", f"HEAD:{spec}")); old = re.search(r'"id": (\d+)', g("show", f"MERGE_HEAD:{spec}"))
    if not (new and old): left.append(p); continue
    theirs = g("show", f":3:{p}"); a, b = old.group(1), new.group(1)
    if p.endswith(".py"): out, n = re.subn(r'("id": )' + a + r"\b", r"\g<1>" + b, theirs)
    else: out, n = re.subn(r"\b" + a + r"\b", b, theirs)
    if n != 1 and p.endswith(".py"): left.append(p); continue
    open(p, "w", encoding="utf-8").write(out); subprocess.run(["git", "add", p]); print(f"{p}: the branch's version, number {a} -> {b} ({n} places)")
if left: print("LEFT:", " ".join(left)); sys.exit(1)
