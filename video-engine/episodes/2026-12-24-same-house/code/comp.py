"""Stills -> moving pictures: sideways depth moves, cuts made by a dark door edge that sweeps past the lens, snow, candle and tree lights, dust in the sun, a pen circle on paper, words on top.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=8;W,H=1080,1920
# zoom from, zoom to, sideways parallax px, up-down parallax px, roll degrees, brightness, extra depth push
CAM=dict(A=(1.05,1.125,46,-8,.0,1.16,.04),D=(1.11,1.05,-34,10,.3,1.06,-.02),G=(1.045,1.105,40,0,.0,1.08,.04),B=(1.10,1.045,-44,0,-.5,1.05,-.03),C=(1.015,1.045,30,0,.0,1.08,.02),H=(1.05,1.10,-30,10,.0,1.14,.04),E=(1.02,1.07,34,-10,.4,1.04,.02),L=(1.05,1.105,-30,8,-.4,1.06,.03),J=(1.09,1.04,-40,0,.0,1.12,-.03),K=(1.045,1.10,34,8,.5,1.04,.03))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);TAIL=12;_im={};NAMES=[c[0] for c in CUT]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);src=lambda s:'A' if s=='Z' else s
def still(s):
    s=src(s)
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1);d=cv2.imread(S+s+'_depth.png',0)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1)
        if d is None:d=np.full((480,270),90,np.uint8)
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=W else a
        if s=='E':      # pen circle position on the untouched page
            pass
        _im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),11).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=(fr-(a-X))/max(1,(b+X)-(a-X))
    if s=='A':u=fr/(b+X)
    if s=='Z':u=1-(fr-(a-X))/(FR-(a-X));return .62*max(0,u)      # walks back to the first frame
    v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,e):z0,z1,sx,sy,ro,br,dp=CAM[src(s)];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),math.radians(ro*(e-.5)*2)
def view(s,fr):
    a,d=still(s);z,dp,sx,sy,r=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-W/2;Y_=yy-H/2;mx=W/2+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=H/2+(-q*X_+c*Y_)/zz+sy*(d-.5)*2
    return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def track(s,fr,x,y):
    d=still(s)[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,r=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-W/2)*zz;Y_=(y*H-sy*(d-.5)*2-H/2)*zz;c,q=math.cos(r),math.sin(r);return W/2+c*X_-q*Y_,H/2+q*X_+c*Y_
VG=(1-.26*np.clip(np.hypot((xx-540)/800,(yy-960)/1300)-.42,0,1)**1.6)[...,None]
def scr(hi,lo):a=(1-hi*np.clip(1-np.abs(yy-330)/430,0,1)**.7*(yy>330)-hi*(yy<=330)-lo*np.clip((yy-1200)/230,0,1)**2*(3-2*np.clip((yy-1200)/230,0,1)));return cv2.GaussianBlur(a,(0,0),30)[...,None]
SC={s:scr(*v) for s,v in dict(A=(.34,.34),D=(.42,.42),G=(.42,.44),B=(.48,.42),C=(.46,.44),H=(.32,.34),E=(.46,.42),L=(.46,.42),J=(.46,.44),K=(.50,.42)).items()}
rg=np.random.default_rng(8);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.62) for _ in range(6)]
def smoothmap(seed,s):q=np.random.default_rng(seed).random((H//s+2,W//s+2)).astype(np.float32);return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)
PH=smoothmap(3,150)*4.5
R=np.random.default_rng(21);DU=[(R.uniform(0,1),R.uniform(0,1),R.uniform(2.,7.),R.uniform(-.010,.012),R.uniform(-.014,.010),R.uniform(0,6.28),R.uniform(.10,.36)) for _ in range(80)]
SN=[(R.uniform(0,1),R.uniform(0,1),z,R.uniform(0,6.28),R.uniform(.7,1.3)) for z in list(R.uniform(.25,1.,130))+list(R.uniform(1.6,3.0,13))]
def discs(L):
    """soft round spots on a half-size canvas: x, y (0..1), radius px, alpha"""
    m=np.zeros((960,540),np.float32)
    for x,y,r,a in L:
        X0,Y0,q=x*540,y*960,r/2+1;x0,x1,y0,y1=int(max(0,X0-q-2)),int(min(540,X0+q+3)),int(max(0,Y0-q-2)),int(min(960,Y0+q+3))
        if x1<=x0 or y1<=y0:continue
        Y,Xq=np.mgrid[y0:y1,x0:x1];m[y0:y1,x0:x1]+=np.clip((r/2+.8-np.hypot(Xq-X0,Y-Y0))/1.5,0,1)*a
    return cv2.resize(cv2.GaussianBlur(m,(0,0),.8),(W,H))[...,None]
def dust(t):return discs([(((x+vx*t+.010*math.sin(t*.5+p))%1.06-.03),((y+vy*t+.008*math.cos(t*.4+p))%1.06-.03),r,a*(.65+.35*math.sin(t*1.3+p*3))*(3.2/(r+1.2))) for x,y,r,vx,vy,p,a in DU])
def snow(t):return discs([((x+.030*math.sin(t*.7*k+p)*z-.018*t*z)%1.1-.05,(y+t*.085*z*k)%1.1-.05,2.2+4.2*z if z<=1 else 11*z,(.50*z+.12) if z<=1 else .15) for x,y,z,p,k in SN])
def lights(im,t,region,g=.34):
    """tree lights far away: each blob brightens and dims at its own pace"""
    l=cv2.resize(im.max(2),(270,480),interpolation=cv2.INTER_AREA);m=np.clip((l-cv2.GaussianBlur(l,(0,0),16)-.02)*7,0,1);m=cv2.resize(cv2.GaussianBlur(m,(0,0),2.),(W,H))*region;return im*(1+g*(m*np.sin(t*1.9+PH)*.7+m*np.sin(t*3.1+PH*1.7)*.3)[...,None])
def disc(im,r):
    k=int(math.ceil(r));q=np.hypot(*np.mgrid[-k:k+1,-k:k+1]);K=np.clip(r+.5-q,0,1).astype(np.float32);K/=K.sum();return np.sqrt(np.maximum(cv2.filter2D(im*im,-1,K,borderType=cv2.BORDER_REFLECT),0))
def picture(s,fr):
    T=(fr-FR if s=='Z' else fr)/30;b=src(s);im=view(s,fr).astype(np.float32)/65535;t0=CUT[NAMES.index(s)][1]/30;br=CAM[b][5]
    if b in 'AH':e=track(s,fr,*O.PT[b].get('edge',(.74,.5)))[0] if b=='A' else 960;im=lights(im,T,np.clip((xx-e-14)/30,0,1),.30 if b=='A' else .10);br*=1+.010*math.sin(T*1.3)
    if b=='G':
        im=lights(im,T,np.clip((1235-yy)/60,0,1),.24);cx,cy=track(s,fr,*O.P_('G','candle',(.24,.49)));fl=.5+.24*math.sin(T*7.3)+.16*math.sin(T*11.9+1)+.10*math.sin(T*17.3+2);g=np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*150.**2))[...,None];im=im*(1+g*(.13*(fl-.5)))+g*(.045+.03*(fl-.5))*np.array([.30,.62,1.],np.float32);im=im+snow(T)*np.array([.98,.90,.84],np.float32)*.62
    if b=='D':bm=np.clip(1-np.abs(xx*.62-yy*.55+250)/520,0,1)[...,None];im=im+dust(T)*(bm*.50+.06)*np.array([.62,.82,1.],np.float32);br*=1+.030*math.sin(T*.9+.4)
    if b in 'BKELJC':u=.5+.5*np.sin(xx*.0035+yy*.0016+T*.55);im=im*(1-.075*u[...,None]);im=im+dust(T)*.07*np.array([.70,.88,1.],np.float32)
    if b in 'EL' and 'c0' in O.PT.get(b,{}):
        k=O.smooth((T-O.s_('l7a')-.45)/.85) if b=='E' else 1
        if k>0:
            P=np.array([track(b,fr,*O.PT[b][f'c{i}']) for i in range(16)]);tt=np.linspace(0,15*k,int(6+90*k));C_=np.stack([np.interp(tt,np.arange(16),P[:,j]) for j in(0,1)],1);C_[:,0]=cv2.GaussianBlur(C_[:,0:1],(1,9),1.6,borderType=cv2.BORDER_REPLICATE)[:,0];C_[:,1]=cv2.GaussianBlur(C_[:,1:2],(1,9),1.6,borderType=cv2.BORDER_REPLICATE)[:,0];m=np.zeros((H,W),np.float32);w=np.random.default_rng(2).normal(0,.12,len(C_));w=np.convolve(w,np.ones(7)/7,'same')
            for i in range(len(C_)-1):cv2.line(m,tuple(int(v*16) for v in C_[i]),tuple(int(v*16) for v in C_[i+1]),float(1-.35*abs(w[i])),6 if i%9 else 5,cv2.LINE_AA,4)
            if b=='L':m=cv2.dilate(m,np.ones((3,3),np.uint8))
            m=np.clip(cv2.GaussianBlur(m,(0,0),1.3)*1.1,0,1)[...,None]*.90;im=im*(1-m)+m*im*np.array([.16,.12,.92],np.float32)
    im=im*br;return im*SC[b]
def wipe(o,n,p,d):
    """a door swings past the lens: o = room we leave, n = room we enter, p 0..1, d = direction"""
    e=p*p*(3-2*p);x=(-330+(W+660)*e) if d>0 else (W+330-(W+660)*e);x=x+(yy[:, :1]-960)*.045*d;u=(xx-x)*d;a=np.clip(.5-u/110,0,1);a=(a*a*(3-2*a))[...,None];im=o*(1-a)+n*a
    q=np.clip(1-np.abs(u+10)/190,0,1);q=np.clip(q*1.9,0,1);q=(q*q*(3-2*q))[...,None];im=im*(1-.94*q)+.94*q*np.array([.020,.016,.014],np.float32)
    s=np.exp(-((u+168)/40)**2)[...,None];return im+s*.17*np.array([.36,.66,1.],np.float32)
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.72)/.28,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),4)*np.array([.10,.15,.27],np.float32)+cv2.GaussianBlur(hi,(0,0),17)*np.array([.08,.10,.14],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.55)
    im=im+.30*(im*im*(3-2*im)-im);g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.10;im=im+(1-g)**4*np.array([.022,.013,-.002],np.float32)+g*(1-g)*np.array([-.030,.004,.022],np.float32);im=im*VG      # teal in the shadows, honey in the lights
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.0135*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is None:im=picture(sc,fr)
    else:
        o,n=(j,i) if j<i else (i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=wipe(picture(CUT[o][0],fr),picture(CUT[n][0],fr),p,1 if n%2 else -1)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P,lambda x,y:track(sc,fr,x,y)).astype(np.float32)/255;al=cv2.resize(cv2.GaussianBlur(cv2.resize(ov[...,3],(540,960),interpolation=cv2.INTER_AREA),(0,0),7),(W,H))[...,None];im=im*(1-.46*np.clip(al*1.25,0,1));im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,95])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
