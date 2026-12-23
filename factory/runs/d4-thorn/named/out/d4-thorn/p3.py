R='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-thorn/draft/'
p=R+'sentient/hollow/dev_thorn.py'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(a,s.count(a)); s=s.replace(a,b,n)
rep('''        st["clue"] = int(bool(pr.get("lt"))) + int(bool(pr.get("pn")))
''','''        st.setdefault("clue", 0)                                        # (the glyph's three rings: the panel engine writes them)
''')
rep('''        return clamp(f_(KS.will(ah, "flinch", 0.05)))''','''        return clamp(f_((ah.get("flinch") if isinstance(ah, dict) else None), ROW["mind"]["bg"]["flinch"]))''')
open(p,'w').write(s)
p=R+'sentient/hollow/kspec/thorn.py'; s=open(p).read()
rep('{"any": [[["dev.st.clue", ">=", 1]], [["dev.jam", "is", True]]]}','{"any": [[["dev.proc.lt", ">=", 1]], [["dev.jam", "is", True]]]}')
open(p,'w').write(s)
