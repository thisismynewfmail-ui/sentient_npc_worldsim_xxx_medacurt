import sys
p=sys.argv[1]+'/tools/hollow_devices_gallery.mjs'; s=open(p).read()
i=s.index("  setReg({ clothes"); j=s.index("\n",i)
s=s[:j]+"\n  { const sp = await import('/js/sprites.js'); try { sp.initSprites({ clothes: data.clothes || {}, items: data.items || {}, blocks: data.blocks }, null); } catch (e) { console.warn('sprites', e); } }"+s[j:]
js=open(sys.argv[2]).read()
k=s.index("  G.rows = async (kind) =>")
s=s[:k]+js+s[k:]
open(p,'w').write(s)
