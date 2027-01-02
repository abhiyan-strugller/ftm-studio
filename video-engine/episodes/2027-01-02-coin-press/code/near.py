"""python code/near.py out.jpg <frames dir> cols width f1 f2 ...  -> chosen film frames from the finished parts"""
import sys,cv2,numpy as np,glob
o,d,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);S=sorted(int(f.split('_')[-1][:-4]) for f in glob.glob(d+'/part_*.mp4'));I=[]
for n in map(int,sys.argv[5:]):
    p=max([q for q in S if q<=n] or [S[0]]);v=cv2.VideoCapture(f'{d}/part_{p}.mp4')
    for _ in range(n-p):v.grab()
    ok,a=v.read();a=a if ok else np.zeros((1920,1080,3),np.uint8);a=cv2.resize(a[130:1500],(w,int(w*1370/1080)),interpolation=3);cv2.putText(a,str(n),(6,18),0,.5,(0,255,255),1);I.append(a)
while len(I)%c:I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[r:r+c]) for r in range(0,len(I),c)]),[1,91])
