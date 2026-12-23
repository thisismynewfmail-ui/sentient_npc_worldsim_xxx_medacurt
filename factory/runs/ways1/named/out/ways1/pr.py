from lib import *
import time, collections
class H: pass
def mk(p):
    h=H(); h.reach=p['_reach']; h.g=p['grid']; h.rooms=p['rooms']; h.specs=G2.specs_of(p); h.devices=p['devices']; h.tubes=p['tubes']; h.stairs=p['stairs']; h.tanks=p['tanks']; h.size=p['size']; h.stations=p['stations']; h.alcoves=p['alcoves']; h.yard=p.get('_yard')
    return h
def run(p, only=None, verbose=1):
    h=mk(p); t=time.process_time(); W.place(h); t=time.process_time()-t
    print('==',p['size'],p['doctrine'],'place %.2fs'%t,'ways',len(h.ways),'racks',sum(w['slots'] for w in h.ways if w['m']=='rack'),'st',sum(len(w['st']) for w in h.ways))
    for w in h.ways:
        if only and only not in w['id']: continue
        f=W.prove(h.way_space,w)+W.prove_rock(h.way_space,w)
        c=collections.OrderedDict()
        for r,s,x in f: c.setdefault((r,str(x)),[]).append(s)
        if verbose or f: print(w['id'],w['m'],'len %.1f'%w['len'],'slots',w['slots'],'rock',w['rock'],'st',len(w['st']),'FAULTS' if f else 'ok')
        for k,v in list(c.items())[:8]: print('     ',k,v[0],v[-1])
    ap=W.prove_apart(h.ways)
    seen=set()
    for a in ap:
        if (a[0],a[2]) not in seen: seen.add((a[0],a[2])); print('   MEET',a, sum(1 for b in ap if (b[0],b[2])==(a[0],a[2])))
    return h
if __name__=='__main__':
    for s in sys.argv[1].split(","): run(load(*s.split(":"))[0], sys.argv[2] if len(sys.argv)>2 else None)
