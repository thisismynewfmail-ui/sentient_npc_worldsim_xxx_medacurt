"""The fuzz suite's own S4 (every verb against its twin) with a Reckoning Lattice laid into its plan fixture, which has none.
Run from a worktree root: python3 -B icare.py"""
import sys, os; sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), 'tests')]; sys.argv = ['x', '--kind', 'lattice']
import test_hollow_controls_fuzz as Z
HS = Z.HS; real = HS.load_plan
def plan(*a, **k):
    p = dict(real(*a, **k)); y = -26
    p['devices'] = [{'id': 'lattice:0', 'kind': 'lattice', 'a': [3, y, 40], 'f': 0, 'stand': [3, y, 41], 'room': 'cognition_vault', 'deck': 2, 'slots': 6,
        'sc': [[3, y, 33, 2], [6, y, 35, 3], [6, y, 38, 3], [3, y, 40, 0], [0, y, 38, 1], [0, y, 35, 1]]}] + list(p['devices'])
    return p
HS.load_plan = plan
Z.sec_care(['lattice'])
