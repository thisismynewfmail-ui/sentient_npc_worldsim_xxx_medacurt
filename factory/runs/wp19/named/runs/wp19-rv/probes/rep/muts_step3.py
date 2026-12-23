S = "tests/test_hollow_standins.py"
MUTS = [
  ("F6 a carried kind's stand-ins stay at their static seat (no slot frame)", [
    ("web/js/hollow/standins.js", "    if (F.carry !== null) this._carried(F);\n", "\n"),
  ], S),
]
