import re, os, subprocess, ast
def added(p):
    out=subprocess.run(['git','diff','-U0','factory..HEAD','--','docs/'+p],capture_output=True,text=True).stdout
    return ' '.join(l[1:] for l in out.split('\n') if l.startswith('+') and not l.startswith('+++'))
mods={}
for r,_,fs in os.walk('sentient'):
    for f in fs:
        if f.endswith('.py') and '__pycache__' not in r: mods.setdefault(f[:-3],[]).append(os.path.join(r,f))
for f in os.listdir('tests'):
    if f.endswith('.py'): mods.setdefault(f[:-3],[]).append('tests/'+f)
def names(path):
    t=ast.parse(open(path,encoding='utf-8').read()); s=set()
    for n in ast.walk(t):
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)): s.add(n.name)
        elif isinstance(n,ast.Assign):
            for x in n.targets:
                for y in ast.walk(x):
                    if isinstance(y,ast.Name): s.add(y.id)
                    if isinstance(y,ast.Attribute): s.add(y.attr)
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for a in n.names: s.add((a.asname or a.name).split('.')[-1])
        elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): s.add(n.target.id)
    return s
cache={}; bad=[]; n=0
classes={}   # class name -> set of members (over all modules)
for m,ps in mods.items():
    for p in ps:
        try: t=ast.parse(open(p,encoding='utf-8').read())
        except Exception: continue
        for c in ast.walk(t):
            if isinstance(c,ast.ClassDef):
                s=classes.setdefault(c.name,set())
                for x in ast.walk(c):
                    if isinstance(x,ast.FunctionDef): s.add(x.name)
                    elif isinstance(x,ast.Attribute): s.add(x.attr)
                    elif isinstance(x,ast.Name): s.add(x.id)
seen=set()
for p in ('hollow.md','client.md','testing.md'):
    for tok in re.findall(r'`([^`]+)`', added(p)):
        for a,b in re.findall(r'(?<![\w./"])([A-Za-z_]\w*)\.([A-Za-z_]\w*)', tok):
            if (a,b) in seen or b in ('py','js','mjs','md','json','css','txt','patch'): continue
            seen.add((a,b))
            if a in mods:
                n+=1; ok=False
                for q in mods[a]:
                    if q not in cache:
                        try: cache[q]=names(q)
                        except Exception: cache[q]=set()
                    ok |= b in cache[q]
                if not ok: bad.append((p,a+'.'+b,tok[:80]))
            elif a in classes:
                n+=1
                if b not in classes[a]: bad.append((p,'class '+a+'.'+b,tok[:80]))
print(n,'module.name and Class.member pairs checked;',len(bad),'not defined there')
for b in bad: print('  ',b)
