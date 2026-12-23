#!/usr/bin/env python3
"""What each workflow team is doing now: one line per live agent.  Usage: teams.py [run ids...]"""
import json, sys, glob, os, time
W = "/root/.claude/projects/-home-user-sentient-npc-worldsim-xxx-medacurt/eba8d5bd-8fd0-59b8-a1fc-407a4e7c172f/subagents/workflows"
RUN = sys.argv[1:] or """wf_55b07e71-1b1 wf_7b9691bd-d21 wf_6a39edeb-238 wf_99dbb4f6-844 wf_4fb60df7-47b wf_fd1e04b9-835 wf_fb9ba3ef-613
wf_6a61991e-e1a wf_e35d5b4f-3c6 wf_530c206c-8a2 wf_8242246f-16e wf_87c7d454-613 wf_f07a00cf-231 wf_0b44a7fb-c97 wf_d829ff15-570 wf_b7ac4c5b-0ff wf_c6c11ffc-729""".split()
now = time.time()
for r in RUN:
    j = os.path.join(W, r, "journal.jsonl")
    if not os.path.exists(j):
        print(r, "no journal"); continue
    st, done = {}, {}
    for l in open(j, errors="replace"):
        try: e = json.loads(l)
        except Exception: continue
        if e.get("type") == "started": st[e["agentId"]] = e
        elif e.get("type") in ("result", "failed", "error", "completed"):
            done[e.get("agentId") or e.get("key")] = e
    ends = [st[a]["label"] for a in st if a in done]
    live = [a for a in st if a not in done]
    for a in live:
        p = os.path.join(W, r, f"agent-{a}.jsonl")
        n, last, first = 0, "", ""
        try:
            L = open(p, errors="replace").read().splitlines(); n = len(L)
            for l in L[:3]:
                try: first = first or json.loads(l).get("timestamp", "")
                except Exception: pass
            for l in reversed(L[-60:]):
                try: k = json.loads(l)
                except Exception: continue
                m = k.get("message") or {}; c = m.get("content")
                if m.get("role") == "assistant" and isinstance(c, list):
                    for b in c:
                        if b.get("type") == "tool_use":
                            last = k.get("timestamp", "")[11:16] + " " + b["name"] + ": " + str(b["input"].get("description") or b["input"])[:110]
                        elif b.get("type") == "text" and b["text"].strip():
                            last = k.get("timestamp", "")[11:16] + " " + b["text"].strip().replace("\n", " ")[:130]
                if last: break
        except OSError: pass
        print(f"{r[3:11]} {st[a]['label'][:26]:26} since {first[11:16]} n={n:<5} {last}")
    if ends: print(f"{r[3:11]}   done: {', '.join(ends)}")
