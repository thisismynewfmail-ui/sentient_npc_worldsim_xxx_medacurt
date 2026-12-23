import json,sys
V=sys.argv[1]
S=[0,.95,-.45,3.0,.75,.2]; SIDE=[0,.95,-.45,2.7,1.57,.1]; FR=[0,.95,-.6,3.0,0.0,.25]; BK=[0,.8,0,3.0,2.6,.35]; TOP=[0,.95,-.5,2.6,.5,1.2]
CL=[0,1.05,-.45,1.5,.95,.35]; LOW=[0,.4,-.2,2.0,1.1,.05]
json.dump([dict(t="front three-quarter day",c=S),dict(t="right side",c=SIDE),dict(t="front",c=FR),
 dict(t="behind, cradle",c=BK,sp=1),dict(t="above",c=TOP),dict(t="stool and footrest",c=LOW),
 dict(t="behind night",c=BK,sp=1,night=1),dict(t="front night",c=FR,night=1),dict(t="empty day",c=S,empty=1)],open(V+"/p1.json","w"))
json.dump([dict(t="1.50 skirt weave",h=1.5,look="skirt",c=CL),dict(t="1.80 broad despair sa1",h=1.8,look="broad",m="despair",sa=1,c=CL),dict(t="1.92 dress stitch",h=1.92,look="dress",c=CL,st=dict(sk=3)),
 dict(t="1.92 broad panic",h=1.92,look="broad",m="panic",sg=.6,c=CL),dict(t="1.50 broad despair",h=1.5,look="broad",m="despair",sa=1,c=CL),dict(t="defiant carve fd .2",m="defiant",fd=.2,st=dict(sk=1),c=CL),
 dict(t="rest 1.50 skirt",h=1.5,look="skirt",m="watch",st=dict(rest=1),c=CL),dict(t="rest 1.92 broad",h=1.92,look="broad",m="watch",st=dict(rest=1),c=CL),dict(t="rest 1.67 side",m="watch",st=dict(rest=1),c=SIDE)],open(V+"/p2.json","w"))
json.dump([dict(t="work rec .1",c=S,st=dict(rec=.1),night=1),dict(t="work rec 1",c=S,st=dict(rec=1),night=1),dict(t="scrambled",c=S,st=dict(rec=0,scr=1),night=1),
 dict(t="resting",c=S,st=dict(rest=1),m="watch",night=1),dict(t="pw 0",c=S,pw=0,night=1),dict(t="on false",c=S,st=dict(on=False),night=1),
 dict(t="scrambled day close reel",c=[0,1.1,-1.2,1.3,.7,.2],st=dict(rec=0,scr=1)),dict(t="sleeve red cfg night",c=S,cfg=dict(sleeve="#ff3010"),night=1),dict(t="cradle close",c=[-.98,.8,.42,1.2,3.6,.25],sp=1)],open(V+"/p3.json","w"))
