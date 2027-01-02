"""Light placed at exact points in space: the eleven lamps and the second hand, the ring round the trusted number, the line through the other one."""
import math,numpy as np,cv2
import interp as I,film as Z
from film import B,E,w_,s_,e_,sm,sm5,ku
W,H=1080,1920
AMB,MNT,RED,WH=(1.,.60,.20),(.35,1.,.70),(1.,.20,.13),(1.,.96,.88)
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
def ring(c,r,n=48,ax=(1,0,0),az=(0,0,1)):a=np.linspace(0,2*np.pi,n+1);return np.array(c)+r*(np.cos(a)[:,None]*np.array(ax)+np.sin(a)[:,None]*np.array(az))
T13=lambda:Z.s_('l10')-.05
def fx_S13(im,z,t):
    """the hand turns once a second; every lamp it meets lights up alone, once"""
    i=Ink();u=t-T13();pr=lambda P:I.proj('S13',t,P)
    for s in range(5):                                             # shutter: five thin hands over half a frame
        a=2*math.pi*(u-s*.0042);d=np.array([math.sin(a),0,math.cos(a)]);q=pr(np.array([d*-.30,d*1.72])+np.array([0,-.33,0]));i.line(q,WH,11 if s<1 else 9,.42)
    for k,c in enumerate(Z.LAMP):
        v=(u-k/11)%1.;b=max(math.exp(-v*6.5),0) if u>=k/11-.005 else 0
        if b>.02:p=pr([c])[0];i.dot(p,(.19*I.camera('S13',t)[2]/p[2]),AMB,.95*b);i.dot(p,(.10*I.camera('S13',t)[2]/p[2]),WH,b)
    return i.on(im,1.,1.1)
def curve3(s,t,P,u,col,w,i,z=None):
    n=max(2,int(len(P)*min(1,u)));q=I.proj(s,t,np.array(P)[:n]);i.line(q,col,w,1.)
def mark(s,t,pts,u,col,w):
    i=Ink();p=[I.point(s,k,t)[:2] for k in pts];n=40;P=[]
    for a,b in zip(p,p[1:]):P+=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    P.append(p[-1]);m=int(len(P)*min(1,u))
    for a,b in zip(P[:m],P[1:m]):i.seg(a,b,col,w)
    return i
def fx_S20(im,z,t):
    u=sm(t,w_('l17a','number')-.1,w_('l17a','number')+.55)
    return im if u<=0 else mark('S20',t,('n0','n1','n2','n3','n0'),u,MNT,7).on(im,.95)
def fx_S21(im,z,t):
    u=sm(t,w_('l17b','never')+.05,w_('l17b','never')+.45)
    return im if u<=0 else mark('S21',t,('x0','x1'),u,RED,13).on(im,.95)
PURE={}
def fx(s,im,z,t):f=globals().get('fx_'+s);return f(im,z,t) if f else im
