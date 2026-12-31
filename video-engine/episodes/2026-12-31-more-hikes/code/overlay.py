"""All words, drawn flat over the photographs. This film's own look: a plum bank card. Numbers are raised out of the plastic with silver foil on top, pressed in one after another; words are flat print; coral = costs you, mint = helps you."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,COR,MNT,GRY=(.985,.97,.955),(1.,.56,.47),(.56,.95,.76),(.82,.78,.81);AMB=COR
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
w_=word;mid=lambda a,b:(e_(a)+s_(b))/2
ORDER=['l1b','l2','l3a','l3b','l4a','l4b','l5a','l5b','l6a','l6b','l7','l8','l9']
CT=[mid(a,b) for a,b in zip(ORDER,ORDER[1:])];c1,c2,c3,c4,c5,c6,c7,c8,c9,c10,c11,c12=CT;cz=END-.30
# A cards, B minutes, M the same pages closer (pen tip), C cart, D card stack, K chip, E one token, S stacks, J full jar, L nearly empty jar, G mug in the snow, H calendar, Q cards from the other side, Z = first frame
NM='ABMCDKESJLGHQ';CUT=[(NM[i],([0]+CT)[i],(CT+[cz])[i]) for i in range(13)]+[('Z',cz,END)]
S0="Our math: $5,000 x 22.36% / 12 months. Rate: Fed G.19,\naverage for accounts charged interest, 3rd quarter 2026"
SRC=[(0,S0),(c1,"Source: Fed minutes of Dec 8–9, released Dec 30, 2026.\nThe officials’ own view, not a decision"),(c2,"Source: Federal Reserve. Hikes of a quarter point\non September 16 and December 9, 2026"),(c3,"Source: Fed minutes, released Dec 30, 2026: “most\nparticipants” on progress toward the 2% goal"),(c4,"Source: CNBC, Sept 16, 2026. Most cards have a\nvariable rate. Not every card moves"),(c5,"Source: Federal Reserve G.19, 3rd quarter 2026.\nAverage for accounts charged interest"),(c6,"Our math: $5,000 x 0.25% = $12.50 a year"),(c7,"True for variable rates.\nFixed-rate debt doesn’t move"),(c8,"Sources: Bankrate and Yahoo Finance, December 2026.\nTop offers, often with conditions"),(c9,"Source: FDIC national rate for savings accounts,\nDecember 2026, via FRED"),(c10,"Sources: Bank of Canada, Dec 9, 2026. The big banks’\nprime rate is 4.95% since Dec 10"),(c11,"Sources: Federal Reserve and Bank of Canada\ncalendars for 2027"),(c12,"Averages. Your own rate can be higher or lower"),(cz,S0)]
PT={}
for k in NM:
    for d in('s','t'):
        p=f'{H}/../frames/{d}/points_{k}.json'
        if os.path.exists(p):PT[k]=json.load(open(p));break
BASE=dict(Z='A',M='B');b_=lambda s:BASE.get(s,s);PT['Z']=PT.get('A',{});PT['M']=PT.get('B',{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, offset, lamp colour
TAGS=[('B',*P_('B','page'),c1+.9,c2-.28,"Minutes of December 8–9",40,-190,COR),('D',*P_('D','edge'),w_('l4a','follow')-.1,c5-.28,"Variable rate",40,200,COR),('E',*P_('E','one'),w_('l5a','dollar')+.1,c7-.28,"1 hike",60,190,COR),('S',*P_('S','s3'),s_('l5b')+.35,c8-.28,"More hikes",-250,250,COR),('L',*P_('L','jar'),w_('l6b','less')+.3,c10-.28,"43¢ a year on $100",40,220,COR)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):h=max(h,1);r=max(.1,min(r,w/2,h/2));c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
# ---------------- the card: rows are ('t', text, size, font, colour, from) or ('e', raised text, size, foil colour, from)
FOIL=(.93,.93,.95);RED=(1.,.66,.58);GRN=(.70,.98,.84)
A0=[('t',"$5,000 of card debt costs",60,'sb',WH,-9),('e',"$93",236,FOIL,.16),('t',"a month, in interest alone",62,'xb',COR,-9),('t',"at the average rate",46,'sb',GRY,-9)]
REC=[(0,c1,A0),
 (c1,c2,[('t',"Almost all Fed officials",80,'xb',WH,w_('l2','almost')-.55),('t',"see more rate hikes ahead",74,'xb',COR,w_('l2','see')-.12)]),
 (c2,c3,[('t',"2 hikes this year. Fed rate now:",52,'sb',WH,s_('l3a')-.12),('e',"4–4.25%",176,FOIL,w_('l3a','raised')-.1)]),
 (c3,c4,[('t',"Progress on inflation:",64,'sb',WH,s_('l3b')-.05),('e',"stalled",176,RED,w_('l3b','stalled')-.45)]),
 (c4,c5,[('t',"Most credit cards",92,'xb',WH,w_('l4a','most')-.35),('t',"follow the Fed",92,'xb',COR,w_('l4a','follow')-.12)]),
 (c5,c6,[('t',"Average rate if you carry a balance",50,'sb',WH,s_('l4b')-.05),('e',"22.4%",210,RED,w_('l4b','about')-.25),('t',"and that’s before the last hike",54,'xb',COR,w_('l4b','before')-.12)]),
 (c6,c7,[('t',"One hike, on $5,000:",60,'sb',WH,s_('l5a')+.1),('e',"+$1",226,FOIL,w_('l5a','dollar')-.35),('t',"a month",62,'xb',WH,w_('l5a','month')-.12)]),
 (c7,c8,[('t',"But hikes add up",100,'xb',WH,s_('l5b')-.05),('t',"even on money you already owe",56,'xb',COR,w_('l5b','money')-.25)]),
 (c8,c9,[('t',"The good side: savers",60,'sb',MNT,s_('l6a')-.05),('e',"4%+",226,GRN,w_('l6a','more')-.25),('t',"at some savings accounts",56,'xb',WH,w_('l6a','4%')-.05)]),
 (c9,c10,[('t',"FDIC national average",60,'sb',WH,s_('l6b')-.05),('e',"0.43%",210,FOIL,w_('l6b','less')-.25)]),
 (c10,c11,[('t',"Bank of Canada, December 9",56,'sb',WH,s_('l7')-.05),('e',"2.75%",200,FOIL,w_('l7','raised')-.15),('t',"Variable mortgages and",56,'xb',WH,w_('l7','variable')-.12),('t',"credit lines cost more",56,'xb',COR,w_('l7','credit')-.12)]),
 (c11,c12,[('t',"Nothing is decided yet",82,'xb',WH,s_('l8')-.05),('t',"Next decision, both central banks:",48,'sb',GRY,w_('l8','both')-.05),('t',"January 27",104,'xb',COR,w_('l8','january')-.15)]),
 (c12,cz,[('t',"What rate is your card",78,'xb',WH,s_('l9')-.10),('t',"charging you?",108,'xb',COR,w_('l9','charging')-.15)]),(cz,END+1,A0)]
LH=lambda r:r[2]*1.17 if r[0]=='t' else r[2]*1.10
PAD=30;TOP=226;KERN=.045
def ewidth(c,s,z):return sum(tw(c,ch,'xb',z)+z*KERN for ch in s)-z*KERN
def outline(c,ch,x,y,z):c.set_font_face(font('xb'));c.set_font_size(z);c.new_path();c.move_to(x,y);c.text_path(ch)
def press(t,t0,i):u=(t-t0-i*.085)/.16;return 0 if u<=0 else (1.18-.18*smooth((u-1)/.6) if u>1 else 1.18*smooth(u))
def raised(c,s,cx,y,z,t,t0,col,a):
    """raised letters: a dark side towards the lower right, a lit rim towards the upper left, foil on the flat top"""
    x=cx-ewidth(c,s,z)/2
    for i,ch in enumerate(s):
        k=press(t,t0,i);h=z*.030*k;w=tw(c,ch,'xb',z)
        if k<=.02:outline(c,ch,x,y,z);c.set_source_rgba(*[.66*v for v in col],a);c.fill()          # still flat: just print
        else:
            for d in range(5,0,-1):outline(c,ch,x+h*.9+d*1.5*k,y+h*1.0+d*1.9*k,z);c.set_source_rgba(0,0,0,.075*a);c.fill()
            n=max(2,int(h))
            for d in range(n,0,-1):f=d/n;outline(c,ch,x+h*.62*f,y+h*.75*f,z);c.set_source_rgba(.13+.10*(1-f),.075+.07*(1-f),.15+.10*(1-f),a);c.fill()
            outline(c,ch,x-1.6*k,y-2.0*k,z);c.set_source_rgba(1,1,1,.80*a);c.fill();outline(c,ch,x,y,z);g=C.LinearGradient(x,y-z*.74,x+z*.22,y+z*.04);R_,G_,B_=col
            for p,v in((0,1.07),(.36,.93),(.47,1.07),(.64,.86),(1,.72)):g.add_color_stop_rgba(p,min(1,R_*v),min(1,G_*v),min(1,B_*v),a)
            c.set_source(g);c.fill()
        x+=w+z*KERN
def waves(c,x,y,w,h,a):
    c.set_line_width(1.4)
    for k in range(int(h/15)+8):
        c.new_path()
        for i in range(0,int(w)+24,24):yy=y-40+k*15+26*math.sin(i*.0062+k*.05)+10*math.sin(i*.0155+k*.09);(c.move_to if i==0 else c.line_to)(x+i,yy)
        c.set_source_rgba(.86,.66,.80,.085*a);c.stroke()
def panel(c,t,r):
    t0,t1,L=r;out=smooth((t-(t1-.36))/.20) if t1<END else 0;al=1-out;hh=0;Y=[]
    for l in L:tr=l[5] if l[0]=='t' else (l[4]-.22 if t0 else -9);u=1 if tr<0 else smooth((t-tr)/.18);Y.append((hh,u));hh+=LH(l)*u
    if hh<2:return
    h=hh+PAD*2*min(1,hh/60);x,w=54,972;y=TOP-20*out;R=38
    for d in range(7):pill(c,x-d*3+3,y+10-d,w+d*6-4,h+d*4,R+d*2,(0,0,0,.042*al))
    rr(c,x,y,w,h,R);g=C.LinearGradient(x,y,x+w,y+h);g.add_color_stop_rgba(0,.205,.115,.215,.95*al);g.add_color_stop_rgba(.55,.130,.070,.145,.95*al);g.add_color_stop_rgba(1,.085,.045,.105,.95*al);c.set_source(g);c.fill()
    c.save();rr(c,x,y,w,h,R);c.clip();waves(c,x,y,w,h,al);u=((t-t0)*.16+.12)%1.6-.3;g=C.LinearGradient(x+w*(u-.16),y,x+w*(u+.16),y+90)
    for p,v in((0,0),(.5,.085),(1,0)):g.add_color_stop_rgba(p,1,.94,.92,v*al)
    c.set_source(g);c.paint();c.restore();rr(c,x+1.2,y+1.2,w-2.4,h-2.4,R-1);c.set_line_width(2.2);g=C.LinearGradient(0,y,0,y+h);g.add_color_stop_rgba(0,1,.90,.92,.52*al);g.add_color_stop_rgba(.5,.8,.6,.75,.20*al);g.add_color_stop_rgba(1,.5,.35,.5,.30*al);c.set_source(g);c.stroke()
    c.save();rr(c,x+2,y+2,w-4,h-4,R-2);c.clip()
    for l,(yy,u) in zip(L,Y):
        if u<=0:continue
        yb=y+PAD+yy
        if l[0]=='t':
            z=l[2];q=tw(c,l[1],l[3],z)
            if q>892:z*=892/q;q=892
            put(c,l[1],540-q/2,yb+LH(l)*.80+(1-u)*16,l[3],z,l[4],al*u**2)
        else:z=l[2];q=ewidth(c,l[1],z);z*=min(1,880/q);raised(c,l[1],540,yb+l[2]*.90,z,t if t0!=cz else 0,l[4],l[3],al*u)
    c.restore()
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.075,.04,.085,.74));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.56,.95,.76);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.075,.04,.085,.74));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=26;Q=[tw(c,s,'sb',z) for s in L];m=min(1,940/max(Q));w=max(Q)*m+40;h=32*len(L)+14;pill(c,540-w/2,1572-h,w,h,16,(.075,.04,.085,.86*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1572-h+31+32*i,'sb',z*m,(.95,.97,.98),a)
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
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else cz;b=min(b,ch[-1]['e']+.7,min([q for _,q,_ in CUT if q>ch[-1]['e']-.05] or [END]))
        if not a<=t<b:continue
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.29;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=76;y0=1444-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-66,w,lh*len(L)+20,26,(.075,.04,.085,.82*kk))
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
        pill(c,cx-w/2,cy-h/2,w,h,14,(.075,.04,.085,.90*k));lc=tuple(min(1,v*1.2+.04) for v in col);pill(c,cx-w/2+20,cy-15,22,30,5,(*lc,k));c.set_line_width(2);c.move_to(cx-w/2+20,cy);c.line_to(cx-w/2+42,cy);c.set_source_rgba(0,0,0,.45*k);c.stroke();put(c,txt,cx-w/2+58,cy+12.5,'xb',z,WH,k)
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
