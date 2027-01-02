"""Every shot: when it plays, what stands in it, where the camera is."""
from parts import *
FR=TL['frames'];END=FR/30
CUTS=[('S1a',0.),('S1b',s_('l2')-.12),('S2',s_('l3a')-.12),('S3',s_('l4')-.15),('S4',s_('l5a')-.12),('S5',s_('l5b')-.12),('S6',s_('l6a')-.15),('S7',s_('l7')-.15),('S8',s_('l8a')-.15),('S9',s_('l9a')-.15),('S10',s_('l10')-.15),('S11',s_('l11a')-.15),('S12',s_('l12')-.15),('S13',s_('l13')-.15),('S14',s_('l14a')-.15),('S15',s_('l15a')-.15),('S16',s_('l15b')-.15),('S17',s_('l16a')-.15),('S18',s_('l17')-.18)]
fr=lambda t:int(round(t*30));IDS=[k for k,_ in CUTS];SHOT={k:(fr(t),fr(CUTS[i+1][1]) if i+1<len(CUTS) else FR) for i,(k,t) in enumerate(CUTS)};B={k:a/30 for k,(a,b) in SHOT.items()};E={k:b/30 for k,(a,b) in SHOT.items()}
XF=dict(S2=4,S11=4,S18=4)               # soft joins (half length in frames): a vertical whip, like the ram passing the lens
NOPIC=();BACK={};LOOP=()
STEP=dict(S1a=3,S2=5,S3=4,S4=3,S5=4,S6=4,S7=4,S8=4,S9=6,S10=3,S11=5,S12=5,S13=5,S14=5,S15=6,S16=6,S17=8,S18=8)
# ---------------- moments
HIT0=1.20                                                   # the opening strike
PUN=w_('l4','punched')+.10;HIT1=e_('l7')+.42;F0,F1=w_('l8b','solid')-.15,w_('l8b','every')+.35
LF0,LF1=B['S9']+.25,w_('l9b','119')+.1
GRAB=w_('l15b','grabs')+.05;LOST=w_('l14b','lost')-.05;GO=w_('l13','goes')-.15;PAY=w_('l12','25¢')-.45;BITE=w_('l16a','keep')-.1;BACK_=w_('l16b','ask')+.05
def dense(k):return dict(S2=[(B['S2']-.2,B['S2']+1.5)],S3=[(PUN-.25,PUN+.35)],S7=[(HIT1-.16,HIT1+.20)],S16=[(GRAB-.05,GRAB+.45)],S1a=[(HIT0-.20,HIT0+.14)],S12=[(PAY,PAY+1.0)],S13=[(GO,GO+1.9)],S14=[(LOST,LOST+1.35)]).get(k,())
DN=dict(S12=2,S2=3,S3=2,S7=1,S16=2,S1a=1,S13=3,S14=2)
def keys(k):
    a,b=SHOT[k]
    if k=='S1b':return [(a+i)/30 for i in range(12)]            # twelve moments of one stroke; the film averages them (draw.real)
    i=IDS.index(k);a-=XF.get(k,0);b+=XF.get(IDS[i+1],0) if i+1<len(IDS) else 0;n=STEP.get(k,4);F=set(range(a,b,n))|{b-1}
    for t0,t1 in dense(k):F|=set(range(max(a,fr(t0)),min(b,fr(t1)+1),DN.get(k,1)))
    F=sorted(F);F=F if len(F)>1 else [F[0]-1]+F;return [f/30 for f in F]
def ku(t,*P_):
    if t<=P_[0][0]:return P_[0][1]
    for (a,x),(b,y) in zip(P_,P_[1:]):
        if t<=b:return lerp(x,y,sm(t,a,b))
    return P_[-1][1]
def cam(path,lens=40,roll=0):
    fn=path if callable(path) else (lambda t:ku(t,*path));return camera(lambda t:(fn(t)[:3],fn(t)[3:6],roll(t) if callable(roll) else roll),lens)
def drift(k,a,b,lens=40,shake=None):
    """one slow move over the whole shot, never fully still at the cut; shake = (moment, size)"""
    t0,t1=B[k]-.6,E[k]+.6
    def f(t):
        u=(t-t0)/(t1-t0);q=list(lerp(a,b,u+.5*(sm(u,0,1)-u)))
        if shake and t>shake[0]:d=t-shake[0];z=shake[1]*math.exp(-d*7)*math.sin(d*40);q[2]+=z;q[5]+=z*.6
        return q
    return cam(f,lens)
TH,TH0=.145,.165;CUT0,CUT1=math.radians(-22),math.radians(246)   # the opening in ring and dies looks at the camera, a little to the right
# 1 the shutter and the first strike
def S1a():
    room(1.,1.1);floor(-2.2);o=lambda t:.035+2.6*sm5(t,.10,1.0)
    def band(c,w,h):
        c.set_source_rgb(.018,.014,.05);c.paint();c.set_source_rgb(.86,.13,.07)
        for i in range(-3,26):x=i*w/11;c.move_to(x,h);c.line_to(x+w/22,h);c.line_to(x+w/22+h,0);c.line_to(x+h,0);c.close_path();c.fill()
    hz=picture('hz',tex('band',1760,200,band),.35,.25);vi=lacq('sh',(.026,.019,.085),.22);zc=1.33
    for s in(-1,1):
        e=empty(lambda t,s=s:dict(loc=(0,-3.2,zc+s*o(t))));kid(box('pl',(4.4,.30,3.6),(0,0,s*1.8),vi,.05,3),e);kid(quad('hz',4.3,.40,(0,-.157,s*.29),(math.pi/2,0,0),hz),e);kid(box('rib',(4.3,.10,.10),(0,-.19,s*.60),metal('rb',(.5,.52,.6)),.03,2),e)
        for x in range(-5,6):kid(cyl('bo',.05,.05,(x*.4,-.15,s*.80),metal('bm',(.5,.52,.6)),.01,24,(math.pi/2,0,0)),e)
    def up(t):
        if t<HIT0:u=min(1,max(0,(t-(HIT0-.34))/.34));return TH0+1.75*(1-u*u)
        return TH+1.45*sm(t,HIT0+.25,HIT0+1.25)
    dies(fn=lambda t:dict(loc=(0,0,up(t))),n=70,na=360);collar(na=1428);c=coin('c','rim','struck',n=120,na=952);move(c,lambda t:dict(flex=sm(t,HIT0-.02,HIT0+.05)));light((0,-2.2,1.3),(0,0,.1),(2.2,.6),60,WHT)
    drift('S1a',(.9,-7.6,2.75,0,0,.62),(.1,-6.5,2.45,0,0,.42),50,(HIT0,.07));P('c',(0,-1.0,TH));P('mid',(0,0,TH))
# 1b real speed: twelve moments of one stroke
def phase(t):return fr(t-B['S1b'])/12.
def front_set(blank=True):
    tl=tool('t2');ms=metal('m2',(.55,.57,.63),(.14,.28));box('ped',(2.3,2.0,2.3),(0,-.1,-.95),lacq('pd'),.10,3);r=torus('rg',.86,.17,(0,-.1,.33),ms,(0,0,0),96,16);cyl('ld',.66,.24,(0,-.1,.20),mirror(),.02)
    return tl,ms
def S1b():
    room(1.,.9,s=2.6,z=2.,strips=9);floor(-4.4);ram=press(lambda t:TAU*phase(t));tl,ms=front_set();u=cyl('ud',.62,.70,(0,0,0),mirror(),.03);move(u,lambda t:dict(loc=(0,-.1,ram(t)-2.37)))
    a=math.atan2(2.9,4.6);box('sl',(1.9,5.6,.12),(0,-3.55,-1.15),tl,.04,2,(a,0,0))
    for s in(-1,1):box('sr',(.10,5.6,.34),(s*.95,-3.55,-1.05),lacq('srl',COR,.25),.03,2,(a,0,0))
    c0=coin('c',n=70,na=476)
    for i in range(5):
        o=c0 if i==0 else bpy.data.objects.new('c%d'%i,c0.data)
        if i:bpy.context.collection.objects.link(o)
        move(o,lambda t,i=i:(lambda d:dict(loc=(0,-1.35-d*math.cos(a),.33-d*math.sin(a)),rot=(a,0,.9*(i+phase(t))),scale=(.62,)*3))((i+phase(t))*1.45))
    cam(lambda t:(2.2,-25.5,3.6,0,0,1.55),50)
# 2 slowed down: flywheel, crank, rod, ram
def phi2(t):d=max(0,t-B['S2']+.2);return TAU*(.10+.10*d+.46*(1-math.exp(-1.5*d))/1.5)
def S2():
    room(1.,.9,s=2.6,z=2.,strips=9);floor(-4.4);ram=press(phi2);front_set();u=cyl('ud',.62,.70,(0,0,0),mirror(),.03);move(u,lambda t:dict(loc=(0,-.1,ram(t)-2.37)));c=coin('c','rim',n=60,na=300);c.scale=(.66,)*3;c.location=(0,-.1,.44)
    e=E['S2'];b=B['S2'];cam([(b-.4,(2.2,-25.5,3.6,0,0,1.75)),(b+1.5,(-5.5,-21.5,5.4,0,0,2.6)),(e+.5,(-3.2,-8.2,2.55,0,-.1,.95))],50);P('fly',(-1.75,2.25,CZ0-2.74));P('crank',(0,-.7,CZ0));P('disc',(-.55,-.35,.55))
# 3 the strip
PT=2.34
def S3():
    room(1.,1.);light((0,-7.5,-5.5),(0,0,0),(8,4),260,ICE);h=PT/2;mt=coinmats();a=lambda A:h/np.maximum(np.abs(np.cos(A)),np.abs(np.sin(A)));R=lambda A:.972+(a(A)[:,None]-.972)*np.array([0,.02,.5,.98,1.])[None];t0=solid('tile',R,np.array([TH0-.01,TH0,TH0,TH0,TH0-.008]),np.array([.01,0,0,0,.008]),mt,na=192,nz=6);d0=coin('d','flat',n=40,na=300,mats=mt)
    e=empty(lambda t:dict(loc=(PT*(1-sm5(t,B['S3']-.15,PUN-.10)),0,0)));kid(heap('strip',t0,[Matrix.Translation((PT*i,PT*j,0)) for i in range(-6,7) for j in(0,1)],mt),e);kid(heap('plugs',d0,[Matrix.Translation((PT*i,PT*j,0)) for i in range(1,7) for j in(0,1)],mt),e);bpy.data.objects.remove(t0)
    pz=lambda t:.62-.95*sm(t,PUN-.14,PUN)+.95*sm(t,PUN+.22,PUN+.85);tl=metal('pm',(.50,.52,.60),(.12,.24));L=E['S3']-PUN
    for j in(0,1):
        p=cyl('pun',.955,3.2,(0,0,0),tl,.03);move(p,lambda t,j=j:dict(loc=(0,PT*j,TH0+pz(t))));q=cyl('ph',1.25,1.2,(0,0,0),lacq('ph'),.06);move(q,lambda t,j=j:dict(loc=(0,PT*j,TH0+pz(t)+1.9)))
        dd=d0 if j==0 else bpy.data.objects.new('d1',d0.data)
        if j:bpy.context.collection.objects.link(dd)
        def f(t,j=j):
            s=max(0,t-PUN);z=min(0,pz(t)) if s<=0 else -.33-.9*(s/L)-1.25*(s/L)**2;x=PT*(1-sm5(t,B['S3']-.15,PUN-.10));return dict(loc=(x+.25*(s/L),PT*j-.75*(s/L)*(1-j),z),rot=(1.02*sm(s,.0,L+.3),-.28*sm(s,0,L+.3),0))
        move(dd,f)
    box('stop',(3.6,.5,.5),(0,-1.9,2.9),lacq('st',COR,.22),.06);L0=E['S3']
    cam([(B['S3']-.4,(3.3,-7.6,-.9,0,0,.25)),(PUN+.2,(2.6,-7.3,-.7,0,0,.05)),(L0+.4,(1.2,-6.8,-1.15,.15,-.3,-1.55))],50);P('strip',(.35,-PT/2,TH0/2));P('d',(.30,.50,0),d0)
# 4 the oven
def S4():
    room(.55,.4,.8);b=B['S4'];L=E['S4']-b;hot=lambda t:sm(t,b+.1,b+L*.95);ec=live('coil',(1.,.25,.07),lambda t:4.2);ms=metal('ro',(.45,.46,.52),(.18,.32));lc=lacq('ov')
    for i in range(-5,6):torus('coil',2.05,.10,(i*.95,.35,.1),ec,(0,-math.pi/2,0),72,14,2.05).rotation_euler=(-.25,math.pi/2,0);torus('sh',2.42,.24,(i*.95+.45,.35,.1),lc,(-.25,math.pi/2,0),72,14,2.1)
    for i in range(-14,15):r=cyl('ro',.11,4.4,(i*.34,2.2,-.12),ms,.01,32,(math.pi/2,0,0))
    m=metal('hotn');s=sand('hots');[warmup(q,(1.,.20,.04),lambda t:.75*hot(t)) for q in(m,s)];c=coin('c','flat',n=50,na=360,mats=(m,s,s));move(c,lambda t:dict(loc=(-.85+1.7*(t-b)/L,0,0),rot=(0,0,.5*(t-b))));light((0,-.5,2.6),(0,0,0),(3.,1.),150,(1.,.42,.16))
    drift('S4',(-1.2,-5.6,3.0,-.1,0,.35),(.9,-5.2,2.8,.25,0,.35),50);P('c',(.3,-.75,TH0),c)
# 5 the edge wheel
RW=4.2
def S5():
    room(1.,1.1);ms=metal('whm',(.52,.54,.62),(.12,.26));vi=lacq('wv');co=lacq('wc',COR,.22);rd=.965;Rd=RW-.08+rd;C0=-Rd;Rs=Rd+rd;b,e=B['S5'],E['S5'];th=lambda t:math.radians(-15+27*(t-b)/(e-b))
    w=empty(lambda t:dict(loc=(0,0,C0),rot=(0,2*th(t)*Rs/(RW*2)*1.1,0)));X=(math.pi/2,0,0);kid(cyl('core',RW-.08,.20,(0,.10,0),ms,.0,256,X),w)
    for y in(-.10,.32):kid(cyl('fl',RW,.22,(0,y,0),ms,.03,256,X),w);kid(cyl('in',RW-.55,.26,(0,y+.02,0),vi,.03,192,X),w)
    for k in range(24):a=TAU*k/24;kid(cyl('b',.10,.10,((RW-.28)*math.sin(a),-.30,(RW-.28)*math.cos(a)),co,.02,24,X),w)
    for y0,y1,r0 in((-.10,.10,Rs),(-.32,-.10,Rs-.08),(.10,.32,Rs-.08)):o=solid('shoe',np.array([r0,r0+.02,Rs+.55,Rs+.57]),np.full(4,y1),np.full(4,y0),(ms,ms,ms),math.radians(20),math.radians(160),160);o.location=(0,0,C0);o.rotation_euler=(math.pi/2,0,0)
    o=solid('shoe2',np.array([Rs+.45,Rs+.47,Rs+1.3,Rs+1.32]),np.full(4,.45),np.full(4,-.45),(vi,vi,vi),math.radians(20),math.radians(160),160);o.location=(0,0,C0);o.rotation_euler=(math.pi/2,0,0)
    c=coin('c','flat','rim',n=110,na=476,rimh=.052,TH0=.17);g=empty(lambda t:dict(loc=(Rd*math.sin(th(t)),.085,C0+Rd*math.cos(th(t))),rot=(0,0,0)));s=empty(lambda t:dict(rot=(0,-th(t)*Rs/rd,0)),g);kid(c,s);c.rotation_euler=(math.pi/2,0,0)
    u0,u1=w_('l5b','squeezes')-.1,w_('l5b','rim')+.05;move(c,lambda t:dict(flex=sm(t,u0,u1)));kid(cyl('dot',.055,.012,(.45,-.082,.1),lacq('dt',COR,.3),.003,24,X),s)
    cam(lambda t:(lambda x,u:(x*.7+2.6-1.1*u,-7.3+.5*u,1.25-.2*u,x*.8,0,-.04))(Rd*math.sin(th(t)),sm(t,b-.5,e+.5)),50);P('rim',(-.68,-.10,.64),g);P('wh',(-.62,-.34,C0+RW-.11))
# 6 and 7 ring and dies, cut open
def dieset(upz,zc=None,n=90,hs=.030):
    cf=cutface();tl=tool();O=dies(True,True,CUT0,CUT1,hs,n,540,lambda t:dict(loc=(0,0,upz(t))),mats=(mirror(),tl,cf));collar(CUT0,CUT1,na=1071,mats=(tool('coltool',(.30,.31,.36),(.10,.24)),cf));return O
def S6():
    room(1.);floor(-2.6);b,e=B['S6'],E['S6'];DR=w_('l6a','ring')-.25;t0=b-.5;up=lambda t:3.1-.75*sm(t,b+1.,e+.3);dieset(up);c=coin('c','rim',n=90,na=476);x=lambda t:-3.3*(1-sm(t,t0,DR-.02));z=lambda t:.222-.196*sm(t,DR,DR+.16)
    move(c,lambda t:dict(loc=(x(t),0,z(t))));fi=solid('fing',np.array([1.0,1.02,1.5,1.52]),np.array([.155,.165,.165,.155]),np.zeros(4)+.0,(metal('fm',(.55,.57,.63)),)*3,math.radians(115),math.radians(245),90);ar=box('arm',(3.,.7,.16),(-2.9,0,.085),metal('fm2',(.55,.57,.63)),.02)
    bx=lambda t:x(t)-3.4*sm(t,DR+.25,DR+1.1);[move(q,lambda t,o=o:dict(loc=(bx(t)+o,0,.215+(.085 if o else 0)))) for q,o in((fi,0.),(ar,-2.9))]
    cam([(b-.5,(3.6,-5.6,3.3,0,0,.15)),(DR+.35,(3.2,-5.9,2.7,0,0,.25)),(e+.5,(2.9,-8.4,2.0,0,0,1.02))],50);P('ring',(1.28,-.9*1.0,.17));P('lo',(.42,-.55,-.45));P('up',(.5,-.9,3.1-.75+.25));P('c',(0,0,TH0),c)
def S7():
    room(1.,1.2);floor(-2.6);b,e=B['S7'],E['S7']
    def up(t):
        if t<HIT1:u=min(1,max(0,(t-b+.3)/(HIT1-b+.3)));return TH0+.02+1.55*(1-u**2.2)
        return lerp((TH0+.02,),(TH,),sm(t,HIT1,HIT1+.30))[0]
    dieset(up);c=coin('c','rim','struck',n=110,na=952);move(c,lambda t:dict(flex=sm(t,HIT1,HIT1+.30)));light((3.4,-3.2,.4),(0,0,.1),(1.2,.8),55,(1.,.75,.6))
    drift('S7',(4.6,-9.0,1.9,0,0,.42),(2.9,-7.9,1.25,0,0,.36),50,(HIT1,.045));P('up',(.45,-.8,.9));P('mid',(0,0,TH));P('lo',(.45,-.8,-.5))
# 8 inside the strike: the cut through disc and dies, very close
T8,T80,H8,R8=.27,.33,.078,math.radians(105)
def u8(t):return .10*sm(t,B['S8']-.3,B['S8']+.5)+.90*sm(t,F0,F1)
def S8():
    room(.42,1.1);st=steel('cs',(.075,.070,.14),(.26,.44),(1,1,14),9,.12);mi=mirror();fn=lambda t:dict(loc=(0,0,T80+(T8-T80)*u8(t)));dies(True,True,0,math.pi,H8,330,220,fn,rot=R8,mats=(mi,tool(),st),shoulder=True)
    s=sand('s8',rough=.34,em=.02);sf=sand('s8b',rough=.30,em=.10);n=sf.noise(26,4,.6,0,sf.co((1,1,7)));sf.set(Roughness=sf.ramp(n,[(.3,.20),(.7,.46)]),Normal=sf.bump(n,.10,.004));c=coin('c','flat','struck',n=330,na=230,a0=math.radians(-3.2),a1=math.pi,mats=(metal(),s,sf),TH=T8,TH0=T80,hs=H8,rot=R8);move(c,lambda t:dict(flex=u8(t)));light((1.6,-3.2,2.4),(.5,0,.15),(1.2,.6),70,WHT);light((-.6,-2.4,-1.2),(.5,0,.1),(1.5,.6),26,CORL)
    drift('S8',(.10,-2.95,.95,.42,0,.13),(.86,-2.55,.72,.56,0,.14),60);P('cu',(.50,-.03,.15));P('die',(.45,-.01,.62));P('ni',(.30,-.01,.30))
# 9 the edge
def S9():
    room(1.,1.2);floor(-2.6);z=lambda t:.64*sm(t,LF0,LF1);lo=lambda t:dict(loc=(0,0,z(t)));dies(True,False,lofn=lo,n=60,na=300,shoulder=False);collar(z0=-.9);c=coin('c','struck',n=170,na=1428);move(c,lambda t:dict(loc=(0,0,z(t))))
    light((-2.6,-4.5,1.4),(0,-.9,.5),(.5,2.5),90,ICE);drift('S9',(1.9,-3.9,1.75,.05,0,.22),(-1.35,-3.75,1.32,0,0,.44),52);P('edge',(0.,-1.0,.07),c);P('ring',(-.9,-1.35,.19))
# 10 out it goes
def S10():
    room(1.1,1.1);floor(-1.6);b,e=B['S10'],E['S10'];c=coin('c','struck',n=200,na=1428);move(c,lambda t:(lambda u:dict(loc=(.25-.25*u,1.1-1.5*u,-.15+.45*u),rot=(.55+.80*u,.34-.50*u,-.30+.38*u)))((lambda v:v+.4*(sm(v,0,1)-v))((t-b+.3)/(e-b+.6))))
    c2=coin('c2','struck',n=50,na=300);R=random.Random(4);heap('trail',c2,[Matrix.Translation((.7*math.sin(i*.9),2.2+i*1.5,-1.58))@Matrix.Rotation(R.uniform(0,6),4,'Z') for i in range(7)],coinmats());bpy.data.objects.remove(c2)
    drift('S10',(-.5,-6.6,.9,0,0,.12),(.35,-6.1,.55,0,0,.18),50);P('c',(0,0,0),c)
# 11 - 14 the counting tray: one small disc is one cent
PC=.62;TILT=math.radians(68)
def well(i):return ((i%5-2)*PC,(2-i//5)*PC)
def chipmat(kind):
    if kind=='cu':return metal('cu',(.82,.27,.10),(.30,.42))
    if kind=='co':return lacq('chipc',(.95,.085,.045),.2)
    m=metal('ic',(.80,.86,.95),(.28,.40));m.set(Emission_Color=(.45,.70,1.),Emission_Strength=.16);return m
def chip(par,mat,i,fn,a0=0,a1=TAU):
    q=np.array([0,.70,.75,.79,.84,.95,1.]);z=np.array([.085,.085,.085,.105,.105,.105,.090]);o=solid('chip',q*.262,z,np.array([0,0,0,0,0,0,.012]),(mat,)*3,a0,a1,96 if a1-a0>6 else 64,1);o.data.set_sharp_from_angle(angle=.5);kid(o,par);x,y=well(i);move(o,lambda t:(lambda d:dict(loc=(x+d[0],y+d[1],.02+d[2]),**({'rot':d[3]} if len(d)>3 else {})))(fn(t)));return o
def tray(slot=False):
    light((-.6,-9.5,6.6),(0,0,0),(8,5),190,WHT);T_=empty();T_.rotation_euler=(TILT,0,0);vi=lacq('tv');kid(box('tray',(3.62,3.62,.30),(0,0,-.16),vi,.10,4),T_);tr=torus('w',.285,.022,(0,0,0),metal('wm',(.42,.44,.55),(.2,.3)),(0,0,0),48,8);w=merge('wells',tr,[Matrix.Translation((*well(i),0)) for i in range(25)],metal('wm2',(.42,.44,.55),(.2,.3)));bpy.data.objects.remove(tr);kid(w,T_)
    if slot:
        kid(box('bank',(3.62,.62,1.5),(0,2.42,.35),vi,.10,4),T_);kid(box('lip',(3.0,.06,.07),(0,2.085,.62),emit('lip',(.55,.78,1.),2.2),.02),T_);kid(box('hole',(2.9,.03,.34),(0,2.108,.40),emit('hole',(.02,.03,.08),1.),0),T_)
    return T_
def drop(t,t0,d=.50):
    """a cent is pushed up out of its well, a little too high, and settles: no jump into the picture, so nothing tears in between"""
    return (0,0,-.16+.42*sm(t,t0,t0+d*.55)-.26*sm(t,t0+d*.50,t0+d))
off=(0,0,60.)
CST=14.53;FC=TAU*.53
def traycam(k,a,b):drift(k,a,b,50)
def S11():
    room(1.,1.);floor(-2.4);T_=tray();cu=chipmat('cu');t0,t1=w_('l11b','quarter')-.1,w_('l11b','14.5¢')+.75;g=lambda i:t0+(t1-t0)*i/14.
    for i in range(14):chip(T_,cu,i,lambda t,i=i:drop(t,g(i)))
    chip(T_,cu,14,lambda t:drop(t,g(14)),math.pi/2-FC,math.pi/2)
    c=coin('big','struck',n=170,na=952);b=B['S11'];s1=t0+.25;kid(c,T_);move(c,lambda t:(lambda u:dict(loc=(0,-.1+.3*u+3.9*u*u,.95+.9*u),rot=(-.10+.25*u,.12*math.sin((t-b)*1.1),.20*(t-b)),scale=(1.28,)*3))(sm5(t,s1-.75,s1+.55)))
    traycam('S11',(-1.0,-11.6,2.0,0,0,.28),(.55,-11.0,2.3,0,0,.28));P('t',(0,0,.1),T_)
def S12():
    room(1.,1.);floor(-2.4);T_=tray();cu,ic=chipmat('cu'),chipmat('ic');z=lambda t:(0,0,0)
    for i in range(14):chip(T_,cu,i,z)
    chip(T_,cu,14,z,math.pi/2-FC,math.pi/2);g=lambda i:PAY+.05*(i-14)
    for i in range(14,25):chip(T_,ic,i,lambda t,i=i:drop(t,g(i)),*((math.pi/2,math.pi/2+TAU-FC) if i==14 else (0,TAU)))
    traycam('S12',(2.6,-11.0,2.6,0,0,.28),(1.2,-10.6,2.5,0,0,.28));P('ex',(*well(18),.15),T_)
def S13():
    room(1.,1.);floor(-2.4);T_=tray(True);cu,ic=chipmat('cu'),chipmat('ic');z=lambda t:(0,0,0);LU_=w_('l13','10¢')-.15
    for i in range(14):chip(T_,cu,i,z)
    chip(T_,cu,14,z,math.pi/2-FC,math.pi/2)
    for i in range(14,25):
        x,y=well(i);r=(i//5);k=(24-i) if 0 else (i-14)
        def f(t,x=x,y=y,k=k):
            a=.42*sm(t,LU_+.03*k,LU_+.5+.03*k);t0=GO+.085*k;u=sm(t,t0,t0+.95);return ((-x*.12)*u,(2.46-y)*u,a+.10*math.sin(math.pi*u))
        chip(T_,ic,i,f,*((math.pi/2,math.pi/2+TAU-FC) if i==14 else (0,TAU)))
    traycam('S13',(-2.2,-12.4,2.7,0,0,.62),(-.6,-11.9,2.5,0,0,.66));P('ex',(*well(21),.5),T_);P('slot',(-1.2,2.10,.62),T_)
def S14():
    room(1.,1.05);floor(-2.4);T_=tray();cu,co,ic=chipmat('cu'),metal('cl',(.82,.27,.10),(.30,.42)),chipmat('ic');warmup(co,(1.,.06,.03),lambda t:.85*sm(t,LOST-.25,LOST+.10));t0=s_('l14a')+.15;t1=w_('l14a','13¢')+.3;g=lambda i:t0+(t1-t0)*i/13.
    for i in range(14):
        k=i-5;f0_=lambda t,i=i:drop(t,g(i))
        def f(t,i=i,k=k,f0_=f0_):
            if i<5 or t<LOST:return f0_(t)
            s=min(2.2,max(0,t-LOST-.05*k));return (0,-1.15*s*s-.3*sm(s,0,.4),.9*sm(s,0,.45))
        chip(T_,cu if i<5 else co,i,f,*((math.pi/2-TAU*.31,math.pi/2) if i==13 else (0,TAU)))
    traycam('S14',(1.9,-11.4,2.5,0,0,.28),(-.4,-10.8,2.2,0,0,.28));P('five',(*well(0),.15),T_)
# 15 steel inside
STL=(.34,.40,.56)
def casand():return sand('ca',((0.,NIK),(.055,NIK),(.065,COP),(.125,COP),(.135,STL),(.865,STL),(.875,COP),(.935,COP),(.945,NIK)),.34,.10,.5)
def S15():
    room(1.05,.35);floor(-1.25);s=casand();g=empty(lambda t:dict(loc=(0,0,.15),rot=(.62,0,.28+.16*(t-B['S15']))));c=coin('c','struck',n=170,na=800,a0=math.radians(-48),a1=math.radians(218),mats=(metal('nk',(.70,.72,.77)),s,s),TH=.30);kid(c,g)
    c2=coin('c2','struck',n=50,na=300,mats=(metal('nk2',(.70,.72,.77)),s,s));R=random.Random(8);heap('row',c2,[Matrix.Translation((R.uniform(-3.4,3.4),2.4+.55*i,-1.22+.02*(i%3)))@Matrix.Rotation(R.uniform(0,6),4,'Z') for i in range(13)],(metal('nk3',(.70,.72,.77)),s,s));bpy.data.objects.remove(c2)
    drift('S15',(-.8,-6.2,2.3,0,0,.02),(.7,-5.7,1.9,0,0,.02),50);P('core',(.52*math.cos(math.radians(218)),.52*math.sin(math.radians(218)),.15),c);P('skin',(.80*math.cos(math.radians(-48)),.80*math.sin(math.radians(-48)),.285),c)
# 16 the magnet trick
def magnet(fn):
    e=empty(fn);co=lacq('mg',COR,.16);ms=metal('mt',(.60,.62,.68),(.10,.22));kid(torus('m',.52,.20,(0,0,1.05),co,(math.pi/2,0,0),72,24,math.pi),e)
    for s in(-1,1):kid(cyl('leg',.20,.62,(s*.52,0,.43),co,.0,48),e);kid(cyl('tip',.20,.43,(s*.52,0,0),ms,.02,48),e)
    return e
def S16():
    room(1.05,1.);fz=-.9;floor(fz);b,e=B['S16'],E['S16'];X=1.02;S_=.78;dn=GRAB-.10;lift=lambda t:1.15*sm(t,GRAB+.35,GRAB+1.7);mz=lambda t,tp:fz+tp+1.9*(1-sm(t,b-.5,dn))+lift(t)
    s=casand();ca=coin('ca','struck',n=150,na=952,mats=(metal('nk',(.70,.72,.77)),s,s));us=coin('us','struck',n=150,na=952);tch=TH*S_
    magnet(lambda t:dict(loc=(-X,0,mz(t,.42))));magnet(lambda t:dict(loc=(X,0,mz(t,tch+.05))))
    jump=lambda t:sm(t,GRAB,GRAB+.13);zc=lambda t:fz+jump(t)*(.42-tch-.03)+lift(t);move(ca,lambda t:dict(loc=(-X,0,zc(t)+.01),rot=(.0,0,.3),scale=(S_,)*3));us.location=(X,0,fz+.01);us.scale=(S_,)*3;us.rotation_euler=(0,0,-.2)
    drift('S16',(.5,-10.6,2.4,0,0,-.22),(-.3,-9.9,1.8,0,0,-.10),50);P('ca',(0,-1.0,.05),ca);P('us',(0,-1.0,.05),us)
def fz_mag(t):return -.9+.42+1.9*(1-sm(t,B['S16']-.5,GRAB-.10))+1.15*sm(t,GRAB+.35,GRAB+1.7)
# 17 the slice
def S17():
    room(1.05,1.1);floor(-1.75);w3=TAU*3/25;am=math.radians(-62);b=B['S17'];T_=empty(lambda t:dict(loc=(0,0,.12),rot=(1.22,0,.05*math.sin((t-b)*.8))));mt=coinmats();kid(coin('rest','struck',n=170,na=900,a0=am+w3/2,a1=am-w3/2+TAU,mats=mt),T_);f=kid(coin('fee','struck',n=170,na=140,a0=am-w3/2,a1=am+w3/2,mats=mt),T_)
    d=lambda t:.95*sm5(t,BITE,BITE+1.0)-.95*sm5(t,BACK_,BACK_+.75);move(f,lambda t:dict(loc=(d(t)*math.cos(am),d(t)*math.sin(am),.10*d(t))))
    co=lacq('mc',COR,.2);kid(box('mach',(1.9,.95,1.0),(.78,-2.12,.0),lacq('mv'),.10,4),T_);kid(box('slit',(1.15,.06,.34),(.76,-1.635,.10),emit('sl',(1.,.16,.06),1.6),.02),T_);kid(box('mtop',(1.9,.10,1.0),(.78,-1.66,-.12),co,.03),T_)
    c2=coin('c2','struck',n=50,na=300);R=random.Random(12);heap('heap',c2,[Matrix.Translation((R.uniform(-4,4),R.uniform(1.6,6.5),-1.7+R.uniform(0,.5)))@Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Rotation(R.uniform(-.5,.5),4,'X') for i in range(70)],coinmats());bpy.data.objects.remove(c2)
    drift('S17',(-.9,-8.9,1.35,.05,0,-.62),(.5,-8.3,1.1,.05,0,-.60),50);P('fee',(.72*math.cos(am),.72*math.sin(am),TH),f)
# 18 the towers
TW=[(-1.25,7.,8.2),(1.7,15.,8.6),(-2.5,27.,9.4),(3.2,44.,10.),(-4.6,70.,11.5)]
TOPS=[(x,y-.45,h-1.1) for x,y,h in TW]
def tower(x,y,h,m,co,w=.62):
    V=[];beam=lambda p,q,r:tube('b',[p,tuple((a+b)/2 for a,b in zip(p,q)),q],r,m,8);W_=lambda z:w*(1-.80*z/h);n=9;zs=[h*(1-(1-i/n)**1.15) for i in range(n+1)]
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):beam((x+sx*w,y+sy*w,-2.2),(x+sx*W_(h),y+sy*W_(h),h),.050)
    for i in range(n):
        a,b=W_(zs[i]),W_(zs[i+1])
        for s in(-1,1):beam((x-s*a,y-a,zs[i]),(x+s*b,y-b,zs[i+1]),.026)
        beam((x-b,y-b,zs[i+1]),(x+b,y-b,zs[i+1]),.026);beam((x-b,y-b,zs[i+1]),(x-b,y+b,zs[i+1]),.026);beam((x-a,y-a,zs[i]),(x-b,y+b,zs[i+1]),.024)
    d=cyl('dish',.50,.26,(x,y-.30,h-1.1),metal('di',(.75,.78,.86),(.3,.45)),.05,48,(math.pi/2,0,0));cyl('dish2',.40,.03,(x,y-.57,h-1.1),co,.01,48,(math.pi/2,0,0));cyl('mast',.03,1.3,(x,y,h),m,0,12);cyl('bea',.07,.12,(x,y,h+1.25),emit('be',(1.,.12,.06),5.),.02,16)
def S18():
    world('studio',.30,(.34,.085,.060),(.012,.010,.060),(.80,.82,1.25));m=metal('tw',(.55,.57,.68),(.3,.45));co=lacq('tc',COR,.3);[tower(*q,m,co) for q in TW];box('ground',(300,300,.2),(0,120,-2.3),paint('gr',(.010,.008,.028),.8),0)
    R=random.Random(3);hl=lacq('hill',(.014,.010,.040),.6)
    for i in range(9):x=-60+15*i;o=cyl('hill',13+R.uniform(-3,4),3.2+R.uniform(0,2.6),(x,105+R.uniform(-8,8),-2.4),hl,0,48,r2=1.5)
    light((-9,-6,9),(0,12,5),(6,6),1500,ICE);light((14,26,9),(0,14,6),(6,8),3000,CORL);light((-12,24,8),(0,20,6),(5,8),1700,VIOL)
    drift('S18',(-.3,-7.6,2.4,.1,10.,5.55),(.35,-5.4,3.3,.15,12.,6.1),36);P('t0',TOPS[0]);P('t1',TOPS[1])
