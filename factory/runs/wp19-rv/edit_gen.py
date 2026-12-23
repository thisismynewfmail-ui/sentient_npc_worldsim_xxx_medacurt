p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp19-rv/write_verdict.py'
s=open(p,encoding='utf-8').read()
def one(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# finding 4: why it cannot be reached on factory today
one("Not reachable on factory today (economy.py:3671 refuses to break an occupied device), but on factory-next: WP-16's growth._break lets everyone go and breaks the device in one call.",
    "Not reachable on factory today (economy.py:3671 refuses to break an occupied device, a broken anchor block takes the device away, growth.py is still a stub), but on factory-next: WP-16's growth._break lets everyone go and breaks the device in one call.")
# finding 5: fixed on factory-next in the meantime
one("""  "fix": "runs/wp19-rv/fix/4_shut_on_her_model.patch: shutFace after a pose with def.shut, and no humming mouth for it. Tried: 5,712 -> 0 and, on the Lung, 102 -> 0; every other case unchanged."},""",
    """  "fix": "Already done on factory-next (198c908, merged there at 12:09 UTC today): it only has to reach factory. " + g("next_shut") + " For factory alone runs/wp19-rv/fix/4_shut_on_her_model.patch does the same; tried: 5,712 -> 0 and, on the Lung, 102 -> 0, every other case unchanged."},""")
# finding 9
one("""  "fix": "Take runs/wp19-rv/fix/test_hollow_crowd_manager.py into tests/ (real hub, manager, crowd and people layer on hive_gen's devices; light lane). With the patches: " + g("cm_fixed")},
]""","""  "fix": "Take runs/wp19-rv/fix/test_hollow_crowd_manager.py into tests/ (real hub, manager, crowd and people layer on hive_gen's devices; light lane). With the patches: " + g("cm_fixed")},
 {"kind": "minor",
  "problem": "An effect that should make the held women start reaches them only when its pos lies in the device's anchor cell: kickAt (web/js/hollow/index.js:259-273) looks the device up by that exact cell. The machine itself hears the same effect up to 4 m from its middle or anchor (devices.js:2488, onFx). Neither the design (integration 3.5, CLIENT 8.2: only \\"pos\\") nor this package's notes say that pos has to be the anchor cell.",
  "evidence": "No server code on factory sends such an effect yet, so nothing is wrong on screen today. But three of the five waiting kinds that send one put it elsewhere: the Lung 1.0 m over its anchor (wip/d1-lung, dev_lung.py:239), the Ganglion 1.6 m over it (wip/d5-ganglion, dev_ganglion.py:299), the Carousel at her body (wip/d3-carousel, dev_carousel.py:591). There the machine shudders and no woman starts, though all three poses are written for that kick. The coil and the ignition send the anchor cell and work. " + g("place_ev"),
  "fix": "runs/wp19-rv/fix/6_kick_place.patch: kickAt finds the device by the manager's own rule (the anchor cell, else the nearest within 4 m). " + g("place_fix")},
]""")
# notes
one("The three patches of mine and WP-18's 1-4 apply together. ", "My four patches and WP-18's 1-4 apply together. ")
# MD: head line, bottom line
one("post-merge re-verification: FAIL (1 boundary, 3 bug, 4 minor)", "post-merge re-verification: FAIL (1 boundary, 3 bug, 5 minor)")
one("together, so nothing showed it. Every fault has a tried fix: seven small patches and one new test.", "together, so nothing showed it. Every fault has a tried fix: eight small patches and one new test.")
# MD section 4
one("""5. **MINOR - `shut: true` is not kept on her own model** (`poses.js:423`, against its promise at line 230). Nothing on
   `factory` uses it yet; the Lung's author had to get round it by hand. My patch 4.""",
"""5. **MINOR - `shut: true` is not kept on her own model** (`poses.js:423`, against its promise at line 230). Nothing on
   `factory` uses it yet; the Lung's author had to get round it by hand. Fixed on `factory-next` since 12:09 UTC (`198c908`), so it
   only has to reach `factory`; my patch 4 does the same there.""")
one("""8. **MINOR - no suite joins the real manager and the real crowd.** The new test does, and is red on the trunk for findings 2 to 7.
""","""8. **MINOR - no suite joins the real manager and the real crowd.** The new test does, and is red on the trunk for findings 2 to 7
   and 9.
9. **MINOR - some effects will shake the machine but not the women in it** (`index.js:259-273`). The women's start is looked up by the
   exact anchor cell, the machine's own shudder within 4 m. Nothing on `factory` sends such an effect yet; the Lung, the Ganglion and
   the Carousel, on their branches, send it from another place, so nobody would start there. My patch 6.
""")
one("""| `runs/wp19-rv/fix/4_shut_on_her_model.patch` | 5 |""","""| `runs/wp19-rv/fix/4_shut_on_her_model.patch` (not needed on `factory-next`) | 5 |""")
one("""| `runs/wp19-rv/fix/5_figure_boxes.patch` | 6, 7 |
""","""| `runs/wp19-rv/fix/5_figure_boxes.patch` | 6, 7 |
| `runs/wp19-rv/fix/6_kick_place.patch` | 9 |
""")
open(p,'w',encoding='utf-8').write(s); compile(s,p,'exec'); print('ok',len(s))
