"""The code printed in 03_economy.md is the code that runs: the row fields and the class out of the document's two python blocks, put
in place of dev_demo's, must give the same flows."""
import re, sys, types
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit"
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0] = [W, W + "/tests", D + "/demo/economy"]
import dev_demo
doc = open(D + "/03_economy.md", encoding="utf-8").read()
row_text, cls_text = re.findall(r"```python\n(.*?)```", doc, re.S)[:2]
row = eval("dict(" + row_text + ")")
diff = {k: (v, dev_demo.ROW.get(k)) for k, v in row.items() if dev_demo.ROW.get(k) != v}
print("fields of the row in the document:", len(row), "different from dev_demo.ROW:", diff or "none")
m = dict(dev_demo.__dict__)
m.update(register=lambda c: c, from_spec=lambda c: c)
exec(compile(cls_text, "03_economy.md", "exec"), m)
dev_demo.Demo, dev_demo.effort, dev_demo.on_her, dev_demo.at_stop = m["Demo"], m["effort"], m["on_her"], m["at_stop"]
sys.argv = ["run_demo.py", "flows", "bg", "starve", "sabotage", "chores"]
import run_demo
print("the class under test comes from:", run_demo.Demo.work.__code__.co_filename)
run_demo.main()
