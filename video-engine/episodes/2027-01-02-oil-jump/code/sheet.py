"""python code/sheet.py out.jpg height a.png b.png ... : pictures side by side"""
import sys,cv2,numpy as np
h=int(sys.argv[2]);F=[]
for p in sys.argv[3:]:
    a=cv2.imread(p)
    if a is not None:F.append(cv2.resize(a,(int(a.shape[1]*h/a.shape[0]),h),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(F),[1,90])
