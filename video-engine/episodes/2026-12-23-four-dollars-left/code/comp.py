"""Stills -> moving pictures: depth camera move, focus pulls, steam, drifting snow, passing light, film finish, words on top.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.path.insert(0,HERE+'/../../../realism')
import subprocess,math,numpy as np,cv2,overlay as O,move
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=5
# push, side, direction (1 = push in, -1 = pull back), brightness, how much of the push happens
CAM=dict(A=(.075,16,1,1.05),A2=(.075,16,-1,1.05),B=(.055,-28,1,1.0),C=(.085,24,1,.98),D=(.05,-18,1,1.04),F=(.07,26,1,1.10),E=(.075,-22,-1,1.0))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={}
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32)
def retouch(k,a):
    if k=='E':      # the chip picked up too much of the wood's orange: bring it back to pale gold
        m=np.zeros(a.shape[:2],np.float32);cv2.fillPoly(m,[np.array([(356,892),(456,872),(470,926),(372,948)])],1.);m=cv2.GaussianBlur(m,(0,0),2.5)[...,None];f=a.astype(np.float32);g=f@np.array([.114,.587,.299],np.float32);g=g[...,None];w=g+(f-g)*.42;w=w*np.array([.97,1.05,1.02],np.float32)*1.08;a=np.clip(f*(1-m)+w*m,0,65535).astype(np.uint16)
    if k=='D':      # rounder, calmer lights behind the glass: one more pass of lens blur on the window only
        d=cv2.resize(cv2.imread(S+'D_depth.png',0),(1080,1920),interpolation=cv2.INTER_LINEAR);m=cv2.GaussianBlur((d<14).astype(np.float32),(0,0),5);m=np.clip((m-.60)/.14,0,1)*(yy<.438*1920);f=(a.astype(np.float32)/65535)**2;K=np.hypot(*np.mgrid[-15:16,-15:16]);K=np.clip(15.5-K,0,1).astype(np.float32);K/=K.sum();B=lambda q:cv2.filter2D(q,-1,K,borderType=cv2.BORDER_REFLECT)
        w=B(m)[...,None];g=B(f*m[...,None])/np.maximum(w,1e-3);g=np.sqrt(np.clip(g,0,1))*.92;q=cv2.GaussianBlur(m,(0,0),1.5)[...,None];a=np.clip(((1-q)*np.sqrt(f)+q*g)*65535,0,65535).astype(np.uint16)
    return a
def still(s):
    k=s[0]
    if k not in _im:
        a=cv2.imread(S+k+'.png',-1);a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=1080 else a;d=cv2.imread(S+k+'_depth.png',0);a=retouch(k,a);_im[k]=(a,d,cv2.GaussianBlur(cv2.resize(d,(1080,1920)),(0,0),9).astype(np.float32)/255)
    return _im[k]
def par(s,fr):
    i=[c[0] for c in CUT].index(s);a,b=CUT[i][1],CUT[i][2];u=(fr-(a-X))/max(1,(b+X)-(a-X))
    if s=='A':u=fr/(b+X)
    if s=='A2':u=(fr-(a-X))/(FR-(a-X))       # ends exactly where the first frame starts
    u=min(1,max(0,u));p,sd,dr,br=CAM[s];return (u if dr>0 else 1-u),p,sd,br
def track(s,fr,x,y):
    """where a point of the still lands on screen after the camera move"""
    t,p,sd,_=par(s,fr);d=still(s)[2][min(1919,int(y*1920)),min(1079,int(x*1080))];e=t*t*(3-2*t);z=1.04+p*e*(.5+d);return 540+(x*1080-540-sd*(e-.5)*(d-.5)*2)*z,960+(y*1920-960)*z
VG=(1-.26*np.clip(np.hypot((xx-540)/800,(yy-900)/1300)-.40,0,1)**1.7)[...,None]
SCR=(1-.43*np.clip(1-np.abs(yy-330)/330,0,1)**.8*(yy>330)-.43*(yy<=330)-.44*np.clip((yy-1230)/230,0,1)**2*(3-2*np.clip((yy-1230)/230,0,1)))[...,None];SCR=cv2.GaussianBlur(SCR,(0,0),24)[...,None]
rg=np.random.default_rng(3);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.62) for _ in range(6)]
def tile(n,seed,oct_=5):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32)
    for k in range(oct_):
        m=4*2**k;g=r.random((m,m)).astype(np.float32);g=np.pad(g,2,'wrap');b=cv2.resize(g,None,fx=n/m,fy=n/m,interpolation=cv2.INTER_CUBIC);q=int(2*n/m);o+=b[q:q+n,q:q+n]*.55**k
    return (o-o.min())/(o.max()-o.min())
N1,N2=tile(512,1),tile(512,2);samp=lambda N,u,v:cv2.remap(N,(u%512).astype(np.float32),(v%512).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def steam(im,t,cx,cy,sc):
    """thin steam rising from the cup; cx,cy = middle of the coffee on screen"""
    h,w=480,270;Y,Xx=np.mgrid[0:h,0:w].astype(np.float32);Xx=Xx*4;Y=Y*4;up=(cy-Y)/sc;q=np.clip(up/620,0,1);warp=(samp(N2,Xx*.35+40,Y*.30+t*62)-.5)*150*q*sc+(samp(N2,Xx*.10+200,Y*.12+t*30)-.5)*190*q**1.3*sc
    n=samp(N1,(Xx+warp)*.62/sc,(Y+t*105*sc)*.21/sc+17);n2=samp(N2,(Xx+warp)*1.25/sc+90,(Y+t*135*sc)*.40/sc);d=np.clip((n*.65+n2*.35-.37)*3.0,0,1);wd=(88+130*q)*sc;env=np.exp(-((Xx-cx+warp*.6)/wd)**2)*np.clip(up/45,0,1)*np.clip(1-q,0,1)**1.25*(up>0);a=cv2.resize(cv2.GaussianBlur(d*env,(0,0),1.6),(1080,1920),interpolation=cv2.INTER_CUBIC);a=np.clip(a*.66,0,.7)[...,None];return im*(1-a)+a*np.array([.93,.90,.88],np.float32)
R=np.random.default_rng(9);FL=[(R.uniform(0,1),R.uniform(0,1),R.uniform(3.5,12),R.uniform(.035,.085),R.uniform(0,6.28),R.uniform(.12,.40)) for _ in range(85)]
def snow(im,t,far):
    m=np.zeros((960,540),np.float32)
    for x,y,r,v,p,a in FL:
        yy_=((y+v*t*(.6+r/14))%1.1)-.05;xx_=(x+.012*math.sin(t*.7+p)+.006*t*math.cos(p))%1;l=np.zeros_like(m[:1]);cx,cy=xx_*540,yy_*700;x0,x1,y0,y1=int(max(0,cx-9)),int(min(540,cx+10)),int(max(0,cy-9)),int(min(960,cy+10))
        if x1<=x0 or y1<=y0:continue
        Y,Xq=np.mgrid[y0:y1,x0:x1];d=np.hypot(Xq-cx,Y-cy);k=np.clip((r/2+.8-d)/1.4,0,1)*a;m[y0:y1,x0:x1]=1-(1-m[y0:y1,x0:x1])*(1-k)
    a=(cv2.resize(cv2.GaussianBlur(m,(0,0),.8),(1080,1920))*far)[...,None];return im*(1-a)+a*np.array([1.,.95,.90],np.float32)
def disc(im,r):
    k=int(math.ceil(r));q=np.hypot(*np.mgrid[-k:k+1,-k:k+1]);K=np.clip(r+.5-q,0,1).astype(np.float32);K/=K.sum();return np.sqrt(np.maximum(cv2.filter2D(im*im,-1,K,borderType=cv2.BORDER_REFLECT),0))
def picture(s,fr):
    a,d,db=still(s);t,p,sd,br=par(s,fr);im=move.frame(a,d,t,p,sd).astype(np.float32)/65535;T=fr/30
    if s=='D':
        e=t*t*(3-2*t);far=np.clip((.10-db)/.06,0,1)*np.clip((.436*1920-yy)/14,0,1);far=move.frame((far*255).astype(np.uint8),d,t,p,sd).astype(np.float32)/255;im=snow(im,T,far);cx,cy=track('D',fr,*MUGTOP);im=steam(im,T,cx,cy,1.0)
    q=T-FR/30 if s=='A2' else T;lt=1+.022*math.sin(q*.9+1)+.012*math.sin(q*2.3+1);sh=1-.07*np.exp(-(((xx*.8+yy*.35)-(-300+((T*95)%2300)))/260)**2) if s in 'BE' else 1.   # a cloud or a tree passing the window
    im=im*br*lt;im=im*sh[...,None] if s in 'BE' else im
    i=[c[0] for c in CUT].index(s);k=(fr-(CUT[i][1]-X))/24
    if i and k<1:
        r=13*(1-k)**1.6
        if r>.6:im=disc(np.clip(im,0,1.2),r)
    return im
MUGTOP=(.452,.374)
if os.path.exists(HERE+'/mugtop.txt'):MUGTOP=tuple(map(float,open(HERE+'/mugtop.txt').read().split()))
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.74)/.26,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),4)*np.array([.10,.16,.34],np.float32)+cv2.GaussianBlur(hi,(0,0),15)*np.array([.10,.11,.13],np.float32),(1080,1920));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.55)      # faint warm halation
    g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.05;im=im+(1-g)**3*np.array([.010,.004,-.002],np.float32);im=im*VG*SCR
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;im=im+(q[p:p+1920,o:o+1080,None])*(.0135*(1-.55*g));return im
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];im=picture(sc,fr);j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is not None:
        o=picture(CUT[j][0],fr);w=(fr-(a0-X)+.5)/(2*X) if j<i else 1-(fr-(b0-X)+.5)/(2*X);w=w*w*(3-2*w);im=im*w+o*(1-w)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;al=cv2.resize(cv2.GaussianBlur(cv2.resize(ov[...,3],(540,960),interpolation=cv2.INTER_AREA),(0,0),5),(1080,1920))[...,None];im=im*(1-.50*np.clip(al*1.25,0,1));im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,95])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
