from h import *
GH=50.0
for mass in (44.0,50.0,57.0):
  for sc in (1,20,40,60,200):
    for l in (0.0,0.05):
      c=ctx(); b=c.bed(mind=False); h=b.put("rested",mass=mass,blood_loss=l)
      w=[0]
      def u(_):
          if h.held: w.append(loss(h,b))
          return False
      b.run(400.0,scale=float(sc),until=u)
      print("mass %.0f bmax %.0f scale %d start loss %.2f: peak loss %.4f held %s hb %.3f"%(mass,h.body.blood_max,sc,l,max(w),h.held,h.med['hb']))
