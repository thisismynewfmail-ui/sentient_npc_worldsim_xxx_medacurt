import sys, pickle, math
sys.path.insert(0,'/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1')
from sentient.hollow import hive_gen2 as G2, ways_path as WP
from sentient.hollow.hive2 import ways as W
O='/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1'
def load(s,d='harvest'):
    p=pickle.load(open('%s/%s_%s.pkl'%(O,s,d),'rb'))
    if not hasattr(p,'_'): pass
    sp=W.Space(p['grid'],p['rooms'],G2.specs_of(p)+[d for d in p['devices'] if not d.get('parts')],p['tubes'],p['stairs'],p['tanks'],p['_reach'])
    return p,sp
def rng(sp,x,z,y,m='rack'):
    """allowed rail heights range at lattice pt (x,z) (integers) around y: tries heights"""
    out=[]
    for yy in ys: pass
def ok(sp,x,z,y,m='rack'):
    w={'m':m,'loop':False,'pts':[[x-.05,y,z,0],[x+.05,y,z,0]]}
    w2={'m':m,'loop':False,'pts':[[x,y,z-.05,0],[x,y,z+.05,0]]}
    return not W.prove(sp,w) and not W.prove(sp,w2)
def amap(sp,room,p,hs,m='rack',pad=0):
    b=p['rooms'][room]['box']; F=b[1]
    print(room,b,'floor',F,'heights',hs)
    print('      '+''.join('%-2s'%(str(x)[-2:]) if x%2==0 else '  ' for x in range(b[0],b[3]+2)))
    for z in range(b[2]-pad,b[5]+2+pad):
        r=''
        for x in range(b[0]-pad,b[3]+2+pad):
            c='.'
            for i,hh in enumerate(hs):
                if ok(sp,x,z,F+hh,m): c='abcdefghijkl'[i]; 
            r+=c+' '
        print('%5d '%z+r)
