"""Every clause of the economy closer's delta: how much of it stands in the pages (word 5-grams found)?"""
import re
d=open('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/doc_delta.md',encoding='utf-8').read()
docs=' '.join(open('docs/'+p,encoding='utf-8').read() for p in ('hollow.md','client.md','testing.md','README.md'))
norm=lambda t: re.findall(r'[a-z0-9_.]+', re.sub(r'\[repair ?\d?\]','',t.lower()))
D=norm(docs); G=set(tuple(D[i:i+5]) for i in range(len(D)-4))
out=[]
for s in re.split(r'(?<=[.;:])\s+|\n\n|\n(?=\* )', d):
    w=norm(s)
    if len(w)<8: continue
    g=[tuple(w[i:i+5]) for i in range(len(w)-4)]
    c=sum(1 for x in g if x in G)/len(g)
    if c<0.55: out.append((round(c,2),' '.join(s.split())[:330]))
print(len(out),'clauses less than 55 % word for word')
for c,s in out: print(c,'|',s)
