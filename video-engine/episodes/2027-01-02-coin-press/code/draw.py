"""Light placed at exact points in space: the ring of pressure, the arrows of force, the flow lines in the metal, the pulse on the towers. And the one moment of real speed."""
import math,functools,numpy as np,cv2
import interp as I,film as Z
from film import B,E,w_,s_,e_,sm,sm5
W,H=1080,1920
ICE,COR,COP,WH=(.78,.91,1.),(1.,.34,.20),(1.,.62,.34),(1.,.97,.93)
class Ink:
    """thin light: drawn sharp, then it glows. Colours are r,g,b"""
    def __init__(s):s.c=np.zeros((H,W,3),np.uint8);s.used=False
    def seg(s,p,q,col,w=2.,a=1.):
        if a<=.01 or not(-400<p[0]<1480 and -600<p[1]<2500 and -400<q[0]<1480 and -600<q[1]<2500):return
        s.used=True;k=tuple(int(255*min(1,x*a)) for x in col[::-1]);t=max(1,int(round(w)))
        if w<1:k=tuple(int(v*w) for v in k)
        m=np.zeros;cv2.line(s.c,(int(p[0]*16),int(p[1]*16)),(int(q[0]*16),int(q[1]*16)),k,t,cv2.LINE_AA,4)
    def dot(s,p,r,col,a=1.):
        if a<=.01:return
        s.used=True;cv2.circle(s.c,(int(p[0]*16),int(p[1]*16)),max(1,int(r*16)),tuple(int(255*min(1,x*a)) for x in col[::-1]),-1,cv2.LINE_AA,4)
    def line(s,P,col,w=2.,a=1.,z=None,scale=None):
        """P = (n,3) from interp.proj; a may be one number per point; hidden behind things if z is given; scale = distance at which w holds"""
        n=len(P);A=np.broadcast_to(np.asarray(a,float),(n,))
        for i in range(n-1):
            p,q=P[i],P[i+1]
            if p[2]<=0 or q[2]<=0:continue
            k=(A[i]+A[i+1])/2
            if z is not None:
                x,y=int((p[0]+q[0])/2),int((p[1]+q[1])/2)
                if 0<=x<W and 0<=y<H and z[y,x]<(p[2]+q[2])/2*.990:continue
            s.seg(p,q,col,w*(scale/((p[2]+q[2])/2) if scale else 1),k)
    def on(s,im,g=1.,spread=1.,hot=.55):
        if not s.used:return im
        c=s.c.astype(np.float32)/255;q=cv2.resize(c,(W//2,H//2),interpolation=cv2.INTER_AREA);r=cv2.resize(c,(W//8,H//8),interpolation=cv2.INTER_AREA);b=cv2.resize(cv2.GaussianBlur(q,(0,0),2.4*spread),(W,H))*.75+cv2.resize(cv2.GaussianBlur(r,(0,0),2.6*spread),(W,H))*1.5+cv2.resize(cv2.GaussianBlur(r,(0,0),8*spread),(W,H))*1.1
        core=c.max(2,keepdims=True);c=c+hot*core**3*(1-c);return 1-(1-im)*(1-np.clip((c+b)*g,0,1))
def ring(c,r,n=72):a=np.linspace(0,2*np.pi,n+1);return np.array(c)+r*np.stack([np.cos(a),np.sin(a),0*a],1)
def arrow(i,s,t,p,q,col,w,a,head=2.6):
    P=I.proj(s,t,np.array([p,q]))
    if a<=.01 or P[0][2]<=0 or P[1][2]<=0:return
    d=P[1][:2]-P[0][:2];n=np.hypot(*d)
    if n<4:return
    d/=n;k=np.array([-d[1],d[0]]);h=min(n*.6,w*head);b=P[1][:2]-d*h;i.seg(P[0][:2],b+d*2,col,w,a);i.used=True;cv2.fillConvexPoly(i.c,(np.array([P[1][:2],b+k*h*.62,b-k*h*.62])*16).astype(np.int32),tuple(int(255*min(1,x*a)) for x in col[::-1]),cv2.LINE_AA,4)
def fx_S1a(im,z,t):
    u=(t-Z.HIT0)/.55
    if not 0<u<1:return im
    i=Ink();e=1-(1-u)**2.2
    for k,a in((1.,1.),(.80,.5)):i.line(I.proj('S1a',t,ring((0,0,.20),1.1+3.2*e*k)),ICE,7*(1-u)+1.5,.75*(1-u)**1.5*a,z)
    return i.on(im,.8)
def fx_S7(im,z,t):
    l=sm(t,Z.HIT1-.02,Z.HIT1+.34)
    if l<=0:return im
    i=Ink();j=.04*math.sin(t*9)
    for x in(-.62,.62):arrow(i,'S7',t,(x+.3,-1.05,1.95+j),(x+.3,-1.05,1.95+j-.95*l),WH,20,.95*l)
    for k in range(3):
        u=((t-Z.HIT1)/.9-k*.22)
        if 0<u<1:i.line(I.proj('S7',t,ring((0,0,.20),1.15+2.6*(1-(1-u)**2))),ICE,6*(1-u)+1.5,.6*(1-u)**1.4,z)
    return i.on(im,.85)
@functools.lru_cache(None)
def pockets():
    """where the cut runs through a pocket of the upper die"""
    import parts as P_;r=np.linspace(.04,.99,900);h=P_.HT(r,np.full(900,Z.R8));m=h>.45;o=[];a=None
    for k in range(900):
        if m[k] and a is None:a=k
        if a is not None and (not m[k] or k==899):
            if r[k-1]-r[a]>.014:o.append((r[a]+r[k-1])/2)
            a=None
    return o
def fx_S8(im,z,t):
    a=sm(t,Z.F0-.1,Z.F0+.3)*(1-sm(t,Z.F1+.1,Z.F1+.6))
    if a<=.01:return im
    i=Ink()
    for n,r in enumerate(pockets()):
        for k in range(2):
            p=((t-Z.F0)*1.5+k*.5+n*.13)%1;f=math.sin(math.pi*p);z0=.17+.085*p;arrow(i,'S8',t,(r,-.006,z0-.055),(r,-.006,z0+.035),WH,7,.9*a*f,2.9)
    return i.on(im,.75,.7)
def fx_S16(im,z,t):
    a=sm(t,Z.B['S16']+.35,Z.B['S16']+.8)*(1-sm(t,Z.GRAB-.02,Z.GRAB+.06))
    if a<=.01:return im
    i=Ink();g=Z.fz_mag(t)
    for k,w in((0,.10),(1,.24),(2,.40)):
        q=np.linspace(-1,1,26);P=np.stack([-1.02+q*(.40+.06*k),0*q-.2,g-.02-w*(1-q*q)],1);i.line(I.proj('S16',t,P),COR,4.5,a*(.55+.45*math.sin(t*7-k*1.2)))
    return i.on(im,.85)
def fx_S18(im,z,t):
    i=Ink();T=np.array(Z.TOPS);HOP=.30;u=(t-Z.B['S18']-.35)
    for s in range(-1,9):
        v=(u-s*1.05)/HOP
        if not -.2<v<len(T)+.6:continue
        for a_ in range(14):
            q=v-a_*.045
            if 0<=q<len(T)-1:k=int(q);p=T[k]+(T[k+1]-T[k])*(q-k);x=I.proj('S18',t,[p])[0];r=max(2.2,46./x[2]*(1-a_/16)*2.2);i.dot(x,r,ICE if a_ else WH,(1-a_/14)**1.5)
        for k in range(len(T)):
            g=v-k
            if 0<g<1.6:x=I.proj('S18',t,[T[k]])[0];i.dot(x,max(3,150./x[2]*(1+.5*g)),ICE,.55*(1-g/1.6)**2)
    P=I.proj('S18',t,T);i.line(P,(.35,.48,.75),2.,.5);return i.on(im,.95)
# ---------------- real speed, honest: 12.5 strikes a second are 5 of our 12 moments per film picture; every picture is the average of the moments its shutter sees (shutter open for a picture and a half, so nothing flickers)
@functools.lru_cache(None)
def _m(i):return (np.load(I.pf('S1b',i))['c'].astype(np.float32)/65535)**2
@functools.lru_cache(12)
def _avg(p):w=(.7,1.05,1.25,1.25,1.25,1.25,1.25,1.05,.7,.25,.25,.25);return np.sqrt(sum(k*_m((p+j)%12) for j,k in enumerate(w))/sum(w)).astype(np.float32)
def real(t):
    n=int(round((t-B['S1b'])*30));z=I.key('S1b',0)[1];return _avg(5*n%12).copy(),z
PURE={}
def fx(s,im,z,t):f=globals().get('fx_'+s);return f(im,z,t) if f else im
