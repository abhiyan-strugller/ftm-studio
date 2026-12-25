"""Stills -> moving pictures: depth moves, a pump display that counts, a needle that climbs, snow, twinkling lights, a light sweep over metal; a cut is a counter drum that turns to the next picture.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O,cairocffi as C
from textures import lcd_digits,LW,LH as LHH
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=7;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, roll degrees, brightness, extra depth push, centre x, centre y (0..1)
CAM=dict(A=(1.02,1.10,36,-8,.3,1.04,.03,.48,.50),B=(1.12,1.03,-40,6,-.4,1.06,-.02,.6,.45),G=(1.03,1.11,14,-6,.8,1.10,.02,.46,.42),C=(1.03,1.13,10,-4,-.7,1.0,.008,.48,.52),S=(1.02,1.10,-34,6,-.6,1.04,.03,.48,.52),D=(1.10,1.03,-44,6,.3,1.04,-.03,.4,.5),T=(1.03,1.13,36,-8,-.5,1.06,.03,.45,.46),E=(1.03,1.11,38,-10,.4,1.02,.03,.5,.5),F=(1.10,1.02,-9,3,-.5,1.0,-.006,.5,.5),R=(1.11,1.03,34,8,.5,1.06,-.02,.55,.45),Q=(1.13,1.04,-34,6,.3,1.04,-.02,.46,.5))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def still(s):
    s=src(s)
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1);d=cv2.imread(S+s+'_depth.png',0)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1)
        if d is None:d=np.full((480,270),90,np.uint8)
        d=cv2.dilate(d,np.ones((9,9),np.uint8))
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=W else a;_im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),13).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    if s=='Z':return 0.
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=fr/(b+X) if s=='A' else (fr-(a-X))/max(1,(b+X)-(a-X));v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,e):z0,z1,sx,sy,ro,br,dp,cx,cy=CAM['A' if s=='Z' else s];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),math.radians(ro*(e-.5)*2),cx*W,cy*H
# ---------------- things that change inside the photograph
def count(t):
    """what the hero display shows"""
    W_=O.w_;f=lambda a,b,t0,d:a+(b-a)*O.smooth((t-t0)/d)
    if t<O.c1+.4:
        a,b=O.tf,W_('l1','last')
        if t<a:return f"{f(3.61,3.35,.25,1.15):.2f}"
        return f"{f(2.85,3.35,b,.55):.2f}"
    if t<O.c5+.4:return f"{f(4.56,3.35,O.c4+.35,2.3):.2f}"
    return '-.--' if (t*1.7)%1<.72 else ''
QUAD=lambda b:np.float32([[O.P_(b,k)[0]*W,O.P_(b,k)[1]*H] for k in('q0','q1','q2','q3')])
def lcd(a,txt,b):
    if not txt:return a
    s=C.ImageSurface(C.FORMAT_A8,LW,LHH);c=C.Context(s);lcd_digits(c,txt.replace('-','-'),(1,1,1,1));s.flush();m=np.frombuffer(s.get_data(),np.uint8).reshape(LHH,s.get_stride())[:,:LW].copy();M=cv2.getPerspectiveTransform(np.float32([[0,0],[LW,0],[LW,LHH],[0,LHH]]),QUAD(b));q=QUAD(b);y0,y1=int(max(0,q[:,1].min()-20)),int(min(H,q[:,1].max()+20))
    M[0:3]=np.array([[1,0,0],[0,1,-y0],[0,0,1]])@M;w=cv2.warpPerspective(m,M,(W,y1-y0),flags=cv2.INTER_AREA).astype(np.float32)/255;w=cv2.GaussianBlur(w,(0,0),.9);sh=cv2.GaussianBlur(np.roll(np.roll(w,5,0),4,1),(0,0),3);k=1-(.90*w+.16*sh*(1-w));o=a.copy();o[y0:y1]=(a[y0:y1]*k[...,None]).astype(np.uint16);return o
def needle(a,u):
    c0,qx,qz=[np.array(O.P_('G',k))*[W,H] for k in('c','qx','qz')];ax,az=(qx-c0)/.010,(qz-c0)/.010;an=math.radians(210+u*120);d=np.array([math.cos(an),-math.sin(an)]);n=np.array([-d[1],d[0]]);P=lambda r,w:c0+ax*(d[0]*r+n[0]*w)+az*(d[1]*r+n[1]*w)
    def poly(r0,r1,w0,w1):m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[(np.array([P(r0,w0),P(r1,w1),P(r1,-w1),P(r0,-w0)])*16).astype(np.int32)],1.,cv2.LINE_AA,4);return m
    m=cv2.GaussianBlur(poly(.0068,.0352,.00105,.00048),(0,0),1.3);core=cv2.GaussianBlur(poly(.0068,.0346,.00038,.00018),(0,0),1.2);sh=cv2.GaussianBlur(np.roll(m,9,0),(0,0),5);gl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480),interpolation=cv2.INTER_AREA),(0,0),8),(W,H))
    f=a.astype(np.float32)/65535;f*=(1-.5*sh)[...,None];f=f*(1-m[...,None])+m[...,None]*np.array([.06,.13,.95],np.float32)+core[...,None]*np.array([.22,.32,.05],np.float32);f+=gl[...,None]*np.array([.02,.05,.42],np.float32);return (np.clip(f,0,1)*65535).astype(np.uint16)
def fill(t):t0=O.s_('l2b')+.10;u=min(1,max(0,(t-t0)/2.6));k=u*u*(3-2*u);return .05+.92*k+.012*math.sin(t*9)*math.exp(-max(0,t-t0-2.5)*3)*(u>.96)
def view(s,fr):
    a,d=still(s);t=fr/30;b=src(s)
    if b in 'AS':a=lcd(a,count(0 if s=='Z' else t),b)
    if b=='G':a=needle(a,fill(t))
    z,dp,sx,sy,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-cx;Y_=yy-cy;mx=cx+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=cy+(-q*X_+c*Y_)/zz+sy*(d-.5)*2;return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def track(s,fr,x,y):
    d=still(s)[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-cx)*zz;Y_=(y*H-sy*(d-.5)*2-cy)*zz;c,q=math.cos(r),math.sin(r);return cx+c*X_-q*Y_,cy+q*X_+c*Y_
VG=(1-.24*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.42,0,1)**1.4)[...,None]
LOW=(1-.26*np.clip((yy-1180)/300,0,1)**1.3-.12*np.clip((330-yy)/330,0,1))[...,None]
rg=np.random.default_rng(31);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(6)]
PH=cv2.resize(cv2.GaussianBlur(rg.standard_normal((30,17)).astype(np.float32),(0,0),.8),(W,H),interpolation=cv2.INTER_CUBIC)*7
FL=[(rg.uniform(0,W),rg.uniform(0,H),k,rg.uniform(.8,1.25),rg.uniform(0,6.3)) for k,n in((0,70),(1,34),(2,9)) for _ in range(n)]
def snow(im,t):
    for k,(r,v,dr,bl,op) in enumerate(((3.4,150,18,1.5,.80),(6.0,265,34,2.4,.66),(15,470,60,7,.34))):
        m=np.zeros((H//2,W//2),np.float32)
        for x0,y0,q,s,p in FL:
            if q!=k:continue
            x=(x0+dr*t+22*math.sin(t*1.1+p))%(W+60)-30;y=(y0+v*s*t)%(H+80)-40;cv2.ellipse(m,(int(x*8),int(y*8)),(int(r*s*8),int(r*s*(1.15+v/900)*8)),0,0,360,1.,-1,cv2.LINE_AA,4)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),bl),(W,H))[...,None]*op;im=im*(1-m)+m*np.array([.97,.94,.90],np.float32)
    return im
def picture(s,fr):
    T=0. if s=='Z' else fr/30;b=src(s);im=view(s,fr).astype(np.float32)/65535;br=CAM['A' if s=='Z' else s][5]
    if b in 'AES':l=im.max(2,keepdims=True);hi=np.clip((l-.60)*3,0,1)*np.clip((.16-still(s)[1])/.10,0,1)[...,None];hi=hi*(np.clip((720-xx)/60,0,1)[...,None] if b=='E' else 1);im=im*(1-hi*(.17+.17*np.sin(T*2.6+PH))[...,None])
    if b in 'BDCGRT':u=(T*.33+{'B':.1,'D':.45,'C':.2,'G':.0,'R':.3,'T':.1}[b])%1.3-.15;bd=np.exp(-(((xx+yy*.35)/(W*1.6)-u)/.10)**2)[...,None];l=im.max(2,keepdims=True);im=im*(1+(.30 if b!='G' else .12)*bd*np.clip(l*1.6,0,1))
    if b in 'E':im=im*(1-.06*(.5+.5*np.sin(xx*.0030+yy*.0017+T*.62))[...,None])
    im=im*br*LOW
    if b=='F':im=snow(im,T)
    return im
def drum(o,n,p):
    """the picture sits on a counter drum: it turns upwards and the next one comes from below, darker where the drum curves away"""
    e=p*p*(3-2*p);v=6*p*(1-p);G=70;off=(H+G)*e;i=int(round(off));q=np.zeros((H,W,3),np.float32);k=H-i
    if k>0:q[:k]=o[i:]
    a=max(0,k+G)
    if a<H:q[a:]=n[:H-a]
    k_=max(1,int(v*(H+G)/(2*X)*.42))|1;q=cv2.blur(q,(1,k_)) if k_>2 else q;amt=min(1,v*1.1);y=(yy[:,:1]/H-.5)*2;return q*(1-amt*.62*np.abs(y)**2.2)[...,None]
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.72)/.28,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),4)*np.array([.11,.12,.14],np.float32)+cv2.GaussianBlur(hi,(0,0),20)*np.array([.07,.09,.12],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.5)
    im=im+.26*(im*im*(3-2*im)-im);g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.07;im=im+(1-g)**4*np.array([.020,.009,-.007],np.float32)+g*g*(1-g)*np.array([-.070,.006,.050],np.float32);im=im*VG      # petrol blue in the shadows, amber in the lights
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.011*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is None:im=picture(sc,fr)
    else:
        o,n=(j,i) if j<i else (i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=drum(picture(CUT[o][0],fr),picture(CUT[n][0],fr),p)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,95])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
