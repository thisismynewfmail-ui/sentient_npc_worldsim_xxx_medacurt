p='web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a)); s=s.replace(a,b)
i=s.index('    // 3. the boughs: high, stirring;'); j=s.index('  },\n};\nexport default KIND;')
body=s[i:j]
def cut(a,b): return body[body.index(a):(body.index(b) if b else len(body))]
b3=cut('    // 3.','    // 4.'); b4=cut('    // 4.','    // 6.'); b6=cut('    // 6.','    // 7.'); b8=cut('    // 7.',None)
ded=lambda t:'\n'.join(l[2:] if l.startswith('  ') else l for l in t.split('\n'))
s=s[:i]+'    boughs(D, dev, v, f); wheel(D, dev, v, f); bole(D, dev, v, f); ties(D, dev, v, f);\n'+s[j:]
head='''  const st = dev.st, s = v.s, n = v.n, dt = f.dt, run = st.on !== false ? dev.pwK : 0;
'''
b8=b8.replace('m = D._model(f.occ[0])','')
fns='''// ---- the frame's parts, near her: small functions that take only objects (nothing they work out is boxed on the way)
function boughs(D, dev, v, f) {
'''+head+ded(b3)+'''}

function wheel(D, dev, v, f) {
'''+head.replace(', run = st.on !== false ? dev.pwK : 0','')+ded(b4)+'''}

function bole(D, dev, v, f) {
'''+head+ded(b6)+'''}

function ties(D, dev, v, f) {
  const st = dev.st, s = v.s, m = D._model(f.occ[0]);
'''+ded(b8)+'''}

'''
k=s.index('const KIND = ') if 'const KIND = ' in s else s.index('export const KIND')
k=s.rfind('\n\n',0,k)+2
s=s[:k]+fns+s[k:]
open(p,'w').write(s)
