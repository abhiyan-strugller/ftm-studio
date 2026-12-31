"""Full-size frames of the finished film for review: python code/review.py <mp4>  -> frames/review/*.png and a contact sheet"""
import cv2,sys,os,numpy as np;sys.path.insert(0,'code');import overlay as O
c=cv2.VideoCapture(sys.argv[1]);os.makedirs('frames/review',exist_ok=True);C=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];K={0:'0_first_frame'}
for i,(s,a,b) in enumerate(C[:-1]):K[a+int((b-a)*.72)]=f'{i+1:02d}_{s}'
K[C[4][1]]='swipe_cut';K[O.FR-1]='99_last_frame';F=[];i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i in K:cv2.imwrite(f'frames/review/{K[i]}_f{i:04d}.png',f);F.append(cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA))
    i+=1
n=8;F+=[np.zeros_like(F[0])]*(-len(F)%n);cv2.imwrite('frames/q/review.jpg',np.vstack([np.hstack(F[k:k+n]) for k in range(0,len(F),n)]),[1,90]);print('frames',i,len(K))
