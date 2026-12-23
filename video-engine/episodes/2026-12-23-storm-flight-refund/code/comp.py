"""Join the rendered frames: dissolves, sharpening, grade, glow, snow in front, overlays. python comp.py <from> <to> <out.mp4|stills dir>"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
import json,os,subprocess,numpy as np,cv2,overlay as O
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__));R=os.environ.get('FRAMES',HERE+'/../frames/r');ME=json.load(open(HERE+'/../frames/meta.json'));FR=O.FR;X=5
f=lambda t:int(round(t*30))
SH=[('A',0,f(11.0)),('C',f(11.0),f(16.08)),('D',f(16.08),f(23.1)),('E',f(23.1),f(28.22)),('F',f(28.22),f(33.48)),('G',f(33.48),f(40.58)),('H',f(40.58),f(44.24)),('I',f(44.24),f(45.80)),('K',f(45.80),f(47.62)),('J',f(47.62),FR)]
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);VG=1-.30*np.clip(np.hypot((xx-540)/760,(yy-900)/1250)-.45,0,1)**1.6;VG=VG[...,None]
_g={}
def gray(sh,fr):
    k=(sh,fr)
    if k not in _g:
        if len(_g)>8:_g.clear()
        a=cv2.imread(f'{R}/{sh}/{fr:04d}.jpg',0);_g[k]=None if a is None else cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA)
    return _g[k]
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);GX,GY=np.meshgrid(np.arange(1080,dtype=np.float32),np.arange(1920,dtype=np.float32))
def shutter(a,sh,fr):
    """camera-style motion blur, only while the camera moves fast: smear each pixel along its own path for part of a frame"""
    g,p,n=gray(sh,fr),gray(sh,fr-1) if fr else None,gray(sh,fr+1);F=[]
    if n is not None:F.append(DIS.calc(g,n,None))
    if p is not None:F.append(-DIS.calc(g,p,None))
    if not F:return a
    f=sum(F)/len(F)*4;sp=float(np.median(np.hypot(f[...,0],f[...,1])));k=min(1,max(0,(sp-7)/9))
    if k<=0:return a
    f=cv2.resize(cv2.GaussianBlur(cv2.medianBlur(f.astype(np.float32),5),(0,0),3),(1080,1920));f=np.clip(f,-90,90)*.5*k;o=np.zeros_like(a);N=9
    for i in range(N):
        u=(i+.5)/N-.5;o+=cv2.remap(a,GX+f[...,0]*u,GY+f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return o/N
def load(sh,fr):
    p=f'{R}/{sh}/{fr:04d}.jpg';a=cv2.imread(p)
    if a is None:raise SystemExit('missing '+p)
    a=a.astype(np.float32)/255
    if a.shape[1]!=1080:a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    return shutter(np.clip(a+.55*(a-cv2.GaussianBlur(a,(0,0),1.3)),0,1),sh,fr)
def snow(a,fl):
    if not fl:return a
    near=np.zeros((960,540),np.uint8);far=np.zeros((1920,1080),np.uint8)
    for x,y,r,z in fl:
        rp=r*1920
        if rp>9:cv2.circle(near,(int(x*540*16),int(y*960*16)),int(min(rp,46)/2*16),int(120 if rp<20 else 80),-1,cv2.LINE_AA,4)
        else:cv2.circle(far,(int(x*1080*16),int(y*1920*16)),int(max(1.3,rp)*16),235,-1,cv2.LINE_AA,4)
    m=cv2.GaussianBlur(far,(0,0),1.1).astype(np.float32)/255*.92;n=cv2.resize(cv2.GaussianBlur(near,(0,0),4.5),(1080,1920)).astype(np.float32)/255
    m=np.clip(m+n*.8,0,.95)[...,None];return a*(1-m)+m*np.array([1,.965,.93],np.float32)
def grade(a):
    s=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.62)/.38,0,1);b=cv2.GaussianBlur(hi,(0,0),5)*.30+cv2.GaussianBlur(hi,(0,0),18)*.30
    a=1-(1-a)*(1-np.clip(cv2.resize(b,(1080,1920)),0,1)*.75)
    a=a+.13*(a-.45)*(1-np.abs(2*a-1))*2                    # soft S-curve
    g=a@np.array([.114,.587,.299],np.float32);g=g[...,None];a=g+(a-g)*1.10
    a=a+(1-g)*np.array([.014,.002,-.006],np.float32)-g*np.array([.018,.0,-.010],np.float32)*.6   # cool shadows, warm lights
    return np.clip(a*VG,0,1)
def frame(fr):
    i=max(k for k,s in enumerate(SH) if s[1]<=fr);sh,a0,b0=SH[i];im=load(sh,fr);m=ME[sh][str(fr)];im=snow(im,m['f']);j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(SH) and fr>=b0-X:j=i+1
    if j is not None:
        s2=SH[j][0];m2=ME[s2][str(fr)];o=snow(load(s2,fr),m2['f']);w=(fr-(a0-X)+.5)/(2*X) if j<i else 1-(fr-(b0-X)+.5)/(2*X);w=w*w*(3-2*w);im=im*w+o*(1-w)
    im=grade(im);ov=O.draw(fr,sh,m['p']).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3]
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if len(sys.argv)>4:    # stills
        os.makedirs(sys.argv[1],exist_ok=True)
        for x in sys.argv[2:]:
            if x!='-':cv2.imwrite(f'{sys.argv[1]}/{int(x):04d}.jpg',frame(int(x)),[1,95])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','6','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
