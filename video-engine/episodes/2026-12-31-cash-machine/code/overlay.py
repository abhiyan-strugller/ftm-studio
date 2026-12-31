"""All words. This film's look: a dark glass bar with a thin glowing edge and a small status lamp; the edge, the lamp and the numbers take the colour of the story (cyan senses, green is good, red rejects, amber warns). In the captions the spoken word sits on a small coloured key."""
import math,json,numpy as np,cairocffi as C
from fonts import font
import film as Z
from film import s_,e_,w_,B,E,FR,sm,C0
END=FR/30;W_,H_=1080,1920;TL=Z.TL
WH,CY,GR,RD,AM,VI,GY=(1,1,1),(.32,.90,1.),(.38,1.,.55),(1.,.36,.32),(1.,.72,.20),(.80,.62,1.),(.78,.86,.92)
ACC=dict(S1=GR,S1b=CY,S2=CY,S3=GR,S4=GR,S5=CY,S6a=AM,S6b=CY,S7=CY,S8=RD,S9=CY,S10=GR,S11=AM,S12=GR,S13a=AM,S13b=AM,S14=RD,S15=CY,S16=VI,S9b=CY,S17=AM,S18=CY)
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):r=max(.1,min(r,w/2,h/2));c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1,sh=0):
    c.set_font_face(font(f));c.set_font_size(z)
    if sh:
        for d,al in((9,.16),(5,.26),(2.5,.40)):c.move_to(x,y+2);c.text_path(s);c.set_line_join(1);c.set_line_width(d*2);c.set_source_rgba(0,0,0,al*a*sh);c.stroke()
    c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
def neon(c,s,x,y,z,col,a=1,dark=1.):
    """number with a soft halo in its own colour"""
    c.set_font_face(font('xb'));c.set_font_size(z);c.move_to(x,y);c.text_path(s);p=c.copy_path();c.set_line_join(1)
    for d,al,k in((22,.10*dark,(0,0,0)),(14,.18*dark,(0,0,0)),(8,.26*dark,(0,0,0)),(11,.10,col),(5,.16,col)):c.new_path();c.append_path(p);c.set_line_width(d*2);c.set_source_rgba(*k,al*a);c.stroke()
    h=tuple(.62+.38*q for q in col);g=C.LinearGradient(0,y-z*.74,0,y);g.add_color_stop_rgba(0,*h,a);g.add_color_stop_rgba(1,*col,a);c.new_path();c.append_path(p);c.set_source(g);c.fill()
def glassbar(c,x,y,w,h,r,col,a):
    for d in range(6):pill(c,x-d*3,y+8-d,w+d*6,h+d*4,r+d*2,(0,0,0,.05*a))
    rr(c,x,y,w,h,r);g=C.LinearGradient(0,y,0,y+h);g.add_color_stop_rgba(0,.05,.09,.13,.80*a);g.add_color_stop_rgba(1,.01,.025,.045,.88*a);c.set_source(g);c.fill()
    for lw,al in((13,.08),(8,.13),(3,.95)):rr(c,x,y,w,h,r);c.set_line_width(lw);c.set_source_rgba(*col,al*a);c.stroke()
    c.move_to(x+r,y+4);c.line_to(x+w-r,y+4);c.set_line_width(2);c.set_source_rgba(1,1,1,.22*a);c.stroke()
# rows: ('t',text,size,font,colour,from) | ('n',text or fn(t),size,colour,from) glowing number
T=lambda s,z,t0,col=WH,f='xb':('t',s,z,f,col,t0)
N=lambda s,z,t0,col:('n',s,z,'xb',col,t0)
fl=Z.FL;FT=Z.FT
def count(t):return 0 if t<C0 else min(5,1+int((t-C0)/.6+1e-6))
REC=[(B['S1b'],E['S1b'],[T("The basic kind",50,s_('l1b')-.02,GY,'sb'),N("can’t tell",128,w_('l1b',"can't")-.10,AM)]),
 (B['S2'],w_('l2',"let's")-.10,[T("So how does it count?",74,s_('l2')-.02)]),(w_('l2',"let's")-.10,E['S2'],[N("Let’s open one up",92,w_('l2',"let's")-.08,CY)]),
 (B['S4'],E['S4'],[T("One box",60,w_('l4','each')-.08),N("one kind of bill",106,w_('l4','one')-.12,GR)]),
 (B['S5'],E['S5'],[T("Rubber rollers",56,s_('l5')-.02,GY,'sb'),N("peel off 1 bill",112,w_('l5','peel')-.12,CY)]),
 (B['S6a'],E['S6a'],[N("Stuck together?",112,w_('l6a','bills')-.05,AM)]),
 (B['S6b'],E['S6b'],[T("Feels how thick it is",60,w_('l6b','squeezed')-.12),N(lambda t:f"{.11*max(Z.gap6(Z.source('S6b',q)[1]) for q in np.linspace(min(t,w_('l6b','to')),t,24)):.2f} mm",112,w_('l6b','to')-.10,CY)]),
 (B['S7'],E['S7'],[T("One bill is about",50,s_('l7'),GY,'sb'),N("0.11 mm",156,w_('l7','tenth')-.12,CY),T("a tenth of a millimeter",52,w_('l7','millimeter')-.10),T("like a sheet of paper",52,w_('l7','like')-.05,CY)]),
 (B['S8'],w_('l8','so')-.10,[N("0.22 mm",150,s_('l8')-.05,RD),T("Too thick: probably 2 bills",60,w_('l8',"that's")-.05)]),(w_('l8','so')-.10,w_('l8','never')-.35,[T("Both go into the",52,w_('l8','drop')-.10,GY,'sb'),N("reject box",128,w_('l8','reject')-.12,RD)]),(w_('l8','never')-.35,E['S8'],[T("You never see them",80,w_('l8','never')-.30)]),
 (B['S9'],C0-.12,[T("Counted by",50,s_('l9a'),GY,'sb'),N("an electric eye",112,w_('l9a','electric')-.12,CY)]),(C0-.12,E['S9'],[N(lambda t:str(max(1,count(t))),180,C0-.10,GR),T("counted",46,C0-.10,WH,'sb')]),
 (B['S10'],E['S10'],[T("5 bills counted",56,s_('l10')+.05,GY,'sb'),N("$100",150,w_('l10','your')-.05,GR)]),
 (B['S11'],E['S11'],[T("The number on the bill",56,w_('l11','it')-.10,GY,'sb'),N("never read",136,w_('l11','never')-.10,AM)]),
 (B['S12'],E['S12'],[T("How does it know?",56,s_('l12'),GY,'sb'),N("A person filled the box",80,w_('l12','person')-.12,GR)]),
 (B['S13a'],E['S13a'],[T("Houston, 2018",60,w_('l13','houston')-.10),N("$100 bills in the $10 box",78,w_('l13','hundreds')-.12,AM)]),
 (B['S13b'],s_('l14a')-.12,[T("Out came",56,w_('l13','out')-.15,GY,'sb'),N("hundreds",140,w_('l13','hundreds',1)-.12,AM)]),(s_('l14a')-.12,E['S13b'],[T("The bank let people",56,s_('l14a')-.10,GY,'sb'),N("keep it",140,w_('l14a','keep')-.12,GR)]),
 (B['S14'],E['S14'],[T("Kansas, 2018: a bank",56,w_('l14b','bank')-.10,GY,'sb'),N("sued to get it back",92,w_('l14b','sued')-.12,RD)]),
 (B['S15'],w_('l15','said')-.10,[T("Asked for",54,w_('l15','asked')-.10,GY,'sb'),N("$360",160,w_('l15','$360')-.05,GR)]),(w_('l15','said')-.10,E['S15'],[T("Came out",54,w_('l15','said')-.05,GY,'sb'),N("$120",160,w_('l15','$120')-.05,RD),T("6 bills both times",56,w_('l15','came')+.10)]),
 (B['S16'],E['S16'],[T("Deposit machines",56,s_('l16'),GY,'sb'),N("do read your bills",96,w_('l16','do')-.10,VI)]),(B['S9b'],E['S9b'],[T("The basic kind",56,w_('l16','basic')-.15,GY,'sb'),N("just counts",128,w_('l16','just')-.12,CY)]),
 (B['S17'],w_('l17','if')-.12,[T("Count your cash",60,w_('l17','count')-.05,GY,'sb'),N("right there",132,w_('l17','right')-.12,AM)]),(w_('l17','if')-.12,s_('l17')+4.02,[T("Wrong amount?",60,w_('l17','if')-.10,GY,'sb'),N("Call your bank right away",80,w_('l17','call')-.12,GR)]),(s_('l17')+4.02,E['S17'],[N("There’s a time limit",92,s_('l17')+4.02,AM),T("US: within 60 days of the statement",46,s_('l17')+4.10),T("Canada: see your account agreement",46,s_('l17')+4.22)]),
 (B['S18'],END+1,[T("Next time",56,s_('l18')-.05,GY,'sb'),N("The tiny computer",96,w_('l18','tiny')-.12,CY),T("inside your bank card",66,w_('l18','inside')-.12)])]
SRC=dict(S1="One maker’s store-size model (Hyosung). Bigger ones hold more,\nand most are not filled to the top",S1b="Basic cash dispensers. Some machines have extra cameras. Notes are invented",S2="Simplified machine, not a real layout",S3="Example withdrawal. Screen and keys are invented",S4="Each box is set up for one kind of bill",S5="Slow motion. Some machines use suction cups instead",S6a="Paper shown much thicker than real",S6b="Slow motion, movement enlarged. The method varies by model",S7="US notes: 0.0043 inch (Bureau of Engraving and Printing). Hugely enlarged",S8="Two bills: 2 × 0.11 mm. Simplified",S9="Slow motion. Source: HowStuffWorks, dispenser patents",S10="Example: five $20 bills",S11="Basic cash dispensers. Notes are invented",S12="By bank staff or an outside company",S13a="One machine, November 2018. Source: the bank’s statement, CBS News",S13b="One machine, November 2018. Source: the bank’s statement, CBS News",S14="Lawrence Journal-World, 2018. The customers later agreed to pay it back",S15="Washington State, August 2025: the customer’s account, FOX 13 Seattle.\nThe mix of bills is our example",S16="They check the value, and if the note is real",S9b="Basic cash dispensers",S17="US: 12 CFR 1005.11. Canada: Financial Consumer Agency of Canada",S18="Simplified 3D model, not a real card")
SC=Z.SC
TAGS=[('S1b','n20',SC[0]+.45,E['S1b']-.2,"1 bill",-210,96,GR,(-330,288)),('S1b','n100',SC[0]+.95,E['S1b']-.2,"1 bill",40,-104,GR,(0,-64)),
('S4','b20',w_('l4','one')+.15,E['S4']-.2,"Only 20s here",-205,205,GR),
 ('S5','roll',B['S5']+.35,E['S5']-.2,"Rubber roller",-190,-235,CY),('S5','front',w_('l5','front')-.05,E['S5']-.2,"Next bill",-120,-130,GR),
 ('S6a','stuck',w_('l6a','stick')-.05,E['S6a']-.12,"Two bills",-40,190,AM,lambda t:(330,1040)),
 ('S6b','A',B['S6b']+.5,E['S6b']-.2,"This one moves",-10,250,CY,lambda t:(405-34*Z.gap6(Z.source('S6b',t)[1]),1010)),
 ('S6b','sens',w_('l6b','feel')-.10,E['S6b']-.2,"Sensor",285,20,GR),
 ('S8','flap',w_('l8','probably')+.05,w_('l8','box')-.05,"Flap",170,-120,AM),('S8','dbl',s_('l8')+.80,w_('l8','drop')-.20,"2 bills",150,190,RD),
 ('S9','eye',w_('l9a','electric')-.1,E['S9']-.2,"Light beam",-60,240,CY),
 ('S10','shut',B['S10']+.35,Z.w_('l10','opens')+.05,"Shutter",60,-190,GR),
 ('S11','num',w_('l11','number')-.15,E['S11']-.2,"Not read",-190,230,AM),('S11','eye',B['S11']+1.0,E['S11']-.2,"Only counts",-240,30,CY),
 ('S12','pack',w_('l12','filled')+.45,E['S12']-.2,"$20 bills",60,-170,GR),('S13a','pack',w_('l13','hundreds')+.45,E['S13a']-.2,"$100 bills",60,-170,AM),('S13a','lab',w_('l13','tens')-.1,E['S13a']-.2,"$10 box",-190,250,VI),
 ('S16','num',B['S16']+.7,E['S16']-.2,lambda t:"Reads the value",-150,205,VI),('S9b','eye',B['S9b']+.4,E['S9b']-.2,"Only counts",-60,250,CY),
 ('S18','chip',w_('l18','tiny')-.05,END+9,"The chip",150,230,CY)]
LH=lambda r:r[2]*(1.17 if r[0]=='t' else 1.10)
def rowtext(l,t):return l[1](t) if callable(l[1]) else l[1]
PAD=26;TOP=226
def panel(c,t,r,sc):
    t0,t1,L=r;out=smooth((t-(t1-.16))/.16) if t1<END else 0;al=1-out;hh=0;W=0;Y=[];col=next((l[4] for l in L if l[0]=='n'),ACC[sc])
    for l in L:
        u=smooth((t-l[5])/.22);Y.append((hh,u));hh+=LH(l)*u;s=l[1](t1) if callable(l[1]) else l[1];w=min(900,tw(c,s,l[3],l[2]))
        if u>0:W=max(W,w*(.6+.4*u))
    if hh<2:return
    h=hh+PAD*2*min(1,hh/60);w=W+96;x=540-w/2;y=TOP-20*out;al*=min(1,hh/40);glassbar(c,x,y,w,h,24,col,al)
    if h>60:
        q=.65+.35*math.sin(t*5.2);c.new_path();c.arc(x+26,y+26,14,0,7);c.set_source_rgba(*col,.22*al*q);c.fill();c.arc(x+26,y+26,6.5,0,7);c.set_source_rgba(*[.4+.6*k for k in col],al*(.5+.5*q));c.fill()
    c.save();rr(c,x+2,y+2,w-4,h-4,22);c.clip()
    for l,(yy,u) in zip(L,Y):
        if u<=0:continue
        yb=y+PAD+yy;s=rowtext(l,t);z=l[2];f=l[3];q=tw(c,s,f,z)
        if q>900:z*=900/q;q=900
        yt=yb+LH(l)*.80+(1-u)*16
        if l[0]=='n':neon(c,s,540-q/2,yt,z,l[4],al*u*u,.3)
        else:put(c,s,540-q/2,yt,f,z,l[4],al*u*u)
    c.restore()
def hook(c,t):
    """first seconds: the number fills the screen"""
    if t>=B['S1b']:return
    a=1-smooth((t-B['S1b']+.18)/.18);s="$160,000";pop=1+.06*math.exp(-t*5)*math.cos(t*16);z=250;q=tw(c,s,'xb',z);z*=955/q*pop*(1-.10*smooth((t-1.5)/1.));q=tw(c,s,'xb',z);y=800+10*math.exp(-t*4)
    c.save();c.translate(540,770);c.scale(1,.62);g=C.RadialGradient(0,0,80,0,0,640);g.add_color_stop_rgba(0,0,0,0,.46*a);g.add_color_stop_rgba(.55,0,0,0,.30*a);g.add_color_stop_rgba(1,0,0,0,0);c.set_source(g);c.rectangle(-640,-640,1280,1280);c.fill();c.restore();neon(c,s,540-q/2,y,z,GR,a)
    s2="can fit in one cash machine";z2=68;q2=tw(c,s2,'xb',z2);put(c,s2,540-q2/2,y+112,'xb',z2,WH,a,1)
    u=smooth((t-1.55)/.25)*a
    if u>0:
        s3="4 boxes × 2,000 bills × $20";z3=52;q3=tw(c,s3,'xb',z3);glassbar(c,540-q3/2-36,y+166,q3+72,92,20,GR,u);put(c,s3,540-q3/2,y+230,'xb',z3,WH,u)
def top(c,t):
    a=smooth((t-.4)/.4)
    if a<=0:return
    y=160;hh=44;w=tw(c,'Follow the Money','xb',25)+64;pill(c,44,y,w,hh,22,(.01,.025,.045,.72*a));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(62,y+30);c.line_to(70,y+22);c.line_to(76,y+27);c.line_to(88,y+13);c.set_source_rgba(*GR,a);c.stroke();put(c,'Follow the Money',98,y+31,'xb',25,WH,a)
    s='Simplified 3D model';q=tw(c,s,'sb',25);pill(c,1036-q-36,y,q+36,hh,22,(.01,.025,.045,.72*a));put(c,s,1036-q-18,y+31,'sb',25,WH,a)
def source(c,t,sc):
    a=ease((t-B[sc])/.25);L=SRC[sc].split('\n');z=26;Q=[tw(c,s,'sb',z) for s in L];m=min(1,960/max(Q));w=max(Q)*m+40;h=32*len(L)+14;pill(c,540-w/2,1570-h,w,h,16,(.01,.025,.045,.76*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1570-h+31+32*i,'sb',z*m,(.93,.96,.98),a)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or (cur[-1]['w'][-1] in'.?!:' and w['line']!='l9b') or n>30 or (cur[-1]['w'][-1]==',' and n>18)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b_ in zip(ch,ch[1:]):
        if len(b_)==1 and a[-1]['line']==b_[0]['line'] and a[-1]['w'][-1] not in'.?!,:' and len(a)>2:b_.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t,sc):
    col=ACC[sc]
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;q_=CH[i+1][0]['s']-.06 if i+1<len(CH) else END;q_=min(q_,ch[-1]['e']+.6)
        if not a<=t<q_:continue
        z=64;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.31;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>840:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=82;y0=1436-lh*(len(L)-1);kk=1. if i and CH[i-1][-1]['e']+.6>=a-.001 else ease((t-a)/.12);WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+110
        g=C.LinearGradient(0,y0-90,0,y0+lh*(len(L)-1)+50);[g.add_color_stop_rgba(p,0,.012,.03,v*kk) for p,v in((0,0),(.3,.50),(.75,.50),(1,0))];c.set_source(g);c.rectangle(0,y0-90,1080,lh*(len(L)-1)+140);c.fill()
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                nx=[w['s'] for w in ch if w['s']>v['s']];on=v['s']-.03<=t<min([max(v['e'],v['s']+.12)]+nx[:1])-.03      # only one word lights up at a time
                if on:pill(c,x-10,y-55,qq+20,73,14,(*col,kk));put(c,v['w'],x,y,'xb',z,(.01,.03,.05),kk)
                else:put(c,v['w'],x,y,'xb',z,WH,kk*(1 if t>=v['s']-.03 else .74),.7)
                x+=qq+sp
        return
def tags(c,t,sc,pt):
    for (s,p,a,b_,txt,dx,dy,col,*of) in TAGS:
        if s!=sc or not a<=t<b_:continue
        k=min(ease((t-a)/.28),ease((b_-t)/.16));ax,ay=pt(s,p,t)[:2];ax,ay=(of[0](t) if callable(of[0]) else (ax+of[0][0],ay+of[0][1])) if of else (ax,ay);s_x=txt(t) if callable(txt) else txt;z=36;q=tw(c,s_x,'xb',z);w,h=q+52,64;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1270,max(600,ay+dy));up=cy>ay;ex=min(cx+w/2-26,max(cx-w/2+26,ax));ey=cy-h/2 if up else cy+h/2
        c.new_path();c.set_line_cap(1)
        for lw,cl in((7,(0,0,0,.45*k)),(3.4,(*col,.95*k))):c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_line_width(lw);c.set_source_rgba(*cl);c.stroke()
        c.arc(ax,ay,9*k,0,7);c.set_source_rgba(1,1,1,k);c.fill();c.arc(ax,ay,17*k,0,7);c.set_line_width(3.4);c.set_source_rgba(*col,.95*k);c.stroke()
        glassbar(c,cx-w/2,cy-h/2,w,h,32,col,k);put(c,s_x,cx-q/2,cy+13,'xb',z,WH,k)
def draw(t,sc,pt):
    s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);hook(c,t);tags(c,t,sc,pt)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r,sc)
    top(c,t);source(c,t,sc);caption(c,t,sc);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
