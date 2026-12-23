# lmap.py <rev_old> <rev_new> <path> <line> [<line>...]: where a line of the old revision stands in the new one
import subprocess, sys, re
R='/home/user/sentient_npc_worldsim_xxx_medacurt'
def hunks(a,b,p):
    t=subprocess.run(['git','-C',R,'diff','-U0',a,b,'--',p],capture_output=True,text=True).stdout
    out=[]
    for m in re.finditer(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@',t,re.M):
        o,on,n,nn=int(m[1]),int(m[2] or 1),int(m[3]),int(m[4] or 1)
        out.append((o,on,n,nn))
    return out
def mp(h,l):
    d=0
    for o,on,n,nn in h:
        if on==0:
            if l>o: d=n+nn-(o+1)
        else:
            if l>=o+on: d=(n+nn)-(o+on) if nn else (n+1)-(o+on)
            elif l>=o: return '~%d'%(n+min(l-o,max(nn-1,0)))
    return str(l+d)
if __name__=='__main__':
    a,b,p=sys.argv[1:4]; h=hunks(a,b,p)
    print(p,' '.join('%s>%s'%(x,mp(h,int(x))) for x in sys.argv[4:]))
