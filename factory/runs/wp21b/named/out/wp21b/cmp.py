import sys,json; sys.path.insert(0,sys.argv[1])
from sentient.hollow import devices as D
J=json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/design/controls.json"))
def find(o,k):
    if isinstance(o,dict):
        if k in o and isinstance(o[k],dict) and "verbs" in o[k]: return o[k]
        if o.get("kind")==k or o.get("key")==k or o.get("id")==k:
            if "verbs" in o: return o
        for v in o.values():
            r=find(v,k)
            if r: return r
    if isinstance(o,list):
        for v in o:
            r=find(v,k)
            if r: return r
for k in "berth frame cocoon cradle loom memory organ dynamo maw echo vine skinvat rest nexus".split():
    c=D.KINDS[k].controls; d=find(J,k)
    vs=getattr(c,"verbs",None)
    ids={v.id:(v.cls if hasattr(v,"cls") else v.kind) for v in vs} if vs else {}
    dv=d and d["verbs"]
    dids={(v.get("id") or v.get("key")):v.get("class",v.get("cls")) for v in dv} if isinstance(dv,list) else ({a:(b.get("class") if isinstance(b,dict) else b) for a,b in dv.items()} if dv else None)
    print(k, "OURS",ids); print("   DESIGN",dids); 
    print("   seqs",[s.id for s in (c.seqs or ())],"presets",list(c.presets or {}),"logs",len(c.logs or {}),"cos",len(c.cos or ()),"exp",c.exposure,"dials",[x.id if hasattr(x,'id') else x for x in (getattr(c,'dials',None) or ())])
