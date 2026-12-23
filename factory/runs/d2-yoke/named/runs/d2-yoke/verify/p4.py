from lib import *
import math
def errn(): return len(ERR)
ERR=[]
_r=errors.report
def rep(what,*a,**k):
    import traceback; ERR.append((what,traceback.format_exc()[-300:])); 
errors.report=rep
print('== P4 junk messages')
bed,a,b=pair()
p=bed.panel(slot=0)
base=copy.deepcopy(bed.state())
junk=[None,float('nan'),float('inf'),-1,99,1e99,'x',[],{},[[]],True,[float('nan')]*3,['bias',float('nan')],['bias',-5],['bias',2.0],['bias',0.1],['nope',.5],'\u0000'*10,[1]*5000,{'a':{}}]
verbs=['level','drink','true','speak','tap','free','both','sigil','foul','latch','miscount','lamp','scale','dial','ov_open','ov_push','retune','restart','ease','strap','__class__','do_foul',None,5,[],{}]
s0=(a.med['strain'],a.body.energy); okd=[]
for tab in p.tabs:
    p.focus(0,tab)
    for v in verbs:
        for ar in junk:
            for sl in (None,0,1,2,-1,'0',1.0,float('nan')):
                if v in('level','foul','free','both','latch','lamp','scale','drink','speak','tap'): 
                    if ar is None and sl in(None,0,1): continue
                r=p.raw(v,sl,ar,ph=random.choice([None,'down','up','zz',4]))
                if r.ok: okd.append((tab,str(v),str(sl),str(ar)[:30],r.code))
print('ok answers',set((x[1],x[3],x[4]) for x in okd)); print('errors',ERR[:5],len(ERR)); print('st',bed.dev['st'],bed.dev['occ'],bed.dev['proc'].get('fit'))
print('== hive verbs refused by player', bed.k.restart(bed.H,bed.hive,bed.dev,'p'), bed.k.restart(bed.H,bed.hive,bed.dev,None))
print('== P5 save round trip')
ERR.clear(); bed,a,b=pair(); bed.act('true'); bed.act('level'); bed.leave(a)
raw=json.dumps(bed.hive); print('json ok',len(raw)); h2=json.loads(raw); d2=h2['devices'][bed.dev['id']]; print(json.dumps(d2['proc'])[:500])
print('== P16 junk proc')
for j in [None,5,'x',[],{'s':None},{'s':5},{'s':'ab'},{'s':[None,None]},{'s':[5]},{'s':[{'nid':a.nid}]},{'s':[{},{},{}]},{'hand_to':'x','rest_to':None,'defy':5,'bond':'q','fit':float('nan')},{'defy':{'pair':None,'s':None,'shift':None}},{'defy':{'s':'x','shift':0,'pair':[1]}},{'hand_to':float('inf')},{'hand_to':1e18},{'cell_t':'x','halt_t':'y','rest_from':'z'}]:
    ERR.clear(); bed,a,b=pair(); bed.dev['proc']=copy.deepcopy(j)
    try:
        bed.run(5.0); bed.leave(b); bed.run(60.0); pv=bed.panel(slot=0).vals
        print(str(j)[:60],'errs',len(ERR),ERR[-1:] if ERR else '', bed.dev['st']['sr'],bed.dev['st']['lock'],'vals' if pv else 'NOVALS')
    except Exception as e: print(j,'RAISED',repr(e))
for j in [None,5,{},{'sr':'x','lock':None,'vlv':'q','bias':[],'cis':float('nan'),'car':{}}]:
    ERR.clear(); bed,a,b=pair(); bed.dev['st']=copy.deepcopy(j)
    try:
        bed.run(5.0); bed.leave(b); bed.run(60.0); pv=bed.panel(slot=0).vals
        print('st',str(j)[:60],'errs',len(ERR),ERR[-1:] if ERR else '', bed.dev['st'])
    except Exception as e: print('st',j,'RAISED',repr(e))
