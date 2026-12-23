#!/usr/bin/env python3
"""machine_watch.py - one line when this machine gets into trouble (memory under 1.2 GB available twice in a row, disk under 6 GB, a process over 8 GB)
and one when it is over; plus the light queue's wait every 15 minutes. For Monitor."""
import os, time, glob, re, subprocess
F="/tmp/claude-0/s/700943689241/scratchpad/factory"
def avail():
    return int(re.search(r'MemAvailable:\s+(\d+)', open('/proc/meminfo').read()).group(1))//1024
low=0; bad=False; last=0; seen=set()
while True:
    a=avail(); st=os.statvfs('/home'); disk=st.f_bavail*st.f_frsize>>30
    low = low+1 if a<1200 else 0
    if low==2 or disk<6 and not bad:
        top=subprocess.run("ps -eo rss,pid,args --sort=-rss | sed -n 2,4p | cut -c1-140",shell=True,capture_output=True,text=True).stdout.replace("\n"," | ")
        print(f"MACHINE: {a} MB memory available, {disk} GB disk free; biggest: {top}", flush=True); bad=True
    elif bad and a>2500 and disk>=6: print(f"MACHINE ok again: {a} MB, {disk} GB", flush=True); bad=False
    for l in subprocess.run("ps -eo rss,pid,args --sort=-rss | sed -n 2,3p",shell=True,capture_output=True,text=True).stdout.splitlines():
        r,p,c=l.split(None,2)
        if int(r)>8_000_000 and p not in seen: seen.add(p); print(f"MACHINE: process {p} holds {int(r)>>20} GB: {c[:120]}", flush=True)
    if time.time()-last>900:
        last=time.time(); w=[]
        for f in glob.glob(F+"/runs/*/logs/*.log"):
            try:
                if time.time()-os.path.getmtime(f)<900:
                    m=re.search(r'\(after (\d+)s in the queue\)', open(f,errors='replace').read()[-200:]); 
                    if m: w.append(int(m.group(1)))
            except OSError: pass
        w.sort(); n=len(w)
        if n: print(f"queue (last 15 min): {n} runs, median wait {w[n//2]} s, 90 % {w[int(n*.9)]} s, worst {w[-1]} s; load {os.getloadavg()[0]:.0f}", flush=True)
    time.sleep(20)
