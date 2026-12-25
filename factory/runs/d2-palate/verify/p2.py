import sys
sys.argv=[sys.argv[0]]
exec(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-palate/verify/p1.py").read().split('print("A.')[0])
def scene(tag, others):
    print("==",tag,others)
    b=mk(mind=False,others=others); h=b.put("rested"); b.run(20); show(b,"working")
    b.line("water",0.0); b.run(60); show(b,"dry, she is in")
    b.let_out(h,"freed"); b.run(20); show(b,"dry, empty")
    b.line("water",0.8); b.stock("food",40.0); g=b.made("gel"); b.run(1000); show(b,"water back 20 gh, empty")
    print("     gel in 20 gh:",round(b.made("gel")-g,3), "usable",ECO.usable(b.dev))
    h=b.put("rested"); b.run(20); show(b,"a woman in")
    b=mk(mind=False,others=others); b.run(20); b.line("water",0.0); g=b.made("gel"); b.run(1000); show(b,"never staffed, dry 20 gh")
    print("     gel in 20 dry gh:",round(b.made("gel")-g,3))
scene("no water maker",())
scene("with a yoke",("yoke",))
