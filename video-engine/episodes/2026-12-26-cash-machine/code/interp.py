"""Turns finished keys into 30 fps film: neighbours are averaged along the motion (calms the denoiser), then every in-between frame is built from the two keys around it with their exact motion vectors.
Keys are prepared once and cached as .npz"""
import sys,os,math,json,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import keyio as K
H,W=1920,1080;KD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','keys');PD=KD+'/../prep';os.makedirs(PD,exist_ok=True)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);EXPO=dict(S1=1.05,S2a=1.12,S2b=1.0,S3=1.10,S4a=.95,S4b=1.2,S4c=1.05,S4cx=1.05,S4cy=1.05,S4d=1.15,S4e=1.1,S5a=1.25,S5b=1.05,S6a=1.15,S6b=1.05,S7=1.12,S7x=1.12,S7y=1.12,S8=1.15)
rm=lambda a,fx,fy,m=1:cv2.remap(a,xx+fx,yy+fy,m,borderMode=cv2.BORDER_REPLICATE)
_raw={}
def raw(s,i):
    """tone-mapped colour, depth, motion to previous key, motion to next key (pixels, y down)"""
    if (s,i) not in _raw:
        if len(_raw)>4:_raw.pop(next(iter(_raw)))
        r,z,v=K.load(f'{KD}/{s}_{i:03d}.exr');P=np.dstack([v[...,0],-v[...,1]]);N=np.dstack([-v[...,2],v[...,3]]);z=np.minimum(z,1e4)
        if s=='S1':P,N,z=panels(i,P,N,z)
        _raw[s,i]=(K.tone(r,EXPO[s]),z.astype(np.float32),P.astype(np.float32),N.astype(np.float32))
    return _raw[s,i]
def panels(i,P,N,z):
    """the ceiling lamps carry no motion in the render: work theirs out from the camera (they hang at 2.95 m)"""
    import bpy;from mathutils import Vector
    T=json.load(open(KD+'/S1.json'))['times'];f=31/36*1920;m=z>9e3;d0=T[1]-T[0]
    def cam(t):l=Vector((.16-.10*sm(t,0,5.6),-3.75+2.35*max(0,t/5.6)**1.15,1.42+.06*t/5.6));tg=Vector((-.02,3.,1.62-.02*t));return np.array(l),np.array((tg-l).to_track_quat('-Z','Y').to_matrix())
    def sm(t,a,b):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
    l,R=cam(T[i]);px,py=xx[m]+.5,yy[m]+.5;d=np.stack([(px-540)/f,-(py-960)/f,-np.ones_like(px)],-1)@R.T;k=(2.95-l[2])/np.where(np.abs(d[:,2])<1e-4,1e-4,d[:,2]);ok=(k>0)&(k<40);X=l+d*k[:,None]
    for t,A in((T[i]-d0,P),(T[i]+d0,N)):
        l2,R2=cam(t);q=(X-l2)@R2;u=540+f*q[:,0]/-q[:,2];v=960-f*q[:,1]/-q[:,2];g=np.zeros((len(px),2),np.float32);g[ok]=np.stack([u-px,v-py],-1)[ok];A[m]=np.clip(g,-400,400)
    zz=z[m];zz[ok]=k[ok];z[m]=zz;return P,N,z
def count(s):return len(json.load(open(f'{KD}/{s}.json'))['times'])
def prep(s,i):
    p=f'{PD}/{s}_{i:03d}.npz'
    if os.path.exists(p):return
    a,z,P,N=raw(s,i);acc=a*.5;w=np.full((H,W,1),.5,np.float32)
    for j,F in((i-1,P),(i+1,N)):
        if 0<=j<count(s):
            b,zb,_,_=raw(s,j);q=rm(b,F[...,0],F[...,1],cv2.INTER_CUBIC);e=np.abs(cv2.blur(q,(5,5))-cv2.blur(a,(5,5))).max(2);k=.25*np.clip(1.5-e/.030,0,1)[...,None];acc+=q*k;w+=k
    c=np.clip(acc/w,0,1);np.savez(p+'.tmp.npz',c=(c*65535+.5).astype(np.uint16),z=z.astype(np.float32),P=P.astype(np.float16),N=N.astype(np.float16));os.replace(p+'.tmp.npz',p)
_c={}
def key(s,i):
    if (s,i) not in _c:
        while len(_c)>3:_c.pop(next(iter(_c)))
        d=np.load(f'{PD}/{s}_{i:03d}.npz');_c[s,i]=(d['c'].astype(np.float32)/65535,d['z'],d['P'].astype(np.float32),d['N'].astype(np.float32))
    return _c[s,i]
def movers(F):
    """typical motions of things that move on their own (up to 4), so fast parts are found even where the picture behind them stands still"""
    g=F[::12,::12].reshape(-1,2);m=np.median(g,0);g=g[np.hypot(*(g-m).T)>14]
    if len(g)<18:return []
    k=min(4,max(1,len(g)//40));_,_,c=cv2.kmeans(g.astype(np.float32),k,None,(3,12,.5),2,cv2.KMEANS_PP_CENTERS);return list(c)
def fixed(F,t,fx,fy,n=4):
    for _ in range(n):g=rm(F,fx,fy);fx,fy=-t*g[...,0],-t*g[...,1]
    g=rm(F,fx,fy);return fx,fy,np.hypot(fx+t*g[...,0],fy+t*g[...,1])
def solve(F,t,z):
    """where did the pixel that is at x now sit in the key? y = x - t*F(y). Several starting guesses; of those that settle, the nearest surface wins"""
    o=np.zeros((H,W),np.float32);fx,fy,r=fixed(F,t,o,o);C_=movers(F)
    if C_:
        zz=rm(z,fx,fy)
        for c in C_:
            x2,y2,r2=fixed(F,t,o-t*float(c[0]),o-t*float(c[1]),3);in_=(xx+x2>=0)&(xx+x2<=W-1)&(yy+y2>=0)&(yy+y2<=H-1);z2=rm(z,x2,y2);b=in_&(r2<1.)&((r>=1.)|(z2<zz*.985));fx=np.where(b,x2,fx);fy=np.where(b,y2,fy);r=np.where(b,r2,r);zz=np.where(b,z2,zz)
    return fx,fy,r
def between(s,i,t):
    if t<.004:c=key(s,i)[0];return c*.87+cv2.GaussianBlur(c,(3,3),.8)*.13,key(s,i)[1]       # in-betweens are a hair softer: match them
    a,za,_,Na=key(s,i);b,zb,Pb,_=key(s,i+1)
    ax,ay,ra=solve(Na,t,za);bx,by,rb=solve(Pb,1-t,zb);A,B=rm(a,ax,ay,cv2.INTER_CUBIC),rm(b,bx,by,cv2.INTER_CUBIC);zA,zB=rm(za,ax,ay),rm(zb,bx,by)
    out=lambda fx,fy:((xx+fx<0)|(xx+fx>W-1)|(yy+fy<0)|(yy+fy>H-1)).astype(np.float32)
    # a pixel is unreliable if the search did not settle, came from outside the picture, or sits behind what the other key shows
    ea=np.clip(ra/1.5-.4,0,1)+out(ax,ay);eb=np.clip(rb/1.5-.4,0,1)+out(bx,by)
    df=np.abs(cv2.blur(A,(3,3))-cv2.blur(B,(3,3))).max(2);dis=np.clip((df-.05)/.10,0,1)
    # consistency: follow A to key b and look whether key b agrees that it came from there
    ga=rm(Na,ax,ay);pb=rm(Pb,ax+ga[...,0],ay+ga[...,1]);ca=np.clip((np.hypot(ga[...,0]+pb[...,0],ga[...,1]+pb[...,1])-1.5)/4,0,1)
    gb=rm(Pb,bx,by);na=rm(Na,bx+gb[...,0],by+gb[...,1]);cb=np.clip((np.hypot(gb[...,0]+na[...,0],gb[...,1]+na[...,1])-1.5)/4,0,1)
    # ca high: A's surface is hidden in b -> visible only in a (disappearing) ; near surface wins where both disagree
    near=np.clip((zB-zA)/(.02*np.minimum(zA,zB)+1e-3),-1,1)        # >0: A nearer
    ea,eb=np.minimum(1,ea),np.minimum(1,eb);near=np.where(near>0,near*(1-ea),near*(1-eb));wa=(1-t)*np.exp(-8*ea+dis*2.4*near);wb=t*np.exp(-8*eb-dis*2.4*near)      # only a trusted surface may win by being nearer
    k=wa/(wa+wb+1e-9);k=cv2.blur(k,(5,5))[...,None];return A*k+B*(1-k),zA*k[...,0]+zB*(1-k[...,0])
DENSE=dict(S7=('S7x','S7y'),S4c=('S4cx','S4cy'))      # stretches with closer keys
def frame(s,t):
    if s in DENSE:
        for q in DENSE[s]:
            if os.path.exists(f'{KD}/{q}.json') and info(q)['times'][0]<=t+1e-4 and t<=info(q)['times'][-1]+1e-4 and os.path.exists(f'{PD}/{q}_{count(q)-1:03d}.npz'):s=q
    J=info(s);d=J['times'][1]-J['times'][0];u=min(len(J['times'])-1-1e-6,max(0,(t-J['times'][0])/d));i=int(u);f=u-i
    if f>.996:i,f=i+1,0.
    return between(s,i,f)
_j={}
def info(s):
    if s not in _j:_j[s]=json.load(open(f'{KD}/{s}.json'))
    return _j[s]
def point(s,name,t):
    J=info(s);T=J['times'];d=T[1]-T[0];u=min(len(T)-1-1e-6,max(0,(t-T[0])/d));i=int(u);f=u-i;p=J['pts'][name];return tuple((p[i][k]*(1-f)+p[i+1][k]*f)*(W,H,1)[k] for k in(0,1,2))
if __name__=='__main__':
    cv2.setNumThreads(2);import time
    if sys.argv[1]=='prep':
        # wait for keys to appear and prepare each one as soon as its neighbours exist
        for s in sys.argv[2:]:
            while not os.path.exists(f'{KD}/{s}.json'):time.sleep(5)
            n=count(s)
            for i in range(n):
                while not all(os.path.exists(f'{KD}/{s}_{j:03d}.exr') for j in range(max(0,i-1),min(n,i+2))):time.sleep(5)
                prep(s,i)
            print(time.strftime('%H:%M:%S'),'prepared',s,n,flush=True)
        print('PREPDONE',flush=True)
