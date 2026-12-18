"""Verifier's own check of runs/wp08/doc_delta.md: every 'Old:' fenced block occurs exactly once in its target doc at a ref."""
import re, subprocess, sys
repo, ref, delta = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(delta).read()
cur = None
res = []
lines = text.split("\n")
i = 0
while i < len(lines):
    ln = lines[i]
    m = re.match(r"^## (docs/\S+\.md)", ln)
    if m:
        cur = m.group(1)
    if re.match(r"^Old( \(.*\))?:\s*$", ln) and i + 1 < len(lines) and lines[i + 1].startswith("```"):
        j = i + 2
        blk = []
        while not lines[j].startswith("```"):
            blk.append(lines[j]); j += 1
        old = "\n".join(blk)
        doc = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (ref, cur)], capture_output=True, text=True).stdout
        res.append((cur, doc.count(old), old[:70]))
        i = j
    i += 1
bad = [r for r in res if r[1] != 1]
for r in res:
    print("%-20s %d  %r" % r)
print("blocks %d, not exactly once: %d" % (len(res), len(bad)))
