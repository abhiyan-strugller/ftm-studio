"""Stills -> moving pictures: slow moves with depth, a puff from the inhaler, orange light that wanders, dust, snow behind the window; a cut looks through an amber pill bottle that rolls across the picture.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=8;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, slide of the whole frame px, roll degrees, brightness, extra depth push, centre x, centre y (0..1)
CAM=dict(A=(1.04,1.12,24,-8,-16,.4,1.,.02,.42,.62),Z=(1.12,1.04,-26,8,24,-.4,1.,.02,.5,.55),B=(1.03,1.10,18,-6,-20,.3,1.,.02,.5,.52),C=(1.12,1.04,-30,8,26,-.5,1.,.02,.45,.62),D=(1.04,1.13,30,-10,18,.5,1.,.02,.42,.68),E=(1.05,1.13,30,-10,-24,.4,1.,.02,.45,.60),K=(1.13,1.05,-28,8,-24,-.5,1.,.02,.5,.62),F=(1.04,1.13,32,-12,-20,.4,1.,.02,.42,.66),L=(1.13,1.05,-28,8,22,-.4,1.,.02,.5,.60),G=(1.05,1.16,30,-10,18,.6,1.,.02,.48,.62),H=(1.11,1.04,-28,10,-22,-.4,1.,.02,.5,.60),I=(1.04,1.12,24,-6,20,.4,1.,.02,.45,.58))
for k,q in(('Z',(1.34,1.26,-22,8,20,-.4,1.,.02,.34,.70)),('K',(1.30,1.40,-24,8,-20,-.4,1.,.02,.30,.60)),('L',(1.32,1.42,-24,8,20,-.4,1.,.02,.34,.74))):
    if k in O.BASE:CAM[k]=q
_a=CAM['A'];CAM['Y']=(1.17,_a[0],-_a[2],-_a[3],-_a[4],-_a[5],1.,-_a[7],_a[8],_a[9])            # ends exactly where the film begins
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def still(s):
    s=src(s)
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1);d=cv2.imread(S+s+'_depth.png',0)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1)
        if a is None:a=(still('A')[0] if s!='A' else np.full((H,W,3),90,np.uint8))
        if d is None:d=cv2.imread(HERE+f'/../frames/t/{s}_depth.png',0)
        if d is None:d=np.full((480,270),90,np.uint8)
        d=cv2.dilate(d,np.ones((9,9),np.uint8))
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        if a.shape[1]!=W:
            f=np.clip(cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LANCZOS4),0,65535);f=np.clip(f+.45*(f-cv2.GaussianBlur(f,(0,0),1.1)),0,65535);a=f.astype(np.uint16)
        _im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),13).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=fr/(b+X) if i==0 else (fr-(a-X))/max(1,(FR-(a-X)) if i==len(CUT)-1 else (b+X)-(a-X));v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,e):z0,z1,sx,sy,sl,ro,br,dp,cx,cy=CAM[s];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),sl*(e-.5),math.radians(ro*(e-.5)*2),cx*W,cy*H
def view(s,fr,push=0.):
    a,d=still(s);z,dp,sx,sy,sl,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-cx-sl-push;Y_=yy-cy;mx=cx+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=cy+(-q*X_+c*Y_)/zz+sy*(d-.5)*2;return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def track(s,fr,x,y):
    d=still(s)[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,sl,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-cx)*zz;Y_=(y*H-sy*(d-.5)*2-cy)*zz;c,q=math.cos(r),math.sin(r);return cx+sl+c*X_-q*Y_,cy+q*X_+c*Y_
VG=(1-.24*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.40,0,1)**1.4)[...,None]
LOW=(1-.20*np.clip((yy-1200)/320,0,1)**1.3)[...,None]
rg=np.random.default_rng(101);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(6)]
FL=[(rg.uniform(0,W),rg.uniform(0,H),k,rg.uniform(.8,1.25),rg.uniform(0,6.3)) for k,n in((0,70),(1,26),(2,6)) for _ in range(n)]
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
sy_,sx_=(np.mgrid[0:240,0:135].astype(np.float32)*8+4);N2=fbm(270,960,4,9);N3=fbm(270,960,8,5)
MOT=[(rg.uniform(0,W),rg.uniform(380,1500),rg.uniform(1.4,3.2),rg.uniform(0,6.3),rg.uniform(.5,1.2)) for _ in range(26)]
def motes(im,t):
    m=np.zeros((H//2,W//2),np.float32)
    for x,y,r,p,v in MOT:cv2.circle(m,(int(((x+14*v*t+20*math.sin(t*.5+p))%W)*8),int(((y-10*v*t+14*math.sin(t*.4+p*2))%H)*8)),int(r*8),(.35+.65*math.sin(t*1.3*v+p)**2),-1,cv2.LINE_AA,4)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.3),(W,H))[...,None]*.15;return im+m*np.array([.72,.88,1.],np.float32)*(.25+im.max(2,keepdims=True))
# ---------------- the puff: many soft blobs that leave the mouthpiece, slow down, grow and thin out
PF=[(rg.uniform(.14,.62),rg.normal(0,.20),rg.uniform(.45,1.25),rg.uniform(.6,1.5),rg.uniform(0,6.3)) for _ in range(260)]
def puff(im,t,mx,my):
    if not .10<t<3.0:return im
    q=np.zeros((480,270),np.float32)
    for t0,da,v,g,p in PF:
        a=t-t0
        if a<=0:continue
        an=math.radians(158)+da*1.15;dist=(1-math.exp(-a*3.0))*470*v;x=mx+math.cos(an)*dist+34*math.sin(a*1.6+p)*a;y=my+math.sin(an)*dist-60*a*a-60*a+30*math.cos(a*1.3+p)*a;r=14+230*g*(1-math.exp(-a*1.3));op=min(1,a/.05)*math.exp(-a*1.05)*min(1,(54/r)**1.0)*.60
        if op>.004:k=max(1,int(r/4*16*.8));cv2.circle(q,(int(x/4*16),int(y/4*16)),k,0,-1,cv2.LINE_AA,4) if 0 else _add(q,x/4,y/4,r/4,op)
    n=cv2.warpAffine(N2[:480],np.float32([[1,0,t*16],[0,1,-t*22]]),(270,480),borderMode=cv2.BORDER_REFLECT);q=q*(.45+1.1*n);d=1-np.exp(-1.5*q);d=cv2.resize(cv2.GaussianBlur(d,(0,0),1.6),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*min(1,(3.0-t)/.8);lt=.80+.20*cv2.resize(n,(W,H))[...,None];return im*(1-.90*d)+.90*d*lt*np.array([.97,.965,.95],np.float32)
_G=np.exp(-np.linspace(-2.4,2.4,65)**2);_G=np.outer(_G,_G).astype(np.float32)
def _add(q,x,y,r,op):
    n=max(3,int(r*2.6));x0,y0=int(x-n/2),int(y-n/2);a,b=max(0,x0),max(0,y0);c,d=min(270,x0+n),min(480,y0+n)
    if a<c and b<d:q[b:d,a:c]+=cv2.resize(_G,(n,n),interpolation=cv2.INTER_LINEAR)[b-y0:d-y0,a-x0:c-x0]*op
def picture(s,fr,push=0.):
    T=fr/30;b=src(s);im=view(s,fr,push).astype(np.float32)/65535
    k=1+.045*np.sin(sx_*.0021+sy_*.0011-T*.8);im*=cv2.resize(k,(W,H))[...,None]
    if b!='I':                                          # light that fell through a pill bottle wanders over the table
        u=540+430*math.sin(T*.33+len(CUT)*.1+ord(s));v=1060+120*math.cos(T*.41+ord(s));c=np.exp(-(((sx_-u+(sy_-v)*.5)/170)**2+((sy_-v)/330)**2))*(.55+.9*cv2.resize(N3[int(T*5)%400:int(T*5)%400+480],(135,240)));c=cv2.resize(c,(W,H))[...,None];im=im*(1+c*np.array([-.16,.03,.20],np.float32))
    if b=='I':far=np.clip((.34-still(s)[1])/.10,0,1)[...,None];sn=snow(im,T);im=im*(1-far)+sn*far
    im=im*LOW
    if s=='A' and T<3.0:mx,my=track('A',fr,*O.P_('A','mouth',(.25,.74)));im=puff(im,T,mx,my)
    if b in 'AZDEKGH':im=motes(im,T)
    return im
# ---------------- the cut: through an amber pill bottle
def amber(i,j,fr,p,n):
    d=1 if n%2 else -1;hw=340;cx=540-d*(540+hw+60)*(1-2*p)*1.0;o=picture(i,fr);q=picture(j,fr);u=(xx-cx)/hw*d;ins=np.abs(u)<1;a=np.clip(-u*hw/46+.5,0,1)[...,None]           # u<0: already the new picture
    th=np.clip(u,-1,1);mx=np.clip(cx+d*hw*(th*.52-.34*th**5)+0*xx,0,W-1).astype(np.float32);my=(yy-960)*(1-.05*(1-th*th)).astype(np.float32)+960;k=np.clip(.5-u*1.5,0,1)[...,None]
    z=cv2.GaussianBlur(cv2.remap(o,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),(0,0),5)*(1-k)+cv2.GaussianBlur(cv2.remap(q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),(0,0),5)*k
    w=np.sqrt(np.clip(1-th*th,0,1));dens=(1/np.maximum(w,.30))[...,None];tint=np.power(np.array([.16,.56,1.0],np.float32),.62*dens);z=z*tint*(.62+.52*w[...,None]);e=lambda c,s:np.exp(-((th-c)/s)**2)[...,None]
    z=z+(.55*e(-.66,.045)+.16*e(-.50,.10)+.30*e(.74,.030)+.10*e(.15,.30))*np.array([.62,.84,1.],np.float32)*(.85+.15*np.sin(yy*.011+cx*.01))[...,None];z=z*(1-.55*np.exp(-((1-np.abs(th))/.05)**2))[...,None]
    sh=np.exp(-np.clip((np.abs(u)-1)*hw,0,None)/70)[...,None];im=(o*(1-a)+q*a)*(1-.45*sh);im=im+np.exp(-((np.abs(u)-1.22)/.16)**2)[...,None]*np.array([.0,.045,.13],np.float32);m=np.clip((1-np.abs(u))*hw/9,0,1)[...,None];return im*(1-m)+np.clip(z,0,1.1)*m
GR_=np.array([[.114,.587,.299]],np.float32)
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.76)/.24,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),5)*np.array([.09,.11,.13],np.float32)+cv2.GaussianBlur(hi,(0,0),22)*np.array([.06,.08,.10],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.40)
    im=np.clip(im,0,1);im=im**1.10;im=im+.46*(im*im*(3-2*im)-im);g=cv2.transform(im,GR_)[...,None];im=(g+(im-g)*1.16)*VG;q4=1-g;q4=q4*q4*VG;q4=q4*q4;mg=4*g*(1-g)*VG;im+=cv2.merge([q4[...,0]*.006-mg[...,0]*.020,q4[...,0]*.012+mg[...,0]*.002,q4[...,0]*.002+mg[...,0]*.014])      # sage in the shadows, honey in the middle
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.009*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is None:im=picture(sc,fr)
    else:
        o,n=(j,i) if j<i else (i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=amber(CUT[o][0],CUT[n][0],fr,p,n)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.png',frame(int(x)))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
