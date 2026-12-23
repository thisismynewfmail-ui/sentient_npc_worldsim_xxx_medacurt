p = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/06_look.md"
s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("(only `bench` has a stretcher, `biomech.js:932`)", "(only `bench` has a stretcher, `biomech.js:946`)")
rep("### 2.7 The modes (`poses.js:59-92`)", "### 2.7 The modes (`poses.js:57-95`)")
rep("`tug`, `sig` (no automatic route: your kind calls `D.hub.kickAt(pos, slot, 'tug')` (unverified from inside a kind))",
    "`tug`, `sig` (no automatic route: from your `onFx` or `frame`, `if (D.hub && D.hub.kickAt) D.hub.kickAt(dev.pos, slot, 'tug')`, `devices.js:2510`, `index.js:327`; no kind does it yet: unverified)")
# the tests' table: no suite has --kind
rep("""**It sweeps the ten built-in poses and synthetic ones, not yours, and has no `--kind` (only `--no-browser`)**: run `check_pose.py`, which does the same sweep on your module at three heights |""",
    """**It sweeps the ten built-in poses and synthetic ones, not yours**: run `check_pose.py`, the same sweep on your module at three heights |""")
rep("| the pose is the server's `hold.k`, as many seats as slots | equal | `test_hollow_factory_client.py --kind <key>` (1265, 1266) |",
    "| the pose is the server's `hold.k`, as many seats as slots | equal | `test_hollow_factory_client.py` 1265, 1266 (every kind of the registry) |")
rep("the same suite, 1321-1325; your row's own budget (CLIENT 6.0) may be lower |",
    "the same suite, 1321-1325, for the kinds in its own BUDGETS list; for yours `DK/demo/client/run.py --kind <key> --tree $W` (the client section's tool); your row's own budget (CLIENT 6.0) may be lower |")
rep("""Commands: `cd $W && $F/plan/bin/hrun <your id> light 900 tests/test_hollow_people.py --no-browser` (130 s of its own; it runs EVERY registered pose's checks) · `... light 600 tests/test_hollow_factory_client.py --kind <key>` · `check_pose.py` needs no hrun.""",
    """**The plan's DoD #7 commands do not exist as written**: `test_hollow_people.py --kind`, `test_hollow_factory_client.py --kind` and `test_hollow_shaders.py --kinds` all ignore their arguments (only `--no-browser` is read, `test_hollow_people.py:2002`) and run everything.
Commands that work: `check_pose.py ...` (no hrun needed) · `cd $W && $F/plan/bin/hrun <your id> light 900 tests/test_hollow_people.py --no-browser` (130 s of its own; EVERY registered pose's checks) · `... light 600 tests/test_hollow_factory_client.py` (45 s) · from your `tests/kinds/<key>.py`, `ctx.node(script)` runs a module against a copy of `web/js` (`runs/wp31r/interface.md` 3): put your pose's numbers there too.""")
rep("""(WP-27 verdict F1).""", """(WP-27 verdict F1; `decisions.md` "Where a unit's hand goes"). The repaired gallery measures it: ≥ .2 m from the line hips-chest-neck at a row, ≥ .3 m from all of her when it only watches.""")
rep("""19. *The gallery says exit 0 and gates failed.* Read `report.json`; paste the numbers in your report.""",
    """19. *The gallery says exit 0 and gates failed* (until `fp/wp27`'s repair is in your base; then any failed gate is exit 2). Read `report.json`; paste the numbers in your report.""")
rep("""* `fp/wp27`: the galleries' repair (panel variants, the invented chore, exit codes, `--kinds` of the people gallery). Run `--dry-run` and read the header again.""",
    """* `fp/wp27` (a0b0cde, f134795, not yet in the preview): the galleries' repair. Settled there: every failed gate is exit 2 and a lost picture exit 1; `--review <report.json>` prints the checklist again without a browser; `--gpu auto|on|off`; the chore cell stands the wright at your first `service` row, outside the device, and without a table it only watches; the people gallery writes `review.md` and draws each seat at its angle with the pad in its own material; one content gate for all tools (13 boxes: hatching images, the Throatway, unit's hands added). The people gallery still has no `--kinds`.""")
open(p, "w", encoding="utf-8").write(s)
print(len(s.splitlines()), "lines", len(s), "chars")
