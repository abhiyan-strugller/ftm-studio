"""Print maps drawn in code: card faces (CREDIT, SPECIMEN, no name, no number), chip contacts, a page with grey bars, blank folder labels, an envelope with a window."""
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
# ---- this film: folder labels (grey bars only, a coloured stripe) and an envelope with a window
def tabl(n,stripe,seed):
    w,h=1500,400;s,c=ctx(w,h,(.96,.95,.91));r=random.Random(seed)
    if stripe:c.set_source_rgb(*stripe);c.rectangle(0,0,w,92);c.fill()
    c.set_source_rgb(.20,.20,.23);x=110
    while x<1180:q=min(r.uniform(70,230),1250-x);c.rectangle(x,190,q,74);c.fill();x+=q+38
    cv2.imwrite(f'{O}/tab{n}.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.5))
tabl(0,None,1);tabl(1,(.16,.30,.48),2);tabl(2,(.30,.42,.30),3);tabl(3,(.78,.60,.22),4);tabl(9,(.62,.07,.055),5)
def env():
    w,h=1180,2350;s,c=ctx(w,h,(.97,.965,.94));c.save();c.translate(0,h);c.rotate(-math.pi/2);g=(.22,.22,.25)
    for i,q in enumerate((520,390,460)):c.set_source_rgb(*g);c.rectangle(120,120+i*52,q,24);c.fill()
    c.set_source_rgb(.66,.70,.74);c.rectangle(300,520,980,330);c.fill();c.set_source_rgb(.90,.90,.88);c.rectangle(318,538,944,294);c.fill()
    for i,q in enumerate((620,540,700)):c.set_source_rgb(*g);c.rectangle(380,590+i*72,q,30);c.fill()
    c.set_source_rgb(.55,.10,.09);c.rectangle(1480,360,560,70);c.fill();c.set_line_width(6);c.set_source_rgb(.45,.47,.50);c.rectangle(1950,90,300,210);c.stroke()
    for k in range(5):c.move_to(1990,130+k*32);c.line_to(2210,130+k*32);c.stroke()
    c.restore();cv2.imwrite(f'{O}/env.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.4))
env()
def face():
    w,h=1500,712;s,c=ctx(w,h,(.965,.955,.915));c.set_source_rgb(.62,.07,.055);c.rectangle(0,0,w,86);c.fill();c.rectangle(0,104,w,8);c.fill();txt(c,'UNEMPLOYMENT',w/2,290,'mono',176,(.13,.13,.16),2);r=random.Random(3);c.set_source_rgb(.30,.30,.33)
    for y,e in((450,1180),(560,860)):
        x=110
        while x<e:q=min(r.uniform(60,210),e+80-x);c.rectangle(x,y,q,42);c.fill();x+=q+30
    c.set_source_rgba(.45,.30,.12,.10);c.arc(1290,600,210,0,7);c.set_line_width(26);c.stroke();cv2.imwrite(f'{O}/face.png',cv2.GaussianBlur(arr(s,w,h),(0,0),1.3))
face()
