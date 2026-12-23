S = "tests/test_hollow_standins.py"
MUTS = [
  ("F3c crowdDraws ignores the devices the manager hides", [
    ("web/js/hollow/index.js", "return !!dev && (typeof S.drawsAt !== 'function' || S.drawsAt(typeof dev.key === 'string' ? dev.key : keyOf(hold.at)));", "return !!dev;"),
  ], S),
  ("F3d hide() does not hand a crowd-drawn live woman back to her model in its frame", [
    ("web/js/hollow/standins.js", "if (e && e._crowd && e.model) { e._crowd = false; e._shown = true; if (e.model.group) e.model.group.visible = true; }", ""),
  ], S),
]
