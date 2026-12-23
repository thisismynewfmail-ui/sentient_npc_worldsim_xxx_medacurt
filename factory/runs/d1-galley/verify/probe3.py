import os,sys,json
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe2.py")).read().split('@part\ndef A()')[0])
from collections import Counter
@part
def Fl():
    "floor's ease by low blood"
    for f in (.70,.68,.64,.62):
        b=ctx.bed(mind=False); h=b.put("rested"); b.run(3.0); h.body.blood=h.body.blood_max*f; b.run(4.0)
        if h.held:
            v=vals(b,h.slot); say(f,"ease",h.ah.get("ease"),"rate",rate(b),"sr",b.dev["st"]["sr"],"st",v["h.state"],"word",v["word"],"toll",v["toll"],"pull",v["slots"][0]["f"],"b",v["stroke_b"])
        else: say(f,"let out")
@part
def Modes():
    "panel word for a woman whose oar the player shipped"
    b=ctx.bed(); hs=b.fill("rested",n=6); b.run(20.0); b.act("shipall"); c=Counter(); res=Counter(); f0=[h.ah.get("resist") for h in hs]
    for i in range(300):
        b.run(1.0)
        for h in hs:
            if G.look(b.dev,h.slot)["ship"]:
                c[(vals(b,h.slot)["h.who"]["doing"] if i%10==0 else None)]+=1
                res[bool(h.ah.get("resist"))]+=1
    c.pop(None,None); say(c,res)
@part
def Bare():
    "crown off, still seated: what she says / does"
    b=ctx.bed(); h=b.put("rested"); b.run(20.0); b.act("ship",h.slot); b.act("crown",h.slot); c=Counter()
    for i in range(200): 
        b.run(1.0); 
        if h.held: c[vals(b,h.slot)["h.who"]["doing"]]+=1
    say(c, h.said[-8:] if not callable(h.said) else 0)
@part
def Save():
    "a real mid-session save and load of devices: json round trip and carry on"
    b=ctx.bed(mind=False); h=b.put("rested"); b.eco["line"]["sap"]=.8; b.act("crack"); b.run(7); b.act("openv"); b.act("ship",h.slot); b.run(2)
    j=json.dumps(b.hive); b.hive["devices"][b.dev["id"]].update(json.loads(j)["devices"][b.dev["id"]]); b.run(2); say(b.dev["st"],G.look(b.dev,h.slot))
@part
def Jam():
    "overload/override -> crank; power dark; broken and regrown"
    b=ctx.bed(mind=False); hs=b.fill("rested",n=3); b.run(2); d=b.act("override",0); say("override",d.text,d.code,b.dev["st"],"held",[h.held for h in hs]); b.run(3); say(b.open_chores(),b.dev["st"]); say(b.do("restart")); b.run(2); say(b.dev["st"],[G.look(b.dev,i)["ship"] for i in range(3)],"rate",rate(b))
    b.bank(0.05,deck=b.dev.get("deck",3)); b.run(5); say("dark",b.dev["st"],"held",[h.held for h in hs],"rate",rate(b))
    b.bank(1.0,deck=b.dev.get("deck",3)); b.run(5); say("back",b.dev["st"],b.open_chores())
@part
def Unc():
    "uncouple: dial/ship; then break-away; hush events"
    b=ctx.bed(mind=False); h=b.put("rested"); b.run(2); say(b.act("uncouple").text); b.run(1); v=vals(b,0); say(v["word"],v["toll"],v["h.state"],b.open_chores()); 
    say("retune by p", b.k.retune(b.H,b.hive,b.dev,"p"))
