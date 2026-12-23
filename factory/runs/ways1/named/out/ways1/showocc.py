import pickle,sys
s=sys.argv[1]; y0,y1=int(sys.argv[2]),int(sys.argv[3])
occ=pickle.load(open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1/occ_%s.pkl'%s,'rb'))
only=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else range(16)
print(s,y0,y1,'(digit: hex count of variants with a defined cell; . none) x 40..92')
print('     '+''.join(str(x//10%10) for x in range(40,92))); print('     '+''.join(str(x%10) for x in range(40,92)))
for z in range(40,86):
    r=''
    for x in range(40,92):
        v=set()
        for y in range(y0,y1+1): v|=occ.get((x,y,z),set())
        n=len(v&set(only)); r+='.' if not n else 'g' if n==16 else '%x'%n
    print('%4d '%z+r)
