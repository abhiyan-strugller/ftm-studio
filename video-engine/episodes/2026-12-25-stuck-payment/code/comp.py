"""Stills -> moving pictures: slow depth moves, lamps that blink, flip to red and come back in stages, falling drops, a phone that lights up; cuts are a sheet torn off upwards; words on top.
python comp.py <from> <to> <out.mp4>   |   python comp.py stills <dir> <frame> ..."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import subprocess,math,numpy as np,cv2,overlay as O
cv2.setNumThreads(1);FR=O.FR;S=HERE+'/../frames/s/';X=8;W,H=1080,1920;src=O.b_
# zoom from, zoom to, sideways parallax px, up-down parallax px, roll degrees, brightness, extra depth push, centre x, centre y (0..1)
CAM=dict(A=(1.03,1.11,40,-10,.3,1.02,.04,.45,.29),B=(1.13,1.03,-17,0,-.6,1.08,-.012,.5,.5),C=(1.03,1.09,34,-8,.0,.98,.03,.5,.55),D=(1.10,1.04,-42,0,.3,1.02,-.02,.5,.5),K=(1.03,1.10,16,4,.5,1.10,.012,.5,.5),S=(1.20,1.33,14,5,.6,1.05,.012,.66,.42),H=(1.11,1.03,-36,10,-.4,1.02,-.03,.5,.5),P=(1.30,1.20,-34,0,-.6,1.04,-.02,.42,.42),E=(1.03,1.09,30,-12,.4,1.0,.03,.5,.52),Q=(1.24,1.14,-36,8,.3,.98,-.03,.52,.60),R=(1.22,1.11,-16,-4,-.6,1.12,-.010,.40,.42),F=(1.11,1.17,24,6,.4,1.10,.02,.52,1.0),G=(1.11,1.03,-36,8,-.3,1.02,-.03,.5,.5))
CUT=[(s,int(round(a*30)),int(round(b*30))) for s,a,b in O.CUT];CUT[-1]=(CUT[-1][0],CUT[-1][1],FR);_im={};NAMES=[c[0] for c in CUT]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def still(s):
    s=src(s)
    if s not in _im:
        a=cv2.imread(S+s+'.png',-1);d=cv2.imread(S+s+'_depth.png',0)
        if a is None:a=cv2.imread(HERE+f'/../frames/t/{s}.png',-1)
        if d is None:d=np.full((480,270),90,np.uint8)
        if s=='C':d=cv2.GaussianBlur(cv2.dilate(d,np.ones((61,61),np.uint8)),(0,0),16)      # the thin drop moves with the tap, no shear at its edge
        else:d=cv2.dilate(d,np.ones((9,9),np.uint8))
        if a.dtype==np.uint8:a=a.astype(np.uint16)*257
        a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4) if a.shape[1]!=W else a;_im[s]=(a,cv2.GaussianBlur(cv2.resize(d,(W,H)),(0,0),13).astype(np.float32)/255)
    return _im[s]
def par(s,fr):
    i=NAMES.index(s);a,b=CUT[i][1],CUT[i][2];u=(fr-(a-X))/max(1,(b+X)-(a-X))
    if s=='A':u=fr/(b+X)
    if s=='Z':return 0.
    v=min(1,max(0,u));return .80*v+.20*(v*v*(3-2*v))
def geom(s,e):z0,z1,sx,sy,ro,br,dp,cx,cy=CAM['A' if s=='Z' else s];return z0+(z1-z0)*e,dp*(e-.5),sx*(e-.5),sy*(e-.5),math.radians(ro*(e-.5)*2),cx*W,cy*H
def dropk(t):p=(t*.8)%1;return .82+.22*p**.7,p          # the hanging drop grows, lets go, grows again
def view(s,fr):
    a,d=still(s);z,dp,sx,sy,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));c,q=math.cos(r),math.sin(r);X_=xx-cx;Y_=yy-cy;mx=cx+(c*X_+q*Y_)/zz+sx*(d-.5)*2;my=cy+(-q*X_+c*Y_)/zz+sy*(d-.5)*2
    if src(s)=='C':
        k,_=dropk(fr/30);px,py=O.P_('C','drop');px*=W;y0=py*H-44;m=np.clip((130-np.abs(mx-px))/50,0,1)*np.clip((my-y0)/14,0,1)*np.clip((y0+190-my)/70,0,1);my=my+m*((y0+(my-y0)/k)-my)
    return cv2.remap(a,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def track(s,fr,x,y):
    d=still(s)[1][min(H-1,max(0,int(y*H))),min(W-1,max(0,int(x*W)))];z,dp,sx,sy,r,cx,cy=geom(s,par(s,fr));zz=z*(1+dp*(d-.5));X_=(x*W-sx*(d-.5)*2-cx)*zz;Y_=(y*H-sy*(d-.5)*2-cy)*zz;c,q=math.cos(r),math.sin(r);return cx+c*X_-q*Y_,cy+q*X_+c*Y_
VG=(1-.20*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.45,0,1)**1.5)[...,None]
LOW=(1-.24*np.clip((yy-1180)/300,0,1)**1.3-.10*np.clip((330-yy)/330,0,1))[...,None]
rg=np.random.default_rng(12);GRN=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(6)]
LAMPC=dict(r=np.array([.03,.05,1.],np.float32),a=np.array([.02,.42,1.],np.float32),g=np.array([.28,.95,.12],np.float32))
def add_glow(im,x,y,col,a,s):
    r=int(s*3);x0,x1,y0,y1=int(max(0,x-r)),int(min(W,x+r)),int(max(0,y-r)),int(min(H,y+r))
    if x1>x0 and y1>y0:im[y0:y1,x0:x1]+=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*s*s))[...,None]*a*col
def lampmask(P0,P1,sp=.0137,w=.0082,h=.0030,grow=1.10):
    d=P1-P0;L=np.hypot(*d)/(3*sp);u=d/np.hypot(*d);n=np.array([-u[1],u[0]]);return L,u,n
def rack(s,fr,im,T):
    """dead ports: green until the attack, then red in a sweep, then uneasy blinking"""
    base=src(s);t0=O.word('l2a','hit')-.05;K=[k for k in O.PT[base] if k[0]=='d' and k[1].isdigit()];m=np.zeros((H//2,W//2),np.float32);b=np.zeros((H//2,W//2),np.float32)
    for k in K:
        x,y=O.PT[base][k]
        if not(-.05<x<1.05 and -.05<y<1.05):continue
        X_,Y_=track(s,fr,x,y);i=int(k.split('_')[1]);j=int(k[1]);r=15 if base=='B' else 21;red=s!='B' or T>t0+(i*.018+j*.05)
        if not red:cv2.circle(m,(int(X_*8),int(Y_*8)),int(r*8),1.,-1,cv2.LINE_AA,4)
        else:
            ph=(i*2.399+j*1.7+(k[-1]=='1')*.9);bl=.5+.5*math.sin(T*(5.2 if (i+j)%3 else 7.4)+ph);cv2.circle(b,(int(X_*8),int(Y_*8)),int(r*8),float(bl),-1,cv2.LINE_AA,4)
    R_,G_,B_=im[...,2],im[...,1],im[...,0];gate=np.clip((R_-np.maximum(G_,B_*1.02)-.035)*9,0,1)*np.clip((R_-.10)*8,0,1);gate=cv2.GaussianBlur(cv2.dilate(gate,np.ones((3,3),np.uint8)),(0,0),1.3)      # only light that is really red, not a cable in front of a lamp
    if m.max()>0:q=(np.clip(cv2.resize(cv2.GaussianBlur(m,(0,0),3),(W,H))*1.25,0,1)*gate)[...,None];sw=im[...,[0,2,1]]*np.array([1.,.96,.75],np.float32);im=im*(1-q)+sw*q
    if b.max()>0:
        q=(cv2.resize(cv2.GaussianBlur(b,(0,0),3),(W,H))*gate)[...,None];im=im*(1-.55*q)
    return im
def lamps(s,fr,im,T):
    P=[np.array(track(s,fr,*O.P_(src(s),f'l{i}'))) for i in range(4)];L,u,n=lampmask(P[0],P[3])
    if src(s)=='A':
        for i in range(4):
            g=.62+.38*(math.sin(T*6.2831*1.1-i*.55)>-.35);g=.5+.5*math.sin(T*6.2831*1.05-i*.6);g=g*g*(3-2*g);add_glow(im,*P[i],LAMPC['r'],.16+.34*g,44);add_glow(im,*P[i],LAMPC['r'],.05+.12*g,130);
            q=np.zeros((H//2,W//2),np.float32)
        return im
    L0=im.max(2);W_=O.word;ev=[W_('l3b','coming'),W_('l3b','stages'),W_('l3b','weekend'),1e9]
    for i in range(4):
        on=O.smooth((T-ev[i])/.22);c=P[i];a,b=u*L*.0082/2*1.45,n*L*.0030*.86;poly=np.array([c-a-b,c+a-b,c+a+b,c-a+b]);x0,y0=np.maximum(0,(poly.min(0)-14).astype(int));x1,y1=np.minimum([W,H],(poly.max(0)+15).astype(int))
        if x1<=x0 or y1<=y0:continue
        m=np.zeros((y1-y0,x1-x0),np.float32);cv2.fillPoly(m,[((poly-[x0,y0])*16).astype(np.int32)],1.,cv2.LINE_AA,4);y_=L0[y0:y1,x0:x1];m=cv2.GaussianBlur(cv2.dilate(m*np.clip((y_-.17)*7,0,1),np.ones((3,3),np.uint8)),(0,0),1.5)[...,None]      # only the lamp body itself
        bl=.5+.5*math.sin(T*6.2831*.9+i*.8);bl=bl*bl*(3-2*bl);colr=LAMPC['a' if i==2 else 'g'];C1,g1=LAMPC['r'],.45+.55*bl;C2,g2=colr,.92+.08*math.sin(T*3+i) if i!=2 else .60+.40*math.sin(T*4.)**2
        col=C1*(1-on)+C2*on;g=g1*(1-on)+g2*on;reg=im[y0:y1,x0:x1];core=col*.80+.30;im[y0:y1,x0:x1]=reg*(1-m)+m*(reg*col*.5+core*g*.85);add_glow(im,*c,col,.30*g,40);add_glow(im,*c,col,.11*g,120)
    return im
def picture(s,fr):
    T=(fr-FR if s=='Z' else fr)/30;b=src(s);im=view(s,fr).astype(np.float32)/65535;br=CAM['A' if s=='Z' else s][5]
    if s=='Z':T=0.
    if b in 'BK':im=rack(s,fr,im,T)
    if b in 'AH':im=lamps(s,fr,im,T)
    if b=='C':
        k,p=dropk(fr/30);x,y=track(s,fr,*O.P_('C','drop'));z=geom(s,par(s,fr))[0];t=p/.8          # just after it lets go: a drop falls, a few frames long
        if t<.17:
            y1=y+4.9*t*t*7300*z;y0=y+4.9*max(0,t-.016)**2*7300*z;L=max(20,(y1-y0)/2+20)*z;q=np.exp(-(((xx-x)/(17*z))**2+((yy-(y0+y1)/2)/L)**2)**2)[...,None];h=np.exp(-(((xx-x+6*z)/(5*z))**2+((yy-(y0+y1)/2+6)/(L*.7))**2))[...,None];im=im*(1-.30*q*np.clip((yy-y+8)/16,0,1)[...,None])+.42*h*np.clip((yy-y+8)/16,0,1)[...,None]
    if b in 'DEGCP':u=.5+.5*np.sin(xx*.0030+yy*.0017+T*.62);im=im*(1-.085*u[...,None]);
    if b=='F':
        t0=O.word('l6b','text')-.12;v=T-t0;g=.10+.05*math.sin(T*1.4)
        if v>0:g=(1.0 if v<.12 else math.exp(-(v-.12)*.55)*.9+.10)*min(1,v/.08)
        x,y=track(s,fr,*O.P_('F','edge'));col=np.array([1.,.92,.72],np.float32);l=im.max(2,keepdims=True);q=np.clip((l-.55)/.4,0,1)*np.exp(-(((xx-x)/520)**2+((yy-y+40)/260)**2))[...,None];im=im*(1-q*.42*(1-g));add_glow(im,x+10,y-20,col*np.array([1.,.95,.90],np.float32),.17*g,190)
    return im*br*LOW
TH=np.abs(((np.arange(W)/46.)%1)-.5)*2;TH=(TH*30+6*np.sin(np.arange(W)*.021)+4*np.sin(np.arange(W)*.083)).astype(np.float32)[None,:]
FIB=cv2.GaussianBlur(np.random.default_rng(5).standard_normal((H,W)).astype(np.float32),(0,0),1.2)
def tear(o,n,p):
    """the old picture is a sheet: it is torn off upwards, a white paper edge runs through, the next one lies below"""
    f=lambda q:q*q*(3-2*q);e=f(p);off=(H+190)*e;v=(H+190)*(f(min(1,p+.03))-f(max(0,p-.03)));k=max(1,int(v*.35))|1;i=int(round(off));q=np.empty_like(o);q[:max(0,H-i)]=o[min(H,i):];q[max(0,H-i):]=.93;q=cv2.blur(q,(1,k)) if k>2 else q
    d=(yy+off-(H+34))-TH;soft=1.2+k*.06;a=np.clip(.5-d/(2*soft),0,1)[...,None];rim=np.clip(.5+(d+44+10*np.sin(xx*.013))/(2*soft+3),0,1)[...,None];pc=(np.array([.90,.93,.93],np.float32)*(1+.030*FIB[...,None]));q=q*(1-rim)+pc*rim;sh=np.exp(-np.clip(d,0,None)/46)[...,None];return n*(1-.62*sh)*(1-a)+q*a
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.74)/.26,0,1);hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),4)*np.array([.12,.12,.13],np.float32)+cv2.GaussianBlur(hi,(0,0),18)*np.array([.08,.08,.09],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1)*.5)
    im=im+.24*(im*im*(3-2*im)-im);g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.08;im=im+(1-g)**4*np.array([.010,.014,-.003],np.float32)+g*g*(1-g)*np.array([-.045,.004,.030],np.float32);im=im*VG      # evergreen in the shadows, cream in the lights
    q=GRN[fr%6];o=(fr*37)%60;p=(fr*53)%60;return im+(q[p:p+H,o:o+W,None])*(.011*(1-.5*g))
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a0,b0=CUT[i];j=None
    if i and fr<a0+X:j=i-1
    if i+1<len(CUT) and fr>=b0-X:j=i+1
    if j is None:im=picture(sc,fr)
    else:
        o,n=(j,i) if j<i else (i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=tear(picture(CUT[o][0],fr),picture(CUT[n][0],fr),p)
    im=finish(im,fr);P=[track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];ov=O.draw(fr,sc,P).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,95])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
