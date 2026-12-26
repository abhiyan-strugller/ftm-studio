"""Composes every stretch of film as soon as its pictures are ready; one worker while rendering runs, four afterwards."""
import os,sys,time,subprocess,json,glob
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import shots as Z
F=H+'/../frames/';X=4;PY=os.environ['PY'];ids=Z.IDS;P=[]
for i,k in enumerate(ids):
    a=max(0,Z.SHOT[k][0]-X);b=Z.SHOT[ids[i+1]][0]-X if i+1<len(ids) else Z.FR;n=max(1,round((b-a)/75));e=[a+(b-a)*j//n for j in range(n+1)];P+=[(e[j],e[j+1],{ids[max(0,i-1)],k}) for j in range(n)]
def ready(k):
    if not os.path.exists(F+f'keys/{k}.json'):return False
    if k=='S2b' and not os.path.exists(F+'old/S2b_000.exr'):return False
    if k=='S7' and not(ready('S7x') and ready('S7y')):return False
    return all(os.path.exists(F+f'prep/{k}_{i:03d}.npz') for i in range(len(Z.keys(k))))
R={};s2=None
while P or R:
    if s2 is None and os.path.exists(F+'old/S2b_000.exr') and os.path.exists(F+'keys/S2b_002.exr') :s2=subprocess.Popen(['nice','-n','5',PY,H+'/interp.py','prep','S7x','S2b','S7y'])
    for a in [a for a,p in R.items() if p.poll() is not None]:
        t=F+f'tmp_{a}.mp4'
        if R[a].returncode==0:os.replace(t,F+f'part_{a}.mp4')
        else:print('FAILED',a,flush=True)
        del R[a]
    live=int(subprocess.run('pgrep -fc "[r]ender.py keys"',shell=True,capture_output=True,text=True).stdout or 0);N=1 if live>=2 else 2 if live==1 else 4
    for q in list(P):
        if len(R)>=N:break
        if os.path.exists(F+f'part_{q[0]}.mp4'):P.remove(q);continue
        if all(ready(k) for k in q[2]):P.remove(q);R[q[0]]=subprocess.Popen(['nice','-n','8',PY,H+'/comp.py',str(q[0]),str(q[1]),F+f'tmp_{q[0]}.mp4'],stdout=subprocess.DEVNULL);print(time.strftime('%H:%M:%S'),'start',q[0],q[1],flush=True)
    time.sleep(2)
print('ALLDONE',flush=True)
