"""The per-kind runner with the women a Bloom collects from: its "rested" woman had her tonic 48 h ago (unless a scene says otherwise).
Run from a worktree root that has tests/test_hollow_kind.py:  python3 -B runner_donors.py --kind bloom [--only U2,U-E,U-W]
(test_hollow_kind.py has no way yet to say which woman a kind's first hour is about: needs.md 4.)"""
import os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import kinds as K
old = K.Bed.woman


def woman(self, who="rested", **over):
    if who == "rested" and "mob" not in over:
        over["mob"] = {"t": self.now - 48 * 50.0, "n": 0, "last": None, "bar": False}
    return old(self, who, **over)


K.Bed.woman = woman
import test_hollow_kind as T
sys.exit(T.main())
