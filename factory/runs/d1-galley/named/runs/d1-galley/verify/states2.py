import json
V='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galley/verify/'
b={"view":"bow","n":90}
json.dump([
 ["flesh default",{"view":"her","cfg":{"flesh":"#7a3a34"}}],["flesh blue",{"view":"her","cfg":{"flesh":"#3a80ff"}}],["flesh blue night",{"view":"keel","night":1,"cfg":{"flesh":"#3a80ff"}}],
 ["drum glow default night",{"view":"drum","night":1}],["drum glow blue night",{"view":"drum","night":1,"cfg":{"drum":"#3070ff"}}],["drum pw 0 night",{"view":"drum","night":1,"tile":{"pw":0}}],
 ["sap 0.7",{"view":"spine","night":1,"st":{"sap":0.7}}],["sap 0.2",{"view":"spine","night":1,"st":{"sap":0.2}}],["sap 0",{"view":"spine","night":1,"st":{"sap":0}}],
 ["empty stern gate",{"view":"stern","st":{"ship":255}}],["resist slot view",{"view":"top","hold":{"m":"resist","sg":1}}],["talk her2",{"view":"her2","hold":{"m":"talk"}}],
],open(V+'st_d.json','w'))
