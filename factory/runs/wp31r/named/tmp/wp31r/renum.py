import glob,re
for p in glob.glob("sentient/hollow/kspec/*.py"):
    s=open(p,encoding="utf-8").read()
    t=re.sub(r'(block\s*=\s*(?:dict\(|\{)\s*"?id"?\s*[=:]\s*)(\d+)',lambda m:m.group(1)+(str(int(m.group(2))+78) if 485<=int(m.group(2))<=517 else m.group(2)),s)
    if t!=s and not p.endswith("nexus.py"): open(p,"w",encoding="utf-8").write(t); print(p)
