"""Every shot: when it plays, what stands in it, where the camera is."""
from parts import *
FR=TL['frames'];END=FR/30
CUTS=[('S1a',0.),('S1b',2.0),('S2a',s_('l2a')-.10),('S2b',s_('l2b')-.12),('S2c',e_('l2c')+.15),('S3',s_('l3a')-.10),('S4',s_('l4')-.15),('S5a',s_('l5')-.10),('S5b',w_('l5','into')-.18),('S6',s_('l6a')-.15),('S7',s_('l6b')-.12),('S8',s_('l7')-.15),('S9',s_('l8')-.18),('S10a',s_('l9a')-.18),('S10b',s_('l9b')-.12),('S11',s_('l10a')-.20),('S12a',s_('l11')-.18),('S12b',w_('l11','chip')-.10),('S13',s_('l12a')-.15),('S14',s_('l13')-.15),('S15',s_('l14')-.18),('S16',e_('l14')+1.02),('S17',s_('l16')-.20),('S18a',s_('l17')-.20),('S18b',s_('l18a')-.12),('S19a',s_('l19')-.20),('S19b',END-1.55)]
fr=lambda t:int(round(t*30));IDS=[k for k,_ in CUTS];SHOT={k:(fr(t),fr(CUTS[i+1][1]) if i+1<len(CUTS) else FR) for i,(k,t) in enumerate(CUTS)};B={k:a/30 for k,(a,b) in SHOT.items()};E={k:b/30 for k,(a,b) in SHOT.items()}
XF=dict(S1b=5,S5b=4,S10b=5,S19b=5)               # soft joins: half length in frames; everything else is a straight cut
NOPIC=('S10b','S19a');BACK=dict(S12b='S5b');LOOP=()
STEP=dict(S2b=2,S2c=3,S3=2,S4=2,S6=2,S7=2,S9=2,S11=3,S13=3,S14=2,S15=3,S16=3,S17=3,S18a=2,S18b=3,S19b=2)
def dense(k):
    """stretches in which things move by themselves: one picture per film frame"""
    return dict(S13=[(s_('l12b')-.3,s_('l12b')+1.0)],S15=[(FELL[0]-.1,FELL[1]+.15),(FELL2[0]-.1,FELL2[1]+.15)],S16=[(B['S16']+.8,PAY[1]+.3)],S17=[(PEEL[0]-.07,PEEL[1]+.5)],S9=[(w_('l8','counter')+.30,w_('l8','secret')+.20)],S7=[(B['S7'],B['S7']+1.1)],S6=[(touch(1)-.5,touch(8)+.1)],S4=[(B['S4'],w_('l4','reader')+.1)],S18a=[(B['S18a'],INS+.1)],S3=[(B['S3'],B['S3']+.8)],S11=[(w_('l10b','match')+.2,w_('l10b','match')+.7)]).get(k,())
def keys(k):
    a,b=SHOT[k];i=IDS.index(k);a-=XF.get(k,0);b+=XF.get(IDS[i+1],0) if i+1<len(IDS) else 0;n=STEP.get(k,1);F=set(range(a,b,n))|{b-1}
    for t0,t1 in dense(k):F|=set(range(max(a,fr(t0)),min(b,fr(t1)+1)))
    F=sorted(F);F=F if len(F)>1 else [F[0]-1]+F;return [f/30 for f in F]
def ku(t,*P_):
    """camera path: (time, value tuple) ... joined softly"""
    if t<=P_[0][0]:return P_[0][1]
    for (a,x),(b,y) in zip(P_,P_[1:]):
        if t<=b:return lerp(x,y,sm(t,a,b))
    return P_[-1][1]
def cam(path,lens=40,up=None,roll=0):
    """path = list for ku() with (x,y,z,tx,ty,tz) or a function of t; up keeps the picture upright when looking straight down"""
    fn=path if callable(path) else (lambda t:ku(t,*path));c=camera(lambda t:((0,0,1),(0,0,0)),lens);ANIM.pop()
    def g(t):
        q=fn(t);l,tg=Vector(q[:3]),Vector(q[3:6]);d=(tg-l).normalized();U=Vector(up(t) if callable(up) else (up or (0,0,1)));z=-d;x=U.cross(z).normalized();y=z.cross(x);M=Matrix((x,y,z)).transposed();r=roll(t) if callable(roll) else roll
        if r:M=M@Matrix.Rotation(math.radians(r),3,'Z')
        return dict(loc=tuple(l),rot=M.to_euler())
    move(c,g);return c
UPY=(0,1,0)
# ================================================= the gold plate as a hatch, city below
def op1(t):return .13+.87*sm(t,.03,1.05)
def op2(t):return 1-sm5(t,B['S2a']-.1,B['S2a']+.75)
def op3(t):return .13*sm(t,END-.75,END-.05)
def hatchset(op,glow,wake=1.4,cityon=True,dim=.62):
    art();b=slab('card',CW,CH,TH,.64,cardskin('fr',TEX+'front.png',.012,.06,.52,dim),soft('sd',(.62,.085,.05)),None,.03,10,None,(CX,CY,-TH-.004));cut(b,box('cut',(2.60,2.36,1),(0,0,0),None,0))
    if cityon:
        w=soft('shaft',(.30,.045,.03),.35,.02);[box('wall',q,p,w,.0) for q,p in (((2.7,.06,1.5),(0,1.21,-.92)),((2.7,.06,1.5),(0,-1.21,-.92)),((.06,2.5,1.5),(-1.33,0,-.92)),((.06,2.5,1.5),(1.33,0,-.92)))]
        for z in(-.36,-.62,-.88):
            for q,p in(((2.6,.012,.018),(0,1.175,z)),((2.6,.012,.018),(0,-1.175,z)),((.012,2.36,.018),(-1.295,0,z)),((.012,2.36,.018),(1.295,0,z))):box('st',q,p,live('st',OR,lambda t:2.4*glow(t)),0)
        metro(-1.25,.258,lambda t:wake,tracks=40,k=1.3,fade=(26,44))
    else:quad('floor',2.7,2.5,(0,0,-.10),(0,0,0),live('fl',OR,lambda t:3.5*glow(t)))
    g=gold();ln=live('rim',OR,lambda t:6.5*glow(t))
    def part(name,pts,fn,k):
        o=padmesh(name,pts,.05,g);move(o,fn);cx=sum(x for x,y in pts)/len(pts);cy=sum(y for x,y in pts)/len(pts);q=padmesh(name+'r',[(cx+(x-cx)*1.035,cy+(y-cy)*1.05) for x,y in pts],.012,ln,.002);move(q,lambda t:dict(loc=(lambda l:(l[0],l[1],l[2]-.016))(fn(t)['loc'])))
    for k in PAD:
        sx=PAD[k][0];part('p%d'%k,outline(k),lambda t,sx=sx,k=k:(lambda u:dict(loc=(sx*1.06*u,0,.004+.035*min(1,8*u))))(op(t-.03*(k%4) if t>1 or op is op1 else t)),k)
    part('mid',[(-.30,-1.14),(.30,-1.14),(.30,1.14),(-.30,1.14)],lambda t:dict(loc=(0,2.35*op(t),.004+.035*min(1,8*op(t)))),9)
    for i,(x,y) in enumerate(((-1.31,-1.19),(1.31,-1.19),(1.31,1.19),(-1.31,1.19))):P('e%d'%i,(x,y,.02))
    P('plate',(0,0,.06))
CAM0=((0,-1.15,5.75),(0,.42,0))
def goldlight(k=1.):
    light((0,2.0,8.6),(0,0,0),(7.5,1.8),235*k,(1,.78,.58));light((0,-3.4,7.6),(0,0,0),(7.5,.6),42*k,(1,.66,.45))
    l=light((-2.2,2.6,3.4),(.1,-.1,0),(.7,.7),120*k,(1,.70,.50));l.data.spread=math.radians(75);light((3.6,1.0,1.5),(0,0,0),(.3,2.8),34*k,(1,.20,.10))
def S1a():
    world('studio',.24,(.004,.002,.006),(.010,.004,.016),rot=40);hatchset(op1,lambda t:1.,dim=.36);goldlight(.72)
    cam([(.35,(*CAM0[0],*CAM0[1])),(2.15,(.10,-1.05,-.10,.12,.55,-1.0))],40,UPY,lambda t:-5*sm(t,.2,2.1))
def citylight(k=1.):light((-7,3,5),(0,0,0),(1.5,5),420*k,(1,.52,.26));light((7,2,3.0),(0,0,0),(.8,7),380*k,(.30,.40,1));light((0,8,3.4),(0,1,0),(9,.8),560*k,(.75,.20,1))
def cityworld():world('night',.30,(.004,.002,.014),(.030,.010,.070),rot=40)
def S1b():
    cityworld();metro(wave=lambda t:1.4,k=1.1);wires(7,1.,0.,.06,1);citylight()
    camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(1.75,(.3,-5.0,5.4,.5,-1.0,.0)),(3.3,(-.75,-6.0,1.55,1.0,.3,.95)),(4.4,(-1.05,-5.65,1.45,1.0,.6,1.0)))),2+2*sm(t,2,3.6)),27)
def hole(z):
    """walnut with an opening right under the plate"""
    a,b=1.33,1.21;W=140;m=walnut('wal',.27);V=[(-W,-W,z),(W,-W,z),(W,W,z),(-W,W,z),(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z)];return obj('cnt',V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,False)
def S2a():
    a,b=B['S2a'],E['S2a'];world('night',.16,(.010,.006,.012),(.02,.012,.03),rot=30);hatchset(op2,lambda t:.25+.75*(1-sm(t,b-.5,b+.4)));hole(-TH-.006);goldlight(1.1);light((-6,14,9),(CX,CY,0),(8,3),1500,(1,.70,.45));light((22,-6,5),(CX,CY,0),(2,9),700,(.45,.50,1))
    def f(t):
        u=sm(t,a-.15,b-.15);z=1.9*(1-u)+27.5*u;x=(CX-2.7)*u*.98;y=CY*u;r=math.radians(84*sm(t,a+.05,b-.1));tl=.20*u;return (x+z*tl*math.sin(r),y-z*tl*math.cos(r),z),(x,y,0),0      # turned so that the gold plate ends up between title and captions
    c=camera(lambda t:((0,0,1),(0,0,0)),40);ANIM.pop()
    def g(t):
        l,tg,_=f(t);r=84*sm(t,a+.05,b-.1);d=(Vector(tg)-Vector(l)).normalized();up=Vector((-math.sin(math.radians(r)),math.cos(math.radians(r)),0));zz=-d;xx_=up.cross(zz).normalized();yy_=zz.cross(xx_);M=Matrix((xx_,yy_,zz)).transposed();return dict(loc=l,rot=M.to_euler())
    move(c,g)
def off2(t):return ku(t,(B['S2b']+.10,(1.32,)),(w_('l2c','off')+.12,(-.22,)))[0]
def S2b():
    cityworld();metro(wave=off2,seq=lambda x,y:(y+5)/10,k=1.1);wires(7,1.,0.,.06,1);citylight(.55)
    camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(B['S2b']-1.,(-.6,-5.3,1.9,.9,-.2,.75)),(E['S2b']+1.,(-1.3,-7.3,2.7,.7,-.2,.70)))),-3),30)
def S2c():
    world('studio',.12,(.004,.002,.006),(.010,.004,.016),rot=40);hatchset(lambda t:0.,lambda t:0.,cityon=False,dim=.40);goldlight(.26)
    camera(lambda t:((CAM0[0][0],CAM0[0][1],CAM0[0][2]+.10*(t-B['S2c'])),CAM0[1],0),40)
def S19b():
    world('studio',.12,(.004,.002,.006),(.010,.004,.016),rot=40);hatchset(op3,lambda t:sm(t,END-.8,END-.1),cityon=False,dim=.5);goldlight(.42)
    k=lambda t:sm(t,B['S19b']-.2,END-.1);camera(lambda t:((CAM0[0][0],CAM0[0][1],CAM0[0][2]+.9*(1-k(t))),CAM0[1],0),40)
# ================================================= inside the plastic: the copper loop
LOOPW=coil()
_ln=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(LOOPW,LOOPW[1:])])];_ln/=_ln[-1]
def onloop(u):u=min(1,max(0,u));i=min(len(LOOPW)-2,int(np.searchsorted(_ln,u,'right')-1));f=(u-_ln[i])/(_ln[i+1]-_ln[i]+1e-9);return lerp(LOOPW[i],LOOPW[i+1],f)
U0=min((u for u in np.linspace(.8,1,900)),key=lambda u:math.dist(onloop(u)[:2],(CX+CW/2-2.2,CY+CH/2-.45-.68)))
def pulse(t):a=B['S5a'];return ku(t,(a+.10,(U0-.012,)),(a+.45,(U0+.004,)),(E['S5a']-.24,(1.02,)))[0] if t<a+.45 else (U0+.004+(1.016-U0)*(lambda x:x*x*(1.6-.6*x))(min(1,(t-a-.45)/(E['S5a']-.24-a-.45))))
def S5a():
    a,b_=B['S5a'],E['S5a'];art();world('night',.22,(.010,.005,.010),(.022,.010,.026),rot=30)
    slab('base',CW,CH,.10,.64,cardskin('ba',TEX+'plain.png',.03,.0,.60,.70),soft('bs',(.55,.075,.045)),None,.02,10,None,(CX,CY,-.10));pathtube('wire',LOOPW,.050,copper('cu',pulse,.35))
    lid=slab('lid',CW,CH,.09,.64,cardskin('fr',TEX+'front.png',.05),soft('ls',(.62,.085,.05),.4,.05),soft('lb',(.62,.085,.05),.4,.05),.02,10,None,(0,CH/2,0));e=empty(lambda t:(lambda u:dict(loc=(CX,CY-CH/2-.6*u,.12+1.2*u),rot=(1.95*u,0,0)))(sm5(t,a-.70,a+.75)));lid.parent=e
    plate(None,.03,live('ln',OR,lambda t:7*sm(t,b_-.30,b_)));counter(-.104).data.materials[0]=walnut('w2',.27).m
    l=light((0,0,1),(0,0,0),(.5,.5),1,OR);ANIM.append((l,lambda t:(lambda p:dict(loc=(p[0],p[1],p[2]+.55 if pulse(t)<.985 else -9.),rot=(0,0,0)))(onloop(pulse(t)))));l.data.energy=55
    light((-9,0,9),(2,0,0),(9,3),900,(1,.74,.52));light((8,-13,4.5),(4,0,0),(7,2),520,(.45,.42,1))
    def f(t):
        p=onloop(pulse(t));u=sm(t,b_-.78,b_-.02);l_=(max(p[0],1.)+6.2,1.55,3.6);tg=(max(p[0],-1.)-2.2,1.75,0);l_=lerp(l_,(2.0,-.15,3.6),u);tg=lerp(tg,(0,.05,0),u);return l_,tg,0
    camera(f,30);P('wire',onloop(U0+.035));P('plate',(0,0,.08));P('wire2',(CX+3,CY-CH/2+.45,.08))
def on5(t):return ku(t,(B['S5b']-.10,(-.15,)),(E['S5b']-.45,(1.35,)))[0]
def S5b():
    cityworld();metro(wave=on5,seq=lambda x,y:min(1,math.hypot(x*.8,5-y)/10.6),k=1.15);wires(7,1.,0.,.06,1);citylight(.55)
    a,b=B['S5b'],E['S5b'];camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(a-.6,(.2,-3.0,5.6,.2,.9,0)),(b+.3,(-.7,-5.9,2.0,.8,.6,.75)))),3),30)
# ================================================= the wire bridge
def smoothpath(p,n=24):
    p=np.array(p,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for k in range(n):t=k/n;a,b,c,d=q[i-1:i+3];o.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return o+[tuple(p[-1])]
BR=[smoothpath([(x*1.25,-12.6,-.5),(x*1.2,-11.2,1.2),(x*1.12,-9.2,2.45),(x*1.04,-7.2,2.35),(x,-5.6,1.25),(x,-4.85,.05)]) for x in(-4.,-2.,0.,2.,4.)]
STREET=[(0,-4.85,.12),(0,1.2,.12)];ROAD=BR[2][:-1]+[(0,-4.8+.12*k,.16) for k in range(51)]
_rl=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(ROAD,ROAD[1:])])]
def onroad(s):s=min(_rl[-1]-1e-6,max(0,s));i=min(len(ROAD)-2,int(np.searchsorted(_rl,s,'right')-1));f=(s-_rl[i])/(_rl[i+1]-_rl[i]+1e-9);return lerp(ROAD[i],ROAD[i+1],f)
EDGE=_rl[len(BR[2])-1]
LAND8=(w_('l7','price')-.24,w_('l7','random')+.20);ROLL8=(7.,3.4);SPEED8=(3.9,5.2)
def bead(t,k):
    """distance along the road: k=0 the price, k=1 the random number; both roll on into the street until the wire no longer crosses them"""
    u=t-LAND8[k];v=SPEED8[k];return EDGE+(u*v if u<0 else ROLL8[k]*(1-math.exp(-u*v/ROLL8[k])))
def beadpose(t,k):p=onroad(bead(t,k));q=onroad(bead(t,k)+.06);return p,math.atan2(q[2]-p[2],q[1]-p[1])
def S8():
    cityworld();metro(wave=lambda t:1.4,k=.95,skip=lambda x,y:abs(x)<.72 and y<1.9,seed=4);citylight();g=gold('gw',(.10,.18))
    for i,b in enumerate(BR):pathtube('br%d'%i,b,.085,g,20);cyl('ball',.26,.12,(b[-1][0],-4.85,0),g,.05,40)
    box('road',(1.2,7.,.02),(0,-1.6,.012),steel('rd',(.10,.09,.12),(.12,.2)),.0);[box('ln',(.03,7.,.03),(x,-1.6,.02),emit('ln',OR,4),0) for x in(-.58,.58)]
    box('ground',(60,60,.1),(0,-20,-1.2),gold('gr',(.24,.40)),0);light((0,-10,6),(0,-7,-1),(8,2),260,(1,.55,.30));box('rimm',(10.4,.05,.05),(0,-5.22,-.05),emit('rm',OR,3),0);box('side',(10.4,10.4,1.1),(0,0,-.56),soft('sidd',(.02,.018,.03),.3),0)
    for i,b in enumerate(BR):slab('lp%d'%i,1.5,34,.16,.5,g,g,None,.05,8,None,(b[0][0]*1.02,-28.4,-1.16))
    for i in range(6):box('gl%d'%i,(.05,30,.05),(-6.2+2.5*i,-24,-1.12),emit('gl',OR,2.2),0)
    for k,c in enumerate((WHT,MAG)):
        o=slab('bd%d'%k,1.40,.86,.80,.36,parcel('bm%d'%k,c),parcel('bs%d'%k,c,1.2),None,.12,8);e=empty(lambda t,k=k:(lambda q:dict(loc=q[0],rot=(q[1],0,0)))(beadpose(t,k)));o.parent=e;o.location=(0,0,-.16);l=light((0,0,0),(0,0,-1),(.8,.4),30,c);l.parent=e;l.location=(0,0,.9);P('bead%d'%k,(0,0,.24),e)
    a,b=B['S8'],E['S8'];camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(a-.6,(2.2,-13.4,4.9,.1,-7.4,2.2)),(a+1.35,(2.1,-10.2,4.5,.1,-5.0,1.35)),(b+.4,(2.0,-8.3,3.9,.05,-2.4,.42)))),0),30)
# ================================================= the round square where four colours meet
D4=[('sea',-2.95,2.95,4.4,4.4,.20,(.18,.75),WHT),('cpu',2.95,2.95,4.4,4.4,.20,(.18,.75),MAG),('mem2',-2.95,-2.95,4.4,4.4,.20,(.18,.75),LIM),('sea2',2.95,-2.95,4.4,4.4,.20,(.18,.75),VIO)]
def plaza(wave=lambda t:1.4):
    metro(wave=wave,dist=D4,skip=lambda x,y:math.hypot(x,y)<1.75 or min(abs(x),abs(y))<.34,tracks=0,k=1.25,floor=True,win=1.1);k=steel('pz',(.10,.09,.13),(.10,.18));cyl('pz',1.62,.05,(0,0,0),k,.02,96)
    for r,c in((1.62,OR),(1.05,OR)):torus('r%.1f'%r,r,.018,(0,0,.055),emit('ro',c,4),(0,0,0),128,8)
    for a in range(4):
        q=(WHT,LIM,VIO,MAG)[a]
def S10a():
    cityworld();plaza();citylight();a,b=B['S10a'],E['S10a'];pass
    def f(t):an=math.radians(-100+46*sm(t,a-.6,b+.8));u=sm(t,b-.75,b+.25);h=6.6+.7*(t-a)-0*u+9*u*u;r=3.4*(1-.55*u);return (r*math.cos(an),r*math.sin(an),h),(0,0,.1),0
    camera(f,30);P('mid',(0,0,.1))
def S14():
    cityworld();plaza();citylight();a,b=B['S14'],E['S14'];pass
    camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(a-.6,(-2.6,-4.4,4.4,0,.25,.35)),(b+.6,(-1.0,-5.3,4.7,0,.25,.35)))),0),30);P('mid',(0,0,.1))

# ================================================= the coffee
def nightlight(k=1.):light((-22,20,26),(0,0,2),(14,8),14000*k,(1,.62,.36));light((24,14,16),(0,0,2),(5,16),6500*k,(.42,.48,1));light((0,-26,30),(0,0,0),(16,8),5200*k,(1,.78,.60))
def tapcard(fn,S=.5,**k):
    """card held by nobody, long side pointing at the reader; fn(t) -> middle of the plate in the world, tilt, turn"""
    return card(fn,S,**k)
def S3():
    a,b=B['S3'],E['S3'];night(.14);bokeh(70,26);counter();nightlight();on=w_('l3b','buy')-.05
    reader((1.6,2.6,0),-.10,'price.png',on_=lambda t:1.35*sm(t,on,on+.25));cup((-6.4,14.5,0));l=light((1.6,-1,9),(-4,12,4),(6,4),1,(1,.55,.25));ANIM.append((l,lambda t:dict(loc=(1.6,5.5,7.) if t>on+.1 else (0,0,-30))));l.data.energy=900
    def f(t):u=1-(1-sm(t,a-.5,b-.55))**1.3;return dict(loc=(-9+8.2*u,-13.5+3.5*u,.12),rot=(0,0,math.radians(128-31*u)))
    c=tapcard(f,.5);camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(a-.6,(-5.5,-28,16.5,-1.2,.2,1.5)),(b+.6,(-1.6,-26.5,17.5,-.2,.4,1.3)))),0),42);P('screen',(1.6,5.6,3.2));P('card',(5,0,0),c);P('foc',(1.6,2,2.6))
RZ=math.radians(52)
def rw(p):x,y,z=p;c,s=math.cos(RZ),math.sin(RZ);return (c*x-s*y,s*x+c*y,z)
def hover(d):
    """card above the landing spot, parallel to the reader's face, d = distance in cm. The plate end points away from the screen"""
    def pose(t):
        M=Matrix.Rotation(RZ,4,'Z')@Matrix.Rotation(RA,4,'X')@Matrix.Rotation(math.pi/2,4,'Z');c=Vector(rw(face(-2.4,d(t))));o=c-M.to_3x3()@Vector((CX*.5,CY*.5,0));return dict(loc=o,rot=M.to_euler())
    return pose
TAP=w_('l4','makes')-.12                          # the field starts
def d4(t):return 2.4+9.*(1-sm5(t,B['S4']-.45,w_('l4','reader')+.05))
def edge4(t):return 3.2*sm(t,TAP+.40,TAP+.75)*(.85+.15*math.sin(t*9))
PULL=w_('l11','pull')-.15
def d12(t):return 2.4+15.*sm(t,PULL,PULL+1.35)**1.25
def edge12(t):return 3.2*(1-sm(t,PULL+.10,PULL+.42))
def tapset(d,edge,on=1.35):
    night(.12);bokeh(64,30,9);counter();nightlight(.8);reader((0,0,0),RZ,'price.png',on_=lambda t:on,ring=lambda t:2.2);c=tapcard(hover(d),.5,edge=edge,lines=lambda t:edge(t)*1.2);P('card',(CX,CY,0),c);P('plate',(0,0,.05),c);P('read',rw(face(-6.0,.05)));P('cedge',(CX+CW/2,CY-CH/2,0),c);P('foc',rw(face(-2.4,1)));cup(rw((-9,17,0)))
def S4():
    a,b=B['S4'],E['S4'];tapset(d4,edge4);camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(a-.5,(1.2,-26,13.2,.3,-.4,3.7)),(b+.8,(-1.4,-21.5,10.8,.2,-.6,3.6)))),0),42)
def S12a():
    a,b=B['S12a'],E['S12a'];tapset(d12,edge12);camera(lambda t:(*(lambda q:(q[:3],q[3:6]))(ku(t,(a-.2,(-1.4,-22,11.0,.2,-.6,3.8)),(b+.5,(1.0,-26,13.5,.3,0,6.4)))),0),42)
# ================================================= the plug
def touch(k):return w_('l6a','square')+.42+(1,2,3,5,7,4,6,8).index(k)*.13
def S6():
    a,b=B['S6'],E['S6'];art();world('studio',.20,(.006,.004,.008),(.012,.006,.016),rot=40)
    slab('card',CW,CH,TH,.64,cardskin('fr',TEX+'front.png',.012,.06,.52,.62),soft('sd',(.62,.085,.05)),None,.03,10,None,(CX,CY,-TH));V_={}
    def pg(k):
        m=gold('pg%d'%k);v=m.n.new('ShaderNodeValue');ANIM.append((v.outputs[0],lambda t,k=k:dict(em=1.15*sm(t,touch(k)-.02,touch(k)+.10)*(1+.8*math.exp(-max(0,t-touch(k))*5)))));m.set(Emission_Color=OR,Emission_Strength=v.outputs[0]);return m
    plate(None,.012,soft('dk',(.02,.010,.008)),pg);g=gold('fg',(.12,.22));dk=soft('comb',(.018,.016,.022),.34)
    for k,(sx,row) in PAD.items():
        y=row*2.28/8;pr=smoothpath([(sx*4.2,y,.85),(sx*3.0,y,.80),(sx*2.0,y,.52),(sx*1.36,y,.16),(sx*1.13,y,.085),(sx*1.0,y,.17)],8);V=[];F=[]
        for i,(x,_,z) in enumerate(pr):
            for q,dz in((-.10,0),(.10,0),(.10,.035),(-.10,.035)):V.append((x,y+q,z+dz))
        n=len(pr)
        for i in range(n-1):F+=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4)]
        F+=[(0,1,2,3),(4*n-1,4*n-2,4*n-3,4*n-4)];o=obj('fin%d'%k,V,F,g,False);tk=touch(k)
        move(o,lambda t,sx=sx,tk=tk:(lambda u:dict(loc=(sx*1.35*u,0,.55*u)))(1-sm5(t,tk-.55,tk)));P('pad%d'%k,(sx*.80,y,.07))
    for sx in(-1,1):o=box('comb',(1.6,2.7,.9),(0,0,0),dk,.08,3);move(o,lambda t,sx=sx:(lambda u:dict(loc=(sx*(2.95+1.35*u),0,.80+.55*u)))(1-sm5(t,touch(1)-.55,touch(1))))
    goldlight(.85);cam([(a-.5,(.95,-2.9,6.9,0,.16,0)),(b+.6,(-.75,-2.0,6.3,0,.16,0))],40,UPY)
# ================================================= the real chip on the back
def S7():
    a,b=B['S7'],E['S7'];art();world('studio',.26,(.006,.003,.010),(.016,.008,.026),rot=40);box('bg',(80,80,.1),(0,0,-6),soft('bg',(.045,.010,.012),.6),0)
    t0=a+.02;t1=a+1.02;e=empty(lambda t:dict(rot=(math.pi*sm5(t,t0-.25,t1),0,0),loc=(0,0,.9*math.sin(math.pi*sm5(t,t0-.25,t1)))))
    fm=slab('film',2.66,2.42,.05,.22,soft('fm',(.012,.030,.022),.75),soft('fs',(.05,.06,.05)),soft('fb',(.010,.034,.024),.6),.01,6,e,(0,0,-.05));plate(e,.004)
    if not os.path.exists(TEX+'plan.png'):plan(TEX+'plan.png')
    k=1.08;d=box('die',(k,k,.10),(0,0,-.10),steel('dies',(.20,.19,.24),(.15,.25)),.008);kid(d,e);s=silicon('sil2',TEX+'plan.png');q=quad('dtop',k*.985,k*.985,(0,0,-.1515),(math.pi,0,0),s);kid(q,e)
    g=gold('gw',(.08,.16));land=[]
    for i in range(8):
        sx=-1 if i<4 else 1;y=(.36,.12,-.12,-.36)[i%4];x2,y2=sx*(1.02),y*2.1;w=pathtube('bw%d'%i,smoothpath([(sx*.47,y,-.152),(sx*.50,y,-.31),(sx*.66,y*1.25,-.36),(sx*.88,y*1.8,-.20),(x2,y2,-.052)],10),.0135,g,12);kid(w,e);h=cyl('bh%d'%i,.075,.012,(x2,y2,-.062),g,.003,32);kid(h,e);c=cyl('bb%d'%i,.032,.03,(sx*.47,y,-.182),g,.008,24);kid(c,e)
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=48,radius=1.);[setattr(v,'co',Vector((v.co.x*1.22,v.co.y*1.10,v.co.z*.46-.05))) for v in bm.verts];r=finish(bm,'resin',soft('resin',(.012,.011,.013),.30));cut(r,box('c1',(4,4,2),(0,0,.95),None,0));cut(r,box('c2',(4,2.4,4),(0,-.62,0),None,0));kid(r,e)
    goldlight(.8);l=light((0,0,3),(0,0,0),(.5,4.5),260,(1,.95,.9));move(l,lambda t:(lambda x:dict(loc=(x,-.8,3.4),rot=(0,math.atan2(x,3.4),0)))(-4.6+8.2*sm(t,a+.8,b+.2)));light((-4,2.6,2.0),(0,0,0),(.4,3),110,(.45,.42,1));light((4,-2.6,1.6),(0,0,0),(.4,3),110,(1,.35,.15))
    cam([(a-.2,(0,-1.2,6.4,0,.10,0)),(t1-.05,(.1,-2.4,5.7,0,.05,0)),(b+.3,(.75,-2.1,2.75,.02,.04,.12))],40,UPY);P('chip',(.22,.18,-.155),e);P('wire',(-.66,.16,-.36),e);P('resin',(-.4,.7,-.35),e);P('l',(-k/2,-.0,-.155),e);P('r',(k/2,0,-.155),e)

# ================================================= the counter tower and the closed yard of the key
TW=(-1.75,0.,1.95,2.9);YD=(2.35,.55,2.35,1.15)            # x, y, width, height
CLICK=w_('l8','counter')+.02
def keyobj(e=None,S=1.,col=VIO,k=2.4):
    """an old-fashioned key made of light"""
    m=emit('key%d'%len(bpy.data.materials),col,k);L=[torus('kb',.30*S,.075*S,(-.62*S,0,0),m,(0,0,0),48,14),box('ks',(1.15*S,.12*S,.12*S),(.22*S,0,0),m,.03*S)]+[box('kt',(.10*S,.26*S,.11*S),(x*S,-.15*S,0),m,.02*S) for x in(.52,.74)];[kid(o,e) for o in L if e];return L
def S9():
    a,b=B['S9'],E['S9'];cityworld();x,y,w,h=TW;X,Y,Wd,Hh=YD
    metro(wave=lambda t:1.4,k=1.05,seed=6,skip=lambda px,py:(abs(px-x)<w/2+.35 and abs(py-y)<w/2+.35) or (abs(px-X)<Wd/2+.45 and abs(py-Y)<Wd/2+.45) or (py<-1.6 and abs(px+.2)<3.3 and py>-6 and py>-4.6));wires(7,1.,0.,.06,1);citylight()
    o=box('tower',(w,w,h),(0,0,0),None,.05,3);sq=o.data.attributes.new('seq','FLOAT','POINT');o.data.materials.append(mm(block('lt',LIM,lambda t:1.4,(5.,4.2),.55,(20,30),1.0)));o.location=(x,y,h/2)
    box('disp',(1.72,.10,1.12),(x,y-w/2-.04,h-.86),soft('dp',(.006,.008,.006),.18),.04,3);box('dl',(1.80,.05,1.20),(x,y-w/2-.02,h-.86),emit('dl',LIM,1.4),.04,3)
    wl=soft('yw',(.030,.022,.055),.24);T_=.13
    for q,p in(((Wd,T_,Hh),(X,Y-Wd/2,Hh/2)),((Wd,T_,Hh),(X,Y+Wd/2,Hh/2)),((T_,Wd,Hh),(X-Wd/2,Y,Hh/2)),((T_,Wd,Hh),(X+Wd/2,Y,Hh/2))):box('wal',q,p,wl,.03);box('wt',(max(.03,q[0]-.05),max(.03,q[1]-.05),.02),(p[0],p[1],Hh+.004),emit('wt',VIO,2.0),0)
    e=empty(lambda t:dict(loc=(X,Y,.52+.05*math.sin(t*2.2)),rot=(math.radians(28),0,math.radians(18))));keyobj(e,1.05);light((X,Y,1.0),(X,Y,0),(.8,.8),34,VIO);light((X,Y,.25),(X,Y,2),(.8,.8),14,VIO)
    cam([(a-.5,(-2.9,-7.0,2.5,-1.6,0,1.85)),(w_('l8','counter')+.42,(-2.3,-6.3,2.75,-1.45,0,1.75)),(w_('l8','secret')+.12,(3.2,-4.5,4.9,2.25,.45,.45)),(b+.5,(4.6,-3.5,4.7,2.35,.55,.45))],32)
    P('disp',(x,y-w/2-.10,h-.86));P('top',(x+.5,y-w/2,h));P('key',(0,0,0),e);P('wall',(X-Wd/2+.4,Y-Wd/2,Hh))
def beam9(t):
    """the light that tries to leave: from the key to the inner side of the wall"""
    X,Y,Wd,_=YD;an=.55+1.15*(t-B['S9']);d=(math.cos(an),math.sin(an));k=(Wd/2-.075)/max(abs(d[0]),abs(d[1]));return (X,Y,.60),(X+d[0]*k,Y+d[1]*k,.60)
# ================================================= two rooms, one answer
RM=((0,2.1),(0,-2.1));RSZ=(6.6,3.0)
def flash11(t):q=t-(w_('l10b','match')+.30);return 0 if q<0 else math.exp(-q*2.6)
def S11():
    a,b=B['S11'],E['S11'];world('night',.20,(.004,.002,.010),(.02,.008,.04),rot=40);box('bg',(60,60,.1),(0,0,-.4),soft('bgs',(.012,.008,.020),.8),0);w,h=RSZ
    for r,(x,y) in enumerate(RM):
        wm=soft('w%d'%r,(.22,.16,.10) if r else (.030,.024,.050),.34);fm=soft('fl2',(.14,.085,.045),.6) if r else soft('fl',(.045,.032,.10),.6);box('fl',(w,h,.1),(x,y,-.05),fm,0);em=live('rt%d'%r,(1.,.80,.55) if r else (.55,.35,1.),lambda t:1.5+5*flash11(t))
        for q,p in(((w+.3,.18,1.0),(x,y-h/2,.5)),((w+.3,.18,1.0),(x,y+h/2,.5)),((.18,h,1.0),(x-w/2,y,.5)),((.18,h,1.0),(x+w/2,y,.5))):box('wl',q,p,wm,.03);box('wt',(max(.05,q[0]-.08),max(.05,q[1]-.08),.02),(p[0],p[1],1.005),em,0)
        if r:
            for i in range(6):cyl('col',.17,1.15,(x-w/2+.55+i*(w-1.1)/5,y-h/2+.42,0),ceramic('cr',(.62,.52,.40)),.03,32)
        else:
            R=random.Random(5)
            for i in range(13):
                X=x-w/2+.4+(i%13)*.485;Y=y-h/2+.44;box('tb',(.32,.28,.5+.35*R.random()),(X,Y,.3),block('q%d'%i,VIO if i%3 else (1.,.36,.04),lambda t:1.4,(7,5),.5),.02)
        e=empty(lambda t,x=x,y=y:dict(loc=(x-2.0,y-.14,.55),rot=(0,0,math.radians(90+3*math.sin(t*1.7)))));keyobj(e,.78);light((x-1.9,y,1.5),(x-1.9,y,0),(.9,.9),30,VIO);P('room%d'%r,(x,y+h/2-.2,1.0));P('key%d'%r,(x-1.95,y,.6))
    light((0,-13,5),(0,0,0),(12,2),900,(1,.7,.5));light((0,13,6),(0,0,0),(12,2),700,(.55,.45,1));light((-12,0,5),(0,0,0),(2,12),500,(.8,.5,1))
    light((0,0,15),(0,0,0),(9,9),900,(.85,.75,1))
    cam([(a-.5,(0,-3.6,18.0,0,-.30,0)),(b+.5,(0,-2.9,16.7,0,-.30,0))],36,UPY)
# ================================================= the stripe
def S13():
    a,b=B['S13'],E['S13'];art();world('studio',.55,(.10,.10,.105),(.16,.16,.17),rot=10);m=cardskin('bk',backpic(),.02,.1,.42)
    slab('card',CW*1.6,CH,TH,.64,m,soft('sd',(.5,.09,.06)),None,.03,10,None,(6,-3.2,-TH));sg=Mat('stripe');n=sg.noise(90,3,.7,0,sg.co((.12,1,1)));sg.set(Base_Color=sg.ramp(n,[(.3,(.018,.017,.018)),(.7,(.050,.048,.050))]),Roughness=.46,Normal=sg.bump(n,.14,.01));quad('str',CW*1.6,2.62,(6,0,.006),(0,0,0),sg)
    box('tb',(90,90,.1),(0,0,-TH-.06),soft('tb',(.20,.19,.19),.6),0);wh=soft('white',(.72,.71,.70),.38);t0=s_('l12b')-.05
    o=slab('blank',4.4,6.98,.10,.30,wh,wh,None,.02,10);move(o,lambda t:(lambda u:dict(loc=(3.3,-9.5+4.9*u,.06),rot=(0,0,math.radians(-14*(1-u)))))(1-(1-sm(t,t0-.2,t0+.75))**1.6));P('blank',(0,0,.11),o)
    light((-6,7,9),(2,0,0),(10,5),1100,(.95,.97,1));light((14,-9,8),(2,-2,0),(8,5),700,(1,.98,.95))
    cam([(a-.4,(-5.6,.05,1.75,2.4,0,.0)),(t0-.15,(-4.4,.05,2.0,2.6,0,0)),(t0+.85,(-4.1,-2.7,11.3,2.4,-2.7,0)),(b+.4,(-3.8,-2.72,10.7,2.5,-2.72,0))],30)

# ================================================= the stack that sinks
FELL=(w_('l14','fraud')-.10,w_('l14','87%')+.05);FELL2=(e_('l14')+.02,e_('l14')+.62)
def left15(t):return 100-87*sm5(t,*FELL)
def left15b(t):return 100-92*sm5(t,*FELL2)
CT_=.11                                          # thickness of one card with a hair of air, in cm
def stack(n,seed,fn,loc,col):
    R=random.Random(seed);m=Mat('st%d'%seed);r=m.n.new('ShaderNodeAttribute');r.attribute_name='rnd';m.set(Base_Color=m.ramp(r.outputs['Fac'],[(0,tuple(.55*c for c in col)),(1,col)]),Roughness=.42,Coat_Weight=.25)
    s=slab('sc',5.4,8.56,.090,.32,m,m,None,.012,5);T=[Matrix.Translation((R.uniform(-.10,.10),R.uniform(-.10,.10),i*CT_))@Matrix.Rotation(math.radians(R.uniform(-1.6,1.6)),4,'Z') for i in range(n)];o=merge('stack%d'%seed,s,T,m,True,seed);bpy.data.objects.remove(s);H=n*CT_
    move(o,lambda t:dict(loc=(loc[0],loc[1],-(100-fn(t))*CT_)));return o
def S15():
    a,b=B['S15'],E['S15'];night(.16);bokeh(70,30,12);counter();nightlight(.95)
    A,C_=(-1.9,0),(5.2,6.4);stack(100,1,left15,A,(.42,.42,.45));stack(100,2,lambda t:left15b(t) if t>E['S15']-9 else 100,C_,(.42,.42,.45))
    for i,(x,y) in enumerate((A,C_)):
        for q,p in(((5.9,.07,.03),(x,y-4.55,.015)),((5.9,.07,.03),(x,y+4.55,.015)),((.07,9.1,.03),(x-2.95,y,.015)),((.07,9.1,.03),(x+2.95,y,.015))):box('fr',q,p,emit('fr%d'%i,OR,2.4),0)
    e=empty(lambda t:dict(loc=(A[0],A[1],left15(t)*CT_+.02)));e2=empty(lambda t:dict(loc=(C_[0],C_[1],left15b(t)*CT_+.02)));P('top',(1.6,-2.5,0),e);P('top2',(.6,-2.5,0),e2);P('foc',(0,0,0),e)
    cam([(a-.5,(-8.5,-38,21.5,1.3,.6,6.3)),(FELL[0],(-6.8,-37,21.0,1.3,.6,6.0)),(FELL[1]+.4,(-5.0,-36,20.5,1.5,1.2,5.7)),(b+.4,(-4.2,-34.5,20.0,1.6,1.2,5.5))],40)
# ================================================= who pays
PAY=(w_('l15','usually')-.25,w_('l15','pays')+.10)
def swiper(loc,rz=0):
    """our own old box: a slot along the side for swiping, no light at all"""
    e=empty(None);e.location=loc;e.rotation_euler=(0,0,rz);m=soft('sw',(.115,.105,.095),.55);kid(box('sb',(8.6,11.5,2.6),(0,0,1.3),m,.35,4),e);kid(box('sr',(1.3,12.5,2.3),(3.3,0,3.4),m,.25,3),e);kid(box('gr',(.22,13,1.9),(3.3,0,3.75),soft('gv',(.003,.003,.003)),0),e);kid(box('sc',(5.2,3.0,.1),(-1.2,3.2,2.62),soft('sg',(.020,.028,.022),.2),.05),e)
    for i in range(12):kid(box('kb',(1.05,.85,.25),(-2.7+1.45*(i%3),-.2-1.25*(i//3),2.68),soft('kk',(.20,.185,.165),.5),.08),e)
    return e
def S16():
    a,b=B['S16'],E['S16'];night(.14);bokeh(66,34,15,w=80);counter();nightlight(.95);reader((-8.0,1,0),-.12,'tap.png',on_=lambda t:1.4,ring=lambda t:2.6);swiper((8.0,1,0),.12)
    m=picture('bill',billpic(),.55,.10);n=24;o=grid('paper',lambda u,v:np.stack([9.8*(u-.5),5.9*(v-.5),.05+.25*np.abs(u-.5)**2*4+.05*np.sin(v*5)],1),n,n,m)
    move(o,lambda t:(lambda u:dict(loc=(7.4,-28+19.9*u,.02),rot=(0,0,math.radians(9-15*u))))(1-(1-sm(t,PAY[0]-.25,PAY[1]+.15))**1.7))
    cam([(a-.2,(-9.4,-28,16.5,-7.8,-1.2,1.6)),(a+.9,(-8.0,-28,16.5,-6.6,-1.2,1.6)),(PAY[0]-.25,(6.0,-36,23,7.4,-3.5,.9)),(b+.4,(6.9,-33.6,22.4,7.4,-3.9,.8))],40);P('good',(-8.0,-2.4,2.6));P('old',(10.2,1,5));P('bill',(0,2,.3),o)
# ================================================= the stripe comes off
PEEL=(w_('l16','leave')-.45,w_('l16','off')+.75)
def S17():
    a,b=B['S17'],E['S17'];art();night(.16);counter(-.2);bokeh(60,30,21,z=(10,40));light((-14,10,16),(0,0,0),(9,6),3400,(1,.74,.52));light((14,8,9),(0,0,0),(3,8),1500,(.45,.5,1));light((0,-12,14),(0,0,0),(10,4),1300,(1,.85,.72))
    slab('card',CW,CH,TH,.64,cardskin('bk',TEX+'clean.png',.03,.35,.34),soft('sd',(.62,.085,.05)),None,.03,10,None,(0,0,-TH));y0=CH/2-(140+190)/1620*CH;hw=1.27;n=140;st=Mat('stp');q=st.noise(70,3,.7,0,st.co((.1,1,1)));st.set(Base_Color=st.ramp(q,[(.3,(.010,.010,.011)),(.7,(.034,.033,.035))]),Roughness=.38,Coat_Weight=.3);V=np.zeros((n*2,3));o=obj('rib',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)],st,True);me=o.data;sol=o.modifiers.new('s','SOLIDIFY');sol.thickness=.035
    def shape(t):
        """the ribbon is pulled off from the right end: flat up to s0, then it rolls up over a round bend and flies back"""
        u=sm(t,*PEEL);L=CW-.05;s=np.linspace(0,L,n);s0=L*(1-1.12*u);r=1.15+.5*u;d=np.maximum(0,s-s0);th=np.minimum(d/r,math.pi*.93);x=-L/2+np.where(d>0,s0+r*np.sin(th),s);z=np.where(d>0,r*(1-np.cos(th)),0.);far=np.maximum(0,d-math.pi*.93*r);x=x+far*math.cos(math.pi*.93);z=z+far*math.sin(math.pi*.93);fly=sm(t,PEEL[0]+.80*(PEEL[1]-PEEL[0]),PEEL[1]+.45);z=z+fly*9+.022;x=x-fly*9
        P_=np.zeros((n*2,3));P_[0::2]=np.stack([x,np.full(n,y0-hw),z],1);P_[1::2]=np.stack([x,np.full(n,y0+hw)+0,z],1);me.vertices.foreach_set('co',P_.astype(np.float32).ravel());me.update()
    HOOK.append(shape);shape(a);P('stripe',(-2.,y0,.05));P('clean',(3.5,y0,.03))
    up=lambda t:(math.sin(math.radians(28)),math.cos(math.radians(28)),0);cam([(a-.4,(-1.6,-15.5,19.5,.3,.3,0)),(b+.4,(3.4,-14.5,18.5,.4,.3,0))],38,up)
# ================================================= tap or insert
INS=w_('l17','insert')-.12;TP=w_('l17','tap')-.10
def S18a():
    a,b=B['S18a'],E['S18a'];night(.13);bokeh(66,30,23);counter();nightlight(.9)
    on1=lambda t:.3+1.3*sm(t,TP,TP+.18);on2=lambda t:.3+1.3*sm(t,INS,INS+.18);r1=(-3.0,13.0,0);r2=(1.7,-4.6,0)
    reader(r1,math.radians(-14),'tap.png',on_=on1,ring=lambda t:.8+3.5*sm(t,TP,TP+.18));reader(r2,math.radians(12),'insert.png',on_=on2,ring=lambda t:.8,slot=lambda t:.3+7*sm(t,INS,INS+.18))
    def M4(loc,rz):return Matrix.Translation(loc)@Matrix.Rotation(rz,4,'Z')
    def tap(t):M=M4(r1,math.radians(-14))@Matrix.Translation(face(-3.0,2.3+7*(1-sm5(t,a-.2,TP+.12))))@Matrix.Rotation(RA,4,'X')@Matrix.Rotation(math.radians(-90),4,'Z')@Matrix.Translation((-CX*.5,-CY*.5,0));return dict(loc=M.to_translation(),rot=M.to_euler())
    def ins(t):M=M4(r2,math.radians(12))@Matrix.Translation((0,-RL/2-1.9-5.2*(1-sm5(t,a+.1,INS+.04)),.66))@Matrix.Rotation(math.radians(-90),4,'Z')@Matrix.Translation((-CX*.5,-CY*.5,0));return dict(loc=M.to_translation(),rot=M.to_euler())
    card(tap,.5,edge=lambda t:3*sm(t,TP,TP+.2),lines=lambda t:4*sm(t,TP,TP+.2));card(ins,.5,edge=lambda t:3*sm(t,INS,INS+.2),lines=lambda t:4*sm(t,INS,INS+.2))
    cam([(a-.4,(0,-35.5,33.5,.1,2.2,1.0)),(b+.4,(0,-33.5,32,.1,2.4,1.0))],42)
# ================================================= typed online
PH=((-4.4,-3.9),(7.0,8.8));WB=((0,5.0),(16.6,7.0));CDY=-2.5      # phone and page: middle, size
def S18b():
    a,b=B['S18b'],E['S18b'];art();night(.10);counter(0,.8);bokeh(66,20,25);light((-22,20,26),(0,0,2),(14,8),8000,(1,.62,.36));light((20,6,18),(0,0,2),(5,16),2500,(.42,.48,1));light((0,-24,24),(0,2,0),(12,6),1500,(1,.8,.65))
    (px,py),(pw,ph)=PH;slab('phone',pw,ph,.85,.95,soft('pg',(.006,.006,.008),.12),soft('ps',(.05,.05,.06),.3),None,.10,10,None,(px,py,0));quad('pscr',pw-.5,ph-.5,(px,py,.86),(0,0,0),emit('psc',(.16,.10,.16),.55))
    (wx,wy),(ww,wh)=WB;slab('page',ww,wh,.55,.5,soft('wg',(.006,.006,.008),.12),soft('ws',(.05,.05,.06),.3),None,.10,10,None,(wx,wy,0));quad('wscr',ww-.5,wh-.5,(wx,wy,.56),(0,0,0),emit('wsc',(.16,.10,.16),.55))
    c=card(lambda t:dict(loc=(4.6-CX*.5,CDY,.12),rot=(0,0,math.radians(3))),.5,skin=.0)
    P('card',(CX,CY,0),c);P('chip',(0,0,0),c);cam([(a-.4,(0,-10.6,44,.1,-.6,0)),(b+.4,(0,-12.6,42,.1,-.7,0))],42,UPY)
def scr(which,x,y):
    """picture position (0..1, y down) on phone or page -> place in space"""
    (cx,cy),(w,h)=PH if which=='phone' else WB;z=.87 if which=='phone' else .57;return (cx+(x-.5)*(w-.5),cy+(.5-y)*(h-.5),z)
