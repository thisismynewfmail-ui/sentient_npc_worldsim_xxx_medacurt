import sys; sys.path[:0]=['tests','.']
import kinds as K
from sentient.hollow import economy as ECO
c=K.Ctx('orrery',seed=3); b=c.bed(mind=False); b.put('rested')
for i in range(3):
    b.run(50.0)
    print('stock',ECO.stock_of(b.hive,'haem'),'made',b.made('haem'),'tray',b.tray('haem'),'goods',b.goods('haem'),'gained',b.gained('haem'),{k:v for k,v in b.tally.items() if k[1]=='haem'},'debt',b.eco.get('debt'),'day',{k:(v or {}).get('haem') for k,v in b.eco.items() if isinstance(v,dict) and 'haem' in v})
