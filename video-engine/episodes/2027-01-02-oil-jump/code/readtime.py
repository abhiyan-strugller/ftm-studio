"""How long is every folder line complete before its folder fades out? python code/readtime.py"""
import sys;sys.path.insert(0,'code');import overlay as O
for t0,t1,n,L in O.REC[:-1]:
    for l in L:a=t0 if l[4]<0 else l[4]+(.13 if l[0]=='s' else .16 if l[0]=='b' else len(l[1])/O.CPS*min(1,22/len(l[1]))+.035);r=t1-.22-max(a,t0);print('LOW ' if r<1 else '    ',round(r,2),'from',round(a,2),'cut',round(t1,2),l[1])
