"""All words and numbers, drawn flat over the photographs: label + big number, a row of 100 ticks, word-timed captions, tags, sources, the AI tag."""
import json,math,os,numpy as np,cairocffi as C,cv2
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920
WH,AM,GR,SO=(1,1,1),(1,.80,.34),(.62,.93,.66),(.88,.90,.93)
# scene, from, to (seconds)
CUT=[('A',0,5.85),('B',5.85,14.0),('C',14.0,22.95),('D',22.95,30.85),('F',30.85,38.85),('E',38.85,46.1),('A2',46.1,END)]
SRC=[(0,"Source: BEA, November 2026. All US households together, after taxes."),(5.95,"Source: BEA, Personal Income and Outlays, November 2026"),(14.05,"Source: BEA price index, Nov 2026. Average of everything, not just eggs."),(23.05,"Source: BEA price index, November 2026"),(25.95,"Sources: BEA (PCE), Statistics Canada (CPI). The two measures differ."),
 (30.95,"Simplified. Source: BEA saving rate, November 2026"),(38.95,"Example: 4.2% of $4,000 is $168. Not a target, not advice."),(46.2,"Follow for the next one"),(END-.5,"Source: BEA, November 2026. All US households together, after taxes.")]
# scene, still x,y (0..1), from, to, words, label offset
TAGS=json.load(open(H+'/tags.json')) if os.path.exists(H+'/tags.json') else []
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def pill(c,x,y,w,h,r,col):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path();c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
def mid(c,s,y,f,z,col,a=1,cx=540,mx=990):
    q=tw(c,s,f,z)
    if q>mx:z*=mx/q;q=mx
    put(c,s,cx-q/2,y,f,z,col,a)
def ticks(c,n,a,y=520):
    """100 ticks = $100; n of them still lit"""
    for i in range(100):
        k=min(1,max(0,n-i));x=94+i*9.0;h=40+(6 if i<4.2 else 0);col=tuple(p*k+q*(1-k) for p,q in zip(AM,WH));c.rectangle(x,y+46-h,5,h);c.set_source_rgba(*col,a*(.20+.80*k));c.fill()
def big(c,parts,y,a,cx=540):
    """parts = [(text,size,colour)] on one baseline"""
    s=[tw(c,p[0],'xb',p[1]) for p in parts];x=cx-sum(s)/2
    for p,q in zip(parts,s):put(c,p[0],x,y,'xb',p[1],p[2],a);x+=q
def hook(c,t,a=1):
    n=100-96*smooth((t-.10)/.95) if t<1.05 else 4.2;v=max(4,int(math.ceil(n-1e-6))) if t<1.05 else 4
    k=smooth((t-.80)/.30);mid(c,"From every $100 America took home",272,'sb',46,WH,a)
    q=[tw(c,x,'xb',z) for x,z in(("about ",84),(f"${v}",196),("  left",104))];x0=540-q[1]/2*(1-k)-sum(q)/2*k;xn=x0+q[0]*k;put(c,"about ",xn-q[0],462,'xb',84,WH,a*k);put(c,f"${v}",xn,462,'xb',196,AM,a);put(c,"  left",xn+q[1],462,'xb',104,WH,a*k);ticks(c,n,a,494)
def head(c,t):
    def A(t0,t1,d=.28):return ease((t-t0)/d)*(1-smooth((t-t1+.18)/.18)) if t0>0 else 1-smooth((t-t1+.18)/.18)
    def up(t0):return 26*(1-ease((t-t0)/.35))
    if t<5.95:hook(c,t,A(0,5.95))
    if 5.95<=t<9.2:
        a=A(5.95,9.2);mid(c,"Released this morning, December 23",276+up(5.95),'sb',44,WH,a);mid(c,"What came in,",400+up(6.3),'xb',92,WH,a*ease((t-6.3)/.3));mid(c,"what went out",500+up(6.6),'xb',92,AM,a*ease((t-6.6)/.3))
    if 9.2<=t<14.1:
        a=A(9.2,14.1);mid(c,"US, November compared with October",276+up(9.2),'sb',44,WH,a)
        for cx,t0,nm,v,col in((285,10.0,"Income",.3,GR),(795,12.35,"Spending",.4,AM)):
            b=a*ease((t-t0)/.3);u=smooth((t-t0-.35)/.7);mid(c,nm,372,'sb',50,WH,b,cx,440);big(c,[(f"+{v:.1f}%",138,col)],498,a*ease((t-t0-.55)/.3),cx);c.rectangle(cx-200,528,400*v/.4*u,12);c.set_source_rgba(*col,b);c.fill();c.rectangle(cx-200,528,400,12);c.set_source_rgba(1,1,1,.16*b);c.fill()
    if 14.1<=t<17.7:
        a=A(14.1,17.7);mid(c,"US prices, compared with a year ago",276+up(14.1),'sb',44,WH,a);big(c,[("+3.8%",196,AM)],478,a*ease((t-15.0)/.3))
    if 17.7<=t<23.05:
        a=A(17.7,23.05);u=smooth((t-20.2)/1.0);mid(c,"What cost $100 a year ago",276+up(17.7),'sb',44,WH,a);big(c,[(f"${100+3.8*u:.2f}",178,tuple(p*u+q*(1-u) for p,q in zip(AM,WH)))],462,a*ease((t-18.2)/.3));mid(c,"now, on average",528,'sb',44,WH,a*ease((t-21.4)/.3))
    if 23.05<=t<25.9:
        a=A(23.05,25.9);mid(c,"US prices, October to November",276+up(23.05),'sb',44,WH,a);big(c,[("+0.1%",196,WH)],478,a*ease((t-24.0)/.3))
    if 25.9<=t<30.95:
        a=A(25.9,30.95);mid(c,"Prices, compared with a year ago",276+up(25.9),'sb',44,WH,a)
        for cx,t0,t2,nm,v,col in((285,26.0,26.0,"US",3.8,SO),(795,26.4,28.6,"Canada",2.4,GR)):
            b=a*ease((t-t0)/.3);u=smooth((t-t2)/.8);mid(c,nm,372,'sb',50,WH,b,cx,440)
            if u>0:big(c,[(f"+{v*(u if nm!='US' else 1):.1f}%",138,col)],498,b*ease((t-t2)/.2),cx)
            c.rectangle(cx-200,528,400*v/3.8*u,12);c.set_source_rgba(*col,b);c.fill();c.rectangle(cx-200,528,400,12);c.set_source_rgba(1,1,1,.16*b);c.fill()
    if 30.95<=t<38.95:
        a=A(30.95,38.95);mid(c,"The whole country, added together",276+up(30.95),'sb',44,WH,a);b=a*ease((t-32.6)/.3);big(c,[("4.2%",180,AM),("  saved",96,WH)],462,b);ticks(c,100-95.8*smooth((t-31.2)/1.7),a,494)
    if 38.95<=t<46.2:
        a=A(38.95,46.2);b=ease((t-43.7)/.3);w=smooth((t-42.75)/.25);mid(c,"Say you take home",276+up(38.95),'sb',44,WH,a*(1-w));mid(c,"The same 4.2% share is",276,'sb',44,WH,a*w)
        if b<1:big(c,[("$4,000",178,WH),("  a month",72,WH)],462,a*ease((t-39.5)/.3)*(1-w))
        if b>0:big(c,[("about ",92,WH),("$170",190,AM)],466,a*b)
    if t>=46.2:
        x=smooth((t-(END-.5))/.28);a=ease((t-46.2)/.28)*(1-x)
        if a>0:mid(c,"Out of your last $100",276+up(46.2),'sb',44,WH,a);big(c,[("You kept  ",96,WH),("$?",196,AM)],462,a*ease((t-46.9)/.3))
        n=50+46*math.sin((t-46.9)*2.1-1.2) if t<END-.9 else None;q=lambda s:50+46*math.sin((s-46.9)*2.1-1.2)
        if t<46.9:n=q(46.9)*smooth((t-46.3)/.6)
        elif n is None:e=smooth((t-(END-.9))/.8);n=q(END-.9)*(1-e)+100*e
        if x>0:mid(c,"From every $100 America took home",272,'sb',46,WH,x);big(c,[("$100",196,AM)],462,x)
        ticks(c,n,ease((t-46.2)/.28),494)
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.03,.04,.06,.62));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.35,.88,.52);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.03,.04,.06,.62));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;mid(c,SRC[k][1],1563,'sb',26,(.93,.95,.98),a,540,980)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!' or n>36 or (cur[-1]['w'][-1]==',' and n>20)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b in zip(ch,ch[1:]):
        if len(b)==1 and a[-1]['line']==b[0]['line'] and a[-1]['w'][-1] not in'.?!,' and len(a)>2:b.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else END-.45;b=min(b,ch[-1]['e']+.7)
        if not a<=t<b:continue
        z=62;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.26;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>900:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=76;y0=1500-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2))
        for j,l in enumerate(L):
            q=S(l);x=540-(sum(q)+sp*(len(l)-1))/2
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<v['e']+.03;put(c,v['w'],x,y0+lh*j+6*(1-kk),'xb',z,AM if on else WH,kk*(1 if t>=v['s']-.03 else .66));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.30),ease((b-t)/.2));ax,ay=P[i];z=36;q=tw(c,txt,'xb',z);w,h=q+48,64;cx=min(1040-w/2,max(40+w/2,ax+dx));cy=min(1330,max(620,ay+dy));ex=min(cx+w/2-26,max(cx-w/2+26,ax));ey=cy+(h/2 if ay>cy else -h/2)
        c.set_line_cap(1);c.set_line_width(4);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(1,1,1,.95*k);c.stroke();c.arc(ax,ay,9*k,0,7);c.set_source_rgba(1,1,1,1);c.fill();c.arc(ax,ay,17*k,0,7);c.set_line_width(3);c.set_source_rgba(1,1,1,.8);c.stroke()
        c.save();c.translate(cx,cy);c.scale(.8+.2*k,.8+.2*k);pill(c,-w/2,-h/2,w,h,16,(.985,.98,.965,.96*k));put(c,txt,-q/2,13,'xb',z,(.07,.08,.10),k);c.restore()
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t);head(c,t);source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
