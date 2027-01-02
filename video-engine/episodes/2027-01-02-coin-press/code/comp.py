"""Pictures + haze + focus + drawn light + words. python comp.py <from> <to> <out.mp4> | stills <dir> <frame>... | test <dir> <shot:frame>... (single test pictures, KEYS=test)"""
import sys,os,math,subprocess;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,cv2,interp as I,draw as D,overlay as O;from film import B,E,w_,s_,e_,sm;Z=I.Z
cv2.setNumThreads(1);W,H=1080,1920;FR=Z.FR;yy,xx=I.yy,I.xx;CUT=[(k,*Z.SHOT[k]) for k in Z.IDS]
VG=(1-.34*np.clip(np.hypot((xx-540)/820,(yy-940)/1350)-.40,0,1)**1.4)[...,None].astype(np.float32)
rg=np.random.default_rng(7);GR=[cv2.GaussianBlur(rg.standard_normal((1984,1144)).astype(np.float32),(0,0),.6) for _ in range(5)]
def lens(s,t,im,z):
    """shallow focus from the depth picture; sharp things do not smear into the blur"""
    q=Z.focus(s,t,I.point)
    if q is None:return im
    zf,K=q;c=cv2.GaussianBlur(np.clip(K*np.abs(zf/np.maximum(z,.2)-1)-.9,0,12),(0,0),2.2);out=im
    for sg,lo,hi,f in((1.7,.2,1.8,1),(3.6,1.8,4.2,2),(7.,4.2,9.,4)):
        if c.max()<lo:break
        w=np.clip((c-lo*.6)/(hi-lo*.6),.002,1);a=im*w[...,None];q=lambda x:cv2.GaussianBlur(cv2.resize(x,(W//f,H//f),interpolation=cv2.INTER_AREA) if f>1 else x,(0,0),sg/f);n,d=q(a),q(w)
        if f>1:n,d=(cv2.resize(x,(W,H),interpolation=cv2.INTER_LINEAR) for x in(n,d))
        k=np.clip((c-lo)/(hi-lo),0,1)[...,None];out=out*(1-k)+(n/d[...,None])*k
    return out
def haze(s,t,im,z):
    """distance melts into coloured air; just above the ground's edge the sky glows in the same colour"""
    if s not in Z.HAZE:return im
    col,z0,th=Z.HAZE[s];c,R,f=I.camera(s,t);hy=960-f*R[2,2]/max(R[2,1],1e-3);k=Z.AIR(s,t) if hasattr(Z,'AIR') else 1.;sky=z>50;h=np.where(sky,.62*np.exp(-np.maximum(0,hy-yy)/300.),(1-np.exp(-np.maximum(0,z-z0)/th))*.92);h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.0)[...,None]*k;return im*(1-h*.85)+np.array(col,np.float32)*h
def shot(s,t,single=None):
    if s in D.PURE:return D.PURE[s](t)
    if single is None:im,z=D.real(t) if s=='S1b' else I.frame(s,t)
    else:im,z=single
    im=haze(s,t,np.clip(im,0,1),z);im=np.clip(lens(s,t,im,z),0,1);im=np.clip(D.fx(s,im,z,t),0,1)
    return im
def finish(im,fr):
    g=(im@I.LU)[...,None];im=im*(1+(np.array([1.06,1.00,1.00],np.float32)-1)*g**.8)+(1-g)**5*np.array([.022,.006,.009],np.float32);im=im*VG;q=GR[fr%5];o=(fr*37)%60;p=(fr*53)%60;return im+q[p:p+H,o:o+W,None]*(.010*(1-.5*g))
def whip(a,b,p):
    """the old picture is pushed down and out by the new one; its blur is as long as its step"""
    e=lambda q:(lambda x:x*x*x*(x*(6*x-15)+10))(min(1,max(0,q)));h=e(p)*H;L=max(1,int(abs(e(p+.06)-e(p-.06))*H*.8));S=np.vstack([b,a]);k=int(round(H-h));o=k-max(0,k-L);S=S[max(0,k-L):min(2*H,k+H+L)];S=cv2.blur(S,(1,2*(L//2)+1),borderType=cv2.BORDER_REPLICATE) if L>2 else S;return S[o:o+H]
def zoom(im,k):M=np.float32([[k,0,540*(1-k)],[0,k,960*(1-k)]]);return cv2.warpAffine(im,M,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
def words(im,t,sc):ov=O.draw(t,sc,I.point);im=im*(1-ov[...,3:])+ov[...,:3];return (np.clip(im,0,1)*255+.5).astype(np.uint8)
def frame(fr):
    t=fr/30;i=max(k for k,s in enumerate(CUT) if s[1]<=fr);sc,a,b=CUT[i];j=None;X=0
    if i and fr<a+Z.XF.get(sc,0):j=i-1;X=Z.XF[sc]
    if i+1<len(CUT) and fr>=b-Z.XF.get(CUT[i+1][0],0):j=i+1;X=Z.XF[CUT[i+1][0]]
    if j is None:im=shot(sc,t)
    else:
        o,n=min(i,j),max(i,j);p=(fr-(CUT[n][1]-X)+.5)/(2*X);im=whip(shot(CUT[o][0],t),shot(CUT[n][0],t),p)
    return words(finish(np.clip(im,0,1),fr),t,sc)
def test(k,fr):
    """one rough picture, but through everything the film goes through"""
    if k in D.PURE:return words(finish(shot(k,fr/30),fr),fr/30,k)
    r,z,v=I.K.load(f'{I.KD}/{k}_{fr:04d}.exr');im=I.look(r,Z.EXPO.get(k,1.12)).astype(np.float32);z=cv2.resize(np.minimum(z,1e4),(W,H),interpolation=cv2.INTER_NEAREST);z=np.where(z>9e3,60,z).astype(np.float32);return words(finish(np.clip(shot(k,fr/30,(im,z)),0,1),fr),fr/30,k)
if __name__=='__main__':
    if sys.argv[1] in('stills','test'):
        os.makedirs(sys.argv[2],exist_ok=True)
        for x in sys.argv[3:]:
            if sys.argv[1]=='test':k,q=x.split(':');cv2.imwrite(f'{sys.argv[2]}/{k}_{int(q):04d}.jpg',test(k,int(q)),[1,93])
            else:cv2.imwrite(f'{sys.argv[2]}/{int(x):04d}.jpg',frame(int(x)),[1,94])
    else:
        a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','8','-pix_fmt','yuv420p','-threads','1',out],stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).tobytes())
        p.stdin.close();sys.exit(p.wait())
