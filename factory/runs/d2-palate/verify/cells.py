import sys,json,random,os
sys.path.insert(0,'.')
from sentient.life.npc import make_npc,NPC
COIL=1.0
V='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/'
def w(n,cells,cols=3): json.dump({'cells':cells,'cols':cols},open(V+n+'.json','w'))
her=dict(t=[0,1.25,-0.2],d=2.1,az=0.45,el=0.05)
w('p1',[dict(label='from the front',az=0),dict(label='her left',az=-1.2),dict(label='her right',az=1.3),
 dict(label='behind',az=3.14),dict(label='above',az=0.4,el=0.9,d=6),dict(label='low front',az=-0.3,el=-0.1,d=4.5),
 dict(label='front night',az=0,night=1),dict(label='her left night',az=-1.2,night=1),dict(label='behind night',az=2.6,night=1)])
w('p2',[dict(label='sour',st={'sour':1,'bt':.6},night=1),dict(label='home gold',st={'home':1,'bt':.8,'cup':1},night=1,n=80),dict(label='off (on 0)',st={'on':0},night=1),
 dict(label='pw 0',tile={'pw':0},night=1),dict(label='broken',st={'broken':1},night=1),dict(label='fault',st={'fault':1},night=1),
 dict(label='empty tray full gel+salt',st={'gel':1,'salt':10,'bt':1},night=1,empty=1),dict(label='gut look red, coil 0, crust 0',cfg={'gut':'#ff3020','coil':0,'crust':0},st={'salt':10},night=1),dict(label='default same',st={'salt':10},night=1)])
modes=[('endure cup',dict(m='endure'),1),('resist cup',dict(m='resist',sg=.45),1),('defiant cup',dict(m='defiant'),1),('relive home',dict(m='relive'),0),('sag',dict(m='sag',sa=.8),0),('watch',dict(m='watch'),0),('struggle',dict(m='struggle',sg=1),1),('despair doze',dict(m='doze',sa=.6),0),('despair',dict(m='despair',sa=.6),0)]
w('p3',[dict(label=l,hold=h,st={'cup':c,'home':1 if 'home' in l else 0},n=90,**her) for l,h,c in modes])
def app(seed,h,style,ln,skirt,build=0):
    d=make_npc(random.Random(seed),'t%d'%seed,None,None,culture='elder',sex='f',age=30,wealth_tier=3)
    a=NPC(d).appearance(); a['h']=h; a['hairstyle']={'style':style,'length':ln,'facial':'none'}; a['build']=build; a['face']['hips']=.9
    if skirt: a['outfit']['outer_bottom']=dict(a['outfit'].get('outer_bottom') or {'n':1,'q':3,'slot':'outer_bottom','col':'#5a2030','col2':'#e8e4dc','pat':'solid','seed':3},k=skirt,name='s')
    return a
from sentient.items import clothing as C
sk=[k for k in C.client_templates() if 'skirt' in k or 'gown' in k or 'dress' in k]
print(sk[:60])
long=[k for k in sk if 'long' in k or 'gown' in k] or sk
sel=sys.argv[1] if len(sys.argv)>1 else long[0]
cs=[]
for h in (1.5,1.67,1.92):
    for st,cup in ((0,0),(1,1)):
        cs.append(dict(label='%.2f long hair %s cup %d'%(h,sel,cup),app=app(int(h*100),h,'loose','long',sel,.6),st={'cup':cup},n=90,**her))
cs2=[dict(label=c['label']+' side',app=c['app'],st=c['st'],n=90,t=[0,0.9,-0.2],d=2.8,az=1.4,el=0.1) for c in cs[1::2]]
w('p4',cs+cs2)

w('q1',[dict(label='saddle t%d'%i,t=[1.9,1.2,.3],d=3.2,az=1.1,el=.05,n=(30 if i else 60),night=0) for i in range(9)])
w('q2',[dict(label='top windows t%d'%i,t=[0.2,2.4,.4],d=2.4,az=.15,el=-.05,n=30,night=i>4) for i in range(6)]+[dict(label='low window',t=[1.6,1.2,.5],d=1.8,az=.5,el=0,n=30,night=1),dict(label='raw window',t=[-1.7,1.2,.5],d=1.8,az=-.2,el=0,n=30,night=1),dict(label='trough and hand',t=[-.45,.8,-.2],d=1.0,az=-.8,el=.3,n=30)])
w('q3',[dict(label=l,tile={'g':g},night=n,az=a,d=6.5) for l,g,n,a in (('seg0',{'seg':0},0,.2),('seg2',{'seg':2},0,.2),('seg1 chute',{'seg':1,'chute':1},0,-.3),('seg0 night',{'seg':0},1,.2),('seg2 chute night',{'seg':2,'chute':1},1,-.6),('chute side',{'seg':1,'chute':1},0,-1.2))])

lw=dict(t=[1.6,1.2,.5],d=1.8,az=.5,el=0,n=30,cfg={'coil':COIL})
w('r1',[dict(label='low window as shipped',**lw),dict(label='web drawn before the panes',webfirst=1,**lw),dict(label='without the web',noweb=1,**lw)]+
 [dict(label='default coil look, +%.2f s'%(i*.17),t=[0.2,2.4,.4],d=2.6,az=.15,el=-.05,n=(5 if i else 26),night=1,cfg={'coil':COIL}) for i in range(9)])
