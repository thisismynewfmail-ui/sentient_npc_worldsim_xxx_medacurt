# the code before the fixes of findings 3, 4, 5 and the hysteresis gap of 8 (as at e1b3bea), one at a time
S = "tests/test_hollow_standins.py"
P = "tests/test_hollow_people.py --no-browser"
MUTS = [
  ("F3a entities hides every far hold for the crowd (no crowdDraws)", [
    ("web/js/entities.js", "const draws = !!(hub && hub.crowdDraws && hub.crowdDraws(hold));", "const draws = true;"),
  ], S),
  ("F3b the crowd draws only slots the tile lists (a live woman the tile lags is drawn by nobody far)", [
    ("web/js/hollow/standins.js", "const occ = Array.isArray(dev.occ) ? dev.occ : NO_OCC;\n    const live = this._occ.get(dev.key);\n    if ((occ.length || (live && live.length)) && dev.pos) this._slots(dev, occ);",
     "const occ = Array.isArray(dev.occ) ? dev.occ : null;\n    if (occ && occ.length && dev.pos) this._slots(dev, occ);"),
    ("web/js/hollow/standins.js", "const n = Math.min(16, Math.max(occ.length, live ? live.length : 0));\n    for (let s = 0; s < n; s++) {\n      const e = live && s < live.length ? live[s] : null;\n      if (!e && (s >= occ.length || occ[s] === null || occ[s] === undefined || occ[s] === false)) continue;\n      const key = this._slotKey(dev.key, s);",
     "for (let s = 0; s < occ.length && s < 16; s++) {\n      if (occ[s] === null || occ[s] === undefined || occ[s] === false) continue;\n      const key = this._slotKey(dev.key, s);\n      const e = live && s < live.length ? live[s] : null;"),
  ], S),
  ("F4 the broken pose keeps its finite writes and its turn", [
    ("web/js/hollow/poses.js", "for (let i = 0; i < P_KEYS.length; i++) p[P_KEYS[i]] = 0;\n          p.wrL = 0; p.wrR = 0;\n          stand(p); arms(p, 0.08, 0.1); o.hipsY = B.legLen; o.lean = 0; o.lie = 0; o.spin = 0; o.follow = true;\n          o.look = true; o.headLying = false; o.expr = null; o.gaze = null; o.talk = md.talk || 0; o.noBlink = false;\n          o.lids = fin(ey) ? (ey < 0 ? 0 : ey > 1 ? 1 : ey) : md.lids;\n          m.poseBroken = k;\n          def = null;\n        } else m.poseBroken = null;",
     "for (let i = 0; i < P_KEYS.length; i++) if (p[P_KEYS[i]] !== undefined && !Number.isFinite(p[P_KEYS[i]])) p[P_KEYS[i]] = 0;\n          stand(p); arms(p, 0.08, 0.1); o.hipsY = B.legLen; o.lean = 0; o.lie = 0; o.spin = 0; o.follow = true;\n        }"),
    ("web/js/hollow/poses.js", "const def = REG.has(k) && !(m && m.poseBroken === k) ? REG.get(k) : null;", "const def = REG.has(k) ? REG.get(k) : null;"),
  ], P),
  ("F4b the broken pose keeps only its turn", [
    ("web/js/hollow/poses.js", "const def = REG.has(k) && !(m && m.poseBroken === k) ? REG.get(k) : null;", "const def = REG.has(k) ? REG.get(k) : null;"),
  ], P),
  ("F5 the dynamo's tile-less seats from body_at's no-walk branch (mirrored)", [
    ("web/js/hollow/standins.js", "const d = DIRS[(f + 3) & 3], off = (((slot % 3) + 3) % 3) - 1;\n      out[0] = a[0] + 0.5 + d[0] * off; out[1] = a[1] - 3.0; out[2] = a[2] + 0.5 + d[1] * off; out[3] = yawOf(f); return out;",
     "const [ax, az] = DIRS[(f + 1) & 3], off = [-0.9, 0, 0.9][((slot % 3) + 3) % 3];\n      out[0] = a[0] + 0.5 + ax * off; out[1] = a[1] - 3.0; out[2] = a[2] + 0.5 + az * off; out[3] = yawOf(f); return out;"),
  ], S),
  ("F8 no hysteresis coming from near (the crowd takes her at R, not R + 4)", [
    ("web/js/entities.js", "else if (!e._crowd && dist > R + 4)", "else if (!e._crowd && dist > R)"),
  ], S),
]
