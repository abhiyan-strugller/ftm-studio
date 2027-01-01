"""Light and lettering placed at exact points in space: rings, pulses, streams, codes, screens, a sea of points, a night map of threads."""
import math,functools,numpy as np,cv2,cairocffi as C
from fonts import font
import interp as I,film as Z
from film import B,E,w_,s_,e_,sm,sm5,ku
W,H=1080,1920
WH,OG,MG,LM,VI,RD,GY=(1.,.95,.88),(1.,.50,.18),(1.,.24,.62),(.66,1.,.26),(.62,.42,1.),(1.,.16,.12),(.80,.80,.82)
FOUR=(WH,MG,LM,VI)
CODE=('8F','3A','C1','07','5E','D2','49','B6');CODES=(CODE,('21','E8','7B','F4','90','3C','A5','1D'),('C6','05','9E','42','BB','71','0F','E3'));RND=('5D','2A','90','E7')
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
def spot(im,x,y,r,col,a):
    if a<=.004:return im
    x0,x1,y0,y1=int(max(0,x-3*r)),int(min(W,x+3*r)),int(max(0,y-3*r)),int(min(H,y+3*r))
    if x0>=x1 or y0>=y1:return im
    d=np.exp(-((I.xx[y0:y1,x0:x1]-x)**2+(I.yy[y0:y1,x0:x1]-y)**2)/(2*r*r))[...,None]*a*np.array(col[::-1],np.float32);im=im.copy();im[y0:y1,x0:x1]=1-(1-im[y0:y1,x0:x1])*(1-np.clip(d,0,1));return im
def rays(im,s,t,op,a,L=.42,fill=0.,col=(1.,.50,.20)):
    """light bursting out of the cracks: the outlines of the gold pads, smeared away from the middle of the plate"""
    if a<=.01:return im
    m=np.zeros((H//4,W//4),np.uint8);cx,cy,_=I.point(s,'plate',t);cx,cy=cx/4,cy/4
    for k,(sx,_) in list(Z.PAD.items())+[(9,(0,0))]:
        P=Z.outline(k) if k<9 else [(-.30,-1.14),(.30,-1.14),(.30,1.14),(-.30,1.14)];u=op(t-.03*(k%4) if s=='S1a' and k<9 else t);d=(sx*1.06*u,0) if k<9 else (0,2.35*u);K=I.proj(s,t,[(x+d[0],y+d[1],0.) for x,y in P])
        if (K[:,2]>.05).all():cv2.polylines(m,[(K[:,:2]*4).astype(np.int32)],True,255,1,cv2.LINE_AA,4)
    h=m.astype(np.float32)/255;k=h
    if fill>0:
        q=np.zeros((H//4,W//4),np.uint8);K=I.proj(s,t,[(-1.29,-1.17,-.02),(1.29,-1.17,-.02),(1.29,1.17,-.02),(-1.29,1.17,-.02)]);cv2.fillPoly(q,[(K[:,:2]*4).astype(np.int32)],255,cv2.LINE_AA,4)
        for k9 in list(Z.PAD)+[9]:
            P=Z.outline(k9) if k9<9 else [(-.30,-1.14),(.30,-1.14),(.30,1.14),(-.30,1.14)];u=op(t-.03*(k9%4) if s=='S1a' and k9<9 else t);d=(Z.PAD[k9][0]*1.06*u,0) if k9<9 else (0,2.35*u);K=I.proj(s,t,[(x+d[0],y+d[1],.06) for x,y in P])
            if (K[:,2]>.05).all():cv2.fillPoly(q,[(K[:,:2]*4).astype(np.int32)],0,cv2.LINE_AA,4)
        q=q.astype(np.float32)/255*fill;h=np.maximum(h,q);k=h
    for n in range(5):z=1+L/2**(5-n);k=(k+cv2.warpAffine(k,np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]),(W//4,H//4)))*.5
    x=cv2.resize(cv2.GaussianBlur(k,(0,0),1.4)*1.0+cv2.GaussianBlur(h,(0,0),3)*.5+cv2.GaussianBlur(h,(0,0),16)*.75,(W,H),interpolation=cv2.INTER_LINEAR)*a;x=1-np.exp(-1.5*x);o=np.stack([.42*x**2.6,.70*x**1.35,1.0*x],-1);return 1-(1-im)*(1-np.clip(o,0,.97))
# ---------------- lettering on surfaces
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
@functools.lru_cache(400)
def label(parts,f,z,pad=14,w=None,bg=None,h=None):
    """picture of one line; parts = ((text,colour),...); -> float r,g,b,a (premultiplied, b,g,r order)"""
    t=C.Context(C.ImageSurface(C.FORMAT_ARGB32,8,8));ww=sum(tw(t,s,f,z) for s,_ in parts);w0=int(w or ww+2*pad);h0=int(h or z*1.25+2*pad);s=C.ImageSurface(C.FORMAT_ARGB32,w0,h0);c=C.Context(s)
    if bg:c.set_source_rgba(*bg);c.paint()
    x=(w0-ww)/2;y=h0/2+z*.36
    for q,col in parts:c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col);c.show_text(q);x+=tw(c,q,f,z)
    s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h0,w0,4).astype(np.float32)/255
def decal(im,lab,Q,a=1.,glow=0.,z=None):
    """lay a picture on four corners (top left, top right, bottom right, bottom left), given in pixels"""
    if a<=.01:return im
    h,w=lab.shape[:2];Q=np.float32([q[:2] for q in Q]);M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),Q);x0,y0=np.floor(Q.min(0)).astype(int)-2;x1,y1=np.ceil(Q.max(0)).astype(int)+2;x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
    if x1-x0<2 or y1-y0<2:return im
    T=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]]);d=cv2.warpPerspective(lab,T@M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if h>1.6*(Q[:,1].max()-Q[:,1].min()) else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*a
    if z is not None:d=d*(z[y0:y1,x0:x1]>z.zz*.985).astype(np.float32)[...,None] if hasattr(z,'zz') else d
    im=im.copy();R=im[y0:y1,x0:x1];R[:]=R*(1-d[...,3:])+d[...,:3]
    if glow:
        g=cv2.GaussianBlur(cv2.copyMakeBorder(d[...,:3],30,30,30,30,cv2.BORDER_CONSTANT),(0,0),9)[30:-30,30:-30]*glow;R[:]=1-(1-R)*(1-np.clip(g,0,1))
    return im
def flat(im,lab,cx,cy,hgt,a=1.,glow=0.):
    h,w=lab.shape[:2];k=hgt/h;q=w*k/2;return decal(im,lab,[(cx-q,cy-hgt/2),(cx+q,cy-hgt/2),(cx+q,cy+hgt/2),(cx-q,cy+hgt/2)],a,glow)
def onplane(im,s,t,lab,c,ux,uy,a=1.,glow=0.):
    """c = middle, ux/uy = half axes in space (uy points up the text)"""
    c,ux,uy=(np.array(q,float) for q in(c,ux,uy));Q=I.proj(s,t,[c-ux+uy,c+ux+uy,c+ux-uy,c-ux-uy])
    return im if (Q[:,2]<=0).any() else decal(im,lab,Q,a,glow)
# ---------------- one effect per shot
def fx(s,im,z,t):
    f=globals().get('fx_'+s);return f(im,z,t) if f else im
def edge(im,s,t,u,tail=.38,a=1.):
    """a thin red line runs once around the plate"""
    if a<=0:return im
    X,Y=1.40,1.30;P=[(-X,-Y),(X,-Y),(X,Y),(-X,Y),(-X,-Y)];L=[0,2*X,2*X+2*Y,4*X+2*Y,4*X+4*Y];n=90;q=np.linspace(max(0,u-tail),min(1,u),n)*L[-1];pts=[(np.interp(v,L,[p[0] for p in P]),np.interp(v,L,[p[1] for p in P]),.03) for v in q];k=Ink();K=I.proj(s,t,pts);k.line(K,(1.,.10,.06),5,np.linspace(.05,1,n)*a);k.dot(K[-1],7,(1.,.22,.14),a);return k.on(im,1.,1.,0.)
def fx_S1a(im,z,t):return edge(rays(im,'S1a',t,Z.op1,1.35*(1-sm(t,.45,1.4))+.10,.55,.62*(1-.98*sm(t,.10,.60))),'S1a',t,.12+t/1.05,.34,1-sm(t,.85,1.1))
def fx_S2a(im,z,t):return rays(im,'S2a',t,Z.op2,.55*(1-sm(t,B['S2a']+.6,E['S2a']+.3)),.25)
def fx_S19b(im,z,t):return rays(im,'S19b',t,Z.op3,1.35*sm(t,Z.END-.80,Z.END-.03),.55,.62)
def rings(im,s,z,t,a0,a1=1e9,occ=True):
    """the reader's field: rings leave the coil, widen and pass through the card"""
    k=Ink();P=.52
    for i in range(int((t-a0)/P)+1):
        q=t-a0-i*P
        if a0+i*P>a1 or not 0<=q<1.9:continue
        h=.15+4.6*(q/1.9)**.85;r=1.75+1.55*(q/1.9);al=min(1,q/.12)*(1-q/1.9)**1.1;n=96;an=np.linspace(0,2*np.pi,n+1);pts=[Z.rw(Z.face(-2.4+r*math.sin(x),h,r*math.cos(x))) for x in an];K=I.proj(s,t,pts);k.line(K,OG,5.4,al*.95,z if occ else None);k.line(K,(1.,.72,.42),2.2,al,z if occ else None)
    return k.on(im,1.)
def fx_S4(im,z,t):return rings(im,'S4',z,t,Z.TAP)
def fx_S12a(im,z,t):return rings(im,'S12a',z,t,B['S12a']-1.9,Z.PULL)
def fx_S5a(im,z,t):
    p=Z.pulse(t)
    if p>=.99:return im
    x,y,d=I.proj('S5a',t,[Z.onloop(p)])[0];r=min(260,260/d);im=spot(im,x,y,r*.9,(1.,.45,.12),.55);im=spot(im,x,y,r*.28,(1.,.86,.62),.95);k=Ink();k.line(I.proj('S5a',t,[Z.onloop(p-.05*u) for u in np.linspace(1,0,40)]),(1.,.62,.30),14/d*6,np.linspace(0,1,40)**2);return k.on(im,.9)
def fx_S5b(im,z,t):
    k=Ink();q=(t-B['S5b']+.12)/.55                          # the pulse comes in over the far wires
    for i in range(7):
        x=-4.2+8.4*i/6;P=[(x*1.5,10.6,-.4),(x*1.42,9.6,.9),(x*1.22,7.2,2.2),(x*1.08,5.5,2.1),(x,4.78,.9),(x,4.75,.02)];S_=np.linspace(0,1,40);C_=np.array(Z.smoothpath(P,8));u=q-.05*abs(i-3);sel=[C_[int(v*(len(C_)-1))] for v in S_ if u-.45<v<u]
        if len(sel)>2:K=I.proj('S5b',t,sel);k.line(K,OG,26/K[-1][2]*1.6,np.linspace(0,1,len(sel))**1.5)
    return k.on(im,1.)
PN={1:'power',2:'reset',3:'clock',4:'spare',5:'ground',6:'unused',7:'data',8:'spare'}
def fx_S6(im,z,t):
    for k,(sx,row) in Z.PAD.items():
        q=t-Z.touch(k)
        if q<0:continue
        x,y,d=I.point('S6','pad%d'%k,t);im=spot(im,x+sx*60,y,60,(1.,.7,.35),.9*math.exp(-q*7));main=k in(1,2,3,5,7);u=min(1,q/.14);yy=row*2.28/8
        im=onplane(im,'S6',t,label(((PN[k],(.10,.03,.0,1.) if main else (.25,.12,.04,.75)),),'rd' if main else 'rr',120,6,470,None,150),(sx*.665,yy,.075),(.33,0,0),(0,.105,0),u)
    return im
def fx_S8(im,z,t):
    for k in(1,0) if Z.bead(t,1)<Z.bead(t,0) else (0,1):
        x,y,d=I.point('S8','bead%d'%k,t);f=I.camera('S8',t)[2];w=1.12*f/d;land=w_('l7','number')+.02;im0=im
        if d<.3 or x<-300 or x>1380:continue
        x,y,_=I.proj('S8',t,[np.array(Z.beadpose(t,k)[0])+np.array([0,-.10,.24])])[0]
        if k==0:im=flat(im,label((('$4.50',(.16,.07,.03,1.)),),'rd',150),x,y,w*.46)
        else:
            q=np.random.default_rng(int(t*20));T=RND if t>land-.05 else ['%02X'%q.integers(256) for _ in range(4)]
            for j in(0,1):im=flat(im,label(((T[2*j]+' '+T[2*j+1],(1.,.95,.97,1.)),),'mono',140,10),x,y+(j-.5)*w*.235,w*.27)
        m=cv2.GaussianBlur((z>.80*d).astype(np.float32),(0,0),1.2)[...,None];im=im0+(im-im0)*m      # wires pass in front of the letters
    return im
def fx_S9(im,z,t):
    x,y,w,h=Z.TW;q=sm(t,Z.CLICK-.10,Z.CLICK+.12);n=label((('41',(*LM,1.)),),'mono',260,0,330,None,330);Y=y-w/2-.105;zc=h-.80;im=onplane(im,'S9',t,n,(x-.225,Y,zc),(.44,0,0),(0,0,.44),1.,.5)
    L7,L8=(label(((k,(*LM,1.)),),'mono',260,0,165,None,330) for k in'78');s=int(round(q*236));o=np.zeros_like(L7);o[:330-s]+=L7[s:]      # the last digit rolls behind its own little window
    if s:o[236-s:236-s+330][:330]+=L8[:330-max(0,236-s)]
    r=np.arange(330.);o=np.clip(o,0,1)*(np.clip((r-44)/22,0,1)*np.clip((286-r)/18,0,1))[:,None,None].astype(np.float32);im=onplane(im,'S9',t,o,(x+.435,Y,zc),(.22,0,0),(0,0,.44),1.,.5)
    im=onplane(im,'S9',t,label((('payment no.',(*LM,.95)),),'rr',90,0,560,None,120),(x,Y,h-1.27),(.60,0,0),(0,0,.128),1.,.3);im=spot(im,*I.proj('S9',t,[(x,Y,zc)])[0][:2],230,LM,.35*math.exp(-max(0,t-Z.CLICK)*4)*(t>Z.CLICK))
    if t>Z.CLICK+.4:
        a,b=(np.array(p) for p in Z.beam9(t));P=[a+(b-a)*u for u in np.linspace(.16,1,30)];k=Ink();K=I.proj('S9',t,P);k.line(K,VI,7,np.linspace(.35,1,30),z);k.line(K,(.9,.82,1.),2.4,np.linspace(.35,1,30),z);im=k.on(im,1.)
        if z[int(np.clip(K[-1][1],0,H-1)),int(np.clip(K[-1][0],0,W-1))]>K[-1][2]*.985:im=spot(im,K[-1][0],K[-1][1],34,(.8,.65,1.),.9)
    return im
def codepic(im,cx,cy,size,t,t0,code=CODE,dt=.052,a=1.):
    """16 characters in two rows, printed one after another"""
    for i in range(16):
        q=t-(t0+i*dt)
        if q<0:continue
        r,c=divmod(i,8);ch=code[i//2][i%2];col=FOUR[i%4];u=1-(1-min(1,q/.16))**3;x=cx+((c-3.5)*.68+((c//2)-1.5)*.30)*size;y=cy+(r-.5)*1.22*size;im=spot(im,x,y,size*.42,(0,0,0),0) if 0 else im;im=flat(im,label(((ch,(*col,1.)),),'mono',150,12),x,y,size*1.42*(1.5-.5*u),u*a,.75+1.6*math.exp(-q*9))
    return im
def shade(im,cx,cy,rx,ry,a):
    d=np.exp(-(((I.xx-cx)/rx)**2+((I.yy-cy)/ry)**2)**1.5);return im*(1-a*d[...,None])
def stream(i,u0,u1,n=70):
    """path of one colour: down its street, round the square, up into the cord"""
    A=(math.pi,math.pi/2,0,-math.pi/2)[i];o=[]
    for u in np.linspace(u0,u1,n):
        if u<.5:r=5.2-(5.2-1.55)*u/.5;o.append((r*math.cos(A),r*math.sin(A),.10))
        elif u<.85:q=(u-.5)/.35;r=1.55*(1-q)**.8+.13;an=A+4.4*q*q;o.append((r*math.cos(an),r*math.sin(an),.10+.35*q))
        else:q=(u-.85)/.15;an=A+4.4+9*q;o.append((.13*math.cos(an),.13*math.sin(an),.45+.55*q))
    return o
def streams(im,s,z,t,t0,a=1.,top=1.,hide=()):
    k=Ink()
    for i in range(4):
        u=(t-t0)/.85+.42-.04*i
        if u<=0:continue
        K=I.proj(s,t,stream(i,max(0,min(top,u)-.62),min(top,u)));k.line(K,FOUR[i],5.5,np.linspace(.08,1,len(K))*a,z);k.dot(K[-1],6,FOUR[i],a if u<top else 0)
    lit=k.on(im,1.);m=np.ones((H,W),np.float32)
    for cx,cy,rx,ry,h in hide:m*=1-h*np.exp(-(((I.xx-cx)/rx)**4+((I.yy-cy)/ry)**4))      # the light dies away behind letters
    return im+(lit-im)*m[...,None]
def fx_S10a(im,z,t):
    t0=B['S10a'];x,y,d=I.point('S10a','mid',t);c=w_('l9a','code')+.02;v=sm(t,c-.12,c+.22);im=streams(im,'S10a',z,t,t0,1-sm(t,E['S10a']-.5,E['S10a']),1.,((540,300,700,250,1.),(x,y-70,520,205,.97*v)));u=sm(t,E['S10a']-.30,E['S10a']+.12);im=shade(im,x,y-70,470,190,.72*sm(t,c-.2,c+.2)*(1-u));im=shade(im,540,310,680,230,.55*sm(t,t0,t0+.3));return codepic(im,x+(540-x)*u,(y-70)+(960-y+70)*u,110*(1-.62*u),t,c)
def fx_S14(im,z,t):
    x,y,d=I.point('S14','mid',t);T=(w_('l13','never')-.35,w_('l13','gives')+.02,w_('l13','answer')-.20);im=shade(im,540,780,560,330,.70);k=max([i for i in range(3) if t>=T[i]],default=0);n=sum(sm(t,T[i]-.1,T[i]+.1) for i in(1,2));im=streams(im,'S14',z,t,T[k]-.52,1.,.84,((540,960-95*n,760,130+95*n,.96),(540,300,700,250,1.)))
    for i in range(3):
        if t<T[i]:continue
        sl=sum(sm5(t,T[j]-.05,T[j]+.22) for j in range(i+1,3));im=codepic(im,620,960-190*sl,66,t,T[i],CODES[i],.022,1-.22*sl);im=flat(im,label((('%d'%(418+i),(*LM,1.)),),'rd',120,8),165,960-190*sl,92,min(1,(t-T[i])/.12)*(1-.22*sl),.6)
    return im
def room(r,s,t):x,y=Z.RM[r];return x,y
def fx_S11(im,z,t):
    s='S11';T=(B[s]+.30,w_('l10a','has')+.05,w_('l10a','same')+.10);m=w_('l10b','match')+.30;run=w_('l10a','math')-.10
    for r in(0,1):
        x,y=Z.RM[r]
        for j,(tx,f,col) in enumerate((('$4.50','rd',WH),(' '.join(RND),'mono',MG),('no. 418','rd',LM))):
            u=sm5(t,T[j]-.25,T[j]+.12);im=onplane(im,s,t,label(((tx,(*col,1.)),),f,110,6,760,None,140),(x+1.02+1.2*(1-u),y+(.62,.0,-.62)[j]+.22,.08),(1.55,0,0),(0,.285,0),u,.35)
    for r in(0,1):x,y=Z.RM[r];im=onplane(im,s,t,label(((('chip','your bank')[r],(1.,.97,.93,1.)),),'rd',110,6,560,None,140),(x-2.0,y+1.08,.10),(1.10,0,0),(0,.275,0),sm(t,B[s]+.1+.2*r,B[s]+.35+.2*r),.3)
    lk=[m-.55+.055*i for i in range(16)];gap=Ink()                       # two answers slide together, pair by pair they lock
    for r in(0,1):
        v=sm5(t,run+.45,m-.5);yy=(1 if r==0 else -1)*(.36-.08*v)
        for i in range(16):
            q=t-(run+i*.035)
            if q<0:continue
            ch=CODE[i//2][i%2];loc=t>=lk[i];col=FOUR[i%4] if not loc else (1.,1.,1.);u=min(1,q/.12);y0=yy*(1-sm(t,lk[i]-.06,lk[i]+.06));im=onplane(im,s,t,label(((ch,(*col,1.)),),'mono',150,4,110,None,190),((i-7.5)*.335+((i//2)-3.5)*.13,y0,1.02),(.165,0,0),(0,.285,0),u,.5+1.5*math.exp(-max(0,t-lk[i])*9)*loc)
    q=t-m-.30
    if q>0:g=np.exp(-(((I.xx-540)/560)**2+((I.yy-925)/400)**2)**1.3)[...,None].astype(np.float32);im=1-(1-im)*(1-.42*math.exp(-q*3.4)*g*np.array([.86,.96,1.],np.float32))      # the match lights up the two rooms, not the whole screen
    return im
LINE='0000 1234 5678'
def fx_S13(im,z,t):
    s='S13';T=[B[s]+.05,w_('l12a','says')+.02,w_('l12a','thing')+.18];col=(.93,.93,.94,1.);L=label(((LINE,col),),'mono',150,0,1290,None,190)
    for i,t0 in enumerate(T):
        q=(t-t0)/1.55
        if not 0<q<1.25:continue
        x=11-15.6*q**1.15;y=I.proj(s,t,[(x-.7,0,.03)])[0];im=onplane(im,s,t,L,(x,0,.03),(0,-1.18,0),(.74,0,0),min(1,q*5)*.92*(1-sm(y[1],1200,1370)) if y[2]>.1 else 0)      # gone before it reaches the captions
    u=w_('l12b','pass')-.10
    if t>s_('l12b')-.1:
        im=onplane(im,s,t,L,(2.6,.13,.03),(0,-1.03,0),(.68,0,0),sm(t,s_('l12b')-.1,s_('l12b')+.2)*.92);v=sm5(t,u-.42,u+.10);p=1-(1-v)
        if v>0:c0=np.array([2.6,.13,.05]);c1=np.array([3.3,-4.45,.18]);c=c0+(c1-c0)*v+np.array([0,0,1.6*math.sin(math.pi*v)]);g=.92-.80*v;im=onplane(im,s,t,label(((LINE,(g,g,g+.01,1.)),),'mono',150,0,1290,None,190),c,(0,-1.03-.57*v,0),(.68+.26*v,0,0),1.)
    return im
def count15(im,s,name,t,v,a):
    x,y,d=I.point(s,name,t);return flat(im,label((('%d'%round(v),(.09,.09,.10,1.)),),'rd',150,6),x,y,1.7*I.camera(s,t)[2]/d*.52,a)
def fx_S15(im,z,t):
    im=onplane(im,'S15',t,label((('%d'%round(Z.left15(t)),(.10,.09,.09,1.)),),'rd',170,0,420,None,210),(-1.9,0,Z.left15(t)*Z.CT_+.03),(2.2,0,0),(0,1.5,0),.92);return onplane(im,'S15',t,label((('%d'%round(Z.left15b(t)),(.10,.09,.09,1.)),),'rd',170,0,420,None,210),(5.2,6.4,Z.left15b(t)*Z.CT_+.03),(2.2,0,0),(0,1.5,0),.92)
def fx_S18a(im,z,t):
    q=t-Z.TP;x,y,d=I.proj('S18a',t,[(-3.4,10.4,4.5)])[0];im=spot(im,x,y,170,OG,.40*math.exp(-q*2.2)*(q>0));q=t-Z.INS;x,y,d=I.proj('S18a',t,[(.6,-10.6,1.)])[0];return spot(im,x,y,170,OG,.45*math.exp(-q*2.2)*(q>0))
DIG='0000123456780000'
@functools.lru_cache(64)
def phoneui(n):
    w,h=780,1000;s=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(s);g=C.LinearGradient(0,0,0,h);g.add_color_stop_rgb(0,.10,.05,.09);g.add_color_stop_rgb(1,.05,.03,.07);c.set_source(g);c.paint();c.set_font_face(font('rr'));c.set_font_size(70);c.move_to(50,105);c.set_source_rgba(1,.9,.85,.9);c.show_text('card number');c.set_source_rgba(1,.5,.18,.9);c.rectangle(50,250,w-100,6);c.fill();q=DIG[:n];c.set_font_face(font('mono'));c.set_font_size(58);c.move_to(50,222);c.set_source_rgba(1,1,1,1);c.show_text(' '.join(q[i:i+4] for i in range(0,len(q),4)))
    for i,k in enumerate('123456789 0 '):
        if k==' ':continue
        x,y=w/2+226*(i%3-1),358+172*(i//3);hot=n>0 and DIG[n-1]==k;c.new_path();c.arc(x,y,76,0,7);c.set_source_rgba(*((1,.5,.18,.95) if hot else (1,.8,.75,.13)));c.fill();c.set_font_face(font('rd'));c.set_font_size(84);e=c.text_extents(k);c.move_to(x-e[4]/2,y+30);c.set_source_rgba(1,.96,.93,1);c.show_text(k)
    s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4).astype(np.float32)/255
@functools.lru_cache(200)
def pageui(n,mode,lit):
    w,h=1400,566;s=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(s);g=C.LinearGradient(0,0,0,h);g.add_color_stop_rgb(0,.11,.06,.10);g.add_color_stop_rgb(1,.05,.03,.07);c.set_source(g);c.paint()
    def tx(q,x,y,z,f,col,al=0):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x-c.text_extents(q)[4]*al,y);c.set_source_rgba(*col);c.show_text(q)
    if mode==0:
        tx('web shop',60,92,66,'rd',(1,.92,.88,1));tx('example',w-60,90,54,'rr',(1,.8,.7,.7),1);c.rectangle(60,150,w-120,170);c.set_source_rgba(1,.8,.75,.12);c.fill();q=DIG[:n];tx(' '.join(q[i:i+4] for i in range(0,len(q),4)),100,270,104,'mono',(1,1,1,1));c.rectangle(60,370,480,140);c.set_source_rgba(1,.5,.18,.95 if n>=16 else .28);c.fill();tx('pay',300,467,88,'rd',(.12,.04,.02,1) if n>=16 else (1,.8,.7,.6),.5)
    else:
        tx('statement',60,80,60,'rd',(1,.92,.88,1));tx('example',w-60,78,50,'rr',(1,.8,.7,.7),1)
        for i,(a,b) in enumerate((('coffee','$4.50'),('groceries','$62.18'),('bus','$3.25'),('not mine?','$89.99'))):
            on=i<lit;y=175+i*113;hot=i==3
            if on:c.rectangle(40,y-70,w-80,101);c.set_source_rgba(*((1,.5,.18,.30) if hot else (1,.8,.75,.13)));c.fill()
            tx(a,80,y,74,'rr' if not hot else 'rd',(1,.96,.93,1 if on else .22));tx(b,w-80,y,74,'rd',(1,.96,.93,1 if on else .22),1)
    s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4).astype(np.float32)/255
TYPE=[s_('l18a')+.12+i*(w_('l18a','the')-s_('l18a')-.45)/16 for i in range(16)]
def fx_S18b(im,z,t):
    s='S18b';hop=.42;n=sum(t>=q for q in TYPE);got=sum(t>=q+hop for q in TYPE);st=s_('l18b')-.10;lit=sum(t>=st+.15+.17*i for i in range(4))
    for which,pic in(('phone',phoneui(n)),('page',pageui(got,0 if t<st else 1,lit))):
        P=[Z.scr(which,*q) for q in((0,0),(1,0),(1,1),(0,1))];im=decal(im,pic,I.proj(s,t,P),1.,.12)
    for i,q in enumerate(TYPE):
        u=(t-q)/hop
        if 0<u<1:a=np.array(Z.scr('phone',.45,.20));b=np.array(Z.scr('page',.09+.0446*(i+i//4),.415));p=a+(b-a)*u+np.array([0,0,7.5*math.sin(math.pi*u)]);x,y,d=I.proj(s,t,[p])[0];im=flat(im,label(((DIG[i],(1.,.78,.55,1.)),),'mono',150,12),x,y,2.6*I.camera(s,t)[2]/d,1.,1.2)
    return im
# ---------------- pictures made only of points and threads
def pin(c,tg,f):
    c,tg=np.array(c,float),np.array(tg,float);d=tg-c;d/=np.linalg.norm(d);x=np.cross(d,(0,0,1.));x/=np.linalg.norm(x);y=np.cross(x,d)
    def P(p):q=np.asarray(p,float)-c;zz=q@d;k=f/np.maximum(zz,1e-4);return np.stack([540+(q@x)*k,960-(q@y)*k,zz],-1)
    return P
def splat(cv,P,a,col):
    """points smaller than a pixel, placed exactly"""
    m=(P[:,2]>.02)&(P[:,0]>1)&(P[:,0]<W-2)&(P[:,1]>1)&(P[:,1]<H-2)&(a>.004);x,y,a=P[m,0],P[m,1],a[m];c=col[m] if np.ndim(col)==2 else np.broadcast_to(col,(m.sum(),3));i,j=x.astype(int),y.astype(int);u,v=x-i,y-j
    for dx,dy,w in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)):
        for k in range(3):cv[...,k]+=np.bincount((j+dy)*W+i+dx,w*a*c[:,k],W*H).reshape(H,W)
_r=np.random.default_rng(64);_n=230000;_ra=np.concatenate([.09+11.91*np.sqrt(_r.random(34000)),12*np.exp(_r.random(_n-34000)*3.9)]);_an=_r.random(_n)*2*np.pi;SEA=np.stack([_ra*np.cos(_an),_ra*np.sin(_an),np.zeros(_n)],1);SB=.35+.65*_r.random(_n)**2;SC=np.array([[1.,.62,.70],[1.,.50,.86],[.95,.72,.95]])[_r.integers(0,3,_n)]
def sky(im,y0,col,a,k=170):return im+(np.exp(-np.abs(I.yy-y0)/k)*a)[...,None]*np.array(col[::-1],np.float32)
def seacam(t):
    a,b=B['S10b'],E['S10b'];u=sm5(t,a-.45,b-.15);q=ku(t,(a-.2,(0.,-.25,1.25,0,0,0)),(a+.55,(0.,-1.6,3.6,0,.4,0)),(b-.1,(1.6,-22.,8.5,0,16.,0)),(b+1.,(2.2,-24.,9.2,0,16.,0)));return q[:3],q[3:6]
def fr_S10b(t):
    c,tg=seacam(t);P=pin(c,tg,1500);im=np.zeros((H,W,3),np.float32)+np.array([.030,.010,.016],np.float32);hz=P(np.array([[0,4000.,0]]))[0];im=sky(im,hz[1],(.30,.13,.36),.55,240) if hz[2]>0 else im;Q=P(SEA);cv=np.zeros((H,W,3));k=sm(t,B['S10b']-.05,B['S10b']+.5);splat(cv,Q,SB*k*np.clip(11/np.maximum(Q[:,2],.5),.30,4.5)*1.9,SC);cv=cv.astype(np.float32);cv=cv2.GaussianBlur(cv,(0,0),.85)*2.6+cv2.GaussianBlur(cv,(0,0),4)*1.6;im=1-(1-im)*np.exp(-cv*1.1)
    x,y,d=P(np.array([[0,0,0.]]))[0];u=sm(t,B['S10b']+.02,B['S10b']+.42)
    if u<1:im=codepic(im,x,y,36*(1-.88*u),t,0,a=1-u**3)
    p=1+.12*math.sin(t*7);im=spot(im,x,y,95*p,OG,.62*u);im=spot(im,x,y,26,(1.,.80,.50),.95*u);im=spot(im,x,y,8,(1.,1.,1.),1.*u)
    k=Ink();[k.seg((x-L*math.cos(q),y-L*math.sin(q)),(x+L*math.cos(q),y+L*math.sin(q)),(1.,.75,.45),2,.8*u) for q,L in((0,95*p),(math.pi/2,130*p))];return np.clip(k.on(im,.9),0,1)
_g=np.random.default_rng(19);NOD=np.concatenate([np.array([[0,0]]),_g.normal(0,1,(26,2))*np.array([9,7])+np.array([0,17]),np.stack([_g.uniform(-60,60,170),_g.uniform(6,150,170)],1)]);LK=[]
for _i in range(len(NOD)):
    d=np.hypot(*(NOD-NOD[_i]).T);LK+=[(_i,int(j)) for j in np.argsort(d)[1:4] if _i<j]+[(_i,int(_g.integers(len(NOD)))) for _ in range(1)]
LKP=_g.random((len(LK),3))
def fr_S19a(t):
    a,b=B['S19a'],E['S19a'];q=ku(t,(a-.2,(.6,-4.2,1.1,0,5,.2)),(a+1.5,(1.2,-7.5,5.4,0,14,0)),(b+.2,(3.2,-11.,10.5,.5,17,0)));P=pin(q[:3],q[3:6],1400);im=np.zeros((H,W,3),np.float32)+np.array([.030,.012,.016],np.float32);hz=P(np.array([[0,9000.,0]]))[0];im=sky(im,hz[1],(.36,.15,.22),.5,210);off=1-sm(t,b-.62,b-.12);im=im*(.35+.65*off);k=Ink()
    for (i,j),(r0,r1,r2) in zip(LK,LKP):
        A,C_=NOD[i],NOD[j];d=math.dist(A,C_)
        if d<.5 or d>70:continue
        first=i==0;t0=a+.10+.55*(min(NOD[i][1],NOD[j][1])/30)*.9+.35*r0 if not first else a-.1+.12*r0;g=sm(t,t0,t0+.55)
        if g<=0:continue
        u=np.linspace(0,g,26);X=np.stack([A[0]+(C_[0]-A[0])*u,A[1]+(C_[1]-A[1])*u,.16*d**.8*4*u*(1-u)],1);K=P(X);col=OG if first or r1<.62 else (WH if r1<.86 else (1.,.35,.30));al=(1. if first else .42)*np.clip(16/np.maximum(K[:,2],1),.10,1.1)*off*(1 if t<b-.62 or r2<1-sm(t,b-.62,b-.2) else 0);k.line(K,col,(4.4 if first else 2.2),al);h=(t*(.45+.5*r1)*2+r2*3)%1.3
        if h<g:p=P(np.array([[A[0]+(C_[0]-A[0])*h,A[1]+(C_[1]-A[1])*h,.16*d**.8*4*h*(1-h)]]))[0];k.dot(p,min(8,60/max(p[2],1)),(1.,.92,.80),off) if p[2]>0 else None
    K=P(np.concatenate([NOD,np.zeros((len(NOD),1))],1))
    for i,p in enumerate(K):
        if p[2]>0:k.dot(p,min(11,70/p[2]),OG if i%4 else WH,off*sm(t,a+.02*min(i,40),a+.02*min(i,40)+.3))
    return np.clip(k.on(im,1.),0,1)
PURE=dict(S10b=fr_S10b,S19a=fr_S19a)
