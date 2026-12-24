"""Print maps drawn in code: calculator key labels, a plain LCD, a January page. No brand, no logo, no document."""
import cairocffi as C,sys,os,math,random,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fonts import font
O='frames/tex';os.makedirs(O,exist_ok=True)
def ctx(w,h,bg):s=C.ImageSurface(C.FORMAT_RGB24,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def arr(s,w,h):s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,:3].copy()
KEYS=['MC','MR','M−','M+','÷','%','7','8','9','×','√','4','5','6','−','C','1','2','3','+','AC','0','00','.','=']
DARK=(.105,.11,.12);LITE=(.70,.70,.68);ORG=(.80,.28,.07)
def kcol(i,k):return ORG if k=='AC' else LITE if k in '0123456789.' or k=='00' else DARK
if __name__=='__main__':
    for i,k in enumerate(KEYS):
        W,H=300,220;bg=kcol(i,k);s,c=ctx(W,H,bg);c.set_font_face(font('sb'));z=128 if len(k)==1 else 88;c.set_font_size(z);e=c.text_extents(k);c.move_to(W/2-e[4]/2,H/2+z*.35);c.set_source_rgb(*((.05,.05,.06) if bg==LITE else (.93,.93,.92)));c.show_text(k);cv2.imwrite(f'{O}/k{i}.png',arr(s,W,H))
    W,H=1400,360;s,c=ctx(W,H,(.50,.545,.475));SEG=dict(zip('0123456789',('abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abcdfg')))
    def digit(x,y,w,h,d,a):
        t=h*.115;P=dict(a=(x,y,1),d=(x,y+h,1),g=(x,y+h/2,1),f=(x,y,0),e=(x,y+h/2,0),b=(x+w,y,0),c=(x+w,y+h/2,0));c.save();c.set_source_rgba(.055,.07,.065,a)
        for q in SEG[d]:
            X,Y,hor=P[q];g=t*.62
            if hor:L=[(X+g,Y),(X+g+t/2,Y-t/2),(X+w-g-t/2,Y-t/2),(X+w-g,Y),(X+w-g-t/2,Y+t/2),(X+g+t/2,Y+t/2)]
            else:L=[(X,Y+g),(X+t/2,Y+g+t/2),(X+t/2,Y+h/2-g-t/2),(X,Y+h/2-g),(X-t/2,Y+h/2-g-t/2),(X-t/2,Y+g+t/2)]
            c.move_to(*L[0]);[c.line_to(*p) for p in L[1:]];c.close_path();c.fill()
        c.restore()
    c.transform(C.Matrix(1,0,-.09,1,20,0));n='2718'
    for k in range(8):digit(120+k*156,80,98,200,'8',.045)
    for k,d in enumerate(n):digit(120+(k+4)*156,80,98,200,d,.94)
    cv2.imwrite(f'{O}/lcd.png',arr(s,W,H))
    W,H=2000,1560;s,c=ctx(W,H,(.965,.96,.94));c.set_source_rgb(.13,.22,.36);c.set_font_face(font('xb'));c.set_font_size(170);c.move_to(120,300);c.show_text('January');D0=5;gx,gy,cw,ch=100,470,257,172
    c.set_font_face(font('sb'));c.set_font_size(50)
    for i,d in enumerate(('Sun','Mon','Tue','Wed','Thu','Fri','Sat')):c.move_to(gx+i*cw+20,430);c.set_source_rgb(.38,.42,.48);c.show_text(d)
    c.set_line_width(3);c.set_source_rgb(.62,.65,.68)
    for i in range(8):c.move_to(gx+i*cw,gy);c.line_to(gx+i*cw,gy+6*ch);c.stroke()
    for j in range(7):c.move_to(gx,gy+j*ch);c.line_to(gx+7*cw,gy+j*ch);c.stroke()
    c.set_font_size(74)
    for d in range(1,32):q=d-1+D0;c.move_to(gx+(q%7)*cw+22,gy+(q//7)*ch+82);c.set_source_rgb(*((.70,.20,.14) if q%7==0 else (.13,.15,.18)));c.show_text(str(d))
    cv2.imwrite(f'{O}/cal.png',arr(s,W,H));print('tex ok')
