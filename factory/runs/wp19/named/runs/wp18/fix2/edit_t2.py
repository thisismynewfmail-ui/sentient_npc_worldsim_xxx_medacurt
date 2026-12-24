"""the suite: the ring against the loom's own bones (edit_f3r), and two places moved so that they no longer meet the preview's changes"""
import subprocess, sys
root=sys.argv[1] if len(sys.argv)>1 else '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2'
subprocess.run([sys.executable,'-B','/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/fix2/edit_f3r.py',root],check=True)
p=root+'/tests/test_hollow_factory_client.py'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100])
    s=s.replace(a,b)
rep("""// variant (the static body, its batch and its warm-up per kind:variant, from tile.g), origin (the model's point that stands
// on tile.g.ax), atOf (the middle from tile.g), sig (the hub signals), hx (per-slot extras for her pose) and sound.fn (another
// kind's sound) - on the synthetic kinds
""","""// variant (the static body, its batch and its warm-up per kind:variant, from tile.g), atOf (the middle from tile.g), sig
// (the hub signals), hx (per-slot extras for her pose) and sound.fn (another kind's sound) - on the synthetic kinds
""")
hung='''        hung = {k: r["hung"] for k, r in E.items()}
        hb = ["%s %s" % (k, h) for k, h in hung.items() if h[1] != h[0] or h[2] or bool(h[3]) != bool(h[0])]
        check(not hb and sum(h[0] > 0 for h in hung.values()) >= 6, "what a kind hangs on her joints (cuffs, a mask, tendrils, a lens) stays as it breaks with her in "
              "it, is gone once she is out of it and there again when it is mended round her (%s; %s)" % (hb[:3], {k: h[0] for k, h in hung.items() if h[0]}))
'''
rep(hung,'')
rep('''        check(not impbad, "in the beacon tier a kind draws only its beacons (%s)" % impbad)
''','''        check(not impbad, "in the beacon tier a kind draws only its beacons (%s)" % impbad)
        hung = {k: r["hung"] for k, r in E.items()}
        hb = ["%s %s" % (k, h) for k, h in hung.items() if h[1] != h[0] or h[2] or bool(h[3]) != bool(h[0]) or (k in HANG and not h[0])]
        check(not hb, "what a kind hangs on her joints (cuffs, a mask, tendrils, a lens) stays as it breaks with her in it, is gone once she is out of it "
              "and there again when it is mended round her (%s; %s)" % (hb[:3], {k: h[0] for k, h in hung.items() if h[0]}))
''')
rep('''CLASS_VERTS = {''','''HANG = ("berth", "frame", "loom", "memory", "organ", "dynamo", "echo")       # the kinds that hang something on her joints
CLASS_VERTS = {''')
open(p,'w',encoding='utf-8').write(s)
