"""The first two sections, the watchers of the Mask printed. argv: any | people"""
import importlib.util, os, sys, re
ROOT=os.getcwd(); sys.path.insert(0,ROOT); src=open("tests/test_hollow_town_watch.py",encoding="utf-8").read()
who=os.environ.get("WHO","people")
if who=="any":
    src=src.replace('''if not o.d.get("species") and not o.d.get("android") and o.alive and
           not o.d.get("taken") and o.age >= 12][:4]''','''if not o.d.get("species") and o.alive and
           not o.d.get("taken") and o.age >= 12][:4]''')
src=src.replace('''    su = [float((((o.d.get("hw")''','''    from sentient.hollow import masked
    print("PROBE", masked(mgr.active[mid]), [(o.id,o.name,bool(o.d.get("android")),o.sleeping,o.body.unconscious,(o.d.get("aware")or{}).get(mid),[k for k in (o.d.get("hw") or {})],round(math.dist(o.pos,mgr.active[mid].pos),1),[round(v,1) for v in o.pos], (o.d.get("android") or {}).get("mode"), getattr(o,"thing",None)) for o in obs], flush=True)
    su = [float((((o.d.get("hw")''',1)
f=os.path.join(ROOT,"tests","test_hollow_town_watch.py")
src=src.replace("    def each(i):\n        mm = mgr.active.get(mid)\n","    def each(i):\n        mm = mgr.active.get(mid)\n        if i % 100 == 50: print('P2', i, [(o.name, (o.debug or {}).get('light'), ((o.d.get('hw') or {}).get('susp') or {}).get(mid), (o.d.get('aware') or {}).get(mid), o.sleeping, o.body.unconscious, bool(o.d.get('ahold') or o.d.get('collar'))) for o in obs], mm.d['hollow'].get('mask'), H.watch.towns.get(s.meta['start_town'],{}).get('alert'), flush=True)\n",1)
if __name__=="__main__":
    import types, multiprocessing, sentient.hollow.town_watch as TW
    o0=TW.TownWatch._saw_mask if hasattr(TW,'TownWatch') else None
    C=[c for c in vars(TW).values() if isinstance(c,type) and hasattr(c,'_saw_mask')][0]; o0=C._saw_mask; cnt=[0]
    def sm(self,n,pc,now):
        cnt[0]+=1
        if cnt[0]%60==1: print('PC',cnt[0],n.name,pc.get('mask'),pc.get('dist'),(n.debug or {}).get('light'),flush=True)
        return o0(self,n,pc,now)
    C._saw_mask=sm
    T=types.ModuleType("ttw"); T.__file__=f; exec(compile(src,f,"exec"),T.__dict__)
    T.SECTIONS=T.SECTIONS[:2]; sys.exit(T.main())
