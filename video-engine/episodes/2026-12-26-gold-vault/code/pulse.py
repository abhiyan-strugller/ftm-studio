import sys,cv2,numpy as np
for f in sys.argv[1:]:
    c=cv2.VideoCapture(f);L=[];F=[]
    while True:
        ok,a=c.read()
        if not ok:break
        g=cv2.cvtColor(a[700:1250],6).astype(np.float32);L.append(cv2.Laplacian(g,cv2.CV_32F).var());F.append(a)
    L=np.array(L);s=np.array([np.median(L[max(0,i-6):i+7]) for i in range(len(L))]);print(f.split('/')[-1],len(L),'sharpness ratio min/max',round(float((L/s).min()),2),round(float((L/s).max()),2),'std',round(float((L/s).std()),3),[int(x) for x in (100*L/s)[40:60]])
