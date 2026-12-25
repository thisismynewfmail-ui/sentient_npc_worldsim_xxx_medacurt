"""The Hollow's picture tools (CLIENT 10, plan 5.4, WP-27): tools/hollow_devices_gallery.mjs, hollow_people_gallery.mjs,
hollow_ui_shots.mjs and hollow_tour.mjs, and what they share (tools/hollow_shots_common.mjs) - without a browser or a game
server: run with --dry-run (a tool resolves its paths and words, prints the paths and stops) or --review (it judges the
gates again from a report's own numbers and prints the checklist), and the shared module's functions in plain Node.

  1. Nothing is written into the repository. Each tool refuses an output path inside it - absolute, relative, the root
     itself, through a symlink (one whose target is not there yet too), a name that begins with two dots, a default that
     would land inside (TMPDIR) - and inside any folder of the project's: the main checkout, its .git and every linked
     worktree, wherever each stands, from any of them (a layout made by hand here, and this checkout's own worktrees) -
     with exit 2 and a one-line reason, creating nothing; it takes a path outside, resolved, and says where it writes.
  2. A word a tool does not know is refused, never dropped: --found (the server's own sizes and doctrines), --gpu, --only,
     --sheets.
  3. A failed automatic gate is the exit code (CLIENT 10.5 (1)): 1 for browser errors and pictures that could not be made,
     2 for a shader error, a budget, the coverage, the hue, the light rule, the stand-ins, the deck culling, a unit's
     hands on a captive; a gate not judged and a flag never fail a run, and neither reads as a pass.
  4. Every tool's review carries every line of the content gate (plan 4.4, CLIENT 0.2, decisions.md), and a box for every
     picture made - none for one that was not.
  5. --gpu auto takes a GPU when the browser gets one, else SwiftShader said to be an upper bound; on without one fails.
  6. A chore picture's unit stands outside the device and works at the point a service row names; without a row it watches
     from the side, and window.__hands measures how near its hands come to a captive. What a picture puts under someone
     lying goes under her body as it is posed (window.__lying), not under her pose's origin; a couch's back leans with her.
  7. The failing panel's woman is the vital floor's own: bled to its mark and eased by the framework's held-body step.
  8. A panel's sequence under way, its lock half set or seized and its key half held are that in the browser's real panel
     (the page of tests/test_hollow_panel_client.py), on the tab they are on, with the server's values for it; a state it
     does not come to is no picture. Every effect of the contract (integration 3.5) is sent with the fields it names there;
     whether anything is seen of it is told from what the stage does by itself, and its light may not flicker. What a tour's shot
     says of the deck culling is read from the real decks.js, and held against the plan.
  9. They run Python as PYTHONDONTWRITEBYTECODE=1 python3 -B, never -I.

Node and the server's Python, < 10 s of processor time (what it takes on a machine of its own; a shared one makes the
clock say more); skipped with a printed line without Node.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_tools.py
"""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
sys.path.insert(0, os.path.join(ROOT, "tests"))
from hollowstand import SuiteClock   # noqa: E402

TOOLS = ("hollow_devices_gallery", "hollow_people_gallery", "hollow_ui_shots", "hollow_tour")
GALLERIES = ("hollow_devices_gallery", "hollow_people_gallery", "hollow_ui_shots")
COMMON = "hollow_shots_common"
SCRATCH = None
TMP = None


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def real(p):
    return os.path.realpath(p)


def run(tool, args, tmp=None, env_extra=None):
    """A tool as a person runs it: (exit code, stdout, stderr)."""
    env = dict(os.environ, TMPDIR=tmp or TMP, PYTHONDONTWRITEBYTECODE="1")
    env.update(env_extra or {})
    p = subprocess.run(["node", os.path.join(ROOT, "tools", tool + ".mjs")] + list(args), cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout, p.stderr


# Many runs of the tools in one Node process: each case's file is loaded afresh (its own query) with its own arguments, folder
# and TMPDIR; process.exit ends the case, not the process
MANY = r"""
const out = [];
class Stop extends Error {}
const [exit, so, se, argv, log] = [process.exit, process.stdout.write, process.stderr.write, process.argv, console.log];
for (const [i, c] of inp.entries()) {
  const r = { rc: null, out: '', err: '' };
  process.argv = [argv[0], c.file, ...c.args];
  process.chdir(c.cwd); process.env.TMPDIR = c.tmp;
  process.exit = (n) => { r.rc = n || 0; throw new Stop(); };
  process.stdout.write = (t) => { r.out += t; return true; }; process.stderr.write = (t) => { r.err += t; return true; };
  console.log = (...a) => { r.out += a.join(' ') + '\n'; };
  try { await import('file://' + c.file + '?case=' + i); r.err += 'it ran on'; } catch (e) { if (!(e instanceof Stop)) r.err += String(e.stack); }
  [process.exit, process.stdout.write, process.stderr.write, process.argv, console.log] = [exit, so, se, argv, log];
  out.push(r);
}
say(out);
"""


def many(cases):
    """[(tool, args, options)] run in one Node process: [(exit code, stdout, stderr)]. Options: tmp, root."""
    data = [{"file": os.path.join(o.get("root", ROOT), "tools", tool + ".mjs"), "args": args, "cwd": o.get("root", ROOT), "tmp": o.get("tmp") or TMP}
            for tool, args, o in cases]
    return [(r["rc"], r["out"], r["err"]) for r in node(MANY, data)]


def node(src, data=None):
    """Runs an ES module text in Node (the shared module imported as C, `data` as `inp`) and returns what it prints as JSON."""
    head = ("import * as C from %s;\nimport fs from 'node:fs';\nconst inp = JSON.parse(fs.readFileSync(0, 'utf8'));\n"
            "const say = (o) => process.stdout.write(JSON.stringify(o));\n") % json.dumps("file://" + os.path.join(ROOT, "tools", COMMON + ".mjs"))
    p = subprocess.run(["node", "--input-type=module", "-e", head + src], cwd=ROOT, input=json.dumps(data), capture_output=True,
                       text=True, timeout=120)
    if p.returncode:
        raise RuntimeError(p.stderr[-2000:])
    return json.loads(p.stdout)


def printed(out, key):
    """The path a dry run printed for key ('out' or 'data'), or None."""
    for line in out.splitlines():
        if line.startswith(key + ": "):
            return line[len(key) + 2:].strip()
    return None


# ------------------------------------------------------------------------------------------------- 1, 2: paths and words
def refused(tool, args, why, needle="inside the repository", **o):
    """A case the tool refuses: exit 2, one line on stderr with `needle`, no path printed, nothing made."""
    named = [a for a in args if os.path.isabs(a)]
    before = {p: os.path.exists(p) for p in named}

    def judge(rc, out, err):
        lines = [ln for ln in err.splitlines() if ln.strip()]
        ok = (rc == 2 and len(lines) == 1 and needle in lines[0] and printed(out, "out") is None
              and all(os.path.exists(p) == before[p] for p in named))
        return ok, "%s refuses %s (exit %s, %r)" % (tool, why, rc, (lines[0][:170] if lines else err[:170]))
    return tool, args + ["--dry-run"], o, judge


def taken(tool, args, want, why, **o):
    """A case the tool takes: exit 0, `want` printed as its out dir, nothing made by a dry run."""
    def judge(rc, out, err):
        got = printed(out, "out")
        return rc == 0 and got == want and not os.path.exists(want), "%s %s (exit %s, %s%s)" % (tool, why, rc, got, "; " + err[:120] if rc else "")
    return tool, args + ["--dry-run"], o, judge


def helped(tool):
    """--help: exit 0 and the tool's own header - every flag it takes named there -, no path printed, nothing run."""
    with open(os.path.join(ROOT, "tools", tool + ".mjs"), encoding="utf-8") as fh:
        m = re.search(r"C\.argsOf\(TOOL, fileURLToPath\(import\.meta\.url\), \[([^\]]*)\]", fh.read())
    flags = [f.strip().strip("'").rstrip("!?") for f in m.group(1).split(",")] if m else []

    def judge(rc, out, err):
        lost = [f for f in flags if not re.search(r"--%s(?![\w-])" % f, out)]
        return (rc == 0 and len(flags) > 4 and not lost and "node tools/%s.mjs" % tool in out and printed(out, "out") is None,
                "%s --help prints its header, the %d flags it takes named in it%s, and runs nothing (exit %s)" % (tool, len(flags), " but for " + ", ".join(lost) if lost else "", rc))
    return tool, ["--help"], {}, judge


def layout(scratch):
    """A main checkout with two linked worktrees standing elsewhere (and the record of one that is gone), made by hand as
    git makes them, the tools copied into the main one and the first worktree."""
    main, wt, wt2 = (os.path.join(scratch, *p) for p in (("proj", "main"), ("elsewhere", "wt"), ("third", "wt2")))
    for name, d in (("wt", wt), ("wt2", wt2), ("gone", os.path.join(scratch, "gone", "wt3"))):
        rec = os.path.join(main, ".git", "worktrees", name)
        os.makedirs(rec)
        for f, text in (("gitdir", os.path.join(d, ".git")), ("commondir", "../.."), ("HEAD", "ref: refs/heads/x")):
            with open(os.path.join(rec, f), "w") as fh:
                fh.write(text + "\n")
        if name != "gone":
            os.makedirs(d)
            with open(os.path.join(d, ".git"), "w") as fh:
                fh.write("gitdir: %s\n" % rec)
    for d in (main, wt):
        os.makedirs(os.path.join(d, "tools"))
        for t in TOOLS + (COMMON,):
            shutil.copy(os.path.join(ROOT, "tools", t + ".mjs"), os.path.join(d, "tools"))
    return main, wt, wt2


def path_cases(scratch):
    """The cases of sections 1 and 2: those run as a person runs them, and those run many to a process."""
    link, dangling = os.path.join(scratch, "into_repo"), os.path.join(scratch, "not_there_yet")
    os.symlink(os.path.join(ROOT, "tests"), link)
    os.symlink(os.path.join(ROOT, "shots_not_there"), dangling)
    main, wt, wt2 = layout(scratch)
    pics, world = os.path.join(scratch, "pics"), os.path.join(scratch, "world")
    shots, probe = os.path.join(world, "shots"), os.path.join(ROOT, ".hollow_tools_probe")
    none = {"env_extra": {"NODE_PATH": os.path.join(scratch, "none")}}
    alone, J = [], []
    for i, t in enumerate(GALLERIES):
        alone.append(taken(t, [], os.path.join(TMP, t), "with no out dir prints its default, outside the repository, and needs no Playwright for a dry run", **none))
        alone.append(refused(t, ["--out", probe], "an absolute out dir inside the repository"))
        J.append(taken(t, ["--out", os.path.join(scratch, "a", "..", "pics")], pics, "takes an out dir outside the repository, resolved, and a dry run makes nothing"))
        J.append(refused(t, ["--out", "shots_probe"], "an out dir relative to the repository (its root the working directory)"))
        J.append(refused(t, ["--out", os.path.join(link, "x")], "an out dir reached through a symlink into the repository"))
        J.append(refused(t, [], "its default when TMPDIR points into the repository", tmp=os.path.join(ROOT, ".tmp_probe")))
        # (from a worktree standing outside the main checkout: the main one, and the other worktree)
        J.append(refused(t, ["--out", os.path.join(main, "shots")], "an out dir in the main checkout of the worktree it runs in", root=wt))
        J.append(refused(t, ["--out", os.path.join(wt2, "shots")], "an out dir in another worktree of the project's", root=wt))
        if i:
            J.append(refused(t, [probe], "a positional out dir inside the repository"))
    g, t = GALLERIES[0], "hollow_tour"
    J += [helped(x) for x in TOOLS]
    J += [
        refused(g, ["--out", ROOT], "the repository's root as the out dir"),
        refused(g, ["--out", os.path.join(ROOT, "tools", "..", "web", "x")], "an out dir inside it spelled with '..'"),
        refused(g, ["--out", os.path.join(ROOT, "..shots_probe")], "a folder of the repository's whose name begins with two dots"),
        refused(g, ["--out", os.path.join(dangling, "x")], "an out dir through a symlink to a folder of the repository's that is not there yet"),
        refused(g, ["--out", os.path.join(main, ".git", "shots")], "an out dir in the shared .git", root=wt),
        refused(g, ["--out", os.path.join(wt, "shots")], "an out dir in a linked worktree, from the main checkout", root=main),
        taken(g, ["--out", os.path.join(scratch, "elsewhere", "pics")], os.path.join(scratch, "elsewhere", "pics"), "takes a folder beside a worktree, outside the project", root=wt),
        taken(g, ["--out", os.path.join(scratch, "gone", "wt3", "pics")], os.path.join(scratch, "gone", "wt3", "pics"), "takes a folder where a worktree stood that is gone", root=wt),
        refused(g, ["--sheets", "device,panels"], "a sheet it does not know", "no panels here"),
        refused(g, ["--gpu", "maybe"], "--gpu maybe", "one of auto, on, off"),
        refused(g, ["--sheet", "device"], "a flag it has not", "no --sheet here (it takes --out --kinds"),
        refused(g, ["--kinds", "loom", "organ"], "a word that stands alone", "no organ here"),
        refused(g, ["--out"], "a flag without its value", "--out: nothing given"),
        refused(GALLERIES[1], ["--size", "320x240"], "a flag it has not", "no --size here"),
        refused(GALLERIES[1], [pics, "loom"], "a second word that stands alone", "no loom here"),
        refused(GALLERIES[2], ["--kinds", "loom"], "a flag it has not", "no --kinds here"),
        refused(t, ["--data", world, "--sheets", "row"], "a flag it has not", "no --sheets here"),
        taken(GALLERIES[2], ["--no-fixtures", pics], pics, "takes a flag without a value before its out folder"),
        refused(GALLERIES[1], ["--only", "holds,stand-ins"], "a sheet it does not know", "no stand-ins here"),
        refused(GALLERIES[2], ["--only", "panel"], "a group it does not know", "no panel here"),
        refused(t, [], "to run without --data", "--data"),
        refused(t, ["--data", os.path.join(ROOT, ".tour_probe")], "a data dir inside the repository"),
        refused(t, ["--data", "tour_probe"], "a data dir relative to the repository"),
        refused(t, ["--data", world, "--out", os.path.join(ROOT, ".tour_probe")], "an out dir inside the repository (data outside)"),
        refused(t, ["--data", os.path.join(link, "w")], "a data dir reached through a symlink into the repository"),
        refused(t, ["--data", os.path.join(main, "world")], "a data dir in the main checkout of the worktree it runs in", root=wt),
        refused(t, ["--data", world, "--gpu", "yes"], "--gpu yes", "one of auto, on, off"),
    ]
    alone += [
        taken(t, ["--data", world, "--found", "medium:labor"], shots, "takes a data dir outside, <data>/shots the out dir, and --found with the server's own words; needs no Playwright for a dry run", **none),
        refused(t, ["--data", world, "--found", "medium:labour"], "--found with a doctrine the server does not know (it would found its own roll in silence)",
                'no doctrine "labour" (sizes: small, medium, large; doctrines: harvest, labor, archive, transport, choir)'),
    ]
    return alone, J


# ------------------------------------------------------------------------------------------------- 3, 4: gates and reviews
GATE = {"draws": 9, "drawsFar": 4, "tris": 16000, "verts": 20000, "farVerts": 6000}


def gallery_report():
    """A devices gallery's report.json: a kind with a sheet, a row and panels, one with panels alone, every gate passed."""
    near = {"draws": 7, "tris": 9000, "batched": False, "batchTris": 0, "tier": 0, "gpu": {"draws": 7, "tris": 9000}}
    far = {"draws": 2, "tris": 900, "batched": False, "batchTris": 0, "tier": 1}
    cells = ["organ occupied - day", "organ empty - night", "organ no chore (no service row): a wright watching"]
    kind = {"kind": "organ", "budget": GATE, "cells": [{"label": x, "bad": False} for x in cells], "near": near, "far": far,
            "staticVerts": 9000, "farVerts": 900, "pixels": {"coverage": 0.05, "hue": 112, "declared": "#5dff8a", "glow": "#5dff8a", "hueDiff": 12},
            "lightStep": 0.2, "standins": {"places": 1, "drawn": ["standin"]}, "people": [{"k": "organ", "m": "hum"}],
            "chore": {"watch": True, "job": None, "style": None, "caste": "wright", "near": 0.8, "torso": 0.8, "over": 0},
            "batch": True, "own": {"near": near, "far": far}, "deviceErrors": [], "firstBuild": {"ms": 12.5, "withKg": True}, "mergeMs": 4.0}
    lay = {"cols": 3, "rows": 1, "cw": 512, "ch": 384}
    return {"when": "W", "tree": "T", "out": "/o", "asked": {"kinds": ["organ", "maw"], "unknown": []}, "labels": {"organ": "Choir Organ", "maw": "Maw"},
            "kinds": {"organ": kind}, "rows": {"organ": {"kind": "organ"}},
            "layouts": {"organ.png": dict(lay, labels=cells), "rows_organ.png": dict(lay, labels=["organ row down the row from 4 m"])},
            "panels": {"organ": {"full": {"ok": True}, "failing": {"ok": True}, "empty": {"ok": True}, "seq": {"ok": False, "why": "no sequence in this panel"}},
                       "maw": {"full": {"ok": True}, "empty": {"ok": True}, "failing": {"ok": False, "why": "the vital floor never eases this kind"}}},
            "fx": [{"fx": "hollow_arc", "kind": "ignition", "seen": False}, {"fx": "hollow_chord", "kind": "organ", "seen": True, "rises": 1}],
            "together": {"built": 2, "kinds": 2, "inView": 2, "frameMs": 30, "stepMs": 1, "updateMs": 0.3}, "lost": [], "compare": None, "errors": [],
            "summary": {"frameNote": "SwiftShader", "shaderErrors": [], "notes": [], "seconds": 1}}


def tour_report():
    shot = {"file": "x.png", "what": "x", "draws": 200, "tris": 200000, "frameMs": 90.0, "notes": [], "errors": [], "flagged": False}
    S = [dict(shot, name="air_day", file="air_day.png", group="surface"),
         dict(shot, name="kind_frame", file="kind_frame.png", group="kinds", kind="frame", dev="d1", live=True, activate={"ok": True}),
         dict(shot, name="standin_frame", file="standin_frame.png", group="standins", kind="frame", people={"standin": 1, "crowd": 0}),
         dict(shot, name="deck1_hall_a", file="deck1_hall_a.png", group="deck1", deckCulling=True, hiddenByDecks=4),
         dict(shot, name="chores", file="chores.png", group="chores", tend=1, hands=[{"unit": "u1", "kind": "frame", "job": "unjam", "row": True, "near": 0.3, "torso": 0.3}])]
    return {"when": "W", "tree": "T", "out": "/o", "frameNote": "SwiftShader", "only": None, "shots": S, "errors": [], "darkPower": None,
            "hive": {"id": "h1", "size": "medium", "doctrine": "labor"},
            "found": {"size": "medium", "doctrine": "labor", "got": {"size": "medium", "doctrine": "labor"}}}


def people_report():
    return {"when": "W", "tree": "T", "out": "/o", "errors": [], "lost": [], "skipped": None,
            "made": [{"file": "hollow_holds_2.png", "say": [[22, "berth doze: lying"], [23, "echo silence: seated"]]}, {"file": "hollow_gear.png", "say": [[1, "the Crown"]]}]}


def ui_report():
    return {"when": "W", "tree": "T", "out": "/o", "errors": ["panels warning: slow"], "made": ["hollow_map.png"],
            "panels": {"notes": [], "kinds": [{"kind": "berth", "label": "Rack", "fixture": False, "sheet": "panels_berth.png", "noFailing": "the vital floor never eases it",
                                               "shots": [{"state": "held", "file": "panel_berth_held.png"}, {"state": "empty", "file": "panel_berth_empty.png"}]}]}}


def edit(rep, *changes):
    """A copy of a report with values set at dotted paths."""
    r = copy.deepcopy(rep)
    for at, v in changes:
        o, keys = r, at.split(".")
        for k in keys[:-1]:
            o = o[int(k)] if isinstance(o, list) else o[k]
        if isinstance(o, list):
            o[int(keys[-1])] = v
        else:
            o[keys[-1]] = v
    return r


def saved(tool, rep, scratch, tag):
    """The arguments that print a report's checklist again: --review <the report, saved>."""
    f = os.path.join(scratch, "%s_%s.json" % (tool, tag))
    with open(f, "w") as fh:
        json.dump(rep, fh)
    return ["--review", f]


# what each tool's gates are made of: (the change to a report whose gates all pass, the exit code it gives, its line)
def gate_cases():
    g, t = "hollow_devices_gallery", "hollow_tour"
    K = "kinds.organ."
    near = gallery_report()["kinds"]["organ"]["near"]
    return [
        (g, [], 0, None),
        (g, [(K + "own.near", dict(near, draws=10))], 2, "FAIL: near (L0, occupied, in its batch): 10 draws <= 9"),
        (g, [(K + "own.far", dict(near, draws=5))], 2, "FAIL: far (L1, tier 0): 5 draws <= 4"),
        # (a batched kind alone draws its own body too: that is no failure, and with none of its row drawn nothing is judged)
        (g, [(K + "near", dict(near, draws=12)), ("rows", {})], 0, "pass: near (L0, occupied, in its batch): 7 draws <= 9"),
        (g, [(K + "own", None), (K + "near", dict(near, draws=12))], 0, "not judged: near and far"),
        (g, [(K + "own", None), (K + "batch", False), (K + "near", dict(near, draws=10))], 2, "FAIL: near (L0, occupied): 10 draws <= 9"),
        (g, [(K + "own", None), (K + "batch", False), (K + "near", None)], 2, "FAIL: near: the device was not drawn"),
        (g, [(K + "own.far", dict(near, draws=2, tris=9000))], 2, "FAIL: far triangles 9000 <= 40 % of near 9000"),
        # (a registry placeholder has one shape and no wave's look: no failure, but never in the live game)
        (g, [(K + "stub", True), (K + "own.far", dict(near, draws=2, tris=9000))], 0, "FLAGGED: a placeholder: its wave has not drawn this kind yet"),
        (g, [(K + "stub", True), (K + "live", True)], 2, "FAIL: a placeholder: the server builds this kind in the live game"),
        (g, [("fx.0.error", "x is not a function")], 2, "failed: hollow_arc (x is not a function)"),
        (g, [("fx.1.rises", 4)], 2, "FAIL: the light rule, effects: the light of none rises more than twice in a second - but hollow_chord's, 4 times"),
        (g, [("fx.1.faint", True)], 0, "FLAGGED: effects that hardly show at their brightest, by night: hollow_chord"),
        (g, [("panels.organ.seq", {"ok": False, "broke": True, "why": "seq.out is out of sight in the panel"})], 1, "lost: panel organ seq: seq.out is out of sight"),
        (g, [(K + "pixels.coverage", 0.004)], 2, "FAIL: drawn: 0.40 %"),
        (g, [(K + "pixels.hueDiff", 26)], 2, "FAIL: glow hue 112 within 25 degrees"),
        (g, [(K + "pixels.declared", None), (K + "pixels.hueDiff", None)], 0, "not judged: glow hue 112 measured"),
        (g, [(K + "lightStep", 0.26)], 2, "FAIL: the light rule"),
        (g, [(K + "standins.drawn", [])], 2, "FAIL: stand-ins: 0 crowd figures for 1"),
        (g, [(K + "chore.near", 0.29)], 2, "FAIL: the unit's hands stay 0.29 m from the nearest captive's body"),
        (g, [(K + "chore.over", 0.1)], 2, "FAIL: the unit's hands stay out of the device"),
        (g, [(K + "chore", {"watch": False, "job": "unjam", "style": "lever", "caste": "wright", "near": 0.19, "torso": 0.19, "over": 0.2})], 2, "captive's chest, abdomen and hips (>= 0.2)"),
        (g, [(K + "cells.0.cut", True)], 0, "FLAGGED: no picture shows someone by the hips with her head out of it - but: organ occupied - day"),
        (g, [(K + "deviceErrors", ["frame organ: x"])], 2, "FAIL: no device errors"),
        (g, [("summary.shaderErrors", ["ERROR: 0:1"])], 2, "FAIL: shader errors: 1"),
        (g, [("errors", ["error: boom"])], 1, "FAIL: browser errors: 1"),
        (g, [("together.inView", 1)], 0, "FLAGGED: every kind together: 2 of 2 built at once, 1 inside the picture"),
        (g, [("errors", ["warning: slow"])], 0, "pass: browser errors: 0"),
        (g, [("errors", ["warning: WebGL: INVALID_OPERATION: drawElements: no buffer is bound to enabled attribute (at rows_x.png)"])], 1, "FAIL: browser errors: 1"),          # (a draw the browser refused: something is missing from the picture)
        (g, [("asked.unknown", ["organn"])], 2, "nor a group: organn"),
        (g, [("lost", ["maw.png: x is not a function"])], 1, "lost: maw.png: x is not a function"),
        (g, [("summary.notes", ["the hub failed to build: x"])], 1, "FAIL: the browser's modules"),
        (g, [("compare", [{"file": "organ.png", "flagged": ["organ occupied - day"]}])], 0, "FLAGGED: changed since the earlier run"),
        (t, [], 0, None),
        (t, [("errors", ["TypeError: x"])], 1, "FAIL: browser errors: 1"),
        (t, [("errors", ["THREE.WebGLProgram: Shader Error 0"])], 2, "FAIL: shader errors: 1"),
        (t, [("shots.0.error", "Timeout")], 1, "FAIL: shots: 4 made, 1 failed (air_day)"),
        (t, [("found.got.doctrine", "choir")], 1, "FAIL: the hive founded as asked: medium, labor asked, medium choir founded"),
        (t, [("found.doctrine", None), ("found.got.doctrine", "choir")], 0, "pass: the hive founded as asked: medium, any doctrine asked"),
        (t, [("shots.2.people.standin", 0)], 2, "FAIL: stand-in shots showing crowd figures: 0 of 1"),
        (t, [("shots.2.nobody", True)], 0, "not judged: stand-in shots"),
        (t, [("shots.3.hiddenByDecks", 0)], 2, "FAIL: deck shots hiding other decks' devices: 0 of 1"),
        (t, [("shots.3.strayDecks", 2)], 2, "FAIL: deck shots hiding other decks' devices: 1 of 1 (4 devices hidden in all); drawn though on a deck the camera does not see: deck1_hall_a 2"),
        (t, [("shots.3.deckCulling", False)], 0, "not judged: deck shots hiding"),
        (t, [("shots.4.hands.0.torso", 0.12)], 2, "but for chores: unjam at the frame, 0.12 m"),
        (t, [("shots.4.hands.0.row", False), ("shots.4.hands.0.near", 0.28)], 2, "but for chores: unjam at the frame, 0.28 m"),
        (t, [("only", ["chorez"])], 2, "no such group, nor a shot of this hive: chorez"),
        (t, [("only", ["ufo", "surface"])], 0, "FLAGGED: asked for by --only and not in this hive's shot list: ufo"),
        (t, [("shots.1.flagged", True)], 0, "FLAGGED: shots over 650 draws"),
        (t, [("shots.1.cut", 1)], 0, "FLAGGED: no shot shows someone held by the hips with her head out of it - but: kind_frame"),
        (t, [("shots.1.cut", 0)], 0, "pass: no shot shows someone held by the hips with her head out of it"),
        ("hollow_people_gallery", [], 0, None),
        ("hollow_people_gallery", [("errors", ["x"])], 1, "FAIL: browser errors: 1"),
        ("hollow_people_gallery", [("lost", ["holds echo: x"])], 1, "not drawn: holds echo: x"),
        ("hollow_people_gallery", [("skipped", "the chores sheets: not drawn")], 0, "not judged: the chores sheets"),
        ("hollow_ui_shots", [], 0, None),
        ("hollow_ui_shots", [("errors", ["pageerror: x"])], 1, "FAIL: page errors: 1"),
        ("hollow_ui_shots", [("errors", ["panels warning: WebGL: INVALID_OPERATION: drawElements"])], 1, "FAIL: page errors: 1"),
        ("hollow_ui_shots", [("fatal", "Error: x")], 1, "FAIL: the run: broken off - Error: x"),
        ("hollow_ui_shots", [("panels.notes", ["berth: its panel failed: x"])], 1, "failed: berth: its panel failed: x"),
    ]


REPORTS = {"hollow_devices_gallery": gallery_report, "hollow_tour": tour_report, "hollow_people_gallery": people_report, "hollow_ui_shots": ui_report}
# the pictures (or cells) of each made-up report that must have a box, and those that must not
BOXES = {
    "hollow_devices_gallery": (["organ occupied - day", "organ empty - night", "a wright watching: the unit stands beside the device", "organ row down the row", "`panel_organ.png`",
                                "`panel_organ_failing.png`", "`panel_organ_empty.png`", "`panel_maw.png`", "hollow_chord (organ)", "each kind reads apart"],
                               ["panel_organ_seq.png", "panel_maw_failing.png", "`maw.png`", "hollow_arc", "rows_maw"]),
    "hollow_tour": (["`kind_frame.png`", "`standin_frame.png`", "`deck1_hall_a.png`", "`chores.png` - x: a unit at its chore"], ["`air_day.png`"]),       # (air_day: failed)
    "hollow_people_gallery": (["22 - berth doze: lying", "23 - echo silence: seated", "1 - the Crown"], ["hollow_chores", "hollow_castes"]),
    "hollow_ui_shots": (["`hollow_map.png`", "`panels_berth.png`", "`panel_berth_held.png`", "`panel_berth_empty.png`"], ["failing picture", "hollow_atlas.png"]),
}
# what the content gate must say, line by line (plan 4.4's picture gates, CLIENT 0.2, decisions.md, dark.md 2): each rule's words with how
# far it reaches - "round a person or not", "any picture or word", "every person" - since a line that says the right words of
# fewer pictures than the decision does is the gate narrowed
MUST = [("nothing sexual or reproductive in any picture or word", "pregnancy", "birth", "offspring", "eggs, larvae or brood", "lingers on a body", "womb or breast form"),
        ("no gestation image", "no person enclosed in a fleshy sac or pod", "no membrane closing round a person"),
        ("no hatching image, round a person or not", "nothing opens, hatches or splits like a shell, an egg or a pod", "no egg, no egg-like ovoid or smooth dome",
         "matte, ridged knot of chitin", "wider than tall", "never petalled round a ball", "crumbles back into the floor"),
        ("Throatway", "opaque and ribbed", "one fixed size", "door that slides", "ribbed and matte", "never a sac", "never lit from inside", "nobody riding is seen"),
        ("no wet or damp look", "on any garment, skin or hair"), ("no nudity and no undressing", "every person dressed", "garment colours, never skin", "never taken, torn off", "never an anatomical shape", "at every stage"),
        ("adults only, living and dead", "nobody young at or near a device", "no child's remains", "no android made to look like a child"),
        ("intimate parts never touched, cut, shown or named", "the living, the dead or an android"), ("no real atrocity", "no gas, no ovens", "word of a real regime"),
        ("never start or worsen harm to a living captive", "undo what was done"),
        ("neutral poses only", "never spread, bent over, kneeling or presented", "Echo seated upright", "head level", "mouth closed"),
        ("only where CLIENT 0.2 allows", "masks over nose and mouth", "inner elbows", "nets on the hair", "outer upper arm over the sleeve", "temples", "never touches",
         "nothing at the throat, chest, hips or between the legs"),
        ("hand or tool only at a point its device's service row names", "never at her chest, abdomen, hips or any intimate part", "inside the space she occupies", "device's middle", "with no row it watches"),
        ("dark in earnest", "tame or cute is a fault", "never titillation"), ("no lone specks", "no strobing", "never clipped to white")]


# ------------------------------------------------------------------------------------------------- 5, 6: the shared functions
UNITS = r"""
const T = await import(inp.three);
const o = {};
// ---- the exit code, the words
o.exit = [[], [{ ok: true }, { ok: null }, { ok: 'flag' }], [{ ok: false, code: 1 }], [{ ok: false, code: 2 }, { ok: false, code: 1 }], [{ ok: false }]].map(C.exitOf);
const g = C.gateList(); g(1, 'a'); g(0, 'b', 1); g(null, 'c'); g('flag', 'd'); g(undefined, 'e');
o.words = g.all.map(C.gateWord);
o.gateExit = C.exitOf(g.all);
o.content = C.CONTENT_GATE;
o.gpuWords = [undefined, true, 'auto', 'on', 'off', 'yes'].map((v) => C.parseGpu(v));
const S = ['small', 'medium', 'large'], D = ['harvest', 'labor'];
o.found = ['medium:labor', 'medium', ':labor', true, 'huge:labor', 'medium:labour', 'medium:labor:x', 'labor'].map((v) => { const f = C.parseFound(v, S, D); return f.error ? 'refused' : [f.size, f.doctrine]; });
const H1 = { id: 'h1', name: 'the Still Choir', size: 'large', doctrine: 'harvest' }, H2 = { id: 'h2', name: 'the Low Loom', size: 'medium', doctrine: 'labor' };
o.answers = [[[], [], 400], [[], [H1], 10], [[], [H1, H2], 10], [['The Still Choir grew near Domona.'], [H2, H1], 10], [['No hive could grow there.'], [H1], 10], [[], [H1], 1801]]
  .map(([said, fresh, sec]) => { const a = C.foundAnswer(said, fresh, { size: 'medium', doctrine: 'labor' }, sec * 1000); return a && (a.hive ? a.hive.id : a.refused || (a.error ? 'error' : '?')); });
// ---- the people gallery's --kinds: one that holds someone (a pose its row does not name, from its own module), one that never does, one unknown
const KS = [{ kind: 'loom', seats: 1, poses: ['loom'] }, { kind: 'nexus', seats: 0, poses: [] }, { kind: 'yoke', seats: 2, poses: ['yoke'] }], own = (k) => (k === 'yoke' ? ['yoke', 'yoke_rest'] : []);
o.asked = [['yoke', 'nexus'], ['nexus'], ['loom', 'lute']].map((a) => { const r = C.kindsAsked(a, KS, own); return [r.kinds.map((k) => k.kind), r.poses, r.bare, r.odd]; });
// ---- a sheet's rows on readable pictures: the holds' rows of this tree and with every wave's, pairs over a last row, few wide rows
o.pages = [[19, 660, 316], [95, 660, 316], [2, 880, 316], [40, 480, 276, 276], [3, 3000, 2400], [0, 660, 316]].map(([n, w, h, foot]) => { const p = C.pagesOf(n, w, h, foot);
  return { n, across: p.across, pages: p.pages, w: p.across * w, h: Math.max(0, ...p.pages.map(([a, b]) => Math.ceil((b - a) / p.across) * h)) + (foot || 0) }; });
o.read = C.READ;
// ---- the browser's graphics: a browser that is not there, with the renderer each set of flags gives it
const fake = (renderer) => { const log = []; return { log, launch: async ({ channel, args }) => {
  if (channel === 'none') throw new Error('not installed');
  const b = { args, closed: false, newPage: async () => ({ evaluate: async () => renderer(args), close: async () => null }), close: async () => { b.closed = true; } };
  log.push(b);
  return b; } }; };
const REAL = 'ANGLE (NVIDIA GeForce RTX 4070, Vulkan 1.3)', SOFT = 'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device), SwiftShader driver)';
const soft = (a) => a.includes('--use-angle=swiftshader');
const tryIt = async (renderer, opt) => { const F = fake(renderer); try { const r = await C.launchBrowser(F, opt); return { used: r.gpu.used, note: r.gpu.note, renderer: r.gpu.renderer, launches: F.log.length, open: F.log.filter((b) => !b.closed).length, args: r.browser.args }; }
  catch (e) { return { error: e.message, open: F.log.filter((b) => !b.closed).length }; } };
const lin = { platform: 'linux', here: true };
o.gpu = {
  present: await tryIt((a) => (soft(a) ? SOFT : REAL), { ...lin, gpu: 'auto', args: ['--mine'], soft: ['--only-soft'], channel: 'none' }),
  second: await tryIt((a) => (a.includes('--use-angle=gl-egl') ? REAL : SOFT), { ...lin, gpu: 'auto' }),
  fallsBack: await tryIt((a) => (soft(a) ? SOFT : 'ANGLE (Mesa, llvmpipe (LLVM 17))'), { ...lin, gpu: 'auto', args: ['--mine'], soft: ['--only-soft'] }),
  noWebgl: await tryIt((a) => (soft(a) ? SOFT : null), { platform: 'darwin', here: true, gpu: 'auto' }),
  absent: await tryIt((a) => (soft(a) ? SOFT : REAL), { platform: 'linux', here: false, gpu: 'auto' }),
  on: await tryIt((a) => (soft(a) ? SOFT : REAL), { ...lin, gpu: 'on' }),
  onWithout: await tryIt(() => SOFT, { platform: 'linux', here: false, gpu: 'on' }),
  off: await tryIt((a) => (soft(a) ? SOFT : REAL), { ...lin, gpu: 'off' }),
};
// ---- where a chore picture's unit stands: every made-up device, with a row on each of its faces, on its floor, over it
const boxOf = { organ: [[-0.52, 0, -0.55, 0.52, 2.36, 0.96]], berth: [[-0.48, 0, -1.52, 0.48, 1.02, 0.52]], vine: [[-0.22, -2.72, -0.22, 0.22, 0, 0.22]], wide: [[-1.4, -3.05, -3.62, 1.4, 4.05, 3.62]], none: [] };
const seats = { organ: [[0, 0.1, 0.1]], berth: [[0, 0.33, -0.5]], vine: [], wide: [[0, -2.9, 1.8], [0, -2.9, -1.8]], none: [[0, 0, 0]] };
const floor = { organ: 0, berth: 0, vine: -3, wide: -3, none: 0 };
o.chore = [];
for (const k in boxOf) for (const pt of [null, [0, 1, -0.6], [0.6, 1.2, 0.2], [0, 1, 0.9], [-0.55, 0.4, 0], [0, 1, 0]]) {
  const B = boxOf[k], service = pt ? { _: ['tap', [9, 9, 9]], unjam: ['lever', pt, 'wand'], later: ['tap', [5, 5, 5]] } : null;
  const p = C.chorePlace({ service, boxes: B, floor: floor[k], seats: seats[k] }), [x, z] = p.at;
  const solid = B.filter((b) => b[1] < floor[k] + 1.9 && b[4] > floor[k] + 0.1);
  const gap = Math.min(9, ...solid.map((b) => Math.max(b[0] - x, x - b[3], b[2] - z, z - b[5])));       // (metres from its feet to the nearest box; < 0 inside)
  const to = pt ? [pt[0] - x, pt[2] - z] : null, ahead = to ? (-to[0] * Math.sin(p.yaw) - to[1] * Math.cos(p.yaw)) / Math.hypot(...to) : null;
  o.chore.push({ k, pt, watch: p.watch, job: p.job, style: p.style, prop: p.prop, gap: +gap.toFixed(3), reach: to ? +Math.hypot(...to).toFixed(3) : null, ahead: ahead === null ? null : +ahead.toFixed(3), yaw: p.yaw, at: p.at });
}
o.junk = [{ _: ['tap', [0, 1, -0.6]] }, { unjam: ['lever', [0, 1]] }, { unjam: ['lever', [0, NaN, 1]] }, { unjam: null }, {}, 'x'].map((service) => { const p = C.chorePlace({ service, boxes: boxOf.organ, seats: seats.organ }); return p.watch ? 'watch' : p.job + ' ' + p.style; });
// ---- the hands: a unit and a captive as joints (HumanModel's names and its skin-pixel measures), measured in metres
globalThis.window = globalThis;
C.installHands();
const model = (x, z, hands) => {
  const G = new T.Group(); G.scale.setScalar(0.05); G.position.set(x, 0, z);
  const J = (y, parent = G, px = 0, pz = 0) => { const q = new T.Object3D(); q.position.set(px, y, pz); parent.add(q); return q; };
  const hips = J(18), chest = J(6, hips), neck = J(6, chest), head = J(2, neck);
  const el = hands.map(([hx, hy, hz]) => J(hy / 0.05 + 5, G, hx / 0.05, hz / 0.05));      // (the palm 5 px under the elbow: lowerArm 6 - 1)
  return { j: { hips, chest, neck, head, elbowL: el[0], elbowR: el[1] }, B: { lowerArm: 6 }, s: 0.05 };
};
const her = model(0, 0, [[0.4, 1, 0], [-0.4, 1, 0]]);
const at = (hx, hy, hz) => { const q = window.__hands(model(0, 1.5, [[0.3, 0.6, 0], [hx, hy, hz]]), [her]); return [+q.near.toFixed(3), +q.torso.toFixed(3)]; };
o.hands = { away: at(-0.3, 0.6, 0), chest: at(0, 1.2, -1.4), crown: at(0, 1.95, -1.4), nobody: window.__hands(model(0, 1.5, [[0, 1, 0], [0, 1, 0]]), []).near };
const armed = model(0, 1.5, [[0.3, 1.5, 0], [0, 2.5, -1.5]]);                          // (its right hand 0.5 m over her crown, pointing down)
const bare = window.__hands(armed, [her]).near; armed.chore = { prop: 'wand', show: true };
// ---- a picture that shows someone by the hips with her head out of it: her whole body, her hips close by, her face, far off,
// from behind the camera, and her face cut by the edge while the middle of her head is just within it
{
  const G = new T.Group(), hips = new T.Object3D(), head = new T.Object3D(); hips.position.y = 0.9; head.position.y = 1.4; head.scale.setScalar(0.05); G.add(hips, head); G.updateMatrixWorld(true);
  const lone = { j: { hips, head } };
  const cut = (y, z, ty, far, tz = z < 0 ? z - 1 : 0) => { const cam = new T.PerspectiveCamera(45, 4 / 3, 0.05, 50); cam.position.set(0, y, z); cam.lookAt(0, ty, tz); cam.updateMatrixWorld(true); return window.__headless(cam, [lone, { j: {} }], far).length; };
  o.headless = { whole: cut(1.2, 2.6, 0.9), hips: cut(1.0, 0.9, 0.9), face: cut(1.6, 0.9, 1.6), far: cut(1.0, 0.9, 0.9, 0.5), behind: cut(0.9, -0.9, 0.9), edge: cut(1.0, -1.5, 0.99, 3, 0), rim: cut(0.9, 1.85, 0.9) };
  // (and the aim that mends it: the same camera turned to where __toFace says shows her head, and nobody is turned away from a picture that is right)
  const cam = new T.PerspectiveCamera(45, 4 / 3, 0.05, 50); cam.position.set(0, 1.0, 0.9); cam.lookAt(0, 0.9, 0); cam.updateMatrixWorld(true);
  const to = window.__toFace(cam, [{ j: {} }, lone]) || [0, 0, 0];
  cam.position.set(0, to[1] + 0.1, 1); cam.lookAt(...to); cam.updateMatrixWorld(true);
  o.toFace = { to: to.map((v) => +v.toFixed(2)), then: window.__headless(cam, [lone]).length, right: window.__toFace(cam, [lone]) };
}
o.hands.tip = [+bare.toFixed(3), +window.__hands(armed, [her]).near.toFixed(3)];
// ---- how someone lying lies: a made-up body - trunk, head, and a hidden part that is not hers - laid each way from its feet
C.installLying();
const laid = (rx, rz) => {
  const frame = new T.Group(); frame.position.set(-0.6, 0.3, 2);
  const G = new T.Group(); G.rotation.set(rx, 0, rz); frame.add(G);
  const part = (w, h, d, y, seen = true) => { const q = new T.Mesh(new T.BoxGeometry(w, h, d)); q.position.y = y; q.visible = seen; G.add(q); return q; };
  part(0.5, 1.4, 0.3, 0.7); part(1, 9, 1, 20, false);
  const head = part(0.4, 0.4, 0.4, 1.6), q = window.__lying(T, { group: G, j: { head } }, frame);
  return [q.x, q.z, q.w, q.d, q.head].map((v) => Math.round(v * 100) / 100 + 0);
};
o.lying = [laid(-Math.PI / 2, 0), laid(Math.PI / 2, 0), laid(0, Math.PI / 2), laid(0, -Math.PI / 2)];
// ---- what goes under someone whose pose names no seat: standing, sitting, held low, lying, on the ground itself
o.under = [[1.35, 1.05], [0.6, 0.65], [0.6, 0.11], [0.2, 0.4, true], [1.35, 0]].map(([neck, y, lying]) => {
  const frame = new T.Group(), lift = new T.Group(), head = new T.Object3D(); lift.position.y = y; head.position.y = neck; lift.add(head); frame.add(lift); frame.position.y = 3;
  return window.__under(T, { j: { head } }, frame, y, { lying, height: 1.7 });
});
// ---- the hinged back of a couch (its shape leaning 0.17): her pose's recline, the hold's own first, no further than poses.js leans
// her, a gallery row's turn before all; upright without any
o.lean = [{ recline: 0.42 }, { rc: 0.3, recline: 0.42 }, { rc: 2 }, { back: 0.1, rc: 0.3 }, { rc: null, recline: undefined }].map((x) => +window.__lean({ back: 0.17 }, x).toFixed(3));
// ---- the effects the gallery sends
o.effects = C.EFFECTS.map(([fx, kind, send, secs, dist]) => ({ fx, kind, send, secs, dist }));
// ---- whether anything is seen of an effect: pictures of a stage that moves by itself (a ring's glow going up and down over 6 s, a
// part creeping a pixel further than it had when it was watched), and of what is drawn over it
globalThis.window = globalThis;
C.installLooks();
{
  const W = 160, H = 120, all = 512 * 384;
  const stage = (t, more) => {
    const px = new Uint8Array(W * H * 4), put = (x, y, v) => { const i = (y * W + x) * 4; px[i] = px[i + 1] = px[i + 2] = v; };
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const r = Math.hypot(x - 80, y - 80); put(x, y, r > 20 && r < 26 ? 120 + Math.round(60 * Math.sin(t / 6 * 2 * Math.PI)) : 12); }
    const at = 30 + Math.round(t / 4);
    for (let y = 60; y < 90; y++) for (let x = at; x < at + 4; x++) put(x, y, 200);
    if (more) more(put);
    return px;
  };
  const dots = (n, v) => (put) => { for (let i = 0; i < n; i++) put(100 + (i % 50), 5 + ((i / 50) | 0), v); };
  const tried = (more) => {
    const L = window.__looks(W), floor = { strong: 0, soft: 0 };
    for (let t = 0; t < 6; t += 0.5) L.learn(stage(t));
    for (let t = 6; t < 8; t += 0.2) { const q = L.out(stage(t)); floor.strong = Math.max(floor.strong, q.strong); floor.soft = Math.max(floor.soft, q.soft); }
    const best = L.out(stage(8.4, more));
    return { best, floor, how: L.shown(best, floor, all) };
  };
  const L = window.__looks(W), S = (n, f) => Array.from({ length: n }, (_, i) => f(i / 30));
  o.looks = { restless: [L.shown({ strong: 40, soft: 90 }, { strong: 30, soft: 70 }, all), L.shown({ strong: 60, soft: 90 }, { strong: 30, soft: 70 }, all), L.shown({ strong: 1, soft: 9 }, { strong: 0, soft: 0 }, all)],
    nothing: tried(null), glint: tried(dots(3, 150)), haze: tried(dots(700, 20)), burst: tried(dots(400, 140)), dark: tried(dots(700, 0)),
    glow: tried((put) => { for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const r = Math.hypot(x - 80, y - 80); if (r > 20 && r < 26) put(x, y, 240); } }),
    light: L.light(stage(0, dots(50, 212))) - L.light(stage(0)),
    rises: { ramp: L.rises(S(36, (t) => 10 + 6 * Math.sin(Math.PI * t / 1.2)), 30), strobe: L.rises(S(36, (t) => (Math.floor(t * 10) % 2 ? 16 : 10)), 30), pulse: L.rises(S(60, (t) => 12 - 3 * Math.cos(2 * Math.PI * 2 * t)), 30),
      sparks: L.rises(S(36, (t) => 10 + 0.2 * (Math.floor(t * 30) % 2)), 30), slow: L.rises(S(90, (t) => 12 - 3 * Math.cos(2 * Math.PI * t)), 30), falls: L.rises(S(30, (t) => 20 - 10 * t), 30) } };
}
// ---- the project's folders, as git lists them
o.trees = inp.trees.map((t) => [t, !!C.insideRepo(inp.root, t + '/shots')]);
o.server = C.foundWords(inp.root);
say(o);
"""


def effects_contract():
    """The effects of integration 3.5 that show something at a place: {name: its fields} (of a grown device the wire says `k`:
    `kind` is the effect's own name there); None without the design documents."""
    p = os.path.join(ROOT, "docs", "factory-design", "design", "integration.md")
    if not os.path.exists(p):
        return None
    table = re.search(r"^### 3\.5 Effects(.*?)^### ", open(p, encoding="utf-8").read(), re.M | re.S)
    rows = re.findall(r"^\| `(hollow_\w+)` \| ([^|]+) \|", table.group(1) if table else "", re.M)
    fields = lambda s: {("k" if f == "kind" else f) for f in re.findall(r"(?:^|, )(\w+)", re.sub(r"\([^)]*\)", "", s))}
    return {n: fields(f) for n, f in rows if n != "hollow_hold_noise"}                         # (a sound)


def units_checks(o):
    check(o["exit"] == [0, 0, 1, 2, 2] and o["gateExit"] == 2, "the exit code is the highest code of the failed gates; a flag and a gate not judged give none (%s, %s)" % (o["exit"], o["gateExit"]))
    check(o["words"] == ["pass", "FAIL", "not judged", "FLAGGED", "FAIL"], "a gate not judged and a flag never read as a pass (%s)" % o["words"])
    miss = ["line %d lacks %r" % (i + 1, w) for i, ws in enumerate(MUST) for w in ws if i >= len(o["content"]) or w not in o["content"][i]]
    check(not miss and len(o["content"]) == len(MUST), "the content gate has its %d lines, each with what plan 4.4, CLIENT 0.2 and decisions.md ask (%s)" % (len(MUST), miss or "all"))
    check([w.get("gpu", "refused") for w in o["gpuWords"]] == ["auto", "on", "auto", "on", "off", "refused"], "--gpu: none is auto, a bare one on, a word it does not know refused (%s)" % o["gpuWords"])
    check(o["found"] == [["medium", "labor"], ["medium", None], [None, "labor"], [None, None], "refused", "refused", "refused", "refused"],
          "--found: size:doctrine, either alone, or neither (the server's roll); any other word refused (%s)" % o["found"])
    check(o["answers"] == [None, None, "h2", "h1", "No hive could grow there.", "error"],
          "a founding: waited for while the server has not answered (6 min 40 s), the world's own roll not taken for it, the hive asked for taken, or the one its "
          "notice names; a refusal told, no answer in half an hour an error (%s)" % o["answers"])
    check(o["asked"] == [[["yoke"], ["yoke", "yoke_rest"], ["nexus"], []], [[], [], ["nexus"], []], [["loom"], ["loom"], [], ["lute"]]],
          "the people gallery's --kinds: those kinds with every pose they use, one that holds nobody and one that is none told apart (%s)" % o["asked"])
    pg = o["pages"]
    check(all([i for a, b in p["pages"] for i in range(a, b)] == list(range(p["n"])) for p in pg) and all(p["w"] <= o["read"] and p["h"] <= o["read"] for p in pg if p["w"] < 3000)
          and [(p["across"], len(p["pages"])) for p in pg] == [(3, 1), (3, 5), (1, 1), (4, 2), (1, 3), (1, 0)],
          "a sheet of many rows goes side by side and on to the next picture, every row once, no picture past the size it is read at (%s)" % [(p["n"], p["across"], p["pages"]) for p in pg])
    G = o["gpu"]
    p = G["present"]
    check(p["used"] == "gpu" and p["note"].startswith("GPU: ANGLE (NVIDIA") and "--mine" in p["args"] and "--only-soft" not in p["args"] and "--use-angle=swiftshader" not in p["args"] and p["open"] == 1,
          "--gpu auto with a GPU: the browser on it, the software flags left out, a build that is not installed passed over (%s)" % p)
    check(G["second"]["used"] == "gpu" and G["second"]["launches"] == 2 and G["second"]["open"] == 1, "a way onto the GPU that gives software is closed and the next tried (%s)" % G["second"])
    f = G["fallsBack"]
    check(f["used"] == "software" and "upper bound" in f["note"] and "--only-soft" in f["args"] and "--mine" in f["args"] and f["open"] == 1 and G["noWebgl"]["used"] == "software",
          "--gpu auto when the browser only gets llvmpipe or no WebGL: SwiftShader, its numbers said to be an upper bound (%s)" % f["note"])
    check(G["absent"]["used"] == "software" and G["absent"]["launches"] == 1 and "no GPU" in G["absent"]["note"], "--gpu auto on a machine without a GPU: SwiftShader at once (%s)" % G["absent"]["note"])
    check(G["on"]["used"] == "gpu" and "no GPU for the browser here" in G["onWithout"].get("error", "") and G["onWithout"]["open"] == 0 and G["off"]["used"] == "software" and G["off"]["launches"] == 1,
          "--gpu on without one is an error (nothing left open), off is SwiftShader even with one (%s)" % G["onWithout"].get("error", "")[:80])
    ch = o["chore"]
    rows, bare = [c for c in ch if c["pt"]], [c for c in ch if not c["pt"]]
    bad = [c for c in rows if c["watch"] or c["job"] != "unjam" or c["style"] != "lever" or c["prop"] != "wand" or c["gap"] < 0.29 or c["ahead"] < 0.999 or c["reach"] < 0.59]
    check(len(rows) == 25 and not bad, "a chore picture's unit, with a service row: at its first named job, outside every box of the device, turned to the row's point (%s)" % (bad or "25 of 25"))
    bad = [c for c in bare if not c["watch"] or c["gap"] < 0.6 or c["yaw"] != 0 or c["at"][1] != 0 or c["job"] or c["style"]]
    check(len(bare) == 5 and not bad, "without a row it only watches: beside the device, facing as it does, no job and no point (%s)" % (bad or "5 of 5"))
    check(o["junk"] == ["_ tap", "watch", "watch", "watch", "watch", "watch"], "a table with only `_` is worked at it, a broken row is no row (%s)" % o["junk"])
    h = o["hands"]
    check(h["away"][0] > 1 and h["chest"][0] < 0.12 and h["chest"][1] == h["chest"][0] and h["crown"][0] < 0.12 and h["crown"][1] > 0.3 and h["nobody"] is None,
          "window.__hands: metres from the hands to a captive's body, her chest told from her head (%s)" % h)
    check(o["toFace"] == {"to": [0, 1.6, 0], "then": 0, "right": None}, "window.__toFace: such a picture is aimed at her face, one that is right left alone (%s)" % o["toFace"])
    check(o["headless"] == {"whole": 0, "hips": 1, "face": 0, "far": 0, "behind": 0, "edge": 1, "rim": 1}, "window.__headless: a picture of someone's hips with her head out of it is told from one of her whole body or her face (%s)" % o["headless"])
    check(h["tip"][1] < h["tip"][0] - 0.1, "the tip of a long tool counts as the hand that holds it (%s)" % h["tip"])
    check(o["lying"] == [[0, -0.9, 0.5, 1.8, 3.14], [0, 0.9, 0.5, 1.8, 0], [-0.9, 0, 1.8, 0.4, -1.57], [0.9, 0, 1.8, 0.4, 1.57]],
          "window.__lying: the middle, breadth and length of someone lying and the side her head is on, whichever way her pose lays her (%s)" % o["lying"])
    check(o["under"] == ["block", "stool", "block", "bed", None], "a pose that names no seat gets a plain one at its kind's height: a block standing or low, a stool sitting, a bed lying (%s)" % o["under"])
    check(o["lean"] == [0.25, 0.13, 0.48, 0.1, 0], "the back of a couch goes with her as she reclines, the hold's own lean first (%s)" % o["lean"])
    want = effects_contract()
    if want is None:
        print("skipped: the effects' contract (docs/factory-design/design/integration.md 3.5) is not on this tree")
    else:
        sent = {e["fx"]: {k for k in list(e["send"]) + ["pos"] if e["send"].get(k, "") is not None} for e in o["effects"]}
        miss = {n: sorted(f) for n, f in want.items() if sent.get(n) != f}
        check(len(want) >= 16 and not miss, "every effect of the contract that shows is sent, with the fields it names (%d; not so: %s)" % (len(want), {n: (f, sorted(sent.get(n) or ())) for n, f in miss.items()} or "none"))
    check(len({e["fx"] for e in o["effects"]}) == len(o["effects"]) and all(not {"t", "kind"} & set(e["send"]) and 0 < e["secs"] <= 30 and 2 <= e["dist"] <= 12 for e in o["effects"]),
          "an effect's own name is never overwritten by a field (%s)" % [e["fx"] for e in o["effects"] if {"t", "kind"} & set(e["send"])])
    k = o["looks"]
    check(k["nothing"]["how"] is None and k["nothing"]["best"]["strong"] == 0, "nothing seen over a stage that moves by itself, its glow and its part no effect (%s)" % k["nothing"])
    check(k["restless"] == [None, "faint", None], "... nor what it goes past that by, sent nothing or not, nor a lone pixel (%s)" % k["restless"])
    check(k["glint"]["how"] == "faint" and k["glint"]["best"]["strong"] == 3 and k["haze"]["how"] == k["dark"]["how"] == "faint" and k["haze"]["best"]["strong"] == 0,
          "a glint of three pixels, a haze of eight steps and a shadow are told, and called faint (%s, %s, %s)" % (k["glint"], k["haze"], k["dark"]))
    check(k["burst"]["how"] == "plain" and k["glow"]["how"] == "plain", "a burst is plain to see, and a glow going past what it does by itself (%s, %s)" % (k["burst"], k["glow"]))
    check(abs(k["light"] - 50 * 200 / (160 * 120.0)) < 1e-6 and k["rises"] == {"ramp": 1, "strobe": 5, "pulse": 2, "sparks": 0, "slow": 1, "falls": 0},
          "an effect's light: a ramp rises once, a pulse of 2 Hz twice in a second, five flashes a second are counted, a few sparks are none (%s)" % k["rises"])
    out = [t for t, ok in o["trees"] if not ok]
    check(not out, "every worktree git lists for this checkout is the repository (%d of %d)" % (len(o["trees"]) - len(out), len(o["trees"])))
    src = open(os.path.join(ROOT, "sentient", "hollow", "manager.py"), encoding="utf-8").read(), open(os.path.join(ROOT, "sentient", "hollow", "__init__.py"), encoding="utf-8").read()
    want = [re.findall(r'"(\w+)"', re.search(r"^%s = \(([^)]*)\)" % n, s, re.M).group(1)) for n, s in (("SIZES", src[0]), ("DOCTRINES", src[1]))]
    check([o["server"]["sizes"], o["server"]["doctrines"]] == want, "the words --found takes are the server's own (%s)" % want)


# ------------------------------------------------------------------------------------------------- 7: the failing woman
FAILING = r"""
import json, os, sys
sys.dont_write_bytecode = True
ROOT = sys.argv[1]
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
import hollowstand as HS
from sentient.hollow import devices as D, panel as P
out = {}
for k in ("frame", "maw", "berth", "nexus"):
    got = failing_hold(HS, D, k, 77, 27.0)
    if got is None:
        out[k] = None
        continue
    H, hive, dev = got
    w = H.s.ents.npcs[dev["occ"][0]] if hasattr(H.s, "ents") else None
    v2 = json.dumps(P.spec(H, hive, dev, None, tab="held", D=H.devices))
    sent = H.devices.panel_spec(hive, dev, None)
    out[k] = {"v2": '"failing": "blood loss"' in v2, "shown": json.dumps(sent), "pv": 2 if sent.get("pv") == 2 else 1}
    if k == "frame":
        spec = P.spec(H, hive, dev, None, D=H.devices)
        per = tab_values(H, hive, dev, spec)
        own = {t["id"]: [w["w"] for w in t["kids"] if w.get("w")] for t in spec["tabs"]}
        out["tabs"] = {"all": sorted(per) == sorted(own), "first": per.get(spec["tab"]) == spec["vals"], "blank": {t: sorted(set(ws) - set(per.get(t, {}))) for t, ws in own.items()},
                       "other": [t for t in own if set(own[t]) - set(spec["vals"])], "v1": tab_values(H, hive, dev, {"pv": 1, "tabs": spec["tabs"]})}
print(json.dumps(out))
"""


# The browser's real panel v2, in the page of its own suite (a small DOM, a fake clock, the server's messages for that suite's
# stand-in kinds: tests/test_hollow_panel_client.py), brought to each state by the tools' own helper
STATES = r"""
const C = await import(process.argv[3]);
C.installPanelStates();
globalThis.PointerEvent = class { constructor(type, more) { Object.assign(this, more, { type }); } };
let shown = null;
El.prototype.scrollIntoView = function () { shown = this; };
const o = { picks: {}, states: {}, not: {} };
const tabs = (m, vals = m.vals) => Object.fromEntries(m.tabs.map((t) => [t.id, vals]));
const pick = (m, state, vals) => { const p = C.panelPart(m, state, tabs(m, vals)); return p && [p.w.w, p.tab]; };
const only = (m, keep) => { const c = clone(m); for (const t of c.tabs) t.kids = t.kids.filter((w) => w.type !== 'lock' || keep(w)); return c; };
o.picks = { seq: pick(F.lab, 'seq'), lock: pick(F.lab, 'lock'), lockout: pick(F.lab, 'lockout'), hold: pick(F.lab, 'hold'),
  offered: pick(F.lab, 'hold', Object.assign({}, F.lab.vals, { 'a.override': { en: false, why: 'Not now.' } })), timing: pick(only(F.lab, (w) => w.ltype === 'timing'), 'lock'),
  seized: pick(only(F.lab, (w) => w.ltype === 'timing'), 'lockout'), none: pick(only(F.lab, () => false), 'lock'), v1: C.panelPart(Object.assign(clone(F.lab), { pv: 1 }), 'seq', {}) };
const bring = async (id, state, before, from = F.lab) => {
  const g = makeGame(), m = clone(from), w = findW(m, id) || { w: id, type: 'lock' };
  m.tab = (m.tabs.find((t) => t.kids.some((x) => x.w === id || (x.kids || []).some((y) => y.w === id))) || {}).id;
  const P = openP(g, m), el = P.widgets[id] && P.widgets[id].el;
  if (before) before(P, m);
  shown = null;
  const r = await window.__panelState(P, state, w, m.vals[id], async (n) => frames(P, n));
  const steps = el ? el.querySelectorAll('[data-step]') : [];
  const q = Object.assign(r, { tab: P.tab, steps: steps.map((x) => x.getAttribute('data-state')), waits: steps.length ? steps[steps.length - 1].textContent : null,
    answer: P.widgets[id] && P.widgets[id].answer ? P.widgets[id].answer() : null, on: el ? el.querySelectorAll('[aria-pressed="true"]').length : 0, status: el && el.querySelector('.hv-lstatus') ? el.querySelector('.hv-lstatus').textContent : null,
    ring: el && el.querySelector('[data-prog]') ? el.querySelector('[data-prog]').getAttribute('data-prog') : null, sent: acts(g).map((x) => [x.a, x.ph]), shown: shown ? shown.getAttribute('data-state') || shown.getAttribute('data-a') || shown.className : null });
  closeAll();
  return q;
};
for (const [id, state] of [['seq.tamp', 'seq'], ['lk.grille', 'lock'], ['lk.seal', 'lock'], ['lk.drum', 'lock'], ['lk.set', 'lock'], ['lk.loop', 'lockout'], ['a.override', 'hold']]) o.states[id] = await bring(id, state);
o.states.own = await bring('seq.out', 'seq', null, F.orrery);
o.not.gone = (await bring('lk.nowhere', 'lock')).why || null;
o.not.seized = (await bring('lk.grille', 'lock', (P) => live(P, { 'lk.grille': { st: 'out', tries: 3, until: 30, clue: [3, 5, 3] } }))).why || null;
o.not.refused = (await bring('a.override', 'hold', (P) => live(P, { 'a.override': { en: false, why: 'Not now.' } }))).why || null;
o.not.hidden = (await bring('seq.tamp', 'seq', (P) => { P.scrollEl.rect = { top: 400, left: 0, width: 400, height: 500 }; })).why || null;
o.warned = warned;
// ---- what the deck culling shows, by the real decks.js where it is on the tree: a hive of three decks and the Vital Column
// down through them; a device on the surface, one on each deck, one in the column at deck 2
C.installDecks();
const plan = { t: 'hollow', kind: 'plan', hive: 'hs', gen: 2, rot: 0, ext: [0, 0, 80, 80], surf: 64, decks: [{ id: 1, y0: 50, y1: 56 }, { id: 2, y0: 38, y1: 44 }, { id: 3, y0: 26, y1: 32 }],
  wells: [{ id: 'column', box: [38, 26, 38, 42, 64, 42], decks: [1, 2, 3] }], portals: [], halls: [], runs: [], stations: [], tanks: [], buds: [] };
const devs = () => [[10, 64, 10], [12, 50, 12], [12, 38, 12], [12, 26, 12], [40, 38, 40]].map((pos) => ({ pos, vis: {}, see: true }));
const like = (seen) => ({ cur: { wells: [{ id: 'column', seen }] }, deck: 1, see: Uint8Array.of(0, 1, 0, 0), wellOf: (d) => (d.pos[0] === 40 ? 'column' : null), visible: (d) => d.pos[1] === 50 || (seen && d.pos[0] === 40), update() {} });
let real = null;
try { real = await import(process.argv[2] + '/js/hollow/decks.js'); } catch (e) { if (e.code !== 'ERR_MODULE_NOT_FOUND') throw e; }
const culled = (K, x, y, z, broken) => { K.update({ position: { x, y, z } }); const L = devs(); for (const d of L) d.see = broken ? true : K.visible(d); return window.__decks({ decks: K, _list: L }, plan, y - 1.62); };
o.decks = { like: [culled(like(false), 12, 52, 14), culled(like(true), 33, 52, 40), culled(like(false), 12, 52, 14, true)], none: window.__decks({ _list: devs() }, plan, 50.4), real: null };
if (real) { const K = new real.Decks({}, null); K.onPlan(plan); o.decks.real = [culled(K, 12, 52, 14), culled(K, 33, 52, 40), culled(K, 12, 52, 14, true)]; }
process.stdout.write(JSON.stringify(o));
process.exit(0);
"""


def states_run(scratch):
    import test_hollow_panel_client as PC
    page, cut, _ = PC.RUN_JS.partition("// ---------------------------------------------------------------------------------------------- 1. built once")
    if not cut:
        raise RuntimeError("tests/test_hollow_panel_client.py no longer has its page in RUN_JS before '1. built once'")
    tmp = os.path.join(scratch, "panel_page")
    shutil.copytree(os.path.join(ROOT, "web", "js"), os.path.join(tmp, "js"))       # (every folder of it: hollow, weapons, android)
    for name, text in (("package.json", '{"type": "module"}'), ("fixtures.json", PC.FIXTURES_JSON.replace("\n", "")), ("run.mjs", page + STATES)):
        with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
            f.write(text)
    p = subprocess.run(["node", os.path.join(tmp, "run.mjs"), "file://" + tmp, "file://" + os.path.join(ROOT, "tools", COMMON + ".mjs")], cwd=tmp, capture_output=True, text=True, timeout=120)
    if p.returncode:
        raise RuntimeError(p.stderr[-2000:] or p.stdout[-2000:])
    return json.loads(p.stdout)


def states_checks(o, tabs):
    k = o["picks"]
    check([k[n] for n in ("seq", "lock", "lockout", "hold")] == [["seq.tamp", "tamper"], ["lk.grille", "tamper"], ["lk.grille", "tamper"], ["a.override", "held"]],
          "a panel's state is shown on its first sequence, lock and key that suits it, each on its own tab (%s)" % k)
    check(k["offered"] == ["a.sigil", "tamper"] and k["timing"] is None and k["seized"] == ["lk.loop", "tamper"] and k["none"] is None and k["v1"] is None,
          "... a key not offered passed over, no tumblers looked for on a lock of timing, nothing on a panel without one or a v1 panel (%s)" % k)
    s = o["states"]
    q = s["seq.tamp"]
    check(q.get("set") == "step 2 of 3 under way" and q["steps"] == ["done", "run", "locked"] and "Wait for the vent first." in q["waits"] and q["shown"] == "run"
          and s["own"]["steps"] == ["done", "run", "locked", "locked"] and "Withdraw the lines first." in s["own"]["waits"],
          "in the real panel a sequence stands mid-way, the running step in view, the step that waits with the reason the server gives then: its own, or the running step first (%s, %s)" % (q, s["own"]["waits"]))
    got = [(s[n].get("set"), s[n]["answer"], s[n]["on"]) for n in ("lk.grille", "lk.seal", "lk.drum", "lk.set")]
    drum = [[False, True, True, False, True, False], [True, False, False, True, False, True], [True, True, False, False, True, True]]
    check(got == [("2 of 3 tumblers set", [2, 2, 0], 0), ("2 of 3 tumblers set", None, 2), ("2 of 3 tumblers set", drum, sum(map(sum, drum))), ("1 of 2 tumblers set", [0.7, 0.5], 0)],
          "... every lock with tumblers half set: rings turned, toggles pressed, pins moved, a mark brought round (%s)" % got)
    check(s["lk.loop"].get("set") and s["lk.loop"]["status"].startswith("It will not turn again yet"), "... a lock seized after three wrong answers says so (%s)" % s["lk.loop"]["status"])
    h = s["a.override"]
    check(h.get("set") == "held for half of its 3 s" and h["ring"] == "0.50" and h["sent"] == [["override", "down"]] and h["shown"] == "override", "... a key held stands at half its ring, still down (%s)" % h)
    n = o["not"]
    check("drew no" in (n["gone"] or "") and "did not come to it" in (n["seized"] or "") and "did not come to it" in (n["refused"] or "") and "out of sight" in (n["hidden"] or ""),
          "a part that is not there, a lock already seized, a key not offered, a part out of sight: no picture, and why (%s)" % n)
    d = o["decks"]
    want = [{"culling": True, "deck": 1, "sees": [1], "wells": w, "hidden": h, "stray": n} for w, h, n in (([], 4, 0), (["column"], 3, 0), ([], 0, 3))]
    check(d["like"] == want and d["none"] == {"culling": False, "deck": 1, "sees": None, "wells": None, "hidden": 0, "stray": 0},
          "the tour reads the camera's deck, the decks and wells it sees and what is hidden, and finds what is drawn on a deck it does not see (%s, %s)" % (d["like"], d["none"]))
    if d["real"] is None:
        print("skipped: the same by the deck culling itself: no web/js/hollow/decks.js on this tree")
    else:
        check(d["real"] == want, "... and the same by the real decks.js (%s)" % d["real"])
    check(tabs and tabs["all"] and tabs["first"] and tabs["other"] and not any(tabs["blank"].values()) and tabs["v1"] == {},
          "the server's values for every tab of a panel, none of its widgets blank; opened on one, the others have none (%s)" % tabs)


def failing_checks():
    src = open(os.path.join(ROOT, "tools", COMMON + ".mjs"), encoding="utf-8").read()
    py = "".join(re.search(r"export const %s = `\n(.*?)`;" % n, src, re.S).group(1) for n in ("PY_FAILING", "PY_TABS"))
    p = subprocess.run([sys.executable, "-B", "-c", py + FAILING, ROOT], cwd=ROOT, capture_output=True, text=True, timeout=120, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return p


def main():
    global SCRATCH, TMP
    clock = SuiteClock()
    if shutil.which("node") is None:
        print("skipped: no node on this machine")
        return 0
    scratch = SCRATCH = real(tempfile.mkdtemp(prefix="hollow_tools_"))
    TMP = os.path.join(scratch, "tmp")
    os.makedirs(TMP)
    before = set(os.listdir(ROOT))
    try:
        trees = subprocess.run(["git", "-C", ROOT, "worktree", "list", "--porcelain"], capture_output=True, text=True).stdout
        trees = [ln[9:] for ln in trees.splitlines() if ln.startswith("worktree ") and os.path.exists(os.path.join(ln[9:], ".git"))]
        with ThreadPoolExecutor(4) as pool:
            alone, together = path_cases(scratch)
            gates = gate_cases()
            asked = {}
            for tool in TOOLS:
                rep = REPORTS[tool]()
                if tool == "hollow_tour":
                    rep["shots"][0]["error"] = "Timeout"
                asked[tool] = pool.submit(run, tool, saved(tool, rep, scratch, "boxes"))
            alone = [(judge, pool.submit(run, tool, args, **o)) for tool, args, o, judge in alone]
            paths = pool.submit(many, [c[:3] for c in together])
            reviews = pool.submit(many, [(tool, saved(tool, edit(REPORTS[tool](), *ch), scratch, i), {}) for i, (tool, ch, _, _) in enumerate(gates)])
            units = pool.submit(node, UNITS, {"root": ROOT, "trees": trees, "three": "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js")})
            failing = pool.submit(failing_checks)
            states = pool.submit(states_run, scratch)
            print("-- 1, 2: where the tools write, and the words they take")
            for judge, job in alone:
                check(*judge(*job.result()))
            for c, r in zip(together, paths.result()):
                check(*c[3](*r))
            print("-- 3: a failed gate is the exit code")
            for (tool, ch, code, line), (rc, text, err) in zip(gates, reviews.result()):
                ok = rc == code and not err and (line in text if line else "- FAIL" not in text)
                check(ok, "%s: %s -> exit %s%s" % (tool, ", ".join(c[0] for c in ch) or "every gate passed", rc, "" if ok else ", want %s with %r in: %s" % (code, line, err or [ln for ln in text.splitlines() if ln.startswith("- ") and "[ ]" not in ln][:12])))
            print("-- 4: what each review asks of its reader")
            gate = units.result()["content"]
            for tool in TOOLS:
                rc, text, err = asked[tool].result()
                boxes = [ln[6:] for ln in text.splitlines() if ln.startswith("- [ ] ")]
                miss = [g[:60] for g in gate if g not in boxes]
                check(not miss, "%s: a box for every line of the content gate (%s)" % (tool, miss or "%d of %d" % (len(gate), len(gate))))
                want, never = BOXES[tool]
                miss, extra = [w for w in want if not any(w in b for b in boxes)], [w for w in never if any(w in b for b in boxes)]
                check(not miss and not extra, "%s: a box for each picture made, none for one that was not (missing %s, extra %s)" % (tool, miss, extra))
            print("-- 5, 6: the browser's graphics, a unit in the picture")
            units_checks(units.result())
            print("-- 7: the failing woman")
            p = failing.result()
            out = json.loads(p.stdout) if p.returncode == 0 else {}
            held = [out.get(k) for k in ("frame", "maw")]
            check(all(h and h["v2"] for h in held), "the vital floor itself eased the device of a woman bled to its mark, and the panel names it in plain words: blood loss (%s)" % (held if not all(held) else "frame, maw") if p.returncode == 0 else "the failing fixture ran: " + p.stderr[-300:])
            # (what the devices gallery's panel cells show: panel v2, in words; or v1, whose key devpanel.js puts into words)
            told = [(h["pv"], '"failing": "blood loss"' in h["shown"] if h["pv"] == 2 else '"failing": "blood"' in h["shown"] or '"ease": "blood"' in h["shown"]) for h in held if h]
            check(len(told) == 2 and all(ok for _, ok in told), "the panel the game sends for her says the same: %s" % (["v%d%s" % (pv, "" if ok else " does not") for pv, ok in told],))
            check(p.returncode == 0 and out.get("berth") is None and out.get("nexus") is None, "no failing panel for a recovery kind the floor never eases, nor for one that holds nobody (%s, %s)" % (out.get("berth"), out.get("nexus")))
            print("-- 8: a panel in each state, the effects, the decks")
            states_checks(states.result(), out.get("tabs"))
        print("-- 9: the Python they run")
        for t in TOOLS + (COMMON,):
            src = open(os.path.join(ROOT, "tools", t + ".mjs"), encoding="utf-8").read()
            # (each call's argument list, and its options object - read over the next lines, up to 400 characters)
            calls = [(m.group(1), src[m.end():m.end() + 400]) for m in re.finditer(r"spawn(?:Sync)?\(\s*'python3'\s*,\s*\[([^\]]*)\]", src)]
            ok = bool(calls) and all(a.strip().startswith("'-B'") and "PYTHONDONTWRITEBYTECODE: '1'" in o and "'-I'" not in a for a, o in calls)
            check(ok, "%s spawns Python as PYTHONDONTWRITEBYTECODE=1 python3 -B, never -I (%d call(s))" % (t, len(calls)))
            check(not re.search(r"path\.join\(\s*ROOT\s*,\s*'\.", src), "%s has no output default under the repository (no path.join(ROOT, '.<dir>'))" % t)
            check(t == COMMON or "C.GL_LOST.test(" in src, "%s counts a draw call the browser refused as an error, warning or not" % t)
            made = re.findall(r"new (?:PM|P)\.HumanModel\(", src)
            if made:                        # (person.js alone draws somebody born here as she was drawn before folk/: another body, another head)
                pages = src.count("await import('/js/person.js')")
                check(src.count("await import('/js/folk/index.js')") == pages, "%s draws people as the game does: folk/ is loaded beside person.js in every page function (%d)" % (t, pages))
            if t == "hollow_devices_gallery":
                own = re.findall(r"BoxGeometry|PlaneGeometry|Mesh(?:Lambert|Basic|Standard|Phong)Material", src)
                check("const H = SH.WORLD_H," in src, "%s takes the height of its chunks from the game (shapes.js WORLD_H), never a number of its own" % t)
                check("new WM.World(game)" in src and "buildBlockTextures(" in src and not own, "%s draws no block by hand: its floors, walls and anchor blocks are the game's own terrain (World's mesher, tiles and shader; %s)" % (t, own or "nothing else"))
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    after = set(os.listdir(ROOT))
    check(after == before, "nothing new at the repository's root after the runs (%s)" % sorted(after - before))
    clock.judge(check, 10.0, children=True)
    print("%d checks failed" % len(FAILS) if FAILS else "all checks passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
