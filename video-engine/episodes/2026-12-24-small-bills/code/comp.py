"""Stills -> moving pictures: depth camera drift, rack-focus cuts, highlighter on the paper, breathing slot light, flashlight flicker, dust, leaf shadows, words on top.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=5;W,H=1080,1920
# zoom from, zoom to, sideways parallax px, up-down parallax px, roll degrees, brightness, extra depth push
CAM=dict(A=(1.035,1.115,20,-10,.0,1.06,.05),B=(1.13,1.05,-26,8,.5,1.0,-.03),G=(1.05,1.10,44,0,-.5,.96,.02),C=(1.04,1.12,-24,12,.0,1.04,.05),D=(1.10,1.045,40,0,.0,.98,-.04),H=(1.05,1.11,-46,0,.4,1.02,.03),I=(1.12,1.05,18,16,-.6,1.10,-.04),F=(1.045,1.115,-22,-10,.0,1.12,.05),E=(1.13,1.045,20,6,.6,.98,-.04))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);TAIL=11;_im={}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def cvd(f,r):
    """lens-like blur (round, not gaussian) for things far behind the focus"""
    k=int(r);q=np.hypot(*np.mgrid[-k:k+1,-k:k+1]);K=np.clip(r+.5-q,0,1).astype(np.float32);K/=K.sum();h=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.filter2D(h,-1,K,borderType=cv2.BORDER_REFLECT),(W,H),interpolation=cv2.INTER_CUBIC)
def retouch(s,a):
    f=a.astype(np.float32)
    if s in 'CH':
        b,g,q=f[...,0],f[...,1],f[...,2];gr=cv2.GaussianBlur(np.clip((g-np.maximum(q,b)*1.05)/9000,0,1),(0,0),2)[...,None];L=np.array([.114,.587,.299],np.float32);l=(f@L)[...,None];f=f*gr+(1-gr)*(l+(f-l)*.45)*np.array([1.05,1.,.965],np.float32)      # brushed steel picked up too much brown from the room
        m=((b/np.maximum(q,1)>1.35)&(yy<.24*H)).astype(np.uint8);m=cv2.morphologyEx(np.pad(m,80),cv2.MORPH_CLOSE,np.ones((91,91),np.uint8))[80:-80,80:-80]
        if m.any():      # the screen: far behind the focus, never evenly lit, a window reflected in dusty glass
            edge=np.array([np.where(m[:,x])[0].max() if m[:,x].any() else 0 for x in range(W)],np.float32);edge=np.polyval(np.polyfit(np.arange(W)[edge>0],edge[edge>0],1),np.arange(W))[None];o=a.astype(np.float32);o=np.where(m[...,None]>0,o,cv2.GaussianBlur(o*m[...,None],(0,0),60)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),60),1e-3)[...,None]);w=cvd(cvd(o,17),15);lw=(w@L)[...,None];w=lw+(w-lw)*.50
            u,v=xx/W,yy/np.maximum(edge,60);sm=cv2.GaussianBlur(np.random.default_rng(5).random((H//8,W//8)).astype(np.float32),(0,0),9);sm=cv2.resize((sm-sm.min())/(sm.max()-sm.min()),(W,H),interpolation=cv2.INTER_CUBIC);w=w*(.62+.55*np.clip(1-((u-.5)/.75)**2,0,1)*np.clip(1.15-.5*np.abs(v-.45),0,1))[...,None]*(.88+.26*sm)[...,None]
            rf=np.exp(-((u*.9+v*.42-.52)/.16)**2)+.5*np.exp(-((u*.9+v*.42-.98)/.07)**2);w=w+(rf*(.55+.6*sm)*6200)[...,None]*np.array([1.,.96,.90],np.float32);t=np.clip((edge-yy)/9+.5,0,1).astype(np.float32);t=cv2.GaussianBlur(t,(0,0),6)[...,None];f=f*(1-t)+w*t
    if s in 'AI':
        d=cv2.resize(cv2.imread(S+s+'_depth.png',0),(W,H)).astype(np.float32)/255;far=cv2.GaussianBlur((d<(.20 if s=='A' else .16)).astype(np.float32),(0,0),7)*np.clip((.27*H-yy)/60,0,1);w=cvd(cvd(f,20),14);far=far[...,None];lw=w.mean(2,keepdims=True);f=f*(1-far)+(lw+(w-lw)*.75)*far      # the panel behind the drawer melts away
        l=f.mean(2);sat=(f.max(2)-f.min(2))/np.maximum(f.max(2),1);pl=np.clip((.34-sat)*6,0,1)*np.clip((30000-l)/9000,0,1)*(1-far[...,0]);pl=cv2.GaussianBlur(pl,(0,0),4);lo=cv2.bilateralFilter(cv2.resize(l/65535,(W//2,H//2),interpolation=cv2.INTER_AREA),0,.09,22);lo=cv2.resize(lo,(W,H))*65535;q=1+(np.clip(lo/np.maximum(l,300),.6,1.6)-1)*.55*pl;f=f*q[...,None]      # calmer clouds on the black plastic, edges kept
    return np.clip(f,0,65535).astype(np.uint16)
def still(s):
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1);d=np.full((480,270),90,np.uint8)
        else:d=cv2.imread(S+s+'_depth.png',0)
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=W else a;a=retouch(s,a);_im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),10).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    i=[c[0] for c in CUT].index(s);a,b=CUT[i][1],CUT[i][2];u=(fr-(a-X))/max(1,(b+X)-(a-X))
    if i==0:u=(fr if fr<FR-TAIL-2 else fr-FR)/(b+X)          # the last frames run into frame 0
    v=min(1,max(-.12,u));e=.72*v+.28*(v*v*(3-2*v) if v>0 else 0);return e
def geom(s,e):z0,z1,sx,sy,ro,br,dp=CAM[s];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),math.radians(ro*(e-.5)*2)
def view(s,fr,img=None):
    a,d=still(s);a=a if img is None else img;z,dp,sx,sy,r=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-W/2;Y_=yy-H/2;mx=W/2+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=H/2+(-q*X_+c*Y_)/zz+sy*(d-.5)*2
    return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def track(s,fr,x,y):
    """where a point of the still lands on screen after the camera move"""
    d=still(s)[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,r=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-W/2)*zz;Y_=(y*H-sy*(d-.5)*2-H/2)*zz;c,q=math.cos(r),math.sin(r);return W/2+c*X_-q*Y_,H/2+q*X_+c*Y_
VG=(1-.24*np.clip(np.hypot((xx-540)/800,(yy-960)/1300)-.42,0,1)**1.6)[...,None]
def scr(hi,lo):a=(1-hi*np.clip(1-np.abs(yy-300)/420,0,1)**.7*(yy>300)-hi*(yy<=300)-lo*np.clip((yy-1200)/230,0,1)**2*(3-2*np.clip((yy-1200)/230,0,1)));return cv2.GaussianBlur(a,(0,0),30)[...,None]
SC={s:scr(*v) for s,v in dict(A=(.46,.36),B=(.50,.44),G=(.52,.46),C=(.50,.46),D=(.52,.40),H=(.46,.46),I=(.44,.40),F=(.30,.30),E=(.44,.40)).items()}
rg=np.random.default_rng(3);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.62) for _ in range(6)]
R=np.random.default_rng(11);DU=[(R.uniform(0,1),R.uniform(0,1),R.uniform(2.,8.5),R.uniform(-.012,.012),R.uniform(-.018,.006),R.uniform(0,6.28),R.uniform(.10,.40)) for _ in range(90)]
def dust(im,t,light,g=1.):
    """slow dust in the light; big soft discs are close to the lens"""
    m=np.zeros((960,540),np.float32)
    for x,y,r,vx,vy,p,a in DU:
        X0=((x+vx*t+.010*math.sin(t*.5+p))%1.06-.03)*540;Y0=((y+vy*t+.008*math.cos(t*.4+p))%1.06-.03)*960;q=r/2+1;x0,x1,y0,y1=int(max(0,X0-q-2)),int(min(540,X0+q+3)),int(max(0,Y0-q-2)),int(min(960,Y0+q+3))
        if x1<=x0 or y1<=y0:continue
        Y,Xq=np.mgrid[y0:y1,x0:x1];d=np.hypot(Xq-X0,Y-Y0);k=np.clip((r/2+.7-d)/1.3,0,1)*a*(.65+.35*math.sin(t*1.3+p*3))*(3.2/(r+1.2));m[y0:y1,x0:x1]+=k
    return im+cv2.resize(cv2.GaussianBlur(m,(0,0),.7),(W,H))[...,None]*light*g
def tile(n,seed):
    r=np.random.default_rng(seed);o=np.zeros((n,n),np.float32)
    for k in range(4):m=4*2**k;g=np.pad(r.random((m,m)).astype(np.float32),2,'wrap');b=cv2.resize(g,None,fx=n/m,fy=n/m,interpolation=cv2.INTER_CUBIC);q=int(2*n/m);o+=b[q:q+n,q:q+n]*.6**k
    return (o-o.min())/(o.max()-o.min())
N1=tile(512,5)
def leaves(t):
    """soft shade of a branch moving outside the window"""
    h,w=240,135;Y,Xq=np.mgrid[0:h,0:w].astype(np.float32);u=Xq*1.5+Y*.7+7*math.sin(t*.8)+3*math.sin(t*1.9+1);v=Y*1.1-Xq*.4+5*math.sin(t*.62+2);n=cv2.remap(N1,u%512,v%512,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);return cv2.resize(cv2.GaussianBlur(np.clip((n-.50)*5,0,1),(0,0),3.),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
def flick(t,t0):
    """old flashlight: two short dips, then steady"""
    q=1.
    for a,w,dp in((.16,.05,.55),(.40,.07,.35)):q-=dp*math.exp(-((t-t0-a)/w)**2)
    return q
def disc(im,r):
    k=int(math.ceil(r));q=np.hypot(*np.mgrid[-k:k+1,-k:k+1]);K=np.clip(r+.5-q,0,1).astype(np.float32);K/=K.sum();return np.sqrt(np.maximum(cv2.filter2D(im*im,-1,K,borderType=cv2.BORDER_REFLECT),0))
_g={}
def picture(s,fr):
    T=(fr if not (s=='A' and fr>FR-TAIL-2) else fr-FR)/30;im=view(s,fr).astype(np.float32)/65535;i=[c[0] for c in CUT].index(s);t0=CUT[i][1]/30;br=CAM[s][5]*(1+.012*math.sin(T*1.1+1)+.007*math.sin(T*2.7+2))
    if s in 'CH':      # the slot light breathes like a machine waiting
        g=im[...,1]-np.maximum(im[...,0]*.9,im[...,2]*1.05);m=cv2.GaussianBlur(np.clip(g*5,0,1),(0,0),3)[...,None];p=.5+.5*math.cos((T-t0)*2*math.pi/1.7);p=p*p*(3-2*p);im=im*(1-m*(1-(.38+.72*p)));ha=cv2.resize(cv2.GaussianBlur(cv2.resize(im*m,(270,480),interpolation=cv2.INTER_AREA),(0,0),9),(W,H));im=im+ha*.55*p
    if s=='G':
        pts=O.PT.get('G',{});k=O.smooth((fr/30-O.b1-.45)/1.9)
        if 'q0' in pts and k>0:
            q=[np.array(track('G',fr,*np.array(pts[n]))) for n in('q0','q1','q2','q3')];c0,c1=q[0]+(q[1]-q[0])*.0,q[3]+(q[2]-q[3])*.0;e0,e1=q[0]+(q[1]-q[0])*k*.93,q[3]+(q[2]-q[3])*k*.93;m=np.zeros((H,W),np.float32);n=24;tp=[c0+(e0-c0)*u+np.array([0,2.2*math.sin(u*k*9)]) for u in np.linspace(0,1,n)];bt=[c1+(e1-c1)*u+np.array([0,2.2*math.sin(u*k*11+1)]) for u in np.linspace(1,0,n)]
            cv2.fillPoly(m,[np.array(tp+bt,np.float32).round().astype(np.int32)],1.,cv2.LINE_AA);m=cv2.GaussianBlur(m,(0,0),2.2)[...,None]*.92;im=im*(1-m)+m*im*np.array([.16,1.02,.90],np.float32)
    if s in 'BGE':im=im*(1-.17*leaves(T))
    if s=='F':
        f=flick(T,t0);l=np.clip((im[...,2]-im[...,0]*1.02)*3.2,0,1);w=cv2.GaussianBlur(l,(0,0),12)[...,None];im=im*(1-w*(1-f));L=track('F',fr,*O.P_('F','lens'));B_=track('F',fr,*O.P_('F','bend'));d=np.array(B_)-np.array(L);n=np.hypot(*d);d=d/n;al=((xx-L[0])*d[0]+(yy-L[1])*d[1]);ac=np.abs(-(xx-L[0])*d[1]+(yy-L[1])*d[0]);wd=46+np.maximum(al,0)*.30;cone=np.exp(-(ac/wd)**2*1.6)*np.clip(al/26,0,1)*np.exp(-np.maximum(al,0)/520);cone=cone[...,None]*f
        im=im+cone*np.array([.085,.135,.185],np.float32);im=dust(im,T,(cone*.9+.03)*np.array([.62,.82,1.],np.float32),1.1)
    if s in 'AI':b=np.clip((900-np.abs(xx*.55+yy*.5-760))/900,0,1)[...,None];im=dust(im,T,b*np.array([.70,.80,.88],np.float32),.42)
    if s=='E':im=dust(im,T,np.array([.45,.66,.85],np.float32),.22)
    im=im*br;k=(fr-(CUT[i][1]-X))/20 if i else 1;o=(CUT[i][2]+X-fr)/12 if i+1<len(CUT) and not (s=='A' and fr>FR/2) else 1;r=15*max((1-k)**1.5 if k<1 else 0,(1-o)**1.7 if o<1 else 0)
    if r>.6:im=disc(np.clip(im,0,1.25),r)
    return im*SC[s]
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.72)/.28,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),4)*np.array([.13,.15,.26],np.float32)+cv2.GaussianBlur(hi,(0,0),15)*np.array([.10,.10,.12],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.5)
    g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.08;im=im+(1-g)**3*np.array([.014,.006,-.004],np.float32)+g**2*np.array([-.012,.0,.010],np.float32);im=im*VG      # cool shadows, warm lights
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.0145*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];im=picture(sc,fr);j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is not None:
        o=picture(CUT[j][0],fr);w=(fr-(a0-X)+.5)/(2*X) if j<i else 1-(fr-(b0-X)+.5)/(2*X);w=w*w*(3-2*w);im=im*w+o*(1-w)
    if fr>=FR-TAIL:w=(fr-(FR-TAIL)+1)/(TAIL+1);w=w*w*(3-2*w);im=im*(1-w)+picture('A',fr)*w      # back to the first picture
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;al=cv2.resize(cv2.GaussianBlur(cv2.resize(ov[...,3],(540,960),interpolation=cv2.INTER_AREA),(0,0),6),(W,H))[...,None];im=im*(1-.50*np.clip(al*1.25,0,1));im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,95])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
