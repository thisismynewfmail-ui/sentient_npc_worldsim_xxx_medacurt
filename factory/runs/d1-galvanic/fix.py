B="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/draft/"
def ed(f,prs):
    s=open(B+f).read()
    for a,b in prs:
        assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
    open(B+f,"w").write(s)
ed("sentient/hollow/dev_galvanic.py",[('def load(share, near, helped):','''def sharer(ah):
    """How much of a neighbour's weight she takes on (kindspec.will, flag share); out of the world SHARE_BG on the whole."""
    return KS.will(ah, "share", SHARE_BG)


def load(share, near, helped):'''),
('KS.will(e["ah"] if e["world"] else None, "share", SHARE_BG)','sharer(e["ah"] if e["world"] else None)'),
("    load(share, near, helped)","    sharer(ah)                how much of her weakest neighbour's weight she takes on\n    load(share, near, helped)")])
ed("sentient/hollow/kspec/galvanic.py",[('"readers": {"share": "load",','"readers": {"share": "sharer",')])
