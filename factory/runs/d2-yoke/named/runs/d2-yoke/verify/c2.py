import json
C=[]
def c(label,**k): C.append(dict(label=label,**k))
W=[6.0,1.2,0]
SK={'outfit':{'outer_bottom':{'k':'cloth:long_skirt','n':1,'q':2,'slot':'outer_bottom','col':'#5a3a48','col2':'#9a8a6a','pat':'solid','name':'x','seed':5},'outer_top':{'k':'cloth:frilly_blouse','n':1,'q':3,'slot':'outer_top','col':'#d8d0c0','col2':'#1a1a1a','pat':'solid','name':'y','seed':6}}}
def who(h,i,x=None): return [None,dict(i=i,app=dict(dict(h=h),**(x or {})))]
broad=dict(fat=.6,form='classic',hairstyle={'style':'long_straight','length':'long','facial':'none'},**SK)
# her far end = east slot 1 faces west(-x); front camera from -x side
import math
F=-math.pi/2+.5; S=0.0; B=math.pi/2+.3
for h,i,x,n in ((1.5,0,None,'trousers'),(1.67,2,None,'coat+skirt'),(1.92,2,broad,'broad skirt long hair')):
    c('%.2f %s down front'%(h,n),day=1,who=who(h,i,x),tgt=W,dist=2.6,az=F,el=.12,phase=3.14)
    c('%.2f %s up side'%(h,n),day=1,who=who(h,i,x),tgt=W,dist=2.6,az=S,el=.08,phase=0)
    c('%.2f %s down side'%(h,n),day=1,who=who(h,i,x),tgt=W,dist=2.6,az=S,el=.08,phase=3.14)
    c('%.2f %s back'%(h,n),day=1,who=who(h,i,x),tgt=W,dist=2.6,az=B,el=.25,phase=3.14)
b=who(1.92,2,broad)
def h(**k): return [k,k]
c('1.92 despair sa1',day=1,who=b,hold=h(m='despair',sa=1,sg=0),expr=[['sad',.9]]*2,tgt=W,dist=2.6,az=S,el=.08,phase=3.14)
c('1.92 defiant sg1 ',day=1,who=b,hold=h(m='defiant',sa=0,sg=1),expr=[['angry',.8]]*2,tgt=W,dist=2.6,az=F,el=.1)
c('1.67 scared startle endure',day=1,who=who(1.67,1),hold=h(m='endure',sa=.7,sg=.3),expr=[['scared',1]]*2,tgt=W,dist=2.6,az=F,el=.1)
c('1.67 carrying car=2',day=1,who=who(1.67,1),st=dict(car=2),hold=h(m='work',sa=.3),tgt=W,dist=2.6,az=S,el=.1,phase=3.14)
c('1.67 carried car=1',day=1,who=who(1.67,1),st=dict(car=1),hold=h(m='endure',sa=.8),tgt=W,dist=2.6,az=S,el=.1,phase=3.14)
c('talk',day=1,who=who(1.67,1),hold=h(m='talk'),tgt=W,dist=2.6,az=F,el=.1)
c('night at her end',who=who(1.67,1),tgt=W,dist=3.2,az=F,el=.15)
c('empty bar day',day=1,empty=[1],st=dict(lock=1,sr=0),tgt=W,dist=3,az=F,el=.1)
json.dump(dict(cells=C,cols=4),open('c2.json','w'))
