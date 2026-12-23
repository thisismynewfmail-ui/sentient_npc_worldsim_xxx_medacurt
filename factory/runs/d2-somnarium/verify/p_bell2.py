from common import *
# real roster over real shifts: which group lies in the beds, which group the module's bell and call-up look for
now=A.shift_start(A.shift_n(400000.0))+350.0+7*50-350+5
n=A.shift_n(now); c=ctx(1); bed=c.bed(); 
for name,g in (("the group that just came off work (what alloc.rosters puts to bed)",(n-1)%3),("the group whose shift is next",(n+1)%3)):
    bed=c.bed(); her=bed.put("rested"); n0=A.shift_n(bed.now)
    G=(n0-1)%3 if "just" in name else (n0+1)%3
    bed.eco["shift"].update(cut=False,roster={"loom":[[her.nid] if i==G else [] for i in range(3)]})
    end=A.shift_start(n0+1)
    bed.run(end-bed.now-20); d=bed.dev["proc"]["due"]; bed.run(30)
    print(name,": due before the bell",d,"| shift event at the bell","shift" in her.events)
