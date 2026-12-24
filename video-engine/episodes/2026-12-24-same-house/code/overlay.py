"""All words, drawn flat over the photographs. This film's own look: enamel house-number plates that hang a little loose, paper key tags, honey-yellow spoken word."""
import json,math,os,functools,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,HO,INK=(1,1,1),(1.,.79,.30),(.07,.09,.13)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
mid=lambda a,b:(e_(a)+s_(b))/2
b0,b1,b2,b3,b4,b5,b6,b7,b8=mid('l1b','l2'),mid('l2','l3a'),mid('l3b','l4'),mid('l4','l5'),mid('l5','l6a'),mid('l6b','l7a'),mid('l7c','l8a'),mid('l8a','l8b'),mid('l8b','l9')
b2,b3=14.962,22.825      # these two cuts stay where they were when line l4 was recorded again
bl=word('l7b','would')-.06
CUT=[('A',0,b0),('D',b0,b1),('G',b1,b2),('B',b2,b3),('C',b3,b4),('H',b4,b5),('E',b5,bl),('L',bl,b6),('J',b6,b7),('K',b7,b8),('Z',b8,END)]
S0="Freddie Mac average rates, Dec 24, 2026 vs a year ago. Simplified:\n$400,000 loan, 30-year fixed, principal + interest only"
SRC=[(0,S0),(b0,"Source: Freddie Mac weekly survey, Dec 24, 2026"),(b1,"Source: Freddie Mac weekly survey, 30-year fixed, US average,\nDec 24, 2026 and Dec 24, 2025. Also AP"),(b2,"Our math from Freddie Mac average rates. Simplified:\nprincipal + interest only, no tax or insurance"),(b3,"Sources: Freddie Mac; AP, Dec 24, 2026"),
 (b4,"Fixed-rate loan. Taxes and insurance can still change."),(b5,"Source: Bank of Canada, Financial Stability Report, May 2026"),(s_('l7c')-.05,"Source: Bank of Canada rate decisions, Oct 28 and Dec 9, 2026"),(b6,"Source: Freddie Mac research, Feb 2023"),(b7,"Source: Freddie Mac research, Feb 2023 (Oct–Nov 2022 loans).\nCould have saved, not a promise"),(b8,"Follow for the next one"),(END-.42,S0)]
PT={}
for k in 'ADGBCHELJK':
    p=f'{H}/../frames/s/points_{k}.json'
    if os.path.exists(p):PT[k]=json.load(open(p))
PT['Z']=PT.get('A',{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, tag offset
lcdl=[(a+b)/2*.62+m*.38 for a,b,m in zip(P_('B','l0'),P_('B','l3'),P_('B','lcd'))]
TAGS=[('A',*P_('A','key'),.30,b0-.1,"Same key",250,-10),('D',*P_('D','keys'),s_('l2')+.9,b1-.1,"New keys, new loan",-60,190),('B',*lcdl,word('l4','$2,718')-.1,b3-.1,"New payment",60,330),('H',*P_('H','key'),s_('l6b')-.05,b5-.1,"Same rate as before",150,250),('E',*P_('E','c8'),s_('l7a')+.75,bl-.1,"Renewal day",60,130)]
KR=[(i,b3+.35+i*(word('l5','14')+.05-b3-.35)/13) for i in range(14)]          # one ring per key, 14 weeks
JR=[('k10',1),('k11',2),('k12',3)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
def line(c,s,y,z,a,x=64,mx=952,f='xb',col=WH):
    if a<=0:return
    q=tw(c,s,f,z)
    if q>mx:z*=mx/q
    put(c,s,x,y,f,z,col,a)
def pw(c,s,h):return tw(c,s,'xb',h*.74)+h*.86
def plate(c,s,x,y,h,t,t0,a=1,hit=None,hold=False):
    """enamel number plate, left edge x, top y; drops in at t0, swings and settles; returns its width"""
    if a<=0:return 0
    if t<t0 and not hold:return pw(c,s,h)
    z=h*.74;q=tw(c,s,'xb',z);w=q+h*.86;u=0 if hold else t-t0;t=0 if hold else t;k=ease(u/.22) if t0>0 else 1;th=math.radians(3.2)*math.exp(-u*3.0)*math.cos(u*10)+math.radians(.35)*math.sin(t*1.7+x)
    if hit is not None and t>hit:v=t-hit;th+=math.radians(2.6)*math.exp(-v*3.4)*math.sin(v*11);s_c=1+.055*math.exp(-v*5)*math.cos(v*9)
    else:s_c=1
    c.save();c.translate(x+w/2,y+h*.1-46*(1-k));c.rotate(th);c.scale(s_c,s_c);c.translate(-w/2,-h*.1);al=a*min(1,k*1.4)
    for d in range(5):rr(c,-2-d*2,8-d*1.2,w+4+d*4,h+6+d*3,h*.20+d*2);c.set_source_rgba(0,0,0,.085*al);c.fill()
    rr(c,0,0,w,h,h*.18);c.set_source_rgba(.93,.94,.93,al);c.fill();e=h*.050;rr(c,e,e,w-2*e,h-2*e,h*.14);g=C.LinearGradient(0,0,w*.25,h);g.add_color_stop_rgba(0,.075,.215,.47,al);g.add_color_stop_rgba(.5,.035,.125,.33,al);g.add_color_stop_rgba(1,.025,.085,.245,al);c.set_source(g);c.fill()
    e2=h*.085;rr(c,e2,e2,w-2*e2,h-2*e2,h*.11);c.set_source_rgba(.93,.94,.93,.55*al);c.set_line_width(h*.012);c.stroke()
    for X in(h*.21,w-h*.21):
        c.arc(X,h*.5,h*.050,0,7);c.set_source_rgba(.70,.62,.44,al);c.fill();c.set_line_width(h*.014);c.move_to(X-h*.030,h*.5-h*.018);c.line_to(X+h*.030,h*.5+h*.018);c.set_source_rgba(.20,.15,.08,al);c.stroke()
    put(c,s,h*.43+2,h*.5+z*.36+3,'xb',z,(.01,.03,.09),al*.6);put(c,s,h*.43,h*.5+z*.36,'xb',z,(.975,.975,.955),al)
    rr(c,e,e,w-2*e,h-2*e,h*.14);c.clip();g=C.LinearGradient(0,0,w*.5,h);g.add_color_stop_rgba(0,1,1,1,.20*al);g.add_color_stop_rgba(.38,1,1,1,.05*al);g.add_color_stop_rgba(.40,1,1,1,0);c.set_source(g);c.paint();c.restore();return w
def head(c,t,sc,TR):
    def A(t0,t1,d=.24):return (ease((t-t0-.10)/d) if t0>0 else 1)*(1-smooth((t-t1+.22)/.16))
    on=lambda t0,d=.24:ease((t-t0)/d)
    def hook(a,tt,hit=None,hold=False):
        line(c,"Same house.",312,118,a);line(c,"Same loan.",430,118,a);w=plate(c,"+$273",60,474,196,tt,0,a,hit,hold);line(c,"every",564,66,a,60+w+26);line(c,"month",632,66,a,60+w+26)
    if t<b0:hook(A(0,b0),t,s_('l1b')-.02)
    if b0<=t<b1:a=A(b0,b1);line(c,"In the US",276,46,a,f='sb',col=HO);line(c,"What one year did",382,102,a*on(s_('l2')-.05));line(c,"to a new mortgage",496,102,a*on(word('l2','a')-.15))
    if b1<=t<b2:
        a=A(b1,b2);line(c,"30-year fixed, US average",276,44,a,f='sb',col=HO);w=plate(c,"7.21%",60,312,170,t,word('l3a','7.21%')-.25,a);line(c,"today",422,76,a*on(word('l3a','7.21%')-.25),60+(w or 560)+28);k=word('l3b','6.18%')-.22;w=plate(c,"6.18%",60,508,142,t,k,a);line(c,"last Christmas",600,62,a*on(k),60+(w or 468)+28)
    if b2<=t<b3:
        a=A(b2,b3);line(c,"$400,000 loan, 30 years",276,46,a*on(word('l4','$400,000')-.1),f='sb',col=HO);w=plate(c,"$2,718",60,312,170,t,word('l4','$2,718')-.12,a);line(c,"a month",402,58,a*on(word('l4','a',1)-.1),60+(w or 640)+26);line(c,"today",462,58,a*on(word('l4','a',1)),60+(w or 640)+26);k=word('l4','$2,445')-.12;w=plate(c,"$2,445",60,508,134,t,k,a);line(c,"a year ago",598,58,a*on(k),60+(w or 505)+26)
    if b3<=t<b4:
        a=A(b3,b4);n=max(1,sum(t>=q for _,q in KR));last=max([q for _,q in KR if t>=q] or [b3]);line(c,"Above 7%",330,118,a*on(s_('l5')-.02));w=plate(c,str(n),60,372,196,t,b3+.15,a,last if n in(1,14) else None);line(c,"weeks" if n>1 else "week",466,78,a,60+(w or 300)+28);line(c,"in a row",546,78,a*on(word('l5','in')-.1),60+(w or 300)+28)
    if b4<=t<b5:
        a=A(b4,b5);k=s_('l6b')-.06
        if t<k:q=a*(1-on(k-.15,.14));line(c,"Already have",336,122,q);line(c,"a fixed loan?",466,122,q)
        else:line(c,"Your rate",336,128,a*on(k));line(c,"doesn’t move",470,128,a*on(word('l6b',"doesn't")-.08));line(c,"This is about new loans.",556,56,a*on(word('l6b','this')-.05),f='sb',col=HO)
    if b5<=t<bl:
        a=A(b5,bl);k=s_('l7b')-.06;line(c,"In Canada",276,48,a,f='sb',col=HO)
        if t<k:q=a*(1-on(k-.15,.14));line(c,"It hits when",386,120,q);line(c,"you renew",514,120,q*on(word('l7a','when')))
        else:line(c,"Last five-year loans",384,98,a*on(k));line(c,"from the pandemic",496,98,a*on(k+.15))
    if bl<=t<b6:
        a=A(bl,b6);m=s_('l7c')-.06;line(c,"In Canada: last five-year pandemic loans",276,42,a,f='sb',col=HO)
        if t<m:
            q=a*(1-on(m-.15,.14));line(c,"Payments at renewal",376,84,q);w=plate(c,"about +15%",60,424,150,t,word('l7b','15%')-.45,q)
            line(c,"on average (May 2026 estimate)",632,50,q*on(word('l7b','15%')+.05),f='sb')
        else:line(c,"Since that estimate:",372,74,a*on(m));w=plate(c,"2",60,418,190,t,m+.1,a,word('l7c','twice'));line(c,"Bank of Canada",502,64,a*on(m+.12),60+(w or 280)+28);line(c,"rate increases",578,64,a*on(m+.18),60+(w or 280)+28)
    if b6<=t<b7:a=A(b6,b7);line(c,"What you can do",276,48,a,f='sb',col=HO);line(c,"Ask more than",396,122,a*on(word('l8a','ask')-.1));line(c,"one lender",528,134,a*on(word('l8a','one',1)-.1))
    if b7<=t<b8:
        a=A(b7,b8);line(c,"US loans, late 2022",276,48,a,f='sb',col=HO);line(c,"4 quotes",400,128,a*on(word('l8b','4')-.1));w=plate(c,"$1,200+",60,444,178,t,word('l8b','$1,200')-.15,a);line(c,"a year",522,66,a*on(word('l8b','a')-.1),60+(w or 720)+24,250);line(c,"could be saved",592,46,a*on(word('l8b','a')-.05),60+(w or 720)+24,250,'sb')
    if t>=b8:
        x=smooth((t-(END-.28))/.20);a=(1-smooth((t-(END-.44))/.15))*ease((t-b8-.1)/.24);line(c,"What’s your rate",346,112,a);line(c,"right now?",470,112,a*on(word('l9','right')-.12));w=plate(c,"?%",60,506,150,t,b8+.35,a,word('l9','now'))
        if x>0:hook(x,0,None,True)
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.03,.05,.09,.62));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.35,.88,.52);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.03,.05,.09,.62));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n')
    for i,s in enumerate(L):
        z=26;q=tw(c,s,'sb',z)
        if q>970:z*=970/q;q=970
        put(c,s,540-q/2,1564-32*(len(L)-1-i),'sb',z,(.95,.96,.98),a)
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
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else END-.42;b=min(b,ch[-1]['e']+.7)
        if not a<=t<b:continue
        z=62;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.29;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>880:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=80;y0=1468-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2))
        for j,l in enumerate(L):
            q=S(l);x=540-(sum(q)+sp*(len(l)-1))/2;y=y0+lh*j+6*(1-kk)
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<max(v['e'],v['s']+.12)-.03
                if on:c.set_line_width(6);c.set_line_cap(1);u=ease((t-v['s']+.03)/.16);c.move_to(x+3,y+15);c.line_to(x+3+(qq-6)*u,y+15);c.set_source_rgba(*HO,kk);c.stroke()
                put(c,v['w'],x+2,y+3,'xb',z,(0,0,0),kk*.45);put(c,v['w'],x,y,'xb',z,HO if on else WH,kk*(1 if t>=v['s']-.03 else .74));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.30) if a>0 else 1,ease((b-t)/.2));ax,ay=P[i];z=34;q=tw(c,txt,'xb',z);w,h=q+78,62;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1330,max(720,ay+dy));hx,hy=cx-w/2+27,cy
        c.set_line_cap(1);c.set_line_width(3.2);c.move_to(ax,ay);c.curve_to(ax+(hx-ax)*.2*k,ay+(hy-ay)*.55*k+12,ax+(hx-ax)*.7*k,ay+(hy-ay)*.9*k+14,ax+(hx-ax)*k,ay+(hy-ay)*k);c.set_source_rgba(.97,.93,.84,.95*k);c.stroke()
        c.arc(ax,ay,7*k,0,7);c.set_source_rgba(*HO,1);c.fill();c.arc(ax,ay,17*k,0,7);c.set_line_width(3.2);c.set_source_rgba(1,1,1,.9);c.stroke()
        c.save();c.translate(hx,hy);c.rotate(math.radians(1.6*math.sin(t*1.9+i)));c.scale(.8+.2*k,.8+.2*k);X0,Y0=-27,-h/2;c.move_to(X0+22,Y0);c.line_to(X0+w,Y0);c.line_to(X0+w,Y0+h);c.line_to(X0+22,Y0+h);c.line_to(X0,Y0+h-20);c.line_to(X0,Y0+20);c.close_path();c.set_source_rgba(.955,.915,.82,.98*k);c.fill();c.arc(0,0,9,0,7);c.set_source_rgba(.60,.44,.20,k);c.set_line_width(5);c.stroke();put(c,txt,28,12,'xb',z,INK,k);c.restore()
def rings(c,t,sc,TR):
    if sc=='C':
        for i,q in KR:
            if t>=q and f'k{i}' in PT.get('C',{}):x,y=TR(*P_('C',f'k{i}'));k=ease((t-q)/.25);r=30*(1.7-.7*k);c.arc(x,y+2,r+18,0,7);c.set_line_width(6);c.set_source_rgba(*HO,k*(1-smooth((t-b4+.2)/.15)));c.stroke()
    if sc=='J':
        for j,(n,m) in enumerate(JR):
            q=word('l8a','ask')+.05+j*.32
            if t>=q and n in PT.get('J',{}):x,y=TR(*P_('J',n));k=ease((t-q)/.25)*(1-smooth((t-b7+.2)/.15));y+=4;c.new_path();c.arc(x,y,34*k,0,7);c.set_source_rgba(*HO,.97*k);c.fill();c.set_line_width(4);c.arc(x,y,34*k,0,7);c.set_source_rgba(1,1,1,.9*k);c.stroke();w=tw(c,str(m),'xb',42);put(c,str(m),x-w/2,y+15,'xb',42,INK,k)
def draw(fr,sc='',P=(),TR=lambda x,y:(x*1080,y*1920)):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);rings(c,t,sc,TR);tags(c,t,sc,P);top(c,t);head(c,t,sc,TR);source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
