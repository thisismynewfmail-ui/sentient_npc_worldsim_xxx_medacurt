U = "tests/test_hollow_ufo_client.py"
MUTS = [
  ("F8 the v1 loom socket moved (the verifier's m10)", [
    ("web/js/hollow/tether.js", "loom: Object.freeze({ at: [0, 0.95, -1.0]", "loom: Object.freeze({ at: [0, 0.95, -0.4]"),
  ], U),
  ("F8 the v1 dynamo socket raised", [
    ("web/js/hollow/tether.js", "wheel: Object.freeze({ at: [0, 0.5, 0]", "wheel: Object.freeze({ at: [0, 0.8, 0]"),
  ], U),
  ("F8 the loom's two cables not spread", [
    ("web/js/hollow/tether.js", "loom: Object.freeze({ at: [0, 0.95, -1.0], follow: null, n: 2, spread: 0.05", "loom: Object.freeze({ at: [0, 0.95, -1.0], follow: null, n: 2, spread: 0.0"),
  ], U),
  ("F9 ropes drawn to a model hidden for the crowd", [
    ("web/js/hollow/tether.js", "(e.obj && e.obj.visible === false) || cut || e._crowd)", "(e.obj && e.obj.visible === false) || cut)"),
  ], U),
]
