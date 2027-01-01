"""All words, drawn flat over the photographs. This film's own look: a white pharmacy label with a coloured stripe and punched holes; lines are printed by a small head, prices that change are counter wheels. Orange red = costs you more, green = costs you less, black = plain fact."""
import json,math,os,numpy as np,cairocffi as C
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,INK,RED,GRN,AMB,GRY=(.99,.985,.97),(.085,.10,.115),(.80,.20,.04),(.02,.42,.29),(1.,.70,.22),(.33,.36,.38)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
w_=word;mid=lambda a,b:(e_(a)+s_(b))/2
cA,cB,cC,cD,cE,cK,cF,cL,cG,cH,cI,cY=CT=[mid('l1a','l1b'),mid('l1b','l2a'),mid('l2a','l2b'),mid('l2b','l3'),mid('l3','l4a'),mid('l4a','l4b'),mid('l4b','l5a'),mid('l5a','l5b'),mid('l5b','l6'),mid('l6','l7'),mid('l7','l8'),mid('l8','l9')];cz=END-.42
# A inhaler, Z the same from the left, B fifteen bottles, C injection pen, D coins, E pill box, K pill box closer, F spilled bottle, L the heap closer, G tablet in four, H notepad, I window in the snow, Y = A again, moving back to the first frame
NM='AZBCDEKFLGHIY';CUT=[(NM[i],([0]+CT)[i],(CT+[END])[i]) for i in range(13)]
S0="Source: CMS (Medicare). Trelegy Ellipta, 30-day supply.\nMedicare drug plans (Part D), from Jan 1, 2027"
SRC=[(0,S0),(cA,"Source: CMS. List price of 2024. Plans already got\ndiscounts, so the real drop is smaller"),(cB,"Source: CMS. Negotiated prices for 15 drugs in\nMedicare drug plans (Part D), from Jan 1, 2027"),(cC,"Source: CMS. Ozempic, Rybelsus and Wegovy\ncount as one of the 15"),(cD,"Sources: ConsumerAffairs, Newsweek, December 2026.\nA fixed amount per refill is called a copay"),(cE,"Source: Medicare.gov. Medicare drug plans.\nSome plans have a lower deductible, or none"),(cK,"Source: Medicare.gov. Highest deductible a Medicare\ndrug plan may have: $615 in 2026, $700 in 2027"),(cF,"Sources: Medicare & You 2027, NCOA. Monthly\npremiums do not count toward this limit"),(cL,"Source: Medicare & You 2027. Covered Part D\ndrugs, for the rest of the calendar year"),(cG,"Our math: 25% of $175 = $43.75. 25% is the usual\nshare in a standard plan, after the deductible"),(cH,"General information. Your plan can tell you\nwhat you will really pay"),(cI,"Sources: Health Canada, CTV News, Global News,\nMay 2026. With a prescription only"),(cY,"General information. Prices depend\non your plan and your medicine"),(cz,S0)]
PT={}
for k in NM:
    for d in('s','t'):
        p=f'{H}/../frames/{d}/points_{k}.json'
        if os.path.exists(p):PT[k]=json.load(open(p));break
BASE=dict(Y='A');BASE.update({k:v for k,v in(('Z','A'),('K','E'),('L','F')) if not os.path.exists(f'{H}/../frames/s/{k}.png')});b_=lambda s:BASE.get(s,s)
for k,v in BASE.items():PT[k]=PT.get(v,{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, offset, lamp colour
TAGS=[('A',*P_('A','can'),1.3,cA-.30,"Example inhaler,\nnot the real one",330,190,GRN),('C',*P_('C','pen'),s_('l2b')+.30,cD-.28,"Example pen",70,-235,GRN),('D',*P_('D','coin'),w_('l3','fixed')-.1,cE-.28,"The same every time",150,210,RED),('E',*P_('E','box'),s_('l4a')+.9,cK-.28,"Pill box, 7 days",70,-235,GRN),('G',*P_('G','q'),w_('l6','share')-.25,cH-.28,"Your share",-60,215,GRN),('I',*P_('I','pen'),s_('l8')+.8,cY-.28,"Example pens",250,-10,GRN)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):h=max(h,1);r=max(.1,min(r,w/2,h/2));c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
# ---------------- the label. rows: ('t',text,size,font,colour,from) printed line | ('s',old,new,size,font,colour old,colour new,from) line that is printed over | ('n',text,size,colour,from[,strike from]) big number | ('r',old,new,size,colour old,colour new,from,direction) counter wheels
ROLL=.40
A0=[('t',"Trelegy inhaler, one month",60,'sb',INK,-9),('r',"$654","$175",214,RED,GRN,ROLL,-1),('s',"2024 list price","Medicare’s price, from today",60,'xb',RED,GRN,ROLL+.42)]
REC=[(0,cA,GRN,A0),
 (cA,cB,GRN,[('t',"2024 list price",60,'sb',INK,s_('l1b')-.10),('n',"$654",196,RED,w_('l1b','$654')-.20,w_('l1b','$654')+.25),('t',"Medicare’s price now: $175",60,'xb',GRN,w_('l1b','$654')+.18)]),
 (cB,cC,GRN,[('n',"15 drugs",152,GRN,w_('l2a','15')-.35),('t',"lower Medicare prices, today",60,'xb',INK,w_('l2a','lower')-.15)]),
 (cC,cD,GRN,[('t',"Ozempic",138,'xb',GRN,s_('l2b')-.05),('t',"is on the list",84,'xb',INK,s_('l2b')+.20)]),
 (cD,cE,RED,[('t',"Fixed amount for every refill?",60,'sb',INK,w_('l3','if')-.10),('t',"Maybe no change",104,'xb',RED,w_('l3','you',1)-.10)]),
 (cE,cK,RED,[('t',"Goes up today, no. 1",56,'sb',RED,w_('l4a','two')-.10),('t',"Deductible",134,'xb',INK,w_('l4a','deductible')-.20),('t',"you pay this before your plan helps",52,'xb',INK,w_('l4a','pay')-.30)]),
 (cK,cF,RED,[('t',"Deductible can be up to",62,'sb',INK,-9),('r',"$615","$700",214,GRY,RED,w_('l4b','$700')-.30,1),('s',"limit in 2026","limit in 2027. It was $615",58,'xb',GRY,RED,w_('l4b','$700')+.35)]),
 (cF,cL,RED,[('t',"Goes up today, no. 2",56,'sb',RED,s_('l5a')-.05),('t',"Most you can pay in a year",64,'xb',INK,w_('l5a','most')-.15),('r',"$2,100","$2,400",196,GRY,RED,w_('l5a','to')-.44,1),('s',"covered drugs, 2026","covered drugs, 2027",58,'xb',GRY,RED,w_('l5a','to')-.02)]),
 (cL,cG,GRN,[('t',"After that, covered drugs cost",58,'sb',INK,s_('l5b')-.05),('n',"$0",220,GRN,w_('l5b','nothing')-.30),('t',"for the rest of the year",62,'xb',INK,w_('l5b','rest')-.55)]),
 (cG,cH,GRN,[('t',"Who can save?",70,'sb',INK,w_('l6','who')-.10),('t',"If you pay a share",100,'xb',GRN,w_('l6','take')-.15),('t',"25% of $175 = about $44",62,'xb',INK,w_('l6','15')-.05)]),
 (cH,cI,GRN,[('t',"Ask your plan",62,'sb',INK,w_('l7','ask')-.10),('t',"1. Is my drug on the list?",74,'xb',GRN,w_('l7','is')-.10),('t',"2. What’s my deductible?",74,'xb',RED,w_('l7',"what's")-.33)]),
 (cI,cY,GRN,[('t',"In Canada",62,'sb',INK,s_('l8')-.05),('t',"Cheaper generic Ozempic",76,'xb',GRN,w_('l8','cheaper')-.12),('t',"on sale since May 2026",64,'xb',INK,w_('l8','on')-.25)]),
 (cY,cz,RED,[('t',"Paying more for medicine,",70,'xb',INK,s_('l9')-.08),('t',"or less?",138,'xb',RED,w_('l9','or')-.26)]),(cz,END+1,GRN,[A0[0],('r',"$654","$175",214,RED,GRN,9e9,-1),('s',*A0[2][1:7],9e9)])]
T0=lambda r:{'t':5,'s':99,'n':4,'r':99}[r[0]]
def start(r):k=T0(r);return r[k] if k<9 else -9
SZ=lambda r:r[3] if r[0] in'sr' else r[2]
LH=lambda r:SZ(r)*(1.18 if r[0] in'ts' else 1.25 if ',' in r[2:3][0:1].__str__() and r[0]=='r' else 1.04)
PAD=24;TOP=226;BAND=26
def cell(ch,z,c):return z*.665 if ch.isdigit() else tw(c,ch,'xb',z)*1.02
def wheels(c,a,b,cx,yb,z,u,ca,cb,d,al):
    """counter wheels: every digit rolls to its new place, one after another"""
    w=[cell(q,z,c) for q in b];x=cx-sum(w)/2;n=sum(q.isdigit() for q in b);k=0;hh=z*.94
    for p,q,ww in zip(a,b,w):
        if q.isdigit():
            Q=lambda a_:(lambda v:v*v*(3-2*v))(min(1,max(0,(a_-k*.10)/(1-(n-1)*.10))));v=Q(u);pv=Q(u-.035);k+=1;g0=x+ww*.03;gw=ww*.94;top=yb-z*.835
            rr(c,g0,top,gw,hh,z*.07);g=C.LinearGradient(0,top,0,top+hh)
            for s,m in((0,.70),(.16,.89),(.5,.975),(.84,.89),(1,.68)):g.add_color_stop_rgba(s,m,m*.99,m*.965,al)
            c.set_source(g);c.fill_preserve();c.save();c.clip();p0,q0=int(p),int(q);D=((q0-p0)*d)%10+(10 if p!=q or True else 0);t=D*v;spd=min(1,D*(v-pv)*1.6)
            col=[ca[i]+(cb[i]-ca[i])*smooth(v*1.25-.1) for i in range(3)]
            for o,aa in(((0,1.),) if spd<.05 else [(o_*spd,.27) for o_ in(-.15,-.10,-.05,0,.05,.10,.15)]):
                i=math.floor(t+o);f=t+o-i
                for j in(-1,0,1):
                    s=str(int((p0+d*(i+j))%10));y=yb+d*(j-f)*hh
                    if yb-hh*1.3<y<yb+hh*1.3:qx=tw(c,s,'xb',z);put(c,s,g0+gw/2-qx/2,y,'xb',z,col,aa*al)
            c.restore();rr(c,g0,top,gw,hh,z*.07);c.set_line_width(1.6);c.set_source_rgba(0,0,0,.16*al);c.stroke()
        else:col=[ca[i]+(cb[i]-ca[i])*smooth(u*1.4-.3) for i in range(3)];put(c,q,x+ww/2-tw(c,q,'xb',z)/2,yb,'xb',z,col,al)
        x+=ww
def printed(c,x,y,w,h,u,al,fn):
    """a print head runs from left to right and leaves the line behind"""
    if u<=0:return
    hx=x+w*u;c.save();c.rectangle(x-20,y-h,hx-x+20,h*1.6);c.clip();fn();c.restore()
    if u<1:pill(c,hx-3,y-h*.86,8,h*1.12,3,(*INK,.85*al));pill(c,hx-15,y-h*.86,12,h*1.12,3,(1.,.62,.15,.30*al))
def panel(c,t,r):
    t0,t1,band,L=r;out=smooth((t-(t1-.34))/.20) if t1<END else 0;al=1-out;hh=0;Y=[]
    for l in L:tr=start(l)-.12;u=1 if tr<0 and t0==0 or start(l)<0 else smooth((t-tr)/.20);Y.append((hh,u));hh+=LH(l)*u
    if hh<2:return
    h=hh+PAD*2*min(1,hh/60)+BAND;x,w=60,960;y=TOP-18*out;R=20
    if t0==cz:al=smooth((t-cz+.034)/.20);y=TOP-18*(1-al)
    for d in range(8):pill(c,x-d*3+4,y+12-d,w+d*6-6,h+d*4,R+d*3,(.05,.03,.0,.040*al))
    c.push_group();rr(c,x,y,w,h,R);g=C.LinearGradient(x,y,x+w*.5,y+h);g.add_color_stop_rgba(0,.995,.990,.975,1);g.add_color_stop_rgba(1,.955,.945,.915,1);c.set_source(g);c.fill();c.save();rr(c,x,y,w,h,R);c.clip();c.rectangle(x,y,w,BAND);c.set_source_rgb(*band);c.fill();c.rectangle(x,y+BAND,w,2);c.set_source_rgba(0,0,0,.10);c.fill();c.restore()
    if h>90:                                               # punched feed holes at both sides
        c.set_operator(C.OPERATOR_DEST_OUT);n=int((h-BAND-24)//46);y0=y+BAND+(h-BAND-(n-1)*46)/2
        for i in range(n):
            for hx in(x+20,x+w-20):c.arc(hx,y0+i*46,7.5,0,7);c.set_source_rgba(0,0,0,1);c.fill()
        c.set_operator(C.OPERATOR_OVER)
    c.pop_group_to_source();c.paint_with_alpha(.965*al);c.save();rr(c,x+2,y+2,w-4,h-4,R-2);c.clip();top=y+BAND+PAD
    for l,(yy,u) in zip(L,Y):
        if u<=0:continue
        z=SZ(l);yb=top+yy+LH(l)*(.80 if l[0] in'ts' else .855)
        if l[0]=='t':
            q=tw(c,l[1],l[3],z)
            if q>850:z*=850/q;q=850
            pu=1 if l[5]<0 else (t-l[5])/max(.22,q/2600);printed(c,540-q/2,yb,q,z,min(1,pu),al,lambda:put(c,l[1],540-q/2,yb,l[3],z,l[4],al))
        elif l[0]=='s':
            _,a,b,_,f,ca,cb,tt=l;pu=(t-tt)/.34
            for s,col,part in((a,ca,0),(b,cb,1)):
                q=tw(c,s,f,z);zz=z*min(1,850/q);q=min(q,850);W=tw(c,b,f,z*min(1,850/tw(c,b,f,z)));hx=540-W/2+W*min(1,max(0,pu))
                if part==0 and pu<1:c.save();c.rectangle(hx if pu>0 else 0,yb-z,1100,z*1.6);c.clip();put(c,s,540-q/2,yb,f,zz,col,al);c.restore()
                if part:printed(c,540-q/2,yb,q,z,min(1,pu),al,lambda:put(c,s,540-q/2,yb,f,zz,col,al))
        elif l[0]=='n':
            q=tw(c,l[1],'xb',z)
            if q>850:z*=850/q;q=850
            printed(c,540-q/2,yb,q,z,min(1,(t-l[4])/.30),al,lambda:put(c,l[1],540-q/2,yb,'xb',z,l[3],al))
            if len(l)>5 and t>l[5]:k=ease((t-l[5])/.25);c.set_line_width(15);c.set_line_cap(1);c.move_to(540-q/2-22,yb-z*.28);c.line_to(540-q/2-22+(q+44)*k,yb-z*.28-22*k);c.set_source_rgba(*INK,.92*al);c.stroke()
        else:_,a,b,_,ca,cb,tt,d=l;wheels(c,a,b,540,yb,z,max(0,(t-tt)/(.85 if t0==0 else .75)),ca,cb,d,al)
    c.restore()
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,23,(.050,.055,.050,.76));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(1.,.72,.30);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,23,(.050,.055,.050,.76));put(c,'AI illustration',1032-q-20,y+32,'sb',26,(1,1,1))
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=27;Q=[tw(c,s,'sb',z) for s in L];m=min(1,930/max(Q));w=max(Q)*m+40;h=33*len(L)+14;pill(c,540-w/2,1572-h,w,h,12,(.97,.965,.945,.93*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1572-h+32+33*i,'sb',z*m,(.10,.115,.13),a)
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
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.31;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=78;y0=1440-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-68,w,lh*len(L)+20,18,(.050,.055,.050,.84*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<v['e']-.03
                if on:pill(c,x-9,y-54,qq+18,68,10,(*AMB,kk))
                put(c,v['w'],x,y,'xb',z,INK if on else WH,kk*(1 if t>=v['s']-.03 else .74));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy,col) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.28),ease((b-t)/.16));ax,ay=P[i];TX=txt.split('\n');z=36 if len(TX)==1 else 31;q=max(tw(c,x_,'xb',z) for x_ in TX);w,h=q+84-(18 if len(TX)>1 else 0),66+(len(TX)-1)*38;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1225,max(745,ay+dy));side=abs(cy-ay)<h*.8;up=cy>ay;ex,ey=(cx-w/2 if cx>ax else cx+w/2,cy) if side else (min(cx+w/2-34,max(cx-w/2+34,ax)),cy-h/2 if up else cy+h/2)
        for lw,cc in((6.5,(0,0,0,.30*k)),(3.6,(1,1,1,.97*k))):c.new_path();c.set_line_cap(1);c.set_line_width(lw);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(*cc);c.stroke()
        c.arc(ax,ay,9*k,0,7);c.set_source_rgba(1,1,1,k);c.fill_preserve();c.set_line_width(4);c.set_source_rgba(*col,k);c.stroke()
        pill(c,cx-w/2+3,cy-h/2+5,w,h,12,(0,0,0,.25*k));pill(c,cx-w/2,cy-h/2,w,h,12,(.985,.975,.955,.97*k));c.arc(cx-w/2+(32 if len(TX)==1 else 27),cy-(len(TX)-1)*19,11,0,7);c.set_source_rgba(*col,k);c.fill();[put(c,x_,cx-w/2+(58 if len(TX)==1 else 50),cy+(13 if len(TX)==1 else 11)+(j-(len(TX)-1)/2)*38,'xb',z,INK,k) for j,x_ in enumerate(TX)]
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for r in REC:
        if r[0]<=t<r[1]:panel(c,t,r)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
