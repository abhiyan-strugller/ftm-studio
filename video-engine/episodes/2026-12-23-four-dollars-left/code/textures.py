"""Height and print maps drawn in code. Invented coin faces: a wheat ear and a wave, no words, no numbers, no real currency."""
import numpy as np,cv2,cairocffi as C,math,random,sys,os
O=sys.argv[1] if len(sys.argv)>1 else 'frames/tex';os.makedirs(O,exist_ok=True)
def ctx(w,h,bg=0):s=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(s);c.set_source_rgb(bg,bg,bg);c.paint();return s,c
def arr(s,w,h):s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,0].astype(np.float32)/255
def coin(k):
    N=1200;s,c=ctx(N,N);c.translate(N/2,N/2);c.scale(N/2,N/2);R=random.Random(k)
    c.set_source_rgb(.45,.45,.45)
    for i in range(72):
        a=i/72*2*math.pi;c.arc(.865*math.cos(a),.865*math.sin(a),.014,0,7);c.fill()
    if k%2==0:    # wheat ear
        c.set_line_cap(1);c.set_source_rgb(.8,.8,.8);c.set_line_width(.03);c.move_to(-.05,.72);c.curve_to(.02,.3,-.04,-.1,.03,-.62);c.stroke()
        for i in range(11):
            for sd in(-1,1):
                y=.30-i*.088;x=sd*.088*(1-.035*i);c.save();c.translate(x,y);c.rotate(sd*.62);c.scale(.030,.066);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(.95,.95,.95);c.fill()
        for sd in(-1,1):
            c.set_source_rgb(.7,.7,.7);c.move_to(0,.55);c.curve_to(sd*.25,.5,sd*.5,.25,sd*.52,-.12);c.curve_to(sd*.38,.15,sd*.2,.35,0,.6);c.fill()
    else:         # sun over water
        c.set_source_rgb(.9,.9,.9);c.arc(0,-.12,.23,0,7);c.fill();c.set_line_cap(1)
        for i in range(17):
            a=math.pi+i/16*math.pi;c.set_line_width(.028);c.move_to(.31*math.cos(a),-.12+.31*math.sin(a));c.line_to((.44+.06*(i%2))*math.cos(a),-.12+(.44+.06*(i%2))*math.sin(a));c.stroke()
        for j in range(4):
            c.set_line_width(.045);y=.22+j*.13;w=math.sqrt(max(0,.72**2-y*y));c.move_to(-w,y);n=5
            for i in range(n):x0=-w+2*w*i/n;d=2*w/n;c.curve_to(x0+d*.3,y-.075,x0+d*.7,y+.075,x0+d,y)
            c.stroke()
    a=arr(s,N,N);yy,xx=np.mgrid[0:N,0:N];r=np.hypot(xx-N/2,yy-N/2)/(N/2)
    d=cv2.distanceTransform((a>.3).astype(np.uint8),cv2.DIST_L2,5);rel=np.clip(d/26,0,1)**.6*(a>.3)          # rounded relief
    rel=cv2.GaussianBlur(rel.astype(np.float32),(0,0),3.2);rim=1/(1+np.exp(-(r-.93)/.006));h=.55*rel+.9*rim
    q=np.random.default_rng(k);sc=np.zeros((N,N),np.float32)
    for _ in range(170):
        x,y=q.uniform(0,N,2);a_=q.uniform(0,math.pi);L=q.exponential(90);cv2.line(sc,(int(x),int(y)),(int(x+L*math.cos(a_)),int(y+L*math.sin(a_))),float(q.uniform(.2,1)),1,cv2.LINE_AA)
    for _ in range(26):
        x,y=q.uniform(0,N,2);cv2.circle(sc,(int(x),int(y)),int(q.uniform(2,8)),float(q.uniform(.3,1)),-1,cv2.LINE_AA)
    h=h-.035*cv2.GaussianBlur(sc,(0,0),1.0);cv2.imwrite(f'{O}/coin{k}.png',(np.clip(h/1.5+.05,0,1)*65535).astype(np.uint16))
def receipt():
    """thermal print that never forms letters: short soft strokes in rows, faded, plus a stripe pattern"""
    W,H=1200,5200;s,c=ctx(W,H,1);R=random.Random(5);y=220
    def row(y,x0,x1,h,g):
        x=x0
        while x<x1:
            n=R.randint(2,9)
            for _ in range(n):
                if x>=x1:break
                c.set_source_rgb(g,g,g);c.set_line_width(R.uniform(3.4,5));k=R.randint(0,5);w=h*.52
                if k in(0,1):c.move_to(x+3,y);c.line_to(x+3,y-h)
                if k in(1,2,3):c.move_to(x,y-h*R.choice((0,.5,1)));c.line_to(x+w,y-h*R.choice((0,.5,1)))
                if k in(3,4,5):c.arc(x+w/2,y-h/2,h*.3,R.uniform(0,6),R.uniform(6,12))
                c.stroke();x+=w+7
            x+=h*.6
    for y in range(260,4700,62):
        if R.random()<.12:continue
        g=.16+.10*math.sin(y/170)+R.uniform(-.04,.04)
        row(y,90,90+R.randint(330,700),34,g);row(y,930,1110,34,g)
    a=arr(s,W,H);a=cv2.GaussianBlur(a,(0,0),2.2);cv2.imwrite(f'{O}/receipt.png',(a*255).astype(np.uint8))
for k in range(4):coin(k)
receipt()
