# the standing points of my own pictures, in shares of each hall's box (x, metres over its floor, z): python3 cams.py > cams.json
import json
C={}
def c(name,hall,p,t): C[name]=dict(hall=hall,p=p,t=t)
E1=1.62
c('sang_long','sanguine',[.60,E1,.83],[.66,4.6,.0]); c('sang_door','sanguine',[.10,E1,.52],[.80,3.6,.44]); c('sang_cat','sanguine',[.14,E1+5,.86],[.62,6.2,.2]); c('sang_corner','sanguine',[.93,E1,.05],[.45,4.4,.55]); c('sang_up','sanguine',[.62,E1,.33],[.70,9.5,.50]); c('sang_west','sanguine',[.55,E1,.60],[.03,3.4,.47])
json.dump(C,open('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/b/tools/cams.json','w'),indent=1)
