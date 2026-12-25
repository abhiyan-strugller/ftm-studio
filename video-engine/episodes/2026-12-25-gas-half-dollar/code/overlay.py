"""All words, drawn flat over the photographs. This film's own look: the counter of an old fuel pump. A dark housing, white digits on turning drums, the last drum in red; captions with an amber word."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,AMB,RED,GRY,GRN=(1,1,1),(1.,.74,.26),(.80,.10,.07),(.80,.85,.87),(.50,.92,.66)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
w_=word;mid=lambda a,b:(e_(a)+s_(b))/2
c1,c2,c3,c4,c5,c6,c7,c8,c9,c10=mid('l1','l2a'),mid('l2a','l2b'),mid('l2b','l3a'),mid('l3a','l3b'),mid('l3b','l4a'),mid('l4a','l4b'),mid('l4b','l5'),mid('l5','l6a'),mid('l6a','l6b'),mid('l6b','l7');cz=END-.30
# A pump, B nozzle, G gauge, C valve, S pump close, D truck, T tank close, E parcels, F fuel can in snow, R nozzle close, Q pump again, Z = first frame
CUT=[('A',0,c1),('B',c1,c2),('G',c2,c3),('C',c3,c4),('S',c4,c5),('D',c5,c6),('T',c6,c7),('E',c7,c8),('F',c8,c9),('R',c9,c10),('Q',c10,cz),('Z',cz,END)]
S0="Source: AAA, Dec 17 and 24, 2026. US average,\nregular gas. A month ago: $3.61"
SRC=[(0,S0),(c1,"Source: AAA, Dec 24, 2026. Regular gas.\nA year ago: $2.85"),(c2,"Our math: 15 gallons x 50¢ (AAA averages).\nThe gauge is an illustration"),(c3,"Sources: AAA (US average, May 21, 2026);\nNPR on the Strait of Hormuz"),(c4,"Sources: AAA; NPR, Dec 24, 2026"),(c5,"Sources: AAA, via NPR and Bloomberg, Dec 24, 2026"),(c6,"Sources: AAA, via NPR and Bloomberg, Dec 24, 2026.\nA year ago: $3.59 a gallon"),(c7,"Source: NPR, Dec 24, 2026.\nSimplified: stores don’t always pass the cost on"),(c8,"Source: CAA daily averages, December 2026\nagainst the same days in 2025. Canadian dollars"),(c9,"Source: Department of Finance Canada.\nThe full 10¢ a litre returns on April 1, 2027"),(c10,"Averages. Your station can be higher or lower"),(cz,S0)]
PT={}
for k in 'ABGCDEFSRT':
    p=f'{H}/../frames/s/points_{k}.json'
    if not os.path.exists(p):p=p.replace('/s/','/t/')
    if os.path.exists(p):PT[k]=json.load(open(p))
BASE=dict(Q='A',Z='A');b_=lambda s:BASE.get(s,s)
for a,b in BASE.items():PT[a]=PT.get(b,{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
tf=w_('l1','50')-.05
lcdp=lambda u,v:tuple((1-v)*((1-u)*P_('A','q0')[i]+u*P_('A','q1')[i])+v*((1-u)*P_('A','q3')[i]+u*P_('A','q2')[i]) for i in(0,1))
# scene, spot x, y, from, to, words, offset, lamp colour
TAGS=[('A',*lcdp(.62,.97),-1,1.38,"A month ago",40,150,AMB),('Z',*lcdp(.62,.97),cz-1,END+9,"A month ago",40,150,AMB),('A',*lcdp(.62,.97),1.42,tf-.02,"Christmas Eve",40,150,RED),('A',*lcdp(.62,.97),tf+.05,w_('l1','last')+.02,"Last Christmas",40,150,AMB),('A',*lcdp(.62,.97),w_('l1','last')+.55,c1-.28,"This Christmas",40,150,RED),
 ('B',*P_('B','noz'),c1+.55,c2-.28,"Regular, 87 octane",-120,250,AMB),('C',*P_('C','wheel'),c3+1.0,c4-.28,"Oil pipeline valve",120,470,RED),
 ('D',P_('D','lab')[0]+.01,P_('D','lab')[1]+.052,w_('l4a','never')-.05,c6-.28,"Diesel tank",-150,240,AMB),
 ('R',*P_('R','noz'),c9+.55,w_('l6b','half')-.1,"Now: 0¢ excise tax",-60,250,GRN),('R',*P_('R','noz'),w_('l6b','half')+.15,c10-.28,"From Feb 1: 5¢ a litre",-60,250,RED)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
# ---------------- counter: rows are ('t', text, size, font, colour, from) or ('d', digits, size, from, direction)
A0=[('t',"Cheapest gas",100,'xb',WH,-9),('t',"since March",100,'xb',WH,-9)]
REC=[(0,c1,A0+[('t',"Still 50¢ more",92,'xb',AMB,1.55),('t',"than last Christmas",56,'sb',WH,1.70)]),
 (c1,c2,[('t',"US average, Christmas Eve",50,'sb',GRY,s_('l2a')-.05),('d',"$3.35",190,w_('l2a','$3.35')-.45,1),('t',"a gallon of regular",50,'sb',WH,w_('l2a','$3.35')+.1)]),
 (c2,c3,[('t',"Filling a 15-gallon tank",50,'sb',GRY,s_('l2b')-.05),('d',"+$7.50",190,w_('l2b','$7.50')-.50,1),('t',"more than last Christmas",50,'sb',WH,w_('l2b','more')-.05)]),
 (c3,c4,[('t',"War with Iran",84,'xb',WH,w_('l3a','war')-.15),('t',"choked off a key oil shipping lane",50,'sb',GRY,w_('l3a','choked')-.10),('d',"$4.56",168,w_('l3a','may')-.10,1),('t',"US average in May",50,'sb',WH,w_('l3a','may')+.1)]),
 (c4,c5,[('t',"More oil getting out",76,'xb',WH,s_('l3b')-.05),('t',"Prices coming down",76,'xb',GRN,w_('l3b','prices')-.10)]),
 (c5,c6,[('t',"The price most drivers",74,'xb',WH,w_('l4a',"here's")-.05),('t',"never look at",92,'xb',AMB,w_('l4a','never')-.12)]),
 (c6,c7,[('t',"Diesel, US average",50,'sb',GRY,s_('l4b')-.05),('d',"$4.99",190,w_('l4b','below')-.30,-1),('t',"under $5: first time since July",50,'sb',WH,w_('l4b','first')-.1),('t',"Still $1.40 more than a year ago",54,'xb',AMB,w_('l4b','$1.40')-.12)]),
 (c7,c8,[('t',"You may never buy diesel.",70,'xb',WH,s_('l5')-.05),('t',"The trucks do.",96,'xb',AMB,w_('l5','trucks')-.10)]),
 (c8,c9,[('t',"Canada, this month: around",50,'sb',GRY,s_('l6a')-.05),('d',"$1.40",190,w_('l6a','$1.40')-.50,1),('t',"a litre, about 15¢ more",56,'xb',WH,w_('l6a','15')-.15),('t',"than last December",50,'sb',WH,w_('l6a','last')-.10)]),
 (c9,c10,[('t',"Canada’s federal excise tax on gas:",50,'sb',GRY,w_('l6b','federal')-.10),('t',"paused",118,'xb',GRN,w_('l6b','paused')-.12),('t',"Half is back on February 1",60,'xb',AMB,w_('l6b','half')-.10)]),
 (c10,cz,[('t',"What does it cost",92,'xb',WH,s_('l7')-.02),('t',"where you live?",92,'xb',AMB,w_('l7','where')-.15)]),(cz,END+1,A0)]
LH=lambda r:r[2]*1.17 if r[0]=='t' else r[2]*1.22
PAD=28;TOP=226;CW=.70
def dwidth(c,s,h):return sum(h*CW+8 if ch.isdigit() else (h*.24 if ch=='.' else tw(c,ch,'xb',h*.80)+h*.10) for ch in s)
def drums(c,s,cx,y,h,t,t0,di,a):
    """white digits on turning drums, the last one on a red drum"""
    x=cx-dwidth(c,s,h)/2;dg=[i for i,ch in enumerate(s) if ch.isdigit()];n=0
    for i,ch in enumerate(s):
        if not ch.isdigit():
            if ch=='.':c.new_path();c.arc(x+h*.12-4,y+h*.90,h*.065,0,7);c.set_source_rgba(1,1,1,a);c.fill();x+=h*.24
            else:put(c,ch,x+h*.03,y+h*.79,'xb',h*.80,WH,a);x+=tw(c,ch,'xb',h*.80)+h*.10
            continue
        w=h*CW;last=i==dg[-1];u=(t-t0)/(.62+.16*n);k=1-(1-min(1,max(0,u)))**2.6;pos=int(ch)-di*(1-k)*(5+4*n);n+=1
        c.save();rr(c,x,y,w,h,h*.09);c.clip();c.set_source_rgba(*((.72,.075,.05) if last else (.035,.040,.045)),a);c.paint();f0=math.floor(pos);fr=pos-f0;z=h*.90
        for q in(-1,0,1,2):
            d=str((f0+q)%10);off=(q-fr)
            if abs(off)<1.25:sq=1-.22*min(1,abs(off))**2;tx=tw(c,d,'xb',z);c.save();c.translate(x+w/2,y+h/2+math.sin(max(-1.5,min(1.5,off*1.12)))*h*.93);c.scale(1,sq);put(c,d,-tx/2,z*.362,'xb',z,WH,a);c.restore()
        g=C.LinearGradient(0,y,0,y+h)
        for p,v in((0,.80),(.16,.36),(.36,.0),(.64,.0),(.84,.36),(1,.82)):g.add_color_stop_rgba(p,0,0,0,v*a)
        c.set_source(g);c.paint();g=C.LinearGradient(0,y+h*.20,0,y+h*.48);g.add_color_stop_rgba(0,1,1,1,0);g.add_color_stop_rgba(.5,1,1,1,.13*a);g.add_color_stop_rgba(1,1,1,1,0);c.set_source(g);c.paint();c.restore()
        rr(c,x+1,y+1,w-2,h-2,h*.09);c.set_line_width(2.5);c.set_source_rgba(.55,.60,.63,.55*a);c.stroke();x+=w+8
def panel(c,t,r):
    t0,t1,L=r;full=t0 in(0,cz);out=smooth((t-(t1-.18))/.18) if t1<END else 0;al=1-out;hh=0;W=0;Y=[]
    for l in L:
        tr=l[5] if l[0]=='t' else l[3];u=1 if tr<0 else smooth((t-tr)/.20);Y.append((hh,u));hh+=LH(l)*u;w=(min(896,tw(c,l[1],l[3],l[2])) if l[0]=='t' else dwidth(c,l[1],l[2]));W=max(W,w)
    if hh<2:return
    h=hh+PAD*2*min(1,hh/60);x=540-W/2-38;w=W+76;y=TOP-22*out
    for d in range(6):pill(c,x-d*3,y+8-d,w+d*6,h+d*4,26+d*2,(0,0,0,.045*al))
    rr(c,x,y,w,h,24);g=C.LinearGradient(0,y,0,y+h);g.add_color_stop_rgba(0,.075,.105,.125,.90*al);g.add_color_stop_rgba(1,.025,.040,.050,.90*al);c.set_source(g);c.fill_preserve();c.set_line_width(3);g=C.LinearGradient(0,y,0,y+h);g.add_color_stop_rgba(0,.78,.84,.87,.70*al);g.add_color_stop_rgba(.5,.35,.42,.46,.45*al);g.add_color_stop_rgba(1,.55,.62,.66,.55*al);c.set_source(g);c.stroke()
    c.save();rr(c,x+2,y+2,w-4,h-4,22);c.clip()
    for l,(yy,u) in zip(L,Y):
        if u<=0:continue
        yb=y+PAD+yy
        if l[0]=='t':
            z=l[2];q=tw(c,l[1],l[3],z)
            if q>896:z*=896/q;q=896
            put(c,l[1],540-q/2,yb+LH(l)*.80+(1-u)*16,l[3],z,l[4],al*u**2)
        else:drums(c,l[1],540,yb+l[2]*.09,l[2],t,l[3],l[4],al*u)
    c.restore()
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.02,.05,.07,.74));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.35,.88,.52);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.02,.05,.07,.74));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=26;Q=[tw(c,s,'sb',z) for s in L];m=min(1,940/max(Q));w=max(Q)*m+40;h=32*len(L)+14;pill(c,540-w/2,1572-h,w,h,16,(.02,.05,.07,.86*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1572-h+31+32*i,'sb',z*m,(.95,.97,.98),a)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!:' or n>32 or (cur[-1]['w'][-1]==',' and n>18)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b in zip(ch,ch[1:]):
        if len(b)==1 and a[-1]['line']==b[0]['line'] and a[-1]['w'][-1] not in'.?!,:' and len(a)>2:b.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else cz;b=min(b,ch[-1]['e']+.7,min([q for _,q,_ in CUT if q>ch[-1]['e']-.05] or [END]))
        if not a<=t<b:continue
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.29;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=76;y0=1444-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-66,w,lh*len(L)+20,26,(.02,.05,.07,.82*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<max(v['e'],v['s']+.12)-.03;put(c,v['w'],x,y,'xb',z,AMB if on else WH,kk*(1 if t>=v['s']-.03 else .72));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy,col) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.28),ease((b-t)/.16));ax,ay=P[i];z=35;q=tw(c,txt,'xb',z);w,h=q+86,64;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1270,max(760,ay+dy));up=cy>ay;ex=min(cx+w/2-34,max(cx-w/2+34,ax));ey=cy-h/2 if up else cy+h/2
        c.new_path();c.set_line_cap(1);c.set_line_width(3.4);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(1,1,1,.92*k);c.stroke();c.arc(ax,ay,8*k,0,7);c.set_source_rgba(1,1,1,k);c.fill();c.arc(ax,ay,18*k,0,7);c.set_line_width(3);c.set_source_rgba(1,1,1,.8*k);c.stroke()
        pill(c,cx-w/2,cy-h/2,w,h,14,(.02,.05,.07,.90*k));lc=tuple(min(1,v*1.2+.04) for v in col);pill(c,cx-w/2+20,cy-15,22,30,5,(*lc,k));c.set_line_width(2);c.move_to(cx-w/2+20,cy);c.line_to(cx-w/2+42,cy);c.set_source_rgba(0,0,0,.45*k);c.stroke();put(c,txt,cx-w/2+58,cy+12.5,'xb',z,WH,k)
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
