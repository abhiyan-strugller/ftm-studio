"""Stills -> moving pictures: slider moves with depth, drifting window light, steam and snow; a cut is the magnetic stripe of a card swiped across the picture.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=8;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, slide of the whole frame px, roll degrees, brightness, extra depth push, centre x, centre y (0..1)
CAM=dict(A=(1.05,1.15,40,-8,-26,.5,1.02,.03,.44,.50),B=(1.13,1.05,-42,10,30,-.5,.98,-.02,.45,.42),M=(1.40,1.50,16,6,18,.5,1.0,.01,.96,.72),C=(1.05,1.13,30,-8,-26,-.5,1.02,.02,.42,.60),D=(1.13,1.05,-38,6,28,.4,1.02,-.02,.55,.48),K=(1.05,1.17,34,-8,-24,-.8,1.03,.02,.40,.50),E=(1.05,1.13,36,-8,22,.5,1.0,.03,.42,.62),S=(1.14,1.05,-36,8,-26,-.5,1.02,-.02,.60,.45),J=(1.05,1.12,12,-5,30,.4,1.0,.008,.48,.55),L=(1.12,1.05,-12,5,-30,-.4,1.0,-.008,.48,.55),G=(1.05,1.13,8,-4,34,.4,1.02,.003,.45,.48),H=(1.12,1.05,-10,4,-32,-.4,1.12,-.004,.5,.48),Q=(1.05,1.13,36,-6,24,.5,1.02,.03,.5,.5))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def still(s):
    s=src(s)
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1);d=cv2.imread(S+s+'_depth.png',0)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1)
        if a is None:a=still('A')[0]
        if d is None:d=np.full((480,270),90,np.uint8)
        d=cv2.dilate(d,np.ones((9,9),np.uint8))
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        if a.shape[1]!=W:
            f=np.clip(cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LANCZOS4),0,65535);f=np.clip(f+.45*(f-cv2.GaussianBlur(f,(0,0),1.1)),0,65535);a=f.astype(np.uint16)
        _im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),13).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    if s=='Z':return 0.
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=fr/(b+X) if s=='A' else (fr-(a-X))/max(1,(b+X)-(a-X));v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,e):z0,z1,sx,sy,sl,ro,br,dp,cx,cy=CAM['A' if s=='Z' else s];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),sl*(e-.5),math.radians(ro*(e-.5)*2),cx*W,cy*H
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
def steam(im,fr,t):
    """thin steam over the coffee: two layers of noise that rise at different speeds inside a plume that widens and bends"""
    px,py=track('G',fr,*O.P_('G','rim'));Hh=620.;g=lambda n,v,k:cv2.remap(n,((gx*k+18*np.sin(gy*.016-t*1.1)))%269,(gy*k+v*t)%958,cv2.INTER_LINEAR);gy,gx=np.mgrid[0:480,0:270].astype(np.float32);Y=gy*4;Xx=gx*4;up=np.clip((py-Y)/Hh,0,1);ins=(Y<py+12).astype(np.float32);cx=px+44*np.sin(up*4.2-t*.8)*up+26*up;w=58+105*up
    m=np.exp(-((Xx-cx)/w)**2)*ins*np.clip(up/.05,0,1)*(1-up)**1.3;n=g(N1,46,1.)*g(N2,74,1.);m=m*np.clip((n-.16)*3.4,0,1);m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(W,H))[...,None]*.62;return im*(1-m)+m*np.array([.99,.96,.94],np.float32)
MOT=[(rg.uniform(0,W),rg.uniform(380,1500),rg.uniform(1.4,3.4),rg.uniform(0,6.3),rg.uniform(.5,1.2)) for _ in range(30)]
def motes(im,t):
    m=np.zeros((H//2,W//2),np.float32)
    for x,y,r,p,v in MOT:
        cv2.circle(m,(int(((x+16*v*t+20*math.sin(t*.5+p))%W)*8),int(((y-10*v*t+14*math.sin(t*.4+p*2))%H)*8)),int(r*8),(.35+.65*math.sin(t*1.3*v+p)**2),-1,cv2.LINE_AA,4)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.3),(W,H))[...,None]*.17;return im+m*np.array([.80,.92,1.],np.float32)*(.25+im.max(2,keepdims=True))
def picture(s,fr,push=0.):
    T=0. if s=='Z' else fr/30;b=src(s);im=view(s,fr,push).astype(np.float32)/65535;br=CAM['A' if s=='Z' else s][6]
    k={'C':.03,'G':.03}.get(b,.085);im=im*(1+k*np.sin(xx*.0021+yy*.0011-T*.85)[...,None])          # a slow cloud over the window
    if b in 'KESQMAD':u=(T*.30+{'K':.2,'E':.5,'S':.9,'Q':.1,'M':.6,'A':.15,'D':.4}[b])%1.4-.2;bd=np.exp(-(((xx+yy*.35)/(W*1.6)-u)/.10)**2)[...,None];l=im.max(2,keepdims=True);im=im*(1+.16*bd*np.clip(l*1.5,0,1))
    im=im*br*LOW
    if b=='G':im=snow(steam(im,fr,T),T)
    if b in 'JLH':im=motes(im,T)
    return im
# ---------------- the magnetic stripe
SG=cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),sigmaX=26,sigmaY=.8);SG/=SG.std()
def stripe(i,j,fr,p,sgn):
    e=p*p*(3-2*p);BW=430.;c=-BW*.75-150+(W+BW*1.5+300)*e;u=xx if sgn>0 else W-xx;u=u+(yy-960)*.10;q=u-c      # q<0: already swiped, the new picture; q>0: still the old one
    o=picture(i,fr,sgn*150*e*e);n=picture(j,fr,-sgn*150*(1-e)**2);v=6*p*(1-p);k=int(v*26)|1
    if k>2:o=cv2.blur(o,(k,1));n=cv2.blur(n,(k,1))
    a=np.clip(-q/26+.5,0,1)[...,None];im=o*(1-a)+n*a;sh=np.exp(-(np.clip(np.abs(q)-BW/2,0,None)/38)**2)[...,None];im=im*(1-.45*sh);b=np.clip((BW/2-np.abs(q))/14+.5,0,1)[...,None];r=q/(BW/2)
    base=np.array([.052,.040,.050],np.float32)*(1+.16*SG[...,None])+np.exp(-((r+.42)/.05)**2)[...,None]*np.array([.20,.19,.21],np.float32)+np.exp(-((r-.25)/.30)**2)[...,None]*np.array([.050,.042,.052],np.float32)+(np.abs(np.abs(r)-.93)<.012).astype(np.float32)[...,None]*.10
    return im*(1-b)+base*b
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.74)/.26,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),5)*np.array([.10,.11,.13],np.float32)+cv2.GaussianBlur(hi,(0,0),22)*np.array([.07,.08,.10],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.45)
    im=im+.34*(im*im*(3-2*im)-im);g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.05;im=im+(1-g)**4*np.array([.016,-.004,.010],np.float32)+g*g*(1-g)*np.array([-.045,.006,.040],np.float32);im=im*VG      # plum in the shadows, champagne in the lights
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.009*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is None:im=picture(sc,fr)
    else:
        o,n=(j,i) if j<i else (i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=stripe(CUT[o][0],CUT[n][0],fr,p,1 if n%2 else -1)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.png',frame(int(x)))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
