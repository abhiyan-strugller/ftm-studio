"""Recompose only some frames and splice them into the finished parts. patch.py make <worker> <of> | patch.py join <out.mp4> | patch.py list"""
import sys,os,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cv2,glob,numpy as np,overlay as O
H=O.Z.HERE+'/../';D=H+'frames/patch/';os.makedirs(D,exist_ok=True);F=set()
for i,ch in enumerate(O.CH):
    a=ch[0]['s']-.06
    if i and O.CH[i-1][-1]['e']+.6>=a-.001:F|={k for k in range(int(a*30)-1,int((a+.12)*30)+2)}
F|=set(range(int((O.Z.QT[0]-.05)*30),int((O.w_('l6','quarter')-.05)*30)+2));F=sorted(k for k in F if 0<=k<O.FR)
if sys.argv[1]=='list':print(len(F))
elif sys.argv[1]=='make':
    import comp as C
    for k in F[int(sys.argv[2])*len(F)//int(sys.argv[3]):(int(sys.argv[2])+1)*len(F)//int(sys.argv[3])]:cv2.imwrite(D+f'{k:04d}.png',C.frame(k),[16,1])
else:
    P=sorted(glob.glob(H+'frames/part_*.mp4'),key=lambda p:int(p.split('part_')[1][:-4]));e=subprocess.Popen(('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -i '+H+'audio/mix.wav -map 0:v -map 1:a -r 30 -c:v libx264 -preset fast -crf 18 -maxrate 7000k -bufsize 14000k -pix_fmt yuv420p -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart').split()+[sys.argv[2]],stdin=subprocess.PIPE);k=n=0
    for p in P:
        d=subprocess.Popen(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
        while True:
            b=d.stdout.read(1080*1920*3)
            if len(b)<1080*1920*3:break
            q=D+f'{k:04d}.png'
            if k in F and os.path.exists(q):b=cv2.imread(q).tobytes();n+=1
            e.stdin.write(b);k+=1
    e.stdin.close();e.wait();print('frames',k,'replaced',n,'of',len(F),'exit',e.returncode)
