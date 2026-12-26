import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,overlay as O
S=O.Z.HERE+'/../frames/still/';I=[]
for q in sys.argv[2:]:
    k,u=q.split('_');J=json.load(open(S+k+'.json'));n=len(J['times']);i=int(round(int(u)/100*(n-1)));t=J['times'][i];a,b=O.b[k];t=min(b-.3,max(a+.02,t));im=cv2.resize(cv2.imread(S+q+'.png'),(1080,1920),interpolation=3).astype(np.float32)/255
    pt=lambda s,p,t:(J['pts'][p][i][0]*1080,J['pts'][p][i][1]*1920);ov=O.draw(t,k,pt).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];im=(im*255).astype(np.uint8);cv2.putText(im,q+f' {t:.1f}',(10,50),0,1.6,(0,255,255),3);I.append(cv2.resize(im,(250,444),interpolation=3))
while len(I)%8:I.append(I[0]*0)
cv2.imwrite(S+sys.argv[1],np.vstack([np.hstack(I[k:k+8]) for k in range(0,len(I),8)]),[1,90])
