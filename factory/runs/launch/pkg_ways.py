import json
F="/tmp/claude-0/s/700943689241/scratchpad/factory"
T={"ways0":"WAYS0 The works' stubs","ways1":"WAYS1 Where the ways run","ways2":"WAYS2 The living ways (server)","ways3":"WAYS3 The racks in the browser","ways4":"WAYS4 The other movers and the arms"}
for i,t in T.items():
    json.dump({"base":"factory-next","session":"<your own session URL, as in farm_session.txt>","packages":[{"id":i,"title":t,"notes":True,
      "extra":f"A coordinator package: {F}/runs/{i}/coordinator_notes.md is the whole brief and {F}/design/transport.md its plan section (plan.md has none). Deliver step by step: a line in {F}/runs/{i}/READY.md for every finished, green, signed commit; names other packages call go into {F}/runs/{i}/interface.md."}]},open(f"{F}/runs/launch/pkg_{i}.json","w"),indent=1)
