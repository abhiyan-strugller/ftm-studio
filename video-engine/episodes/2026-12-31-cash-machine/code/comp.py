"""In-between frames + focus, light effects, words. python comp.py <from> <to> <out.mp4> | stills <dir> <frame>..."""
import sys,os,math,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,interp as I,overlay as O;from overlay import Z,B,E,w_,s_,sm
cv2.setNumThreads(1);W,H=1080,1920;FR=O.FR;X=4;yy,xx=I.yy,I.xx;CUT=[(k,*Z.SHOT[k]) for k in Z.IDS]
VG=(1-.30*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.42,0,1)**1.4)[...,None].astype(np.float32)
rg=np.random.default_rng(7);GR=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(5)]
def lens(s,t,im,z):
    """shallow focus from the depth picture; sharp things do not smear into the blur"""
    zf,K=Z.focus(s,t,I.point);c=cv2.GaussianBlur(np.clip(K*np.abs(zf/np.maximum(z,.2)-1)-.9,0,11),(0,0),2.2);out=im
    for sg,lo,hi,f in((1.7,.2,1.8,1),(3.6,1.8,4.2,2),(7.,4.2,9.,4)):
        if c.max()<lo:break
        w=np.clip((c-lo*.6)/(hi-lo*.6),.002,1);a=im*w[...,None];q=lambda x:cv2.GaussianBlur(cv2.resize(x,(W//f,H//f),interpolation=cv2.INTER_AREA) if f>1 else x,(0,0),sg/f);n,d=q(a),q(w)
        if f>1:n,d=(cv2.resize(x,(W,H),interpolation=cv2.INTER_LINEAR) for x in(n,d))
        k=np.clip((c-lo)/(hi-lo),0,1)[...,None];out=out*(1-k)+(n/d[...,None])*k
    return out
def spot(im,x,y,r,col,a):
    d=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r));return 1-(1-im)*(1-np.clip(d[...,None]*a*np.array(col,np.float32),0,1))
def fx(s,im,z,t):
    if s=='S1':                                        # red warning lamp turns until the doors are open
        a=(1-sm(t,.8,1.7));u=(t*1.15+.12)%1.;cx=(u*1.9-.45)*W
        if a>0:band=np.exp(-((xx+.22*(yy-900)-cx)/230)**2);l=im.max(2);im=np.clip(im+(band*a*(.10+.95*l))[...,None]*np.array([.04,.05,1.],np.float32),0,1)
    if s=='S1b':                                       # one line of light runs down over both notes
        a=sm(t,Z.SC[0]-.12,Z.SC[0]+.05)*(1-sm(t,Z.SC[1]-.05,Z.SC[1]+.12))
        if a>0:
            (x0,y0,_),(x1,y1,_)=I.point(s,'barl',t),I.point(s,'barr',t);d=yy-(y0+(y1-y0)*(xx-x0)/(x1-x0));l=im.max(2);c=np.array([1.,.86,.12],np.float32)
            im=1-(1-im)*(1-np.clip((np.exp(-(d/85)**2)*(.10+.60*l)*a)[...,None]*c,0,1));im=1-(1-im)*(1-np.clip((np.exp(-(d/24)**2)*.55*a)[...,None]*c,0,1));im=1-(1-im)*(1-np.clip((np.exp(-(d/6.5)**4)*a)[...,None]*np.array([1.,.98,.86],np.float32),0,1))
    if s=='S9':
        for k in range(5):
            q=t-(Z.C0+.6*k)
            if 0<=q<.42:x,y,_=I.point(s,'eye',t);im=spot(im,x-330,y+40,250,(.42,1.,.30),.50*(1-q/.42)**1.6)
    if s=='S6b':g=Z.gap6(Z.source(s,t)[1]);x,y,_=I.point(s,'sens',t);im=spot(im,x,y,150,(1.,.85,.10),.34*g)
    if s=='S8':
        q=t-s_('l8');a=.16*(.5+.5*math.cos(q*9.4))*(1-sm(t,w_('l8','box'),w_('l8','never')))*(q>0);im=np.clip(im*(1+a*np.array([-.3,-.3,.8],np.float32)),0,1)
    if s=='S18':
        x,y,_=I.point(s,'chip',t);q=(t-B['S18']-.5)%1.15;im=spot(im,x,y,190+260*q,(1.,.80,.15),.42*math.exp(-q*3.2)*(t>B['S18']+.5))
    if s=='S14':l=(im@I.LU)[...,None];im=np.clip(l+(im-l)*.72,0,1)*np.array([1.06,.98,.95],np.float32)
    return im
def shot(s,fr):
    t=fr/30
    im,z=I.frame(s,t)
    if s=='S9':                                          # shutter blur along the motion while the notes run at full speed
        q=.40*sm(t,Z.C0-.6,Z.C0-.1)/1.5
        if q>.02:F=I.flow(s,t)*q*I.count(s)/18;im=sum(I.rm(im,F[...,0]*u,F[...,1]*u) for u in(-.5,-.3,-.1,.1,.3,.5))/6
    im,z=I.moved(s,t,np.clip(im,0,1),z);return fx(s,np.clip(lens(s,t,im,z),0,1),z,t)
def finish(im,fr):
    g=(im@I.LU)[...,None];im=im+(1-g)**5*np.array([.014,.006,-.002],np.float32);im=im*VG;q=GR[fr%5];o=(fr*37)%60;p=(fr*53)%60;return im+q[p:p+H,o:o+W,None]*(.009*(1-.5*g))
def zoom(im,k):M=np.float32([[k,0,540*(1-k)],[0,k,960*(1-k)]]);return cv2.warpAffine(im,M,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a,b=CUT[i];j=None
    if i and fr<a+X:j=i-1
    if i+1<len(CUT) and fr>=b-X:j=i+1
    if j is None:im=shot(sc,fr)
    else:
        o,n=min(i,j),max(i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);e=p*p*(3-2*p);im=zoom(shot(CUT[o][0],fr),1+.12*p*p)*(1-e)+zoom(shot(CUT[n][0],fr),1+.10*(1-p)**2)*e;im=im*(1+.16*math.sin(math.pi*p))
    im=finish(np.clip(im,0,1),fr);ov=O.draw(fr/30,sc,I.point).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,94])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
