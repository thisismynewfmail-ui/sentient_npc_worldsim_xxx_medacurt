"""Verifier's mutations (WP-12): each a one-line change in a scratch copy; the suite should go red."""
import os, shutil, subprocess, sys
WT = sys.argv[1]
BASE = "/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp12-v/mut"
MUTS = [
  ("M5 panel keys not stopped", "web/js/hollow/devpanel.js",
   "this._onKeyEl = (e) => { if (this._key(e)) { if (e.preventDefault) e.preventDefault(); if (e.stopPropagation) e.stopPropagation(); } };",
   "this._onKeyEl = (e) => { if (this._key(e)) { if (e.preventDefault) e.preventDefault(); } };"),
  ("M6 window listener kept after dispose", "web/js/hollow/devpanel.js",
   "if (typeof window !== 'undefined' && window.removeEventListener) window.removeEventListener('keydown', this._onKeyWin, true);",
   "/* listener kept */"),
  ("M12 slot values applied for another place", "web/js/hollow/devpanel.js",
   "if (slotScoped && !focusMatches) continue;", "/* applied anyway */"),
  ("M13 live of another device applied", "web/js/hollow/devpanel.js",
   "if (!m || this.closed || !this.samePos(m.pos)) return;\n    if (typeof m.sig === 'string' && this.sig !== null && m.sig !== this.sig) { this._askAgain(); return; }",
   "if (!m || this.closed) return;\n    if (typeof m.sig === 'string' && this.sig !== null && m.sig !== this.sig) { this._askAgain(); return; }"),
  ("M16 result of another device shown", "web/js/hollow/devpanel.js",
   "  onResult(m) {\n    if (!m || this.closed || !this.samePos(m.pos)) return;", "  onResult(m) {\n    if (!m || this.closed) return;"),
  ("M17 lock rings send on every turn", "web/js/hollow/widgets.js",
   "const turn = (j, d) => { if (st !== 'shut') return; sel[j] = ((sel[j] + d) % kk + kk) % kk; ctx.sound('tick'); T.paint(); };",
   "const turn = (j, d) => { if (st !== 'shut') return; sel[j] = ((sel[j] + d) % kk + kk) % kk; ctx.sound('tick'); T.paint(); ctx.act(spec.w, spec.a, null, sel.slice()); };"),
  ("M18 find limit off", "web/js/hollow/widgets.js", "if (sent.length >= 4) { schedule(300); return; }", "/* no limit */"),
  ("M19 hdev_close on hand-over", "web/js/hollow/devpanel.js", "    if (this.superseded) return;                            // (replaced by the v2 panel of the same device: still open there)", "    /* superseded ignored */"),
  ("M20 seq run pulse at 3 Hz", "web/js/hollow/widgets.js", "0.78 + 0.22 * Math.sin(2 * Math.PI * 0.8 * t)", "0.78 + 0.22 * Math.sin(2 * Math.PI * 3.0 * t)"),
  ("M21 seq run pulse +-45%", "web/js/hollow/widgets.js", "0.78 + 0.22 * Math.sin(2 * Math.PI * 0.8 * t)", "0.55 + 0.45 * Math.sin(2 * Math.PI * 0.8 * t)"),
  ("M22 vitals trace beat not capped at 2 Hz", "web/js/hollow/widgets.js", "hz = fin(hr) && hr > 0 ? Math.min(hr / 60, 2) : 0;", "hz = fin(hr) && hr > 0 ? hr / 60 : 0;"),
  ("M23 dial keys ignore the unsafe check (Home past cur upward)", "web/js/hollow/widgets.js",
   "else if (k === 'Home' || k === 'End') { keyed = true; toward(numOr(spec.lim, base)); }",
   "else if (k === 'Home' || k === 'End') { keyed = true; shown = k === 'End' ? hi : numOr(spec.lim, base); paint(); }"),
  ("M24 tray take ignores disabled", "web/js/hollow/widgets.js",
   "take.addEventListener('click', () => { if (take.disabled) return; ctx.sound('click'); ctx.act(spec.w, spec.a, slotFor(spec, ctx), r.i); });",
   "take.addEventListener('click', () => { ctx.sound('click'); ctx.act(spec.w, spec.a, slotFor(spec, ctx), r.i); });"),
]
res = []
for name, f, old, new in MUTS:
    d = os.path.join(BASE, "m")
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(os.path.join(WT, "web"), os.path.join(d, "web"))
    os.makedirs(os.path.join(d, "tests"))
    shutil.copyfile(os.path.join(WT, "tests", "test_hollow_panel_client.py"), os.path.join(d, "tests", "test_hollow_panel_client.py"))
    p = os.path.join(d, f)
    src = open(p, encoding="utf-8").read()
    if old not in src:
        res.append((name, "PATTERN NOT FOUND"))
        continue
    open(p, "w", encoding="utf-8").write(src.replace(old, new, 1))
    r = subprocess.run([sys.executable, "-B", os.path.join(d, "tests", "test_hollow_panel_client.py")], capture_output=True, text=True, timeout=300,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
    res.append((name, ("CAUGHT rc=%d: %s" % (r.returncode, fails[0][:160])) if r.returncode else "SURVIVED"))
for n, v in res:
    print(n, "->", v)
