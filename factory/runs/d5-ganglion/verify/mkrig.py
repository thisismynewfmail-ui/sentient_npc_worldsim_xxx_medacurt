import sys
W,V=sys.argv[1:3]
s=open(W+'/tools/hollow_devices_gallery.mjs').read()
s=s.replace("const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');","const ROOT = %r;"%W)
# no grey anchor block (kitc takes it away)
s=s.replace("  const anchorMesh = (kind, x, y, z) => {","  const anchorMesh = (kind, x, y, z) => { if (opt.w) return;")
# cells of my own
a=s.index("  G.sheet = async (kind) => {"); b=s.index("  // ---------------------------------------------------------------------------------------------- rows of a batched kind")
s=s[:a]+open(V+'/cells.js').read()+s[b:]
open(V+'/rig.mjs','w').write(s)
