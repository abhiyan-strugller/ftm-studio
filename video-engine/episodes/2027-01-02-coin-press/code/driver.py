"""Prepares pictures as they arrive and composes every stretch of film as soon as its shots are complete. Gentle while rendering runs, all cores afterwards."""
import os,sys,time,subprocess,glob
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import film as Z
F=H+'/../'+os.environ.get('FRM','frames')+'/';PY=sys.executable;ids=Z.IDS;P=[]
for i,k in enumerate(ids):
    a=0 if i==0 else Z.SHOT[k][0]-Z.XF.get(k,0);b=Z.SHOT[ids[i+1]][0]-Z.XF.get(ids[i+1],0) if i+1<len(ids) else Z.FR;n=max(1,round((b-a)/60));e=[a+(b-a)*j//n for j in range(n+1)];P+=[(e[j],e[j+1],{ids[max(0,i-1)],k} if j==0 and Z.XF.get(k) else {k}) for j in range(n)]
src=lambda k:Z.BACK.get(k,k)
def names(k):return [f'{k}_{int(round(t*30)):04d}' for t in Z.keys(k)]
KEY={k:names(k) for k in ids if k not in Z.NOPIC and k not in Z.BACK};PREP=[]
rendered=lambda k:all(os.path.exists(F+f'keys/{n}.exr') for n in KEY[k])
ready=lambda k:k in Z.NOPIC or all(os.path.exists(F+f'prep/{n}.npz') for n in KEY[src(k)])
R={};Q={};ALL=[q for q in P]
P=[q for q in P if not os.path.exists(F+f'part_{q[0]}.mp4')];PREP=[k for k in KEY if any(k==src(j) for q in P for j in q[2])]
def sweep():
    """prepared pictures take 35 MB each: away with them as soon as every stretch that needs them is composed (interp.py can make them again)"""
    for k in KEY:
        if k not in PREP and k not in Q and not any(k==src(j) for q in ALL for j in q[2] if not os.path.exists(F+f'part_{q[0]}.mp4')):
            for f in glob.glob(F+f'prep/{k}_*.npz'):os.remove(f)
while P or R:
    for D_ in(R,Q):
        for a in [a for a,p in D_.items() if p.poll() is not None]:
            if D_ is R:
                if R[a].returncode==0:os.replace(F+f'tmp_{a}.mp4',F+f'part_{a}.mp4')
                else:print('FAILED',a,flush=True)
            del D_[a]
    live=int(subprocess.run('pgrep -fc "[c]ode/render.py keys"',shell=True,capture_output=True,text=True).stdout or 0);N=1 if live>=2 else 2 if live==1 else 4
    # compose first, then prepare the next shot: a new shot is prepared only while fewer than 70 prepared pictures (3 GB) lie around
    for q in list(P):
        if len(R)+len(Q)>=N:break
        if os.path.exists(F+f'part_{q[0]}.mp4'):P.remove(q);continue
        if all(ready(k) for k in q[2]):P.remove(q);R[q[0]]=subprocess.Popen(['nice','-n','10',PY,H+'/comp.py',str(q[0]),str(q[1]),F+f'tmp_{q[0]}.mp4']);print(time.strftime('%H:%M:%S'),'part',q[0],q[1],flush=True)
    for k in list(PREP):
        if ready(k):PREP.remove(k);continue
        if rendered(k) and k not in Q and len(R)+len(Q)<N and len(glob.glob(F+'prep/*.npz'))<70:Q[k]=subprocess.Popen(['nice','-n','10',PY,H+'/interp.py','prep',k],stdout=subprocess.DEVNULL);print(time.strftime('%H:%M:%S'),'prep',k,flush=True)
    sweep();time.sleep(2)
print('ALLDONE',flush=True)
