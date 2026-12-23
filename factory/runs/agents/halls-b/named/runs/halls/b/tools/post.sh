#!/bin/bash
# post.sh <web>: what the director's merge must add to bmat.js once A's mood.js is in: the halls' architecture sinks back into the dark over the racks (A's note of 12:08)
grep -q "mUp" $1/js/hollow/mood.js 2>/dev/null || exit 0
python3 -B - $1/js/hollow/bmat.js <<'P'
import sys
p=sys.argv[1]; s=open(p).read(); a="if (vA.z > 1.5) {"
if "mUp" not in s:
    assert s.count(a)==1, s.count(a); s=s.replace(a, a+" mUp = 0.3;"); open(p,"w").write(s)
P
