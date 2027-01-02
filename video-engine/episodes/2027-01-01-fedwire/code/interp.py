"""Turns finished keys into 30 fps film. A key gets its light bloom, film colour and sharpness once; neighbours are averaged along the motion (calms the denoiser); every in-between frame is built from the two keys around it with their exact motion vectors. Loops close on themselves, and get their camera move from the depth picture.
python interp.py prep S1 S2 ...   (waits for keys and prepares each one as soon as its neighbours exist)"""
import sys,os,math,json,bisect,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import keyio as K,film as Z
H,W=1920,1080;KD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',os.environ.get('FRM','frames'),os.environ.get('KEYS','keys'));PD=KD+'/../prep';os.makedirs(PD,exist_ok=True)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rm=lambda a,fx,fy,m=1:cv2.remap(a,xx+fx,yy+fy,m,borderMode=cv2.BORDER_REPLICATE)
LU=np.array([.114,.587,.299],np.float32)
def look(r,expo):
    """bloom in real light, then film colour, then saturation and sharpness"""
    s=cv2.resize(r,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);hi=np.clip(s-.85,0,6);g=cv2.GaussianBlur(hi,(0,0),2.5)*.20+cv2.GaussianBlur(hi,(0,0),9)*.17+cv2.GaussianBlur(hi,(0,0),32)*.20;r=r+cv2.resize(g,(r.shape[1],r.shape[0]),interpolation=cv2.INTER_LINEAR)
    a=K.tone(r,expo);a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4);a=a+.55*(a-cv2.GaussianBlur(a,(0,0),1.25));l=(a@LU)[...,None];a=l+(a-l)*1.34;return np.clip(a,0,1)
def clean(v,z):
    """clear covers leave speckles in the depth: take what is behind them. Empty background carries no motion: give it that of its surroundings"""
    m=z>9e3
    if m.any():
        w=(~m).astype(np.float32);f=v*w[...,None];o=v.copy();done=~m
        for s in(6,24,96,300):
            k=4 if s>10 else 1;q=lambda a:cv2.resize(cv2.GaussianBlur(cv2.resize(a,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA),(0,0),s/k),(z.shape[1],z.shape[0]));W_=q(w);F=q(f)/np.maximum(W_,1e-6)[...,None];n=~done&(W_>.02);o[n]=F[n];done|=n
        v=o;z=np.where(m,60.,z).astype(np.float32)
    return v,cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
def front(v,z):
    """edge pixels take the motion of the nearest surface around them, so no thin ghost lines stay behind"""
    P=cv2.copyMakeBorder(z,1,1,1,1,cv2.BORDER_REPLICATE);Q=cv2.copyMakeBorder(v,1,1,1,1,cv2.BORDER_REPLICATE);h,w=z.shape;bz=z.copy();bv=v.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1):q=P[1+dy:1+dy+h,1+dx:1+dx+w];m=q<bz*.995;bz[m]=q[m];bv[m]=Q[1+dy:1+dy+h,1+dx:1+dx+w][m]
    return bv,bz
def fno(s,i):return int(round(info(s)['times'][i]*30))
def kf(s,i):return f'{KD}/{s}_{fno(s,i):04d}.exr'
def pf(s,i):return f'{PD}/{s}_{fno(s,i):04d}.npz'
_raw={}
def raw(s,i):
    """film colour, depth, motion to previous key, motion to next key (pixels, y down)"""
    if (s,i) not in _raw:
        if len(_raw)>4:_raw.pop(next(iter(_raw)))
        r,z,v=K.load(kf(s,i));k=H/r.shape[0];v,z=front(*clean(v,np.minimum(z,1e4)));up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_NEAREST);v=up(v)*k;z=up(z)
        _raw[s,i]=(look(r,Z.EXPO.get(s,1.12)).astype(np.float32),z.astype(np.float32),np.dstack([v[...,0],-v[...,1]]).astype(np.float32),np.dstack([-v[...,2],v[...,3]]).astype(np.float32))
    return _raw[s,i]
_j={}
def info(s):
    if s not in _j:_j[s]=json.load(open(f'{KD}/{s}.json'))
    return _j[s]
def count(s):return len(info(s)['times'])
def camera(s,t):
    """-> position, axes (columns), focal length in pixels"""
    s2,t2=Z.source(s,t);J=info(s2);x=min(len(J['cam'])-1.001,max(0,t2*30-J['cam0']));i=int(x);f=x-i;q=np.array(J['cam'][i])*(1-f)+np.array(J['cam'][i+1])*f;return q[:3],q[3:].reshape(3,3),J['lens']/36*1920
def proj(s,t,P):
    """points in space -> x, y, distance (n,3)"""
    c,R,f=camera(s,t);q=(np.atleast_2d(np.asarray(P,float))-c)@R;d=np.maximum(-q[:,2],1e-3);return np.stack([540+f*q[:,0]/d,960-f*q[:,1]/d,np.where(-q[:,2]>.01,-q[:,2],-1)],1)
def nb(s,i,d):
    n=count(s);j=i+d;return j%n if s in Z.LOOP else (j if 0<=j<n else None)
def prep(s,i):
    p=pf(s,i)
    if os.path.exists(p):return
    a,z,P,N=raw(s,i);acc=a*.5;w=np.full((H,W,1),.5,np.float32)
    for j,F in((nb(s,i,-1),P),(nb(s,i,1),N)):
        if j is not None:b=raw(s,j)[0];q=rm(b,F[...,0],F[...,1],cv2.INTER_CUBIC);e=np.abs(cv2.blur(q,(5,5))-cv2.blur(a,(5,5))).max(2);k=.25*np.clip(1.5-e/.030,0,1)[...,None];acc+=q*k;w+=k
    c=np.clip(acc/w,0,1);np.savez(p+'.tmp.npz',c=(c*65535+.5).astype(np.uint16),z=z.astype(np.float32),P=P.astype(np.float16),N=N.astype(np.float16));os.replace(p+'.tmp.npz',p)
_c={}
def key(s,i):
    if (s,i) not in _c:
        while len(_c)>(16 if s in Z.LOOP and count(s)<=16 else 3):_c.pop(next(iter(_c)))
        d=np.load(pf(s,i));_c[s,i]=(d['c'],d['z'],d['P'],d['N'])
    c,z,P,N=_c[s,i];return c.astype(np.float32)/65535,z,P.astype(np.float32),N.astype(np.float32)
def movers(F):
    """typical motions of things that move on their own (up to 4), so fast parts are found even where the picture behind them stands still"""
    g=F[::12,::12].reshape(-1,2);m=np.median(g,0);g=g[np.hypot(*(g-m).T)>14]
    if len(g)<18:return []
    k=min(4,max(1,len(g)//40));_,_,c=cv2.kmeans(g.astype(np.float32),k,None,(3,12,.5),2,cv2.KMEANS_PP_CENTERS);return list(c)
h2,w2=H//2,W//2;y2_,x2_=yy[:h2,:w2],xx[:h2,:w2];rh=lambda a,fx,fy:cv2.remap(a,x2_+fx,y2_+fy,1,borderMode=cv2.BORDER_REPLICATE)
def fixed(F,t,fx,fy,n=4):
    for _ in range(n):g=rh(F,fx,fy);fx,fy=-t*g[...,0],-t*g[...,1]
    g=rh(F,fx,fy);return fx,fy,np.hypot(fx+t*g[...,0],fy+t*g[...,1])
def solve(F0,t,z0):
    """where did the pixel that is at x now sit in the key? y = x - t*F(y). Several starting guesses; of those that settle, the nearest surface wins. Searched at half size, finished at full size"""
    F=F0[::2,::2]*.5;z=z0[::2,::2];o=np.zeros((h2,w2),np.float32);fx,fy,r=fixed(F,t,o,o);C_=movers(F0)
    if C_:
        zz=rh(z,fx,fy)
        for c in C_:
            x2,y2,r2=fixed(F,t,o-t*float(c[0])*.5,o-t*float(c[1])*.5,3);in_=(x2_+x2>=0)&(x2_+x2<=w2-1)&(y2_+y2>=0)&(y2_+y2<=h2-1);z2=rh(z,x2,y2);b=in_&(r2<.6)&((r>=.6)|(z2<zz*.985));fx=np.where(b,x2,fx);fy=np.where(b,y2,fy);r=np.where(b,r2,r);zz=np.where(b,z2,zz)
    fx,fy=(cv2.medianBlur(q.astype(np.float32),5) for q in(fx,fy))
    fx,fy=(cv2.resize(q,(W,H),interpolation=cv2.INTER_NEAREST)*2 for q in(fx,fy))
    for _ in range(2):g=rm(F0,fx,fy);px,py=fx,fy;fx,fy=-t*g[...,0],-t*g[...,1]
    return fx,fy,np.hypot(fx-px,fy-py)
def between(s,i,j,t):
    if t<.004:c,z,_,_=key(s,i);return c*.87+cv2.GaussianBlur(c,(3,3),.8)*.13,z       # in-betweens are a hair softer: match them
    a,za,_,Na=key(s,i);b,zb,Pb,_=key(s,j)
    ax,ay,ra=solve(Na,t,za);bx,by,rb=solve(Pb,1-t,zb);A,B=rm(a,ax,ay,cv2.INTER_CUBIC),rm(b,bx,by,cv2.INTER_CUBIC);zA,zB=rm(za,ax,ay),rm(zb,bx,by)
    out=lambda fx,fy:((xx+fx<0)|(xx+fx>W-1)|(yy+fy<0)|(yy+fy>H-1)).astype(np.float32)
    # a pixel is unreliable if the search did not settle or came from outside the picture
    ea=np.minimum(1,np.clip(ra/1.5-.4,0,1)+out(ax,ay));eb=np.minimum(1,np.clip(rb/1.5-.4,0,1)+out(bx,by))
    df=np.abs(cv2.blur(A,(3,3))-cv2.blur(B,(3,3))).max(2);dis=np.clip((df-.05)/.10,0,1)
    near=np.clip((zB-zA)/(.02*np.minimum(zA,zB)+1e-3),-1,1);near=np.where(near>0,near*(1-ea),near*(1-eb));wa=(1-t)*np.exp(-8*ea+dis*2.4*near);wb=t*np.exp(-8*eb-dis*2.4*near)      # where both disagree the nearer, trusted surface wins
    k=wa/(wa+wb+1e-9);k=cv2.blur(k,(5,5))[...,None];C=A*k+B*(1-k)
    # outlines of moving things were cut with pixel scissors: smooth just those outlines
    st=lambda f:np.abs(f-cv2.blur(f,(3,3)));m=(np.maximum(st(ax)+st(ay),st(bx)+st(by))>1.2).astype(np.float32)
    if m.any():m=np.minimum(1,cv2.GaussianBlur(m,(0,0),1.3)*1.6)[...,None];C=C*(1-m)+cv2.GaussianBlur(C,(0,0),1.15)*m
    return C,zA*k[...,0]+zB*(1-k[...,0])
def flow(s,t):
    """motion (pixels to the next picture) at this moment, good enough for a shutter blur"""
    s2,i,j,f=place(s,t);N=key(s2,i)[3];return rm(N,-f*N[...,0],-f*N[...,1])
def place(s,t):
    """-> source shot, key index, next key index, fraction"""
    s,t=Z.source(s,t);T=info(s)['times'];n=len(T)
    if s in Z.LOOP:
        u=(t/Z.lt(s))%1*n;i=int(u);f=u-i
        if f>.996:i+=1;f=0.
        return s,i%n,(i+1)%n,f
    t=min(T[-1]-1e-6,max(T[0],t));i=min(n-2,bisect.bisect_right(T,t+1e-6)-1);f=(t-T[i])/(T[i+1]-T[i]);return (s,i+1,min(n-1,i+2),0.) if f>.996 else (s,i,i+1,max(0,f))
def frame(s,t):s2,i,j,f=place(s,t);return between(s2,i,j,f)
def point0(s,name,t):
    if not isinstance(name,str):return tuple(proj(s,t,name)[0])
    s2,i,j,f=place(s,t);p=info(s2)['pts'][name];return tuple((p[i][k]*(1-f)+p[j][k]*f)*(W,H,1)[k] for k in(0,1,2))
def view(s,t):
    """extra camera move on top of the picture: scale, centre, shift, parallax (pixels at the reference depth), reference depth"""
    return Z.view(s,t)
def moved(s,t,im,z):
    q=view(s,t)
    if q is None:return im,z
    k,cx,cy,dx,dy,px,py,zr=q;fx=(xx-cx-dx)/k+cx-xx;fy=(yy-cy-dy)/k+cy-yy
    if px or py:
        zs=cv2.erode(z,np.ones((9,9),np.uint8));zs=cv2.GaussianBlur(zs,(0,0),4)          # near things keep their outline
        ax,ay=fx,fy
        for _ in range(3):d=zr/np.maximum(rm(zs,ax,ay),.3)-1;d=np.clip(d,-1,1.5);ax,ay=fx-px*d/k,fy-py*d/k
        fx,fy=ax,ay
    return rm(im,fx.astype(np.float32),fy.astype(np.float32),cv2.INTER_CUBIC),rm(z,fx.astype(np.float32),fy.astype(np.float32))
def point(s,name,t):
    x,y,z=point0(s,name,t);q=view(s,t)
    if q is None:return x,y,z
    k,cx,cy,dx,dy,px,py,zr=q;d=min(1.5,max(-1,zr/max(z,.3)-1));return (x-cx+px*d/k)*k+cx+dx,(y-cy+py*d/k)*k+cy+dy,z
if __name__=='__main__':
    cv2.setNumThreads(1);import time
    if sys.argv[1]=='prep':
        for s in sys.argv[2:]:
            while not os.path.exists(f'{KD}/{s}.json'):time.sleep(5)
            n=count(s);L=[i for i in range(n)]
            for i in L:
                while not os.path.exists(pf(s,i)) and not all(j is None or os.path.exists(kf(s,j)) for j in(nb(s,i,-1),i,nb(s,i,1))):time.sleep(4)
                prep(s,i)
            print(time.strftime('%H:%M:%S'),'prepared',s,n,flush=True)
        print('PREPDONE',flush=True)
