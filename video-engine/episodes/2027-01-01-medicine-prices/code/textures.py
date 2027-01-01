"""Print maps drawn in code: card faces (CREDIT, SPECIMEN, no name, no number), chip contacts, pages with grey bars, invented coins, calendar blocks."""
import cairocffi as C,sys,os,math,random,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fonts import font
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex');os.makedirs(O,exist_ok=True)
def ctx(w,h,bg):s=C.ImageSurface(C.FORMAT_RGB24,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def arr(s,w,h):s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,:3].copy()
def txt(c,t,x,y,f,z,col,sp=0,al='c'):
    c.set_font_face(font(f));c.set_font_size(z);W=[c.text_extents(q)[4]+sp for q in t];w=sum(W)-sp;x=x-w/2 if al=='c' else x;c.set_source_rgb(*col)
    for q,k in zip(t,W):c.move_to(x,y+z*.36);c.show_text(q);x+=k
W,H=2140,1350
def card(n,a,b,ink,line,seed):
    s,c=ctx(W,H,a);g=C.LinearGradient(0,0,W,H);g.add_color_stop_rgb(0,*a);g.add_color_stop_rgb(1,*b);c.set_source(g);c.paint();r=random.Random(seed);ph=r.uniform(0,6)
    for k in range(46):
        c.set_line_width(3);c.set_source_rgba(*line,.20)
        for i in range(0,W+20,20):y=H*.30+k*22+90*math.sin(i*.0030+ph+k*.045)+40*math.sin(i*.0071+k*.03);(c.move_to if i==0 else c.line_to)(i,y)
        c.stroke()
    txt(c,'CREDIT',W-150-560,190,'sb',118,ink,16,'l');txt(c,'SPECIMEN',150,H-170,'sb',92,ink,16,'l');cv2.imwrite(f'{O}/card{n}.png',arr(s,W,H))
card(0,(.055,.045,.090),(.115,.070,.140),(.78,.74,.72),(.62,.46,.62),1);card(1,(.70,.66,.58),(.80,.75,.66),(.20,.16,.18),(.35,.28,.25),2);card(2,(.40,.10,.09),(.55,.16,.12),(.90,.82,.76),(.95,.6,.5),3);card(3,(.08,.23,.24),(.10,.31,.31),(.85,.90,.86),(.5,.8,.75),4);card(4,(.30,.31,.33),(.42,.43,.45),(.92,.92,.92),(.8,.8,.85),5)
# chip: grey = height (contacts high, gaps low)
s,c=ctx(1200,1060,(1,1,1));c.set_source_rgb(0,0,0);c.set_line_width(26);c.set_line_join(1)
c.new_path();c.arc(600,530,10,0,7);c.rectangle(410,300,380,460);c.stroke()
for y in(300,530,760):
    for x0,x1 in((0,410),(790,1200)):c.move_to(x0,y);c.line_to(x1,y);c.stroke()
c.move_to(600,0);c.line_to(600,300);c.move_to(600,760);c.line_to(600,1060);c.stroke();cv2.imwrite(f'{O}/chip.png',cv2.GaussianBlur(arr(s,1200,1060),(0,0),4))
# page: heading bar and paragraphs of grey bars, a small table
def page(n,seed,table=False):
    w,h=1700,2200;s,c=ctx(w,h,(1,1,1));r=random.Random(seed);g=(.20,.20,.22);c.set_source_rgb(*g);c.rectangle(200,190,760,34);c.fill();c.rectangle(200,246,430,18);c.fill();y=340
    while y<2030:
        if table and 900<y<940:
            for i in range(7):
                c.set_source_rgb(.45,.45,.48);c.rectangle(200,y,1300,3);c.fill();c.set_source_rgb(*g)
                for x,q in((200,330),(720,110),(960,110),(1200,110),(1400,90)):c.rectangle(x,y+20,q*r.uniform(.6,1),15);c.fill()
                y+=58
            y+=40;continue
        for i in range(r.randint(4,7)):
            x=200+(60 if i==0 else 0);e=1500 if i<5 else r.uniform(600,1300)
            while x<e:q=min(r.uniform(28,150),e-x);c.set_source_rgb(*g);c.rectangle(x,y,q,15);c.fill();x+=q+16
            y+=34
        y+=34
    cv2.imwrite(f'{O}/page{n}.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.2))
page(0,3,True)
for n,t,w,h,z in(('d2','2',900,900,760),('d7','7',900,900,760),('mon','JANUARY',2000,460,300)):s,c=ctx(w,h,(1,1,1));txt(c,t,w/2,h/2,'xb',z,(.05,.04,.05),8 if n=='mon' else 0);cv2.imwrite(f'{O}/{n}.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.6))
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
    c.set_font_face(font('xb'));c.set_font_size(.185);q=c.text_extents('SPECIMEN')[4];c.set_source_rgb(0,0,0);c.rectangle(-q/2-.05,.42,q+.10,.24);c.fill();c.set_source_rgb(1,1,1);c.move_to(-q/2,.605);c.show_text('SPECIMEN')
    a=arr(s,N,N)[...,0].astype(np.float32)/255;yy,xx=np.mgrid[0:N,0:N];r=np.hypot(xx-N/2,yy-N/2)/(N/2);d=cv2.distanceTransform((a>.3).astype(np.uint8),cv2.DIST_L2,5);rel=cv2.GaussianBlur((np.clip(d/9,0,1)**.6*(a>.3)).astype(np.float32),(0,0),2.6);h=.55*rel+.9/(1+np.exp(-(r-.93)/.006))
    q=np.random.default_rng(k);sc=np.zeros((N,N),np.float32)
    for _ in range(150):x,y=q.uniform(0,N,2);a_=q.uniform(0,math.pi);L=q.exponential(70);cv2.line(sc,(int(x),int(y)),(int(x+L*math.cos(a_)),int(y+L*math.sin(a_))),float(q.uniform(.2,1)),1,cv2.LINE_AA)
    h=h-.035*cv2.GaussianBlur(sc,(0,0),1.);cv2.imwrite(f'{O}/coin{k}.png',(np.clip(h/1.5+.05,0,1)*65535).astype(np.uint16))
coin(0);coin(1)
# ---- this film: pharmacy labels (grey bars only) and a notepad with two empty boxes
def label(n,band,seed):
    w,h=1500,760;s,c=ctx(w,h,(.96,.955,.93));r=random.Random(seed);c.set_source_rgb(*band);c.rectangle(0,0,w,120);c.fill();c.set_source_rgb(.93,.92,.89);c.rectangle(70,44,430,34);c.fill();g=(.16,.16,.18);y=190
    for i,(a,hh) in enumerate(((.55,40),(.42,24),(.78,24),(.70,24),(.50,40),(.34,24),(.62,24))):
        x=70;e=70+a*900
        while x<e:q=min(r.uniform(50,190),e-x);c.set_source_rgb(*g);c.rectangle(x,y,q,hh);c.fill();x+=q+22
        y+=hh+38
    c.set_source_rgb(*band);c.arc(1250,280,78,0,7);c.fill();pass
    for i in range(46):
        if r.random()<.62:c.set_source_rgb(*g);c.rectangle(1080+i*7.4,470,5,190);c.fill()
    cv2.imwrite(f'{O}/lab{n}.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.1))
label(0,(.13,.38,.31),1);label(1,(.72,.24,.12),2);label(2,(.16,.26,.42),3)
def pad_():
    w,h=1300,1800;s,c=ctx(w,h,(.97,.96,.92));r=random.Random(4);c.set_source_rgb(.62,.74,.80);c.set_line_width(4)
    for y in range(300,h,112):c.move_to(0,y);c.line_to(w,y+r.uniform(-1,1));c.stroke()
    c.set_source_rgb(.85,.45,.40);c.move_to(170,0);c.line_to(170,h);c.stroke();c.set_source_rgb(.17,.17,.20);c.set_line_cap(1)
    for y0 in(560,1010):
        for k in range(2):
            P=[(260,y0),(410,y0-4),(414,y0+148),(262,y0+152),(258,y0-3)];c.set_line_width(13-5*k)
            for i,(x,y) in enumerate(P):x+=r.uniform(-5,5);y+=r.uniform(-5,5);(c.move_to if i==0 else c.line_to)(x,y)
            c.stroke()
        for j,(a,b) in enumerate(((480,1130),(480,930))):
            y=y0+30+j*92;c.set_line_width(9);c.move_to(a,y);x=a
            while x<b:x+=r.uniform(16,34);c.line_to(x,y+r.uniform(-15,15))
            c.stroke()
    cv2.imwrite(f'{O}/pad.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.3))
pad_()
