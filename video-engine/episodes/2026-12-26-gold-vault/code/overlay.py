"""All words. This film's look: small dark steel plates with a thin gold edge and four rivets; white and gold type; the spoken word turns gold."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
import shots as Z
from shots import s_,e_,w_,B,FR,sm
END=FR/30;W_,H_=1080,1920;TL=Z.TL
WH,GD,RED,GRN,GRY,CY=(1,1,1),(1.,.78,.30),(1.,.36,.28),(.45,.93,.62),(.80,.85,.89),(.40,.88,1.)
b=dict(zip(Z.IDS,zip(B,B[1:])))
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
def goldtext(c,s,x,y,z,a=1):
    c.set_font_face(font('xb'));c.set_font_size(z);c.move_to(x,y);c.text_path(s);p=c.copy_path()
    for d,al in((14,.10),(9,.16),(5,.24)):c.new_path();c.append_path(p);c.set_line_join(1);c.set_line_width(d*2);c.set_source_rgba(0,0,0,al*a);c.stroke()
    g=C.LinearGradient(0,y-z*.74,0,y);[g.add_color_stop_rgba(q,*k,a) for q,k in((0,(1,.95,.72)),(.45,(1,.80,.30)),(.55,(.93,.62,.14)),(1,(1,.86,.45)))];c.new_path();c.append_path(p);c.set_source(g);c.fill()
# rows: ('t',text,size,font,colour,from) | ('g',text or fn(t),size,from) gold number
t_=lambda s,z,f,col,t0:('t',s,z,f,col,t0)
REC=[(*b['S2a'],[t_("Let’s follow just one",66,'xb',WH,B[1]+.1),('g',lambda t:f"{27.4*smooth((t-w_('l3a','weighs'))/.9):.1f} lb",150,w_('l3a','weighs')-.05),t_("about 12 kg, like a two-year-old",48,'sb',WH,w_('l3a','like')-.1)]),
 (*b['S2b'],[t_("One bar, this week",50,'sb',GRY,s_('l3b')),('g',"≈ $1.4 million",122,w_('l3b','$1.4')-.12),t_("gold near $3,600 an ounce",48,'sb',WH,w_('l3b','million')-.05)]),
 (B[3],w_('l4','50')-.12,[t_("Going down",60,'sb',GRY,s_('l4')+.05),('g',"80 feet",150,w_('l4','80')-.12),t_("below the street",54,'xb',WH,w_('l4','below')-.05)]),
 (w_('l4','50')-.12,w_('l4','all')-.12,[('g',"50 feet",150,w_('l4','50')-.10),t_("below sea level",54,'xb',WH,w_('l4','below',1)-.05)]),
 (w_('l4','all')-.12,B[4],[t_("Sitting on",50,'sb',GRY,w_('l4','all')-.05),t_("solid rock",112,'xb',WH,w_('l4','solid')-.12)]),
 (*b['S4a'],[t_("Only one way in",88,'xb',WH,s_('l5')-.02)]),
 (*b['S4b'],[('g',"90 tons",150,w_('l5','90-ton')-.10),t_("of steel, with a passage cut in it",50,'sb',WH,w_('l5','cylinder')-.1)]),
 (*b['S4c'],[t_("To close it:",50,'sb',GRY,s_('l6')),t_("one quarter turn",94,'xb',WH,Z.QT[0]-.02),('g',lambda t:f"{90*Z.sm5(t,*Z.QT):.0f}°",112,Z.QT[0])]),
 (*b['S4d'],[t_("Then it drops",50,'sb',GRY,s_('l7')),('g',"3/8 inch",140,w_('l7','less')-.10),t_("airtight and watertight",50,'sb',WH,w_('l7','like')-.05)]),
 (*b['S4e'],[t_("Locked until the",46,'xb',WH,w_('l8','keep')-.05),t_("next business day",76,'xb',GD,w_('l8','next')-.15)]),
 (*b['S5a'],[('g',"122",190,w_('l9a','122')-.15),t_("locked compartments",58,'xb',WH,w_('l9a','locked')-.1)]),
 (B[10],w_('l9b','light')-.12,[('p',"",150,w_('l9b','three')-.10),t_("3 people to open one",70,'xb',WH,w_('l9b','three')+.05)]),
 (B[11],w_('l10','most')-.12,[t_("Owned by the Fed",60,'sb',WH,w_('l10','none')-.10),('g',"0 bars",160,w_('l10','none')+.15)]),
 (w_('l10','most')-.12,B[12],[t_("Most of it belongs to",54,'sb',WH,w_('l10','most')-.05),t_("other countries",112,'xb',GD,w_('l10','other')-.15)]),
 (*b['S6b'],[t_("Country A pays Country B",66,'xb',WH,w_('l11','country')-.1),t_("The bar just moves next door",56,'xb',GD,w_('l11','just')-.15)]),
 (B[13],s_('l12b')-.12,[t_("Does this gold back your dollar?",54,'sb',WH,w_('l12a','dollar')-.15),t_("No",150,'xb',RED,w_('l12a',"doesn't")-.08)]),
 (s_('l12b')-.12,Z.SH-.05,[t_("Dollar bills for gold",60,'sb',WH,w_('l12b','swapping')-.2),t_("ended in the 1930s",92,'xb',GD,w_('l12b','back')-.1),t_("Canada 1933, United States 1934",44,'sb',GRY,w_('l12b','1930s')-.2)]),
 (Z.SH-.05,B[14],[t_("Your dollar is worth",60,'sb',WH,s_('l13')-.05),t_("what it can buy",108,'xb',GD,w_('l13','what')-.10)]),
 (B[14],END+1,[t_("Next time",56,'sb',GRY,s_('l14')-.05),t_("Inside a cash machine",80,'xb',WH,w_('l14','open')-.05),('g',lambda t:f"{7*max(0,int((t-w_('l14','watch'))*2.0+1))}",0,99)])]
SRC=[(0,"New York Fed: about 507,000 bars, 2024 figure"),(B[1],"400 troy ounces x 31.1 g. A two-year-old: CDC growth charts"),(B[2],"400 oz x about $3,600 (USAGold, Dec 23, 2026). US dollars, approximate"),(B[3],"New York Fed. Street and sea level to scale, building simplified"),(B[4],"New York Fed"),(B[5],"New York Fed. Cylinder 9 feet tall, frame 140 tons"),(B[6],"Seen from above, top sliced off so you can look in"),(B[7],"Close-up of the seam. 3/8 inch is about 1 cm"),(B[8],"Clocks and bolts simplified, not the real lock layout"),(B[9],"New York Fed. Room numbers here are examples"),(B[10],"New York Fed: three staff, even to change a light bulb"),(B[11],"Owners: foreign governments, central banks,\ninternational organizations, US government"),(B[12],"Minneapolis Fed, New York Fed. Country names are examples"),(B[13],"Federal Reserve, Bank of Canada. The note is invented"),(B[14],"Simplified 3D model, invented notes")]
bd=w_('l9b','light')-.10
TAGS=[('S2a','bar',w_('l3a','weighs')+.6,B[2]-.25,"Our bar",-250,210,GD),
 ('S3','street',B[3]+.3,w_('l4','below',1)-.4,"Street",-60,-150,WH),('S3','sea',w_('l4','50')-.3,w_('l4','all')-.25,"Sea level",150,-120,CY),('S3','rock',w_('l4','all')+.1,B[4]-.2,"Bedrock",-200,150,WH),('S3','car',B[3]+.8,B[4]-.2,lambda t:f"{80*sm(t,s_('l4')+.5,e_('l4')-.1):.0f} ft down",-330,-60,GD),
 ('S4b','steel',w_('l5','steel')-.1,B[6]-.25,"Steel cylinder",70,-250,WH),('S4b','pass',w_('l5','narrow')-.1,B[6]-.25,"Passage",-120,-330,GD),
 ('S4c','gap',B[6]+.15,Z.QT[0]+.35,"Way in: open",-40,-250,GRN),('S4c','mid',w_('l6','now')-.1,B[7]-.25,"Way in: blocked",0,300,RED),
 ('S4d','up',B[7]+.4,B[8]-.25,"Cylinder",150,-190,WH),('S4d','dn',B[7]+.7,B[8]-.25,"Frame",160,170,WH),('S4d','gap',w_('l7','less')-.1,B[8]-.25,lambda t:"Gap closing" if t<Z.DT[1]-.1 else "Sealed",-270,190,GD),
 ('S4e','clock',B[8]+.3,B[9]-.25,"Time locks",-150,300,GD),('S4e','bolt',w_('l8','keep')-.1,B[9]-.25,"Steel bolts",-60,-215,WH),
 ('S5a','bar',B[9]+.35,B[10]-.25,"Our bar",-230,-170,GD),
 ('S5b','pad',B[10]+.35,bd-.1,"Padlock",-170,190,GD),('S5b','dial1',B[10]+.75,bd-.1,"2 combination locks",-60,-230,WH),('S5b','seal',B[10]+1.15,bd-.1,"Auditor’s seal",30,-190,RED),('S5b','bulb',bd,B[11]-.25,"Even for this light bulb",-150,190,GD),
 ('S6b','bar',w_('l11','gold')-.1,B[13]-.25,lambda t:"Payment" if t<Z.MT[1]+.25 else "Paid",-20,-210,GD),
 ('S7','bar',B[13]+.35,Z.OUT[0]+.15,"Gold",150,-190,GD),('S8','sensor',w_('l14','watch')-.1,END+9,lambda t:f"Counted: {min(9,1+int(max(0,t-w_('l14','watch'))/.5))}",-110,-190,CY)]
LH=lambda r:r[2]*(1.17 if r[0]=='t' else 1.10 if r[0]=='g' else 1.12);r_t=lambda r:r[5] if r[0]=='t' else r[3]
def rowtext(l,t):return l[1](t) if callable(l[1]) else l[1]
PAD=26;TOP=226
def person(c,x,y,h,col,a):c.new_path();c.arc(x,y+h*.20,h*.17,0,7);c.set_source_rgba(*col,a);c.fill();c.new_path();c.arc(x,y+h*.74,h*.30,math.pi,0);c.line_to(x+h*.30,y+h);c.line_to(x-h*.30,y+h);c.close_path();c.fill()
def panel(c,t,r):
    t0,t1,L=r;out=smooth((t-(t1-.16))/.16) if t1<END else 0;al=1-out;hh=0;W=0;Y=[]
    for l in L:
        if l[2]==0:Y.append((hh,0));continue
        u=smooth((t-r_t(l))/.22);Y.append((hh,u));hh+=LH(l)*u;w=min(930,tw(c,rowtext(l,END) if not callable(l[1]) else rowtext(l,t1),'xb' if l[0]=='g' else l[3],l[2])) if l[0]!='p' else 420
        if u>0:W=max(W,w*(.6+.4*u))
    if hh<2:return
    h=hh+PAD*2*min(1,hh/60);w=W+84;x=540-w/2;y=TOP-20*out
    for d in range(6):pill(c,x-d*3,y+8-d,w+d*6,h+d*4,20+d*2,(0,0,0,.05*al))
    rr(c,x,y,w,h,18);g=C.LinearGradient(0,y,0,y+h);g.add_color_stop_rgba(0,.085,.105,.130,.86*al);g.add_color_stop_rgba(1,.020,.028,.040,.88*al);c.set_source(g);c.fill_preserve();c.set_line_width(3);g=C.LinearGradient(x,y,x+w,y+h);[g.add_color_stop_rgba(q,*k,.9*al) for q,k in((0,(1,.86,.48)),(.35,(.62,.42,.14)),(.6,(1,.82,.40)),(1,(.50,.34,.12)))];c.set_source(g);c.stroke()
    if h>70:
        for px,py in((x+17,y+17),(x+w-17,y+17),(x+17,y+h-17),(x+w-17,y+h-17)):c.new_path();c.arc(px,py,5.5,0,7);c.set_source_rgba(.80,.62,.28,.9*al);c.fill();c.arc(px-1.4,py-1.4,2,0,7);c.set_source_rgba(1,.95,.75,.8*al);c.fill()
    c.save();rr(c,x+2,y+2,w-4,h-4,16);c.clip()
    for l,(yy,u) in zip(L,Y):
        if u<=0:continue
        yb=y+PAD+yy
        if l[0]=='p':
            for k in range(3):
                q=ease((t-l[3]-k*.16)/.25)
                if q>0:person(c,540+(k-1)*128,yb+4+(1-q)*20,l[2]*.92,(GD,WH,GD)[k],al*q)
            continue
        s=rowtext(l,t);z=l[2];f='xb' if l[0]=='g' else l[3];q=tw(c,s,f,z)
        if q>930:z*=930/q;q=930
        yt=yb+LH(l)*.80+(1-u)*16
        if l[0]=='g':goldtext(c,s,540-q/2,yt,z,al*u*u)
        else:put(c,s,540-q/2,yt,f,z,l[4],al*u*u)
    c.restore()
def hook(c,t):
    """first seconds: the number fills the screen"""
    if t>=B[1]:return
    a=1-smooth((t-B[1]+.18)/.18);n=507000;s=f"{n:,}";pop=1+.05*math.exp(-t*5)*math.cos(t*16);z=232*pop;q=tw(c,s,'xb',z);z*=min(1,985/q);q=min(q,985);y=640
    g=C.RadialGradient(540,590,40,540,590,620);g.add_color_stop_rgba(0,0,0,0,.62*a);g.add_color_stop_rgba(1,0,0,0,0);c.set_source(g);c.rectangle(0,60,1080,1100);c.fill();goldtext(c,s,540-q/2,y,z,a)
    s2="GOLD BARS";z2=112;q2=tw(c,s2,'xb',z2);put(c,s2,540-q2/2+4,y+142+4,'xb',z2,(0,0,0),.6*a);put(c,s2,540-q2/2,y+142,'xb',z2,WH,a)
    u=smooth((t-w_('l1','under')+.1)/.25)*a
    if u>0:s3="under one building in New York";z3=54;q3=tw(c,s3,'xb',z3);pill(c,540-q3/2-28,y+182,q3+56,82,16,(.02,.03,.045,.80*u));put(c,s3,540-q3/2,y+240,'xb',z3,GD,u)
def top(c,t):
    a=smooth((t-2.7)/.4)
    if a<=0:return
    y=160;hh=44;w=tw(c,'Follow the Money','xb',25)+64;pill(c,44,y,w,hh,12,(.02,.03,.045,.74*a));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(60,y+30);c.line_to(68,y+22);c.line_to(74,y+27);c.line_to(86,y+13);c.set_source_rgba(*GD,a);c.stroke();put(c,'Follow the Money',96,y+31,'xb',25,WH,a)
    s='Simplified 3D model';q=tw(c,s,'sb',25);pill(c,1036-q-36,y,q+36,hh,12,(.02,.03,.045,.74*a));put(c,s,1036-q-18,y+31,'sb',25,WH,a)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k else 1;L=SRC[k][1].split('\n');z=26;Q=[tw(c,s,'sb',z) for s in L];m=min(1,950/max(Q));w=max(Q)*m+40;h=32*len(L)+14;pill(c,540-w/2,1570-h,w,h,12,(.02,.03,.045,.80*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1570-h+31+32*i,'sb',z*m,(.93,.95,.97),a)
def chunks():
    ch=[];cur=[]
    for w in TL['words']:
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!:' or n>30 or (cur[-1]['w'][-1]==',' and n>18)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur)
    for a,b_ in zip(ch,ch[1:]):
        if len(b_)==1 and a[-1]['line']==b_[0]['line'] and a[-1]['w'][-1] not in'.?!,:' and len(a)>2:b_.insert(0,a.pop())
    return ch
CH=chunks()
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;q_=CH[i+1][0]['s']-.06 if i+1<len(CH) else END;q_=min(q_,ch[-1]['e']+.6)
        if not a<=t<q_:continue
        z=62;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.29;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=76;y0=1440-lh*(len(L)-1);kk=1. if i and CH[i-1][-1]['e']+.6>=a-.001 else ease((t-a)/.12);WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+60;pill(c,540-w/2,y0-66,w,lh*len(L)+20,16,(.02,.03,.045,.78*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):on=v['s']-.03<=t<max(v['e'],v['s']+.12)-.03;put(c,v['w'],x,y,'xb',z,GD if on else WH,kk*(1 if t>=v['s']-.03 else .68));x+=qq+sp
        return
def tags(c,t,sc,pt):
    for (s,p,a,b_,txt,dx,dy,col) in TAGS:
        if s!=sc or not a<=t<b_:continue
        k=min(ease((t-a)/.28),ease((b_-t)/.16));ax,ay=pt(s,p,t)[:2];s_x=txt(t) if callable(txt) else txt;z=36;q=tw(c,s_x if not callable(txt) else max((txt(a),txt(b_-.01)),key=len),'xb',z);w,h=q+48,64;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1262,max(640,ay+dy));up=cy>ay;ex=min(cx+w/2-26,max(cx-w/2+26,ax));ey=cy-h/2 if up else cy+h/2
        c.new_path();c.set_line_cap(1)
        for lw,cl in((7,(0,0,0,.45*k)),(3.4,(1,1,1,.95*k))):c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_line_width(lw);c.set_source_rgba(*cl);c.stroke()
        c.arc(ax,ay,9*k,0,7);c.set_source_rgba(*col,k);c.fill();c.arc(ax,ay,17*k,0,7);c.set_line_width(3);c.set_source_rgba(1,1,1,.85*k);c.stroke()
        pill(c,cx-w/2,cy-h/2,w,h,12,(.02,.03,.045,.90*k));rr(c,cx-w/2,cy-h/2,w,h,12);c.set_line_width(2.5);c.set_source_rgba(*col,.9*k);c.stroke();put(c,s_x,cx-tw(c,s_x,'xb',z)/2,cy+13,'xb',z,WH,k)
def draw(t,sc,pt):
    s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);hook(c,t);tags(c,t,sc,pt);top(c,t)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
def lcd(txt):
    s=C.ImageSurface(C.FORMAT_ARGB32,712,136);c=C.Context(s);c.set_source_rgb(.006,.045,.036);c.paint();c.set_font_face(font('mono'));c.set_font_size(112);w=c.text_extents(txt)[4];c.move_to(690-w,108);c.set_source_rgb(.45,1,.80);c.show_text(txt);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(136,712,4)[...,:3].astype(np.float32)/255
