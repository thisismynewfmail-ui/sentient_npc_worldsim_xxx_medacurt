"""Writes runs/wp26/repair_report.json (the structured report returned to the workflow). Usage: python3 -B make_repair_report.py <people_result> <clothing_result> <sheets_result>"""
import json, subprocess, sys
WT = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp26"
OUT = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair_report.json"
people, clothing, sheets = sys.argv[1], sys.argv[2], sys.argv[3]
log = subprocess.run(["git", "-C", WT, "log", "--format=%h %s", "6c686ba..HEAD", "--reverse"], capture_output=True, text=True).stdout.strip().splitlines()
R = {
 "commits": log,
 "summary": "",
 "acceptance": [],
 "deviations": "",
 "blocked": "",
 "notes": "",
}
R["summary"] = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair/summary.txt").read().strip()
R["acceptance"] = json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair/acceptance.json"))
for a in R["acceptance"]:
    a["result"] = a["result"].replace("{PEOPLE}", people).replace("{CLOTHING}", clothing).replace("{SHEETS}", sheets)
R["deviations"] = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair/deviations.txt").read().strip()
R["notes"] = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair/notes.txt").read().strip()
json.dump(R, open(OUT, "w"), indent=1)
print(json.dumps(R)[:400])
