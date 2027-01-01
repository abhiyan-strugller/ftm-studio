"""All words of this film: round letters printed straight on the picture with a soft dark glow behind them, no boxes. Every number wears the colour of its thing: white price, magenta random number, lime counter, violet key, copper-orange power."""
import math,functools,numpy as np,cv2,cairocffi as C
from fonts import font
import film as Z
from film import s_,e_,w_,B,E,FR,sm
END=FR/30;W_,H_=1080,1920;TL=Z.TL
WH,OG,MG,LM,VI,RD,GY=(1.,.97,.93),(1.,.56,.24),(1.,.38,.70),(.74,1.,.36),(.76,.62,1.),(1.,.27,.22),(.88,.85,.86)
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1,dark=1.,halo=0,rnd=0):
    """letters with a soft dark glow; rnd = extra roundness"""
    if a<=.01:return
    c.set_font_face(font(f));c.set_font_size(z);c.new_path();c.move_to(x,y);c.text_path(s);p=c.copy_path();c.set_line_join(1);k=max(.55,min(1.5,z/90))
    g=rnd and a<.995                                    # fade letter and roundness together, otherwise the inner outlines show
    if g:c.push_group()
    c.new_path();c.append_path(p);c.set_source_rgba(*[.10+.90*q if halo else q for q in col],1 if g else a);c.fill_preserve()
    if rnd:c.set_line_width(rnd);c.stroke()
    c.new_path()
    if g:c.pop_group_to_source();c.paint_with_alpha(a)
# rows: (text or fn(t), size, colour, from, font)
R_=lambda s,z,t0,col=WH,f='rr':(s,z,col,t0,f)
N=lambda s,z,t0,col:(s,z,col,t0,'rd')
w0=lambda *a:w_(*a)-.10
REC=[(B['S2a'],E['S2a'],[R_("one of them is",56,s_('l2a')+.02,GY),N("in your bank card",112,w0('l2a','in'),WH)]),
 (B['S2b'],w0('l2c','right')-.05,[N("no battery",150,w0('l2b','no'),OG)]),(w0('l2c','right')-.05,E['S2c'],[R_("right now",60,w0('l2c','right'),GY),N("switched off",138,w0('l2c','switched'),GY)]),
 (B['S3'],w0('l3b',"let's")-.05,[N("What wakes it up?",108,w0('l3a','so'),WH)]),(w0('l3b',"let's")-.05,E['S3'],[N("one coffee",126,w0('l3b','buy'),OG)]),
 (B['S4'],w0('l4','reader')-.05,[N("tap",170,w0('l4','you'),WH)]),(w0('l4','reader')-.05,E['S4'],[N("a small magnetic field",92,w0('l4','makes'),OG),R_("works up to about 4 cm",58,w_('l4','field.')-.25,WH)]),
 (B['S5a'],E['S5a'],[N("a loop of wire",122,w0('l5','loop'),OG)]),(B['S5b'],E['S5b'],[R_("turns the field into",56,w0('l5','into'),GY),N("power",176,w0('l5','power'),OG)]),
 (B['S6'],w0('l6a',"it's")-.05,[R_("the gold square is",56,s_('l6a'),GY),N("not the chip",130,w0('l6a',"isn't"),WH)]),(w0('l6a',"it's")-.05,E['S6'],[R_("it’s only",56,w0('l6a',"it's"),GY),N("the plug",160,w0('l6a','plug'),OG)]),
 (B['S7'],E['S7'],[N("the real chip",124,w0('l6b','real'),WH),R_("just a few millimeters wide",60,w0('l6b','tiny'),OG)]),
 (B['S8'],w0('l7','and'),[R_("the reader sends in",56,s_('l7'),GY),N("the price",138,w0('l7','price'),WH)]),(w0('l7','and'),E['S8'],[R_("and a",56,w0('l7','and'),GY),N("random number",118,w0('l7','random'),MG)]),
 (B['S9'],w_('l8','and')-.02,[R_("the chip adds",56,s_('l8'),GY),N("a counter",138,w0('l8','counter'),LM)]),(w_('l8','and')-.02,E['S9'],[N("a secret key",128,w0('l8','secret'),VI),R_("it never leaves the card",62,w0('l8','never'),WH)]),
 (B['S10a'],E['S10a'],[N("a one-time code",116,w0('l9a','code'),WH),R_("just for this coffee",64,w0('l9a','just'),OG)]),
 (B['S10b'],E['S10b'],[R_("1 of",70,s_('l9b')-.02,GY),N("18,446,744,073,",122,w_('l9b','18')-.12,OG),N("709,551,616",122,w_('l9b','18')+.02,OG),R_("possible codes",66,w_('l9b','quintillion.')-.05,WH)]),
 (B['S11'],s_('l10b')-.10,[R_("your bank has the",54,s_('l10a'),GY),N("same key, same math",100,w0('l10a','same'),VI)]),(s_('l10b')-.10,E['S11'],[R_("if they match",56,s_('l10b'),GY),N("the card is real",116,w0('l10b','card'),LM)]),
 (B['S12a'],E['S12a'],[N("pull away…",124,w0('l11','pull'),WH)]),(B['S12b'],E['S12b'],[N("dark",176,w0('l11','dark'),GY)]),
 (B['S13'],s_('l12b')-.10,[R_("the old stripe says the",54,w0('l12a','stripe'),GY),N("same thing every time",98,w0('l12a','same'),WH)]),(s_('l12b')-.10,E['S13'],[N("so a copy can pass",106,w0('l12b','copy'),WH)]),
 (B['S14'],E['S14'],[R_("the chip",56,s_('l13'),GY),N("never the same twice",100,w0('l13','never'),OG)]),
 (B['S15'],Z.FELL[0]-.30,[R_("US shops that switched to chips",60,w0('l14','shops'),GY),N("copied-card fraud",112,w0('l14','visa'),WH)]),(Z.FELL[0]-.30,e_('l14')-.08,[R_("copied-card fraud",60,Z.FELL[0]-.28,GY),N(lambda t:'−%d%%'%round(100-Z.left15(t)),210,Z.FELL[0]-.05,OG)]),(e_('l14')-.08,E['S15'],[R_("Canada, copied debit cards",60,e_('l14')-.06,GY),N(lambda t:'−%d%%'%round(100-Z.left15b(t)),210,e_('l14')-.04,OG)]),
 (B['S16'],w0('l15','usually')-.05,[R_("a US shop that",56,w0('l15','us'),GY),N("can’t read chips",116,w0('l15',"can't"),WH)]),(w0('l15','usually')-.05,E['S16'],[R_("for a fake card",56,w0('l15','usually'),GY),N("the shop usually pays",98,w0('l15','pays'),OG)]),
 (B['S17'],w0('l16','new')-.05,[N("April 1, 2027",132,w0('l16','april'),OG),R_("stripe optional on new US Mastercards",54,w0('l16','us'),WH)]),(w0('l16','new')-.05,E['S17'],[N("2033: no stripes",116,w0('l16','new'),WH),R_("that is the Mastercard plan",56,w0('l16','mastercards.'),GY)]),
 (B['S18a'],E['S18a'],[R_("in a store",56,s_('l17')+.1,GY),N("tap or insert",128,w0('l17','tap'),OG)]),
 (B['S18b'],w_('l18a','chip')-.15,[R_("typed online",60,w0('l18a','type'),GY),N("the chip sleeps",122,w0('l18a','online,')+.15,WH)]),(w_('l18a','chip')-.15,s_('l18b')-.12,[N("54%",190,w_('l18a','chip')-.12,OG),R_("of US debit card fraud losses: card not there",48,w_('l18a','chip')-.02,WH)]),(s_('l18b')-.12,E['S18b'],[N("check your statements",98,s_('l18b')-.08,OG)]),
 (B['S19a'],E['S19a'],[R_("next time",62,s_('l19')-.05,GY),N("over $4 trillion",124,w0('l19','$4'),OG),R_("a day",76,w_('l19','a')-.10,WH)])]
SRC=dict(S1a="chip cards in circulation, end of 2025. Source: EMVCo\nper person: our math, UN population 2025",S1b="chip cards in circulation, end of 2025. Source: EMVCo\nper person: our math, UN population 2025",S2a="invented card, not a real one",S2b="ordinary bank cards",S2c="ordinary bank cards",S3="$4.50 is our example",S4="a tap works at 13.56 MHz, contactless standard ISO 14443",S5a="simplified. Some cards use etched metal instead of wire",S5b="the city is a picture of the chip, not its real floor plan",S6="these contacts are used when you insert the card. ISO 7816-2",S7="shown cut open. Sizes vary by card",S8="made-up example",S9="made-up example",S10a="made-up example code",S10b="the code is 8 bytes, so 2^64. Our math",S11="simplified: a card network may check for the bank",S12a="$4.50 is our example",S12b="ordinary bank cards",S13="made-up example data",S14="made-up example codes",S15="Visa cards, fraud dollars, March 2019 vs September 2015,\nshops that finished the chip upgrade. Source: Visa",S16="since October 2015, card network rules. Copied cards used in stores;\nnot lost or stolen cards",S17="Mastercard plan for the US, announced 2021. Prepaid cards may differ",S18a="invented card and readers",S18b="made-up example",S19a="average business day, 2025, Fedwire.\nSource: Federal Reserve Financial Services",S19b="")
SRC2=[('S15',e_('l14')-.08,"losses from copied Interac debit cards,\n$142M in 2009 to $11.8M in 2015. Source: Interac"),('S18b',w_('l18a','chip')-.15,"2023, large card issuers. Source: Federal Reserve"),('S18b',s_('l18b')-.12,"made-up example")]
TAGS=[('S4','read',w_('l4','reader')-.05,E['S4']-.1,"reader",-150,150,WH),('S4','ringtag',w_('l4','magnetic')-.05,E['S4']-.1,"magnetic field",-60,-190,OG),
 ('S5a','wire',B['S5a']+.35,E['S5a']-.95,"antenna wire",-250,-170,OG),
 ('S7','chip',w_('l6b','chip')+.15,E['S7']-.1,"silicon",190,-215,WH),('S7','wire',w_('l6b','piece')-.1,E['S7']-.1,"gold wires",60,235,OG),
 ('S9','wall',w_('l8','never')-.05,E['S9']-.1,"stays inside",70,175,VI),
 ('S15','top',B['S15']+.5,Z.FELL[0]-.05,"100 copied cards",120,-190,WH),('S15','top',Z.FELL[1]+.02,e_('l14')-.05,"13 left",-190,-170,OG),('S15','top2',Z.FELL2[1]+.05,E['S15']-.05,"8 left",-60,-170,OG),
 ('S16','good',B['S16']+.35,B['S16']+1.55,"reads chips",60,190,OG),('S16','old',w_('l15',"can't")-.1,E['S16']-.1,"swipe only",-140,-190,GY),
 ('S18b','chip',w_('l18a','online,'),s_('l18b')-.1,"chip asleep",95,215,GY)]
LH=lambda r:r[1]*(1.22 if r[4]=='rr' else 1.06)
TOP=236
def rowtext(r,t):return r[0](t) if callable(r[0]) else r[0]
def panel(c,t,r):
    t0,t1,L=r;out=smooth((t-(t1-.13))/.13) if t1<END else 0;y=TOP
    for l in L:
        u=(t-l[3])/.26;z=l[1];f=l[4];s=rowtext(l,t);q=tw(c,s,f,z)
        if q>952:z*=952/q;q=952
        y+=LH(l)
        if u<=0:continue
        k=ease(u);put(c,s,540-q/2,y-LH(l)*.22+(1-k)*20-8*out,f,z,l[2],k*(1-out),1.,.42 if f=='rd' else 0,1.6 if f=='rd' else 0)
def rr(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def hook(c,t):
    """first seconds: a blinking sign and one number that fills the width"""
    if t>=E['S1b']:return
    a=1-smooth((t-E['S1b']+.16)/.16);z=46;s='RESTRICTED ACCESS';q=tw(c,s,'rd',z);w=q+120;x=540-w/2;y=212+3*math.sin(t*9)*math.exp(-t*2.2);b=.5+.5*math.cos(t*2*math.pi*1.35)
    rr(c,x,y,w,76,38);c.set_source_rgba(.10,.0,.01,.62*a);c.fill()
    for lw,al in((16,.10),(9,.16),(3.6,1.)):rr(c,x,y,w,76,38);c.set_line_width(lw);c.set_source_rgba(1,.20,.15,al*a*(.72+.28*b));c.stroke()
    for r,al in((26,.18),(18,.30),(11,1.)):c.new_path();c.arc(x+44,y+38,r,0,7);c.set_source_rgba(1,.25+.35*b*(r<12),.18+.3*b*(r<12),al*a*(.25+.75*b));c.fill()
    put(c,s,x+80,y+54,'rd',z,(1.,.86,.82),a,.4);s='our animation, not a real file';q=tw(c,s,'rr',34);put(c,s,540-q/2,y+118,'rr',34,WH,a*.95)
    pop=1+.032*math.exp(-t*5)*math.cos(t*15);s='15.6 billion';z=200;q=tw(c,s,'rd',z);z*=965/q*pop;q=tw(c,s,'rd',z);put(c,s,540-q/2,512,'rd',z,OG if 0 else WH,a,1.25,.5,3);k=smooth((t-w_('l1','on')+.10)/.22);s='tiny computers';q=tw(c,s,'rd',98);put(c,s,540-q/2,620-10*k,'rd',98,OG,a*(1-k),1.15,.5,1.6)
    if k>0:s='almost 2 for every person on Earth';z=62;q=tw(c,s,'rd',z);z*=min(1,950/q);q=tw(c,s,'rd',z);put(c,s,540-q/2,612+14*(1-k),'rd',z,OG,a*k,1.15,.5,1.)
def power(c,t):
    """a small power sign that goes out together with the last window"""
    t0,t1=w_('l2b','no'),w_('l2c','off');a=smooth((t-t0)/.2)*(1-smooth((t-t1-.35)/.5))
    if a<=0 or t>=E['S2c']:return
    k=1-smooth((t-t1+.05)/.25);col=tuple(p*k+q*(1-k) for p,q in zip(OG,(.45,.42,.44)));x,y,r=540,1180,62
    for lw,al in((34,.12),(22,.18)):c.new_path();c.arc(x,y,r,-math.pi/2+.62,1.5*math.pi-.62);c.set_line_cap(1);c.set_line_width(lw);c.set_source_rgba(.02,0,.01,al*a*2);c.stroke()
    for lw,al in((22,.14*k),(11,1.)):
        c.new_path();c.arc(x,y,r,-math.pi/2+.62,1.5*math.pi-.62);c.set_line_width(lw);c.set_source_rgba(*col,al*a);c.stroke();c.move_to(x,y-r-14);c.line_to(x,y-14);c.stroke()
def top(c,t):
    a=1;put(c,'Follow the Money',52,186,'rd',31,WH,a*.96,.8);s='Simplified 3D model';q=tw(c,s,'rr',31);put(c,s,1028-q,186,'rr',31,WH,a*.92,.8)
    c.new_path();c.set_line_cap(1);c.set_line_width(4)
def source(c,t,sc,cb):
    s=SRC[sc];t0=B[sc]
    for k,q,v in SRC2:
        if k==sc and t>=q:s,t0=v,q
    if sc=='S1a':                                        # the light under the plate is behind this line at first
        q=.72*(1-smooth((t-.5)/.8));g=C.LinearGradient(0,1440,0,1690);[g.add_color_stop_rgba(p,.03,0,.01,v*q) for p,v in((0,0),(.30,1),(.62,1),(1,0))];cb.set_source(g);cb.rectangle(0,1440,1080,250);cb.fill()
    if not s:return
    a=ease((t-t0)/.22) if t>.3 and sc!='S1b' else 1;L=s.split('\n');z=33
    for i,l in enumerate(L):q=tw(c,l,'rr',z);zz=z*min(1,968/q);q=tw(c,l,'rr',zz);put(c,l,540-q/2,1562-41*(len(L)-1-i),'rr',zz,WH,a*.95,.95)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!:' or n>29 or (cur[-1]['w'][-1]==',' and n>17)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b_ in zip(ch,ch[1:]):
        if len(b_)==1 and a[-1]['line']==b_[0]['line'] and a[-1]['w'][-1] not in'.?!,:' and len(a)>2:b_.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t,cb):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;q_=CH[i+1][0]['s']-.06 if i+1<len(CH) else END;q_=min(q_,ch[-1]['e']+.6)
        if not a<=t<q_:continue
        z=68;S=lambda ws:[tw(c,x['w'],'rd',z) for x in ws];sp=z*.27;s=S(ch);L=[ch];q=sum(s)+sp*(len(ch)-1)
        if 880<q<=965:z*=872/q;sp=z*.27;s=S(ch)          # slightly long lines stay on one line
        if sum(s)+sp*(len(ch)-1)>892:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=82;y0=1446-lh*(len(L)-1);kk=1. if i and CH[i-1][-1]['e']+.6>=a-.001 else ease((t-a)/.12)
        g=C.LinearGradient(0,y0-110,0,1640);[g.add_color_stop_rgba(p,.02,0,.015,v) for p,v in((0,0),(.32,.50*kk),(.75,.50),(1,0))];cb.set_source(g);cb.rectangle(0,y0-110,1080,1750-y0);cb.fill()
        for j,l in enumerate(L):
            q=S(l);x=540-(sum(q)+sp*(len(l)-1))/2;y=y0+lh*j
            for v,qq in zip(l,q):
                nx=[w['s'] for w in ch if w['s']>v['s']];on=v['s']-.03<=t<min([max(v['e'],v['s']+.12)]+nx[:1])-.03
                put(c,v['w'],x,y-(3 if on else 0),'rd',z,OG if on else WH,kk*(1 if t>=v['s']-.03 else .80),.8);x+=qq+sp
        return
def anchor(s,p,t,pt):
    if p=='ringtag':
        import interp as I;q=I.proj(s,t,[Z.rw(Z.face(-2.4+1.9,3.4,1.9))])[0];return q[0],q[1]
    return pt(s,p,t)[:2]
def tags(c,t,sc,pt):
    for (s,p,a,b_,txt,dx,dy,col) in TAGS:
        if s!=sc or not a<=t<b_:continue
        k=min(ease((t-a)/.26),ease((b_-t)/.14));ax,ay=anchor(s,p,t,pt);z=48;q=tw(c,txt,'rd',z);cx=min(1032-q/2,max(48+q/2,ax+dx));cy=min(1290,max(560,ay+dy))
        if dx or dy:
            up=cy>ay;ey=cy-46 if up else cy+16;ex=min(cx+q/2-14,max(cx-q/2+14,ax));c.set_line_cap(1);c.new_path()
            for lw,cl in((9,(.02,0,.01,.30*k)),(5,(.02,0,.01,.35*k)),(2.4,(*col,k))):c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_line_width(lw);c.set_source_rgba(*cl);c.stroke()
            for r,cl in((15,(*col,.28*k)),(7.5,(*col,k)),(3.2,(1,1,1,k))):c.new_path();c.arc(ax,ay,r,0,7);c.set_source_rgba(*cl);c.fill()
        put(c,txt,cx-q/2,cy,'rd',z,col,k,1.1)
def width(c,t,pt):
    """a small measure across the real chip"""
    a=smooth((t-w_('l6b','tiny')+.05)/.25)*(1-smooth((t-E['S7']+.12)/.12))
    if t<B['S7'] or t>=E['S7'] or a<=0:return
    l,r=pt('S7','l',t),pt('S7','r',t)
def draw(t,sc,pt):
    """letters on one layer; their own blurred shape lies under them as a soft dark glow"""
    b=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);cb=C.Context(b);s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s)
    if sc in('S1a','S1b'):hook(c,t)
    tags(c,t,sc,pt)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    if sc in('S2b','S2c'):power(c,t)
    top(c,t);caption(c,t,cb);source(c,t,sc,cb);s.flush();b.flush();A=lambda q:np.frombuffer(q.get_data(),np.uint8).reshape(H_,W_,4).astype(np.float32)/255
    X,Y=A(s),A(b);al=X[...,3];q=cv2.resize(al,(W_//4,H_//4),interpolation=cv2.INTER_AREA);g=lambda sg,k:np.minimum(1,cv2.resize(cv2.GaussianBlur(q,(0,0),sg/4),(W_,H_),interpolation=cv2.INTER_LINEAR)*k)
    sh=1-(1-.62*np.minimum(1,cv2.GaussianBlur(al,(0,0),3.2)*1.5))*(1-.55*g(11,1.5))*(1-.42*g(30,1.6));Y[...,:3]*=(1-sh)[...,None];Y[...,:3]+=(sh[...,None]*np.array([.018,.005,.02],np.float32));Y[...,3]=1-(1-Y[...,3])*(1-sh);return X+Y*(1-X[...,3:])
