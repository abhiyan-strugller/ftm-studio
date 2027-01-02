"""python final_sheet.py film.mp4 -> out/sheet_seconds_N.jpg (one picture per second, 24 a sheet) and out/sheet_cuts_N.jpg (both sides of every cut)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,numpy as np,shots_times as T
f=sys.argv[1];sec=list(range(0,T.FR,30))+[T.FR-1];cuts=[x for c in T.CUTF for x in(c-T.XFF.get(c,0)-1,c+T.XFF.get(c,0))];want=set(sec)|set(cuts);c=cv2.VideoCapture(f);G={};i=0
while True:
    ok,a=c.read()
    if not ok:break
    if i in want:G[i]=cv2.resize(a,(320,569),interpolation=3)
    i+=1
def sheet(L,cols,name):
    I=[]
    for k in L:a=G.get(k,np.zeros((569,320,3),np.uint8)).copy();cv2.putText(a,f'{k} {k/30:.1f}s',(6,18),0,.5,(0,255,255),1,cv2.LINE_AA);I.append(a)
    while len(I)%cols:I.append(np.zeros((569,320,3),np.uint8))
    cv2.imwrite(name,np.vstack([np.hstack(I[r:r+cols]) for r in range(0,len(I),cols)]),[1,90]);print(os.path.abspath(name))
out=os.environ.get('SHEETS','out')
for n in range((len(sec)+17)//18):sheet(sec[n*18:n*18+18],6,f'{out}/sheet_seconds_{n+1}.jpg')
for n in range((len(cuts)+15)//16):sheet(cuts[n*16:n*16+16],8,f'{out}/sheet_cuts_{n+1}.jpg')
print('frames in the film',i,'planned',T.FR)
