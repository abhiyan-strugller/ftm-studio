"""Parcels: close the cut ends of the white string with a small frayed tuft (the 3D string is an open tube)."""
import cv2,numpy as np,os,random
S=os.path.dirname(os.path.abspath(__file__))+'/../frames/s/';a=cv2.imread(S+'E_raw.png',-1).astype(np.float32);R=random.Random(4);K=8
for cx,cy,dx,dy in((413.5,658.5,-.74,.67),(719.5,662.5,.86,.50)):
    x0,y0,n=int(cx)-24,int(cy)-24,48;p=a[y0:y0+n,x0:x0+n];q=cv2.resize(p,(n*K,n*K),interpolation=cv2.INTER_CUBIC);o=np.array([cx-x0,cy-y0]);d=np.array([dx,dy])/np.hypot(dx,dy);m=np.array([-d[1],d[0]]);P=lambda u,v:tuple(int(round(t)) for t in (o+d*u+m*v)*K)
    for i in range(30):
        v=R.uniform(-5.6,5.6);w=v*R.uniform(1.0,1.45)+R.uniform(-1,1);L=R.uniform(1.5,6.5)*(1-.08*abs(v));s=R.uniform(.80,1.06);col=np.array([.735,.815,.865])*65535*s;pts=np.array([P(-6.5,v*.92),P(-1,v),P(L*.6,(v+w)/2),P(L,w)],np.int32);cv2.polylines(q,[pts],False,tuple(float(c) for c in col),int(K*R.uniform(.9,1.6)),cv2.LINE_AA)
    a[y0:y0+n,x0:x0+n]=cv2.resize(cv2.GaussianBlur(q,(0,0),K*.45),(n,n),interpolation=cv2.INTER_AREA)
cv2.imwrite(S+'E.png',np.clip(a,0,65535).astype(np.uint16));print('E retouched')
