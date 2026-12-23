import subprocess,sys
sys.path.insert(0,".")
from sentient.hollow import kindspec as KS, captive_mind as CM
for b in subprocess.check_output(["git","for-each-ref","--format=%(refname:short)","refs/heads/fp"],text=True).split():
    if not b.startswith("fp/d") or "-" not in b: continue
    k=b.split("-",1)[1]; ns={"__name__":"x"}
    try:
        exec(subprocess.check_output(["git","show",f"{b}:sentient/hollow/kspec/{k}.py"],text=True),ns); R=ns["ROW"]
    except Exception as e: print("exec",k,repr(e)[:90]); continue
    try: KS._mind(k+".mind",R.get("mind")); m="ok"
    except ValueError as e: m="BAD "+str(e)[:150]
    print(k,m,"| slots",R.get("slots"),R.get("social"),"amb",(R.get("amb") or {}).get("sight"))
