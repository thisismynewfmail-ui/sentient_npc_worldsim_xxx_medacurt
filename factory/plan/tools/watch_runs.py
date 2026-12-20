#!/usr/bin/env python3
"""watch_runs.py ID... - one line per new or changed stage file of the factory packages in flight.
Prints '<id> <file> <verdict|commits n>' when builder/verdict/repair/reverdict/repair2/post* JSON appears or changes,
and 'DONE <id> <why>' when an item's chain is over (PASS verdict, repair2 written, post-rv check written).
Carries on from the last watch (runs/.watch_state.json): a re-armed watch reports what changed in between."""
import json, os, sys, time
R = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs"
FILES = ["builder_report.json", "verdict.json", "repair_report.json", "reverdict.json", "repair2_report.json",
         "postverdict.json", "postfix_report.json", "postcheck.json"]
ids = sys.argv[1:]
def snap():
    out = {}
    for i in ids:
        for f in FILES:
            p = os.path.join(R, i, f)
            try:
                with open(p, "rb") as fh: out[(i, f)] = __import__("hashlib").sha1(fh.read()).hexdigest()   # content, not mtime:
            except OSError: pass                                                                            # a rewrite of the same text is no news
    return out
def say(i, f):
    p = os.path.join(R, i, f)
    try: j = json.load(open(p))
    except Exception as e: return f"{i} {f} (unreadable: {e.__class__.__name__})"
    v = j.get("verdict"); n = len(j.get("findings", []) or [])
    if v: msg = f"{i} {f} {v} findings={n} " + " | ".join(f"{x.get('kind')}: {str(x.get('problem',''))[:90]}" for x in (j.get('findings') or [])[:4])
    else: msg = f"{i} {f} commits={len(j.get('commits', []) or [])} blocked={str(j.get('blocked') or j.get('blockers') or '')[:80]}"
    done = None
    if f in ("verdict.json", "reverdict.json") and v == "PASS": done = f"{f} PASS"
    if f == "repair2_report.json": done = "repair2 written"
    if f == "postverdict.json" and v == "PASS": done = "post-rv PASS"
    if f == "postcheck.json": done = f"post-rv check {v}"
    return msg + (f"\nDONE {i} {done}" if done else "")
STATE = os.path.join(R, ".watch_state.json")
def save(sn):
    try: json.dump({f"{i}|{f}": m for (i, f), m in sn.items()}, open(STATE, "w"))
    except Exception: pass
try:
    seen = {tuple(k.split("|", 1)): m for k, m in json.load(open(STATE)).items()}   # carry on from the last watch
except Exception:
    seen = snap()
first = True
while True:
    if not first: time.sleep(30)
    first = False
    now = snap()
    for k, m in sorted(now.items()):
        if seen.get(k) != m:
            time.sleep(2)            # let the writer finish
            print(say(*k), flush=True)
    seen = now; save(now)
