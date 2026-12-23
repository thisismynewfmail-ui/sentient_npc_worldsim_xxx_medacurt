import sys,os
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
import kinds as K
ctx=K.Ctx("bellows",1234)
bed=ctx.bed().equip()
her=bed.put("rested")
for t in range(12):
    her.set(thirst=0.58)
    bed.run(1.0)
    print(t, round(her.body.thirst,3), her.ah.get("ease"), her.ah.get("evt"), [e for e in her.events][-3:], bed.dev["proc"]["s"][0], bed.dev["st"])
