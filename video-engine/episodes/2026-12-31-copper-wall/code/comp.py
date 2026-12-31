"""Stills -> moving pictures: slow dolly moves with depth, work-light sweeps on the metal, snow, dust; the wall opens by itself in the first second; a cut looks through a copper pipe that comes towards the camera.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=7;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, slide of the whole frame px, roll degrees, brightness, extra depth push, centre x, centre y (0..1)
CAM=dict(W=(1.05,1.05,0,0,0,0,1.0,0,.5,.5),A=(1.04,1.11,26,-10,0,.5,1.02,.03,.86,.52),D=(1.14,1.05,-34,12,24,-.6,1.02,.02,.50,.50),C=(1.05,1.12,34,-12,-24,.4,1.02,.03,.55,.62),M=(1.12,1.05,-30,8,22,-.4,1.0,.02,.50,.60) if 'M' not in O.BASE else (1.30,1.38,-24,8,20,-.4,1.0,.01,.30,.74),B=(1.05,1.15,36,-8,-20,.6,1.02,.03,.46,.60),E=(1.13,1.05,-34,8,24,-.5,1.02,.02,.50,.60),N=(1.05,1.11,28,-6,-20,.5,1.0,.02,.46,.62) if 'N' not in O.BASE else (1.30,1.38,24,-6,-18,.5,1.0,.02,.30,.55),F=(1.05,1.14,36,-8,24,.5,1.02,.03,.48,.60),G=(1.05,1.15,24,-6,-10,.3,1.02,.04,.50,.52),H=(1.12,1.05,-20,8,-24,-.4,1.02,-.01,.50,.55),I=(1.05,1.15,34,-10,20,-.5,1.02,.03,.60,.62))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def still(s):
    s=src(s)
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1);d=cv2.imread(S+s+'_depth.png',0)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1)
        if a is None:a=(still('A')[0] if s!='A' else np.full((H,W,3),90,np.uint8))
        if d is None:d=np.full((480,270),90,np.uint8)
        d=cv2.dilate(d,np.ones((9,9),np.uint8))
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        if a.shape[1]!=W:
            f=np.clip(cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LANCZOS4),0,65535);f=np.clip(f+.45*(f-cv2.GaussianBlur(f,(0,0),1.1)),0,65535);a=f.astype(np.uint16)
        _im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),13).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    if s=='Z':return 0.
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=fr/(b+X) if i==0 else (fr-(a-X))/max(1,(b+X)-(a-X));v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,e):z0,z1,sx,sy,sl,ro,br,dp,cx,cy=CAM['W' if s=='Z' else s];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),sl*(e-.5),math.radians(ro*(e-.5)*2),cx*W,cy*H
def view(s,fr,push=0.):
    a,d=still(s);z,dp,sx,sy,sl,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-cx-sl-push;Y_=yy-cy;mx=cx+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=cy+(-q*X_+c*Y_)/zz+sy*(d-.5)*2;return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def track(s,fr,x,y):
    d=still(s)[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,sl,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-cx)*zz;Y_=(y*H-sy*(d-.5)*2-cy)*zz;c,q=math.cos(r),math.sin(r);return cx+sl+c*X_-q*Y_,cy+q*X_+c*Y_
VG=(1-.22*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.42,0,1)**1.4)[...,None]
LOW=(1-.22*np.clip((yy-1200)/320,0,1)**1.3)[...,None]
rg=np.random.default_rng(1231);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(6)]
FL=[(rg.uniform(0,W),rg.uniform(0,H),k,rg.uniform(.8,1.25),rg.uniform(0,6.3)) for k,n in((0,60),(1,22),(2,5)) for _ in range(n)]
def snow(im,t):
    for k,(r,v,dr,bl,op) in enumerate(((2.8,95,14,1.4,.75),(5.0,170,26,2.4,.55),(13,300,44,7,.26))):
        m=np.zeros((H//2,W//2),np.float32)
        for x0,y0,q,s,p in FL:
            if q!=k:continue
            x=(x0+dr*t+24*math.sin(t*.9+p))%(W+60)-30;y=(y0+v*s*t)%(H+80)-40;cv2.ellipse(m,(int(x*8),int(y*8)),(int(r*s*8),int(r*s*(1.10+v/900)*8)),0,0,360,1.,-1,cv2.LINE_AA,4)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),bl),(W,H))[...,None]*op;im=im*(1-m)+m*np.array([.98,.95,.92],np.float32)
    return im
def fbm(w,h,seed,cells):
    q=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1.
    for k in range(4):
        n=cells*2**k;t=q.standard_normal((n*h//w+1,n)).astype(np.float32);t=np.vstack([t,t[:2]]);o+=a*cv2.resize(np.hstack([t,t[:,:1]]),(w,h),interpolation=cv2.INTER_CUBIC);a*=.5
    return (o-o.min())/(o.max()-o.min())
N1,N2=fbm(270,960,3,5),fbm(270,960,4,9)
sy_,sx_=(np.mgrid[0:240,0:135].astype(np.float32)*8+4)
MOT=[(rg.uniform(0,W),rg.uniform(380,1500),rg.uniform(1.4,3.4),rg.uniform(0,6.3),rg.uniform(.5,1.2)) for _ in range(30)]
def motes(im,t):
    m=np.zeros((H//2,W//2),np.float32)
    for x,y,r,p,v in MOT:
        cv2.circle(m,(int(((x+16*v*t+20*math.sin(t*.5+p))%W)*8),int(((y-10*v*t+14*math.sin(t*.4+p*2))%H)*8)),int(r*8),(.35+.65*math.sin(t*1.3*v+p)**2),-1,cv2.LINE_AA,4)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.3),(W,H))[...,None]*.17;return im+m*np.array([.80,.92,1.],np.float32)*(.25+im.max(2,keepdims=True))
# ---------------- the wall opens: crumbling edge that grows from the pipes outwards
CR=fbm(270,480,11,7);DD=np.hypot((np.mgrid[0:480,0:270][1]-118)/150.,(np.mgrid[0:480,0:270][0]-262)/265.).astype(np.float32);CRK=cv2.resize(DD+.62*(CR-.5)+.10*(fbm(270,480,12,34)-.5),(W,H),interpolation=cv2.INTER_CUBIC)
CHIPS=[(rg.uniform(0,6.28),rg.uniform(.15,1.0),rg.uniform(2,8),rg.uniform(-60,60),rg.uniform(.7,1.),rg.uniform(3,6)) for _ in range(150)]
OP0,OP1=.12,1.30
def opening(inside,t):
    u=min(1,max(0,(t-OP0)/(OP1-OP0)));k=(u**1.25)*1.75-.12+.10*0
    if u>=1:return inside
    w=view('Z',0).astype(np.float32)/65535*CAM['W'][6];d=CRK-k                    # d<0: open
    a=np.clip(-d*W*.16+.5,0,1)[...,None];sh=np.exp(-np.clip(-d,0,None)/.075)[...,None];ins=inside*(1-.62*sh);edge=(np.clip(1-np.abs(d-.016)/.018,0,1))[...,None];gy=np.array([.62,.68,.70],np.float32)*(.72+.45*cv2.resize(N2[:480],(W,H))[...,None]);im=ins*a+w*(1-a);crack=np.exp(-((d-.055)/.006)**2)[...,None];im=im*(1-.38*crack);im=im*(1-edge)+gy*edge if k>-.1 else im
    m=np.zeros((H,W),np.float32)
    for an,t0,r,vx,l,n in CHIPS:
        age=t-OP0-t0*(OP1-OP0)
        if 0<age<.9:rr_=((t0**1.25)*1.75-.12)*.95;x=.437*W+math.cos(an)*rr_*600+vx*age*2;y=.546*H+math.sin(an)*rr_*1060+1500*age*age+40*age;cv2.circle(m,(int(x*8),int(y*8)),int(r*8),l,-1,cv2.LINE_AA,3)
    m=cv2.blur(m,(1,9))[...,None];return im*(1-m)+m*np.array([.66,.71,.73],np.float32)
def picture(s,fr,push=0.):
    T=fr/30;b=src(s);im=view(s,0 if s=='Z' else fr,push).astype(np.float32)/65535;br=CAM['W' if s=='Z' else s][6]
    if b!='W':
        k=1+(.03 if b=='H' else .05)*np.sin(sx_*.0021+sy_*.0011-T*.85)
        im*=cv2.resize(k,(W,H))[...,None]
        if b!='H':u=(T*.34+dict(A=.0,D=.5,C=.1,B=.7,E=.3,F=.9,G=.4,I=.2,M=.6,N=.8)[b])%1.5-.25;bd=cv2.resize(.34*np.exp(-(((sx_+sy_*.45)/(W*1.8)-u)/.11)**2),(W,H));l=cv2.min(cv2.max(cv2.max(im[...,0],im[...,1]),im[...,2])*1.6,1.);im*=(1+bd*l)[...,None]      # a work light swings past and runs over the metal
    im=im*br
    if b=='D':g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=(g+(im-g)*.66)*np.array([.96,1.05,1.0],np.float32)      # light bounced inside a tube turns too red
    if b=='H':im=np.clip(im*.84,0,2)**1.32;g=cv2.transform(im,GR_)[...,None];im=np.clip(g+(im-g)*1.34,0,2);l=im.max(2,keepdims=True);im=im*np.where(l>.55,(.55+.24*np.tanh((l-.55)/.24))/np.maximum(l,1e-3),1.)      # hold back the shine on the top plate
    if s=='A' and T<OP1:im=opening(im,T)
    im=im*LOW
    if b=='H':im=snow(im,T)
    if b in 'AGCEIMN':im=motes(im,T)
    return im
# ---------------- the cut: through a pipe
def iris(i,j,fr,p,n):
    e=p**1.7*(1.0) ;cx=540+(-60 if n%2 else 70);cy=960+(40 if n%2 else -30);R=26+1330*e;w=30+92*p;r=np.hypot(xx-cx,(yy-cy));o=picture(i,fr);q=picture(j,fr)
    z=1.10-.10*p;mx=((xx-cx)/z+cx).astype(np.float32);my=((yy-cy)/z+cy).astype(np.float32);q=cv2.remap(q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    k=1+.10*p;o=cv2.remap(o,((xx-cx)/k+cx).astype(np.float32),((yy-cy)/k+cy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    d=r-R;a=np.clip(-d/1.5+.5,0,1)[...,None];sh=np.exp(-np.clip(-d,0,None)/(40+90*p))[...,None];q=q*(1-.72*sh);im=o*(1-.50*np.exp(-(np.clip(d-w,0,None)/46)**2)[...,None]);im=im*(1-a)+q*a
    th=np.arctan2(yy-cy,xx-cx);v=np.clip(d/w,0,1);L=.50+.30*np.cos(th*1+2.2)+.20*np.cos(th*3+1.1)+.35*np.exp(-((np.angle(np.exp(1j*(th+2.25))))/.22)**2)+.22*np.exp(-((np.angle(np.exp(1j*(th-.75))))/.16)**2);prof=.42+.75*np.exp(-((v-.30)/.13)**2)+.30*np.exp(-((v-.82)/.09)**2)-.25*np.exp(-((v-.58)/.10)**2);c=(L*prof)[...,None]*np.array([.30,.50,.90],np.float32)*(1+.05*SG[...,None]);c=c+np.clip(c.max(2,keepdims=True)-.85,0,1)*np.array([.6,.45,.2],np.float32)
    ring=(np.clip(d/1.5+.5,0,1)*np.clip((w-d)/1.5+.5,0,1))[...,None];return im*(1-ring)+np.clip(c,0,1.1)*ring
SG=cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),sigmaX=2,sigmaY=.8);SG/=SG.std()
GR_=np.array([[.114,.587,.299]],np.float32)
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.74)/.26,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),5)*np.array([.10,.11,.13],np.float32)+cv2.GaussianBlur(hi,(0,0),22)*np.array([.07,.08,.10],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.45)
    im=im+.34*(im*im*(3-2*im)-im);g=cv2.transform(im,GR_)[...,None];im=(g+(im-g)*1.05)*VG;q4=1-g;q4=q4*q4;q4=q4*q4*VG;hg=g*g*(1-g)*VG;im+=cv2.merge([q4[...,0]*.020-hg[...,0]*.030,q4[...,0]*.012+hg[...,0]*.004,-q4[...,0]*.004+hg[...,0]*.030])      # teal in the shadows, warm in the lights
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.009*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is None:im=picture(sc,fr)
    else:
        o,n=(j,i) if j<i else (i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=iris(CUT[o][0],CUT[n][0],fr,p,n)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.png',frame(int(x)))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
