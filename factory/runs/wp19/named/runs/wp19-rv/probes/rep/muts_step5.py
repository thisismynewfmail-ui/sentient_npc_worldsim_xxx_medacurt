S = "tests/test_hollow_standins.py"
MUTS = [
  ("F11 the capsule kicks only 'launch' (as at e1b3bea)", [
    ("web/js/hollow/index.js", "      if (Number.isFinite(dur)) {\n        const D = this._docks", "      if (false) {\n        const D = this._docks"),
  ], S),
  ("F11b a reroute kicks 'launch' again", [
    ("web/js/hollow/index.js", "if (m.from !== null && m.from !== undefined) this.kick(m.nid, 'launch');", "this.kick(m.nid, 'launch');"),
  ], S),
  ("F11c the trip's length not clamped (a 1 s trip docks at 1 s)", [
    ("web/js/hollow/index.js", "Math.min(TRIP_MAX, Math.max(TRIP_MIN, dur))", "dur"),
  ], S),
  ("F12 a crowd captive's labels placed only on her model's 8th frames (as at e1b3bea)", [
    ("web/js/entities.js", "if (e._crowd && frame % 8 !== (e.id.length % 8)) return st;", "if (e._crowd && frame % 8 !== (e.id.length % 8)) return null;"),
  ], S),
]
