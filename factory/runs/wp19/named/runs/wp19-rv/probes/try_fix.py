"""The fixes the verdict proposes, applied to the probe's own temporary copy of the client (never to a repository): used with TRY=<ids>
by int/runint.py and atk/run.py to see that each works."""
import os
def one(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90])
    return s.replace(a, b)
def applypatch(tmp, name):
    """the web/js part of one of WP-18's re-verifier's patches (runs/wp18/rv/fix) on the temporary copy"""
    import re, subprocess
    txt = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/rv/fix/" + name, encoding="utf-8").read()
    parts = [x for x in re.split(r"(?m)^(?=diff --git )", txt) if x.startswith("diff --git a/web/js/")]
    r = subprocess.run(["patch", "-p2", "-f", "-d", tmp], input="".join(parts), text=True, capture_output=True)
    assert r.returncode == 0, r.stdout + r.stderr
def apply(tmp):
    ids = os.environ.get("TRY", "").split(",")
    f = lambda *p: os.path.join(tmp, "js", *p)
    rd = lambda p: open(p, encoding="utf-8").read()
    def wr(p, s): open(p, "w", encoding="utf-8").write(s)
    if "1" in ids:                                                          # the wheel's seats, slot order as the server's
        p = f("hollow", "devices.js"); wr(p, one(rd(p), "seats: [[-0.9, -3, 0, 0], [0, -3, 0, 0], [0.9, -3, 0, 0]]", "seats: [[1, -3, 0, 0], [0, -3, 0, 0], [-1, -3, 0, 0]]"))
    if "2" in ids:                                                          # positive knowledge, and the hand-over in the frame it happens
        p = f("hollow", "standins.js"); s = rd(p)
        s = one(s, "    this._mFrame = -1;\n    this._bind();", "    this._mFrame = -1;\n    this._drv = new Set();                   // anchor keys of the devices the manager drives now (device() seen, no hide() since)\n    this._D = null;\n    this._bind();")
        s = one(s, "    if (this._hid.size && this._hid.has(dev.key)) this._hid.delete(dev.key);\n", "    if (this._hid.size && this._hid.has(dev.key)) this._hid.delete(dev.key);\n    if (!this._drv.has(dev.key)) this._drv.add(dev.key);\n")
        s = one(s, "    if (this.disposed || !dev || typeof dev.key !== 'string') return;\n    if (!this._hid.has(dev.key)) {", "    if (this.disposed || !dev || typeof dev.key !== 'string') return;\n    this._drv.delete(dev.key);\n    if (!this._hid.has(dev.key)) {")
        s = one(s, "  drawsAt(key) { return !this.disposed && !(this.managed && this._hid.has(key)); }", "  drawsAt(key) { return !this.disposed && (!this.managed || this._drv.has(key)); }")
        s = one(s, "    this._frameOf(D, null);\n    this._sweep(D, 120);", """    this._frameOf(D, null);
    // a live woman handed to the crowd since her device's last frame (its cadence: every third far off) is drawn this very
    // frame; with no figure left for her (the cap) her model takes her back
    this._D = D; this._occ.forEach(this._handOver); this._D = null;
    this._sweep(D, 120);""")
        s = one(s, "  _bind() {\n", """  _bind() {
    this._handOver = (a, key) => {
      if (!this._drv.has(key)) return;
      let late = 0;
      for (let q = 0; q < a.length; q++) { const e = a[q]; if (e && e._crowd && !this.figs.has(this._slotKey(key, q))) late++; }
      if (!late) return;
      const dev = this._D && this._D.devs ? this._D.devs.get(key) : null;
      if (dev) { this._dtDev = 0; this._device(dev); this._dtDev = -1; }
      for (let q = 0; q < a.length; q++) { const e = a[q]; if (e && e._crowd && e.model && !this.figs.has(this._slotKey(key, q))) { e._crowd = false; e._shown = true; if (e.model.group) e.model.group.visible = true; } }
    };
""")
        wr(p, s)
    if "3" in ids:                                                          # broken and growing devices still tell the crowd who is there
        p = f("hollow", "devices.js"); wr(p, one(rd(p), "    if (dev.gBroken || dev.sm.gr < 0.95 || (!full && (this.frameN + (dev.seed & 3)) % 3)) { if (dev.bat) dev.bat.set(dev); return; }",
            "    if (dev.gBroken || dev.sm.gr < 0.95 || (!full && (this.frameN + (dev.seed & 3)) % 3)) {\n      if (dev.bat) dev.bat.set(dev);\n      if ((dev.gBroken || dev.sm.gr < 0.95) && this.standins && this.standins.device) { f.dt = 0; f.full = full; f.tier = tier; this.standins.device(this, dev, f); }\n      return;\n    }"))
    if "6" in ids:                                                          # the hair cap clear of the head on every side
        p = f("hollow", "standins.js"); wr(p, one(rd(p), "put(1, 5, 0, 6.6, 0.3, 8.6, 3.2, 8.6);", "put(1, 5, 0, 6.6, 0, 8.6, 3.2, 8.6);"))
    if "7" in ids:                                                          # the shoes on her soles' plane, a little wider than the shins
        p = f("hollow", "standins.js"); s = rd(p)
        s = one(s, "put(14, 14, 0, -0.6, -0.8, B.shinW, 1.2, B.shinW + 1.8); put(15, 15, 0, -0.6, -0.8, B.shinW, 1.2, B.shinW + 1.8);", "put(14, 14, 0, 0.5, -0.8, B.shinW + 0.3, 1.4, B.shinW + 1.8); put(15, 15, 0, 0.5, -0.8, B.shinW + 0.3, 1.4, B.shinW + 1.8);")
        wr(p, s)
    if "4" in ids:                                                          # `shut: true` kept on the live model too
        p = f("hollow", "poses.js"); s = rd(p)
        s = one(s, "        } else m.poseBroken = null;\n", "        } else { m.poseBroken = null; if (def.shut) shutFace(o, o.expr || (s && s.expr)); }\n")
        s = one(s, "  if (md.hum && !o.expr && k !== 'berth') o.expr = HUMMING_07;", "  if (md.hum && !o.expr && k !== 'berth' && !(def && def.shut)) o.expr = HUMMING_07;")
        wr(p, s)
    if "F1" in ids: applypatch(tmp, "1_boundary_filaments.patch")
    if "F3" in ids: applypatch(tmp, "3_loom_entering.patch")
