"""The client suite's `heapBase` with --kind <one>: as it is, and with a longer warm-up after the frames were put still. python3 -B heapbase.py <key> <frames> [<frames> ...]"""
import os, re, shutil, sys, tempfile, time
sys.dont_write_bytecode = True
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"; sys.path.insert(0, D + "/demo/client"); import run as R
swap0, WARM = R.swap, [90]
OLD = "for (let i = 0; i < 90; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }\n    const w1 = [];"
def swap(s, old, new):
    s = swap0(s, old, new)
    if old.startswith("gc: "):
        assert s.count(OLD) == 1; s = s.replace(OLD, OLD.replace("i < 90;", "i < %d;" % WARM[0]))
        a = "return ok.length ? ok[ok.length >> 1] : null;"; assert s.count(a) == 1
        s = s.replace(a, "(globalThis.__w = globalThis.__w || []).push([k, w1.map((x) => x === null ? null : +x.toFixed(0))]); " + a)
        s = s.replace("own: globalThis.__own,", "own: globalThis.__own, wins1: globalThis.__w,")
    return s
R.swap = swap
kind = sys.argv[1]
for w in sys.argv[2:]:
    WARM[0] = int(w); t = time.time()
    for m in [m for m in sys.modules if m.startswith("test_hollow") or m.startswith("hollowstand")]: del sys.modules[m]
    tmp = tempfile.mkdtemp(prefix="hb_")
    try: h = R.suite('/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/devkit-client', tmp, kind, True)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    print("%s warm-up %s: heapBase %s, heapKind %s, the whole scene %s; windows %s; %.0f s" % (kind, w, h.get("heapBase"), h.get("heapKind"), (h.get("alloc") or {}).get("heapPerFrame"), (h.get("alloc") or {}).get("wins1"), time.time() - t), flush=True)
