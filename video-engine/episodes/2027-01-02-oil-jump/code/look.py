"""python code/look.py out.jpg height A+d0 Bf ... : pictures side by side, '+' lays a cut-out on top"""
import sys,cv2,numpy as np,os
F=[];h=int(sys.argv[2]);D=os.environ.get('DIR','t')
for s in sys.argv[3:]:
    b=None
    for n in s.split('+'):
        a=cv2.imread(f'frames/{D}/{n}.png',-1)
        if a is None:a=cv2.imread(f'frames/t/{n}.png',-1)
        a=a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255)
        if a.shape[2]==4:
            if b is None:b=np.full((*a.shape[:2],3),.35,np.float32)
            if b.shape[:2]!=a.shape[:2]:a=cv2.resize(a,(b.shape[1],b.shape[0]))
            m=a[...,3:];b=b*(1-m)+a[...,:3]
        else:b=a
    F.append(cv2.resize(b,(int(b.shape[1]*h/b.shape[0]),h),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(F)*255,[1,90])
