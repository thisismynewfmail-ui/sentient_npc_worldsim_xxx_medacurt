"""Every backticked identifier on a new or changed line: does the name exist in the trunk's code?"""
import re, os, subprocess
root='.'
def added(p):
    out=subprocess.run(['git','diff','-U0','factory..HEAD','--','docs/'+p],capture_output=True,text=True).stdout
    return [l[1:] for l in out.split('\n') if l.startswith('+') and not l.startswith('+++')]
words=set(); files=set()
for base in ('sentient','web/js','web/css','web','tests','tools','docs/factory-design'):
    for r,_,fs in os.walk(base):
        if 'node_modules' in r or '__pycache__' in r: continue
        for f in fs:
            files.add(f)
            if f.endswith(('.py','.js','.mjs','.css','.html','.json','.md','.txt')):
                try: words.update(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', open(os.path.join(r,f),encoding='utf-8').read()))
                except Exception: pass
code=set()
for base in ('sentient','web/js','tests','tools'):
    for r,_,fs in os.walk(base):
        if '__pycache__' in r: continue
        for f in fs:
            files.add(f)
            if f.endswith(('.py','.js','.mjs')):
                try: code.update(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', open(os.path.join(r,f),encoding='utf-8').read()))
                except Exception: pass
miss={}
for p in ('hollow.md','client.md','testing.md','README.md'):
    t='\n'.join(added(p))
    for tok in re.findall(r'`([^`]+)`', t.replace('\n',' ')):
        for w in re.findall(r'[A-Za-z_][A-Za-z0-9_]{2,}', tok):
            if w not in code and not any(w == f.rsplit('.',1)[0] or w==f for f in files): miss.setdefault(w,set()).add((p,tok[:70]))
print(len(miss)); 
for k,v in sorted(miss.items()): print('  ',k,list(v)[:2])
