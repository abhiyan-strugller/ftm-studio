"""python code/run.py out.jpg first step count x y w h scale cols  -> the same crop of neighbouring frames of the finished parts side by side: shows shimmer and torn edges"""
import sys,cv2,numpy as np,glob
o=sys.argv[1];a,s,n,x,y,w,h=map(int,sys.argv[2:9]);k=float(sys.argv[9]);c=int(sys.argv[10]);S=sorted(int(f.split('_')[-1][:-4]) for f in glob.glob('frames/part_*.mp4'));I=[];cur=None
for f in range(a,a+s*n,s):
    p=max(q for q in S if q<=f)
    if p!=cur:v=cv2.VideoCapture(f'frames/part_{p}.mp4');cur=p;pos=p
    while pos<=f:ok,im=v.read();pos+=1
    q=cv2.resize(im[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=3);cv2.putText(q,str(f),(6,20),0,.6,(0,255,255),2);I.append(q)
while len(I)%c:I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[r:r+c]) for r in range(0,len(I),c)]),[1,92])
