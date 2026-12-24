P = "tests/test_hollow_people.py --no-browser"
MUTS = [
  ("F8 the G9 harness lets a pose that lies when dozing or enduring lie in every mode (as before)", [
    ("tests/test_hollow_people.py", "const def = PO.poseDef(k), curl = !!opts.curl || !!(def && def.curl);",
     "const def = PO.poseDef(k), curl = !!opts.curl || !!(def && def.curl), lyingOk = PO.holdLying({ k, m: 'doze' }) || PO.holdLying({ k, m: 'endure' }) || opts.lyingOk;"),
    ("tests/test_hollow_people.py", "const lying = PO.holdLying(hold) || !!opts.lyingOk;", "const lying = PO.holdLying(hold) || lyingOk;"),
  ], P),
  ("F8 the G9 harness ignores the registry's curl (as before)", [
    ("tests/test_hollow_people.py", "const def = PO.poseDef(k), curl = !!opts.curl || !!(def && def.curl);", "const def = PO.poseDef(k), curl = !!opts.curl;"),
  ], P),
]
