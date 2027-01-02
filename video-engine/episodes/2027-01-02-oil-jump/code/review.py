"""Pictures for the review of the finished film: python code/review.py <mp4> -> out/review/sheet_2s.jpg (every 2 seconds), cuts.jpg (five frames around every cut), loop.jpg (first and last frame), and a few full frames"""
import cv2,sys,os,numpy as np;sys.path.insert(0,'code');import overlay as O
c=cv2.VideoCapture(sys.argv[1]);os.makedirs('out/review',exist_ok=True);C=[int(round(a*30)) for s,a,b in O.CUT[1:]];NM=[s for s,a,b in O.CUT];V={};i=0;K2=list(range(0,O.FR,60));KC=[a+d for a in C for d in(-9,-4,0,4,9)];FULL=[15,75,200,290,430,610,1100,1470]
need=set(K2)|set(KC)|{0,O.FR-1}|set(FULL)
while 1:
    ok,f=c.read()
    if not ok:break
    if i in need:V[i]=f
    last=f;i+=1
def cell(k,w,t):g=cv2.resize(V[k],(w,w*16//9),interpolation=cv2.INTER_AREA);g=np.vstack([np.full((26,w,3),30,np.uint8),g]);cv2.putText(g,t,(5,18),cv2.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv2.LINE_AA);return g
def sheet(F,n,p):F=F+[np.zeros_like(F[0])]*(-len(F)%n);cv2.imwrite(p,np.vstack([np.hstack(F[k:k+n]) for k in range(0,len(F),n)]),[1,86])
V[O.FR-1]=last;sheet([cell(k,270,f'{k/30:.1f}s') for k in K2 if k in V],7,'out/review/sheet_2s.jpg');sheet([cell(a+d,216,f'{NM[j]}>{NM[j+1]} {(a+d)/30:.2f}s') for j,a in enumerate(C) for d in(-9,-4,0,4,9)],10,'out/review/cuts.jpg');sheet([cell(0,540,'first frame'),cell(O.FR-1,540,'last frame')],2,'out/review/loop.jpg')
for k in FULL:cv2.imwrite(f'out/review/full_{k:04d}.jpg',V[k],[1,92])
print('film frames',i,'| planned',O.FR)
