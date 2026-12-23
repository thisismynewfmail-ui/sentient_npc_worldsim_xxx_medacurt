W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()
for a, b in (("import sys\nimport time\n\nROOT", "import sys\nimport time\nimport types\n\nROOT"),
             ("from sentient.hollow import kindspec as K          # noqa: E402\n",
              "from sentient.hollow import kindspec as K          # noqa: E402\n"
              "from sentient.hollow.manager import HollowManager  # noqa: E402\n")):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
