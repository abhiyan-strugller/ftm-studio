"""All words, drawn flat over the photographs. This film's own look: a till receipt that is printed line by line out of a dark slot, small signal lamps, tear-off edges."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,MINT,INK,RED,GRN,GRY,AMB=(1,1,1),(.56,.98,.74),(.085,.10,.10),(.78,.085,.06),(.02,.40,.24),(.36,.39,.39),(.93,.58,.10)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
mid=lambda a,b:(e_(a)+s_(b))/2
c1,c2=mid('l1','l2a'),mid('l2a','l2b');c3=word('l2b','landlords')-.12;c4=word('l2b','cable')-.10;c5,c6,c7,c8,c9,c10,c11,c12=mid('l2b','l3a'),mid('l3a','l3b'),mid('l3b','l4a'),mid('l4a','l4b'),mid('l4b','l5'),mid('l5','l6a'),mid('l6a','l6b'),mid('l6b','l7');cz=END-.30
CUT=[('A',0,c1),('B',c1,c2),('C',c2,c3),('D',c3,c4),('K',c4,c5),('S',c5,c6),('H',c6,c7),('P',c7,c8),('E',c8,c9),('Q',c9,c10),('R',c10,c11),('F',c11,c12),('G',c12,cz),('Z',cz,END)]
S0="US bill payments. Sources: CSG; PYMNTS, Dec 24, 2026"
SRC=[(0,S0),(c1,"Source: CSG calls it a cyberattack; via PYMNTS, Dec 24, 2026"),(c2,"Sources: DC Water; Rentvine (rent software);\nSuffolk Times (town taxes); Village News (cable)"),(c5,"Source: CSG Forte status page, Dec 17, 2026, as reported.\nLights are an illustration, not live status"),(c6,"Source: CSG update, Dec 24, 2026, via PYMNTS.\nLights are an illustration, not live status"),(c7,"Source: Rentvine help page on the outage, Dec 2026"),(c8,"Source: Rentvine help page on the outage, Dec 2026.\nSimplified: it depends on how you paid"),(c9,"Source: DC Water notice, Dec 18, 2026.\nLate fees and shutoffs paused during the disruption"),(c10,"Sources: PYMNTS and Newsweek, Dec 24, 2026. DC Water\nsees no sign its own customers' data was compromised"),(c11,"Advice: US Federal Trade Commission, text scams"),(c12,"Follow for the next one"),(cz,S0)]
PT={}
for k in 'ABCDKHEFG':
    p=f'{H}/../frames/s/points_{k}.json'
    if not os.path.exists(p):p=p.replace('/s/','/t/')
    if os.path.exists(p):PT[k]=json.load(open(p))
BASE=dict(S='B',P='A',Q='C',R='K',Z='A');b_=lambda s:BASE.get(s,s)
for a,b in BASE.items():PT[a]=PT.get(b,{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, offset, lamp colour
TAGS=[('A',*P_('A','screen'),.35,c1-.30,"Payment stuck",330,190,RED),('B',*P_('B','red'),word('l2a','company')-.05,c2-.30,"One company in the middle",40,250,AMB),
 ('C',*P_('C','tip'),word('l2b','water')-.10,c3-.30,"Water bill",-300,40,RED),('D',*P_('D','lock'),c3+.28,c4-.28,"Rent",150,190,RED),('K',*P_('K','red'),c4+.28,c5-.30,"Cable bill",130,230,RED),
 ('H',*P_('H','l0'),word('l3b','back')+.10,c7-.30,"Some are back",20,-150,GRN),('H',*P_('H','l3'),word('l3b','date')-.05,c7-.30,"Some still wait",40,-150,RED),
 ('E',*P_('E','s1'),word('l4b','first')-.05,c9-.30,"Payment 1: still pending",-360,78,AMB),('E',*P_('E','s2'),word('l4b','second')-.05,c9-.30,"Payment 2",-370,10,RED),
 ('F',P_('F','edge')[0]+.06,P_('F','edge')[1]-.050,word('l6b','text')-.05,c12-.30,"Unexpected text",40,-190,AMB)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
w_=word
# receipts: from, to, width, [text, size, font, colour, printed at, lamp]
HOOK=[("Bill payment",102,'xb',INK,-9,None),("failed?",134,'xb',RED,-9,None)]
REC=[(0,c1,800,HOOK+[("It might not be",62,'xb',INK,w_('l1','it')-.10,None),("your fault.",62,'xb',GRN,w_('l1','your',1)-.10,None)]),
 (c1,c2,800,[("A cyberattack",104,'xb',INK,s_('l2a')-.02,None),("hit CSG",150,'xb',RED,w_('l2a','hit')-.12,None),("a bill payment company",50,'sb',GRY,w_('l2a','company')-.05,None)]),
 (c2,c5,800,[("It handles payments for",50,'sb',GRY,s_('l2b')-.02,None),("Water utilities",84,'xb',INK,w_('l2b','water')-.12,RED),("Landlords",84,'xb',INK,w_('l2b','landlords')-.02,RED),("Towns",84,'xb',INK,w_('l2b','towns')-.06,RED),("Cable companies",84,'xb',INK,w_('l2b','cable')+.04,RED)]),
 (c5,c6,800,[("Payment system down",58,'sb',GRY,s_('l3a')-.02,None),("December 17",122,'xb',RED,w_('l3a','december')-.30,None)]),
 (c6,c7,800,[("Yesterday, CSG said:",50,'sb',GRY,s_('l3b')-.02,None),("Coming back",112,'xb',INK,w_('l3b','customers')-.02,None),("in stages",112,'xb',GRN,w_('l3b','in')-.10,None),("through the holiday weekend",48,'sb',GRY,w_('l3b','through')-.05,None),("No date for everyone yet",56,'xb',RED,w_('l3b','no')-.15,None)]),
 (c7,c8,800,[("Two things to do",56,'sb',GRY,w_('l4a','two')-.25,None),("1. Don’t just",108,'xb',INK,w_('l4a',"don't")-.10,None),("pay again",128,'xb',RED,w_('l4a','pay')-.10,None)]),
 (c8,c9,800,[("Check your",96,'xb',INK,s_('l4b')-.02,None),("bank account",108,'xb',GRN,w_('l4b','bank')-.10,None),("You could be charged twice",53,'xb',RED,w_('l4b','second')-.10,None)]),
 (c9,c10,800,[("2. Ask about",104,'xb',INK,s_('l5')-.02,None),("late fees",128,'xb',GRN,w_('l5','late')-.08,None),("DC Water paused them. Yours?",47,'xb',INK,w_('l5','dc')-.05,None)]),
 (c10,c11,800,[("Was customer",96,'xb',INK,s_('l6a')-.02,None),("data taken?",112,'xb',INK,s_('l6a')+.30,None),("CSG hasn’t said",78,'xb',RED,w_('l6a',"hasn't")-.10,None),("publicly",78,'xb',RED,w_('l6a','publicly')-.10,None)]),
 (c11,c12,800,[("“Payment failed” text?",62,'xb',INK,w_('l6b','text')-.25,None),("Don’t tap",122,'xb',RED,w_('l6b',"don't")-.08,None),("Go to the company you pay",52,'xb',GRN,w_('l6b','go')-.08,None)]),
 (c12,cz,800,[("Did one of your",88,'xb',INK,s_('l7')-.02,None),("bills get stuck?",96,'xb',RED,w_('l7','bills')-.12,None),("Merry Christmas",92,'xb',GRN,w_('l8','merry')-.12,None)]),
 (cz,END+1,800,HOOK)]
LH=lambda z:z*1.13;PAD=26;TOP=226
_z=[abs((i*7919%13)/13-.5)*2 for i in range(80)]
def receipt(c,t,r):
    t0,t1,w,L=r;Hm=PAD*2+sum(LH(l[1]) for l in L);full=(PAD*2+sum(LH(l[1]) for l in L)) if len(L)>2 else PAD*2+sum(LH(l[1]) for l in REC[0][3]);slot=TOP+full;x=72
    h=0
    for i,l in enumerate(L):
        u=1 if l[4]<0 else (t-l[4])/.20;u=min(1,max(0,u));h+=(LH(l[1])+(PAD*2 if i==0 else 0))*smooth(u)
    out=smooth((t-(t1-.20))/.20) if t1<END else 0;inn=ease((t-t0-.05)/.2) if t0>0 and t0!=cz else 1
    if h<2:h=0
    # printer slot
    sa=inn*(1-out)
    if sa<=0:return
    c.save();c.translate(0,-26*out)
    for d in range(5):pill(c,x-20-d*3,slot-8-d*2+6,w+40+d*6,26+d*5,13+d*2,(0,0,0,.06*sa))
    if h>0:
        th=math.radians(.35)*math.sin(t*1.3+t0);c.save();c.translate(x+w/2,slot);c.rotate(th);c.translate(-(x+w/2),-slot);c.rectangle(-50,-200,1300,slot+200);c.clip();y=slot-h
        def path(dx=0,dy=0):
            n=28;q=w/n;c.new_path();c.move_to(x+dx,slot+dy);c.line_to(x+dx,y+9+dy)
            for i in range(n):c.line_to(x+dx+(i+.5)*q,y-7-3*_z[i]+dy);c.line_to(x+dx+(i+1)*q,y+9+dy)
            c.line_to(x+w+dx,slot+dy);c.close_path()
        for d in range(6):path(6+d*2,8+d*3);c.set_source_rgba(0,0,0,.055*sa);c.fill()
        path();g=C.LinearGradient(0,y,0,slot);g.add_color_stop_rgba(0,.935,.94,.925,sa);g.add_color_stop_rgba(.10,.985,.985,.97,sa);g.add_color_stop_rgba(.75,.965,.968,.952,sa);g.add_color_stop_rgba(1,.80,.815,.805,sa);c.set_source(g);c.fill_preserve();g=C.LinearGradient(x,0,x+w,0);g.add_color_stop_rgba(0,0,0,0,.075*sa);g.add_color_stop_rgba(.06,0,0,0,0);g.add_color_stop_rgba(.9,0,0,0,0);g.add_color_stop_rgba(1,0,0,0,.10*sa);c.set_source(g);c.fill()
        yy=y+PAD
        for l in L:
            s,z,f,col,tr,lamp=l;q=tw(c,s,f,z);lx=x+40
            if lamp:q+=z*.62
            if q>w-76:z2=z*(w-76)/q
            else:z2=z
            base=yy+LH(z)*.78
            if t>=tr or tr<0:
                if lamp:c.new_path();c.arc(lx+z*.20,base-z*.33,z*.17,0,7);c.set_source_rgba(*lamp,sa);c.fill();lx+=z*.62
                put(c,s,lx,base,f,z2,col,sa*.97)
            yy+=LH(z)
        c.restore()
    pill(c,x-20,slot-9,w+40,20,10,(.075,.09,.09,.97*sa));pill(c,x-13,slot-6,w+26,4,2,(.45,.50,.49,.55*sa));c.restore()
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.03,.07,.065,.72));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.35,.88,.52);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.03,.07,.065,.72));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=26;Q=[tw(c,s,'sb',z) for s in L];m=min(1,940/max(Q));w=max(Q)*m+40;h=32*len(L)+14;pill(c,540-w/2,1572-h,w,h,16,(.03,.06,.055,.62*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1572-h+31+32*i,'sb',z*m,(.95,.97,.96),a)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or (w['line']=='l6a' and w['w']=='if') or cur[-1]['w'][-1] in'.?!:' or n>32 or (cur[-1]['w'][-1]==',' and n>18)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b in zip(ch,ch[1:]):
        if len(b)==1 and a[-1]['line']==b[0]['line'] and a[-1]['w'][-1] not in'.?!,:' and len(a)>2:b.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else cz;b=min(b,ch[-1]['e']+.7,min([q for _,q,_ in CUT if q>ch[-1]['e']-.05] or [END]))      # no old words over the next picture
        if not a<=t<b:continue
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.29;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=76;y0=1452-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-66,w,lh*len(L)+24,26,(.03,.06,.055,.60*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<max(v['e'],v['s']+.12)-.03
                if on:u=ease((t-v['s']+.03)/.12);c.new_path();c.arc(x+qq/2,y+16,5.5*u,0,7);c.set_source_rgba(*MINT,kk);c.fill()
                put(c,v['w'],x,y,'xb',z,MINT if on else WH,kk*(1 if t>=v['s']-.03 else .70));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy,col) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.28),ease((b-t)/.16));ax,ay=P[i];z=35;q=tw(c,txt,'xb',z);w,h=q+86,64;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1290,max(760,ay+dy));up=cy>ay;ex=min(cx+w/2-34,max(cx-w/2+34,ax));ey=cy-h/2 if up else cy+h/2
        if abs(cy-ay)<h/2+14:ex=cx-w/2 if cx>ax else cx+w/2;ey=cy
        c.new_path();c.set_line_cap(1);c.set_line_width(3.4);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(1,1,1,.92*k);c.stroke();c.arc(ax,ay,8*k,0,7);c.set_source_rgba(1,1,1,k);c.fill();c.arc(ax,ay,18*k,0,7);c.set_line_width(3);c.set_source_rgba(1,1,1,.8*k);c.stroke()
        pill(c,cx-w/2,cy-h/2,w,h,h/2,(.03,.07,.065,.90*k));lc=tuple(min(1,v*1.25+.05) for v in col);c.new_path();c.arc(cx-w/2+32,cy,16,0,7);c.set_source_rgba(*lc,.30*k);c.fill();c.arc(cx-w/2+32,cy,9.5,0,7);c.set_source_rgba(*lc,k);c.fill();put(c,txt,cx-w/2+58,cy+12.5,'xb',z,WH,k)
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for r in REC:
        if r[0]<=t<r[1]:receipt(c,t,r)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
