"""Every shot: when it plays, what stands in it, where the camera is."""
from parts import *
FR=TL['frames'];END=FR/30
CUTS=[('S1a',0.),('S1b',2.05),('S2',s_('l2')-.12),('S3',s_('l3a')-.12),('S4',s_('l4a')-.15),('S5',s_('l4b')-.15),('S6',s_('l5a')-.15),('S7',s_('l6')-.15),('S8',w_('l6','bank',1)-.22),('S9',s_('l7a')-.15),('S10',s_('l8a')-.15),('S11',s_('l8b')-.12),('S12',s_('l9a')-.15),('S13',s_('l10')-.15),('S14',s_('l11')-.15),('S15',s_('l12')-.15),('S16',s_('l13')-.15),('S17',s_('l14a')-.15),('S18',s_('l15')-.15),('S19',s_('l16')-.15),('S20',s_('l17a')-.15),('S21',s_('l17b')-.12),('S22',s_('l18')-.15),('S23',s_('l19')-.15),('S24',s_('l20')-.18)]
fr=lambda t:int(round(t*30));IDS=[k for k,_ in CUTS];SHOT={k:(fr(t),fr(CUTS[i+1][1]) if i+1<len(CUTS) else FR) for i,(k,t) in enumerate(CUTS)};B={k:a/30 for k,(a,b) in SHOT.items()};E={k:b/30 for k,(a,b) in SHOT.items()}
XF=dict(S1b=4,S9=4,S24=4)               # soft joins: half length in frames; everything else is a straight cut
NOPIC=();BACK={};LOOP=()
STEP=dict(S1a=2,S1b=1,S2=4,S3=5,S4=4,S5=6,S6=4,S7=2,S8=6,S9=2,S10=3,S11=3,S12=4,S13=7,S14=7,S15=4,S16=3,S17=8,S18=5,S19=5,S20=7,S21=7,S22=7,S23=5,S24=5)
# ---------------- moments
STOP=w_('l2','none')+.02                                   # every drum locks
R0T,R1T=w_('l8a','rolls')-.12,w_('l9a','moment',0)+.10      # six steps of ten thousand
def steps(t,n=6):
    p=min(1,max(0,(t-R0T)/(R1T-R0T)))*n;i=min(n-1,int(p));return i+sm5(p-i,.10,.95)
qa=lambda t:8354-steps(t);qb=lambda t:5120+steps(t)
SEND=w_('l5b','wire')+.06;HIT=w_('l20','stamps')+.02;CLK=w_('l16','undo')-.28
DOT=.118;MORSE=[];_x=s_('l4b')+.12
for ch in('..-.','.','-..'):
    for q in ch:n_=1 if q=='.' else 3;MORSE.append((_x,_x+n_*DOT));_x+=(n_+1)*DOT
    _x+=2*DOT
def keydown(t):return max([sm(t,a-.035,a+.01)*(1-sm(t,b-.01,b+.045)) for a,b in MORSE]+[0.])
DROP=[s_('l13')+.10+k*(w_('l13','more')+.35-s_('l13')-.10)/6 for k in range(7)]
def dense(k):
    """stretches in which things move by themselves"""
    return dict(S2=[(B['S2'],STOP+.14)],S5=[(a-.07,b+.07) for a,b in MORSE],S19=[(CLK-.45,CLK+.45)],S24=[(HIT-.20,HIT+.16)],S6=[(SEND-.07,SEND+.9)],S16=[(B['S16'],DROP[6]+.20)]).get(k,())
DN=dict(S5=2,S19=2,S24=1,S2=2,S6=2,S16=1)
def keys(k):
    a,b=SHOT[k];i=IDS.index(k);a-=XF.get(k,0);b+=XF.get(IDS[i+1],0) if i+1<len(IDS) else 0;n=STEP.get(k,4);F=set(range(a,b,n))|{b-1}
    for t0,t1 in dense(k):F|=set(range(max(a,fr(t0)),min(b,fr(t1)+1),DN.get(k,1)))
    F=sorted(F);F=F if len(F)>1 else [F[0]-1]+F;return [f/30 for f in F]
def ku(t,*P_):
    if t<=P_[0][0]:return P_[0][1]
    for (a,x),(b,y) in zip(P_,P_[1:]):
        if t<=b:return lerp(x,y,sm(t,a,b))
    return P_[-1][1]
def cam(path,lens=40,roll=0):
    """path = list for ku() with (x,y,z,tx,ty,tz) or a function of t"""
    fn=path if callable(path) else (lambda t:ku(t,*path));return camera(lambda t:(fn(t)[:3],fn(t)[3:6],roll(t) if callable(roll) else roll),lens)
def drift(k,a,b,lens=40,roll=0):
    """one slow move over the whole shot, never fully still at the cut"""
    t0,t1=B[k]-.6,E[k]+.6;return cam(lambda t:lerp(a,b,(lambda u:u+.5*(sm(u,0,1)-u))((t-t0)/(t1-t0))),lens,roll)
# ================================================= the machine: two counters, geared together
ZA,ZB=1.52,-1.52
def machine(fast=None,plates=True,stop=False,hallon=True,lamp=3.2,cover=False):
    en=enamel('en');br=brass('br');nk=nickel('nk');ms=dict(br=br,nk=nk);A=empty();A.location=(0,0,ZA);Bb=empty();Bb.location=(0,0,ZB)
    if fast:
        f1={i:s for i,s in enumerate(fast)};X,(a,b)=counter(A,(2,3,3),'83540000',fast=f1,enam=en,plate='your bank' if plates else None,mats=ms);counter(Bb,(2,3,3),'51200000',fast={i:(-s if not callable(s) else (lambda t,s=s:-s(t))) for i,s in f1.items()},enam=en,plate='their bank' if plates else None,mats=ms)
    else:X,(a,b)=counter(A,(2,3,3),'83540000',roll=qa,rollat=4,enam=en,plate='your bank',mats=ms);counter(Bb,(2,3,3),'51200000',roll=qb,rollat=4,enam=en,plate=None if cover else 'their bank',mats=ms)
    sp=(lambda t:fast[3](t) if fast and callable(fast[3]) else (t*3. if fast else steps(t)))
    for s in(-1,1):
        x=(a-.60) if s<0 else (b+.60)
        for z,d in((ZA,1),(ZB,-1)):
            w=wheel('gw',1.555,36,.22,br,nk);e=empty(lambda t,x=x,z=z,d=d:dict(loc=(x-.11,.0,z),rot=(d*(sp(t)*math.pi/5)+(0 if d>0 else math.pi/36),0,0)));kid(w,e)
        kid(cyl('ax',.16,.5,(x-.35,0,ZA),nk,.03,32,(0,math.pi/2,0)),None);cyl('ax',.16,.5,(x-.35,0,ZB),nk,.03,32,(0,math.pi/2,0))
    for z in(0,):box('mid',(b-a+.5,.9,.62),((a+b)/2,.15,z),en,.12,4);box('midt',(b-a+.3,.04,.05),((a+b)/2,-.32,z),br,.015,2)
    box('foot',(b-a+1.9,1.9,.75),((a+b)/2,.3,-3.05),en,.16,4);box('footb',(b-a+1.95,1.95,.07),((a+b)/2,.3,-2.72),br,.02,2);box('head',(b-a+1.2,1.5,.34),((a+b)/2,.3,3.02),en,.12,4);box('headb',(b-a+1.25,1.55,.06),((a+b)/2,.3,2.84),br,.02,2)
    for s in(-1,1):box('post',(.34,.5,6.),((a-1.02) if s<0 else (b+1.02),.75,0),en,.08,3)
    if cover:
        box('cov',(b-a+.1,.34,2.1),((a+b)/2,-1.02,ZB),en,.10,4)
        for z in(-.90,.90):box('covb',(b-a-.1,.05,.05),((a+b)/2,-1.20,ZB+z),br,.015,2)
    if hallon:hall(lamp=lamp)
    P('pa',(X[3],-1.02,ZA+.0));P('pb',(X[3],-1.02,ZB));P('pla',((a+b)/2,-.8,ZA+1.02));P('plb',((a+b)/2,-.8,ZB+1.02));P('gear',(b+.6,-1.0,0));return X,(a,b)
def keylights(k=1.,warm=1.):
    light((-5,-8,6),(0,0,0),(4,3),620*k,WARM);light((6,-6,-1),(0,0,0),(2,6),260*k,COOL);light((0,4,6),(0,0,1),(7,2),420*k*warm,(1.,.72,.40))
# 1 the iris
def openr(t):u=sm5(t,.02,1.45);return .55+2.75*u+.10*math.exp(-max(0,t-1.3)*6)*math.sin(max(0,t-1.3)*22)*(t>1.3)
def iris(r,y=-7.5,glow=lambda t:1.,RH=3.12,N=9):
    wl=enamel('wl',(.016,.030,.030),.26);nk=brushed('bl',(.36,.37,.37),(1,22,1),(.18,.34));br=brass('ib');S=28
    # wall with a round hole
    V=[];F=[]
    for i in range(128):a=2*math.pi*i/128;c,s=math.cos(a),math.sin(a);V+=[(RH*c,0,RH*s),(RH*c,.5,RH*s),(9.5*c,0,9.5*s)]
    for i in range(128):j=(i+1)%128;F+=[(3*i,3*i+2,3*j+2,3*j),(3*i,3*j,3*j+1,3*i+1)]
    w=obj('wall',V,F,wl,False);w.location=(0,y,0)
    torus('rim',RH+.16,.17,(0,y-.05,0),br,(math.pi/2,0,0),128,16);torus('rim2',RH+1.02,.07,(0,y-.02,0),br,(math.pi/2,0,0),128,10)
    lr=live('ring',REDL,lambda t:7.*glow(t));torus('red',RH+.52,.055,(0,y-.05,0),lr,(math.pi/2,0,0),128,10)
    b=cyl('bolt',.13,.14,(0,0,0),br,.03,6);merge('bolts',b,[Matrix.Translation(((RH+.80)*math.cos(a),y+.02,(RH+.80)*math.sin(a)))@Matrix.Rotation(math.pi/2,4,'X') for a in [2*math.pi*(i+.5)/18 for i in range(18)]],br);bpy.data.objects.remove(b)
    l=bpy.data.lights.new('rl','POINT');l.energy=120;l.color=REDL;l.shadow_soft_size=1.5;o=bpy.data.objects.new('rl',l);bpy.context.collection.objects.link(o);o.location=(0,y-2.4,0);o.visible_camera=False
    for i in range(N):
        e=empty(lambda t,i=i:dict(loc=(0,y+.62,0),rot=(0,2*math.pi*i/N+.42*(r(t)-.5),0)));p=empty(lambda t:dict(loc=(0,0,r(t))),e)
        q=box('blade',(7.4,.045,4.2),(1.1,0,2.1),nk,.012,1,(0,0,math.radians(2.6)));kid(q,p);g=box('bev',(7.4,.06,.05),(1.1,0,.03),br,.012,1,(0,0,math.radians(2.6)));kid(g,p)
SPD=(.35,.9,1.5,2.1,3.,3.,3.,3.)
def spd(stop):
    def f(s,d):return lambda t:s*min(t,stop)+(1-sm(t,stop,stop+.05))*0 if 1 else 0
    return [f(s,i) for i,s in enumerate(SPD)]
def S1a():
    world('studio',.10,(.002,.003,.003));machine(SPD,lamp=5.);keylights(2.1,1.6);light((0,-9.2,0),(0,0,0),(5,5),330,WARM);iris(openr,glow=lambda t:.75+.25*math.cos(t*2*math.pi*1.35));light((-6,-19,7),(0,-7,0),(4,3),240,COOL)
    cam([(-.9,(.5,-23.5,-.3,0,0,0)),(2.4,(0,-18.2,0,0,0,0))],40,lambda t:5*(1-sm(t,-.5,2.2)))
def S1b():
    a,b=B['S1b'],E['S1b'];world('studio',.24,(.002,.004,.004));machine(SPD,plates=False,lamp=4.);keylights(1.5,1.2);cam([(a-.5,(-3.1,-4.8,2.1,.5,-.2,1.75)),(b+.7,(.9,-5.3,1.9,.6,-.2,1.70))],36,lambda t:-5)
def S2():
    a,b=B['S2'],E['S2'];world('studio',.16,(.002,.004,.004));e=w_('l2','none');sp=[(lambda t,s=s,e=e,d=d:(s*(min(t,STOP)-STOP))) for d,s in enumerate((.35,.9,1.5,2.,2.,2.,2.,2.))];machine(sp,lamp=3.);keylights(1.3);drift('S2',(0,-16.2,1.2,0,0,-.1),(0,-14.6,.6,0,0,-.1),36)
# 3 twelve cabinets
def S3():
    a,b=B['S3'],E['S3'];world('studio',.20,(.002,.005,.005));en=enamel('en');br=brass('br');iv=drumskin('iv',strip());fl=polished('fl',(.012,.040,.036));box('fl',(60,60,.2),(0,0,-.1),fl,0);R_=4.6
    M1=[Matrix.Rotation(2*math.pi*k/12,4,'Z')@Matrix.Translation((0,-R_,0)) for k in range(12)];par=[box('c1',(1.25,1.1,2.2),(0,0,1.1),en,.14,4),box('c2',(1.45,1.3,.28),(0,0,.14),en,.06,2)];tr=[box('t1',(1.28,1.13,.06),(0,0,1.55),br,.02,1),box('t2',(1.28,1.13,.06),(0,0,.82),br,.02,1),cyl('t3',.34,.10,(0,0,2.2),br,.03,32)]
    for o in par:merge('m',o,[m@Matrix.Translation(o.location) for m in M1],en);bpy.data.objects.remove(o)
    for o in tr:merge('m',o,[m@Matrix.Translation(o.location) for m in M1],br);bpy.data.objects.remove(o)
    for k,m in enumerate(M1):
        for s in(-1,1):
            for j in range(3):
                d=drummesh('d',.30,iv,br,60);S_=Matrix.Rotation(0 if s<0 else math.pi,4,'Z')@Matrix.Translation(((j-1)*.33,-.32,1.18))@Matrix.Rotation(-((k*7+j*3)%10)*math.pi/5,4,'X')@Matrix.Diagonal((1,.34,.34,1));d.matrix_world=m@S_
        t0=s_('l3b')-.05+k*.085;lv=live('lp%d'%k,AMB,lambda t,t0=t0:.25+11*sm(t,t0,t0+.12));g=cyl('g',.22,.34,(0,0,0),lv,.1,24,bseg=3);g.matrix_world=m@Matrix.Translation((0,0,2.3))
        ln=live('ln%d'%k,AMB,lambda t,t0=t0:.05+5*sm(t,t0+.05,t0+.3));q=box('ln',(.05,2.3,.02),(0,0,0),ln,0);q.matrix_world=m@Matrix.Translation((0,2.,.015))
    cyl('hub',1.35,.34,(0,0,0),br,.05,96);cyl('hub2',1.12,.42,(0,0,0),en,.05,96);e=empty(lambda t:dict(loc=(0,0,.62),rot=(0,0,.5+.5*t)));capsule(e,1.5,fn=lambda t:1+8*sm(t,s_('l3b')+.9,s_('l3b')+1.3))
    light((-6,-7,9),(0,0,0),(4,4),900,WARM);light((7,5,8),(0,0,0),(3,5),620,COOL);P('hub',(0,0,.8));P('cab',(0,-R_,2.3))
    drift('S3',(-3.4,-15.2,11.4,0,0,.75),(.8,-14.2,10.2,0,0,.75),38)
# 4 gold and paper on a cart
def notepic():
    def d(c,w,h):
        g=C.LinearGradient(0,0,w,h);g.add_color_stop_rgb(0,.66,.74,.62);g.add_color_stop_rgb(1,.56,.66,.56);c.set_source(g);c.paint();c.set_source_rgba(.10,.24,.18,.9);c.set_line_width(14);c.rectangle(34,34,w-68,h-68);c.stroke()
        for k in range(14):c.new_path();c.arc(w*.5,h*.5,60+k*24,0,7);c.set_line_width(3);c.set_source_rgba(.10,.26,.20,.25);c.stroke()
        text(c,'SPECIMEN',w/2,h/2+46,150,'rd',(.08,.20,.15,1),.5)
    return tex('note',1200,520,d)
def S4():
    a,b=B['S4'],E['S4'];world('night',.10,(.004,.003,.002),(.010,.006,.003),rot=40);wd=walnut('wd',.9,1.5);ir=dark('ir',(.030,.030,.032),.34);gd=steel('gd',(1.,.62,.16),(.12,.26),None,5,.05);br=brass('br');gr=paint('gr',(.045,.034,.026),.75,2.2);bp_=panel('bn',notepic(),.015,.65);pp=paint('pp',(.60,.63,.50),.7,30);bd=paint('bd',(.62,.30,.10),.5)
    f=box('gr',(50,30,.2),(0,4,-.1),gr,0);R_=random.Random(4);wb=paint('wb',(.085,.050,.034),.7,3.5);br1=box('bk',(1.15,.5,.50),(0,0,0),wb,.05,2);merge('wall',br1,[Matrix.Translation(((i+.5*(j%2))*1.24-15,5.2+R_.uniform(-.03,.03),j*.58+.3)) for i in range(25) for j in range(15)],wb);bpy.data.objects.remove(br1)
    for y in(-1.15,1.15):box('rail',(50,.12,.18),(0,y,.09),steel('rs',(.42,.42,.43),(.2,.35)),.03,2)
    sl=box('sl',(.5,3.6,.10),(0,0,0),wd,.03);merge('sls',sl,[Matrix.Translation((i*1.3-16,0,.02)) for i in range(26)],wd);bpy.data.objects.remove(sl)
    v=.55;e=empty(lambda t:dict(loc=(v*(t-(a+b)/2)-.22,0,0)));K=lambda o:kid(o,e)
    for s in(-1,1):
        for y in(-1.15,1.15):q=wheel('w',.55,48,.14,ir,br,8);h=empty(lambda t,s=s,y=y:dict(loc=(s*1.35,y,.72),rot=(0,0,math.pi/2)),e);g=empty(lambda t:dict(rot=(-v*(t-a)/.55,0,0)),h);kid(q,g);q2=torus('rim',.52,.075,(0,0,0),ir,(0,0,0),64,12);q2.data.transform(Matrix.Rotation(math.pi/2,4,'Y'));q2.data.transform(Matrix.Translation((.07,0,0)));kid(q2,g)
    K(box('bed',(4.5,2.1,.20),(0,0,1.28),wd,.04));
    for z in(1.62,2.02):K(box('sd',(4.5,.10,.34),(0,-1.05,z),wd,.03));K(box('sd',(4.5,.10,.34),(0,1.05,z),wd,.03))
    for x in(-2.25,2.25):
        for z in(1.62,2.02):K(box('sd',(.10,2.1,.34),(x,0,z),wd,.03))
    for x in(-2.1,2.1):K(box('ir',(.16,.05,.95),(x,-1.12,1.8),ir,.015))
    bar=box('bar',(1.15,.48,.30),(0,0,0),gd,.045,3,top=.84);T=[]
    for z in range(4):
        for i in range(2):
            for j in range(3-(z>2)):T.append(Matrix.Translation((-1.45+i*1.2+(.05*(z%2)),-.58+j*.56+(.28 if z>2 else 0),1.55+z*.31)))
    K(merge('bars',bar,T,gd));bpy.data.objects.remove(bar)
    for i in range(3):
        for j in range(4+(i==1)):
            x,y,z=.98+.06*(j%2),-.62+i*.62,1.52+j*.29;r=R_.uniform(-.06,.06);m=Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')
            for o in(box('p',(1.25,.54,.26),(0,0,0),pp,.02,2),quad('n',1.25,.54,(0,0,.132),(0,0,0),bp_),box('bd',(.20,.56,.275),(0,0,0),bd,.015)):o.matrix_world=m@o.matrix_world if 0 else m@Matrix.Translation(o.location);K(o)
    lg=live('lg',(1.,.50,.14),lambda t:16+2.5*math.sin(t*13)+1.5*math.sin(t*23));g=cyl('lg',.10,.30,(2.0,-.8,2.75),lg,.05,24,bseg=3);K(g);K(cyl('lt',.20,.10,(2.0,-.8,3.12),br,.03,24));K(cyl('lb',.20,.12,(2.0,-.8,2.60),br,.03,24));K(torus('lh',.16,.02,(2.0,-.8,3.34),br,(math.pi/2,0,0),32,8))
    for k in range(4):x,y=.17*math.cos(k*math.pi/2+.7),.17*math.sin(k*math.pi/2+.7);K(cyl('lp',.014,.5,(2.0+x,-.8+y,2.66),br,0,8))
    l=bpy.data.lights.new('l','POINT');l.energy=330;l.color=(1.,.56,.22);l.shadow_soft_size=.15;o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=(1.7,-1.5,3.3);K(o);o.visible_camera=False
    light((-3,-11,8),(0,0,1.8),(7,5),1500,(1.,.72,.42));light((-.5,-1.5,8.5),(-.8,0,2.6),(5,3),420,(1.,.70,.36));light((4,4.4,6.5),(0,0,2),(5,1),260,COOL);P('gold',(-.9,-.6,2.7),e);P('notes',(1.0,-.6,2.75),e)
    drift('S4',(-3.0,-9.6,5.2,.0,0,1.45),(-1.0,-9.0,4.7,.0,0,1.50),40)
# 5 the telegraph key
def S5():
    a,b=B['S5'],E['S5'];world('studio',.16,(.003,.003,.003),(.008,.006,.004),rot=60);wd=walnut('wd',1.3,1.2);br=brass('br',BRS,(.10,.24));nk=nickel();bk=paint('bk',(.010,.009,.009),.12);tb=walnut('tb',.5,.55);box('tb',(40,40,.4),(0,0,-.7),tb,0);box('base',(5.6,2.5,.5),(0,0,-.25),wd,.10,4);box('plate',(4.6,1.3,.07),(0,0,.035),br,.02,2)
    for y in(-.42,.42):cyl('post',.15,.62,(.35,y,.07),br,.03,40);cyl('ps',.10,.34,(.35,y+(.28 if y>0 else -.28)-.17*(1 if y>0 else -1)*0,.60),nk,.02,32,(math.pi/2,0,0))
    cyl('an',.16,.26,(-1.15,0,.07),br,.03,40);cyl('an2',.07,.10,(-1.15,0,.33),nk,.02,24)
    e=empty(lambda t:dict(loc=(.35,0,.60),rot=(0,-math.radians(3.3)*keydown(t),0)));K=lambda o:kid(o,e);K(cyl('axle',.075,1.0,(0,.5,0),nk,.02,24,(math.pi/2,0,0)))
    K(box('lev',(4.1,.24,.15),(-.45,0,0),br,.05,4));K(cyl('ct',.065,.17,(-1.5,0,-.245+.07),nk,.015,24));K(cyl('ns',.06,.34,(-2.28,0,.02),br,.01,24));K(cyl('kn',.44,.13,(-2.28,0,.30),bk,.05,64));K(cyl('kn2',.30,.12,(-2.28,0,.42),bk,.05,64,r2=.22));K(cyl('sc',.10,.55,(1.25,0,-.30),nk,.02,24));K(cyl('sn',.19,.10,(1.25,0,.10),br,.02,40))
    sp=[( .0+.0,0)];tube('spring',[(1.0-.35+.10*math.cos(k*.7),.10*math.sin(k*.7),.08+k*.0065) for k in range(70)],.016,nk,8)
    for x,y in((2.25,-.75),(2.25,.75),(-2.1,.85)):cyl('tm',.16,.20,(x,y,.0),br,.03,32);cyl('tk',.20,.12,(x,y,.20),br,.03,24)
    lw=live('wire',AMB,lambda t:.10+14*keydown(t));tube('w1',[(2.25,-.75,.17),(2.9,-.9,.35),(4.2,-.5,.1),(7,1.2,-.25),(12,3,-.3)],.045,lw,12);tube('w2',[(2.25,.75,.17),(3.,1.0,.4),(4.6,1.7,.1),(8,3.2,-.3),(12,5,-.3)],.045,lw,12)
    sl=live('spk',(1.,.75,.40),lambda t:26*keydown(t));cyl('spk',.045,.03,(-1.15,0,.42),sl,0,16);l=bpy.data.lights.new('s','POINT');l.color=(1.,.70,.35);l.shadow_soft_size=.05;o=bpy.data.objects.new('s',l);bpy.context.collection.objects.link(o);o.location=(-1.15,-.22,.46);o.visible_camera=False;l.energy=16
    # paper tape: what was keyed comes out of the slot on the right, still wet
    v=1.15;L0=12.;W=2400
    def d(c,w,h):
        c.set_source_rgb(.90,.85,.72);c.paint()
        for t0,t1 in MORSE:x0,x1=(t0-a)*v/L0*w,(t1-a)*v/L0*w;c.rectangle(x0,h*.36,max(x1-x0,1),h*.28);c.set_source_rgba(.05,.05,.12,1);c.fill()
    f=tex('tape',W,160,d);t_=quad('tape',L0,.60,(0,0,0),(0,0,0),panel('tape',f,.02,.6));e2=empty(lambda t:dict(loc=(2.05+L0/2-v*(t-a),-1.95,-.485)));kid(t_,e2)
    box('rec',(3.2,.95,.62),(3.65,-1.95,-.22),wd,.08,3);box('rc2',(.10,.80,.20),(2.03,-1.95,-.40),br,.02,2)
    light((-4,-5,6),(0,0,0),(2.4,2),330,WARM);light((4,3,4),(0,0,.4),(4,1),190,COOL);light((-3,4,3),(-1,0,.3),(3,1),170,(1.,.66,.34));P('knob',(-2.28,0,.55),e);P('spark',(-1.15,0,.42));P('tape',(.3,-1.95,-.45))
    drift('S5',(-5.6,-8.6,4.9,-.25,-.55,.10),(-4.0,-9.4,4.4,-.20,-.55,.10),40)
# 6 / 22 the phone on the desk
def rbar(c,x,y,w,h,r):c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def scr_send(on):
    def d(c,w,h):
        c.set_source_rgb(.93,.95,.93);c.paint();c.rectangle(0,0,w,210);c.set_source_rgb(.02,.20,.17);c.fill();text(c,'Wire transfer',w/2,148,92,'rd',(1,.97,.9,1),.5);text(c,'To',80,360,56,'rr',(.3,.36,.35,1));text(c,'Closing company',80,450,84,'rd',(.04,.10,.09,1),0,840);text(c,'at a different bank',80,530,58,'rr',(.3,.36,.35,1));c.rectangle(80,590,w-160,4);c.set_source_rgba(0,0,0,.2);c.fill();text(c,'Amount',80,700,56,'rr',(.3,.36,.35,1));text(c,'$60,000',w/2,900,218,'rd',(.03,.10,.09,1),.5,850);text(c,'for a house',w/2,1010,64,'rr',(.3,.36,.35,1),.5)
        rbar(c,80,1180,w-160,230,115);c.set_source_rgb(*((1.,.55,.14) if on else (.02,.32,.26)));c.fill();text(c,'Sent' if on else 'Send',w/2,1332,118,'rd',(1,1,.97,1),.5);text(c,'our example',w/2,1560,58,'rr',(.3,.36,.35,1),.5)
    return tex('scr_send%d'%on,1000,1700,d)
def scr_call():
    def d(c,w,h):
        g=C.LinearGradient(0,0,0,h);g.add_color_stop_rgb(0,.01,.14,.12);g.add_color_stop_rgb(1,.005,.05,.05);c.set_source(g);c.paint();text(c,'Calling',w/2,300,84,'rr',(.75,.9,.85,1),.5);text(c,'your bank',w/2,450,170,'rd',(1,.98,.92,1),.5,860)
        for r,al in((300,.10),(235,.18),(170,1)):c.new_path();c.arc(w/2,860,r,0,7);c.set_source_rgba(.16,.80,.48,al);c.fill()
        c.save();c.translate(w/2,860);c.rotate(-.75);c.set_source_rgb(1,1,1);rbar(c,-92,-22,184,40,20);c.fill();rbar(c,-98,-20,58,74,18);c.fill();rbar(c,40,-20,58,74,18);c.fill();c.restore();text(c,'number on the back of your card',w/2,1290,62,'rr',(.85,.95,.9,1),.5,860);text(c,'our example',w/2,1560,58,'rr',(.55,.7,.66,1),.5)
    return tex('scr_call',1000,1700,d)
def phone(e,scr):
    bd=steel('pb',(.10,.11,.11),(.16,.28));o=box('ph',(2.16,3.62,.17),(0,0,0),bd,.07,4);kid(o,e);g=box('pg',(2.08,3.54,.02),(0,0,.083),paint('pgl',(.004,.005,.005),.05),.01,1);kid(g,e)
    for i,(f,fn) in enumerate(scr):q=quad('ps%d'%i,1.96,3.33,(0,0,.098+.002*i),(0,0,0),panel('ps%d'%i,f,0,.12,0,.5,fn));kid(q,e)
def desk():
    box('dk',(40,30,.4),(0,0,-.2),walnut('dk',.55,.9),0)
def house(par):
    wh=paint('wh',(.72,.70,.62),.6,8);rf=paint('rf',(.012,.10,.082),.45);wn=live('wn',WARM,lambda t:4.);K=lambda o:kid(o,par)
    K(box('h',(2.2,1.6,1.3),(0,0,.65),wh,.02));V=[(-1.3,-.98,1.28),(1.3,-.98,1.28),(1.3,.98,1.28),(-1.3,.98,1.28),(-1.3,0,2.25),(1.3,0,2.25)];K(obj('rf',V,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)],rf,False));K(box('ch',(.28,.28,.8),(.65,.25,2.0),wh,.02))
    for x in(-.65,.65):K(box('w',(.46,.04,.50),(x,-.80,.72),wn,.01));K(box('wb',(.03,.05,.50),(x,-.82,.72),wh,0));K(box('wb',(.46,.05,.03),(x,-.82,.72),wh,0))
    K(box('d',(.40,.05,.80),(0,-.80,.40),brass('db'),.01));K(box('bs',(3.1,2.5,.10),(0,0,.0),walnut('bs',2.,1.),.03))
def S6():
    a,b=B['S6'],E['S6'];world('studio',.22,(.004,.006,.006),(.010,.012,.011),rot=30);desk();e=empty(lambda t:dict(loc=(-.55,-1.0,.55),rot=(math.radians(24),0,math.radians(-9))));phone(e,[(scr_send(0),lambda t:.85),(scr_send(1),lambda t:.95)]);o=bpy.data.objects['ps1'];move(o,lambda t:dict(loc=(0,0,.100 if t>=SEND else .05)))
    h=empty(lambda t:dict(loc=(1.55,2.3,.05),rot=(0,0,math.radians(-24))));house(h);box('stand',(1.2,1.1,.5),(-.45,.1,.2),brass('st'),.06,3,(math.radians(24),0,math.radians(-9)))
    def fly(t):
        u=max(0,(t-SEND)/1.05);k=sm(t,SEND-.01,SEND+.12);y=u*u;return dict(loc=(-.45+.9*u,-2.2+1.0*u+2.5*y,.55+.55*u+4.6*y),rot=(0,-math.radians(20+50*min(1,u)),math.radians(60)),scale=(max(.001,k),)*3)
    c=empty(fly);capsule(c,1.15,glow=12.)
    l=light((-4,-3,6),(0,0,.5),(2.5,2),270,WARM);light((5,-2,4),(0,1,.5),(2,4),150,COOL);light((2,7,5),(0,1,1),(5,2),330,(1.,.72,.42));P('house',(1.65,2.1,2.2));P('btn',(0,-1.05,.12),e)
    cam([(a-.4,(-.9,-10.2,7.3,.25,.25,.35)),(b+.5,(.9,-9.2,6.4,.25,.45,.45))],42)
def S22():
    a,b=B['S22'],E['S22'];world('studio',.20,(.004,.006,.006),(.010,.012,.011),rot=200);desk();e=empty(lambda t:dict(loc=(0,0,.62),rot=(math.radians(30),0,math.radians(11))));phone(e,[(scr_call(),lambda t:.95+.25*math.sin(t*6.5))]);box('stand',(1.2,1.1,.6),(-.15,1.15,.25),brass('st'),.06,3,(math.radians(30),0,math.radians(11)))
    cu=steel('cu',(.80,.50,.17),(.14,.3));q=empty(lambda t:dict(loc=(-2.5,1.9,0)));kid(cyl('lb',.75,.14,(0,0,0),enamel('le'),.05,64),q);kid(cyl('ls',.07,3.0,(0,0,.1),cu,0,24),q);kid(cyl('lh',1.15,.95,(0,0,2.9),enamel('le2'),.03,64,(0,0,0),.5),q);lu=emit('lu',WARM,9.);kid(cyl('lu',.9,.03,(0,0,2.89),lu,0,48),q)
    light((-2.5,1.9,2.8),(-1.4,.4,0),(1.2,1.2),330,WARM);light((-3,-5,6),(0,0,.5),(3,2),200,WARM);light((5,-3,5),(0,0,.5),(2,4),200,COOL);light((1,6,5),(0,1,1),(5,2),260,(1.,.72,.42));P('scr',(0,.2,.12),e)
    drift('S22',(1.8,-6.9,5.3,-.08,.10,.62),(.5,-6.5,5.0,-.08,.10,.62),42)
# 7 the see-through bank
def S7():
    a,b=B['S7'],E['S7'];world('night',.12,(.002,.006,.007),(.006,.018,.020));br=brass('br');en=enamel('en',(.02,.13,.11));wd=walnut('wd',1.5,1.6);H=2.9;n=6;wl=paint('wl',(.50,.42,.29),.75,2.5);sb=paint('sb',(.10,.16,.14),.35)
    ed=emit('ed',(.30,1.,.70),1.6);TP=(n-1)*H
    for k in range(n):
        for s in(-1,1):box('fl',(3.05,3.4,.16),(s*2.02,0,k*H),sb,.03,2);box('e',(3.05,.03,.06),(s*2.02,-1.72,k*H),ed,0)
        box('fb',(1.0,2.0,.16),(0,.72,k*H),sb,.03,2)
    for s in(-1,1):box('sw',(.12,3.4,TP),(s*3.58,0,TP/2),en,.03,2)
    box('bw',(7.2,.12,TP),(0,1.70,TP/2),wl,0);R_=random.Random(9);lm=emit('lm',WARM,7.)
    for k in range(n-1):
        z0=k*H+.08
        for x in(-2.2,2.2):
            box('dsk',(1.5,.8,.08),(x,-.3,z0+.78),wd,.02);box('dl',(.08,.7,.76),(x-.62,-.3,z0+.38),br,0);box('dl',(.08,.7,.76),(x+.62,-.3,z0+.38),br,0);q=x+.3*R_.choice((-1,1));cyl('ls',.025,.42,(q,-.25,z0+.82),br,0,12);cyl('lp',.24,.18,(q,-.25,z0+1.14),en,.02,24,(0,0,0),.10)
            cyl('lq',.20,.05,(x,-.1,k*H+H-.16),lm,.01,24);box('cab',(.72,.42,1.5),(x*1.40,1.38,z0+.75),en,.05,2)
            for j in range(3):box('hd',(.22,.05,.04),(x*1.40,1.15,z0+.35+j*.45),br,0)
            l=bpy.data.lights.new('l','POINT');l.energy=62;l.color=WARM;l.shadow_soft_size=.25;o=bpy.data.objects.new('l',l);bpy.context.collection.objects.link(o);o.location=(x,-.35,k*H+H-.55);o.visible_camera=False
    [cyl('sh',.028,TP+10,(.47*math.cos(q),-.75+.47*math.sin(q),-9),br,0,10) for q in (.6,math.pi-.6,math.pi+.5,-.5)];rg=torus('rg',.47,.055,(0,0,0),br,(0,0,0),48,10);merge('rgs',rg,[Matrix.Translation((0,-.75,k*H*.5)) for k in range(-4,2*n-1)],br);bpy.data.objects.remove(rg)
    gr=paint('gr',(.040,.034,.026),.9,1.2)
    box('g1',(60,1.,9),(0,2.3,-4.58),gr,0)
    for s in(-1,1):box('g2',(24,6,9),(s*(12+3.66),0,-4.58),gr,0);box('pv',(24,6,.10),(s*(12+3.66),0,-.03),sb,.02)
    hz=lambda t:lerp((TP-1.6,),(-2.4,),(lambda u:u*.55+.45*u*u)(min(1,max(0,(t-a+.15)/(b-a+.15)))))[0];c=empty(lambda t:dict(loc=(0,-.75,hz(t)),rot=(0,math.pi/2,0)));capsule(c,1.45,glow=12.);P('cap',(0,0,0),c)
    light((-6,-10,12),(0,0,5),(4,4),420,COOL);light((7,-6,-1),(0,0,-1),(3,3),200,WARM)
    cam(lambda t:(lambda q,u:(-4.6+2.0*u,-13.2+.6*u,q*.86+2.6,0,0,q*.86+1.3))(hz(t),(t-a)/(b-a)),36)
# 8, 10, 11, 12 the counters
def S8():world('studio',.24,(.002,.004,.004));machine(cover=True);keylights(1.6);light((-1,-7,3),(0,0,1.5),(3,2),150,WARM);drift('S8',(-3.0,-9.0,2.9,-.05,0,1.10),(-1.0,-8.4,2.3,.0,0,1.20),36)
def S10():world('studio',.26,(.002,.004,.004));machine();keylights(1.6);light((-3,-6,3),(-.5,-1,1.5),(2,2),75,WARM);drift('S10',(1.7,-4.7,.60,-.35,-.6,1.50),(1.0,-4.4,.75,-.45,-.6,1.52),34,4)
def S11():world('studio',.26,(.002,.004,.004));machine();keylights(1.6);light((2,-6,1),(-.5,-1,-1.5),(2,2),90,WARM);drift('S11',(-2.6,-4.6,-.35,-.35,-.6,-1.52),(-1.8,-4.4,-.55,-.40,-.6,-1.52),34,-4)
def S12():
    a,b=B['S12'],E['S12'];world('studio',.20,(.002,.004,.004));machine();keylights(2.2);light((1,-14,4),(0,0,0),(5,4),500,WARM);cam([(a-.3,(5.8,-13.0,2.0,.15,0,.14)),(b+.6,(2.1,-15.2,.9,0,0,.10))],36)
# 9 the ride
def S9():
    a,b=B['S9'],E['S9'];world('studio',.10,(.002,.006,.006));br=brass('br',BRS,(.12,.24));v=7.5;L=v*(b-a)+60;cx=lambda y:1.3*math.sin(y*.045)+.6*math.sin(y*.11);cz=lambda y:.9*math.sin(y*.06+1.);cen=lambda y:(cx(y),y,cz(y))
    def tb(u,w):y=u*L-12;th=w*2*np.pi;return np.stack([1.3*np.sin(y*.045)+.6*np.sin(y*.11)+1.55*np.cos(th),y,.9*np.sin(y*.06+1.)+1.55*np.sin(th)],1)
    nk=nickel('rn',(.16,.30))
    for k in range(6):
        w=(k+.5)/6;grid('rail%d'%k,lambda u,v,w=w:tb(u,w)+.045*np.stack([np.cos(v*2*np.pi),0*v,np.sin(v*2*np.pi)],1),int(L*.8),9,nk)
    rg=torus('rg',1.60,.10,(0,0,0),br,(0,0,0),64,10);T=[]
    for k in range(int(L/2.5)):y=k*2.5-10;d=(Vector(cen(y+.1))-Vector(cen(y-.1))).normalized();T.append(Matrix.Translation(cen(y))@d.to_track_quat('Z','Y').to_matrix().to_4x4())
    merge('rgs',rg,T,br);bpy.data.objects.remove(rg);rl=emit('rl',(.16,.9,.62),3.2);r2=torus('r2',1.52,.022,(0,0,0),rl,(0,0,0),64,6);merge('r2s',r2,T[::2],rl);bpy.data.objects.remove(r2)
    for s,z in((-1,-1.),(1,-1.)):pass
    en=enamel('pe');pi=box('pi',(.7,.7,14),(0,0,0),en,.1,2);lp=cyl('lp',.2,.5,(0,0,0),en,.08,20);Q=[];G=[]
    for k in range(int(L/7)):
        y=k*7-6
        for s in(-1,1):Q.append(Matrix.Translation((s*6.5,y+3*(s>0),0)));G.append(Matrix.Translation((s*5.9,y+3*(s>0),1.5)))
    merge('pis',pi,Q,en);merge('lps',lp,G,emit('lpm',WARM,7.));bpy.data.objects.remove(pi);bpy.data.objects.remove(lp);box('flr',(60,L*1.5,.2),(0,L/2,-5.),polished('fl2'),0)
    yc=lambda t:v*(t-a)+4.6
    def cp(t):y=yc(t);d=Vector(cen(y+.3))-Vector(cen(y-.3));q=d.to_track_quat('X','Z').to_euler();c=cen(y);return dict(loc=(c[0],c[1],c[2]-.25),rot=(q[0],q[1],q[2]))
    c=empty(cp);capsule(c,2.1,glow=7.);P('cap',(0,0,0),c)
    l=bpy.data.lights.new('cl2','POINT');l.energy=34;l.color=AMB;l.shadow_soft_size=.3;o=bpy.data.objects.new('cl2',l);bpy.context.collection.objects.link(o);o.visible_camera=False;o.parent=c;o.location=(.0,0,.55)
    def g(t):y=yc(t)-4.9;p=cen(y);q=cen(y+6.5);return (p[0]+.25,p[1],p[2]+.55,q[0],q[1],q[2]-.05)
    cam(g,26,lambda t:3*math.sin((t-a)*1.1))
# 13 one second, eleven lamps
LAMP=[(2.02*math.sin(2*math.pi*k/11),-.17,2.02*math.cos(2*math.pi*k/11)) for k in range(11)]
def S13():
    a,b=B['S13'],E['S13'];world('studio',.24,(.003,.005,.005),rot=70);en=enamel('en',(.016,.12,.10));br=brass('br',BRS,(.10,.24));nk=nickel()
    def d(c,w,h):
        c.set_source_rgb(.018,.10,.085);c.paint();c.translate(w/2,h/2)
        for k in range(55):
            c.save();c.rotate(2*math.pi*k/55);q=k%5==0;c.rectangle(-(5 if q else 2.5),-(.47*w),(10 if q else 5),(64 if q else 34));c.set_source_rgb(.93,.88,.76);c.fill();c.restore()
        text(c,'1 second',0,-150,104,'rd',(.93,.88,.76,1),.5)
    f=tex('dial',1400,1400,d);q=disc('face',2.75,0,panel('face',f,.03,.55,0,.15),128);q.rotation_euler=(math.pi/2,0,0);q.location=(0,-.02,0)
    cyl('bz',2.95,.5,(0,.5,0),en,.05,128,(math.pi/2,0,0));torus('b1',2.84,.20,(0,-.06,0),br,(math.pi/2,0,0),160,20);torus('b2',1.50,.035,(0,-.03,0),br,(math.pi/2,0,0),128,10)
    dk=Mat('jw');dk.set(Base_Color=(.16,.075,.02),Roughness=.10,Coat_Weight=1.,Coat_Roughness=.03)
    for x,y,z in LAMP:cyl('j',.20,.13,(x,-.02,z),dk,.06,32,(math.pi/2,0,0),.15,3);torus('jr',.225,.045,(x,-.04,z),br,(math.pi/2,0,0),40,10)
    cyl('hb',.30,.30,(0,-.02,0),br,.06,64,(math.pi/2,0,0));cyl('hb2',.14,.10,(0,-.32,0),nk,.03,48,(math.pi/2,0,0));w=paint('wl',(.012,.050,.045),.85,2);box('wl',(30,.3,30),(0,1.0,0),w,0)
    bo=cyl('bo',.10,.10,(0,0,0),br,.02,6);merge('bos',bo,[Matrix.Translation((3.55*math.cos(x),.84,3.55*math.sin(x)))@Matrix.Rotation(math.pi/2,4,'X') for x in [2*math.pi*(k+.5)/8 for k in range(8)]],br);bpy.data.objects.remove(bo)
    light((-4,-6,5),(0,0,0),(3,2),420,WARM);light((5,-4,-2),(0,0,0),(2,5),170,COOL);light((0,-13,5),(0,0,0),(8,5),420,WARM)
    drift('S13',(2.7,-11.7,1.6,0,0,.28),(.9,-11.0,.8,0,0,.28),38)
# 14, 15 one coin and the tower. Real proportions: one coin = $18,000
CT=.17
def coinpic():
    def d(c,w,h):
        c.set_source_rgb(.5,.5,.5);c.paint();c.translate(w/2,h/2)
        for r,lw in((.455*w,14),(.40*w,8)):c.new_path();c.arc(0,0,r,0,7);c.set_line_width(lw);c.set_source_rgb(.95,.95,.95);c.stroke()
        for k in range(60):c.save();c.rotate(2*math.pi*k/60);c.new_path();c.arc(0,-.428*w,7,0,7);c.set_source_rgb(.9,.9,.9);c.fill();c.restore()
        text(c,'$18,000',0,30,205,'rd',(1,1,1,1),.5,.70*w);text(c,'our example coin',0,170,66,'rr',(.95,.95,.95,1),.5)
    return tex('coin',1024,1024,d)
def coinmesh(mat,seg=72,r=1.,th=CT):
    return revolve('coin',[(0,0),(r-.035,0),(r,.03),(r,th-.03),(r-.035,th),(0,th)],mat,seg)
def coinmat(name='cm',col=(1.,.66,.22),rough=(.12,.26)):
    m=steel(name,col,rough,None,6,.03);a=m.geo('Position') if 0 else None;v=m.co((1,1,1));x=m.n.new('ShaderNodeAttribute');x.attribute_name='rnd';k=m.ramp(x.outputs['Fac'],[(0,tuple(c*.55 for c in col)),(1,col)]);n=m.noise(6,5,.6,.2);m.set(Base_Color=m.mix(1.,k,m.ramp(n,[(.3,(.7,.7,.7)),(.65,(1,1,1))]),'MULTIPLY'));return m
def engraved(name='eg',col=(1.,.66,.22),pic=None):
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(pic or coinpic());i.image.colorspace_settings.name='Non-Color';i.extension='EXTEND';m.l.new(m.tc.outputs['UV'],i.inputs[0]);m.set(Base_Color=m.ramp(i.outputs[0],[(.5,tuple(c*(.62 if pic is None else .16) for c in col)),(.95,tuple(min(1,c*1.15) for c in col))]),Metallic=1.,Roughness=m.ramp(i.outputs[0],[(.5,.30),(.95,.14)]),Normal=m.bump(i.outputs[0],.55,.02));return m
def tower(x,y,n,seed=3,j=.03,mat=None,low=60):
    R_=random.Random(seed);m=mat or coinmat('tm');c=coinmesh(m,72);T=[Matrix.Translation((x+R_.uniform(-j,j),y+R_.uniform(-j,j),k*CT))@Matrix.Rotation(R_.uniform(0,6),4,'Z') for k in range(min(n,low))];merge('tw',c,T,m,True,seed);bpy.data.objects.remove(c)
    if n>low:c=coinmesh(m,28);merge('tw2',c,[Matrix.Translation((x+R_.uniform(-j,j),y+R_.uniform(-j,j),k*CT)) for k in range(low,n)],m,True,seed+1);bpy.data.objects.remove(c)
def coinset(k=1.):
    world('studio',.28,(.002,.005,.005),(.006,.016,.015),rot=20);box('fl',(400,400,.2),(0,0,-.1),polished('fl',(.012,.040,.036),(.26,.42)),0);m=coinmat('tm');tower(0,0,1,mat=m);disc('fc',.955,CT+.003,engraved());tower(4.3,6.2,2400,5,mat=m,low=700);sn=bpy.data.lights.new('sn','SUN');sn.energy=2.2;sn.angle=.35;sn.color=(1.,.80,.52);so=bpy.data.objects.new('sn',sn);bpy.context.collection.objects.link(so);so.rotation_euler=(math.radians(62),0,math.radians(-38))
    light((-5,-5,8),(0,0,0),(3,3),650*k,WARM);light((9,-1,10),(5,7,6),(3,8),900*k,(1.,.74,.42));light((-4,10,14),(5,7,10),(4,10),900*k,COOL);light((1,7,9),(0,0,0),(8,5),900*k,WARM);light((-10,-5,52),(4.3,6.2,52),(5,96),15000*k,(1.,.76,.44));light((16,-3,60),(4.3,6.2,60),(4,80),6000*k,COOL);P('coin',(0,-.5,CT));P('rim',(0.,-1.,CT*.5))
def S14():coinset();drift('S14',(-1.3,-4.4,2.4,.15,.15,.10),(-.6,-4.9,2.0,.30,.25,.22),40)
def S15():
    a,b=B['S15'],E['S15'];coinset();t1=w_('l12','one',1)+.75;cam(lambda t:(lambda u,v:(-1.5-.4*u,-9.+1.0*u,1.7-.5*u,1.55+1.55*u,3.+3.*u,1.35+15.5*u**1.35+1.0*v))(sm(t,a+.55,t1),(t-a)/(b-a)),30)
# 16 seven days against one year
def S16():
    a,b=B['S16'],E['S16'];world('studio',.26,(.003,.005,.005),rot=120);box('fl',(80,80,.2),(0,0,-.1),polished('fl',(.012,.040,.036)),0);br=brass('br',BRS,(.10,.22));en=enamel('en',(.02,.17,.14));H=.80;X0=-1.55
    cyl('gdp',1.18,30.861/4.593*H,(1.55,0,0),en,.06,128);torus('gr',1.18,.05,(1.55,0,30.861/4.593*H-.06),br,(0,0,0),96,10);cyl('bs',1.55,.12,(1.55,0,0),br,.03,96);cyl('bs',1.55,.12,(X0,0,0),br,.03,96)
    for k in range(7):
        r=revolve('rg',[(.38,.02),(1.14,.02),(1.18,.06),(1.18,H-.06),(1.14,H-.02),(.38,H-.02)],br,96,None,True);d=DROP[k];z=k*H+.02;move(r,lambda t,d=d,z=z:dict(loc=(X0,0,z+(0 if t>=d else 46*(d-t)**2+2*(d-t))+(.05*math.exp(-(t-d)*16)*abs(math.sin((t-d)*30)) if t>=d else 0)),rot=(0,0,0)))
    cyl('pole',.20,6.1,(X0,0,0),nickel(),.05,48);ln=live('ln',AMB,lambda t:.0+5*sm(t,DROP[6]-.02,DROP[6]+.15));q=torus('ln',1.24,.03,(X0,0,7*H),ln,(0,0,0),96,8);move(q,lambda t:dict(loc=(X0,0,7*H),scale=(1 if t>=DROP[6]-.03 else .1,)*3))
    light((-5,-8,9),(0,0,3),(4,4),900,WARM);light((7,-4,4),(0,0,3),(2,7),380,COOL);light((0,6,8),(0,0,4),(7,2),620,(1.,.74,.42));P('day',(X0,-1.18,5.9));P('year',(1.55,-1.18,4.4));P('top',(X0,-1.1,7*H));P('ytop',(1.55,-1.1,30.861/4.593*H))
    cam([(a-.3,(-1.9,-16.6,5.6,0,0,3.05)),(b+.5,(.9,-15.9,6.6,0,0,3.30))],36)
# 17 twenty-five against less than one
def S17():
    a,b=B['S17'],E['S17'];world('studio',.24,(.003,.005,.005),rot=200);box('fl',(80,80,.2),(0,0,-.1),polished('fl',(.012,.040,.036),(.28,.44)),0);m=coinmat('tm');c=coinmesh(m,72);R_=random.Random(8);X0=-1.45;merge('a',c,[Matrix.Translation((X0+R_.uniform(-.05,.05),R_.uniform(-.05,.05),k*CT))@Matrix.Rotation(R_.uniform(0,6),4,'Z') for k in range(25)],m);e=1.45
    o=coinmesh(coinmat('t1'),96);o.location=(e,-.1,0);bpy.data.objects.remove(c)
    s1=live('pad',MNT,lambda t:.15+3.2*sm(t,s_('l14b')-.1,s_('l14b')+.2));torus('rg',1.20,.035,(e,-.1,.02),s1,(0,0,0),96,8);s2=live('pad2',AMB,lambda t:4.*sm(t,w_('l14a','$25')-.35,w_('l14a','$25')-.1)*(1-.7*sm(t,s_('l14b')-.1,s_('l14b')+.2)));torus('rg',1.20,.035,(X0,0,.02),s2,(0,0,0),96,8)
    light((-5,-6,7),(0,0,1.5),(3,3),560,WARM);light((6,-3,4),(0,0,1),(2,5),260,COOL);light((0,6,6),(0,0,2),(6,2),460,(1.,.74,.42));light((1,-12,8),(0,0,1),(7,5),700,WARM);light((2,7,8),(1.4,0,0),(6,4),500,WARM);P('big',(X0,-1.,3.2));P('one',(e,-1.05,.12))
    cam([(a-.4,(-1.6,-13.0,5.0,0,0,1.86)),(b+.6,(.9,-12.6,4.3,0,0,1.82))],36)
# 18 Canada
LY=w_('l15','called')+.05
def S18():
    world('studio',.24,(.005,.003,.003));en=enamel('en',(.34,.020,.016));e=empty();e.location=(0,0,0);counter(e,(3,),'372',roll=lambda t:371+sm5(t,LY,LY+.55),rollat=0,roll0=LY-9,enam=en,plate='billion a day',sign='C$');light((-4,-6,5),(0,0,0),(3,2),330,WARM);light((5,-4,-1),(0,0,0),(2,5),150,COOL);light((0,4,5),(0,0,1),(6,2),300,(1.,.72,.40));en2=enamel('hen2',(.06,.010,.010),.3)
    for k in range(5):
        for s in(-1,1):box('rb',(.5,.5,12),(s*(3.6+k*.5),4+k*3.5,0),en2,.08,2);cyl('lm',.18,.3,(s*(3.2+k*.5),3.6+k*3.5,1.4),emit('lm',WARM,3.5),.08,20)
    box('fl',(50,50,.2),(0,10,-1.9),polished('fl',(.05,.010,.010)),0);box('ft',(3.6,1.9,.5),(-.15,.2,-1.55),en,.12,4);P('dr',(.5,-1.02,0));drift('S18',(-2.5,-7.3,1.35,-.20,0,.05),(-.9,-6.9,.85,-.20,0,.05),36)
# 19 the ratchet: forward clicks, back does not exist
def S19():
    a,b=B['S19'],E['S19'];world('studio',.34,(.004,.004,.004),rot=120);br=brushed('br',BRS,(30,1,1),(.20,.34));nk=nickel('nk',(.10,.22));n=22;st=2*math.pi/n;R_=2.6;en=enamel('en')
    V=[];F=[]
    for z in(-.22,.22):
        for i in range(n):
            a0=i*st
            for f,r in((0,R_),(.03,R_*.845),(.55,R_*.915),(.97,R_*.992)):V.append((r*math.sin(a0+f*st),z,r*math.cos(a0+f*st)))
        V+=[(.55*math.sin(k*2*math.pi/(4*n)),z,.55*math.cos(k*2*math.pi/(4*n))) for k in range(4*n)]
    m=4*n
    for k in range(m):j=(k+1)%m;F+=[(k,j,2*m+j,2*m+k),(k,m+k,m+j,j),(2*m+k,2*m+j,3*m+j,3*m+k)]
    w=obj('rt',V,F,br,False);bv=w.modifiers.new('b','BEVEL');bv.width=.025;bv.segments=2;bv.limit_method='ANGLE';bv.angle_limit=.6
    # the wheel moves one tooth on with a clack, later it pushes back against the pawl and stays
    def ang(t):
        k=sum(sm5(t,c,c+.16) for c in(CLK-.95,CLK-.42));back=.060*math.sin(min(1,max(0,(t-CLK)/.10))*math.pi/2)*(1-.55*sm(t,CLK+.35,CLK+.55))+(.012*math.sin((t-CLK)*55)*math.exp(-(t-CLK)*9) if t>CLK else 0);return -(k*st)+back
    e=empty(lambda t:dict(loc=(0,0,0),rot=(0,-ang(t),0)));kid(w,e)
    for k in range(6):kid(cyl('rv',.14,.10,(1.55*math.cos(k*math.pi/3),-.21,1.55*math.sin(k*math.pi/3)),nk,.03,32,(math.pi/2,0,0)),e)
    cyl('ax',.55,.9,(0,.45,0),nk,.06,64,(math.pi/2,0,0));cyl('ax2',.28,.14,(0,-.43,0),br,.04,48,(math.pi/2,0,0))
    # pawl rests in the gap just before the tooth at angle 0
    px,pz=2.35,3.05;L=Vector((px,0,pz))
    def paw(t):
        u=max([math.sin(math.pi*min(1,max(0,(t-c)/.17)))**1. for c in(CLK-.95,CLK-.42)]);return dict(loc=(px,0,pz),rot=(0,math.radians(9*u),0))
    ep=empty(paw);tipx,tipz=R_*.86*math.sin(.04),R_*.86;dx,dz=tipx-px,tipz-pz;ln=math.hypot(dx,dz);an=math.atan2(dz,dx);ux,uz=dx/ln,dz/ln;nx,nz=-uz,ux;pts=[(0,.34),(ln*.55,.24),(ln*.97,.13),(ln,.02),(ln*.95,-.14),(ln*.55,-.24),(0,-.34)];V=[];F=[]
    for y in(-.20,.20):V+=[(ux*p+nx*q,y,uz*p+nz*q) for p,q in pts]
    k=len(pts);F=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)];pw=obj('pw',V,F,nk,False);bv=pw.modifiers.new('b','BEVEL');bv.width=.03;bv.segments=3;kid(pw,ep);kid(cyl('pv',.36,.62,(0,.31,0),br,.05,64,(math.pi/2,0,0)),ep);kid(cyl('pv2',.15,.10,(0,-.31,0),nk,.03,40,(math.pi/2,0,0)),ep)
    tube('spr',[(px+.25+1.3*q+.0,.0+.13*math.cos(q*60),pz+.75+.13*math.sin(q*60)-.2*q) for q in np.linspace(0,1,120)],.03,nk,8)
    rl=live('rl',REDL,lambda t:.3+10*sm(t,CLK,CLK+.06)*(.75+.25*math.cos((t-CLK)*9)));cyl('rl',.17,.14,(-2.35,-.02,2.45),rl,.06,32,(math.pi/2,0,0),.13,3);torus('rlr',.22,.045,(-2.35,-.02,2.45),br,(math.pi/2,0,0),40,10);box('bk',(30,.3,30),(0,.85,0),paint('bk',(.014,.062,.054),.85,2),0);light((-1.5,-13,5),(0,0,1.5),(9,7),1500,WARM)
    light((-4,-6,6),(0,0,1.5),(3,2),420,WARM);light((5,-4,0),(0,0,1),(2,5),200,COOL);light((1,-3,6),(1,0,2),(2,1),130,(1.,.74,.42));P('tip',(.15,-.25,R_*.88));P('pawl',(px*.55+.1,-.22,pz*.55+R_*.86*.45));P('wheel',(-1.2,-.25,1.2))
    drift('S19',(-2.1,-9.2,3.1,.25,0,1.75),(-.6,-8.6,2.6,.35,0,1.85),40)
# 20, 21 the number you trust, and the one you do not
def pagepic():
    def d(c,w,h):
        c.set_source_rgb(.93,.90,.80);c.paint()
        for k in range(9):c.rectangle(60,300+k*150,w-120,4);c.set_source_rgba(.2,.4,.5,.35);c.fill()
        text(c,'Closing office',90,270,128,'hand',(.05,.10,.32,1),0,w-180);text(c,'555-0142',w/2,700,250,'rd',(.04,.08,.28,1),.5,w-150);text(c,'saved when we met',90,1020,92,'hand',(.05,.10,.32,1),0,w-180);text(c,'our example',90,1480,70,'rr',(.3,.3,.3,1))
    return tex('page',1100,1560,d)
def mailpic():
    def d(c,w,h):
        c.set_source_rgb(.95,.96,.95);c.paint();c.rectangle(0,0,w,190);c.set_source_rgb(.20,.24,.25);c.fill();text(c,'Email',70,134,104,'rd',(1,1,1,1));text(c,'Call us at',90,400,88,'rr',(.25,.3,.3,1));text(c,'555-0199',w/2,680,250,'rd',(.15,.18,.18,1),.5,w-150)
        for k in range(4):c.rectangle(90,830+k*100,(800,880,700,820)[k],34);c.set_source_rgba(0,0,0,.13);c.fill()
        text(c,'our example',90,1420,70,'rr',(.3,.3,.3,1))
    return tex('mail',1100,1500,d)
def trust(k):
    world('studio',.24,(.004,.006,.006),(.012,.014,.012),rot=30 if k else 210);desk();pg=paint('pg',(.80,.77,.67),.7,20);cv=enamel('cv',(.016,.12,.10),.35);e=empty(lambda t:dict(loc=(-2.1,0,0),rot=(0,0,math.radians(5))));kid(box('cv',(3.35,4.65,.10),(0,0,.05),cv,.04,3),e);kid(box('pg',(3.16,4.45,.20),(.02,0,.19),pg,.02,2),e);kid(quad('pp',3.12,4.42,(.02,0,.294),(0,0,0),panel('pp',pagepic(),.02,.65)),e)
    br=brass('br');kid(merge('coil',torus('co',.17,.030,(0,0,0),br,(0,0,0),24,8),[Matrix.Translation((-1.42+i*.22,2.28,.22))@Matrix.Rotation(math.pi/2,4,'Y') for i in range(14)],br),e);[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name=='co']
    f=empty(lambda t:dict(loc=(2.35,.1,.45),rot=(math.radians(9),0,math.radians(-6))));kid(box('tb',(3.35,4.6,.16),(0,0,0),steel('tb',(.10,.11,.11),(.16,.28)),.07,4),f);tx=w_('l17b','never');kid(quad('ts',3.1,4.23,(0,0,.088),(0,0,0),panel('ts',mailpic(),0,.15,0,.5,lambda t:.80-.52*sm(t,tx+.1,tx+.45))),f)
    light((-5,-3,7),(-1,0,0),(3,2.5),430 if k else 380,WARM);light((6,-2,5),(1,0,0),(2,4),200,COOL);light((0,7,5),(0,0,0),(6,2),260,(1.,.74,.42));kid(cyl('pen',.10,3.1,(1.9,-1.5,.12),br,.02,24,(math.pi/2,0,math.radians(8)),.07),e)
    P('num',(.02,.25,.30),e);P('n0',(-1.42,-.06,.30),e);P('n1',(1.45,-.06,.30),e);P('n2',(1.45,.74,.30),e);P('n3',(-1.42,.74,.30),e);P('x0',(-1.38,.13,.10),f);P('x1',(1.38,.48,.10),f)
def S20():trust(1);drift('S20',(-3.9,-6.6,7.0,-2.05,-.35,.1),(-2.6,-6.2,6.6,-2.0,-.30,.1),40)
def S21():trust(0);drift('S21',(3.4,-6.6,6.9,2.35,-.25,.3),(2.5,-6.1,6.5,2.35,-.25,.3),40)
# 23 back out through the iris
def open23(t):return 3.30-.55*sm(t,E['S23']-.9,E['S23']+.4)
def S23():
    a,b=B['S23'],E['S23'];world('studio',.14,(.002,.003,.003));machine((.10,.22,.40,.60,.60,.60,.60,.60) and [lambda t,s=s:s*(t-a) for s in(.05,.16,.42,.9,1.3,1.3,1.3,1.3)],lamp=4.);keylights(1.7,1.4);light((0,-9.2,0),(0,0,0),(5,5),260,WARM);iris(open23,glow=lambda t:.25);light((-6,-19,7),(0,-7,0),(4,3),300,COOL)
    cam([(a-.3,(.9,-13.2,.9,0,0,0)),(b+.5,(-.4,-20.6,.2,0,0,0))],40)
# 24 the next film: one strike
def strikepic():
    def d(c,w,h):
        c.set_source_rgb(.5,.5,.5);c.paint();c.translate(w/2,h/2)
        for r,lw in((.455*w,14),(.335*w,8)):c.new_path();c.arc(0,0,r,0,7);c.set_line_width(lw);c.set_source_rgb(.95,.95,.95);c.stroke()
        for k in range(36):c.save();c.rotate(2*math.pi*k/36);c.new_path();c.move_to(-5,-.325*w);c.line_to(5,-.325*w);c.line_to(0,-.20*w);c.close_path();c.set_source_rgb(.92,.92,.92);c.fill();c.restore()
        c.set_font_face(font('rd'));c.set_font_size(88);s_='SPECIMEN  SPECIMEN  '
        for k,ch in enumerate(s_):c.save();c.rotate(2*math.pi*k/len(s_));q=c.text_extents(ch)[4];c.move_to(-q/2,-.365*w);c.set_source_rgb(1,1,1);c.show_text(ch);c.restore()
        text(c,'12',0,64,190,'rd',(1,1,1,1),.5)
    return tex('strike',1024,1024,d)
def S24():
    a,b=B['S24'],E['S24'];world('studio',.20,(.003,.004,.004),(.006,.010,.010),rot=150);st=steel('st',(.50,.51,.53),(.14,.28),(1,1,26),5,.06);nk=nickel('nk',(.10,.22));br=brass('br');en=enamel('en');SV=(.80,.78,.73);sv=coinmat('sv',SV,(.12,.24));box('bed',(16,12,1.2),(0,0,-.75),en,.1,3);cyl('col',2.25,.30,(0,0,-.16),st,.06,128);cyl('col2',1.42,.20,(0,0,.04),br,.03,128);torus('cr',1.07,.05,(0,0,.25),nk,(0,0,0),128,12)
    def dz(t):
        x=t-HIT
        if x<-.55:return 2.35+.03*math.sin(t*2)
        if x<0:return .30+2.05*(1-((x+.55)/.55)**3)
        return .30+2.05*sm5(x,.07,.75)
    e=empty(lambda t:dict(loc=(0,0,dz(t))));K=lambda o:kid(o,e);K(cyl('die',1.0,.8,(0,0,0),nk,.03,128));K(cyl('die2',1.40,.9,(0,0,.8),st,.06,128));K(cyl('ram',1.95,7.,(0,0,1.7),en,.08,128));K(torus('rr',1.97,.09,(0,0,1.86),br,(0,0,0),128,12))
    c=coinmesh(sv,128);c.location=(0,0,.10);i=engraved('sk',SV,strikepic());q=disc('sf',.955,.276,i);move(q,lambda t:dict(loc=(0,0,0 if t>=HIT else -.2)))
    R_=random.Random(5)
    for X,Y,n_ in((-3.3,.3,9),(-3.1,2.6,14),(3.2,.5,7),(3.3,2.9,12),(-5.2,1.6,11),(5.3,1.9,13)):
        m2=coinmat('s2',SV,(.12,.24));q=coinmesh(m2,72);merge('cs',q,[Matrix.Translation((X+R_.uniform(-.05,.05),Y+R_.uniform(-.05,.05),-.15+k*CT))@Matrix.Rotation(R_.uniform(0,6),4,'Z') for k in range(n_)],m2);bpy.data.objects.remove(q);o=disc('sg',.955,-.15+n_*CT+.003,i);o.data.transform(Matrix.Rotation(R_.uniform(-.5,.5),4,'Z'));o.location=(X,Y,0)
    fl=live('fl',(1.,.72,.36),lambda t:34*math.exp(-max(0,t-HIT)*6)*(t>=HIT-.005));torus('fl',1.06,.022,(0,0,.305),fl,(0,0,0),128,8)
    for s in(-1,1):cyl('gp',.40,9,(s*2.9,4.6,-.2),nk,.03,64);cyl('gb',.60,.5,(s*2.9,4.6,-.16),br,.05,64)
    light((-5,-6,6),(0,0,.4),(3,2),420,WARM);light((6,-3,4),(0,0,.5),(2,4),220,COOL);light((0,7,7),(0,0,.5),(8,4),700,(1.,.78,.50));light((0,-13,8),(0,0,.5),(8,5),600,WARM);P('coin',(0,-.9,.30));drift('S24',(-2.6,-9.8,6.2,0,0,1.05),(-.9,-9.2,5.3,0,0,1.10),38)
