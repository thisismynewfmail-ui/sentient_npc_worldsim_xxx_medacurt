import sys, os, json; sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),'tests')]
import kinds as K
ctx=K.Ctx('orrery',1)
bed=ctx.bed(); her=bed.put('rested'); bed.run(60)
import copy
def tile(tag):
    pass
    print(tag, 'st',json.dumps(bed.dev['st']), 'lines', bed.k.look(bed.dev,0)['lines'], 'occ', bed.dev['occ'])
tile('running')
for v in ('clamp','ret'):
    print(v, bed.act(v,0)); bed.run(1); tile(v)
bed.run(40); tile('home')
print(bed.act('withdraw',0)); bed.run(1); tile('withdrawn'); bed.run(20); tile('withdrawn+20')
# order of fx and tile push for a new flask
bed=ctx.bed(); her=bed.put('rested'); bed.run(20); bed.tray('haem',1.99); bed.run(2)
n=len(bed.sent); bed.run(60)
for x in bed.sent[n:]:
    m=x if isinstance(x,dict) else x[-1] if isinstance(x,(tuple,list)) else x
    if isinstance(m,dict) and (m.get('kind')=='hollow_flask' or m.get('t') in('hdev_state','hdev')): print(m.get('t'),m.get('kind'), str(m.get('rt','')), json.dumps(m.get('tile',{}).get('st')) if m.get('tile') else '')
