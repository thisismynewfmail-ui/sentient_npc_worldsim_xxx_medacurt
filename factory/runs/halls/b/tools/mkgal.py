# T's sheet tool as it stands now, with a table of cameras of my own (--cams <file>: names or halls in --halls pick from it)
import re
W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-halls'; T='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/b/tools/'
s=open(W+'/tools/hollow_halls_gallery.mjs').read(); o=open(T+'gal_old.mjs').read()
a="const HERE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');"; assert a in s; s=s.replace(a,"const HERE = '%s';"%W)
i=o.index("function chosen(plan) {\n  if (args.cams) {"); j=o.index("function chosen0(plan) {"); assert s.count("function chosen(plan) {")==1
s=s.replace("function chosen(plan) {",o[i:j]+"function chosen0(plan) {"); open(T+'gal.mjs','w').write(s)
