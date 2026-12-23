import sys; sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look')
for armW,UA in ((3,6),(3.6,6),(4.6,6)):
    aw=armW/2+.5; n=0
    for i in range(1001):
        t=i/1000; x=.15*aw+(aw-.15*aw)*t; y=.9+(-UA*.42-.9)*t
        n+= x<=armW/2 and y<=1.5
    print("armW",armW,"share of each shoulder thread inside the sleeve box %.0f %%"%(n/10.01),"| collar pads and rising threads start at y 0.9, the sleeve's top is y 1.5")
