"""Print maps drawn in code: keypad digits, a plain status glyph for the card reader, mailbox numbers, an invented stamp. No brand, no logo, no document."""
import cairocffi as C,sys,os,math,random,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fonts import font
O='frames/tex';os.makedirs(O,exist_ok=True)
def ctx(w,h,bg):s=C.ImageSurface(C.FORMAT_RGB24,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def arr(s,w,h):s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,:3].copy()
def txt(c,t,x,y,f,z,col):c.set_font_face(font(f));c.set_font_size(z);e=c.text_extents(t);c.move_to(x-e[4]/2,y+z*.35);c.set_source_rgb(*col);c.show_text(t)
KEYS=['1','2','3','4','5','6','7','8','9','*','0','#','x','<','o']
if __name__=='__main__':
    for i,k in enumerate(KEYS):
        W,H=300,220;bg=(.16,.17,.18);s,c=ctx(W,H,bg)
        if k in 'x<o':
            col=dict(zip('x<o',((.62,.08,.06),(.72,.50,.08),(.10,.46,.22))))[k];c.set_source_rgb(*col);c.paint();c.set_source_rgb(.95,.95,.93);c.set_line_width(16);c.set_line_cap(1)
            if k=='x':[(c.move_to(150-a,110-38),c.line_to(150+a,110+38),c.stroke()) for a in(38,-38)]
            elif k=='<':c.move_to(165,70);c.line_to(125,110);c.line_to(165,150);c.stroke()
            else:c.arc(150,110,40,0,7);c.stroke()
        else:txt(c,k,150,110,'sb',124,(.93,.93,.92))
        cv2.imwrite(f'{O}/k{i}.png',arr(s,W,H))
    W,H=900,520;s,c=ctx(W,H,(.80,.86,.86));g=C.LinearGradient(0,0,W,H);g.add_color_stop_rgb(0,.86,.91,.90);g.add_color_stop_rgb(1,.70,.78,.79);c.set_source(g);c.paint();c.set_source_rgb(.72,.05,.04);c.arc(450,230,150,0,7);c.fill();c.set_source_rgb(.96,.97,.96);c.set_line_width(38);c.set_line_cap(1)
    for a in(62,-62):c.move_to(450-a,230-62);c.line_to(450+a,230+62);c.stroke()
    for i in range(3):c.set_source_rgba(.25,.32,.34,.55);c.rectangle(330+i*90,440,60,14);c.fill()
    cv2.imwrite(f'{O}/lcd.png',arr(s,W,H))
    s,c=ctx(W,H,(.74,.80,.80));g=C.LinearGradient(0,0,W,H);g.add_color_stop_rgb(0,.80,.86,.85);g.add_color_stop_rgb(1,.62,.70,.71);c.set_source(g);c.paint();c.set_source_rgb(.72,.42,.03)
    for i in range(3):c.arc(300+i*150,250,40,0,7);c.fill()
    cv2.imwrite(f'{O}/lcd2.png',arr(s,W,H))
    for n in range(1,50):s,c=ctx(260,160,(.10,.095,.085));txt(c,str(n),130,80,'sb',104,(.90,.84,.68));cv2.imwrite(f'{O}/n{n}.png',arr(s,260,160))
    W,H=520,620;s,c=ctx(W,H,(.95,.945,.92));c.rectangle(44,44,W-88,H-88);g=C.LinearGradient(0,44,0,H);g.add_color_stop_rgb(0,.17,.34,.47);g.add_color_stop_rgb(1,.62,.74,.78);c.set_source(g);c.fill();c.set_source_rgb(.95,.96,.95);c.move_to(44,470);c.curve_to(180,400,330,500,W-44,430);c.line_to(W-44,H-44);c.line_to(44,H-44);c.fill();c.set_source_rgb(.08,.27,.20)
    for k in range(4):y=150+k*72;w=54+k*34;c.move_to(260,y-60);c.line_to(260+w,y+58);c.line_to(260-w,y+58);c.close_path();c.fill()
    c.rectangle(246,420,28,46);c.fill();R=random.Random(3);c.set_source_rgb(.97,.97,.97)
    for _ in range(60):c.arc(R.uniform(60,W-60),R.uniform(60,H-120),R.uniform(2,6),0,7);c.fill()
    cv2.imwrite(f'{O}/stamp.png',arr(s,W,H));print('tex ok')
