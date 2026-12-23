# Writes runs/<id>/coordinator_notes.md for the packages that start from the integration preview (Dec 23).
import os, sys
F = '/tmp/claude-0/s/700943689241/scratchpad/factory'
sys.path.insert(0, F + '/runs/launch')
from next_notes import NOTES, COMMON

PREVIEW = """
## Your base is the integration preview (read this first)
`factory-next` = the trunk `factory` + the current heads of the packages still in their last checks: WP-21a (fp/wp21a), WP-22
(fp/wp22), WP-16 (fp/wp16), WP-24 (fp/wp24), WP-25 (fp/wp25), WP-26 (fp/wp26), v1img (fp/v1img), WP-27 (fp/wp27), WP-14's births
fix (fp/wp14r3). Wherever a note below says one of them "is merged in factory", read: it is in your base. Their verifiers may still
change details (small repairs on their own branches): build against their interfaces, not against accidents of their code.
- Before your final acceptance runs: `git merge --no-ff factory-next` into your branch if the coordinator moved it since (a merge,
  signed; never a rebase), resolve, re-run what the merge touched.
- Run owncheck with `--base factory-next`.
- A failure that comes from another package's code in the preview: prove it on factory-next itself, write it into your report's notes
  with the evidence, and go on (the package `integ` is reconciling the preview's cross-package failures right now: read
  F/runs/integ/notes.md if it exists). Do not fix it in their files.
"""
EXTRA = {}
EXTRA['wp21b'] = """
## Added Dec 23
- The device packages will copy what you do: your 14 `Controls` tables are the worked examples. Make them rich (every verb with its
  spoken answer, dials with units, holds, sequences, locks with clues, a Looks section, logs in the hive's voice, presets), and make
  each panel belong to its machine.
- WP-28 (med v2, the floor) edits dev_cradle.py's OUT/IN_CRADLE rates and devices.py's ladder hooks in parallel with you, wp28's files:
  devices.py, dev_cradle.py (rates only), kindspec.py (draw budget, rested). In dev_cradle.py keep your hunk to the controls table,
  the hooks and the record I/O; leave OUT/IN_CRADLE/drift to WP-28.
- `v1txt` rewrites the cocoon's words (kspec/cocoon.py describe/touches, devpanel DESC, captive lines); you own dev_cocoon.py's table
  and labels: the bands hold her hips, shins and upper arms; the shell stands behind her; nothing encloses her.
"""
EXTRA['wp23'] = """
## Added Dec 23
- `nopreg` runs in parallel and adds `hollow.takeable(n_or_rec)` in sentient/hollow/__init__.py plus one-line uses at the taking
  moments. In alien_mind.py, alien_actions.py and holds.py those uses are YOURS: write `takeable` calls there (target_ok and not
  pregnant; if `hollow.takeable` is not in your base yet, add the function exactly as decisions.md's rule says - nopreg's version wins
  at the merge) at every place a unit chooses, grabs or starts to carry someone who is not yet the hive's.
- WP-30 (wiring) waits for your interfaces: as soon as `chores.py`'s public functions are stable (crews_v2, the index refresh, the tend
  state, the reservation API), commit them and write `runs/wp23/interface.md` (signatures, what the manager and hooks must call, when).
"""
EXTRA['nopreg'] = """
## Changed Dec 23 (this overrides the file list above)
WP-23 now runs beside you and owns alien_mind.py, alien_actions.py and holds.py: do NOT edit those three. Yours: hollow.takeable in
sentient/hollow/__init__.py (commit it first, within your first hour, and say so in runs/nopreg/notes.md), ufo.py, manager.py (restore
only), devices.py (the put paths only), background.py, cantor.py (the pick only), and the tests. Write runs/nopreg/for_wp23.md: every
call site in the three alien files that must use takeable, with the exact line, so WP-23 (and its verifier) can check them off; your
test drives those paths too and marks them SKIP with the reason until WP-23's merge.
"""
NEW = {}
NEW['wp28'] = """WP-28 is yours: med v2, recovery, the floor ladder, the floor fuzz. Merged or in your base and yours to build on: WP-20 (records,
looks), WP-21a (the session clock, the RX rule, the guard; read runs/wp21a/report.md and repair notes), WP-22 (alloc/cantor: the
recovery reserve, med.draw_t in the Cantor's budget chain; runs/wp22/report.md), WP-24 (calls/hush in the mind), WP-05/econz (the
care reserve, let_out_cold, the lit-pen rule).
- hot files: devices.py (the `tended` record, the ladder hooks), dev_cradle.py (OUT / IN_CRADLE / drift: the rates), kindspec.py
  (draw_kinds, the daily draw budget, `rested`). WP-21b edits dev_cradle.py's controls table and the other dev_*.py in parallel: keep
  to the rates in dev_cradle.py. `nopreg` edits devices.py's put paths (one line): stay clear of it.
- the floor is the program's promise: no device kills, maims or leaves a lasting mark. Prove it hard: the fuzz's 13 profiles x {40x,
  200x} x 2 game days over the 14 v1 kinds with a rotating printed seed, in and out of the world; the let-out woman left 12 gh on a
  cold dark deck; a hive unloaded for days; every new med field recovers fully. The device packages will run your
  `test_hollow_floor2.py --kind <key>` as their floor gate (plan 2.0 line 4): make `--kind` work for any registered kind, with clear
  one-line failures, and document its flags at the top of the file.
- calls/hush caps (D7) also touch the minds' reads (WP-24): check the numbers agree with ECONOMY 8.3 and captive_mind's use.
- WP-23 (castes) reads your `tended` record: write its shape and lifetime into runs/wp28/interface.md as soon as it is stable."""
NEW['wp29'] = """WP-29 is yours: the balance harness. In your base: WP-05/econz (economy.py), WP-15 (logistics), WP-16 (growth), WP-17
(background), WP-22 (Cantor v2). Routed to you: WP-15 -> call `H.logi.beat(hive, now)` after each beat2.run in the harness.
- The harness is the tuning instrument for all six device waves (the live-subset mode, plan 2.0 'The wave's harness rule') and for Z1:
  make its output readable (a one-screen summary per run: the lines and stocks over time as small text sparklines, every H-check with
  its number and bound, the first moment something went wrong and why), JSON + CSV beside it, seeds printed, resumable per cell of the
  matrix, fast (profile it; numpy is available if the project already uses it - check - else plain Python).
- Scenarios by name as ECONOMY 10.4 lists them, with the kinds not yet live skipped by a printed line.
- H-checks that fail today on the 14 v1 kinds because a producer is not live yet run on the line's fallback; a failure that is a
  real imbalance goes into runs/wp29/findings.md with the numbers (the economy closer tunes it): do not hide it by loosening H."""
NEW['wp31s'] = """You are WP-31, HALF ONE: the registry stubs for the 33 kinds, the blocks, items, sigils, aggregators, docs index and
tools/hollow_docs.py. HALF TWO (`wp31r`, another agent, in parallel) writes the per-kind runner tests/test_hollow_kind.py and
tests/kinds/__init__.py: do not touch those two files (you create the 33 tests/kinds/<key>.py stubs, each `def checks(ctx): return []`
with a docstring naming its plan section; agree with runs/wp31r/interface.md if it exists).
- THE 33 DEVICE BUILDERS WAIT FOR YOU. Work in this order: (1) the generator script in scratch (runs/wp31s/gen_stubs.py) reading
  design/plan.md Appendix B, integration.md 2.1-2.4 and 3.x, layout.md 8.5, controls.md, client_arch.md Appendix B and the
  amended selection.md; (2) generate, review EVERY generated row by eye against the designs (labels, describe texts under the
  content boundaries, slots, halls, tiers, wants, st keys and steps, poses), one commit; get test_hollow_registry.py,
  test_hollow_words.py, test_hive_gen.py, test_hive_v1_pin.py, test_hive_gen2.py, test_hollow_devices.py and
  test_hollow_factory_client.py green; commit; write `runs/wp31s/STUBS_READY` (the commit sha) the moment that commit is
  good - the coordinator merges it into factory-next and starts the device waves from it - then (3) go on with the rest: the sprites
  and sigils drawn properly (they are what the player sees in the inventory and on the map: as good as the 14 v1 ones or better),
  tools/hollow_docs.py, the docs index, test polish.
- WP-31 was planned after WP-30; the coordinator moved it forward (it is almost all new files). Where a stub needs something of
  WP-30's (the `reserved` list from kindspec.live in hive_gen2, _record2 making records only for live kinds): check what your base
  already does (hive_gen2.py's `reserved`, manager._record2's 'only for kinds the game has') - with 33 more keys in KINDS the
  non-live ones must still stay empty bays: make kindspec.live the test there if it is not yet (hive_gen2.py and manager._record2
  are WP-30's files: keep that hunk to the one condition, list it in allow.txt, and say so in the report; WP-30 builds on it).
- Aggregators (plan Appendix B's table): kinds_fold.js 12, kinds_works.js 10, kinds_engine.js 8, kinds_every.js 3 imports.
- NO stub may be `live`; no hive builds one; the F6 admin list may show them as 'not yet grown' or not at all (say which).
- Texts: every describe line you write is read by players: the hive's cold clinical voice, no banned words, no undressing, no wet
  Lavage, the couch in the Inmost Heart (A3), the opaque car (A4), 'Lift her out of the heart' (A8), dry vapour (B1, B4)..."""
NEW['wp31r'] = """You are WP-31, HALF TWO: the per-kind runner tests/test_hollow_kind.py and tests/kinds/__init__.py. HALF ONE (`wp31s`, another
agent, in parallel) creates the 33 kinds' stubs in every registry; do not touch its files.
- Write runs/wp31r/interface.md early: the exact signature of a kind's `tests/kinds/<key>.py` (`checks(ctx) -> [(ok, what)]`; what
  ctx offers: a stand-in hive, a held woman factory with profiles, fast steps at any scale, a halted twin, the panel through
  WP-21a's test helpers, economy lines settable, chores, a world session for `--world`), so the 33 builders can write against it.
- The runner is the gate every one of the 33 device packages must pass and the tool their builders run dozens of times: generic and
  registry-driven (nothing per kind inside it), quick (`--kind <key>` in seconds, `--only U3,U8`), with failures that say exactly
  which field moved how much against which documented rate, seeds printed and reproducible (FUZZ_SEED).
- Everything plan WP-31 lists: U1-U9, U-E, U-W, U-C, U-M, G1, G4, G5, the kind's own checks, --live, --all, --world. Prove each check
  with a mutation (a broken copy of a v1 kind turns it red). Develop on the 14 v1 kinds: `--all` passes on them where it applies;
  a check that does not apply to a kind is skipped by name with the reason printed.
- WP-21b is moving the 14 v1 kinds to v2 tables in parallel and WP-28 writes the floor fuzz: read the kind through kindspec and the
  Kind hooks, so either form passes."""
NEW['integ'] = """THERE IS NO PLAN SECTION FOR THIS PACKAGE: you are the INTEGRATOR of the preview branch `factory-next` (the trunk + nine
packages merged together for the first time). Each package was green on its own; together some checks fail. Find every cross-package
failure, decide at the root which side is wrong (the code of a package, a test that pinned a stub's behaviour, or a real design seam),
and fix it. Worktree: fp-integ on branch fp/integ from factory-next.
Known already (runs/next/logs/, the quick suites on the preview):
1. `tests/hivetwin.py --self-test`: 'a harmful lever through the hive's answer is caught - a power cut, and the v1 Cantor staffs the wheel':
   the v2 stand-in now has WP-22's Cantor v2, which does not staff the wheel with rested women. The self-test must still prove the
   twin catches harm through the hive's answer: give it a deliberately harmful planted answer (a mutant order), not a v1 habit.
2. `tests/test_hollow_background.py`: B2 (the loom's strain 0.3009 against the exact 0.5 after 12 gh), EQ at the end of the day (out.h1:loom:2
   7 vs 8; staffing of every kind 57.89 % off at the remote tier), sec_b4 IndexError, D6 (no woman still held after three one-day steps),
   B6's times (measure on the timed lane before you call them). Likely causes: WP-21a's session clock and bound, WP-22's real
   decisions and moves (io_moves per tier), WP-16's real wear and faults against the old stubs. B-EQ is a promise to the player
   (watched and unwatched hives live the same life: within 10 % staffing, 15 % stocks): where the unwatched hive really
   lives differently, fix the code, not the number.
3. `tests/test_hollow_economy.py`: 'the suite ran in 3.45 s (< 3 s)' - load; confirm.
Then run every suite of plan 4.3 that exists on the preview (light and Node first, then the heavy ones through hrun, one at a time,
overlapping with your fixing), and compare each red with the package's own branch and with `factory`. For every failure write into
runs/integ/notes.md: the check, the cause, whose code, what you did. Files: any file under sentient/hollow, web/js/hollow and tests that
a cross-package failure needs - with the smallest hunk that fixes the root; list each in allow.txt with the reason. Other agents are
repairing those same packages on their own branches right now (wp21a, wp22, wp16, wp24, wp25, wp26, v1img, wp27, wp14r3): read their
latest commits before you change their file, prefer telling the owner (a note in runs/<id>/from_integ.md, which the coordinator passes
on) when the fault is purely inside one package, and fix what lies between two.
The game itself must run: also start the real server on a scratch world with a v2 hive (tests/smoke_server.py and a small script of
your own that founds a small and a large v2 hive with F6's path, lives two game hours near and far, opens each device's panel, saves,
reloads) and fix what breaks. This branch will be merged into factory as the integration commit set once the packages land."""
NEW['wp30'] = ''

os.makedirs(F + '/runs', exist_ok=True)
def write(i, title, base, body):
    d = F + '/runs/' + i
    os.makedirs(d, exist_ok=True)
    txt = '# Coordinator notes: %s\n' % title
    if base == 'factory-next':
        txt += PREVIEW.replace('F/runs', F + '/runs')
    txt += '\n## Your brief\n' + body.strip() + '\n'
    txt += EXTRA.get(i, '')
    txt += '\n## Common\n' + (COMMON % {'id': i}).strip() + '\n'
    open(d + '/coordinator_notes.md', 'w').write(txt)
    print(i, len(txt))

T = {
 'wp21b': ("WP-21 Panel v2 integration, second half: the 14 v1 kinds on v2 tables (FRAME, I-D)", 'factory-next'),
 'wp23': ("WP-23 Castes v2 (MINDS, I-D)", 'factory-next'),
 'nopreg': ("NOPREG The Hollow never takes a pregnant woman (coordinator package)", 'factory-next'),
 'wp28': ("WP-28 Med v2, recovery, the floor ladder, the floor fuzz (FRAME, I-E)", 'factory-next'),
 'wp29': ("WP-29 The balance harness (ECON, I-E)", 'factory-next'),
 'wp31s': ("WP-31 The registry stubs for the 33 kinds (REG, I-E, half one)", 'factory-next'),
 'wp31r': ("WP-31 The per-kind runner (REG, I-E, half two)", 'factory-next'),
 'v1txt': ("V1TXT The Lithic Cocoon's words and icons after its redraw (coordinator package)", 'factory-next'),
 'pads': ("PADS The seat pads as living material (coordinator art package)", 'factory-next'),
 'clip': ("CLIP The v1 kinds' models clear of their occupants (coordinator client package)", 'factory-next'),
 'wp15r3': ("WP15R3 Logistics: the third post-merge fix (coordinator package)", 'factory'),
 'docz': ("DOCZ The docs closer of phases I-A to I-C (coordinator package)", 'factory'),
 'integ': ("INTEG The integrator of the preview branch (coordinator package)", 'factory-next'),
}
for i, (t, b) in T.items():
    write(i, t, b, NEW[i] if i in NEW and NEW[i] else NOTES[i])
