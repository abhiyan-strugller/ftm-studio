"""All words, drawn flat over the photographs. This film's own look: dark enamel plates with a cream line, four screws and chipped edges, like a sign on a pump house. Cream = the plain fact, yellow = the one number to remember."""
import json,math,os,numpy as np,cairocffi as C,cv2
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,INK,YEL,PLT,MRK=(.985,.97,.92),(.055,.062,.060),(1.,.775,.175),(.040,.088,.088),(1.,.775,.175)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
w_=word;mid=lambda a,b:(e_(a)+s_(b))/2
cB,cU,cC,cD,cE,cR,cV,cY=mid('l1b','l2'),mid('l2','l3a'),mid('l3a','l3b'),mid('l3b','l4'),mid('l4','l5a'),mid('l5b','l6a'),mid('l6b','l7'),mid('l7','l8');cW=w_('l5a','and')-.12;cX=w_('l7','in')-.14;CT=[cB,cU,cC,cD,cE,cW,cR,cV,cX,cY];cz=END-.42
# A the drum jumps | B 42 jugs fill | U one jug close | C two coins | D price sign | E the drum trembles | W the water around it | R up fast, down like a feather | V jugs, other side | X price sign close | Y = A again, the feather lands
NM='ABUCDEWRVXY';CUT=[(NM[i],([0]+CT)[i],(CT+[END])[i]) for i in range(len(NM))]
BASE=dict(U='B',V='B',E='A',W='A',R='A',Y='A',X='D');b_=lambda s:BASE.get(s,s)
jS,jE=w_('l2','went')-.15,w_('l2','gallons')+.05;jt=lambda k:jS+(jE-jS-.42)*k/41            # jugs start to fill one after the other
k0,k1=w_('l3b','$2')+.16,w_('l3b','$2')+.50                # the coins land
tt=lambda i:w_('l4','jump')+.02+.27*i                      # the number tiles drop in
rU,rD,rE=w_('l6a','up')-.02,w_('l6a','comes')+.05,s_('l6b')+4.2    # the drum goes up, starts to sink, is down
S0="Brent crude, settled at $90.33 on Dec 31, 2026.\nSource: CNBC. Not a forecast"
SRC=[(0,S0),(cB,"Brent: +$6.01 on Dec 31, 2026. Source: CNBC. A barrel is\na unit, 42 US gallons. A real steel drum holds about 55"),(cU,"Our math: $6.01 / 42 gallons = 14.3 cents.\nMath, not a forecast"),(cC,"Our math: 14.3 cents x 15 gallons = $2.15.\nPumps often move later, and not by the full amount"),(cD,"Forecasts for Jan 2, 2027: 7 cents, to 151.9 (En-Pro, via\nCityNews). 6 cents, to 152.9 (Canadians for Affordable Energy)"),(cE,"Source: CNBC, Dec 31, 2026"),(cW,"Sources: Investing.com, Daily Pioneer, Jan 2026/27.\nOil trades again Sunday, 6 p.m. New York time"),(cR,"Source: St. Louis Fed, August 2026.\nWeekly US prices, January 1991 to July 2026"),(cV,"Our math: $1 / 42 US gallons = 2.4 cents,\nif all of it reaches the pump"),(cX,"Our math: US$1 / 159 litres, at 69 US cents per Canadian\ndollar = 0.9 Canadian cents, plus sales tax"),(cY,"Station prices differ. General information,\nnot financial advice"),(cz,S0)]
SRC[6]=(cW,"Sources: Investing.com, FinanceFeeds, January 2027.\nOil trades again Sunday, 6 p.m. New York time")
PT={}
for k,f in dict(A='A',B='Bf',C='Cf',D='Df').items():
    for d in('s','t'):
        p=f'{H}/../frames/{d}/points_{f}.json'
        if os.path.exists(p):PT[k]=json.load(open(p));break
for k,v in BASE.items():PT[k]=PT.get(v,{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, offset, colour
TAGS=[('B',*P_('B','side'),jS+.10,cU-.30,lambda t:"%d gallon%s"%(max(1,min(42,1+sum(t>=jt(k)+.30 for k in range(1,42)))),"" if t<jt(1)+.30 else "s"),-60,-185,YEL),('C',*P_('C','c0'),k1+.35,cD-.35,"Blank example coins",120,-215,YEL),('D',*P_('D','bl0'),s_('l4')+.35,cE-.35,"Example sign",250,215,YEL)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):h=max(h,1);r=max(.1,min(r,w/2,h/2));c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
# ---------------- the plates. rows: ('t',text,size,colour,from) plain line | ('n',text,size,colour,from) the big one
A0=[('n',"Oil jumped 7%",122,YEL,-9),('t',"in one day",70,WH,-9)]
REC=[(0,s_('l1b')-.10,A0),
 (s_('l1b')-.10,cB,[('t',"What it does to your tank:",62,WH,s_('l1b')-.05),('n',"Less than you’d think",84,YEL,w_('l1b','less')-.32)]),
 (cB,cU,[('t',"Thursday: +$6 a barrel",64,WH,w_('l2','went')-.25),('n',"1 barrel = 42 gallons",84,YEL,w_('l2','one')-.10)]),
 (cU,cC,[('t',"$6 split over 42 gallons",62,WH,s_('l3a')-.05),('n',"About 14¢ a gallon",92,YEL,w_('l3a','about')-.05)]),
 (cC,cD,[('n',"About $2 a tank",104,YEL,w_('l3b','$2')-.02),('t',"15 gallons, if all of it is passed on",52,WH,w_('l3b','on')-.05)]),
 (cD,cE,[('t',"Toronto area, this morning",62,WH,w_('l4','toronto')-.10),('n',"About +7¢ a litre",96,YEL,w_('l4','7')-.15),('t',"expected at most stations",54,WH,w_('l4','7')+.05)]),
 (cE,cW,[('t',"Why did oil jump?",64,WH,s_('l5a')-.05),('n',"Worry about new strikes",78,YEL,w_('l5a','worried')-.10)]),
 (cW,cR,[('t',"New Year’s Day: new strikes",58,WH,w_('l5a','new',1)-.10),('t',"Oil trading: closed",58,WH,s_('l5b')-.05),('n',"Opens Sunday evening",84,YEL,w_('l5b','starts')-.10)]),
 (cR,s_('l6b')-.15,[('n',"Gas: up fast,",100,YEL,w_('l6a','gas')-.08),('n',"down like a feather",84,WH,w_('l6a','comes')-.05)]),
 (s_('l6b')-.15,cV,[('t',"35 years of prices:",62,WH,w_('l6b','checked')-.25),('t',"the pump reacts",62,WH,w_('l6b','pump')-.15),('n',"faster on the way up",86,YEL,w_('l6b','faster')-.10)]),
 (cV,cX,[('t',"Remember this:",60,WH,w_('l7','remember')-.10),('t',"$1 on a barrel of oil",64,WH,w_('l7','$1')-.10),('n',"≈ 2.4¢ a gallon",106,YEL,w_('l7','little')-.10)]),
 (cX,cY,[('t',"In Canada: $1 on a barrel",60,WH,w_('l7','in')-.05),('n',"≈ 1¢ a litre",112,YEL,w_('l7','about')-.05)]),
 (cY,cz,[('t',"What does gas cost",66,WH,w_('l8','what')-.12),('n',"where you are?",100,YEL,w_('l8','where')-.12)]),(cz,END+1,A0)]
REC=[(max(t0,min(l[4] for l in L)-.10) if t0 else 0,t1,L) for t0,t1,L in REC[:-1]]+REC[-1:];REC=[(a,(REC[i+1][0] if i+1<len(REC) and REC[i+1][0]-b<.3 and not any(abs(b-c)<.01 for c in CT) else b),L) for i,(a,b,L) in enumerate(REC)]      # a plate comes with its first line, never empty
start=lambda l:l[4];TOP=232;LH=lambda l:l[2]*{'t':1.30,'n':1.17}[l[0]]
q_=np.random.default_rng(7)
def widths(c,L):
    o=[]
    for l in L:f='sb' if l[0]=='t' else 'xb';q=tw(c,l[1],f,l[2]);m=min(1,880/q);o.append((f,l[2]*m,q*m))
    return o
def chip(c,x,y,r,sd):
    R=np.random.default_rng(sd);n=9
    for k,(rr_,col) in enumerate(((1.,(.72,.70,.64)),(.74,(.30,.14,.06)))):
        c.new_path()
        for i in range(n):a=2*math.pi*i/n;q=r*rr_*(.65+.5*R.random());(c.move_to if i==0 else c.line_to)(x+q*math.cos(a),y+q*.8*math.sin(a))
        c.close_path();c.set_source_rgb(*col);c.fill()
def panel(c,t,r,n):
    t0,t1,L=r;a_in=1 if t0==0 else smooth((t-t0-.03)/.20);out=smooth((t-(t1-.20))/.16) if t1<END else 0
    if t0==cz:a_in=smooth((t-cz+.034)/.20);out=0
    al=a_in*(1-out)
    if al<=0:return
    Q=widths(c,L);w=max(700,max(q[2] for q in Q)+120);h=sum(LH(l) for l in L)+62;x=540-w/2;y=TOP;u=max(0,t-t0);ro=0 if t0 in(0,cz) else math.radians(2.0*(1 if n%2 else -1)*math.exp(-u*5.5)*math.cos(u*17));c.save();c.translate(540,y);c.rotate(ro);c.translate(-540,-y+(-18*(1-a_in)))
    for d in range(8):pill(c,x-d*3+5,y+13-d,w+d*6-6,h+d*4,20+d*3,(0,.01,.01,.055*al))
    c.push_group();rr(c,x,y,w,h,22);g=C.LinearGradient(x,y,x+w*.5,y+h);g.add_color_stop_rgb(0,.075,.150,.148);g.add_color_stop_rgb(.45,*PLT);g.add_color_stop_rgb(1,.026,.060,.062);c.set_source(g);c.fill();rr(c,x+1.5,y+1.5,w-3,h-3,21);c.set_line_width(3);c.set_source_rgba(.55,.66,.63,.55);c.stroke();rr(c,x+13,y+13,w-26,h-26,13);c.set_line_width(4);c.set_source_rgb(*WH);c.stroke()
    for k,(sx,sy) in enumerate(((x+31,y+31),(x+w-31,y+31),(x+31,y+h-31),(x+w-31,y+h-31))):
        g=C.RadialGradient(sx-3,sy-3,1,sx,sy,10);g.add_color_stop_rgb(0,.86,.86,.82);g.add_color_stop_rgb(1,.40,.41,.40);c.arc(sx,sy,9.5,0,7);c.set_source(g);c.fill();a=.7+k*1.1+n;c.move_to(sx-7*math.cos(a),sy-7*math.sin(a));c.line_to(sx+7*math.cos(a),sy+7*math.sin(a));c.set_line_width(2.6);c.set_source_rgb(.13,.14,.14);c.stroke()
    for k,(cx,cy,q) in enumerate(((x+w*.30+n*13%90,y+3,11),(x+w-4,y+h*.62,13),(x+w*.68-n*17%120,y+h-3,12),(x+4,y+h*.30,9))):chip(c,cx,cy,q,n*7+k)
    yy=y+31
    for l,(f,z,q) in zip(L,Q):
        h_=LH(l);a=1 if l[4]<0 else ease((t-l[4])/(.18 if l[0]=='n' else .22))
        if a>0:
            k=1 if l[4]<0 or l[0]=='t' else 1+.16*(1-a);c.save();c.translate(540,yy+h_*.5);c.scale(k,k)
            if l[0]=='n':put(c,l[1],-q/2+3,z*.363+4,f,z,(0,.02,.02),.55*a)
            put(c,l[1],-q/2,z*.363+(0 if l[0]=='n' else 10*(1-a)),f,z,l[3],a);c.restore()
        yy+=h_
    c.pop_group_to_source();c.paint_with_alpha(.965*al);c.restore()
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,8,(.045,.050,.060,.78));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(*MRK);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,8,(.045,.050,.060,.78));put(c,'AI illustration',1032-q-20,y+32,'sb',26,(1,1,1))
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=27;Q=[tw(c,s,'sb',z) for s in L];m=min(1,930/max(Q));w=max(Q)*m+40;h=33*len(L)+14;pill(c,540-w/2,1572-h,w,h,9,(.930,.925,.885,.94*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1572-h+32+33*i,'sb',z*m,(.12,.10,.09),a)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!:' or n>32 or (cur[-1]['w'][-1]==',' and n>14)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b in zip(ch,ch[1:]):
        if len(b)==1 and a[-1]['line']==b[0]['line'] and a[-1]['w'][-1] not in'.?!:' and len(a)>2:b.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else cz;b=min(b,ch[-1]['e']+.7)
        if not a<=t<b:continue
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.31;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=78;y0=1440-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-68,w,lh*len(L)+20,10,(.045,.050,.060,.86*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<v['e']-.03
                if on:pill(c,x-9,y-54,qq+18,68,5,(*MRK,kk))
                put(c,v['w'],x,y,'xb',z,INK if on else WH,kk*(1 if t>=v['s']-.03 else .74));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy,col) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.28),ease((b-t)/.16));ax,ay=P[i];txt=txt(t) if callable(txt) else txt;z=38;q=tw(c,txt,'sb',z);w,h=q+96,68;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1235,max(745,ay+dy));up=cy>ay;ex,ey=min(cx+w/2-34,max(cx-w/2+34,ax)),(cy-h/2 if up else cy+h/2)
        for lw,cc in((6.5,(0,0,0,.30*k)),(3.6,(1,1,1,.97*k))):c.new_path();c.set_line_cap(1);c.set_line_width(lw);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(*cc);c.stroke()
        c.arc(ax,ay,9*k,0,7);c.set_source_rgba(1,1,1,k);c.fill_preserve();c.set_line_width(4);c.set_source_rgba(*col,k);c.stroke()
        pill(c,cx-w/2+3,cy-h/2+5,w,h,6,(0,0,0,.28*k));pill(c,cx-w/2,cy-h/2,w,h,12,(*PLT,.97*k));rr(c,cx-w/2+5,cy-h/2+5,w-10,h-10,8);c.set_line_width(2.5);c.set_source_rgba(*WH,.9*k);c.stroke();c.arc(cx-w/2+36,cy,8,0,7);c.set_source_rgba(*col,k);c.fill();put(c,txt,cx-w/2+62,cy+14,'sb',z,WH,k)
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for n,r in enumerate(REC):
        if r[0]<=t<r[1]:panel(c,t,r,n)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
