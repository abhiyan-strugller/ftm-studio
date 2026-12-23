"""Everything drawn flat on top of the 3D: split-flap headlines, source badge, name tags, word-timed captions."""
import json,math,os,numpy as np,cairocffi as C,random
from fonts import font
H=os.path.dirname(os.path.abspath(__file__));TL=json.load(open(H+'/timeline.json'));FR=TL['frames'];END=FR/30
W_,H_=1080,1920
WH,AM,GR,RE,IC=(1,1,1),(1,.76,.22),(.30,.93,.52),(1,.36,.33),(.62,.84,1)
# (from, line 1, colour, from 2, line 2, colour)
HEAD=[(-9,"Don't hit cancel",WH,-9,"Not yet",AM),(3.95,"49,297 flights",AM,4.25,"planned today",WH),(11.05,"Storm heads east",IC,13.75,"Hundreds cancelled",RE),
 (16.2,"The catch",AM,17.25,"You cancel first",WH),(20.95,"You cancel first",WH,20.95,"No refund owed",RE),(23.3,"Airline cancels",WH,25.75,"Money back",GR),(28.45,"Travel credit?",WH,30.0,"You can say no",GR),
 (31.15,"If you take it",WH,31.75,"Cash usually gone",RE),(33.68,"Canada's rule",WH,35.2,"48 hours to rebook",AM),(38.5,"No seat found?",WH,39.3,"Pick the refund",GR),(40.75,"First: check",WH,40.9,"your flight",AM),
 (43.0,"Still flying?",GR,43.3,"But you can't go",WH),(44.35,"Cancel it",WH,44.55,"before takeoff",AM),(45.85,"No-show?",WH,46.45,"Credit can vanish",RE),(47.75,"Credit or cash?",AM,49.0,"Tell us below",WH),(END-.62,"Don't hit cancel",WH,END-.50,"Not yet",AM)]
SRC=[(0,"Source: US DOT refund rules"),(3.95,"Source: FAA forecast, Dec 2026"),(11.05,"Source: FlightAware, Dec 20-22"),(16.2,"Source: US DOT refund rules"),(33.68,"Source: Canadian Transportation Agency"),(40.75,"Check your airline's own rules"),(47.75,"Follow for the next one"),(END-.62,"Source: US DOT refund rules")]
NOTE=[(16.4,20.8,"Simplified model. Non-refundable ticket, flight still operates."),(23.4,33.3,"Simplified model. US rule: you turn down the new flight or credit."),(33.8,40.4,"Simplified. Storm cancels it, next flight must leave within 48 hours.")]
# (shot, part, from, to, words, dx, dy)
TAGS=[('A','guard',2.55,3.65,"Safety cover",190,-120),('A','globe',5.3,7.9,"Mini airport",-20,-190),('A','runway',7.6,10.4,"Runway",190,150),('C','board',14.55,15.95,"Cancelled by the airline",-190,105),
 ('D','money',16.6,18.5,"What you paid",60,-250),('D','porthole',18.7,20.2,"Plane still flies",130,-190),('D','safe',21.2,22.2,"Airline's safe",190,120),
 ('E','porthole',23.95,24.75,"Flight cancelled",150,-170),('E','pipe',25.2,26.3,"Refund pipe",-330,-90),
 ('F','credit',29.5,31.0,"Not cash",150,215),('G','dial',34.3,37.6,"Time to rebook you",-150,-250),('G','coins',39.75,40.4,"Your refund",150,-210),
 ('K','credit',45.95,46.5,"Airline credit",60,230),('J','credit',47.95,49.35,"1  Credit",-20,190),('J','cash',48.15,49.35,"2  Cash",190,-95)]
def pill(c,x,y,w,h,r,col):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path();c.set_source_rgba(*col);c.fill()
def tw(c,s,f,z):c.set_font_face(font(f));c.set_font_size(z);return c.text_extents(s)[4]
def put(c,s,x,y,f,z,col,a=1):c.set_font_face(font(f));c.set_font_size(z);c.move_to(x,y);c.set_source_rgba(*col,a);c.show_text(s)
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def flapline(c,t,t0,new,cn,old,co,y,w,seed):
    n=max(len(new),len(old));new,old=new.center(n),old.center(n)
    X=540-(n*(w+3)-3)/2;h=w*1.5;z=w*1.22
    for i in range(n):
        a=t-t0-i*.020;ch,col,sq=new[i],cn,1
        if a<0:ch,col=old[i],co
        elif a<.24 and (new[i]!=' ' or old[i]!=' '):
            k=int(a/.048);ch=random.Random(seed*997+i*31+k).choice('aeknorstu0258') if a<.19 else new[i];p=(a%.048)/.048;sq=.55+.45*abs(math.cos(math.pi*p))
        if ch==' ' :continue
        x=X+i*(w+3);pill(c,x,y,w,h,w*.14,(.045,.06,.10,.96));pill(c,x,y,w,h*.5,w*.14,(.10,.125,.185,.96))
        c.save();c.translate(x+w/2,y+h/2);c.scale(1,sq);q=tw(c,ch,'xb',z);k2=min(1,w*.90/q);c.scale(k2,1);put(c,ch,-q/2,z*.36,'xb',z,col);c.restore()
        c.rectangle(x,y+h/2-1.5,w,3);c.set_source_rgba(.01,.015,.03,.75);c.fill()
def head(c,t):
    k=max(i for i,h in enumerate(HEAD) if t>=h[0]);h=HEAD[k];p=HEAD[k-1] if k else h
    wd=lambda q:min(62,(970+4)/max(len(q[1]),len(q[4]),15)-4)
    m=ease((t-h[0])/.25) if k else 1;w=wd(p)*(1-m)+wd(h)*m if k else wd(h);y=236
    flapline(c,t,h[0],h[1],h[2],p[1],p[2],y,w,k)
    if t>=h[3]:flapline(c,t,h[3],h[4],h[5],p[4] if h[3]-h[0]<.5 else '',p[5],y+w*1.5+10,w,k+50)
    elif h[3]-h[0]<.5:flapline(c,t,99,h[4],h[5],p[4],p[5],y+w*1.5+10,w,k+50)
def top(c,t):
    y=162;hh=48
    w=tw(c,'Follow the Money','xb',26)+66;pill(c,48,y,w,hh,24,(.04,.055,.10,.92))
    c.set_line_width(4.5);c.set_line_join(1);c.set_line_cap(1);c.move_to(66,y+32);c.line_to(74,y+24);c.line_to(80,y+29);c.line_to(92,y+15);c.set_source_rgb(.22,.86,.46);c.stroke()
    put(c,'Follow the Money',102,y+33,'xb',26,WH)
    k=max(i for i,s in enumerate(SRC) if t>=s[0]);a=ease((t-SRC[k][0])/.25) if k else 1;s=SRC[k][1];z=24;q=tw(c,s,'sb',z)
    x=48+w+12;mx=1032-x
    if q+36>mx:z*=(mx-36)/q;q=mx-36
    pill(c,x,y,q+36,hh,24,(.04,.055,.10,.80));put(c,s,x+18,y+32,'sb',z,(.86,.92,1),a)
# ---- captions
def words():
    out=[];W=TL['words'];i=0
    while i<len(W):
        w=dict(W[i])
        if w['w']=='forty-nine':w['w']='49,000';w['e']=W[i+1]['e'];i+=1
        elif w['w']=='forty-eight':w['w']='48'
        out.append(w);i+=1
    return out
def chunks():
    ch=[];cur=[]
    for w in words():
        n=len(' '.join(x['w'] for x in cur+[w]))
        if cur and (cur[-1]['line']!=w['line'] or cur[-1]['w'][-1] in'.?!' or n>38 or (cur[-1]['w'][-1]==',' and n>22)):ch.append(cur);cur=[]
        cur.append(w)
    ch.append(cur);
    # no lonely last word: pull one back
    for a,b in zip(ch,ch[1:]):
        if len(b)==1 and a[-1]['line']==b[0]['line'] and a[-1]['w'][-1] not in'.?!,' and len(a)>2:b.insert(0,a.pop())
    return ch
CH=chunks()
def split(c,ws,z,mx=820):
    s=[tw(c,x['w'],'xb',z) for x in ws];sp=z*.26;tot=sum(s)+sp*(len(ws)-1)
    if tot<=mx:return [ws]
    best=min(range(1,len(ws)),key=lambda k:abs(sum(s[:k])-sum(s[k:])));return [ws[:best],ws[best:]]
def caption(c,t):
    for i,ch in enumerate(CH):
        a=ch[0]['s']-.06;b=CH[i+1][0]['s']-.06 if i+1<len(CH) else ch[-1]['e']+.5;b=min(b,ch[-1]['e']+.55)
        if not a<=t<b:continue
        z=56;L=split(c,ch,z);lh=70;h=lh*len(L)+34;yb=1532;y=yb-h;ws=[sum(tw(c,x['w'],'xb',z) for x in l)+z*.26*(len(l)-1) for l in L];w=max(ws)+64
        k=ease((t-a)/.12);c.save();c.translate(540,y+h/2);c.scale(.95+.05*k,.95+.05*k);k=1;c.translate(-540,-y-h/2)
        pill(c,540-w/2,y,w,h,30,(.03,.04,.08,.78*k))
        for j,(l,q) in enumerate(zip(L,ws)):
            x=540-q/2
            for v in l:
                on=v['s']-.03<=t<v['e']+.02;done=t>=v['e']+.02
                put(c,v['w'],x,y+17+lh*j+53,'xb',z,AM if on else WH,k*(1 if on or done else .62));x+=tw(c,v['w'],'xb',z)+z*.26
        c.restore();return
def note(c,t):
    for a,b,s in NOTE:
        if a<=t<b:
            k=min(1,(t-a)/.2,(b-t)/.2);q=tw(c,s,'sb',23);pill(c,540-q/2-14,1540,q+28,33,16,(.03,.04,.08,.55*k));put(c,s,540-q/2,1564,'sb',23,(.9,.94,1),.95*k)
def tags(c,t,sh,P):
    for s,n,a,b,txt,dx,dy in TAGS:
        if s!=sh or not a<=t<b or n not in P:continue
        k=min(ease((t-a)/.28),ease((b-t)/.18));ax,ay=P[n][0]*W_,P[n][1]*H_;z=34;q=tw(c,txt,'xb',z);w,h=q+44,62
        cx=min(1080-44-w/2,max(44+w/2,ax+dx));cy=min(1330,max(470,ay+dy))
        ex,ey=min(cx+w/2-24,max(cx-w/2+24,ax)),cy+(h/2 if ay>cy else -h/2)
        c.set_line_width(5);c.set_line_cap(1);c.move_to(ax,ay);c.line_to(ax+(ex-ax)*k,ay+(ey-ay)*k);c.set_source_rgba(1,1,1,.95*k);c.stroke()
        c.arc(ax,ay,11*k,0,7);c.set_source_rgba(*AM,1);c.fill();c.arc(ax,ay,11*k,0,7);c.set_line_width(3.5);c.set_source_rgba(1,1,1,1);c.stroke()
        c.save();c.translate(cx,cy);c.scale(.7+.3*k,.7+.3*k);pill(c,-w/2-3,-h/2-3,w+6,h+6,22,(1,1,1,.92*k));pill(c,-w/2,-h/2,w,h,19,(.05,.07,.13,.97*k));put(c,txt,-q/2,12,'xb',z,WH,k);c.restore()
def draw(fr,sh,P):
    t=fr/30;s=C.ImageSurface(C.FORMAT_ARGB32,W_,H_);c=C.Context(s);tags(c,t,sh,P);top(c,t);head(c,t);caption(c,t);note(c,t);s.flush()
    return np.frombuffer(s.get_data(),np.uint8).reshape(H_,W_,4).copy()
if __name__=='__main__':
    for ch in CH:print(round(ch[0]['s'],2),round(ch[-1]['e'],2),' '.join(x['w'] for x in ch))
