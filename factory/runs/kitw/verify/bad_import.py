import sys, os, subprocess, tempfile
W=os.getcwd()
MODS=["captive_mind","social","alien_lines","holds","hooks","dev_echo","devices","ambient","panel_text","panel","manager"]
kinds={"slip":"LINES = {{\n","long":'LINES = {"badk.enter": [("%s","b")]}\n'%("x"*130),"done":"DONE = 5\n","none":"LINES = 3\n","raise":"raise SystemError('x')\n"}
for kn,src in kinds.items():
    d=tempfile.mkdtemp(); open(d+"/badk.py","w").write(src)
    for m in MODS:
        c="""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=[%r]
import importlib, sentient.hollow.klines as K
K.__path__.insert(0,%r); K.KINDS=tuple(K.KINDS)+("badk",)
importlib.import_module("sentient.hollow.%s")
from sentient.hollow import captive_mind as CM
print("ok", bool(CM._cl()), CM._line(None,"frame.struggle",None)[:30])
"""%(W,d,m)
        p=subprocess.run([sys.executable,"-B","-c",c],capture_output=True,text=True)
        print(kn,m,p.stdout.strip() or "FAIL "+p.stderr.strip().split("\n")[-1][:140], [l[:110] for l in p.stderr.split("\n") if "goes without" in l][:1] if p.returncode==0 else "")
