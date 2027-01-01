"""Stills -> moving pictures: slow moves with depth, a folder that comes up by itself, a cold light over the tabs, the turning beam of the lamp, cold air over the ice, snow; the cut is a stack of manila folders flipped through from the bottom to the top.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,json,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=9;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, slide of the whole frame px, roll degrees, extra depth push, centre x, centre y (0..1)
CAM=dict(A=(1.03,1.10,14,-10,-10,.3,.03,.45,.58),P=(1.30,1.40,-14,8,12,-.3,.03,.43,.50),S=(1.42,1.34,20,-10,-24,.4,.03,.52,.74),B=(1.00,1.05,16,-6,-8,.2,.02,.50,.60),C=(1.10,1.02,-22,8,20,-.4,.02,.5,.56),D=(1.03,1.13,26,-10,-20,.4,.02,.45,.60),E=(1.03,1.11,24,-10,-18,.4,.02,.36,.60),T=(1.36,1.44,20,-8,-14,.3,.02,.97,.55),F=(1.12,1.03,-26,8,22,-.4,.02,.5,.48),G=(1.03,1.11,8,-4,-22,.4,.006,.52,.55),U=(1.31,1.41,-8,4,20,-.4,.006,.52,.56))
OFY=dict(B=-66,F=48);_a=CAM['A'];CAM['Y']=(1.15,_a[0],-_a[2],-_a[3],-_a[4],-_a[5],-_a[6],_a[7],_a[8])            # ends exactly where the film begins
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT];GLIDE={('A','P'),('E','T'),('G','U')};GX=9
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def load(s):
    if s not in _im:
        a=None
        for p in(S+'hi_'+s+'.png',S+s+'.png',HERE+f'/../frames/t/{s}.png'):
            if a is None and os.path.exists(p):a=cv2.imread(p,-1)
        d=next((cv2.imread(p,0) for p in(S+s+'_depth.png',HERE+f'/../frames/t/{s}_depth.png') if os.path.exists(p)),None)
        if a is None:a=np.full((H,W,3),90,np.uint8)
        if d is None:d=np.full((480,270),90,np.uint8)
        d=cv2.dilate(d,np.ones((7,7),np.uint8))
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        f=a.astype(np.float32)
        if a.shape[1]<W:f=np.clip(cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4),0,65535)
        f=np.clip(f+.32*(f-cv2.GaussianBlur(f,(0,0),1.0)),0,65535);_im[s]=(f.astype(np.uint16),cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),13).astype(np.float32)/255)
    return _im[s]
# ---------------- the old folder: its picture (taken when it is up) is moved down behind the front folders
def rise(s,fr):
    t=fr/30
    if s=='A':u=min(1,max(0,(t-.10)/1.15));return 1-(1-u)**3.2
    if s=='Y':u=min(1,max(0,(O.END-.10-t)/1.15));return u*u*(3-2*u)
    return 1.
_h={}
def hook(r):
    A,dA=load('A')
    if r>=.9999:return A,dA
    B,dB=load('O')
    if r<=.0001:return B,dB
    if not _h:
        hh,ww=A.shape[:2];_h['s']=ww/W;m=cv2.imread(S+'M.png',-1).astype(np.float32);m=cv2.resize(np.clip(m/np.percentile(m[...,2],99.5),0,1),(ww,hh),interpolation=cv2.INTER_LINEAR);_h['r'],_h['g']=np.clip(m[...,2],0,1),np.clip(m[...,1],0,1);p=json.load(open(S+'points_A.json'));_h['p']=np.array([[p[k][0]*ww,p[k][1]*hh] for k in('u1','u2','d1','d2')],np.float64);_h['far']=cv2.GaussianBlur(1-cv2.dilate(_h['r'],np.ones((25,25),np.uint8)),(0,0),9)[...,None];_h['A']=A.astype(np.float32);_h['B']=B.astype(np.float32)
    u1,u2,d1,d2=_h['p'];q1,q2=d1+(u1-d1)*r,d2+(u2-d2)*r;k=complex(*(q2-q1))/complex(*(u2-u1));M=np.float64([[k.real,-k.imag,0],[k.imag,k.real,0]]);M[:,2]=q1-M[:,:2]@u1
    hero=cv2.warpAffine(_h['A'],M,(A.shape[1],A.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);al=cv2.warpAffine(_h['r'],M,(A.shape[1],A.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*np.clip(1-_h['g'],0,1);al=(al*min(1,r/.05))[...,None];bg=_h['B']+(_h['A']-_h['B'])*(_h['far']*r)
    return np.clip(bg*(1-al)+hero*al,0,65535).astype(np.uint16),dB*(1-r)+dA*r
def still(s,fr):b=src(s);return hook(rise(s,fr)) if b=='A' else load(b)
def par(s,fr):
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=fr/(b+X) if i==0 else (fr-(a-X))/max(1,(FR-(a-X)) if i==len(CUT)-1 else (b+X)-(a-X));v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,fr):
    """zoom, depth push, parallax x and y, offset x and y, roll; screen = zoom * picture + offset"""
    def g(s):e=par(s,fr);z0,z1,sx,sy,sl,ro,dp,cx,cy=CAM[s];z=z0+(z1-z0)*e;return np.array([z,dp*(e-.5),sx*(e-.5),sy*(e-.5),sl*(e-.5)+cx*W*(1-z),cy*H*(1-z)+OFY.get(s,0),math.radians(ro*(e-.5)*2)])
    i=NAMES.index(s);q=g(s)
    for j,k in((i-1,i),(i,i+1)):                           # two views of the same picture: the camera glides from one to the other
        if 0<=j and k<len(CUT) and (NAMES[j],NAMES[k]) in GLIDE:
            p=(fr-(CUT[k][1]-GX))/(2*GX)
            if 0<=p<=1:p=p*p*p*(p*(6*p-15)+10);q=g(NAMES[j])*(1-p)+g(NAMES[k])*p
    return [float(v) for v in q]
def view(s,fr):a,d=still(s,fr);z,dp,sx,sy,ox,oy,r=geom(s,fr);zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-540;Y_=yy-960;mx=(540-ox)/z+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=(960-oy)/z+(-q*X_+c*Y_)/zz+sy*(d-.5)*2;k=a.shape[1]/W;return cv2.remap(a,mx*k+(k-1)/2,my*k+(k-1)/2,cv2.INTER_CUBIC if k*z>.95 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def near(s,fr,w=270,h=480):
    """how near things are, as the camera sees them in this frame (small picture)"""
    d=load(src(s))[1];z,dp,sx,sy,ox,oy,r=geom(s,fr);y,x=np.mgrid[0:h,0:w].astype(np.float32);return cv2.remap(d,(x+.5)*(W/w)/z-ox/z,(y+.5)*(H/h)/z-oy/z,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def track(s,fr,x,y):
    d=load(src(s))[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,ox,oy,r=geom(s,fr);zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-(540-ox)/z)*zz;Y_=(y*H-sy*(d-.5)*2-(960-oy)/z)*zz;c,q=math.cos(r),math.sin(r);return 540+c*X_-q*Y_,960+q*X_+c*Y_
VG=(1-.26*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.40,0,1)**1.4)[...,None]
LOW=(1-.18*np.clip((yy-1200)/320,0,1)**1.3)[...,None]
rg=np.random.default_rng(202);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(6)]
FL=[(rg.uniform(0,W),rg.uniform(0,H),k,rg.uniform(.8,1.25),rg.uniform(0,6.3)) for k,n in((0,80),(1,30),(2,7)) for _ in range(n)]
def snow(im,t):
    for k,(r,v,dr,bl,op) in enumerate(((2.6,110,-16,1.4,.70),(4.6,190,-30,2.4,.50),(12,330,-50,7,.22))):
        m=np.zeros((H//2,W//2),np.float32)
        for x0,y0,q,s,p in FL:
            if q!=k:continue
            x=(x0+dr*t+22*math.sin(t*.9+p))%(W+60)-30;y=(y0+v*s*t)%(H+80)-40;cv2.ellipse(m,(int(x*8),int(y*8)),(int(r*s*8),int(r*s*(1.10+v/900)*8)),0,0,360,1.,-1,cv2.LINE_AA,4)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),bl),(W,H))[...,None]*op;im=im*(1-m)+m*np.array([.94,.90,.86],np.float32)
    return im
def fbm(w,h,seed,cells):
    q=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1.
    for k in range(4):
        n=cells*2**k;t=q.standard_normal((n*h//w+1,n)).astype(np.float32);t=np.vstack([t,t[:2]]);o+=a*cv2.resize(np.hstack([t,t[:,:1]]),(w,h),interpolation=cv2.INTER_CUBIC);a*=.5
    return (o-o.min())/(o.max()-o.min())
sy_,sx_=(np.mgrid[0:240,0:135].astype(np.float32)*8+4);N2=fbm(540,960,4,7);TXP=fbm(135,960,9,10)
MOT=[(rg.uniform(0,W),rg.uniform(500,1500),rg.uniform(1.3,2.8),rg.uniform(0,6.3),rg.uniform(.5,1.2)) for _ in range(22)]
def motes(im,t):
    m=np.zeros((H//2,W//2),np.float32)
    for x,y,r,p,v in MOT:cv2.circle(m,(int(((x+12*v*t+18*math.sin(t*.5+p))%W)*8),int(((y-9*v*t+14*math.sin(t*.4+p*2))%H)*8)),int(r*8),(.35+.65*math.sin(t*1.3*v+p)**2),-1,cv2.LINE_AA,4)
    m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.3),(W,H))[...,None]*.13;return im+m*np.array([.90,.95,1.],np.float32)*(.25+im.max(2)[...,None])
up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
def picture(s,fr):
    T=fr/30-(O.END if s=='Y' else 0);b=src(s);im=view(s,fr).astype(np.float32)/65535;im*=up(1+.030*np.sin(sx_*.0021+sy_*.0011-T*.8))
    if b in 'AO':                                          # somebody goes along the tabs with a cold light
        u=((T-.15)*.42)%1.9-.25 if s in 'AP' else (fr/30-(O.cY if s=='Y' else O.cS))*.44-.22;c=np.exp(-((sx_-u*W+(sy_-1000)*.28)/150)**2)*np.exp(-((sy_-980)/620)**2);im=im*(1+up(c)*np.array([.62,.40,.20],np.float32))
    if b=='C':                                             # the beam turns: over the wall, then past the lens
        an=2*math.pi*(.52*(T-O.cC)+.10);lx,ly=track(s,fr,*O.P_('C','lamp',(.5,.55)));im=im*(.80+.14*math.cos(an)**2);co,si=math.cos(an),math.sin(an);far=1-.85*np.clip(near(s,fr,135,240)*1.6-.35,0,1)
        for sg in(1,-1):
            ca,sa=co*sg,si*sg
            if ca>.10:x=lx+sa/ca*300;w=90/ca+60;g=np.exp(-((sx_-x)/w)**2)*np.exp(-((sy_-(ly-150))/(210+70/ca))**2)*min(1,(ca-.10)*3)*(.50/(1+.25*abs(sa/ca)));im=im+up(g*far)*np.array([.045,.075,.72],np.float32)
        im=im+up(np.exp(-((sx_-lx)**2+(sy_-ly)**2)/(2*150**2))*max(0,co)**18*.34)*np.array([.16,.30,1.],np.float32)
    if b=='F':                                             # cold air sinks over the ice
        ix,iy=track(s,fr,*O.P_('F','ice',(.3,.36)));n=cv2.warpAffine(N2,np.float32([[.62,0,-40-T*9],[0,.62,-60+T*17]]),(135,240),borderMode=cv2.BORDER_REFLECT);m=np.clip((n-.42)*2.4,0,1)*np.exp(-((sy_-(iy+250))/270)**2)*np.exp(-((sx_-560)/470)**2);im=im*(1-.34*up(m))+.34*up(m)*np.array([.90,.84,.78],np.float32)
    if b=='G':far=np.clip((.36-cv2.resize(near(s,fr),(W,H)))/.12,0,1)[...,None];sn=snow(im,T);im=im*(1-far)+sn*far
    im=im*LOW
    if b in 'ABDEO':im=motes(im,T)
    return im
# ---------------- the cut: manila folders are flipped through, big and out of focus, blurred by their own speed
CO=[((.44,.68,.84),.30),((.34,.57,.74),.70),((.50,.74,.88),.44),((.39,.63,.79),.62)]
def flip(i,j,fr,p,n):
    o=picture(i,fr);q=picture(j,fr);N=4;FH=900;gap=230;y0=H+150-p*(H+FH+gap*(N-1)+380);last=y0+gap*(N-1)+FH;a=np.clip((yy-last+190)/90+.5,0,1)[...,None];im=(o*(1-a)+q*a)*(1-.45*np.exp(-np.clip(yy-last,0,None)/150)[...,None]*a)
    for k in range(N):                                     # the first one is the farthest away from us
        col,tx=CO[(k+n)%4];tx=(tx+.17*n)%.7+.15;v=np.clip((np.abs(xx-tx*W)-170)/60,0,1);top=y0+gap*k-78*(1-v*v*(3-2*v))+.03*(xx-540)*(1 if (k+n)%2 else -1);u=yy-top
        if top.min()>H+90 or top.max()+FH<-90:continue
        m=(np.clip(u/70+.5,0,1)*np.clip((top+FH-yy)/90+.5,0,1))[...,None];im=im*(1-.40*(np.exp(-np.clip(-u,0,None)/60)*(u<35))[...,None]);t=.86+.28*up(TXP[(k*60+n*37)%600:][:240]);g=(.92+.34*np.exp(-np.clip(u,0,None)/110)-.26*np.clip(u/FH,0,1))[...,None]*t*(1-.20*np.abs(xx/W-.42))[...,None];im=im*(1-m)+m*g*np.array(col,np.float32)
    return im
GR_=np.array([[.114,.587,.299]],np.float32)
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.76)/.24,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),5)*np.array([.09,.10,.12],np.float32)+cv2.GaussianBlur(hi,(0,0),22)*np.array([.06,.07,.09],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.40)
    im=np.clip(im,0,1);im=im**1.04;im=im+.44*(im*im*(3-2*im)-im);g=cv2.transform(im,GR_)[...,None];im=(g+(im-g)*1.14)*VG;q4=(1-g)*VG;q4=q4*q4;q4=q4*q4;mg=4*g*(1-g)*VG;im+=cv2.merge([q4[...,0]*.022-mg[...,0]*.010,q4[...,0]*.010+mg[...,0]*.002,-q4[...,0]*.004+mg[...,0]*.010])      # blue steel in the shadows, buff in the middle
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.009*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X and (CUT[i-1][0],sc) not in GLIDE:j=i-1
    if i+1<len(CUT) and fr>=b0-X and (sc,CUT[i+1][0]) not in GLIDE:j=i+1
    if j is None:im=picture(sc,fr)
    else:o,n=(j,i) if j<i else (i,j);im=flip(CUT[o][0],CUT[n][0],fr,(fr-(CUT[n][1]-X)+.5)/(2*X),n)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.png',frame(int(x)))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
