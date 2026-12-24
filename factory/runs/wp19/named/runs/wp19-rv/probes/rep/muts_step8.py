S = "tests/test_hollow_standins.py"
MUTS = [
  ("F10 a live crowd figure crowned by the kind's spec too (as at e1b3bea)", [
    ("web/js/hollow/standins.js", "F.crowned = !!(e.last && e.last.crown);", "F.crowned = !!(e.last && e.last.crown) || spec.crowned;"),
  ], S),
]
