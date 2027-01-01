"""python sheet.py out.jpg cols cellwidth img ..."""
import sys,cv2,numpy as np
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);I=[]
for f in sys.argv[4:]:
    a=cv2.imread(f);a=cv2.resize(a,(w,int(w*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(a,f.split('/')[-1].split('.')[0],(6,16),0,.45,(0,255,255),1,cv2.LINE_AA);I.append(a)
while len(I)%c:I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]),[1,90])
