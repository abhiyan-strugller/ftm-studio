"""Print maps drawn in code: an invented banknote (fir tree and hills, SPECIMEN), a checklist with no readable words, coin faces. Nothing copies real money."""
import numpy as np,cv2,cairocffi as C,math,random,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fonts import font
O='frames/tex';os.makedirs(O,exist_ok=True)
def ctx(w,h,bg=(1,1,1)):s=C.ImageSurface(C.FORMAT_RGB24,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def arr(s,w,h):s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,:3].copy()
def note(name,ink,ink2,bg,seed):
    W,H=2400,1120;s,c=ctx(W,H,bg);R=random.Random(seed)
    g=C.LinearGradient(0,0,W,H);g.add_color_stop_rgba(0,*ink2,.42);g.add_color_stop_rgba(.5,*ink,.10);g.add_color_stop_rgba(1,*ink2,.5);c.set_source(g);c.paint()
    c.set_line_width(1.7)
    for k in range(60):      # fine wavy security-style lines, our own pattern
        c.set_source_rgba(*(ink if k%2 else ink2),.34)
        for x in range(0,W+1,12):
            y=H*(k/60)+34*math.sin(x/210+k*.21)+14*math.sin(x/73-k*.33);(c.move_to if x==0 else c.line_to)(x,y)
        c.stroke()
    def ros(cx,cy,r,n,m):
        c.set_line_width(2)
        for j in range(5):
            for i in range(721):
                a=i/720*2*math.pi;q=r*(1-.10*j)*(1+.16*math.sin(n*a+j*.5)*math.cos(m*a));(c.move_to if i==0 else c.line_to)(cx+q*math.cos(a),cy+q*math.sin(a))
            c.set_source_rgba(*ink,.75);c.stroke()
    ros(1960,560,330,18,5);ros(1960,560,170,12,3)
    c.save();c.rectangle(150,170,900,780);c.clip()      # hills and a fir tree
    for j,(b,a) in enumerate(((470,.28),(590,.42),(730,.60))):
        c.move_to(150,960)
        for x in range(150,1060,8):c.line_to(x,b+70*math.sin(x/(190-j*30)+j*2)+22*math.sin(x/61+j))
        c.line_to(1060,960);c.close_path();c.set_source_rgba(*ink,a);c.fill()
    c.arc(820,360,95,0,7);c.set_source_rgba(*ink2,.8);c.fill()
    for i in range(9):
        y=300+i*66;w=36+i*29;c.move_to(480,y-70);c.curve_to(480+w*.4,y,480+w*.8,y+34,480+w,y+46);c.curve_to(480+w*.4,y+34,480-w*.4,y+34,480-w,y+46);c.curve_to(480-w*.8,y+34,480-w*.4,y,480,y-70);c.set_source_rgba(ink[0]*.55,ink[1]*.55,ink[2]*.55,.92);c.fill()
    c.rectangle(466,880,28,80);c.fill()
    for y in range(170,950,7):c.set_line_width(1.6);c.move_to(150,y);c.line_to(1060,y+6*math.sin(y));c.set_source_rgba(*bg,.33);c.stroke()
    c.restore()
    c.set_line_width(16);c.set_source_rgba(*ink,.9);c.rectangle(60,60,W-120,H-120);c.stroke();c.set_line_width(4);c.rectangle(84,84,W-168,H-168);c.stroke()
    c.set_font_face(font('xb'));c.set_font_size(150);t='SPECIMEN';q=c.text_extents(t)[4];c.move_to(1085,610);c.set_source_rgba(ink[0]*.5,ink[1]*.5,ink[2]*.5,.95);c.show_text(t);c.set_font_size(62);c.move_to(1090,720);c.show_text('NOT REAL MONEY');c.set_font_size(62)
    for x,y in((170,150),(1900,1010)):c.move_to(x,y);c.show_text('SPECIMEN')
    a=arr(s,W,H).astype(np.float32);r=np.random.default_rng(seed);d=cv2.resize(r.random((14,30)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);a*=(.90+.14*d)[...,None]
    cr=np.zeros((H,W),np.float32)
    for _ in range(26):x,y=r.uniform(0,W),r.uniform(0,H);an=r.uniform(0,3.14);L=r.uniform(80,600);cv2.line(cr,(int(x),int(y)),(int(x+L*math.cos(an)),int(y+L*math.sin(an))),1.,2,cv2.LINE_AA)
    a=a*(1-.10*cv2.GaussianBlur(cr,(0,0),1.6))[...,None]+22*cv2.GaussianBlur(cr,(0,0),1)[...,None];cv2.imwrite(f'{O}/{name}.png',np.clip(a,0,255).astype(np.uint8))
note('noteA',(.62,.26,.13),(.86,.58,.24),(.93,.87,.76),1)
note('noteB',(.20,.33,.42),(.46,.60,.62),(.88,.89,.85),2)
def checklist():
    """rows of boxes and soft strokes that never form letters; one row is empty and waiting"""
    W,H=1700,2200;s,c=ctx(W,H);R=random.Random(7);g=(.16,.17,.20)
    c.set_source_rgb(*g);c.rectangle(190,170,760,46);c.fill();c.set_source_rgb(.5,.5,.52);c.rectangle(190,246,1120,16);c.fill()
    c.set_line_cap(1);c.set_line_join(1)
    for i in range(9):
        y=400+i*196;c.set_source_rgb(*g);c.set_line_width(9);c.rectangle(190,y,92,92);c.stroke()
        for j,ww in enumerate((R.uniform(700,1080),R.uniform(300,820))):
            x=350;yy=y+24+j*52
            while x<350+ww:
                w=R.uniform(36,130);c.set_line_width(17);c.set_source_rgb(.34,.35,.38);c.move_to(x,yy);c.line_to(x+w,yy);c.stroke();x+=w+36
    a=arr(s,W,H).astype(np.float32);s2,c=ctx(W,H);c.set_line_cap(1);c.set_line_join(1);c.set_source_rgb(.10,.16,.42)
    for i in (0,1,2):      # pen ticks, each a bit different
        y=400+i*196;c.set_line_width(15);j=lambda:R.uniform(-9,9);c.move_to(198+j(),y+44+j());c.curve_to(215+j(),y+60,226+j(),y+74,236+j(),y+84);c.curve_to(262+j(),y+30,296+j(),y-16,338+j(),y-46+j());c.stroke()
    b=arr(s2,W,H).astype(np.float32);a=cv2.GaussianBlur(a,(0,0),1.6);b=cv2.GaussianBlur(b,(0,0),1.3);cv2.imwrite(f'{O}/check.png',(a*b/255).astype(np.uint8))
checklist()
def coin(k):
    N=900;s,c=ctx(N,N,(0,0,0));c.translate(N/2,N/2);c.scale(N/2,N/2);c.set_source_rgb(.5,.5,.5)
    for i in range(60):a=i/60*2*math.pi;c.arc(.86*math.cos(a),.86*math.sin(a),.016,0,7);c.fill()
    if k:
        c.set_source_rgb(.9,.9,.9)
        for i in range(6):
            y=-.42+i*.15;w=.10+i*.085;c.move_to(0,y-.22);c.line_to(w,y+.06);c.line_to(-w,y+.06);c.close_path();c.fill()
        c.rectangle(-.05,.38,.10,.24);c.fill()
    else:
        c.set_line_width(.07);c.set_source_rgb(.9,.9,.9);c.set_line_cap(1)
        for i in range(8):a=i/8*2*math.pi;c.move_to(.16*math.cos(a),.16*math.sin(a));c.curve_to(.4*math.cos(a+.3),.4*math.sin(a+.3),.5*math.cos(a-.2),.5*math.sin(a-.2),.66*math.cos(a),.66*math.sin(a));c.stroke()
        c.arc(0,0,.12,0,7);c.fill()
    a=arr(s,N,N)[...,0].astype(np.float32)/255;yy,xx=np.mgrid[0:N,0:N];r=np.hypot(xx-N/2,yy-N/2)/(N/2);d=cv2.distanceTransform((a>.3).astype(np.uint8),cv2.DIST_L2,5);rel=cv2.GaussianBlur((np.clip(d/20,0,1)**.6*(a>.3)).astype(np.float32),(0,0),2.6);h=.55*rel+.9/(1+np.exp(-(r-.93)/.006))
    q=np.random.default_rng(k);sc=np.zeros((N,N),np.float32)
    for _ in range(150):x,y=q.uniform(0,N,2);a_=q.uniform(0,math.pi);L=q.exponential(70);cv2.line(sc,(int(x),int(y)),(int(x+L*math.cos(a_)),int(y+L*math.sin(a_))),float(q.uniform(.2,1)),1,cv2.LINE_AA)
    h=h-.035*cv2.GaussianBlur(sc,(0,0),1.);cv2.imwrite(f'{O}/coin{k}.png',(np.clip(h/1.5+.05,0,1)*65535).astype(np.uint16))
coin(0);coin(1)
# paper-edge streaks for the side of a stack of notes
r=np.random.default_rng(4);n=r.normal(.78,.10,(1024,1)).astype(np.float32);e=np.repeat(n,1024,1)*(.92+.08*cv2.resize(r.random((1024,24)).astype(np.float32),(1024,1024)));e[r.random(1024)<.06]*=.55;cv2.imwrite(f'{O}/edge.png',np.clip(e*255,0,255).astype(np.uint8))
