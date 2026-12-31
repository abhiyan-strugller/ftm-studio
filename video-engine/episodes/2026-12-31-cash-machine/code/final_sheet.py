import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np,overlay as O
f=sys.argv[1];want=[]
for k in O.Z.IDS:a,b=O.Z.SHOT[k];want+=[int(a+(b-a)*u) for u in(.08,.36,.64,.92)]
ex=[int(x) for x in sys.argv[2:]];c=cv2.VideoCapture(f);G={};i=0
while True:
    ok,a=c.read()
    if not ok:break
    if i in want or i in ex:G[i]=a
    i+=1
def cell(i,w):a=cv2.resize(G[i],(w,int(w*16/9)),interpolation=3);cv2.putText(a,str(i),(6,16),0,.5,(0,255,255),1,cv2.LINE_AA);return a
for n in range((len(want)+29)//30):
    L=want[n*30:n*30+30];cv2.imwrite(f'out/contact_{n+1}.jpg',np.vstack([np.hstack([cell(i,190) for i in (L+L[:0]+[L[-1]]*30)[r:r+10]]) for r in range(0,len(L),10)]),[1,90])
if ex:cv2.imwrite('frames/still/ex.jpg',np.vstack([np.hstack([cell(i,200) for i in ex[r:r+9]]) for r in range(0,len(ex),9)]),[1,90])
