#!/usr/bin/env python3
"""agents_state.py - the main machine's direct agents (plan/cloud/agents.json) as they stand, for a restart on a fresh container, where their transcripts are gone:
F/runs/agents/<name>/prompt.md (what it was asked), messages.md (what it was told later), last_steps.md (its last 60 steps), state.json (open or finished, its last words).
While this container lives an agent goes on by SendMessage(to=<id>) with everything it knows.  Runs on every backup pass; a file that would not change is not written."""
import glob, json, os, re, sys
S = os.environ.get("S", "/tmp/claude-0/s/700943689241/scratchpad"); F = S + "/factory"
clean = lambda t: re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]+", lambda m: m[0] if m[0].startswith("noreply@") else "<address>", t)
def put(p, t):
    try:
        if open(p).read() == t: return
    except OSError: pass
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(t)
def text(c):
    if isinstance(c, str): return c
    return "\n".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text") if isinstance(c, list) else ""
for name, a in json.load(open(F + "/plan/cloud/agents.json")).items():
    q = glob.glob(f"/root/.claude/projects/*/*/subagents/agent-{a['id']}.jsonl")
    if not q: continue                                   # (a fresh container: what GitHub gave back stays)
    first, told, steps, last = "", [], [], ""
    for l in open(q[0], errors="replace"):
        try: e = json.loads(l)
        except ValueError: continue
        c = (e.get("message") or {}).get("content"); k = e.get("type"); when = (e.get("timestamp") or "")[:16]
        if k == "user":
            t = re.sub(r"<system-reminder>.*?</system-reminder>|^Address this before completing your current task\.$", "", text(c), flags=re.S | re.M).strip()
            if t.strip() and not t.startswith("[Request interrupted"):
                if not first: first = t
                elif not isinstance(c, list) or not any(x.get("type") == "tool_result" for x in c if isinstance(x, dict)): told.append(f"## {when}Z\n\n{t}")
            if isinstance(c, list):
                for x in c:
                    if isinstance(x, dict) and x.get("type") == "tool_result":
                        steps.append("GOT   " + (text(x.get("content")) if isinstance(x.get("content"), list) else str(x.get("content") or "")).strip()[:300].replace("\n", " / "))
        elif k == "assistant" and isinstance(c, list):
            for x in c:
                if x.get("type") == "text" and x["text"].strip(): last = x["text"].strip(); steps.append("SAID  " + last[:1200])
                elif x.get("type") == "tool_use":
                    i = x.get("input") or {}; last = ""
                    steps.append(f"DID   {x.get('name')}: " + str(i.get("description") or "")[:160] + " | " + str(i.get("file_path") or i.get("command") or i.get("pattern") or json.dumps(i))[:900])
    d = f"{F}/runs/agents/{name}"
    put(f"{d}/prompt.md", clean(f"# {name}: {a['what']}\n\nWorktree: {a['tree'] or 'none of its own'}. The first instruction, word for word:\n\n{first}\n"))
    put(f"{d}/messages.md", clean(f"# {name}: what it was told later, oldest first\n\n" + "\n\n".join(told) + "\n"))
    put(f"{d}/last_steps.md", clean(f"# {name}: its last steps\n\n" + "\n".join("- " + s for s in steps[-60:]) + "\n"))
    put(f"{d}/state.json", json.dumps({"id": a["id"], "tree": a["tree"], "last_words": clean(last[:3000])}, indent=1))
    if "-v" in sys.argv: print(f"{name}: {len(first)} chars asked, {len(told)} messages, {len(steps)} steps; {'said last: ' + last[:80] if last else 'in the middle of a step'}")
