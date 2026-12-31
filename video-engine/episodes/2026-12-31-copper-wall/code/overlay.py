"""All words, drawn flat over the photographs. This film's own look: a dark patina plate with copper clips; numbers are bent out of one copper wire and then filled; copper = costs you, patina green = context."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,COR,MNT,GRY=(.985,.975,.955),(1.,.66,.42),(.56,.93,.82),(.78,.85,.84);AMB=COR
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
w_=word;mid=lambda a,b:(e_(a)+s_(b))/2
ORDER=['l1','l2a','l3a','l3b','l4','l5a','l5b','l6','l7','l8','l9'];PRE=dict(l2a='l1',l3a='l2b',l3b='l3a',l4='l3b',l5a='l4',l5b='l5a',l6='l5b',l7='l6',l8='l7',l9='l8')
CT=[mid(PRE[b],b) for b in ORDER[1:]];c1,c2,c3,c4,c5,c6,c7,c8,c9,c10=CT;cz=END-.42
# A inside the wall, D tube ends, C copper plates, M the same plates closer, B stripped strands, E fittings on a bench, N the same bench closer, F spools of wire, G warehouse, H plates in the snow, I the box in the wall, Z = the closed wall (first frame)
NM='ADCMBENFGHI';CUT=[(NM[i],([0]+CT)[i],(CT+[cz])[i]) for i in range(11)]+[('Z',cz,END)]
S0="Source: Copper Development Association. Average US\nsingle-family house, an older estimate (439 lb)"
SRC=[(0,S0),(c1,"Source: Mining.com, Dec 31, 2026. New York (COMEX)\nMarch contract: $5.48 to $6.04 a pound at midday"),(c2,"Sources: White House, Dec 30, 2026, and AP.\nImport tax (tariff) on refined copper and its alloys"),(c3,"Source: White House, Dec 30, 2026.\nThe 30% rate starts January 1, 2028"),(c4,"Refined copper plates are melted down\nand drawn into wire and pipe"),(c5,"Our math: 439 lb x 56¢ a pound = $246.\nRaw metal only, price at midday on Dec 31"),(c6,"Raw metal only. Finished wire and pipe cost more"),(c7,"Source: National Association of Home Builders, via AP.\nWire prices, November 2026 against November 2025"),(c8,"Source: AP, Dec 31, 2026. Copper imports\nhave been stepped up since early 2025"),(c9,"Source: Natural Resources Canada, via Canadian\nPress. Refined copper exports in 2024: over 99%"),(c10,"General information. Prices can rise or fall"),(cz,S0)]
PT={}
for k in NM:
    for d in('s','t'):
        p=f'{H}/../frames/{d}/points_{k}.json'
        if os.path.exists(p):PT[k]=json.load(open(p));break
BASE=dict(Z='W');BASE.update({k:v for k,v in(('M','C'),('N','E')) if not os.path.exists(f'{H}/../frames/s/{k}.png')});b_=lambda s:BASE.get(s,s);PT['Z']={};PT.setdefault('M',{});PT.setdefault('N',{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, offset, lamp colour
TAGS=[('A',*P_('A','pipe'),1.55,c1-.30,"Water pipe",150,235,COR),('A',*P_('A','cable'),2.35,c1-.30,"Power cable",-150,150,MNT),('C',*P_('C','plate'),w_('l3a','refined')-.1,c3-.28,"Refined copper",-120,215,COR),('B',*P_('B','cut'),s_('l4')+.3,c5-.28,"Copper strands",120,220,COR),('E',*P_('E','elbow'),s_('l5a')+.7,c6-.28,"Pipe fitting",150,210,COR),('H',*P_('H','plate'),s_('l8')+.6,c10-.28,"Copper plates",130,-210,COR)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):h=max(h,1);r=max(.1,min(r,w/2,h/2));c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
# ---------------- the plate: rows are ('t', text, size, font, colour, from) or ('e', wire number, size, colour, from)
CU=(1.,.70,.46);PA=(.62,.93,.83)
A0=[('e',"440 lb",214,CU,.30),('t',"of copper, inside",66,'xb',WH,-9),('t',"an average US house",66,'xb',WH,-9)]
REC=[(0,c1,A0),
 (c1,c2,[('t',"Price of copper, December 31",56,'sb',WH,s_('l2a')-.05),('e',"+10%",226,CU,s_('l2a')+.75),('t',"at midday in New York",56,'xb',COR,w_('l2b','midday')-.12)]),
 (c2,c3,[('t',"New US import tax on copper",58,'sb',WH,s_('l3a')+.05),('e',"15%",232,CU,w_('l3a','15%')-.35),('t',"from January 1, 2027",62,'xb',COR,w_('l3a','january')-.12)]),
 (c3,c4,[('t',"New US import tax on copper",58,'sb',WH,-9),('e',"30%",232,CU,w_('l3b','doubles')-.20),('t',"from January 1, 2028",62,'xb',COR,w_('l3b','later')-.12)]),
 (c4,c5,[('t',"Wire and pipes",96,'xb',WH,w_('l4','wire')-.50),('t',"are made from it",80,'xb',COR,w_('l4','made')-.12)]),
 (c5,c6,[('t',"That much raw copper costs",58,'sb',WH,w_('l5a','that',1)-.15),('e',"+$250",226,CU,w_('l5a','$250')-.40),('t',"about, after today’s jump (Dec 31)",52,'xb',COR,w_('l5a','costs')-.10)]),
 (c6,c7,[('t',"Small, next to the",84,'xb',WH,s_('l5b')-.05),('t',"price of a house",84,'xb',MNT,s_('l5b')+.45)]),
 (c7,c8,[('t',"Wire that builders buy",64,'sb',WH,w_('l6','wire')-.15),('e',"+19%",226,CU,w_('l6','almost')-.10),('t',"in a year, by November",60,'xb',COR,w_('l6','19%')+.45)]),
 (c8,c9,[('t',"You may not feel it right away",64,'xb',MNT,s_('l7')-.05),('t',"US companies stocked up",74,'xb',WH,w_('l7','companies')-.12),('t',"before the tax",74,'xb',WH,w_('l7','ahead')-.12)]),
 (c9,c10,[('t',"Canada is not exempt",66,'xb',WH,s_('l8')+.10),('e',"99%+",226,CU,w_('l8','99%')-.25),('t',"of its refined copper exports went to the US",50,'xb',COR,w_('l8','went')-.60)]),
 (c10,cz,[('t',"Is there a home project",78,'xb',WH,s_('l9')-.08),('t',"on your list?",108,'xb',COR,w_('l9','on')-.15)]),(cz,END+1,A0)]
LH=lambda r:r[2]*1.17 if r[0]=='t' else r[2]*1.06
PAD=30;TOP=226;KERN=.045
def ewidth(c,s,z):return sum(tw(c,ch,'xb',z)*(1. if ch!=' ' else .8)+z*KERN for ch in s)-z*KERN
def outline(c,ch,x,y,z):c.set_font_face(font('xb'));c.set_font_size(z);c.new_path();c.move_to(x,y);c.text_path(ch)
import functools
@functools.lru_cache(None)
def glen(ch,z):
    c=C.Context(C.ImageSurface(C.FORMAT_A8,8,8));outline(c,ch,0,0,z);L=[];p=None;n=0.
    for k,q in c.copy_path_flat():
        if k==C.PATH_MOVE_TO:
            if n:L.append(n)
            n=0.;p=s0=q
        elif k==C.PATH_LINE_TO:n+=math.hypot(q[0]-p[0],q[1]-p[1]);p=q
        elif k==C.PATH_CLOSE_PATH:n+=math.hypot(s0[0]-p[0],s0[1]-p[1]);p=s0
    return max(L+[n,1.])
def wired(c,s,cx,y,z,t,t0,col,a):
    """a copper wire bends itself around every digit, then the digit fills with metal"""
    x=cx-ewidth(c,s,z)/2;w=z*.040
    for i,ch in enumerate(s):
        q=tw(c,ch,'xb',z)*(1. if ch!=' ' else .8);u=(t-t0-i*.075)/.42;U=smooth(u);f=smooth((u-.72)/.5);L=glen(ch,z) if ch!=' ' else 1
        if ch!=' ':
            c.set_line_join(1);c.set_line_cap(1)
            if u<=0 or t0==.30 and f<1:outline(c,ch,x,y,z);c.set_source_rgba(*[(.80 if t0==.30 else .55)*v for v in col],(.92 if t0==.30 else .34)*a);c.fill()
            if u>0:
                outline(c,ch,x+5,y+8,z);c.set_source_rgba(0,0,0,.40*a*f);c.fill();outline(c,ch,x,y,z);g=C.LinearGradient(x,y-z*.76,x+z*.30,y+z*.04);R_,G_,B_=col
                for p,v in((0,1.12),(.30,.97),(.44,1.16),(.52,.90),(.74,.98),(1,.74)):g.add_color_stop_rgba(p,min(1,R_*v),min(1,G_*v),min(1,B_*v),a*max(f,0. if t0==.30 else .10))
                c.set_source(g);c.fill()
                for dx,dy,k,cc in((2.5,4.,1.35,(0,0,0,.42*a)),(0,0,1.,(.50,.215,.105,a)),(-.6,-.9,.62,(.93,.52,.32,a)),(-1.3,-2.0,.20,(1.,.90,.78,.95*a))):
                    outline(c,ch,x+dx,y+dy,z);c.set_line_width(w*k)
                    if U<1:c.set_dash([L*U+.01,L*3])
                    c.set_source_rgba(*cc);c.stroke();c.set_dash([])
        x+=q+z*KERN
def panel(c,t,r):
    t0,t1,L=r;out=smooth((t-(t1-.36))/.20) if t1<END else 0;al=1-out;hh=0;Y=[]
    for l in L:tr=l[5] if l[0]=='t' else (l[4]-.22 if t0 else -9);u=1 if tr<0 else smooth((t-tr)/.18);Y.append((hh,u));hh+=LH(l)*u
    if hh<2:return
    h=hh+PAD*2*min(1,hh/60);x,w=54,972;y=TOP-20*out;R=10
    for d in range(7):pill(c,x-d*3+3,y+10-d,w+d*6-4,h+d*4,R+d*2,(0,0,0,.045*al))
    rr(c,x,y,w,h,R);g=C.LinearGradient(x,y,x+w*.6,y+h);g.add_color_stop_rgba(0,.050,.150,.150,.94*al);g.add_color_stop_rgba(.6,.030,.095,.100,.94*al);g.add_color_stop_rgba(1,.018,.058,.064,.94*al);c.set_source(g);c.fill()
    rr(c,x+1.2,y+1.2,w-2.4,h-2.4,R-1);c.set_line_width(2.2);c.set_source_rgba(.45,.78,.70,.30*al);c.stroke()
    if h>70:
        for k in(-1,1):                                         # two copper clips hold the plate
            bx=x-9 if k<0 else x+w-15;pill(c,bx+3,y+h/2-30,24,70,6,(0,0,0,.30*al));rr(c,bx,y+h/2-34,24,68,6);g=C.LinearGradient(bx,0,bx+24,0)
            for p,q in((0,(.40,.17,.09)),(.25,(.95,.60,.40)),(.45,(1,.86,.72)),(.6,(.86,.46,.27)),(1,(.36,.15,.08))):g.add_color_stop_rgba(p,*q,al)
            c.set_source(g);c.fill()
    c.save();rr(c,x+2,y+2,w-4,h-4,R-2);c.clip()
    for l,(yy,u) in zip(L,Y):
        if u<=0:continue
        yb=y+PAD+yy
        if l[0]=='t':
            z=l[2];q=tw(c,l[1],l[3],z)
            if q>880:z*=880/q;q=880
            put(c,l[1],540-q/2,yb+LH(l)*.80+(1-u)*16,l[3],z,l[4],al*u**2)
        else:z=l[2];q=ewidth(c,l[1],z);z=round(z*min(1,860/q),1);wired(c,l[1],540,yb+l[2]*.87,z,t if t0!=cz else 9e9,l[4],l[3],al*u)
    c.restore()
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.020,.060,.066,.74));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(.56,.95,.76);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.020,.060,.066,.74));put(c,'AI illustration',1032-q-20,y+32,'sb',26,WH)
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=26;Q=[tw(c,s,'sb',z) for s in L];m=min(1,940/max(Q));w=max(Q)*m+40;h=32*len(L)+14;pill(c,540-w/2,1572-h,w,h,16,(.020,.060,.066,.86*a))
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
        lh=76;y0=1444-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-66,w,lh*len(L)+20,26,(.020,.060,.066,.82*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<max(v['e'],v['s']+.12)-.03;put(c,v['w'],x,y,'xb',z,AMB if on else WH,kk*(1 if t>=v['s']-.03 else .72));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy,col) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.28),ease((b-t)/.16));ax,ay=P[i];z=35;q=tw(c,txt,'xb',z);w,h=q+86,64;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1222,max(745,ay+dy));up=cy>ay;ex=min(cx+w/2-34,max(cx-w/2+34,ax));ey=cy-h/2 if up else cy+h/2
        c.new_path();c.set_line_cap(1);c.set_line_width(3.4);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(1,1,1,.92*k);c.stroke();c.arc(ax,ay,8*k,0,7);c.set_source_rgba(1,1,1,k);c.fill();c.arc(ax,ay,18*k,0,7);c.set_line_width(3);c.set_source_rgba(1,1,1,.8*k);c.stroke()
        pill(c,cx-w/2,cy-h/2,w,h,14,(.020,.060,.066,.90*k));lc=tuple(min(1,v*1.2+.04) for v in col);pill(c,cx-w/2+20,cy-15,22,30,5,(*lc,k));c.set_line_width(2);c.move_to(cx-w/2+20,cy);c.line_to(cx-w/2+42,cy);c.set_source_rgba(0,0,0,.45*k);c.stroke();put(c,txt,cx-w/2+58,cy+12.5,'xb',z,WH,k)
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
