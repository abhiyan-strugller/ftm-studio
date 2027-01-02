"""All words of this film: letters of an American road-sign face printed straight on the picture with a soft dark glow behind them, no boxes. Your bank is honey, their bank is mint, a stop is red."""
import math,functools,numpy as np,cv2,cairocffi as C
from fonts import font
import film as Z
from film import s_,e_,w_,B,E,FR,sm
END=FR/30;W_,H_=1080,1920;TL=Z.TL
WH,OG,MG,RD,GY=(1.,.975,.93),(1.,.68,.26),(.52,1.,.76),(1.,.36,.28),(.84,.90,.87)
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
R_=lambda s,z,t0,col=WH,f='rr':(s,z,col,t0,f)
N=lambda s,z,t0,col:(s,z,col,t0,'rd')
w0=lambda *a:w_(*a)-.10
five=lambda t:57.9933e6*E0*min(1.,max(0.,(t-B['S23']-.15)/(w_('l19','hands')+.15-B['S23']-.15)))**1.6
E0=END
REC=[(B['S2'],E['S2'],[N("none of it moves",112,w0('l2','none'),WH)]),
 (B['S3'],E['S3'],[N("Fedwire",200,w0('l3a','fedwire'),OG),R_("run by the 12 Federal Reserve Banks",58,w0('l3b','federal'),WH)]),
 (B['S4'],E['S4'],[R_("how banks once settled up",58,s_('l4a'),GY),N("gold or cash",150,w0('l4a','gold'),OG)]),
 (B['S5'],E['S5'],[N("1918",210,w0('l4b','1918'),OG),R_("the Fed’s own telegraph",64,w0('l4b','fed'),WH)]),
 (B['S6'],w0('l5b',"you're")-.05,[N("one payment",140,w0('l5a','one'),WH)]),(w0('l5b',"you're")-.05,E['S6'],[R_("to buy a house",62,w0('l5b','house'),GY),N("$60,000",200,w0('l5b','$60,000'),OG)]),
 (B['S7'],E['S7'],[R_("inside",58,s_('l6'),GY),N("your bank",160,s_('l6')+.25,OG)]),
 (B['S8'],E['S8'],[R_("your bank’s own account",62,w_('l6','bank',1)-.15,WH),N("at the Fed",160,w0('l6','at'),OG)]),
 (B['S9'],s_('l7b')-.12,[N("one message",150,w0('l7a','one'),WH)]),(s_('l7b')-.12,w0('l7b','give')-.03,[R_("from your bank",62,w0('l7b','from'),GY),N("take $60,000",146,w0('l7b','take'),OG)]),(w0('l7b','give')-.03,E['S9'],[R_("to their bank",62,w0('l7b','to'),GY),N("give $60,000",146,w0('l7b','give'),MG)]),
 (B['S10'],E['S10'],[N("one rolls down",128,w0('l8a','one'),OG)]),(B['S11'],E['S11'],[N("the other rolls up",112,w0('l8b','other'),MG)]),
 (B['S12'],s_('l9b')-.10,[N("same amount",116,w0('l9a','same'),WH),N("same moment",116,w0('l9a','same',1),WH)]),(s_('l9b')-.10,E['S12'],[R_("that was",62,s_('l9b')-.05,GY),N("the whole trip",140,w0('l9b','whole'),OG)]),
 (B['S13'],w0('l10','about')-.05,[N("one at a time",146,w0('l10','goes'),WH)]),(w0('l10','about')-.05,E['S13'],[N("about 11",180,w0('l10','11'),OG),R_("every second, 2025 average",62,w0('l10','every',1),WH)]),
 (B['S14'],E['S14'],[N("$18,000",200,w0('l11','$18,000'),OG),R_("half are about this, or less",62,w0('l11','or'),WH)]),
 (B['S15'],E['S15'],[R_("the most one transfer can be",60,w0('l12','biggest'),GY),N("$9,999,999,999.99",150,w_('l12','one',1)-.10,OG)]),
 (B['S16'],E['S16'],[N(lambda t:"%d day%s: $%.1f trillion"%((lambda n:(n,'' if n==1 else 's',n*4.593069))(max(1,sum(t>=d-.02 for d in Z.DROP)))),88,w0('l13','7'),OG),R_("US economy, all of 2025: $30.9 trillion",54,w0('l13',"america's"),MG)]),
 (B['S18'],E['S18'],[N("Lynx",200,w0('l15','lynx'),WH),R_("about C$372 billion a day",66,w0('l15','lynx')+.25,OG)]),
 (B['S19'],E['S19'],[R_("between the banks",62,w0('l16','between'),GY),N("no undo button",134,w0('l16','no'),RD)]),
 (B['S20'],E['S20'],[R_("before you wire",62,w0('l17a','before'),GY),N("call a number you trust",98,w0('l17a','call'),MG)]),(B['S21'],E['S21'],[N("not the one in the email",94,w0('l17b','never'),RD)]),
 (B['S22'],e_('l18')-.05,[N("call your bank",140,w0('l18','call'),MG),R_("right away",76,w0('l18','right'),WH)]),(e_('l18')-.05,E['S22'],[R_("then report it (US)",62,e_('l18')-.02,GY),N("ic3.gov",170,e_('l18')+.02,MG)]),
 (B['S23'],E['S23'],[R_("%d seconds of a working day"%round(END),62,B['S23']+.05,GY),N(lambda t:'$'+format(int(five(t)),','),150,B['S23']+.10,OG)]),
 (B['S24'],E['S24'],[R_("next time",62,s_('l20')-.05,GY),N("12 coins",180,w0('l20','12'),OG),R_("every second, from one press",62,w0('l20','every'),WH)])]
FED="Source: Federal Reserve"
SRC=dict(S1a="2025 average, while it’s open. Our math.\n"+FED+" Financial Services",S1b="2025 average, while it’s open. Our math.\n"+FED+" Financial Services",S2="the money is a number in an account. This machine is our picture of it",S3="Source: Federal Reserve",S4="one way, not the only one. Source: New York Fed. Invented notes",S5="the tape spells F, E, D. Source: Federal Reserve History",S6="our example",S7="invented building, cut open. Our example",S8="made-up balance. Some small banks go through a bigger bank",S9="our words; the real message is a data form.\nSome wires take another route",S10="made-up balance",S11="made-up balance",S12="simplified: real balances are numbers in computers.\n"+FED,S13="869,187 a day, while it’s open. Our math. "+FED,S14="2024: middle payment about $18,000, average $5.4 million.\n"+FED,S15="to scale: 1 coin = $18,000, so 555,556 coins.\n"+FED,S16="2025. The same dollars go round many times, so this is not new wealth.\nSources: Federal Reserve, US Bureau of Economic Analysis",S17="$25: middle fee in a NerdWallet survey; it also pays your bank’s own costs.\n$0.98: Fed fee in 2027, first price tier, plus monthly fees",S18="2025 average, Canadian dollars. Source: Payments Canada",S19="final once the other bank’s account is credited. "+FED,S20="our example. Advice from the FBI and the US consumer agency",S21="our example. Advice from the FBI and the US consumer agency",S22="our example",S23="2025 average. Closed on weekends and bank holidays.\n"+FED,S24="invented coins. 750 a minute. Source: US Mint")
SRC2=[('S22',e_('l18')-.05,"2025: in 3,574 US cases the FBI team froze 61% of the money.\nFrozen is not always returned. Source: FBI")]
TAGS=[('S4','gold',B['S4']+.5,E['S4']-.1,"gold",-90,-150,WH),('S4','notes',w_('l4a','cash')-.05,E['S4']-.1,"cash",80,-150,WH),
 ('S5','knob',B['S5']+.35,w_('l4b','moved'),"telegraph key",80,-210,WH),('S5','tape',w_('l4b','morse')-.1,E['S5']-.08,"Morse code",150,150,OG),
 ('S7','cap',B['S7']+.3,E['S7']-.1,"$60,000",230,-60,OG),
 ('S15','coin',B['S15']+.10,w_('l12','allowed?')+.15,"$18,000",-20,-190,WH),
 ('S19','pawl',B['S19']+.3,E['S19']-.1,"lets it go forward only",-60,-200,WH)]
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
    a=1-smooth((t-E['S1b']+.14)/.14);z=46;s='RESTRICTED ACCESS';q=tw(c,s,'rd',z);w=q+124;x=540-w/2;y=212+3*math.sin(t*9)*math.exp(-t*2.2);b=.5+.5*math.cos(t*2*math.pi*1.35)
    rr(c,x,y,w,76,14);c.set_source_rgba(.07,.01,.01,.66*a);c.fill()
    for lw,al in((16,.10),(9,.16),(3.6,1.)):rr(c,x,y,w,76,14);c.set_line_width(lw);c.set_source_rgba(1,.22,.15,al*a*(.72+.28*b));c.stroke()
    for r,al in((26,.18),(18,.30),(11,1.)):c.new_path();c.arc(x+44,y+38,r,0,7);c.set_source_rgba(1,.25+.35*b*(r<12),.18+.3*b*(r<12),al*a*(.25+.75*b));c.fill()
    put(c,s,x+82,y+54,'rd',z,(1.,.88,.84),a,.4);s='our animation, not a real file';q=tw(c,s,'rr',34);put(c,s,540-q/2,y+120,'rr',34,WH,a*.95)
    pop=1+.035*math.exp(-t*5)*math.cos(t*15);s='$58 million';z=200;q=tw(c,s,'rd',z);z*=960/q*pop;q=tw(c,s,'rd',z);put(c,s,540-q/2,530,'rd',z,WH,a,1.25,.5,3);s='every second';q=tw(c,s,'rd',120);put(c,s,540-q/2,662,'rd',120,OG,a,1.15,.5,1.6)
def prices(c,t):
    if not B['S17']<=t<E['S17']:return
    for x,big,small,t0,t1,col in((300,'$25','you pay your bank',w0('l14a','$25'),w0('l14a','bank'),OG),(786,'$0.98','your bank pays the Fed',w0('l14b','$1'),w0('l14b','bank'),MG)):
        for s,y,z,f,tt,cl in((small,278,46,'rr',t1,WH),(big,440,170,'rd',t0,col)):
            k=ease((t-tt)/.26);q=tw(c,s,f,z);put(c,s,x-q/2,y+(1-k)*20,f,z,cl,k,1.,0,1.6 if f=='rd' else 0)
def top(c,t):put(c,'Follow the Money',52,186,'rd',31,WH,.96,.8);s='Simplified model';q=tw(c,s,'rr',31);put(c,s,1028-q,186,'rr',31,WH,.92,.8)
def source(c,t,sc,cb):
    s=SRC[sc];t0=B[sc]
    for k,q,v in SRC2:
        if k==sc and t>=q:s,t0=v,q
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
def anchor(s,p,t,pt):return pt(s,p,t)[:2]
def tags(c,t,sc,pt):
    for (s,p,a,b_,txt,dx,dy,col) in TAGS:
        if s!=sc or not a<=t<b_:continue
        k=min(ease((t-a)/.26),ease((b_-t)/.14));ax,ay=anchor(s,p,t,pt);z=48;q=tw(c,txt,'rd',z);cx=min(1032-q/2,max(48+q/2,ax+dx));cy=min(1290,max(560,ay+dy))
        if dx or dy:
            up=cy>ay;ey=cy-46 if up else cy+16;ex=min(cx+q/2-14,max(cx-q/2+14,ax));c.set_line_cap(1);c.new_path()
            for lw,cl in((9,(.02,0,.01,.30*k)),(5,(.02,0,.01,.35*k)),(2.4,(*col,k))):c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_line_width(lw);c.set_source_rgba(*cl);c.stroke()
            for r,cl in((15,(*col,.28*k)),(7.5,(*col,k)),(3.2,(1,1,1,k))):c.new_path();c.arc(ax,ay,r,0,7);c.set_source_rgba(*cl);c.fill()
        put(c,txt,cx-q/2,cy,'rd',z,col,k,1.1)
def draw(t,sc,pt):
    """letters on one layer; their own blurred shape lies under them as a soft dark glow"""
    b=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);cb=C.Context(b);s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s)
    if sc in('S1a','S1b'):hook(c,t)
    tags(c,t,sc,pt)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    prices(c,t);top(c,t);caption(c,t,cb);source(c,t,sc,cb);s.flush();b.flush();A=lambda q:np.frombuffer(q.get_data(),np.uint8).reshape(H_,W_,4).astype(np.float32)/255
    X,Y=A(s),A(b);al=X[...,3];q=cv2.resize(al,(W_//4,H_//4),interpolation=cv2.INTER_AREA);g=lambda sg,k:np.minimum(1,cv2.resize(cv2.GaussianBlur(q,(0,0),sg/4),(W_,H_),interpolation=cv2.INTER_LINEAR)*k)
    sh=1-(1-.62*np.minimum(1,cv2.GaussianBlur(al,(0,0),3.2)*1.5))*(1-.55*g(11,1.5))*(1-.42*g(30,1.6));Y[...,:3]*=(1-sh)[...,None];Y[...,:3]+=(sh[...,None]*np.array([.018,.005,.02],np.float32));Y[...,3]=1-(1-Y[...,3])*(1-sh);return X+Y*(1-X[...,3:])
