import cv2,sys,glob,numpy as np
out=sys.argv[1];n=int(sys.argv[2]);h=int(sys.argv[3]);F=sys.argv[4:]
I=[]
for f in F:
    im=cv2.imread(f);im=cv2.resize(im,(int(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA);cv2.putText(im,'/'.join(f.split('/')[-2:]),(6,16),0,.45,(255,255,255),1,cv2.LINE_AA);I.append(im)
while len(I)%n:I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,92])
