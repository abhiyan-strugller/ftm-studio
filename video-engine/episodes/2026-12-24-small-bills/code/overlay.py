"""All words, drawn flat over the photographs. This film's own look: a checklist. Labels carry a box that gets ticked, key words sit under a highlighter stroke,
the spoken word in the caption is highlighted too. Plus tags that follow the part, sources and the AI tag."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,HI,INK=(1,1,1),(.87,1.,.20),(.06,.07,.09)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:$')==w][k]
b0=e_('l1a')+.14;b1=word('l2','keep')-.10;b2=e_('l2')+.14;b3=e_('l3b')+.20;b4=e_('l4')+.22;b5=e_('l5b')+.16;b6=e_('l6')+.24;b7=e_('l7b')+.24
CUT=[('A',0,b0),('B',b0,b1),('G',b1,b2),('C',b2,b3),('D',b3,b4),('H',b4,b5),('I',b5,b6),('F',b6,b7),('E',b7,END)]
SRC=[(0,"Sources: Global News, Dec 22; CBC. Some branches, not all."),(b0,"Source: Canadian Centre for Cyber Security, Digital disruption checklist"),(b2,"Sources: Global News, Dec 22; Reuters, Dec 23, 2026"),(b3,"Source: Bank of Canada statement, Dec 23, 2026 (Global News, Reuters)"),
 (b4,"Bank of Canada: “adequate cash on hand.” Simplified."),(b5,"Source: Prime Minister Carney, Dec 17, 2026 (AP)"),(b6,"Source: Ready.gov, Financial Preparedness"),(b7,"Follow for the next one"),(END-.40,"Sources: Global News, Dec 22; CBC. Some branches, not all.")]
PT={k:json.load(open(f'{H}/../frames/s/points_{k}.json')) for k,_,_ in CUT if os.path.exists(f'{H}/../frames/s/points_{k}.json')}
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
TAGS=[('A',.548,.345,1.5,b0-.05,"One note left",300,70),('A',*P_('A','empty'),2.2,b0-.05,"Empty",-10,250),('C',*P_('C','slot'),s_('l3b')+.1,b3-.1,"Nothing in the slot",120,210),('D',*P_('D','band'),b3+1.0,b3+3.3,"Banded and ready",330,-40),('F',.335,.570,s_('l7b')+.35,b7-.1,"A small amount",70,185)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def pill(c,x,y,w,h,r,col):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path();c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
def marker(c,x,y,w,h,k,a,seed=1):
    """one felt-tip stroke, k = how far the pen has come"""
    if k<=0 or a<=0:return
    q=np.random.default_rng(seed);X=x+w*k;n=max(3,int(w*k/34));u=np.linspace(0,1,n);t=y+4*np.sin(u*3+seed)+q.normal(0,1.1,n);b=y+h+3*np.sin(u*2.2+seed*2)+q.normal(0,1.1,n)
    c.move_to(x-5,y+h*.16);[c.line_to(x+(X-x)*p,z) for p,z in zip(u,t)];c.curve_to(X+11,y+h*.2,X+7,y+h*.8,X,b[-1]);[c.line_to(x+(X-x)*p,z) for p,z in zip(u[::-1],b[::-1])];c.line_to(x-7,y+h*.80);c.close_path();c.set_source_rgba(*HI,a);c.fill()
def label(c,s,y,a,tick=0,x=64,z=42):
    """a checklist line: box, tick, words"""
    if a<=0:return
    c.set_line_width(5);c.set_line_join(1);c.set_line_cap(1);c.rectangle(x+3,y-33,36,36);c.set_source_rgba(1,1,1,a);c.stroke()
    if tick>0:
        L=[(x+10,y-17),(x+20,y-5),(x+48,y-47)];c.move_to(*L[0]);k=min(1,tick/.35);c.line_to(L[0][0]+(L[1][0]-L[0][0])*k,L[0][1]+(L[1][1]-L[0][1])*k)
        if tick>.35:k=(tick-.35)/.65;c.line_to(L[1][0]+(L[2][0]-L[1][0])*k,L[1][1]+(L[2][1]-L[1][1])*k)
        c.set_source_rgba(*HI,a);c.set_line_width(8);c.stroke()
    put(c,s,x+62,y,'sb',z,WH,a)
def big(c,s,y,z,a,k=None,x=64,seed=1,mx=952):
    """headline line; k given = it sits on a highlighter stroke that far along"""
    q=tw(c,s,'xb',z)
    if q>mx:z*=mx/q;q=mx
    if k is None:put(c,s,x,y,'xb',z,WH,a);return
    marker(c,x-2,y-z*.80,q+16,z*1.02,k,a,seed);c.save();c.rectangle(0,y-z*1.2,x+(q+22)*k,z*1.7);c.clip();put(c,s,x+6,y,'xb',z,INK,a);c.restore();c.save();c.rectangle(x+(q+22)*k,y-z*1.2,1100,z*1.7);c.clip();put(c,s,x+6,y,'xb',z,WH,a);c.restore()
def head(c,t):
    def A(t0,t1,d=.24):return (ease((t-t0)/d) if t0>0 else 1)*(1-smooth((t-t1+.16)/.16))
    up=lambda t0:22*(1-ease((t-t0)/.32));on=lambda t0,d=.24:ease((t-t0)/d);pen=lambda t0,d=.45:smooth((t-t0)/d)
    def hook(a,k):big(c,"Some bank branches in Canada",288,62,a);big(c,"ran short of",410,138,a);big(c,"cash",566,172,a,k,seed=3)
    if t<b0:hook(A(0,b0),pen(.12,.55))
    if b0<=t<b1:
        a=A(b0,b1);label(c,"Last week",276+up(b0),a*on(s_('l2')-.05),pen(s_('l2')+.15,.4));k=s_('l2')-.05
        if t<k:q=a*(1-on(k-.15,.14));big(c,"It started with",330+up(b0),104,q);big(c,"a checklist",468+up(b0),134,q,pen(word('l1b','checklist')-.1),seed=5)
        else:big(c,"Canada’s cyber",388+up(k),112,a*on(k));big(c,"agency said:",506+up(k),112,a*on(k+.1))
    if b1<=t<b2:
        a=A(b1,b2);label(c,"On the checklist",268+up(b1),a,pen(b1+.3,.4));big(c,"“Keep a small amount",372,86,a*on(b1+.05),None);big(c,"of emergency cash",472,86,a*on(word('l2','emergency')-.15));big(c,"in small bills.”",578,92,a*on(word('l2','in',0)-.12),pen(word('l2','small',1)-.12),seed=7)
    if b2<=t<b3:
        a=A(b2,b3);k=s_('l3b')-.08
        if t<k:q=a*(1-on(k-.15,.14));big(c,"So people did,",350+up(b2),116,q);big(c,"right before Christmas",470+up(b2),92,q*on(b2+.55))
        else:label(c,"At some branches, not all",276+up(k),a*on(k),pen(k+.15,.4));big(c,"$5s and $10s",420+up(k),142,a*on(k+.1),pen(word('l3b','5s')-.05,.55),seed=9);big(c,"ran short",556,128,a*on(word('l3b','ran')-.08))
    if b3<=t<b4:
        a=A(b3,b4);k=word('l4','and')-.10;label(c,"Bank of Canada, yesterday",268+up(b3),a,pen(b3+.3,.4))
        if t<k:q=a*(1-smooth((t-k+.30)/.28));big(c,"Demand is above",384,102,q*on(word('l4','bank')-.05));big(c,"the holiday rush",502,112,q*on(word('l4','above')-.1),pen(word('l4','above')+.1,.6),seed=11)
        else:big(c,"It has enough cash",392,100,a*on(k),pen(word('l4','enough')-.1,.6),seed=12);big(c,"to meet it",508,112,a*on(k+.35))
    if b4<=t<b5:
        a=A(b4,b5);k=word('l5b','delivery')-.22;n=word('l5a','no')-.05
        if t<k:q=a*(1-on(k-.15,.14));big(c,"Is your money gone?",340+up(b4),94,q);big(c,"No.",520,190,q*on(n,.16),pen(n+.02,.3),seed=13)
        else:label(c,"Empty machine = delivery problem",276+up(k),a*on(k),pen(word('l5b','delivery'),.4),z=40);big(c,"Your balance",414,128,a*on(word('l5b','your')-.12));big(c,"doesn’t change",546,120,a*on(word('l5b','your')-.05),pen(word('l5b',"doesn't")-.05,.55),seed=15)
    if b5<=t<b6:
        a=A(b5,b6);label(c,"Canada’s government says",268+up(b5),a,pen(b5+.35,.4));big(c,"Not a warning",394,122,a*on(word('l6','not')-.1),pen(word('l6','not'),.6),seed=17);big(c,"of an imminent attack",520,88,a*on(word('l6','that')-.05))
    if b6<=t<b7:
        a=A(b6,b7);k=s_('l7b')-.06;label(c,"In the US" if t<k else "Ready.gov tells Americans",268+up(b6),a,pen(b6+.35,.4))
        if t<k:q=a*(1-on(k-.15,.14));big(c,"Same advice,",392,132,q*on(word('l7a','same')-.15));big(c,"nothing new",522,132,q*on(word('l7a','it')-.05),pen(word('l7a',"isn't")-.05,.5),seed=19)
        else:big(c,"Keep a small amount",384,92,a*on(k));big(c,"of cash at home",498,110,a*on(word('l7b','cash')-.1),pen(word('l7b','cash'),.6),seed=21)
    if t>=b7:
        x=smooth((t-(END-.36))/.24);a=on(b7)*(1-x);big(c,"How much cash is in",330+up(b7),92,a*on(s_('l8a')+.45) if t<END-.5 else a);big(c,"your wallet",470,146,a*on(word('l8b','your')-.12),pen(word('l8b','wallet')-.15,.5),seed=23);big(c,"right now?",596,112,a*on(word('l8b','right')-.1))
        if x>0:hook(x,0)
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.03,.04,.06,.62));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.35,.88,.52);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.03,.04,.06,.62));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;s=SRC[k][1];z=26;q=tw(c,s,'sb',z)
    if q>980:z*=980/q;q=980
    put(c,s,540-q/2,1561,'sb',z,(.94,.95,.98),a)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!:' or n>34 or (cur[-1]['w'][-1]==',' and n>18)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b in zip(ch,ch[1:]):
        if len(b)==1 and a[-1]['line']==b[0]['line'] and a[-1]['w'][-1] not in'.?!,:' and len(a)>2:b.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else END-.40;b=min(b,ch[-1]['e']+.7)
        if not a<=t<b:continue
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.30;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>880:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=82;y0=1494-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2))
        for j,l in enumerate(L):
            q=S(l);x=540-(sum(q)+sp*(len(l)-1))/2;y=y0+lh*j+6*(1-kk)
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<v['e']-.03
                if on:pill(c,x-9,y-z*.83,qq+18,z*1.10,11,(*HI,kk*ease((t-v['s']+.03)/.07)))
                put(c,v['w'],x,y,'xb',z,INK if on else WH,kk*(1 if t>=v['s']-.03 else .72));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.30),ease((b-t)/.2));ax,ay=P[i];z=34;q=tw(c,txt,'xb',z);w,h=q+44,60;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1320,max(650,ay+dy));ex=min(cx+w/2-26,max(cx-w/2+26,ax));ey=cy+(h/2 if ay>cy else -h/2)
        c.set_line_cap(1);c.set_line_width(4);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(1,1,1,.95*k);c.stroke();c.arc(ax,ay,9*k,0,7);c.set_source_rgba(*HI,1);c.fill();c.arc(ax,ay,17*k,0,7);c.set_line_width(3);c.set_source_rgba(1,1,1,.85);c.stroke()
        c.save();c.translate(cx,cy);c.scale(.8+.2*k,.8+.2*k);pill(c,-w/2,-h/2,w,h,10,(.985,.98,.965,.96*k));put(c,txt,-q/2,12,'xb',z,INK,k);c.restore()
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t);head(c,t);source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
