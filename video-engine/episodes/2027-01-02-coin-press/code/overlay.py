"""All words of this film: tall plate letters, flush left beside a coral bar that moves like a ram; captions in a plain grotesque. Costs are copper, gains are ice, losses are coral."""
import math,functools,numpy as np,cv2,cairocffi as C
from fonts import font
import film as Z
from film import s_,e_,w_,B,E,FR,sm
END=FR/30;W_,H_=1080,1920;TL=Z.TL
WH,CU,IC,CO,GY=(.97,.975,1.),(1.,.60,.33),(.62,.86,1.),(1.,.36,.26),(.80,.82,.92)
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):
    if a<=.01:return
    c.set_font_face(font(f));c.set_font_size(z);c.new_path();c.move_to(x,y);c.text_path(s);c.set_source_rgba(*col,a);c.fill()
R_=lambda s,z,t0,col=WH:(s,z,col,t0,'rr')
N=lambda s,z,t0,col=WH:(s,z,col,t0,'dg')
w0=lambda *a:w_(*a)-.10
cnt=lambda fmt,v,t0,t1,k=1.:(lambda t:fmt%(v*min(1,max(0,(t-t0)/(t1-t0)))**k))
T11=(w_('l11b','quarter')-.1,w_('l11b','14.5¢')+1.0);T14=(s_('l14a')+.15,w_('l14a','13¢')+.6)
REC=[(B['S1b'],E['S1b'],[N("12 coins",330,B['S1b']+.02,WH),N("every second, one press",104,B['S1b']+.30,CU)]),
 (B['S2'],s_('l3b')-.06,[N("inside a coin press",124,w0('l3a','press'),WH)]),(s_('l3b')-.06,E['S2'],[N("slow motion",150,w0('l3b','slow'),IC),R_("follow one disc",62,w0('l3b','follow'),WH)]),
 (B['S3'],E['S3'],[R_("punched from a strip",60,w0('l4','punched'),GY),N("one flat blank",160,w0('l4','flat'),WH)]),
 (B['S4'],E['S4'],[N("heat makes it soft",140,w0('l5a','heat'),CU)]),
 (B['S5'],E['S5'],[R_("squeeze the edge",60,w0('l5b','squeezes'),GY),N("up comes a rim",160,w0('l5b','up'),WH)]),
 (B['S6'],s_('l6b')-.10,[N("into a steel ring",150,w0('l6a','drops'),WH)]),(s_('l6b')-.10,E['S6'],[N("two dies",190,s_('l6b')-.05,WH),R_("the stamps that carry the design",56,w0('l6b','above'),GY)]),
 (B['S7'],E['S7'],[N("35 to 100 tons",190,Z.HIT1-.06,WH),R_("metric tons, depending on the coin",54,Z.HIT1+.10,GY)]),
 (B['S8'],s_('l8b')-.10,[N("nothing melts",180,w0('l8a','nothing'),WH)]),(s_('l8b')-.10,E['S8'],[N("solid metal flows",154,w0('l8b','solid'),CU),R_("up into every line of the die",58,w0('l8b','into'),WH)]),
 (B['S9'],s_('l9b')-.10,[N("the ring makes the edge",120,w0('l9a','ring'),WH)]),(s_('l9b')-.10,E['S9'],[N("119 ridges",220,w0('l9b','119'),WH),R_("on a US quarter",60,w0('l9b','119')+.25,GY)]),
 (B['S10'],E['S10'],[N("0.08 seconds",200,s_('l10')+.05,WH),R_("per coin, at full speed",60,w0('l10','blink'),GY)]),
 (B['S11'],E['S11'],[R_("making one US quarter, fiscal 2025",56,w0('l11b','fiscal'),GY),N(cnt("cost: %.1f¢",14.53,*T11),220,T11[0],CU)]),
 (B['S12'],E['S12'],[R_("the Federal Reserve pays",60,w0('l12','federal'),GY),N("full price: 25¢",190,w0('l12','full'),IC)]),
 (B['S13'],E['S13'],[N("about 10¢ extra",180,w0('l13','10¢'),IC)]),
 (B['S14'],s_('l14b')-.10,[R_("making one US nickel, fiscal 2025",56,w0('l14a','nickel'),GY),N(cnt("cost: %.1f¢",13.31,*T14),220,T14[0],CU)]),(s_('l14b')-.10,E['S14'],[R_("every 5¢ coin",60,w0('l14b','nickel'),GY),N("about 8¢ lost",200,w0('l14b','lost'),CO)]),
 (B['S15'],E['S15'],[R_("Canada’s everyday coins",60,w0('l15a','everyday'),GY),N("made in Winnipeg",150,w0('l15a','winnipeg'),WH)]),
 (B['S16'],E['S16'],[N("try it with a magnet",134,w0('l15b','magnet'),WH)]),
 (B['S17'],s_('l16b')-.10,[R_("some counting machines keep",58,w0('l16a','some'),GY),N("about 3¢ of 25¢",186,w0('l16a','3¢'),CO)]),(s_('l16b')-.10,E['S17'],[N("ask your bank first",148,s_('l16b')-.05,IC)]),
 (B['S18'],E['S18'],[R_("next time",60,s_('l17')-.05,GY),N("prices by tower",174,w0('l17','towers'),WH),R_("Chicago to New Jersey",60,w0('l17','chicago'),IC)])]
TONS="35 to 100 metric tons, depending on the coin (US Mint)"
SRC=dict(S1a=TONS,S1b="750 a minute for one press, real speed. Source: US Mint",S2="our own model of a press, cut open. It is driven by a wheel, not by oil",S3="a US quarter is copper between two copper-nickel layers. Source: US Mint",S4="colour and speed simplified. Source: US Mint",S5="rim drawn larger than it is. Source: US Mint",S6="cut open, cut faces painted red. Invented coin design",S7="the Mint gives no number for each coin. Source: US Mint",S8="cut through disc and dies, heights enlarged",S9="invented design. Ridge count: US Mint",S10="750 a minute = one every 0.08 seconds. Our math",S11="1 small disc = 1 cent. 14.53¢ in the Mint’s 2025 annual report,\nas quoted by CoinNews",S12="1 small disc = 1 cent. Source: Federal Reserve",S13="25¢ minus 14.53¢. What the Mint does not need goes to the Treasury.\nSource: US Treasury",S14="1 small disc = 1 cent. 13.31¢ in the Mint’s 2025 annual report,\nas quoted by CoinNews",S15="5¢ to 50¢: steel with thin copper and nickel. Layers drawn thicker.\nSource: Royal Canadian Mint",S16="invented designs, not real coins. Newer = made since about 2001",S17="cash at Coinstar: up to about 12.9% plus 99¢, varies by place.\nMany banks charge customers less or nothing",S18="towers drawn closer together than they are")
TAGS=[('S2','fly',s_('l3b')-.3,w_('l3b','follow')-.1,"flywheel",150,-170,WH),('S2','disc',w_('l3b','one')-.05,E['S2']-.1,"our disc",-210,190,CU),
 ('S3','strip',B['S3']+.25,w_('l4','strip')+.3,"metal strip",40,250,WH),('S3','d',w_('l4','flat')-.05,E['S3']-.1,"the blank",170,-190,CU),
 ('S5','rim',w_('l5b','rim')-.35,E['S5']-.1,"rim",-150,-170,CU),('S5','wh',B['S5']+.3,w_('l5b','squeezes')+.2,"grooved wheel",-120,-170,WH),
 ('S6','ring',w_('l6a','steel')-.05,s_('l6b')-.05,"collar",40,-210,WH),('S6','lo',w_('l6b','below')-.15,E['S6']-.1,"lower die",170,190,WH),('S6','up',w_('l6b','above')-.15,E['S6']-.1,"upper die",190,-60,WH),
 ('S8','cu',B['S8']+.2,Z.F0-.05,"copper",-60,270,CU),('S8','die',B['S8']+.35,Z.F0-.05,"die",130,-130,WH),
 ('S9','edge',w_('l9b','119')-.05,E['S9']-.1,"ridges",190,230,WH),
 ('S13','slot',w_('l13','goes')-.1,E['S13']-.1,"US Treasury",170,-70,IC),
 ('S14','five',w_('l14b','nickel'),E['S14']-.1,"worth 5¢",60,-130,IC),
 ('S15','core',w_('l15a','mostly')-.1,E['S15']-.08,"steel",130,230,WH),('S15','skin',w_('l15a','winnipeg')+.1,E['S15']-.08,"nickel and copper skin",-30,-230,CU),
 ('S16','ca',B['S16']+.35,E['S16']-.1,"newer Canadian quarter",0,200,IC),('S16','us',w_('l15b','american')-.3,E['S16']-.1,"US quarter",0,150,CU),
 ('S17','fee',w_('l16a','3¢')-.1,w_('l16b','ask')-.15,"3¢",230,-120,CO),
 ('S18','t0',w_('l17','towers')+.1,w_('l17','market')+.5,"relay tower",250,70,WH)]
TOP=226
LH=lambda l:l[1]*(1.24 if l[4]=='rr' else .98)
def rowtext(r,t):return r[0](t) if callable(r[0]) else r[0]
def panel(c,t,r):
    t0,t1,L=r;out=smooth((t-(t1-.12))/.12) if t1<END else 0;y=TOP;yb=TOP
    for l in L:
        u=(t-l[3])/.24;z=l[1];f=l[4];s=rowtext(l,t);q=tw(c,l[0](1e9) if callable(l[0]) else s,f,z)
        if q>930:z*=930/q
        y+=LH((0,z,0,0,f))
        if u<=0:continue
        k=ease(u);yb+=LH((0,z,0,0,f))*k;c.save();c.rectangle(60,y-z*1.15,1000,z*1.45);c.clip();put(c,s,92,y-z*(.14 if f=='dg' else .24)-(1-k)*z*.7,f,z,l[2],min(1,u*2.2)*(1-out));c.restore()
    if yb>TOP+6:c.rectangle(56,TOP+10,11,(yb-TOP-4)*(1-out));c.set_source_rgba(*CO,1);c.fill()
def rr(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def hook(c,t):
    """first seconds: our sign and one number that fills the width, hit by the die"""
    b=.5+.5*math.cos(t*2*math.pi*1.2);s='RESTRICTED ACCESS';z=62;q=tw(c,s,'dg',z);x,y=56,214;w=q+118;rr(c,x,y,w,82,10);c.set_source_rgba(.10,.010,.02,.80);c.fill();rr(c,x,y,w,82,10);c.set_line_width(4);c.set_source_rgba(*CO,.75+.25*b);c.stroke()
    c.rectangle(x+24,y+24,34,34);c.set_source_rgba(1,.30,.20,.35+.65*b);c.fill();put(c,s,x+84,y+63,'dg',z,(1.,.90,.87));put(c,'our animation,',x+w+24,y+36,'rr',30,GY);put(c,'not a real file',x+w+24,y+70,'rr',30,GY)
    d=t-Z.HIT0;k=1+(.075*math.exp(-d*7)*math.cos(d*22) if d>0 else 0);sq=1-(.16*math.exp(-d*9)*math.cos(d*20) if d>0 else 0);z=520;q=tw(c,'100','dg',z);f=800/q;dy=18*math.exp(-d*8)*math.cos(d*20) if d>0 else 0
    put(c,'up to',60,372,'rr',58,GY);c.save();c.translate(540,800+dy);c.scale(f*k*1.18,sq);put(c,'100',-q/2,0,'dg',z,WH);c.restore();s='metric tons on one coin';z=118*min(1,950/tw(c,s,'dg',118));q=tw(c,s,'dg',z);put(c,s,540-q/2,918+dy,'dg',z,CU)
def top(c,t):put(c,'Follow the Money',56,190,'rd',29,WH,.96);s='Simplified model';q=tw(c,s,'rr',29);put(c,s,1024-q,190,'rr',29,WH,.92)
def source(c,t,sc,cb):
    s=SRC.get(sc)
    if not s:return
    a=ease((t-B[sc])/.22) if t>.3 else 1;L=s.split('\n')
    for i,l in enumerate(L):q=tw(c,l,'rr',31);z=31*min(1,964/q);q=tw(c,l,'rr',z);put(c,l,540-q/2,1562-39*(len(L)-1-i),'rr',z,WH,a*.94)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!:' or n>28 or (cur[-1]['w'][-1]==',' and n>17)):ch.append(cur);cur=[]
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
        z=64;S=lambda ws:[tw(c,x['w'],'rd',z) for x in ws];sp=z*.27;s=S(ch);L=[ch];q=sum(s)+sp*(len(ch)-1)
        if 880<q<=965:z*=872/q;sp=z*.27;s=S(ch)
        if sum(s)+sp*(len(ch)-1)>892:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=78;y0=1450-lh*(len(L)-1);kk=1. if i and CH[i-1][-1]['e']+.6>=a-.001 else ease((t-a)/.12)
        g=C.LinearGradient(0,y0-110,0,1640);[g.add_color_stop_rgba(p,.015,.005,.035,v) for p,v in((0,0),(.32,.52*kk),(.75,.52),(1,0))];cb.set_source(g);cb.rectangle(0,y0-110,1080,1750-y0);cb.fill()
        for j,l in enumerate(L):
            q=S(l);x=540-(sum(q)+sp*(len(l)-1))/2;y=y0+lh*j
            for v,qq in zip(l,q):
                nx=[w['s'] for w in ch if w['s']>v['s']];on=v['s']-.03<=t<min([max(v['e'],v['s']+.12)]+nx[:1])-.03;put(c,v['w'],x,y-(3 if on else 0),'rd',z,CU if on else WH,kk*(1 if t>=v['s']-.03 else .80));x+=qq+sp
        return
def tags(c,t,sc,pt):
    """a square on the part, a line that first runs up or down (the axis of the press), then to the word"""
    for (s,p,a,b_,txt,dx,dy,col) in TAGS:
        if s!=sc or not a<=t<b_:continue
        k=min(ease((t-a)/.26),ease((b_-t)/.14));ax,ay=pt(s,p,t)[:2];z=46;q=tw(c,txt,'rd',z);cx=min(1028-q/2,max(56+q/2,ax+dx));cy=min(1318,max(560,ay+dy));up=cy>ay;ey=cy-44 if up else cy+15;side=abs(cx-ax)>q/2+26
        if side:ey=cy-16;ex=cx-q/2-14 if cx>ax else cx+q/2+14
        c.set_line_cap(1);c.set_line_join(1)
        for lw,cl in((8,(.015,0,.03,.35*k)),(2.6,(*col,k))):
            c.new_path();c.move_to(ax,ay);c.line_to(ax,ay+(ey-ay)*k)
            if side:c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k)
            c.set_line_width(lw);c.set_source_rgba(*cl);c.stroke()
        for r,cl in((13,(*col,.30*k)),(7,(*col,k))):c.rectangle(ax-r,ay-r,2*r,2*r);c.set_source_rgba(*cl);c.fill()
        put(c,txt,cx-q/2,cy,'rd',z,col,k)
def draw(t,sc,pt):
    """letters on one layer; their own blurred shape lies under them as a soft dark glow"""
    b=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);cb=C.Context(b);s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s)
    if sc=='S1a':hook(c,t)
    tags(c,t,sc,pt)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    top(c,t);caption(c,t,cb);source(c,t,sc,cb);s.flush();b.flush();A=lambda q:np.frombuffer(q.get_data(),np.uint8).reshape(H_,W_,4).astype(np.float32)/255
    X,Y=A(s),A(b);al=X[...,3];q=cv2.resize(al,(W_//4,H_//4),interpolation=cv2.INTER_AREA);g=lambda sg,k:np.minimum(1,cv2.resize(cv2.GaussianBlur(q,(0,0),sg/4),(W_,H_),interpolation=cv2.INTER_LINEAR)*k)
    sh=1-(1-.62*np.minimum(1,cv2.GaussianBlur(al,(0,0),3.2)*1.5))*(1-.55*g(11,1.5))*(1-.42*g(30,1.6));Y[...,:3]*=(1-sh)[...,None];Y[...,:3]+=(sh[...,None]*np.array([.030,.008,.016],np.float32));Y[...,3]=1-(1-Y[...,3])*(1-sh);return X+Y*(1-X[...,3:])

