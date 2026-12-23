"""Does the panel's load and voice follow an eased body?"""
import sys; sys.path[:0]=[sys.argv[1], sys.argv[1]+"/tests"]
from sentient.hollow import devices, dev_murmur as M, economy as E
k=[x for x in devices.KINDS.values() if getattr(x,'kind','')=='murmur'][0] if hasattr(devices,'KINDS') else M.Murmur()
E.rate=lambda h,d:1.0; E.running=lambda d:True
dev={"id":"x","occ":["n"],"proc":{"s":[dict(M.FRESH)]},"st":{"ph":3}}
for ah in ({"silence":0},{"silence":0,"ease":"blood"}): print(ah, "hoarse/gh shown", M.Murmur.rate_now(M.Murmur.__new__(M.Murmur),{},dev,ah,0.0))
