import subprocess,sys
O="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-rv2/"; P=O+"priv/"
py="sentient/hollow/dev_tally.py"; js="web/js/hollow/kind_tally.js"
src={py:open(O+"dt.orig").read(),js:open(O+"kt.orig").read()}
M=[("quiet hush off",py,'''                r["hush"] = True                         # (F-6: it may''','''                pass                         # (F-6: it may'''),
("stray hush off",py,'''                r["hush"] = True                         # (F-6: whatever''','''                pass                         # (F-6: whatever'''),
("unhang off",py,"            self._unhang(H, hive, read)\n",""),
("carried not found",py,"        for u in keepers:\n            if math.dist","        for u in keepers if ent is not None else ():\n            if math.dist"),
("carried removes nothing/pop fooled",py,'        r["fooled"] = True\n',''),
("note dropped",py,'            r["note"] = " - "','            r["xnote"] = " - "'),
("bd stale",py,'        st["bd"] = _spare(dev)\n        return was','        return was'),
("power gate",js,"tg || dev.pw < 0.05 ? 0 : dev.pwK","tg ? 0 : dev.pwK"),
("broken lights",js,"if (dev.gBroken) lights(dev, v, 0); APPLY","APPLY"),
("columns",js,"* BARS > up + 0.01","* BARS > up + 1.01"),]
for n,f,a,b in M:
    assert src[f].count(a)==1,(n,src[f].count(a))
    open(P+f,"w").write(src[f].replace(a,b))
    r=subprocess.run([sys.executable,"-B","tests/test_hollow_kind.py","--kind","tally"],cwd=P,capture_output=True,text=True)
    print(n,"rc",r.returncode,[l[:150] for l in r.stdout.splitlines() if l.startswith("FAIL")][:2],flush=True)
    open(P+f,"w").write(src[f])
