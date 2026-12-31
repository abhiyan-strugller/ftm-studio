"""Flat artwork for this film, drawn with cairo: three invented SPECIMEN notes, box labels, door sign, bank card."""
import os,math,random,cairocffi as C
from fonts import font
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex');os.makedirs(D,exist_ok=True)
def new(w,h,bg):s=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def txt(c,s,x,y,z,col,f='xb',al=.5,a=1):
    c.set_font_face(font(f));c.set_font_size(z);w=c.text_extents(s)[4];c.move_to(x-w*al,y);c.set_source_rgba(*col,a);c.show_text(s);return w
NOTE={20:dict(ink=(.00,.26,.16),mid=(.05,.62,.38),lo=(.55,.90,.66),hi=(.86,.98,.84)),100:dict(ink=(.42,.10,.00),mid=(.95,.40,.03),lo=(1.,.74,.36),hi=(1.,.94,.74)),5:dict(ink=(.02,.10,.42),mid=(.10,.36,.92),lo=(.58,.78,1.),hi=(.87,.94,1.)),50:dict(ink=(.40,.0,.10),mid=(.90,.10,.26),lo=(1.,.62,.68),hi=(1.,.89,.88)),10:dict(ink=(.20,.05,.42),mid=(.50,.22,.88),lo=(.77,.64,1.),hi=(.93,.88,1.))}
def note(den):
    W,H=2340,1000;P=NOTE[den];s,c=new(W,H,P['hi']);ink,mid,lo,hi=(P[k] for k in('ink','mid','lo','hi'))
    g=C.LinearGradient(0,0,W,H*.4)
    for q,k in((0,lo),(.38,hi),(.62,hi),(1,lo)):g.add_color_stop_rgb(q,*k)
    c.set_source(g);c.paint();c.set_line_width(2.6)
    for k in range(50):                         # fine waves
        c.set_source_rgba(*mid,.42)
        for x in range(0,W+10,10):
            y=60+k*18.5+22*math.sin(x*.0095+k*.42)+12*math.sin(x*.023-k*.3);(c.move_to if x==0 else c.line_to)(x,y)
        c.stroke()
    c.set_source_rgb(*ink);c.set_line_width(16);c.rectangle(38,38,W-76,H-76);c.stroke();c.set_line_width(5);c.rectangle(66,66,W-132,H-132);c.stroke()
    for k in range(76):x=80+k*(W-160)/75;[(c.move_to(x,y),c.line_to(x+14,y+20)) for y in(43,H-62)]
    c.set_line_width(4);c.stroke()
    cx,cy=1010,500                               # round picture in the middle
    for r in range(16):
        c.new_path()
        for k in range(241):
            a=k*math.pi/120;q=372-r*7+16*math.sin((14 if den!=100 else 18)*a+r*.45);(c.move_to if k==0 else c.line_to)(cx+q*math.cos(a),cy+q*.94*math.sin(a))
        c.set_line_width(3);c.set_source_rgba(*ink,.75);c.stroke()
    c.save();c.new_path();c.arc(cx,cy,262,0,7);c.clip();g=C.LinearGradient(0,cy-262,0,cy+262);g.add_color_stop_rgb(0,*lo);g.add_color_stop_rgb(1,*hi);c.set_source(g);c.paint()
    if den==20:
        for x,h,w in((-170,300,110),(-60,400,140),(80,340,125),(190,260,100)):
            for j in range(4):
                t=cy+190-h+j*h*.20;q=w*(.45+.2*j);c.move_to(cx+x,t);c.line_to(cx+x+q,t+h*.32);c.line_to(cx+x-q,t+h*.32);c.close_path();c.set_source_rgb(*(mid if j%2 else ink));c.fill()
        c.rectangle(cx-300,cy+170,600,120);c.set_source_rgb(*ink);c.fill()
    elif den==100:
        c.arc(cx+90,cy-90,80,0,7);c.set_source_rgb(1,.98,.80);c.fill()
        for pts,k in((((-300,200),(-90,-170),(120,200)),mid),(((-60,220),(120,-60),(320,220)),ink)):
            c.move_to(cx+pts[0][0],cy+pts[0][1]);[c.line_to(cx+x,cy+y) for x,y in pts[1:]];c.close_path();c.set_source_rgb(*k);c.fill()
        c.move_to(cx-90,cy-170);c.line_to(cx-40,cy-82);c.line_to(cx-88,cy-104);c.line_to(cx-142,cy-78);c.close_path();c.set_source_rgb(*hi);c.fill();c.rectangle(cx-300,cy+190,600,120);c.set_source_rgb(*ink);c.fill()
    else:
        c.move_to(cx+8,cy-200);c.line_to(cx+8,cy+110);c.line_to(cx+190,cy+110);c.close_path();c.set_source_rgb(*mid);c.fill();c.move_to(cx-12,cy-150);c.line_to(cx-12,cy+110);c.line_to(cx-140,cy+110);c.close_path();c.set_source_rgb(*ink);c.fill();c.move_to(cx-190,cy+130);c.line_to(cx+220,cy+130);c.line_to(cx+150,cy+200);c.line_to(cx-130,cy+200);c.close_path();c.set_source_rgb(*ink);c.fill()
    c.restore();c.new_path();c.arc(cx,cy,262,0,7);c.set_line_width(9);c.set_source_rgb(*ink);c.stroke()
    t=str(den);z=560 if den<100 else 440;x=1840 if den<100 else 1830
    for d,k in((26,hi),(0,ink)):
        c.set_font_face(font('xb'));c.set_font_size(z);w=c.text_extents(t)[4];c.move_to(x-w/2,H*.5+z*.36);c.text_path(t);c.set_source_rgb(*k)
        if d:c.set_line_width(d);c.set_line_join(1);c.stroke()
        else:
            g=C.LinearGradient(0,H*.5-z*.4,0,H*.5+z*.4);g.add_color_stop_rgb(0,*mid);g.add_color_stop_rgb(1,*ink);c.set_source(g);c.fill()
    txt(c,t,300,300,190,ink);txt(c,t,300,880,190,ink);txt(c,'NOT MONEY',330,190-60,52,ink)
    c.save();c.translate(385,560);c.rotate(-.18);txt(c,'SPECIMEN',0,30,104,(.82,.05,.07));c.restore();txt(c,'SPECIMEN',1840,900,92,(.82,.05,.07));s.write_to_png(f'{D}/note{den}.png')
def label(name,t,w,h,bg,fg,z,edge=None):
    s,c=new(w,h,bg);c.set_font_face(font('xb'));c.set_font_size(z);q=c.text_extents(t)[4];z=min(z,z*(w-70)/q);txt(c,t,w/2,h/2+z*.36,z,fg)
    if edge:c.set_line_width(14);c.set_source_rgb(*edge);c.rectangle(18,18,w-36,h-36);c.stroke()
    s.write_to_png(f'{D}/{name}.png')
def hazard():
    s,c=new(256,2048,(.95,.62,.02))
    for k in range(-2,20):c.move_to(0,k*128);c.line_to(256,k*128-128);c.line_to(256,k*128-64);c.line_to(0,k*128+64);c.close_path()
    c.set_source_rgb(.02,.02,.025);c.fill();s.write_to_png(D+'/hazard.png')
def card():
    W,H=2140,1350;s,c=new(W,H,(.02,.05,.20));g=C.LinearGradient(0,0,W,H);[g.add_color_stop_rgb(q,*k) for q,k in((0,(.02,.10,.42)),(.5,(.10,.05,.42)),(1,(.42,.04,.40)))];c.set_source(g);c.paint();R=random.Random(4)
    c.set_line_width(4)
    for k in range(34):                          # printed circuit lines around the chip
        x,y=480+R.uniform(-60,60),620+R.uniform(-60,60);c.move_to(x,y);d=R.randrange(8)
        for j in range(6):q=R.uniform(60,260);a=d*math.pi/4;x+=q*math.cos(a);y+=q*math.sin(a);c.line_to(x,y);d+=R.choice((-1,0,1))
        c.set_source_rgba(.25,.75,1,.34);c.stroke();c.arc(x,y,9,0,7);c.fill()
    txt(c,'FOLLOW THE MONEY',1240,220,96,(1,1,1),'xb',0,.9) if 0 else None;txt(c,'SPECIMEN CARD',190,230,92,(1,1,1),'xb',0,.92);txt(c,'0000 0000 0000 0000',250,1010,140,(.92,.95,1),'mono',0,.95);txt(c,'NOT A REAL CARD',470,1200,74,(.85,.9,1),'sb',0,.9);s.write_to_png(D+'/card.png')
def keycap(t,col,name):
    s,c=new(400,300,col);txt(c,t,200,205 if len(t)<3 else 185,170 if len(t)<3 else 96,(.96,.97,1));s.write_to_png(f'{D}/k_{name}.png')
def screen(n,rows):
    s,c=new(1440,980,(.01,.10,.22));g=C.LinearGradient(0,0,0,980);g.add_color_stop_rgb(0,.02,.30,.55);g.add_color_stop_rgb(1,.0,.08,.22);c.set_source(g);c.paint();c.set_line_width(10);c.set_source_rgba(.4,.9,1,.8);c.rectangle(30,30,1380,920);c.stroke()
    for t,y,z,k in rows:txt(c,t,720,y,z,k)
    s.write_to_png(f'{D}/screen{n}.png')
def eye():
    """plate on the counting bridge: an eye, nothing else"""
    s,c=new(1240,320,(.0,.035,.06));c.set_line_width(12);c.set_source_rgb(.10,.62,.85);c.rectangle(16,16,1208,288);c.stroke();cx,cy=620,160
    for x in(-1,1):
        for k in range(5):c.set_source_rgba(.25,.85,1,.9-.16*k);c.arc(cx+x*(290+62*k),cy,13,0,7);c.fill()
    c.move_to(cx-205,cy);c.curve_to(cx-110,cy-125,cx+110,cy-125,cx+205,cy);c.curve_to(cx+110,cy+125,cx-110,cy+125,cx-205,cy);c.close_path();c.set_source_rgb(.55,.95,1.);c.set_line_width(17);c.stroke();c.arc(cx,cy,62,0,7);c.fill();c.arc(cx,cy,27,0,7);c.set_source_rgb(.0,.05,.09);c.fill();s.write_to_png(D+'/eye.png')
def all():
    eye()
    w=(1,1,1);gr=(.45,1,.62);screen(0,[('Hello',560,330,w)]);screen(1,[('Cash, please',290,120,(.7,.95,1)),('$100',680,400,w)]);screen(2,[('$100',290,190,w),('5 x $20',640,310,gr),('One moment',850,90,(.7,.95,1))])
    [note(k) for k in(5,10,20,50,100)];hazard();card()
    for d,bg in((5,(.02,.22,.60)),(10,(.24,.06,.52)),(20,(.0,.34,.18)),(50,(.62,.03,.20)),(100,(.74,.24,.0))):label(f'b{d}',f'${d}',700,360,bg,(1,1,1),250,(1,1,1))
    label('cash','CASH',1000,360,(.0,.10,.07),(.65,1,.80),240,(.2,.9,.5));label('restricted','RESTRICTED ACCESS',1500,220,(.30,.0,.0),(1,.95,.92),150);label('reject','REJECT BOX',1000,240,(.45,.0,.01),(1,.95,.92),150)
    for t in '1234567890':keycap(t,(.05,.06,.075),t)
    keycap('OK',(.0,.42,.16),'OK');keycap('X',(.55,.02,.03),'X')
if __name__=='__main__':all()
