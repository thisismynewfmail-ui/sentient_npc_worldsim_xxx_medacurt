from vp import *
from sentient.world import blocks as B
C={0:'.',None:' ',B.HOLLOW_LAMP:'*',B.HOLLOW_BARS:'|',B.HOLLOW_STAIRS:'/',B.HOLLOW_GRATE:'+',B.HOLLOW_DECK:'=',B.HOLLOW_VEIN:',',B.HOLLOW_BONE:'B',B.HOLLOW_CONDUIT:'o',B.HOLLOW_DOOR:'D',B.HOLLOW_RESIN:'%'}
s,v=sys.argv[1:3]; h=pickle.load(open('%s/%s_harvest_%s.pkl'%(O,s,v),'rb')); g=h.g
print(h.yard, h.rooms['yard'],h.rooms['yard_gallery'])
Y=h.yard['box']
for y in map(int,sys.argv[3].split(',')):
    print('y',y); print('    '+''.join(str(x%10) for x in range(Y[0]-8,Y[2]+3)))
    for z in range(Y[1]-14,Y[3]+3): print('%3d '%z+''.join('r' if (x,y,z) in h.reserved and g.get(x,y,z)==0 else C.get(g.get(x,y,z),'#') for x in range(Y[0]-8,Y[2]+3)))
