import sys
R=sys.argv[1]; sys.path[:0]=[R,R+'/tests']
import hollowstand as HS
from sentient.hollow import kindspec as KS, devices as DV, dev_bloom as B
H=HS.stand_h(); hive=HS.v2_hive(H)
dev=HS.device(H,hive,'bloom',deck=2)
print('st of a new machine', dev['st'])
k=DV.KINDS['bloom']
now=H.now()
n=HS.woman(H,'w1',med={"mob":{"t":now-48*50,"n":0,"last":None,"bar":False}})
HS.hold_in(H,hive,dev,n)
ah=n.d['ahold']
k.on_enter(H,hive,dev,0,n,ah,now)
def go(s):
    for _ in range(s):
        H.s.clock.t+=1; k.tick(H,hive,dev,0,n,ah,1.0,H.now()); k.work(H,hive,dev,1.0,H.now())
def show(w):
    s=dev['proc']['s'][0]; st=dev['st']
    print('%-34s mob %.2f col %.2f sep %.2f | ml %.0f lines %s mode %s -> browser draws the two lines: %s'%(w,st['mob'],st['col'],st['sep'],s['ml'],s['lines'],s['mode'],st['mob']>.02))
go(20); show('collecting, 20 s')
k.do_ret(H,hive,dev,0,None,None,None); go(5); show('returning, 5 s')
go(15); show('returned')
k.do_withdraw(H,hive,dev,0,None,None,None); go(5); show('lines withdrawn, 5 s')
# cancel
dev2=HS.device(H,hive,'bloom',deck=2); n2=HS.woman(H,'w2',med={"mob":{"t":H.now()-48*50,"n":0,"last":None,"bar":False}}); HS.hold_in(H,hive,dev2,n2)
dev,n,ah=dev2,n2,n2.d['ahold']; k.on_enter(H,hive,dev,0,n,ah,H.now()); go(20)
k.do_cancel(H,hive,dev,0,None,None,None); go(3); show('cancelled, 3 s into the return')
# wither a ripe flask, then the least further growth
p=k.proc(dev); p['fl']=[1.0,0,0,0,0]; k.do_wither(H,hive,dev,0,None,None,None); print('withered', dev['st']['wth'], p['fl'][0]); k.set_cells(H,hive,dev,p,0.001); print('after 0.001 of growth wth', dev['st']['wth'])
