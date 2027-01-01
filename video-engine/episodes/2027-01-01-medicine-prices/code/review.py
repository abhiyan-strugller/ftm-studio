"""Frames of the finished film for review: python code/review.py <mp4>  -> full-size PNGs in frames/review/ and the contact sheet out/contact-sheet.jpg (0.0, 1.0, 2.0, 3.0 s, every scene, every cut, last frame)"""
import cv2,sys,os,numpy as np;sys.path.insert(0,'code');import overlay as O
c=cv2.VideoCapture(sys.argv[1]);os.makedirs('frames/review',exist_ok=True);C=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];K={0:'hook 0.0 s',30:'hook 1.0 s',60:'hook 2.0 s',90:'hook 3.0 s'}
for i,(s,a,b) in enumerate(C):K[a+int((b-a)*.45)]=f'{i+1} {s} 45%';K[a+int((b-a)*.86)]=f'{i+1} {s} 86%'
for s,a,b in C[1:]:K[a]='cut to '+s
K[O.FR-1]='last frame';F=[];i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i in K:
        cv2.imwrite(f'frames/review/{i:04d}.png',f);g=cv2.resize(f,(324,576),interpolation=cv2.INTER_AREA);g=np.vstack([np.full((30,324,3),30,np.uint8),g]);cv2.putText(g,f'{K[i]}  {i/30:.2f}s',(6,21),cv2.FONT_HERSHEY_SIMPLEX,.52,(255,255,255),1,cv2.LINE_AA);F.append(g)
    i+=1
n=9;F+=[np.zeros_like(F[0])]*(-len(F)%n);cv2.imwrite('out/contact-sheet.jpg',np.vstack([np.hstack(F[k:k+n]) for k in range(0,len(F),n)]),[1,88]);print('frames',i,len(K))
