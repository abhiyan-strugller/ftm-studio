"""In-between frames + light, glow, grade, words. python comp.py <from> <to> <out.mp4> | stills <dir> <frame>..."""
import sys,os,math,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,interp as I,overlay as O;from overlay import Z,B,w_,s_
cv2.setNumThreads(1);W,H=1080,1920;FR=O.FR;X=4;yy,xx=I.yy,I.xx;CUT=[(k,*Z.SHOT[k]) for k in Z.IDS]
VG=(1-.34*np.clip(np.hypot((xx-540)/820,(yy-960)/1350)-.40,0,1)**1.4)[...,None].astype(np.float32);LOW=(1-.22*np.clip((yy-1230)/260,0,1)**1.3)[...,None].astype(np.float32)
rg=np.random.default_rng(7);GR=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(5)]
def clear(s,t):return I.point(s,'x',t)
def fx(s,im,z,t):
    if s in('S1','S5a'):                             # keep the far gold yellow, not brown
        R_,G_=im[...,2],im[...,1];m=np.clip((G_/(R_+1e-3)-.30)/.12,0,1)*np.clip((R_-im[...,0])*4,0,1);im=im.copy();im[...,1]=G_+.13*m*(R_-G_);im=im*(1+.16*m)[...,None]
    if s=='S1':                                    # a red lamp turns: its beam runs over the steel, weaker over the gold
        u=(t*.62+.02)%1.;cx=(u*1.9-.45)*W;band=np.exp(-((xx+.22*(yy-900)-cx)/190)**2);near=np.clip((3.9-z)/.6,0,1)*(1-sm_(t,2.6,3.6));l=im.max(2);a=(band*(.95*near+.10)*(.10+l))[...,None];im=im+a*np.array([.03,.05,1.],np.float32)
        k=(np.clip((im.min(2)-.30)/.25,0,1)*(yy<330)*(z<4.2)*(1-sm_(t,1.6,2.2)))[...,None] if t<2.2 else 0;im=im*(1+1.25*k)+k*np.array([.04,.07,.30],np.float32)
    if s=='S2a':
        q=np.float32([I.point(s,k,t)[:2] for k in('q3','q2','q1','q0')]);v=27.4*O.smooth((t-w_('l3a','weighs'))/.9) if t>w_('l3a','weighs') else 0;L=O.lcd(f"{v:.1f} lb");M=cv2.getPerspectiveTransform(np.float32([[0,0],[712,0],[712,136],[0,136]]),q);w=cv2.warpPerspective(L,M,(W,H),flags=cv2.INTER_AREA);m=cv2.GaussianBlur(cv2.warpPerspective(np.ones((136,712),np.float32),M,(W,H)),(0,0),1.)[...,None];g=cv2.resize(cv2.GaussianBlur(cv2.resize(w,(270,480),interpolation=3),(0,0),6),(W,H));im=im*(1-m)+w*m+g*.35
    if s=='S3':h=np.clip((z-34)/60,0,1)[...,None]*.35*(z<900)[...,None];im=im*(1-h)+h*np.array([.20,.13,.08],np.float32)
    if s in('S4b','S4c'):pass
    if s=='S5b':
        x,y,_=I.point(s,'bulb',t);tb=w_('l9b','light')-.10;f=1.
        if t>tb:f=1+.55*math.sin((t-tb)*34)*math.exp(-(t-tb)*2.2)+.25*sm_(t,tb,tb+.5)
        r=np.hypot(xx-x,yy-y+24);g=(np.exp(-r/90)*.40+np.exp(-r/300)*.17)[...,None]*f;im=im+g*np.array([.32,.62,1.],np.float32);im=im*(1+(.16*(f-1)*np.exp(-r/420))[...,None])
    return im
def sm_(t,a,b):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def shot(s,fr):t=fr/30;im,z=I.frame(s,t);im=fx(s,np.clip(im,0,1),z,t);return im
def finish(im,fr):
    s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True);hi=s*np.clip((l-.66)/.34,0,1)
    hl=cv2.resize(cv2.GaussianBlur(hi,(0,0),3)*.16+cv2.GaussianBlur(hi,(0,0),16)*np.array([.10,.13,.17],np.float32),(W,H));im=1-(1-np.clip(im,0,1))*(1-np.clip(hl,0,1))
    bl=cv2.GaussianBlur(im,(0,0),1.3);im=np.clip(im+.28*(im-bl),0,1);g=(im@np.array([.114,.587,.299],np.float32))[...,None];im=g+(im-g)*1.10;im=im+(1-g)**5*np.array([.016,.006,-.004],np.float32);im=im*VG*LOW
    q=GR[fr%5];o=(fr*37)%60;p=(fr*53)%60;return im+q[p:p+H,o:o+W,None]*(.010*(1-.5*g))
def zoom(im,k):M=np.float32([[k,0,540*(1-k)],[0,k,960*(1-k)]]);return cv2.warpAffine(im,M,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
def frame(fr):
    i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a,b=CUT[i];j=None
    if i and fr<a+X:j=i-1
    if i+1<len(CUT) and fr>=b-X:j=i+1
    if j is None:im=shot(sc,fr)
    else:
        o,n=min(i,j),max(i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);e=p*p*(3-2*p);im=zoom(shot(CUT[o][0],fr),1+.10*p*p)*(1-e)+zoom(shot(CUT[n][0],fr),1+.08*(1-p)**2)*e;im=im*(1+.22*math.sin(math.pi*p))
    im=finish(im,fr);ov=O.draw(fr/30,sc,I.point).astype(np.float32)/255;im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='stills':
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,94])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();p.wait();print('part',a,b,p.returncode)
