"""Flat artwork used inside the 3D world (all invented, drawn in code)."""
import cairocffi as C,numpy as np,cv2,math,random,os
from fonts import font
H=os.path.dirname(os.path.abspath(__file__))+'/tex/'
def surf(w,h):
    s=C.ImageSurface(C.FORMAT_ARGB32,w,h);return s,C.Context(s)
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def txt(c,s,x,y,size,col,f='xb',al='c'):
    c.set_font_face(font(f));c.set_font_size(size);e=c.text_extents(s);X=x-(e[4]/2 if al=='c' else e[4] if al=='r' else 0)
    c.move_to(X,y);c.set_source_rgba(*col);c.show_text(s);return e[4]
def plane(c,x,y,s,col,rot=0):
    c.save();c.translate(x,y);c.rotate(rot);c.scale(s,s);c.set_source_rgba(*col)
    c.move_to(1,0);c.curve_to(.95,-.09,.8,-.1,.7,-.1);c.line_to(.25,-.1);c.line_to(-.25,-.75);c.line_to(-.42,-.75);c.line_to(-.15,-.1);c.line_to(-.65,-.08);c.line_to(-.82,-.3);c.line_to(-.95,-.3);c.line_to(-.85,0)
    c.line_to(-.95,.3);c.line_to(-.82,.3);c.line_to(-.65,.08);c.line_to(-.15,.1);c.line_to(-.42,.75);c.line_to(-.25,.75);c.line_to(.25,.1);c.line_to(.7,.1);c.curve_to(.8,.1,.95,.09,1,0);c.fill();c.restore()
def save(s,n):s.write_to_png(H+n)
def credit():
    W,Hh=1200,760;s,c=surf(W,Hh)
    g=C.LinearGradient(0,0,W,Hh)
    for o,a in((0,(.36,.10,.78)),(.45,(.72,.16,.72)),(1,(.98,.46,.35))):g.add_color_stop_rgb(o,*a)
    c.set_source(g);c.paint()
    c.set_line_width(3)
    for i in range(46):
        c.set_source_rgba(1,1,1,.10);c.move_to(0,i*26-200)
        for x in range(0,W+20,20):c.line_to(x,i*26-200+60*math.sin(x/170+i*.18))
        c.stroke()
    plane(c,W-190,170,120,(1,1,1,.95),-.35)
    txt(c,'TRAVEL',70,400,190,(1,1,1,1),al='l');txt(c,'CREDIT',70,580,190,(1,1,1,1),al='l')
    txt(c,'Not cash. SPECIMEN, invented card.',74,680,44,(1,1,1,.9),'sb','l')
    txt(c,'Airline',74,130,70,(1,1,1,.95),'sb','l');save(s,'credit.png')
def bank():
    W,Hh=1200,760;s,c=surf(W,Hh)
    g=C.LinearGradient(0,0,W,Hh)
    for o,a in((0,(.02,.30,.62)),(.6,(.03,.52,.66)),(1,(.10,.75,.62))):g.add_color_stop_rgb(o,*a)
    c.set_source(g);c.paint()
    for i in range(9):
        c.set_source_rgba(1,1,1,.07);c.arc(W*.85,Hh*.9,120+i*85,0,7);c.set_line_width(26);c.stroke()
    rr(c,90,250,170,130,22);c.set_source_rgb(.95,.78,.38);c.fill();c.set_source_rgb(.5,.36,.1);c.set_line_width(5)
    for y in(293,337):c.move_to(90,y);c.line_to(260,y);c.stroke()
    c.move_to(175,250);c.line_to(175,380);c.stroke()
    txt(c,'YOUR CARD',84,170,120,(1,1,1,1),al='l');txt(c,'0000 0000 0000 0000',84,530,78,(1,1,1,.9),'mono','l');txt(c,'SPECIMEN',84,660,60,(1,1,1,.85),'sb','l');save(s,'bank.png')
def phone(state,n):
    W,Hh=1000,2060;s,c=surf(W,Hh)
    g=C.LinearGradient(0,0,0,Hh);g.add_color_stop_rgb(0,.05,.09,.20);g.add_color_stop_rgb(1,.02,.04,.10);c.set_source(g);c.paint()
    txt(c,'Your flight',90,330,104,(1,1,1,1),al='l');txt(c,'Today, Dec 23',90,430,62,(.65,.75,.92,1),'sb','l')
    c.set_source_rgba(1,1,1,.22);c.set_line_width(8);c.set_dash([4,26]);c.set_line_cap(1);c.move_to(130,790);c.curve_to(300,560,700,560,870,790);c.stroke();c.set_dash([])
    for x in(130,870):
        c.arc(x,790,24,0,7);c.set_source_rgb(1,.72,.2);c.fill()
    txt(c,'You',130,900,58,(1,1,1,.85),'sb');txt(c,'Home',870,900,58,(1,1,1,.85),'sb')
    col={'check':(.55,.62,.78),'fly':(.10,.74,.42),'can':(.92,.2,.2)}[state];lab={'check':'Checking...','fly':'Still flying','can':'Cancelled'}[state]
    px,py,ro={'check':(300,650,-.5),'fly':(500,617,0),'can':(130,790,-.9)}[state];plane(c,px,py,95,(1,1,1,1),ro)
    rr(c,80,1010,840,300,60);c.set_source_rgb(*col);c.fill();txt(c,'Status',500,1105,58,(1,1,1,.85),'sb');txt(c,lab,500,1240,122,(1,1,1,1))
    rr(c,80,1400,840,190,95);c.set_source_rgba(.95,.16,.16,1 if state!='check' else .45);c.fill();txt(c,'Cancel my trip',500,1525,84,(1,1,1,1))
    txt(c,'Illustration, not a real app',500,1720,46,(.6,.7,.88,.9),'sb');save(s,n)
def backdrop():
    rng=random.Random(4);W,Hh=1600,1600;im=np.zeros((Hh,W,3),np.float32)
    ys=np.linspace(0,1,Hh)[:,None];stops=[(0,(.012,.03,.10)),(.45,(.035,.075,.22)),(.62,(.16,.14,.33)),(.72,(.62,.30,.32)),(.77,(.95,.52,.30)),(.80,(.30,.26,.40)),(1,(.18,.24,.40))]
    for k in range(3):im[...,k]=np.interp(ys,[s[0] for s in stops],[s[1][k] for s in stops])
    lay=np.zeros_like(im)
    for i in range(130):
        x=rng.uniform(0,W);y=rng.gauss(.80,.03)*Hh;r=rng.uniform(9,34);col=rng.choice([(1,.62,.22),(1,.75,.4),(.35,.6,1),(1,.3,.2),(.4,.95,.75)]);b=rng.uniform(.15,.6)
        d=np.zeros((Hh,W),np.float32);cv2.circle(d,(int(x),int(y)),int(r),b,-1,cv2.LINE_AA);cv2.circle(d,(int(x),int(y)),int(r),b*1.5,2,cv2.LINE_AA);lay+=d[...,None]*np.array(col,np.float32)
    im+=cv2.GaussianBlur(lay,(0,0),2.2);cv2.imwrite(H+'back.png',(np.clip(im,0,1)[...,::-1]*255).astype(np.uint8))
credit();bank();phone('check','ph_check.png');phone('fly','ph_fly.png');phone('can','ph_can.png');backdrop()
