import subprocess,os
C='tools/hollow_shots_common.mjs';G='tools/hollow_devices_gallery.mjs';T='tools/hollow_tour.mjs';P='tools/hollow_people_gallery.mjs';U='tools/hollow_ui_shots.mjs'
M=[('1 the unit works where no row names a point',C,"return { watch: true, job: null, style: null, prop: null, pt: null, at, yaw: 0 };","return { watch: false, job: 'inspect', style: 'tap', prop: null, pt: [0,1,0], at, yaw: 0 };"),
('3 hatching narrowed',C,"no hatching image, round a person or not: nothing opens, hatches or splits like a shell, an egg or a pod;","no hatching image: no shell, pod or capsule splitting round a person;"),
('3 attachments narrowed',C,"nothing at the throat, chest, hips or between the legs",""),
('4 always software',C,"if (gpu === 'on' || (gpu === 'auto' && here)) {","if (false) {"),
('5 people gallery review without the gate',P,"...C.reviewContent()",""),
('5 ui review without the gate',U,"...C.reviewContent()",""),
('8 main checkout not found from its .git',C,"if (path.basename(common) === '.git') out.add(realOf(path.dirname(common)));",""),
('9 exit ignores gates',C,"gates.reduce((m, g) => (g.ok === false ? Math.max(m, g.code || 2) : m), 0)","0"),
('10 unknown size dropped',C,"if (size && !sizes.includes(size)) return","if (false) return"),
('7 fixture: no floor',C,"D.FLOOR[\"blood\"][1] - 0.01","0.05"),
('stage: a hand-made box',G,"const SP_ = 0;",None)]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR='/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp27')
for n,f,a,b in M:
    s=open(f,encoding='utf-8').read()
    if b is None: m=s+"\nconst zz = () => new THREE.BoxGeometry(1, 1, 1);\n"
    else:
        assert s.count(a)==1,(n,s.count(a)); m=s.replace(a,b)
    try:
        open(f,'w',encoding='utf-8').write(m)
        r=subprocess.run(['python3','-B','tests/test_hollow_tools.py'],capture_output=True,text=True,env=env)
        F=[l for l in r.stdout.splitlines() if l.startswith('FAIL')]
        print(n,'rc',r.returncode,'fails',len(F),'|',F[0][:150] if F else (r.stderr[-200:] or 'STAYED GREEN'),flush=True)
    finally: open(f,'w',encoding='utf-8').write(s)
