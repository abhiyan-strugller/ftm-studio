import sys;sys.path.insert(0,'code');import overlay as O,numpy as np,cv2
F=[]
for t in [float(x) for x in sys.argv[2:]]:
    fr=int(t*30);sc=max((c for c in O.CUT if c[1]<=t),key=lambda c:c[1])[0];P=[(q[1]*1080,q[2]*1920) for q in O.TAGS];a=O.draw(fr,sc,P).astype(np.float32);b=np.full((1920,1080,3),(70,90,110),np.float32);F.append(cv2.resize((b*(1-a[...,3:]/255)+a[...,:3]).astype(np.uint8),(480,853),interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1],np.hstack(F))
