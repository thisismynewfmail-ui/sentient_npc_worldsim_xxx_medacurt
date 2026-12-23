import subprocess,re
D='/tmp/claude-0/s/700943689241/scratchpad/factory/out/pads/dev/mut/'
H='/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun'
b='web/js/hollow/biomech.js'; m='web/js/hollow/bmat.js'
M=[('hide full, a quilt',b,'P.addScaledVector(N, -deep * pitch * b * give);','P.addScaledVector(N, deep * pitch * b * give);'),
('hide sunk into ribs',b,'const i = first + k * per, r = rOf(k), rc = r;','const i = first + k * per, r = rOf(k) - 0.006, rc = r;'),
('glossy',m,'gloss: 0.12, rough: 0.86','gloss: 0.6, rough: 0.3'),
('pink hide',m,'slack: [0.225, 0.16, 0.08]','slack: [0.5, 0.16, 0.25]'),
('hall mirrored',m,"envK = 0.0;","envK = 0.5;"),
('merge drops tissue',b,"'aP'","'aQ'")]
for n,f,a,c in M:
    s=open(D+f,encoding='utf-8').read(); k=s.count(a)
    if not k: print(n,'NOT FOUND'); continue
    open(D+f,'w',encoding='utf-8').write(s.replace(a,c))
    r=subprocess.run([H,'pads','light','600','tests/test_hollow_biomech.py'],cwd=D,capture_output=True,text=True).stdout
    log=re.search(r'log=(\S+)',r).group(1)
    fails=[l[:110] for l in open(log) if l.startswith('FAIL')]
    print(n,k,'->',len(fails),fails[:2]); open(D+f,'w',encoding='utf-8').write(s)
