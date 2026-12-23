"""The hooks' and the spent checks as the first full run read them: an error is told by the line that raised it (one stand-in error a
hook); a stock's maker is worked to the clock before its make is compared (near, the cursor's last turn is a second or two back)."""
import sys
W = sys.argv[1].rstrip("/") + "/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()
for a, b in (('''        def broken(self, *a):
            raise ValueError("a kind's own arithmetic")
''', '''        def broken(self, *a):
            raise ValueError("a kind's own arithmetic")

        def broken_power(self, *a):                             # (an error is told once for the line that raised it)
            raise ValueError("a kind's own power")

        def broken_reach(self, *a):
            raise ValueError("a kind's own reach")
'''), ('''        type(D.KINDS["tk_strides"]).eco_power = broken
''', '''        type(D.KINDS["tk_strides"]).eco_power = broken_power
'''), ('''        type(D.KINDS["tk_hum"]).eco_reach = broken
''', '''        type(D.KINDS["tk_hum"]).eco_reach = broken_reach
'''), ('''                    if fetched:
                        from sentient.hollow import background as BG
                        m = BG.move(''', '''                    if fetched:
                        m = BG.move('''), ('''                    HS.run(H, hive, 240.0, dt=dt)
                    out[dt] = round(hive["eco"]["stats"]["made"].get(res, 0.0) - m0, 4)
''', '''                    HS.run(H, hive, 240.0, dt=dt)
                    BG.work_one(H, hive, dev, H.now())          # (near, the cursor's last turn at it is a second or two back)
                    out[dt] = round(hive["eco"]["stats"]["made"].get(res, 0.0) - m0, 4)
'''), ('''    """A woman past her machine's own stop, or past her session's end, is no worker any more."""
''', '''    """A woman past her machine's own stop, or past her session's end, is no worker any more."""
    from sentient.hollow import background as BG
''')):
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok", W)
