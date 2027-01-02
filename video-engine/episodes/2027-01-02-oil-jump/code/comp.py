"""Stills -> moving pictures: a drum that jumps and sinks back like a feather, its shadow and mirror image, rings in the puddle, a drifting feather, oil rising in 42 jugs, falling coins, number tiles that drop in, snow; the cut is black oil running down the picture.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,json,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=9;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, slide of the whole frame px, roll degrees, extra depth push, centre x, centre y (0..1)
CAM=dict(A=(1.02,1.08,16,-8,-8,.3,.03,.50,.52),B=(1.01,1.09,18,-8,-10,.3,.03,.50,.50),U=(1.62,1.78,-16,6,14,-.3,.03,.47,.60),C=(1.03,1.13,18,-8,-14,.4,.02,.42,.52),D=(1.02,1.10,-16,6,12,-.3,.02,.48,.42),E=(1.40,1.48,18,-8,-20,.4,.03,.47,.50),W=(1.50,1.42,-18,6,14,-.3,.03,.54,.60),R=(1.10,1.03,-16,8,10,-.3,.03,.50,.50),V=(1.50,1.40,20,-8,-22,.3,.03,.80,.46),X=(1.34,1.44,-16,6,16,-.3,.02,.56,.36))
OFY=dict(E=-40,W=-300,U=-40,X=130,C=-20,D=60,R=45);_a=CAM['A'];CAM['Y']=(1.12,_a[0],-_a[2],-_a[3],-_a[4],-_a[5],-_a[6],_a[7],_a[8])            # ends exactly where the film begins
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT];GLIDE={('B','U'),('E','W')};GX=11
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def load(s):
    if s not in _im:
        a=None
        for p in(S+s+'.png',HERE+f'/../frames/t/{s}.png'):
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
# ---------------- pictures with moving parts, put together at the size of the still
PTS=O.PT
def raw(n):
    for p in(S+n+'.png',HERE+f'/../frames/t/{n}.png'):
        if os.path.exists(p):a=cv2.imread(p,-1);return a.astype(np.float32)/(65535 if a.dtype==np.uint16 else 255)
    raise SystemExit('no picture '+n)
def size(b):a=load(b)[0];return a.shape[1],a.shape[0]
def cutout(n,w=None,h=None):
    """colour and cover of a cut-out; the colour runs on over the edge, so no light line shows"""
    k=('cut',n)
    if k not in _im:
        a=raw(n)
        if w and a.shape[1]!=w:a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
        if n=='F':                                         # the downy end: soft and wispy, no single threads
            y=np.linspace(0,1,a.shape[0],dtype=np.float32)[:,None];q=np.clip((y-.56)/.14,0,1);x=np.abs(np.arange(a.shape[1],dtype=np.float32)[None]-a.shape[1]/2);A=a[...,3];qu=cv2.GaussianBlur(cv2.erode(cv2.morphologyEx(A,cv2.MORPH_OPEN,np.ones((1,9),np.uint8)),np.ones((1,3),np.uint8)),(0,0),1);so=cv2.GaussianBlur(A,(0,0),9)*.72+cv2.GaussianBlur(A,(0,0),3.5)*.18;a=a.copy();a[...,3]=A*(1-q)+np.maximum(so,np.where(y>.80,A,0))*q
        al=np.clip(a[...,3],0,1);m=(al>(.97 if n!='F' else .6)).astype(np.float32);num=cv2.GaussianBlur(a[...,:3]*m[...,None],(0,0),3);den=cv2.GaussianBlur(m,(0,0),3)[...,None];c=np.where(m[...,None]>0,a[...,:3],np.where(den>.004,num/np.maximum(den,.004),a[...,:3]))
        c=np.clip(c+.32*(c-cv2.GaussianBlur(c,(0,0),1.0)),0,1);ys,xs=np.where(al>.004);b=(max(0,xs.min()-4),max(0,ys.min()-4),min(a.shape[1],xs.max()+5),min(a.shape[0],ys.max()+5));_im[k]=(np.dstack([c,al])[b[1]:b[3],b[0]:b[2]],b)
    return _im[k]
def paste(im,q,b,M,blur=0,light=1.,al=1.):
    """lay cut-out q (with its corner at b) on im after the 2x3 move M, in the pixels of im"""
    h,w=q.shape[:2];T=M.copy();T[:,2]=M[:,:2]@np.array([b[0],b[1]],float)+M[:,2];P=(T[:,:2]@np.array([[0,w,0,w],[0,0,h,h]],float))+T[:,2:];pad=3+int(3*blur);x0,y0=np.floor(P.min(1)).astype(int)-pad;x1,y1=np.ceil(P.max(1)).astype(int)+pad;x0,y0,x1,y1=max(0,x0),max(0,y0),min(im.shape[1],x1),min(im.shape[0],y1)
    if x1<=x0 or y1<=y0:return None
    T[:,2]-=(x0,y0);pm=q.copy();pm[...,:3]*=pm[...,3:];s_=abs(np.linalg.det(T[:,:2]))**.5;r=cv2.warpAffine(pm,T,(x1-x0,y1-y0),flags=cv2.INTER_CUBIC if s_>.9 else cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    if blur:r=cv2.GaussianBlur(r,(0,0),blur)
    r=np.clip(r,0,1);im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-r[...,3:]*al)+r[...,:3]*light*al;return x0,y0,x1,y1,r[...,3]
HS=[0,.05,.12,.20,.29,.38]
def spot(k,h,w,hh):
    """where a point of the drum axis is in the picture when the drum is h metres up (k = b bottom, t top)"""
    p=PTS['A'];K=sorted((float(q[1:]),q) for q in p if q[0]==k and q[1:2].isdigit());hs=[a for a,_ in K];return np.array([np.interp(h,hs,[p[q][0] for _,q in K])*w,np.interp(h,hs,[p[q][1] for _,q in K])*hh])
def hop(t,t0,H_,up_,dn):
    u=t-t0
    if u<=0 or u>=up_+dn:return 0.
    return H_*(1-(1-u/up_)**2) if u<up_ else H_*(1-((u-up_)/dn)**2)
HIT=[.86,1.10,2.42]                                        # the drum comes down
def motion(s,t):
    """height in metres, sideways px, extra roll in degrees, tremble 0..1"""
    if s=='A':
        h=hop(t,.20,.38,.34,.32)+hop(t,.87,.045,.11,.12)+hop(t,1.98,.13,.22,.22);return h,(2.5*math.sin(t*95) if .04<t<.20 else 0),0.,0.
    if s in 'EW':q=.55+.45*math.sin(t*2.1);return .0035*abs(math.sin(t*41))*q,2.0*math.sin(t*67)*q,.22*math.sin(t*53)*q,q
    if s=='R':
        a,b,c=O.rU,O.rD,O.rE
        if t<a:q=max(0,(t-a+.55)/.55);return .003*abs(math.sin(t*41))*q,2.2*math.sin(t*80)*q,0,q
        if t<b:u=min(1,(t-a)/.30);return .38*(1-(1-u)**3),0,0,0
        if t<c:u=(t-b)/(c-b);v=min(1,u*6)*min(1,(1-u)*5);return .38*(1-u)**1.15+.012*math.sin((t-b)*4.2)*v,64*math.sin((t-b)*2.1)*v,-5.5*math.sin((t-b)*2.1+.5)*v,0
    return 0.,0.,0.,0.
def rings(s,t):
    if s=='A':return [(t-a,g) for a,g in((.86,1.),(1.10,.35),(2.42,.6)) if 0<t-a<2.6]
    if s in 'EW':p=.62;k=int(t/p);return [(t-(k-i)*p,.34) for i in range(4)]
    if s=='R':return [(t-a,g) for a,g in((O.rE,.35),) if 0<t-a<2.6]
    return []
_g={}
def ground(s,t,h):
    """the empty yard with the drum's shadow and mirror image for this height, and rings running through the puddle"""
    if not _g:
        A=load('A')[0].astype(np.float32)/65535;_g['A']=A;hh,ww=A.shape[:2];g={k:cv2.GaussianBlur(raw('g%d'%k)[...,:3],(0,0),.7)+.004 for k in(0,1,2,3,5,6)}
        for k in(0,1,2,3,5):
            r=np.clip(g[k]/g[6],0,3);r=cv2.resize(r,(ww,hh),interpolation=cv2.INTER_CUBIC);w=np.clip((cv2.GaussianBlur(np.abs(r-1).max(2),(0,0),5)-.02)/.05,0,1)[...,None];_g[k]=1+(r-1)*w
        m=raw('w');m=m if m.ndim==2 else m[...,:3].max(2);_g['w']=cv2.GaussianBlur(cv2.resize(m,(ww,hh),interpolation=cv2.INTER_LINEAR),(0,0),2);_g['y'],_g['x']=np.mgrid[0:hh,0:ww].astype(np.float32)
    hs=[0,.05,.12,.20,.38];K=[0,1,2,3,5];j=min(3,max(0,int(np.searchsorted(hs,h,'right'))-1));u=min(1,max(0,(h-hs[j])/(hs[j+1]-hs[j])));im=_g['A']*(_g[K[j]]*(1-u)+_g[K[j+1]]*u);R=rings(s,t)
    if R:
        hh,ww=im.shape[:2];c=spot('b',0,ww,hh).astype(np.float32);y0=int(.43*hh);X=(_g['x'][y0:]-c[0])/ww;Y=(_g['y'][y0:]-c[1])/ww/.31;q=np.sqrt(X*X+Y*Y)+1e-4;d=np.zeros_like(q)
        for a,g_ in R:f=.13+.36*a;d+=(np.sin((q-f)*150)*np.exp(-((q-f)/.045)**2)*float(g_*math.exp(-1.3*a)*min(1,a*12))).astype(np.float32)
        w=_g['w'][y0:];d=d*(.40+.60*w);sub=cv2.remap(im,(_g['x'][y0:]+X/q*d*5*ww/1080).astype(np.float32),(_g['y'][y0:]+np.sign(Y)*d*9*ww/1080).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);im=im.copy();im[y0:]=sub*(1+.62*d)[...,None]
    return im
def drum(im,h,dx,ro,t):
    hh,ww=im.shape[:2];k=int(np.argmin([abs(h-x) for x in HS]));q,b=cutout('d%d'%k,ww,hh);f=lambda p:complex(*p);p0,p1=f(spot('b',HS[k],ww,hh)),f(spot('t',HS[k],ww,hh));q0,q1=f(spot('b',h,ww,hh)),f(spot('t',h,ww,hh));z=(q1-q0)/(p1-p0)*complex(math.cos(math.radians(ro)),math.sin(math.radians(ro)));mid=(p0+p1)/2;tar=(q0+q1)/2+dx*ww/1080;tr=tar-z*mid;return paste(im,q,b,np.array([[z.real,-z.imag,tr.real],[z.imag,z.real,tr.imag]]))
def feather(im,cx,cy,L,ph,w=.30,blur=0,light=1.18,shadow=None):
    """L = length in px, ph = angle of the quill, w = how much of the flat side we see"""
    q,b=cutout('F');h_,w_=q.shape[:2];k=L/h_;a=np.array([math.cos(ph),math.sin(ph)]);n=np.array([-a[1],a[0]])*w;M=np.zeros((2,3));M[:,1]=-a*k;M[:,0]=n*k;M[:,2]=np.array([cx,cy])-M[:,:2]@np.array([b[0]+w_/2,b[1]+h_/2])
    if shadow:N=M.copy();N[:,2]+=shadow;z=q.copy();z[...,:3]=.02;paste(im,z,b,N,2.5,1.,.5)
    paste(im,q,b,M,blur,light)
REST=(-.30,.66)                                            # angle and openness of the feather when it lies on the lid
def lid(h,dx,w,hh):b,t=spot('b',h,w,hh),spot('t',h,w,hh);return t+(.030*w+dx*w/1080,-.014*hh)
def sway(t,p=0.):return -.35+.62*math.sin(2.3*t+p),.62+.34*math.sin(2.3*t+p+1.2)
def yard(s,t):
    h,dx,ro,tr=motion(s,t if s!='Y' else 0.);im=ground(s,t,h);im=im.copy() if im is _g['A'] else im;box=drum(im,h,dx,ro,t);hh,ww=im.shape[:2];k=ww/1080;FL_=235*k;d=load('A')[1].copy()
    if box:
        x0,y0,x1,y1,al=box;q=cv2.resize(al,(max(1,int((x1-x0)/k)),max(1,int((y1-y0)/k))),interpolation=cv2.INTER_AREA);X0,Y0=int(x0/k),int(y0/k);e=d[Y0:Y0+q.shape[0],X0:X0+q.shape[1]];q=q[:e.shape[0],:e.shape[1]];e[:]=e*(1-q)+np.maximum(e,DD())*q
    if s=='A':
        T0=.34                                             # the feather leaves the lid when the drum is at its fastest
        if t<T0:x,y=lid(h,dx,ww,hh);feather(im,x,y,FL_,REST[0],REST[1],shadow=(3*k,6*k))
        else:
            a=t-T0;x,y=lid(motion('A',T0)[0],0,ww,hh);g=min(1,a/5.2);e=1-math.exp(-a*2.6);ph,w=sway(a);f=min(1,a/.6);x+=k*(265*e+62*math.sin(1.9*a)*f);y+=k*(-95*e+118*max(0,a-.55));feather(im,x,y,FL_*(1+.75*g),REST[0]*(1-f)+ph*f,REST[1]*(1-f)+w*f,1.1+1.2*g if a>.3 else 1.1)
    if s=='R' and O.rD-.1<t:
        a=t-O.rD+.1;ph,w=sway(a,.6);feather(im,k*(872+62*math.sin(1.9*a)),k*(560+108*a),FL_*1.25,ph,w,.8)
    if s=='W':a=t-O.cW;ph,w=sway(a,2.);feather(im,k*(800-25*a+60*math.sin(1.7*a)),k*(700+95*a),FL_*1.1,ph,w,.8)
    if s=='Y':
        t1=O.END-.30;a=max(0,t1-t);x,y=lid(0,0,ww,hh);ph,w=sway(a,0.);f=min(1,a/.9);f=f*f*(3-2*f);feather(im,x+k*(170*math.sin(1.7*a)*f),y-k*(190*a*min(1,a/.35+.15)),FL_*(1+.18*min(1,a/2)),REST[0]*(1-f)+ph*f,REST[1]*(1-f)+w*f,0,shadow=(3*k,6*k+14*a*k) if a<.25 else None)
    return im,d
_dd={}
def DD():
    if not _dd:x,y=spot('b',0,W,H);_dd['v']=float(load('A')[1][min(H-1,int(y)),int(x)])
    return _dd['v']
_b={}
def jugs(s,t):
    """black oil rises in one jug after the other"""
    F,d=load('Bf')
    if s!='B' or t>O.jE+.6:return F.astype(np.float32)/65535,d
    if not _b:
        _b['F']=F.astype(np.float32)/65535;_b['E']=load('Be')[0].astype(np.float32)/65535;m=raw('Bm')[...,:3];hh,ww=F.shape[:2];m=cv2.resize(m,(ww,hh),interpolation=cv2.INTER_NEAREST);i=np.round(m[...,2]*43)*(m[...,0]>.5);z=m[...,1]*(i>0);e=i.copy()
        for _ in range(5):n=cv2.dilate(e,np.ones((15,15),np.uint8));e=np.where(e>0,e,n)
        _b['i']=e;_b['z']=np.where(i>0,z,.45);_b['in']=i>0
    p=np.array([0.]+[(t-O.jt(k))/.42 for k in range(42)],np.float32);lev=p[_b['i'].astype(int)];lev=np.where(_b['i']>0,lev,(t-O.jS)/(O.jE-O.jS));m=np.where(_b['in'],np.clip((lev*.98-_b['z'])/.022+.5,0,1),np.clip(lev,0,1));m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)[...,None];return _b['E']*(1-m)+_b['F']*m,d
def coins(s,t):
    F,d=load('Cf');a,b=O.k0,O.k1
    w=min(1.,max(0.,(t-b-.02)/.22));w=w*w*(3-2*w)
    if w>=1:return F.astype(np.float32)/65535,d
    im=load('C')[0].astype(np.float32)/65535;hh,ww=im.shape[:2]
    for n,t0 in(('c0',a),('c1',b)):
        u=t-t0
        if u<-.20:continue
        q,bb=cutout(n,ww,hh);y=-1500*((-u)/.20)**1.0*(1+u) if u<0 else -26*abs(math.sin(u*math.pi/.12))*math.exp(-u*16);ro=9*math.sin(u*60)*math.exp(-u*18) if u>0 else 30*u/.2;c=np.array([bb[0]+q.shape[1]/2,bb[1]+q.shape[0]/2]);r=cv2.getRotationMatrix2D((float(c[0]),float(c[1])),ro,1.);r[1,2]+=y*ww/1080
        if u<-.02:
            z=cv2.copyMakeBorder(q,120,120,0,0,cv2.BORDER_CONSTANT);z[...,:3]=np.maximum(z[...,:3],0);pm=z.copy();pm[...,:3]*=pm[...,3:];pm=cv2.blur(pm,(1,121));z=np.dstack([pm[...,:3]/np.maximum(pm[...,3:],1e-3),pm[...,3]]);paste(im,z,(bb[0],bb[1]-120),r)
        else:paste(im,q,bb,r)
    return (im*(1-w)+F.astype(np.float32)/65535*w if w>0 else im),d
def tiles(s,t):
    F,d=load('Df')
    if s!='D' or t>O.tt(3)+.45:return F.astype(np.float32)/65535,d
    im=load('D')[0].astype(np.float32)/65535;F=F.astype(np.float32)/65535;hh,ww=im.shape[:2];P=PTS['D']
    for i in range(4):
        u=t-O.tt(i)
        if u<-.26:continue
        Q=np.array([[P[n+str(i)][0]*ww,P[n+str(i)][1]*hh] for n in('tl','tr','br','bl')]);upv=((Q[0]-Q[3])+(Q[1]-Q[2]))/2;k=2.0*(-u/.26)**1.3 if u<0 else .035*abs(math.sin(u*math.pi/.10))*math.exp(-u*20);x0,y0=np.floor(Q.min(0)).astype(int)-3;x1,y1=np.ceil(Q.max(0)).astype(int)+3
        m=np.zeros((y1-y0,x1-x0),np.uint8);c=Q.mean(0);cv2.fillPoly(m,[np.round((c+(Q-c)*1.004-(x0,y0))*16).astype(np.int32)],255,cv2.LINE_AA,4);q=np.dstack([F[y0:y1,x0:x1],m.astype(np.float32)/255]);M=np.array([[1,0,upv[0]*k],[0,1,upv[1]*k]],float)
        if u<-.02:q=np.dstack([cv2.blur(q[...,:3],(1,31)),cv2.blur(q[...,3],(1,31))])
        paste(im,q,(x0,y0),M)
    w=np.clip((t-O.tt(3)-.25)/.2,0,1);return (im*(1-w)+F*w if w>0 else im),d
def still(s,fr):t=fr/30;b=src(s);return yard(s,t) if b=='A' else jugs(s,t) if b=='B' else coins(s,t) if b=='C' else tiles(s,t)
LD=dict(A='A',B='Bf',C='Cf',D='Df')
def par(s,fr):
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=fr/(b+X) if i==0 else (fr-(a-X))/max(1,(FR-(a-X)) if i==len(CUT)-1 else (b+X)-(a-X));v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,fr):
    """zoom, depth push, parallax x and y, offset x and y, roll; screen = zoom * picture + offset"""
    def g(s):e=par(s,fr);z0,z1,sx,sy,sl,ro,dp,cx,cy=CAM[s];z=z0+(z1-z0)*e;return np.array([z,dp*(e-.5),sx*(e-.5),sy*(e-.5),sl*(e-.5)+cx*W*(1-z),cy*H*(1-z)+OFY.get(s,0),math.radians(ro*(e-.5)*2)])
    i=NAMES.index(s);q=np.array(g(s),float)
    for j,k in((i-1,i),(i,i+1)):                           # two views of the same picture: the camera glides from one to the other
        if 0<=j and k<len(CUT) and (NAMES[j],NAMES[k]) in GLIDE:
            p=(fr-(CUT[k][1]-GX))/(2*GX)
            if 0<=p<=1:p=p*p*p*(p*(6*p-15)+10);q=g(NAMES[j])*(1-p)+g(NAMES[k])*p
    k=shake(s,fr);q[4]+=k[0];q[5]+=k[1];return [float(v) for v in q]
def shake(s,fr):t=fr/30;return sum(g*math.exp(-8*(t-a))*np.array([7*math.sin(70*(t-a)+1),11*math.cos(62*(t-a))]) for a,g in((.86,1.),(1.10,.3),(2.42,.55)) if s=='A' and 0<=t-a<.8)+np.zeros(2)
def view(s,fr):a,d=still(s,fr);z,dp,sx,sy,ox,oy,r=geom(s,fr);zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-540;Y_=yy-960;mx=(540-ox)/z+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=(960-oy)/z+(-q*X_+c*Y_)/zz+sy*(d-.5)*2;k=a.shape[1]/W;return cv2.remap(a,mx*k+(k-1)/2,my*k+(k-1)/2,cv2.INTER_CUBIC if k*z>.95 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def near(s,fr,w=270,h=480):
    """how near things are, as the camera sees them in this frame (small picture)"""
    d=load(LD[src(s)])[1];z,dp,sx,sy,ox,oy,r=geom(s,fr);y,x=np.mgrid[0:h,0:w].astype(np.float32);return cv2.remap(d,(x+.5)*(W/w)/z-ox/z,(y+.5)*(H/h)/z-oy/z,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def track(s,fr,x,y):
    d=load(LD[src(s)])[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,ox,oy,r=geom(s,fr);zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-(540-ox)/z)*zz;Y_=(y*H-sy*(d-.5)*2-(960-oy)/z)*zz;c,q=math.cos(r),math.sin(r);return 540+c*X_-q*Y_,960+q*X_+c*Y_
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
        n=cells*2**k;t=q.standard_normal((n*h//w+2,n+1)).astype(np.float32);o+=a*cv2.resize(t,(w,h),interpolation=cv2.INTER_CUBIC);a*=.5
    return (o-o.min())/(o.max()-o.min())
sy_,sx_=(np.mgrid[0:240,0:135].astype(np.float32)*8+4);N2=fbm(540,960,4,7)
DROP=[(rg.uniform(-1,1),rg.uniform(.4,1.3),rg.uniform(.5,1.3),rg.uniform(1.2,3.2)) for _ in range(70)]
def spray(im,s,fr):
    """water thrown out when the drum lands"""
    t=fr/30
    for a,g in((.86,1.),(2.42,.5)):
        u=t-a
        if s!='A' or not 0<u<.55:continue
        m=np.zeros((H//2,W//2),np.float32);cx,cy=track('A',fr,*O.P_('A','b0.00',(.5,.67)))
        for x,v,q,r in DROP:
            f=lambda w:(cx+x*(215+430*w*v),cy+18+30*(1-abs(x))-g*(620*q*w-1750*w*w));p0,p1=f(u),f(max(0,u-.022))
            if p0[1]>cy+70:continue
            cv2.line(m,(int(p0[0]*8),int(p0[1]*8)),(int(p1[0]*8),int(p1[1]*8)),1.,max(1,int(r*.8)),cv2.LINE_AA,4)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),.7),(W,H))[...,None]*.55*(1-u/.55);im=im*(1-m)+m*np.array([.90,.86,.80],np.float32)
    return im
up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
def picture(s,fr):
    T=fr/30-(O.END if s=='Y' else 0);b=src(s);im=view(s,fr).astype(np.float32);im=np.clip(im,0,1);im*=up(1+.030*np.sin(sx_*.0021+sy_*.0011-T*.8))
    if b=='A':                                             # thin cold mist drifts over the wet ground
        n=cv2.warpAffine(N2,np.float32([[.62,0,-60-T*9],[0,.5,-70]]),(135,240),borderMode=cv2.BORDER_REFLECT);m=np.clip((n-.45)*2.,0,1)*np.exp(-((sy_-900)/260)**2)*.13;im=im*(1-up(m))+up(m)*np.array([.72,.70,.66],np.float32);im=spray(im,s,fr)
    if b=='B':                                             # a cloud moves on, the light runs over the glass
        u=((T*.34)%1.7)-.35;c=np.exp(-((sx_-u*W+(sy_-1000)*.35)/170)**2);im=im*(1+up(c)*np.array([.26,.30,.34],np.float32)*(.35+im.max(2)[...,None]))
    if b=='C':u=((T-O.cC)*.38)%1.6-.3;c=np.exp(-((sx_-u*W-(sy_-900)*.5)/190)**2);im=im*(1+up(c)*np.array([.20,.20,.20],np.float32))          # light of a passing street
    if b=='D':far=np.clip((.52-cv2.resize(near(s,fr),(W,H)))/.12,0,1)[...,None];sn=snow(im,T);im=im*(1-far)+sn*far
    return im*LOW
# ---------------- the cut: black oil runs down the picture with a dripping edge, the next scene is behind it
def edge(seed,t):
    q=np.random.default_rng(seed);x=np.arange(W);y=np.zeros(W)
    for _ in range(15):c,w,l=q.uniform(-40,W+40),q.uniform(26,90),q.uniform(.15,1.);y+=l*np.exp(-np.abs((x-c)/w)**2.4)
    return (y+.25*np.sin(x/170+seed)+.1*np.sin(x/61+seed*2)).astype(np.float32)
def oil(i,j,fr,p,n):
    o=picture(i,fr);q=picture(j,fr);e0=edge(n,0);e1=edge(n+50,0);lead=-330+p*(H+1000);f=(lead+e0*250*(.35+p))[None];b=(lead-560+e1*210*(.35+p)-60)[None];a=np.clip((yy-b)/3+.5,0,1)[...,None]                            # f = front with drips, b = where the film of oil ends
    u=f-yy;im=q*(1-a)+o*a;th=np.clip(u/5+.5,0,1)*np.clip((yy-b)/5+.5,0,1)
    if th.max()<=0:return im
    sh=np.clip(yy-f,0,None);im=im*(1-.45*(np.exp(-sh/38)*(u<2))[...,None]);d=np.minimum(u,yy-b);rim=np.exp(-((d-11)/7)**2);gx=np.gradient(e0)[None]*9;w=up(cv2.warpAffine(N2,np.float32([[.27,0,-3-n%5],[0,1.5,-500+p*190]]),(135,240),borderMode=cv2.BORDER_REFLECT))[...,0];st=np.clip((w-.50)*3.0,0,1)*np.clip(d/60,0,1);hl=rim*np.clip(.55-gx*1.4,0,1)+.34*st
    c=np.array([.010,.014,.022],np.float32)+hl[...,None]*np.array([.62,.60,.56],np.float32)+np.exp(-np.clip(d-4,0,None)/26)[...,None]*np.array([.006,.022,.050],np.float32);m=(th*.985)[...,None];return im*(1-m)+c*m
GR_=np.array([[.114,.587,.299]],np.float32)
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.76)/.24,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),5)*np.array([.09,.10,.12],np.float32)+cv2.GaussianBlur(hi,(0,0),22)*np.array([.06,.07,.09],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.40)
    im=np.clip(im,0,1);im=im**1.04;im=im*1.06;im=im+.36*(im*im*(3-2*im)-im);g=cv2.transform(im,GR_)[...,None];im=(g+(im-g)*1.14)*VG;q4=(1-g)*VG;q4=q4*q4;q4=q4*q4;mg=4*g*(1-g)*VG;im+=cv2.merge([q4[...,0]*.022-mg[...,0]*.010,q4[...,0]*.010+mg[...,0]*.002,-q4[...,0]*.004+mg[...,0]*.010])      # cold shadows, the yellow stays clean
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.009*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X and (CUT[i-1][0],sc) not in GLIDE:j=i-1
    if i+1<len(CUT) and fr>=b0-X and (sc,CUT[i+1][0]) not in GLIDE:j=i+1
    if j is None:im=picture(sc,fr)
    else:o,n=(j,i) if j<i else (i,j);im=oil(CUT[o][0],CUT[n][0],fr,(fr-(CUT[n][1]-X)+.5)/(2*X),n)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.png',frame(int(x)))
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
