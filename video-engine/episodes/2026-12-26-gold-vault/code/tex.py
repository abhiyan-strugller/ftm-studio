"""Flat artwork used inside the 3D scenes, drawn with cairo: stamp on our bar, clock faces, an invented SPECIMEN note, labels."""
import os,math,cairocffi as C,numpy as np
from fonts import font
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex');os.makedirs(D,exist_ok=True)
def new(w,h,bg):s=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def txt(c,s,x,y,z,col,f='xb',al=.5):
    c.set_font_face(font(f));c.set_font_size(z);w=c.text_extents(s)[4];c.move_to(x-w*al,y);c.set_source_rgb(*col);c.show_text(s);return w
def stamp():
    s,c=new(1500,440,(0,0,0));w=(1,1,1);txt(c,'FTM',300,205,150,w);txt(c,'VIDEO MODEL',300,290,58,w);txt(c,'No. 0001',300,372,62,w)
    c.set_line_width(10);c.set_source_rgb(1,1,1);c.new_path();c.arc(720,215,105,0,7);c.stroke();c.arc(720,215,84,0,7);c.set_line_width(4);c.stroke()
    for k,(x,h) in enumerate(((676,40),(706,66),(736,92))):c.rectangle(x,255-h,22,h);c.fill()
    txt(c,'999.5',1140,205,150,w);txt(c,'ABOUT 400 OZ',1140,290,58,w);txt(c,'FINE GOLD',1140,372,62,w);s.write_to_png(D+'/stamp.png')
def dial():
    s,c=new(800,800,(.93,.89,.78));c.translate(400,400)
    for k in range(60):
        a=k*math.pi/30;r=340 if k%5 else 315;c.set_line_width(5 if k%5 else 12);c.move_to(r*math.cos(a),r*math.sin(a));c.line_to(365*math.cos(a),365*math.sin(a));c.set_source_rgb(.08,.08,.10);c.stroke()
    for k in range(12):
        a=k*math.pi/6-math.pi/2;txt(c,str(k*6 or 72),262*math.cos(a),262*math.sin(a)+20,56,(.08,.08,.10))
    c.new_path();c.arc(0,0,365,-math.pi/2,-math.pi/2+1.9);c.set_line_width(16);c.set_source_rgb(.78,.12,.08);c.stroke();txt(c,'HOURS',0,130,36,(.35,.3,.25),'sb');s.write_to_png(D+'/dial.png')
def note():
    """our own invented note: leaf, waves, big 1, SPECIMEN"""
    W,H=1560,680;s,c=new(W,H,(.90,.93,.86));g=C.LinearGradient(0,0,W,0);g.add_color_stop_rgb(0,.80,.90,.80);g.add_color_stop_rgb(.5,.93,.94,.84);g.add_color_stop_rgb(1,.76,.88,.86);c.set_source(g);c.paint();ink=(.05,.27,.20)
    c.set_line_width(2);
    for k in range(34):
        c.set_source_rgba(.05,.35,.28,.30)
        for x in range(0,W+8,8):
            y=60+k*17+16*math.sin(x*.018+k*.55)+9*math.sin(x*.041-k*.3);(c.move_to if x==0 else c.line_to)(x,y)
        c.stroke()
    c.set_source_rgb(*ink);c.set_line_width(9);c.rectangle(24,24,W-48,H-48);c.stroke();c.set_line_width(3);c.rectangle(42,42,W-84,H-84);c.stroke()
    for cx in(170,W-170):
        for r in range(12):
            c.new_path()
            for k in range(181):
                a=k*math.pi/90;q=118-r*5+9*math.sin(12*a+r*.5);(c.move_to if k==0 else c.line_to)(cx+q*math.cos(a),H/2+q*math.sin(a))
            c.set_line_width(2);c.set_source_rgba(.05,.30,.24,.8);c.stroke()
        c.arc(cx,H/2,62,0,7);c.set_source_rgb(.90,.93,.86);c.fill();txt(c,'1',cx,H/2+42,118,ink)
    c.save();c.translate(W/2,H/2-10);c.scale(1.25,1.25)              # leaf
    c.move_to(-190,60);c.curve_to(-90,-150,90,-150,195,-60);c.curve_to(120,90,-60,130,-190,60);g=C.LinearGradient(-190,0,190,0);g.add_color_stop_rgb(0,.08,.42,.30);g.add_color_stop_rgb(1,.16,.55,.42);c.set_source(g);c.fill();c.set_source_rgb(.90,.93,.86);c.set_line_width(5);c.move_to(-190,60);c.curve_to(-60,10,80,-30,195,-60);c.stroke();c.set_line_width(3)
    for k in range(9):x=-140+k*34;y=38-k*11;c.move_to(x,y);c.line_to(x+36,y-52+abs(k-4)*5);c.move_to(x,y);c.line_to(x+44,y+32-abs(k-4)*5);c.stroke()
    c.restore();txt(c,'SPECIMEN',W/2,H-78,92,(.72,.12,.10));txt(c,'NOT MONEY',W/2,118,50,ink);s.write_to_png(D+'/note.png')
def label(name,t,w=600,h=200,bg=(.04,.05,.06),fg=(.95,.93,.86),z=110):
    s,c=new(w,h,bg);c.set_font_face(font('xb'));c.set_font_size(z);q=c.text_extents(t)[4];z=min(z,z*(w-60)/q);txt(c,t,w/2,h/2+z*.36,z,fg);s.write_to_png(f'{D}/{name}.png')
def all():
    stamp();dial();note()
    for k in range(38,48):label(f'n{k}',str(k),300,200,(.86,.80,.62),(.06,.06,.07),150)
    for k in 'ABCDEFGHI':label('c'+k,'Country '+k,700,180,(.05,.09,.14),(.98,.95,.88),118)
    label('restricted','RESTRICTED ACCESS',1500,200,(.10,.0,.0),(1,1,1),150)
if __name__=='__main__':all()
