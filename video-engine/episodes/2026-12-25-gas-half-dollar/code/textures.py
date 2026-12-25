"""Print maps drawn in code: LCD windows with faint ghost segments, octane buttons, a plain fuel gauge, a DIESEL cap ring. No brand, no logo, no document."""
import cairocffi as C,sys,os,math,random,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fonts import font
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex');os.makedirs(O,exist_ok=True)
def ctx(w,h,bg):s=C.ImageSurface(C.FORMAT_RGB24,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def arr(s,w,h):s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,:3].copy()
def txt(c,t,x,y,f,z,col,sp=0,al='c'):
    c.set_font_face(font(f));c.set_font_size(z);W=[c.text_extents(q)[4]+sp for q in t];w=sum(W)-sp;x=x-w/2 if al=='c' else x;c.set_source_rgb(*col)
    for q,k in zip(t,W):c.move_to(x,y+z*.36);c.show_text(q);x+=k
# seven segments: digit box w x h, slanted a little like a real pump display
SEG=dict(a=((.03,0),(.97,0)),b=((1,.02),(1,.48)),c=((1,.52),(1,.98)),d=((.03,1),(.97,1)),e=((0,.52),(0,.98)),f=((0,.02),(0,.48)),g=((.03,.5),(.97,.5)))
NUM={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg','-':'g',' ':''}
def seg(c,ch,x,y,w,h,t,col,sl=.07):
    for k in NUM[ch]:
        (ax,ay),(bx,by)=SEG[k];P=lambda u,v:(x+u*w+sl*(1-v)*h,y+v*h);A,B=np.array(P(ax,ay)),np.array(P(bx,by));d=(B-A)/np.hypot(*(B-A));n=np.array([-d[1],d[0]])*t/2;A=A+d*t*.10;B=B-d*t*.10;q=d*t/2
        c.new_path()
        for p in(A,A+q+n,B-q+n,B,B-q-n,A+q-n):c.line_to(*p)
        c.close_path();c.set_source_rgba(*col);c.fill()
LW,LH=1500,560          # hero LCD window in texture pixels
def lcd_digits(c,s,col,w=290,h=390,x0=330,y0=85,gap=100,t=62):
    """s like '3.35' ; the point sits after the first digit"""
    d=s.replace('.','')
    for i,ch in enumerate(d):seg(c,ch,x0+i*(w+gap),y0,w,h,t,col)
    if '.' in s:c.new_path();c.arc(x0+w+gap/2+4,y0+h-4,34,0,7);c.set_source_rgba(*col);c.fill()
def lcdbase(path,w,h,ghost=True):
    s,c=ctx(w,h,(.62,.68,.60));g=C.LinearGradient(0,0,w*.4,h);g.add_color_stop_rgb(0,.70,.75,.66);g.add_color_stop_rgb(1,.54,.61,.55);c.set_source(g);c.paint()
    if ghost:lcd_digits(c,'8.88',(.30,.36,.32,.16));txt(c,'$',185,300,'sb',300,(.10,.12,.11))
    cv2.imwrite(path,arr(s,w,h))
if __name__=='__main__':
    lcdbase(f'{O}/lcd.png',LW,LH)
    s,c=ctx(1500,420,(.62,.68,.60));[seg(c,ch,560+i*250,70,170,270,42,(.10,.12,.11,.92)) for i,ch in enumerate('000')];c.arc(770+22,338,20,0,7);c.set_source_rgba(.10,.12,.11,.92);c.fill();cv2.imwrite(f'{O}/lcd2.png',arr(s,1500,420))
    for i,(n,bg,fg) in enumerate((('87',(.93,.74,.10),(.05,.05,.05)),('89',(.93,.74,.10),(.05,.05,.05)),('93',(.93,.74,.10),(.05,.05,.05)))):
        s,c=ctx(420,420,bg);txt(c,n,210,176,'xb',210,fg);txt(c,'OCTANE',210,330,'sb',50,fg,4);cv2.imwrite(f'{O}/o{i}.png',arr(s,420,420))
    for n,t in(('l1','PRICE PER GALLON'),('l2','GALLONS'),('l3','PRESS TO SELECT GRADE')):s,c=ctx(1200,120,(.045,.052,.06));txt(c,t,600,60,'sb',72,(.88,.89,.87),7);cv2.imwrite(f'{O}/{n}.png',arr(s,1200,120))
    # fuel gauge face: black, white ticks, generic pump sign
    W=H=1600;s,c=ctx(W,H,(.006,.007,.008));cx,cy,R=800,980,640;A=lambda u:math.radians(210+u*120);c.set_line_cap(0)
    for i in range(17):
        u=i/16;a=A(u);big=i%4==0;r0=R-(120 if big else 66);c.set_line_width(26 if big else 11);c.set_source_rgb(*((.95,.16,.08) if i<2 else (.96,.96,.93)));c.move_to(cx+r0*math.cos(a),cy+r0*math.sin(a));c.line_to(cx+R*math.cos(a),cy+R*math.sin(a));c.stroke()
    c.set_line_width(9);c.set_source_rgb(.96,.96,.93);c.arc(cx,cy,R+22,A(0),A(1));c.stroke()
    a=A(0);txt(c,'E',cx+(R-205)*math.cos(a),cy+(R-205)*math.sin(a),'sb',150,(.96,.96,.93));a=A(1);txt(c,'F',cx+(R-205)*math.cos(a),cy+(R-205)*math.sin(a),'sb',150,(.96,.96,.93));txt(c,'1/2',cx,cy-R+215,'sb',104,(.96,.96,.93))
    x,y=cx-62,cy-300;c.set_source_rgb(.98,.62,.12);c.rectangle(x,y,84,132);c.fill();c.rectangle(x-14,y+132,112,16);c.fill();c.set_source_rgb(.006,.007,.008);c.rectangle(x+16,y+16,52,40);c.fill();c.set_source_rgb(.98,.62,.12);c.set_line_width(13);c.move_to(x+84,y+70);c.line_to(x+108,y+70);c.line_to(x+108,y+118);c.curve_to(x+112,y+134,x+134,y+134,x+134,y+112);c.line_to(x+134,y+46);c.line_to(x+106,y+14);c.stroke()
    cv2.imwrite(f'{O}/gauge.png',arr(s,W,H))
    s,c=ctx(1200,300,(.012,.10,.045));txt(c,'DIESEL',600,150,'xb',210,(.95,.95,.93),14);cv2.imwrite(f'{O}/diesel.png',arr(s,1200,300));print('tex ok')
