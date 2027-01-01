"""python code/mock.py out.jpg S1:0.12 S1:0.55 ...  -> the words drawn on the quick stills, to check that text, tags and picture fit together before anything is rendered"""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np,overlay as O;Z=O.Z;S=os.path.dirname(os.path.abspath(__file__))+'/../frames/still/';I=[]
for q in sys.argv[2:]:
    k,u=q.split(':');u=float(u);src=k
    J=json.load(open(S+k+'.json'));T=J['times'];i=int(round(u*(len(T)-1)))
    if k in Z.LOOP:
        a,b=Z.B[k],Z.E[k];t=min(np.linspace(a+.6,b-.3,400),key=lambda t:abs(((Z.source(k,t)[1]/Z.lt(k))%1)*len(T)-i))
    else:t=min(max(T[i],Z.B[k]+.01),Z.E[k]-.02)
    im=cv2.resize(cv2.imread(S+f'{k}_{int(u*100):03d}.png'),(1080,1920)).astype(np.float32)/255
    v=Z.view(k,t)
    if v:
        kk,cx,cy,dx,dy=v[:5];im=cv2.warpAffine(im,np.float32([[kk,0,cx+dx-kk*cx],[0,kk,cy+dy-kk*cy]]),(1080,1920))
    def pt(s,n,t,J=J,i=i,v=v):
        p=J['pts'][n][i];x,y=p[0]*1080,p[1]*1920
        if v:x=(x-v[1])*v[0]+v[1]+v[3];y=(y-v[2])*v[0]+v[2]+v[4]
        return x,y,p[2]
    o=O.draw(t,k,pt).astype(np.float32)/255;im=im*(1-o[...,3:])+o[...,:3];im=(np.clip(im,0,1)*255).astype(np.uint8);cv2.putText(im,f'{q} t={t:.2f}',(8,30),0,.9,(0,255,255),2);I.append(cv2.resize(im,(540,960),interpolation=3))
while len(I)%4:I.append(np.zeros_like(I[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[r:r+4]) for r in range(0,len(I),4)]),[1,90])
