"""All words, drawn flat over the photographs. This film's own look: a manila folder with a tab. Lines are typed letter by letter, the one thing to remember is hit onto the card with a rubber stamp. Oxblood ink = what went wrong, blue ink = what you can do, black = plain fact."""
import json,math,os,numpy as np,cairocffi as C,cv2
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30;W_,H_=1080,1920;LN=TL['lines']
WH,INK,OXB,BLU,MRK=(.99,.985,.97),(.10,.085,.075),(.60,.055,.045),(.05,.22,.47),(.985,.79,.42)
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def word(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
w_=word;mid=lambda a,b:(e_(a)+s_(b))/2
cP,cB,cC,cD,cS,cE,cT,cF,cG,cU,cY=CT=[mid('l1a','l1b'),mid('l1b','l2'),mid('l2','l3'),mid('l3','l4a'),mid('l4a','l4b'),mid('l4b','l5'),w_('l5','as')-.10,mid('l5','l6'),mid('l6','l7a'),mid('l7a','l7b'),mid('l7b','l8')];cz=END-.42
# A drawer, one folder comes up | P the same, closer | B fifty drawers | C warning lamp | D folder with card | S the other folders, closer | E closed counter | T the padlock | F card in ice | G letterbox | U the post, closer | Y = A again, the folder goes back down
NM='APBCDSETFGUY';CUT=[(NM[i],([0]+CT)[i],(CT+[END])[i]) for i in range(len(NM))]
BASE=dict(P='A',S='O',T='E',U='G',Y='A');b_=lambda s:BASE.get(s,s)
S0="Example file. Connecticut and Kansas say that\nold claims were in the systems that got attacked"
SRC=[(0,S0),(cB,"Sources: AP, CBS News, December 2026.\nAttacked does not mean data was stolen everywhere"),(cC,"Sources: Axios, CBS, NBC, Dec 31, 2026. Virginia says\nits unemployment system was not breached"),(cD,"Source: Connecticut Department of Labor, Dec 2026:\n66,399 people. It says no benefit money was stolen"),(cS,"Source: Connecticut Department of Labor.\nThe majority were inactive filers"),(cE,"Source: CBS Baltimore. The state took the\nsystem offline itself, to protect data"),(cT,"Sources: CBS Baltimore, Southern Maryland News Net.\nPeople with an open claim can use a temporary form"),(cF,"Source: Federal Trade Commission. A freeze blocks\nnew credit in your name, not a false jobless claim"),(cG,"Sources: US Department of Labor, IRS.\nSome states also post the form online"),(cU,"Sources: US Department of Labor, IRS.\nIt can also be a mistake. Either way, report it"),(cY,"General information. Use the web address of your\nstate, not a link in a message"),(cz,S0)]
PT={}
for k in 'AOBCDEFG':
    for d in('s','t'):
        p=f'{H}/../frames/{d}/points_{k}.json'
        if os.path.exists(p):PT[k]=json.load(open(p));break
for k,v in BASE.items():PT[k]=PT.get(v,{})
def P_(sc,k,d=(.5,.5)):return PT.get(sc,{}).get(k,d)
# scene, spot x, y, from, to, words, offset, colour
TAGS=[('B',*P_('B','d'),w_('l2','unemployment')+.1,cC-.28,"1 drawer per state, 17 open",60,430,OXB),('D',*P_('D','card'),w_('l4a','bank')-.1,cS-.28,"Example card",150,190,OXB),('E',*P_('E','bell'),s_('l5')+.9,cT-.45,"Counter closed",150,215,OXB),('G',*P_('G','env'),w_('l7a','tax')-.1,cU-.45,"Example letter",150,250,BLU)]
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def smooth(x):x=min(1,max(0,x));return x*x*(3-2*x)
def rr(c,x,y,w,h,r):h=max(h,1);r=max(.1,min(r,w/2,h/2));c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def pill(c,x,y,w,h,r,col):rr(c,x,y,w,h,r);c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
# ---------------- the folder. rows: ('t',text,size,colour,from) typed line | ('s',text,size,ink,from) stamp | ('b',text,size,colour,from) big typed line in bold
A0=[('b',"Did you ever file for",66,INK,-9),('b',"unemployment?",118,OXB,-9)]
REC=[(0,cP,"Old file",A0+[('s',"Even years ago?",84,OXB,1.72)]),
 (cP,cB,"Old file",[('t',"Your file may still be",62,INK,s_('l1b')-.10),('t',"in a state computer",62,INK,w_('l1b','in')-.12),('s',"Target of hackers",88,OXB,w_('l1b','hackers')-.05)]),
 (cB,cC,"December 2026",[('t',"Unemployment systems attacked",60,INK,s_('l2')-.05),('s',"At least 17 states",92,OXB,w_('l2','at')-.10)]),
 (cC,cD,"Virginia",[('t',"Dec 31, 2026: emergency",60,INK,w_('l3','yesterday')-.10),('t',"over cyberattacks",60,INK,w_('l3','yesterday')+.55),('s',"5th state in December",80,OXB,w_('l3','5th')-.10)]),
 (cD,cS,"Connecticut",[('t',"Exposed in one state:",60,INK,w_('l4a','connecticut')-.05),('t',"personal and bank details",60,INK,w_('l4a','personal')-.05),('s',"66,000+ people",100,OXB,w_('l4a','66,000')-.20)]),
 (cS,cE,"Connecticut",[('t',"Most of them had",64,INK,-9),('s',"No open claim",104,OXB,w_('l4b','even')-.35)]),
 (cE,cT,"Maryland",[('t',"Unemployment system",60,INK,s_('l5')-.10),('s',"Shut down",112,OXB,w_('l5','shut')-.05),('t',"since early December",60,INK,w_('l5','in')-.62)]),
 (cT,cF,"Maryland",[('t',"Filing a new claim?",62,INK,-9),('s',"Still not possible",88,OXB,w_('l5','still')-.15),('t',"as of Wednesday, Dec 30",60,INK,w_('l5','wednesday')-.10)]),
 (cF,cG,"What to do: 1",[('s',"Freeze your credit",88,BLU,w_('l6','freeze')-.15),('t',"at all 3 credit bureaus",62,INK,w_('l6','at')-.15),('b',"It’s free",92,BLU,w_('l6','bureaus')-.05)]),
 (cG,cU,"What to do: 2",[('t',"Watch your mail for the",62,INK,w_('l7a','watch')-.15),('s',"1099-G tax form",96,BLU,w_('l7a','tax')-.10)]),
 (cU,cY,"What to do: 2",[('t',"Shows money you never got?",60,INK,w_('l7b','shows')-.15),('s',"Tell the state that sent it",66,BLU,w_('l7b','tell')-.10),('t',"Somebody may have used your name",60,INK,w_('l7b','somebody')-.30)]),
 (cY,cz,"Old file",[('t',"Have you ever filed?",66,INK,w_('l8','have')-.15),('s',"Did your state tell you?",74,OXB,w_('l8','did')-.15)]),(cz,END+1,"Old file",A0+[('s',"Even years ago?",84,OXB,9e9)])]
start=lambda l:l[4];CPS=34.;TOP=262;X0,WW=60,960
LH=lambda l:l[2]*{'t':1.26,'b':1.13,'s':1.56}[l[0]]
q_=np.random.default_rng(7);_n=sum(cv2.resize(q_.standard_normal((h,2*h)).astype(np.float32),(1024,512),interpolation=cv2.INTER_CUBIC)*a for h,a in((9,.8),(40,.6),(140,.55),(330,.5)));_n=(_n-_n.mean())/_n.std()
_a=(np.clip(.96+.30*np.minimum(_n+.75,0),.30,1)*255).astype(np.uint8);_st=C.ImageSurface.format_stride_for_width(C.FORMAT_A8,1024);INKTEX=C.ImageSurface.create_for_data(bytearray(np.pad(_a,((0,0),(0,_st-1024))).tobytes()),C.FORMAT_A8,1024,512,_st)
_f=(np.clip(.5+.5*_n,0,1)*22).astype(np.uint8);FIB=C.ImageSurface.create_for_data(bytearray(np.pad(_f,((0,0),(0,_st-1024))).tobytes()),C.FORMAT_A8,1024,512,_st)
def typed(c,l,yb,t,al):
    _,s,z,col,t0=l;f='mono' if l[0]=='t' else 'xb'
    if l[0]=='t':
        cw=tw(c,'n',f,z);m=min(1,876/(cw*len(s)));z*=m;cw*=m;x=540-cw*len(s)/2
        for i,ch in enumerate(s):
            a=1 if t0<0 else (t-t0-i/CPS*min(1,22/len(s)))/.035
            if a<=0:break
            j=math.sin(i*7.3+len(s))*.8;put(c,ch,x+cw*i,yb+j,f,z,col,al*min(1,a)*(.90+.10*math.sin(i*3.1)))
    else:
        q=tw(c,s,f,z);m=min(1,876/q);z*=m;q*=m
        a=1 if t0<0 else ease((t-t0)/.16)
        if a>0:put(c,s,540-q/2,yb,f,z,col,al*a)
def stamp(c,l,y,h,t,al,k):                                 # drawn on its own layer, then the worn rubber takes ink away
    _,s,z,col,t0=l;u=(t-t0)/.13
    if u<=0:return
    q=tw(c,s,'xb',z);m=min(1,796/q);z*=m;q*=m;u=min(1,u);sc=1+.42*(1-u)**2;w,hh=q+62,z*1.24;sc=min(sc,max(1,950/w));c.save();c.translate(540,y+h/2);c.rotate(math.radians((-2.0,1.5,-1.4)[k%3]));c.scale(sc,sc);c.push_group();c.set_line_width(7);rr(c,-w/2,-hh/2,w,hh,14);c.set_source_rgb(*col);c.stroke();c.set_line_width(2.5);rr(c,-w/2+9,-hh/2+9,w-18,hh-18,8);c.stroke();put(c,s,-q/2,z*.355,'xb',z,col);p=c.pop_group();c.push_group();c.set_source(p);c.mask_surface(INKTEX,-512+(37*k)%141-70,-256+(23*k)%141-70);g=c.pop_group();c.set_source(g);c.paint_with_alpha(al*min(1,u*1.6));c.restore()
def panel(c,t,r,n):
    t0,t1,name,L=r;a_in=1 if t0==0 else smooth((t-t0-.04)/.22);out=smooth((t-(t1-.22))/.16) if t1<END else 0
    if t0==cz:a_in=smooth((t-cz+.034)/.20);out=0
    al=a_in*(1-out)
    if al<=0:return
    h=sum(LH(l) for l in L)+54;y=TOP-26*(1-a_in)-14*out;x,w=X0,WW;hit=[t-l[4] for l in L if l[0]=='s' and .10<t-l[4]<.34]
    if hit:y+=5*math.exp(-(hit[0]-.10)*14)*math.cos((hit[0]-.10)*58)
    for d in range(8):pill(c,x-d*3+4,y+12-d,w+d*6-6,h+d*4,16+d*3,(.03,.02,.01,.045*al))
    c.push_group();tx=x+44;tq=tw(c,name,'mono',32)+96
    def shape(o=0):
        c.new_path();c.move_to(x,y+14+o);c.curve_to(x,y+4+o,x+4,y+o,x+14,y+o);c.line_to(tx-14,y+o);c.curve_to(tx,y+o,tx,y-38+o,tx+18,y-38+o);c.line_to(tx+tq-18,y-38+o);c.curve_to(tx+tq,y-38+o,tx+tq,y+o,tx+tq+14,y+o);c.line_to(x+w-14,y+o);c.curve_to(x+w-4,y+o,x+w,y+4+o,x+w,y+14+o);c.line_to(x+w,y+h-12);c.curve_to(x+w,y+h-4,x+w-4,y+h,x+w-12,y+h);c.line_to(x+12,y+h);c.curve_to(x+4,y+h,x,y+h-4,x,y+h-12);c.close_path()
    pill(c,x+18,y-7,w-36,60,8,(.97,.965,.94,1));shape();g=C.LinearGradient(x,y-40,x+w*.35,y+h);g.add_color_stop_rgb(0,.975,.895,.735);g.add_color_stop_rgb(1,.925,.825,.640);c.set_source(g);c.fill_preserve();c.save();c.clip();c.set_source_rgba(.45,.28,.10,1);c.mask_surface(FIB,x-20,y-40);c.restore();shape(1.5);c.set_line_width(2);c.set_source_rgba(1,.97,.88,.75);c.stroke()
    pill(c,tx+22,y-29,tq-44,42,4,(.975,.97,.945,1));c.rectangle(tx+22,y-29,tq-44,7);c.set_source_rgb(*(BLU if name[:4]=='What' else OXB));c.fill();put(c,name,tx+48,y+5,'mono',32,INK);c.pop_group_to_source();c.paint_with_alpha(.975*al);yy=y+30;k=n
    for l in L:
        h_=LH(l)
        if l[0]=='s':stamp(c,l,yy,h_,t,al,k);k+=1
        else:typed(c,l,yy+h_*(.80 if l[0]=='t' else .83),t,al)
        yy+=h_
def top(c,t):
    y=160;hh=46;w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,8,(.045,.050,.060,.78));c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+31);c.line_to(74,y+23);c.line_to(80,y+28);c.line_to(92,y+14);c.set_source_rgb(*MRK);c.stroke();put(c,'Follow the Money',102,y+32,'xb',26,WH)
    q=tw(c,'AI illustration','sb',26);pill(c,1032-q-40,y,q+40,hh,8,(.045,.050,.060,.78));put(c,'AI illustration',1032-q-20,y+32,'sb',26,(1,1,1))
def source(c,t):
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k and k<len(SRC)-1 else 1;L=SRC[k][1].split('\n');z=27;Q=[tw(c,s,'sb',z) for s in L];m=min(1,930/max(Q));w=max(Q)*m+40;h=33*len(L)+14;pill(c,540-w/2,1572-h,w,h,7,(.965,.945,.89,.94*a))
    for i,s in enumerate(L):put(c,s,540-Q[i]*m/2,1572-h+32+33*i,'sb',z*m,(.12,.10,.09),a)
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
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else cz;b=min(b,ch[-1]['e']+.7)
        if not a<=t<b:continue
        z=60;S=lambda ws:[tw(c,x['w'],'xb',z) for x in ws];sp=z*.31;s=S(ch);L=[ch]
        if sum(s)+sp*(len(ch)-1)>860:k=min(range(1,len(ch)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));L=[ch[:k],ch[k:]]
        lh=78;y0=1440-lh*(len(L)-1);kk=ease((t-a)/.12)*(1 if i+1<len(CH) else 1-smooth((t-b+.2)/.2));WD=[sum(S(l))+sp*(len(l)-1) for l in L];w=max(WD)+64;pill(c,540-w/2,y0-68,w,lh*len(L)+20,10,(.045,.050,.060,.86*kk))
        for j,l in enumerate(L):
            q=S(l);x=540-WD[j]/2;y=y0+lh*j
            for v,qq in zip(l,q):
                on=v['s']-.03<=t<v['e']-.03
                if on:pill(c,x-9,y-54,qq+18,68,5,(*MRK,kk))
                put(c,v['w'],x,y,'xb',z,INK if on else WH,kk*(1 if t>=v['s']-.03 else .74));x+=qq+sp
        return
def tags(c,t,sc,P):
    for i,(s,sx,sy,a,b,txt,dx,dy,col) in enumerate(TAGS):
        if s!=sc or not a<=t<b:continue
        k=min(ease((t-a)/.28),ease((b-t)/.16));ax,ay=P[i];z=36;q=tw(c,txt,'sb',z);w,h=q+92,66;cx=min(1036-w/2,max(44+w/2,ax+dx));cy=min(1235,max(745,ay+dy));up=cy>ay;ex,ey=min(cx+w/2-34,max(cx-w/2+34,ax)),(cy-h/2 if up else cy+h/2)
        for lw,cc in((6.5,(0,0,0,.30*k)),(3.6,(1,1,1,.97*k))):c.new_path();c.set_line_cap(1);c.set_line_width(lw);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(*cc);c.stroke()
        c.arc(ax,ay,9*k,0,7);c.set_source_rgba(1,1,1,k);c.fill_preserve();c.set_line_width(4);c.set_source_rgba(*col,k);c.stroke()
        pill(c,cx-w/2+3,cy-h/2+5,w,h,6,(0,0,0,.28*k));pill(c,cx-w/2,cy-h/2,w,h,6,(.985,.972,.94,.98*k));c.rectangle(cx-w/2,cy-h/2+10,9,h-20);c.set_source_rgba(*col,k);c.fill();c.arc(cx-w/2+36,cy,8,0,7);c.set_source_rgba(.20,.18,.16,.85*k);c.fill();put(c,txt,cx-w/2+62,cy+13,'sb',z,INK,k)
def draw(fr,sc='',P=()):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sc,P);top(c,t)
    for n,r in enumerate(REC):
        if r[0]<=t<r[1]:panel(c,t,r,n)
    source(c,t);caption(c,t);s.flush();return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
