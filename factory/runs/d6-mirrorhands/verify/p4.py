import json,sys
V=sys.argv[1]
A=[0,1.1,-.7,1.6,0.0,.75]; C=[0,1.15,-.4,1.3,1.2,.3]; FR=[0,.75,-.9,2.4,0,.1]
json.dump([dict(t="1.67 weave from above front",c=A),dict(t="1.92 broad knead above front",h=1.92,look="broad",st=dict(sk=2),c=A),dict(t="1.67 stitch above front",st=dict(sk=3),c=A),
 dict(t="1.80 broad carve struggle",h=1.8,look="broad",m="struggle",sg=1,st=dict(sk=1),c=C),dict(t="1.67 slim stitch face",look="slim",st=dict(sk=3),c=C),dict(t="1.92 broad false knead",h=1.92,look="broad",fd=.2,st=dict(sk=2),c=C),
 dict(t="front low",c=FR),dict(t="front low night",c=FR,night=1),dict(t="seat gap",c=[0,.62,-.05,1.0,1.57,0.0])],open(V+"/p4.json","w"))
