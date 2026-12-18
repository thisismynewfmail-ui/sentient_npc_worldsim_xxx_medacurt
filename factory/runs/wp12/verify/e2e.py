"""Verifier's end-to-end bridge (WP-12): WP-11's real panel engine (Python, the stand-in kinds of its test rig) and the
WP-12 client (Node, the tiny page of test_hollow_panel_client) talking message by message. Run from scratch, never in
the repository:  PYTHONDONTWRITEBYTECODE=1 python3 -B e2e.py <merged worktree> <client body.mjs> <outdir>"""
import json, os, re, shutil, subprocess, sys
TREE, BODY, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.dont_write_bytecode = True
sys.path.insert(0, TREE)
sys.path.insert(0, os.path.join(TREE, "tests"))
import test_hollow_panel as TP  # noqa: E402
P = TP.P
PM = TP.PM if hasattr(TP, "PM") else __import__("sentient.hollow.panel_math", fromlist=["x"])

# the probe dir: web/js, the harness of the client suite, the body
src = open(os.path.join(TREE, "tests", "test_hollow_panel_client.py"), encoding="utf-8").read()
run = re.search(r"RUN_JS = r'''(.*?)'''", src, re.S).group(1)
fx = re.search(r"FIXTURES_JSON = r'''(.*?)'''", src, re.S).group(1)
harness = run[:run.index("// ---------------------------------------------------------------------------------------------- 1. built once")]
if os.path.exists(OUT):
    shutil.rmtree(OUT)
for sub in ("", "hollow"):
    os.makedirs(os.path.join(OUT, "js", sub), exist_ok=True)
    s = os.path.join(TREE, "web", "js", sub)
    for name in os.listdir(s):
        if name.endswith(".js"):
            shutil.copyfile(os.path.join(s, name), os.path.join(OUT, "js", sub, name))
open(os.path.join(OUT, "package.json"), "w").write('{"type": "module"}')
json.dump(json.loads(fx.replace("\n", "")), open(os.path.join(OUT, "fixtures.json"), "w"))
open(os.path.join(OUT, "run.mjs"), "w", encoding="utf-8").write(harness + "\n" + open(BODY, encoding="utf-8").read())

R = TP.Rig(kinds=("orrery", "tk_lab", "tk_census", "tk_ward"))
H = R.H
hive = R.hive
hive["census"] = {"b1": {"nid": "w_orrery_0", "col": 0, "deck": 2, "dev": R.dev["orrery"]["id"], "pos": [0.5, 60, 0.5],
                         "t": H.now() - 120.0},
                  "b2": {"nid": "w_tk_lab_1", "col": 1, "deck": 1, "dev": None, "pos": [4.5, 60, 3.5], "t": H.now() - 900.0}}
conn = TP.Conn("e2e")
node = shutil.which("node") or "/opt/node22/bin/node"
proc = subprocess.Popen([node, os.path.join(OUT, "run.mjs"), "file://" + OUT], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE, text=True, cwd=OUT)


def new_since(n0):
    return [json.loads(json.dumps(x)) for c, x in H.s.sent[n0:] if c is conn]


def reply(o):
    proc.stdin.write(json.dumps(o) + "\n")
    proc.stdin.flush()


result = None
while True:
    line = proc.stdout.readline()
    if not line:
        break
    try:
        req = json.loads(line)
    except ValueError:
        sys.stderr.write("node said: " + line)
        continue
    op = req.get("op")
    try:
        if op == "done":
            result = req.get("result")
            reply({})
            break
        elif op == "near":
            dev = R.dev[req["kind"]]
            R.near(dev)
            reply({"pos": list(dev["a"]), "player": list(H.s.player.pos)})
        elif op == "send":
            out = []
            for m in req["msgs"]:
                n0 = len(H.s.sent)
                handled = P.on_message(H.devices, conn, m)
                out.append({"sent": m, "handled": handled, "got": new_since(n0)})
            reply({"res": out})
        elif op == "advance":
            n0 = len(H.s.sent)
            TP.real_advance(H, float(req["secs"]))
            P.tick_live(H.devices, force=bool(req.get("force")))
            reply({"got": new_since(n0)})
        elif op == "names":
            reply({"names": [H.s.npcs.index[n]["name"] for n in ("w_orrery_0", "w_tk_lab_1")]})
        elif op == "answer":
            dev = R.dev[req["kind"]]
            C = P.compiled(dev["kind"])
            lk = C.locks[req["lock"]]
            ans = P.lock_answer(hive, dev, lk)
            reply({"answer": json.loads(json.dumps(ans))})
        elif op == "state":
            dev = R.dev[req["kind"]]
            reply({"p": json.loads(json.dumps(dev.get("p") or {}, default=str)), "st": json.loads(json.dumps(dev.get("st") or {}, default=str)),
                   "cfg": json.loads(json.dumps(dev.get("cfg") or {}, default=str)),
                   "proc": json.loads(json.dumps(dev.get("proc") or {}, default=str)),
                   "presets": json.loads(json.dumps(getattr(H.s.player, "hdev_presets", {}), default=str)),
                   "inv": [s for s in (getattr(getattr(H.s.player, "inv", None), "slots", None) or []) if s][:8] if hasattr(H.s.player, "inv") else None})
        else:
            reply({"error": "unknown op " + str(op)})
    except Exception as e:  # report and go on
        import traceback
        reply({"error": traceback.format_exc()[-1500:]})
try:
    proc.wait(timeout=30)
except Exception:
    proc.kill()
err = proc.stderr.read()
print(json.dumps(result, indent=1) if result is not None else "NO RESULT")
if err.strip():
    print("STDERR:", err[-3000:])
