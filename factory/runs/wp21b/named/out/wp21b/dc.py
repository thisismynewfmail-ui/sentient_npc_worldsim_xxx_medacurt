import sys; R=sys.argv[1]; sys.path.insert(0,R+"/tests"); sys.path.insert(0,R)
s=open(R+"/tests/test_hollow_cantor2.py").read()
a="""        s = C.snapshot(H, hive, H.now(), cs)
        c = next("""
assert a in s
s=s.replace(a,"""        s = C.snapshot(H, hive, H.now(), cs)
        print("DBG", H.now(), sm.get("taken"), sm.get("med"), [x["nid"] for x in s["cands"]], BG.pending(hive, nid), fr["st"], fr.get("proc"))
        c = next(""")
s=s.replace('__file__','"%s/tests/test_hollow_cantor2.py"'%R)
g={"__name__":"x"}; exec(compile(s,"t","exec"),g); g["w_draw_clock"]()
