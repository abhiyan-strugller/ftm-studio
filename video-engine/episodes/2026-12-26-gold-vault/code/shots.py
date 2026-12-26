"""The storyboard as code. Every function builds one set in metres and says how things move at time t (seconds of the film)."""
from kit import *
END=FR/30;mid=lambda a,b:(e_(a)+s_(b))/2;H=.0
B=[0,mid('l1','l2'),mid('l3a','l3b'),mid('l3b','l4'),mid('l4','l5'),w_('l5','through')-.12,mid('l5','l6'),mid('l6','l7'),mid('l7','l8'),mid('l8','l9a'),mid('l9a','l9b'),mid('l9b','l10'),mid('l10','l11'),mid('l11','l12a'),mid('l13','l14'),END]
IDS=['S1','S2a','S2b','S3','S4a','S4b','S4c','S4d','S4e','S5a','S5b','S6a','S6b','S7','S8'];STEP=dict(S1=8,S2a=9,S2b=12,S3=8,S4a=8,S4b=9,S4c=6,S4d=8,S4e=6,S5a=8,S5b=12,S6a=10,S6b=8,S7=10,S8=6)
SHOT={k:(int(round(B[i]*30)),int(round(B[i+1]*30))) for i,k in enumerate(IDS)};PAD=5
def keys(k):
    if k in SUB:_,a,b,st=SUB[k];return [(a+i*st)/30 for i in range(math.ceil((b-a)/st)+1)]
    a,b=SHOT[k];a=max(0,a-PAD);b=min(FR-1,b+PAD);n=max(2,math.ceil((b-a)/STEP[k])+1);return [(a+i*STEP[k])/30 for i in range(n)]
def P(n,p,o=None):PTS[n]=(o,p)
# ---------------- S1 restricted gate, a street of gold behind it
def S1():
    world('interior',.10,(.002,.003,.006));g=gold('g',attr=True,rough=(.17,.33));st=steel('st',(.30,.33,.37),(.24,.42),scale=3);dk=paint('dk',(.045,.055,.07),.35);fl=steel('fl',(.10,.11,.13),(.12,.28),scale=2,bump=.02);b=bar('b',g,False)
    box('floor',(8,14,.1),(0,4,-.05),fl,0)
    hs=[random.Random(i).choice((44,52,58,60,49)) for i in range(20)]
    for s in(-1,1):
        x0=.92 if s>0 else -.92-3*(BL+.004);stack('w%d'%s,g,(x0,.55,.02),3,72,lambda i,j,s=s:hs[(j//12+(5 if s>0 else 0))%20]-(i*0),'x',3+s,src=b)
        for q in range(7):box('post',(.05,.05,2.75),(s*.90,.53+q*12*(BW+.003),1.37),st,.006)
        box('rail',(.05,6.2,.06),(s*.90,3.5,2.72),st,.008)
    stack('end',g,(-1.0,6.6,.02),8,3,lambda i,j:56-(i*7)%9,'x',9,src=b);bpy.data.objects.remove(b)
    box('hd',(3.6,.34,.62),(0,-.16,3.02),st,.03);[box('jb',(.62,.34,3.3),(s*1.50,-.16,1.65),st,.03) for s in(-1,1)]
    G=[]
    for s in(-1,1):
        p=box('gate%d'%s,(1.16,.10,2.72),(0,0,0),st,.012);kids=[box('rb',(1.02,.05,.07),(0,-.06,z),dk,.012) for z in(-1.15,-.62,-.10,.42,.95,1.2)]+[box('ed',(.06,.13,2.72),(-s*.55,-.02,0),dk,.01),box('gl',(.018,.02,2.5),(-s*.55,-.092,0),emit('r%d'%s,(1,.03,.015),9),0)]
        for x in(-.44,-.15,.15,.44):
            for z in(-.88,-.36,.16,.68):kids.append(cyl('rv',.017,.014,(x,-.05,z),st,.004,16,(math.pi/2,0,0)))
        for k in kids:k.parent=p
        G.append(p);move(p,lambda t,s=s:dict(loc=(s*(.97+.48*sm5(t,.10,2.7)),-.02,1.36)))
    quad('sign',1.62,.216,(0,-.362,3.03),(math.pi/2,0,0),picture('sg',TEX+'restricted.png',.4,2.6));box('sb',(1.74,.05,.32),(0,-.33,3.03),dk,.012)
    for s in(-1,1):cyl('bc',.07,.11,(s*1.18,-.36,2.93),emit('bcn',(1,.05,.02),14),.03,32);light((s*1.2,-.9,2.9),(s*.7,-.0,1.2),(.12,.12),16,(1,.06,.03))
    for y in(.9,2.4,3.9,5.4):light((0,y,2.95),(0,y,0),(1.0,.22),34,(1,.83,.58),True)
    light((0,-3.2,3.6),(0,0,1.2),(1.6,.5),26,(.55,.72,1));light((0,2,.4),(0,7,1.4),(1.4,.4),14,(1,.78,.5))
    camera(lambda t:((.16-.10*sm(t,0,5.6),-3.75+2.35*max(0,t/5.6)**1.15,1.42+.06*t/5.6),(-.02,3.,1.62-.02*t)),31)
# ---------------- S2 our bar lands on a scale
def scale_set():
    world('studio',.55,(.004,.008,.013),(.010,.018,.028),rot=40);hero=gold('hero',TEX+'stamp.png');ho=bar('hero',hero);st=steel('st',(.62,.65,.68),(.16,.30),(3,160,3),6);dk=paint('dk',(.028,.034,.042),.30);g=gold('g',attr=True)
    box('base',(.42,.32,.062),(0,.01,.031),dk,.014,4);box('plate',(.36,.22,.014),(0,.035,.079),st,.006,4);box('neck',(.30,.16,.016),(0,.035,.067),st,.003)
    box('disp',(.21,.012,.052),(0,-.156,.035),paint('d2',(.012,.014,.016),.2),.005,3,(math.radians(-14),0,0));q=quad('lcd',.178,.034,(0,-.1628,.0368),(math.radians(76),0,0),emit('lc',(.02,.10,.085),1.0))
    box('table',(6,6,.05),(0,0,-.025),steel('tb',(.10,.115,.13),(.20,.36),scale=5,bump=.03),0)
    b=bar('s',g,False)
    for i,(x,y,nx,ny,h) in enumerate(((-.95,1.05,3,4,9),(.30,1.15,3,4,13),(-.42,1.7,4,4,16),(1.2,.9,2,4,6),(-1.6,.8,2,4,5))):stack('b%d'%i,g,(x,y,0),nx,ny,lambda i_,j_,h=h:h-((i_*3+j_)%3),'x',i+4,src=b)
    bpy.data.objects.remove(b);Z=.0862
    light((-.9,-.5,1.1),(0,0,.1),(.5,.9),22,(1,.93,.82));light((.95,.25,.55),(0,0,.1),(.3,.9),16,(.60,.78,1));light((0,.9,1.4),(0,.2,.1),(1.4,.3),20,(1,.86,.62));light((0,2.2,1.6),(0,1.3,.2),(2,.5),30,(1,.75,.42))
    P('bar',(.07,-.02,.040),ho);P('q0',(-.089,-.017,0),q);P('q1',(.089,-.017,0),q);P('q2',(.089,.017,0),q);P('q3',(-.089,.017,0),q);return ho,Z
def S2a():
    ho,Z=scale_set();t1=s_('l3a')+.12
    def f(t):u=1-sm5(t,B[1]-.5,t1);return dict(loc=(0,.035,Z+.17*u),rot=(math.radians(9)*u,math.radians(-7)*u,math.radians(-28)*u+math.radians(3)))
    move(ho,f);camera(lambda t:(lambda u:((-.44+.30*u,-.86+.03*u,.50-.05*u),(0.0,.03,.070-.008*u)))((t-B[1])/(B[2]-B[1])),50)
def S2b():
    ho,Z=scale_set();move(ho,lambda t:dict(loc=(0,.035,Z),rot=(0,0,math.radians(3))));L=light((0,0,.5),(0,0,.1),(.04,.5),7,(1,.95,.85));move(L,lambda t:dict(loc=(-.32+.64*sm(t,B[2],B[3]),.0,.42),rot=(0,0,0)))
    camera(lambda t:(lambda u:((.30-.40*u,-.36-.05*u,.40+.02*u),(.012-.02*u,.034,.112),4-7*u))((t-B[2])/(B[3]-B[2])),46)
# ---------------- S3 a slice of the city: street, sea level, bedrock
def S3():
    world('sunset',.75,(.006,.012,.030),(.05,.10,.20),rot=120);R=random.Random(5);SEA=-9.14;VB=-24.4
    asp=concrete('asp',(.16,.17,.18),.3,False);soil=concrete('soil',(.36,.21,.11),.35);sand=concrete('sand',(.46,.33,.19),.45);rock=Mat('rock');n=rock.noise(.35,8,.72,.6);v=rock.vor(.5,'Distance');rock.set(Base_Color=rock.ramp(n,[(.3,(.02,.026,.036)),(.52,(.10,.115,.14)),(.72,(.27,.28,.30))]),Roughness=.6,Normal=rock.bump(rock.math('ADD',n,rock.math('MULTIPLY',v,.8)),.9,.5))
    def layers(x0,x1,y0,y1,top=0):
        for a,b,m in((0,-.7,asp),(-.7,SEA+.5,soil),(SEA+.5,-17,sand),(-17,VB,rock)):
            a=min(a,top)
            if a>b:box('ly',(x1-x0,y1-y0,a-b),((x0+x1)/2,(y0+y1)/2,(a+b)/2),m,.03,1)
    layers(-7.4,-5.2,-7,7);layers(5.2,14,-7,7);layers(-5.2,5.2,0,7);layers(-21,-7.4,-7,7,-15.2);box('rock',(33,14,14),(-2.5,0,VB-7),rock,.05,1)
    wa=Mat('water');wa.set(Base_Color=(.02,.17,.26),Roughness=.06,Emission_Color=(.01,.16,.24),Emission_Strength=.55,Normal=wa.bump(wa.noise(1.6,4),.25,.2));box('sea',(13.6,13.9,SEA+15.2),(-14.2,0,(SEA-15.2)/2),wa,0)
    hull=paint('hull',(.65,.08,.05),.3);wh=paint('wh',(.8,.8,.78),.3);h=box('hull',(3.4,1.3,.8),(-9.9,-4.2,SEA+.25),hull,.15,3,top=1.12);k=box('cab',(1.2,.9,.8),(-10.3,-4.2,SEA+1.0),wh,.06)
    def bd(x,y,w,d,h,c,lit,s):
        m=Mat('bd');tc=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],tc.inputs[0]);u=m.math('ADD',tc.outputs[0],tc.outputs[1]);cb=m.n.new('ShaderNodeCombineXYZ');m.l.new(u,cb.inputs[0]);m.l.new(tc.outputs[2],cb.inputs[1]);br=m.n.new('ShaderNodeTexBrick');br.offset=0;br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=s;br.inputs['Row Height'].default_value=s*1.35;br.inputs['Mortar Size'].default_value=s*.27;br.inputs['Mortar Smooth'].default_value=0;br.inputs['Bias'].default_value=-.15;br.inputs['Color1'].default_value=(1,.66,.28,1);br.inputs['Color2'].default_value=(.02,.03,.05,1);br.inputs['Mortar'].default_value=(0,0,0,1);m.l.new(cb.outputs[0],br.inputs['Vector']);w_=br.outputs['Fac'];m.set(Base_Color=m.mix(w_,(.03,.05,.08),m.ramp(m.noise(.8,5),[(.3,tuple(q*.7 for q in c)),(.7,c)])),Roughness=m.ramp(w_,[(0,.12),(1,.75)]),Emission_Color=br.outputs['Color'],Emission_Strength=lit);box('bd',(w,d,h),(x,y,h/2),m,.05,1);box('cor',(w+.4,d+.4,.35),(x,y,h),concrete('cor',c,1,False),.05)
    st=(.50,.44,.36);bd(0,2.2,10.2,8.6,15,st,1.5,1.15)
    for x,y,w,d,h,c in((8.6,3.5,4.6,6,23,(.20,.23,.28)),(13.2,4,4,6,16,(.32,.20,.15)),(9.5,-3.6,5,4,7,(.30,.27,.24))):bd(x,y,w,d,h,c,1.3,.8)
    wall=concrete('wl',(.42,.43,.45),.8,False);lamp=emit('lp',(1,.80,.50),7);sts=steel('sts',(.36,.40,.45),(.25,.4),scale=1)
    for i,z in enumerate((-.35,-4.4,-8.4,-12.4,-16.4)):
        box('fl',(10.4,7,.35),(0,-3.5,z),wall,.03,1)
        if i<4:
            box('lm',(3.6,.25,.08),(-1.9,-4.0,z-.28),lamp,0);light((-1.9,-4.2,z-.4),(-1.9,-4.2,z-4),(4,2),60,(1,.80,.52))
            for x in(-4.6,-1.0):box('col',(.35,.35,3.7),(x,-1.2,z-2.0),wall,.03)
            for q in range(5):box('cr',(R.uniform(.5,1.1),.8,R.uniform(.5,1.4)),(-4.2+q*1.25,-3.0+R.uniform(-1,1),z-3.25),paint('cr%d%d'%(i,q),R.choice(((.10,.20,.28),(.28,.15,.07),(.18,.20,.22),(.06,.17,.14))),.5),.03)
    box('sw',(.25,7,24.2),(2.35,-3.5,-12.2),wall,.03,1);box('sl',(.10,.10,24.2),(2.75,-5.2,-12.2),sts,0);box('sl',(.10,.10,24.2),(4.95,-5.2,-12.2),sts,0)
    box('vt',(7.5,7,.8),(-1.45,-3.5,-19.0),sts,.05);box('vs',(.8,7,5.0),(-4.8,-3.5,-21.9),sts,.05);box('vb',(10.4,7,.5),(0,-3.5,VB+.25),sts,.05);g=gold('g',attr=True,rough=(.2,.35));b=bar('s',g,False,3.2)
    for i in range(3):stack('v%d'%i,g,(-4.2+i*1.95,-6.2,VB+.5),2,9,lambda a,c,i=i:(17,23,14)[i]+(a*2+c)%3,'x',i,scale=3.2,src=b)
    light((-1.4,-5.2,-19.5),(-1.4,-4,-24),(5.5,2.5),330,(1,.80,.46));light((-1.4,-9,-20),(-1.4,-4,-23),(4,3),160,(1,.86,.6))
    car=box('car',(2.0,2.2,.18),(0,0,0),sts,.03);t2=box('ct',(2.0,2.2,.14),(0,0,2.9),sts,.03);bb=bar('hb',gold('hb'),True,6.2);cl=box('cl',(1.5,.2,.06),(0,-.6,2.8),emit('cle',(1,.92,.75),16),0)
    for o in(t2,bb,cl):o.parent=car
    bb.location=(0,-.3,.14);bb.rotation_euler=(0,0,.5);l=light((0,0,0),(0,0,-1),(1.6,1.4),420,(1,.86,.62));l.parent=car;l.location=(0,-.7,2.6);l.rotation_euler=(0,0,0);ta,tb=s_('l4')+.5,e_('l4')-.1
    zc=lambda t:1.2+(-23.6-1.2)*sm(t,ta,tb);move(car,lambda t:dict(loc=(3.85,-4.6,zc(t))));light((14,-24,14),(0,0,-4),(12,8),5200,(.62,.76,1));light((-20,-18,6),(0,0,-10),(8,8),2600,(1,.72,.46));light((4,-26,-20),(0,0,-22),(9,6),1500,(.75,.85,1))
    P('street',(-6.3,-7,0));P('sea',(-8.6,-7,SEA));P('rock',(1.2,-7.0,VB-1.3));P('vault',(-1.4,-7,-19.0));P('car',(0,-1,1.4),car)
    for k in range(9):P('d%d'%k,(5.2,-7.02,-3.048*k))
    ts=w_('l4','sea')+.15;u1=lambda t:sm(t,ts,tb+.2);u0=lambda t:sm(t,ta,tb)
    camera(lambda t:(lambda z:((6.0-2.4*u0(t)-2.0*u1(t),-39+11*u1(t),z+7.6-4.4*u0(t)),(-2.5+1.7*u1(t),-2,z+.6+1.0*u0(t))))(zc(t)),36)
# ---------------- S4 the door that is a cylinder
CR,CH=1.50,2.74
def door_set(slice_z=None,quarter=True,warm=1.):
    world('studio',.75,(.004,.007,.012),(.012,.020,.032),rot=20);st=steel('cy',(.60,.63,.67),(.14,.27),(1,1,30),5,.04);fr=paint('fr',(.05,.115,.155),.32,2);co=concrete('cc',(.50,.44,.38),2.2);br=steel('br',(.86,.56,.22),(.16,.28),scale=9);dk=steel('dk',(.16,.18,.21),(.2,.36),scale=4);inn=steel('inn',(.42,.45,.49),(.18,.32),(1,1,18),5)
    c=cyl('door',CR-.03,CH,(0,0,0),st,.02,192,r2=CR,bseg=3);cut(c,box('p',(.80,4,2.10),(0,0,.12+1.05),inn,.06,3))
    f=box('frame',(5.0,4.4,3.75),(0,0,1.40),fr,.03);cut(f,cyl('h',CR+.012,CH+.06,(0,0,-.0),dk,0,192,r2=CR+.042));cut(f,box('pp',(.84,6,2.14),(0,0,.11+1.07),dk,.05,3))
    if quarter:cut(f,box('q',(3,2.6,4),(1.5+.0,-1.3-.0,2.0+.0),co,0))
    if slice_z:
        for o,m in((c,paint('cs',(.40,.47,.53),.38,6,.8)),(f,co)):cut(o,box('sl',(9,9,4),(0,0,slice_z+2),m,0))
    else:
        for z in(.07,CH-.09):r=torus('ring',CR-.008+.0*z,.022,(0,0,z),br,seg=160);r.parent=c
        for k in range(28):
            a=2*math.pi*(k+.5)/28
            if min(abs(math.sin(a-math.pi/2)),abs(math.sin(a+math.pi/2)))*CR<.56 and abs(math.cos(a))<.4:continue
            for z in(.30,CH-.34):q=cyl('rv',.030,.026,((CR-.026)*math.cos(a),(CR-.026)*math.sin(a),z),br,.008,20,(0,math.pi/2,a));q.parent=c
    box('floor',(30,30,.1),(0,0,-.525),steel('fl',(.085,.095,.11),(.18,.34),scale=2,bump=.03),0)
    g=gold('g',attr=True);b=bar('s',g,False);stack('back',g,(-1.3,4.1,.10),10,3,lambda i,j:30+(i*5+j)%9,'x',2,src=b);bpy.data.objects.remove(b);box('gf',(3.4,2.4,.6),(0,3.6,-.2),dk,.01)
    light((0,3.2,2.9),(0,4.0,.8),(2.2,.5),70*warm,(1,.80,.48));light((0,2.6,1.9),(0,-3,1.0),(.7,.5),26*warm,(1,.78,.46));P('steel',(CR*.72,-CR*.70,1.75),c);P('pass',(0,-1.45,1.5),c);P('frame',(-1.8,-2.2,2.2));P('conc',(1.9,0,2.6));return c,f
def rig(k=1.):
    light((3.6,-4.8,5.2),(.4,-.4,1.2),(2.2,2.2),300*k,(.86,.93,1));light((-4.6,-4.4,2.6),(0,-1,1.2),(1.0,2.6),120*k,(1,.70,.42));light((4.4,1.5,3.6),(1,0,1.6),(.6,2.4),110*k,(.48,.72,1))
def S4a():
    c,f=door_set();rig(.8);light((0,-3.6,2.6),(0,-1.5,1.),(1.2,.6),46,(.62,.78,1));camera(lambda t:(lambda u:((.05-.05*u,-5.3+2.0*u,1.36),(0,3.5,1.22),1.2*(1-u)))((t-B[4])/(B[5]-B[4])),34)
def S4b():
    c,f=door_set();rig();camera(lambda t:(lambda u:((6.6-1.5*u,-7.3-.5*u,3.9-1.0*u),(.12,-.2,.95+.02*u)))((t-B[5])/(B[6]-B[5])),35)
QT=(w_('l6','whole')-.05,w_('l6','turn')+.35)
def S4c():
    c,f=door_set(slice_z=1.25,quarter=False,warm=1.5);rig(.9);pl=emit('pl',(1,.70,.25),2.2);s1=box('s1',(.10,2.2,.012),(0,-2.75,.125),pl,0);[box('f1',(.84,3.4,.1),(0,-3.8,.05),paint('ff',(.05,.06,.07),.35),.01)]
    move(c,lambda t:dict(rot=(0,0,-math.pi/2*sm5(t,*QT))));PTS['gap']=(c,(0,-1.0,1.25));PTS['wall']=(None,(CR+.5,0,1.25));PTS['mid']=(None,(0,0,1.25));PTS['way']=(None,(0,-2.9,.2))
    camera(lambda t:(lambda u:((2.9-1.7*u,-5.6+.9*u,7.3+.4*u),(.05,-.18,.72),5-7*u))((t-B[6])/(B[7]-B[6])),36)
DT=(w_('l7','drops')-.08,w_('l7','inch')+.10);GAPZ=.0095
def S4d():
    world('studio',.42,(.003,.004,.007),(.008,.012,.02),rot=60);st=steel('cy',(.60,.63,.67),(.13,.24),(2,2,60),24,.03);dk=steel('dk',(.20,.225,.26),(.2,.34),(60,2,2),30,.03);br=steel('br',(.90,.58,.22),(.15,.26),scale=40);co=concrete('cc',(.50,.44,.38),16);n=720
    c=revolve('door',[(1.3,0),(CR-.036,0),(CR-.031,.002),(CR-.0295,.006),(CR-.029,.05),(CR-.0288,.055),(CR-.0288,.0),(CR-.026,.20),(CR-.02,.9)][:5]+[(CR-.027,.18),(CR-.015,.9)],st,n);br1=revolve('b1',[(CR-.030,.066),(CR-.0205,.068),(CR-.0195,.072),(CR-.0195,.086),(CR-.0205,.090),(CR-.030,.092)],br,n);br1.parent=c
    revolve('seat',[(1.2,0),(CR-.0355,0),(CR+.004,.0008),(CR+.006,.0025),(CR+.006,.0135),(CR+.008,.0155),(CR+.058,.0155),(CR+.060,.0135),(CR+.060,-.30)],dk,n);revolve('cs',[(CR+.060,.004),(CR+.40,.004),(CR+.40,-.3)],co,n)
    for k in range(-9,10):a=-math.pi/4+k*.052;cyl('bt',.0095,.007,((CR+.033)*math.cos(a),(CR+.033)*math.sin(a),.0152),br,.002,6)
    gl=revolve('glow',[(1.36,.0002),(1.36,.03)],emit('gw',(1,.60,.18),60),240);move(c,lambda t:dict(loc=(0,0,GAPZ*(1-sm(t,*DT)))))
    d=Vector((math.cos(-math.pi/4),math.sin(-math.pi/4),0));q=Vector((-d.y,d.x,0));w=lambda r,s,z:tuple(d*r+q*s+Vector((0,0,z)));light(w(2.1,-.5,.6),w(1.5,0,.03),(.5,.3),7,(.80,.90,1));light(w(1.75,.6,.30),w(1.5,0,.03),(.2,.5),3.2,(1,.75,.48));light(w(1.9,.0,.9),w(1.5,0,0),(.6,.1),4,(.9,.95,1))
    P('gap',w(CR-.03,-.02,.004));P('up',w(CR-.025,.035,.045),c);P('dn',w(CR+.030,.035,.0155))
    camera(lambda t:(lambda u:(w(CR+.335-.05*u,-.15+.09*u,.120-.015*u),w(CR-.03,.004,.0215),-2+2*u))((t-B[7])/(B[8]-B[7])),50)
BT=(w_('l8','keep')-.05,w_('l8','shut')+.10)
def S4e():
    world('studio',.5,(.004,.006,.010),(.012,.018,.026),rot=-30);st=steel('st',(.55,.58,.62),(.16,.30),(1,40,40),10,.04);dk=paint('dk',(.05,.085,.11),.3,8);br=steel('br',(.88,.58,.22),(.15,.28),scale=18);da=picture('da',TEX+'dial.png',.25);ink=paint('ink',(.02,.02,.025),.25);red=paint('red',(.6,.04,.02),.25)
    box('back',(1.4,.10,1.9),(0,.12,0),dk,.02);box('case',(.92,.05,.40),(0,.05,.24),st,.02,3);box('ins',(.86,.02,.34),(0,.022,.24),dk,.01)
    for i,x in enumerate((-.285,0,.285)):
        rx=(math.pi/2,0,0);cyl('d',.118,.02,(x,.02,.24),br,.006,96,rx);quad('f',.222,.222,(x,-.0012,.24),rx,da) if 0 else None;D=[(0,0,0)]+[(.105*math.cos(a*math.pi/40),.105*math.sin(a*math.pi/40),0) for a in range(80)];o=obj('face',D,[(0,k+1,(k+1)%80+1) for k in range(80)],da,False,uv=[(.5+p[0]/.23,.5+p[1]/.23) for p in D]);o.location=(x,-.0015,.24);o.rotation_euler=rx;torus('bz',.112,.0085,(x,-.004,.24),br,rx)
        for L,wd,sp,m,z in((.088,.007,.95,ink,-.010),(.058,.010,.14,red,-.007)):
            hd=box('hand',(wd,.003,L),(0,0,L/2-.008),m,.001,1);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);hd.parent=e;move(e,lambda t,x=x,sp=sp,i=i,z=z:dict(loc=(x,z,.24),rot=(0,(t-B[8])*sp*1.4+i*1.9+sp,0)))
        cyl('hub',.011,.012,(x,-.006,.24),br,.003,24,rx)
    for x,z,r,n,di,ph in((-.34,-.085,.085,20,1,0),(-.182,-.045,.078,18,-20/18,.10),(-.035,-.10,.080,19,20/19,.05),(.105,-.045,.071,17,-20/17,.0),(.245,-.095,.079,19,20/19,.1),(.375,-.03,.066,16,-20/16,.0)):
        g=gear('g',r,n,.018,br if di>0 else st,(x,.05,z));move(g,lambda t,x=x,z=z,di=di,ph=ph:dict(loc=(x,.052,z),rot=(math.pi/2,-ph-di*(t-B[8])*1.0,0)));cyl('ax',.013,.05,(x,.055,z),st,.004,24,(math.pi/2,0,0))
    box('sock',(.30,.16,.44),(.50,-.0,-.44),st,.02,3);box('guide',(.22,.15,.44),(-.36,.0,-.44),st,.02,3)
    for i,z in enumerate((-.32,-.44,-.56)):
        b=cyl('bolt',.043,.62,(0,0,0),br if i==1 else st,.010,64,bseg=3);move(b,lambda t,z=z,i=i:dict(loc=(-.52+.30*sm(t,BT[0]+i*.07,BT[1]+i*.07)-.10,-.02,z),rot=(0,math.pi/2,0)));cyl('hole',.050,.012,(.355,-.02,z),paint('hk',(.01,.01,.012),.6),.002,48,(0,-math.pi/2,0));torus('hr',.052,.007,(.350,-.02,z),br,(0,math.pi/2,0),48)
    light((-.9,-1.2,1.0),(0,0,.1),(.5,.8),30,(1,.90,.76));light((1.0,-.9,.3),(0,0,-.1),(.3,1.0),18,(.55,.76,1));light((0,-1.0,-1.0),(0,0,-.3),(1.2,.2),9,(1,.75,.5));P('clock',(.285,-.01,.33));P('bolt',(.10,-.06,-.44));camera(lambda t:(lambda u:((-.55+.45*u,-1.95+.18*u,.30-.12*u),(-.005,0,-.118),1.5-1.5*u))((t-B[8])/(B[9]-B[8])),37)
# ---------------- S5 the compartments
def cage(x,y,no,h,mat,g,b,seed,plate=True,open_=0):
    """a steel room along the wall on the right; the door is a lattice of round bars; y = near edge, 1.25 wide"""
    W=1.25;T=[Matrix.Translation((x,y+.09+k*.085,1.30)) for k in range(14)];rb=cyl('rb',.0085,2.32,(0,0,-1.16),mat,0,10);bpy.context.view_layer.update();T=[m@Matrix.Translation((0,0,-1.16)) for m in T];o=merge('bars',rb,T,mat,False);bpy.data.objects.remove(rb)
    for z in(.14,.90,1.70,2.46):box('rl',(.030,W-.08,.045),(x,y+W/2,z),mat,.006)
    stack('p%s'%no,g,(x+.12,y+.10,.04),3,13,lambda i,j,h=h,s=seed:max(3,h+[0,-1,1,2,0,-2,1][(i*3+j//3+s)%7]),'x',seed,src=b)
    if plate:quad('pl',.30,.20,(x-.022,y+W/2,1.98),(math.pi/2,0,-math.pi/2),picture('n%s'%no,TEX+f'n{no}.png',.35));box('pb',(.012,.33,.23),(x-.012,y+W/2,1.98),mat,.004)
def S5a():
    world('interior',.25,(.002,.003,.005));g=gold('g',attr=True,rough=(.17,.33));st=steel('st',(.55,.58,.62),(.22,.38),scale=4);wl=paint('wl',(.10,.19,.24),.4,2);b=bar('b',g,False);bpy.context.view_layer.update();box('floor',(9,14,.1),(0,3,-.05),steel('fl',(.12,.13,.145),(.12,.26),scale=2,bump=.02),0)
    for i in range(7):
        y=-1.6+i*1.33;cage(.82,y,38+i,(26,38,17,31,44,22,35)[i],st,g,b,i);box('pt',(1.5,.075,2.75),(1.55,y-.04,1.37),wl,.008);box('tp',(1.6,1.33,.10),(1.6,y+.62,2.76),wl,.01);light((1.35,y+.62,2.66),(1.2,y+.62,0),(.5,.6),75,(1,.80,.50));box('bl',(.16,.16,.05),(.96,y+.62,2.68),emit('be',(1,.86,.62),15),.02)
        box('lw',(.12,1.27,2.7),(-1.35,y+.62,1.35),wl,.02);box('lr',(.04,1.0,.05),(-1.27,y+.62,1.05),st,.01)
        for r in range(3):cyl('lv',.02,.012,(-1.288,y+.1+r*.52,2.3),st,.004,16,(0,math.pi/2,0))
    box('end',(4,.2,3),(0,7.9,1.5),wl,.02);bpy.data.objects.remove(b)
    cart=box('cart',(.44,.72,.05),(0,0,0),st,.01);hb=bar('hero',gold('hero',TEX+'stamp.png'),True,1.55);K=[box('lg',(.03,.03,.62),(sx*.18,sy*.31,-.34),st,.004) for sx in(-1,1) for sy in(-1,1)]+[box('sh',(.42,.70,.03),(0,0,-.5),st,.006),box('hn',(.40,.03,.03),(0,-.42,.22),st,.01),hb]
    for s in(-1,1):K.append(box('hp',(.03,.03,.28),(s*.185,-.40,.1),st,.006))
    for sx in(-1,1):
        for sy in(-1,1):K.append(cyl('wh',.055,.03,(sx*.18-.015,sy*.31,-.66),paint('rb',(.02,.02,.022),.6),.008,32,(0,math.pi/2,0)))
    for k in K:k.parent=cart
    hb.location=(0,.02,.026);hb.rotation_euler=(0,0,math.pi/2+.10);yc=lambda t:.10+2.35*sm(t,B[9]-.9,B[10]-.5);move(cart,lambda t:dict(loc=(-.16,yc(t),.735)));light((-.5,-1.8,2.6),(0,1,.8),(.8,.8),70,(.60,.78,1));light((-.9,3,2.7),(.2,3,.5),(.5,4),150,(.75,.86,1))
    P('bar',(0,.0,.09),cart);P('n40',(.80,-1.6+2*1.33+.625,1.98));camera(lambda t:(lambda u:((-.70+.06*u,-1.55+1.65*u,1.62-.06*u),(.22+.05*u,1.9+1.9*u,1.06)))((t-B[9])/(B[10]-B[9])),30)
def S5b():
    world('studio',.8,(.004,.004,.006),(.012,.010,.010),rot=70);st=steel('st',(.42,.45,.49),(.18,.32),(2,2,26),9);dk=paint('dk',(.045,.06,.075),.32,7);br=steel('br',(.88,.58,.22),(.15,.27),scale=22);ch=steel('ch',(.72,.74,.76),(.10,.2),scale=20);g=gold('g',attr=True);b=bar('s',g,False);b.data.materials.clear()
    wt=paint('wt',(.92,.90,.82),.4);rx=(math.pi/2,0,0);T=[Matrix.Translation((-.80+k*.10,0,-.95)) for k in range(17)];rb=cyl('rb',.011,1.95,(0,0,0),st,0,20);merge('bars',rb,T,st,False);bpy.data.objects.remove(rb);[box('rl',(1.7,.034,.05),(0,0,z),st,.008) for z in(-.62,.62)]
    stack('gold',g,(-.95,.42,-.95),7,3,lambda i,j:22+(i*5+j*2)%6,'x',4,src=b);bpy.data.objects.remove(b);box('plate',(.60,.05,.56),(.0,-.035,-.02),dk,.016,3);box('pl2',(.55,.012,.51),(0,-.064,-.02),paint('pt',(.13,.25,.31),.34,6),.01)
    for i,x in enumerate((-.135,.135)):
        torus('dr',.098,.008,(x,-.074,.115),ch,rx);D=cyl('dl',.092,.030,(0,0,0),dk,.006,96,bseg=3);kn=cyl('kn',.040,.030,(0,0,.030),ch,.006,32);kn.parent=D
        for k in range(50):q=box('tk',(.0022 if k%5 else .0045,.012 if k%5 else .020,.002),(.080*math.sin(k*math.pi/25),.080*math.cos(k*math.pi/25),.0302),wt,0,1,(0,0,-k*math.pi/25));q.parent=D
        for k in range(12):q=box('kr',(.008,.006,.026),(.040*math.sin(k*math.pi/6),.040*math.cos(k*math.pi/6),.047),ch,.002,1,(0,0,-k*math.pi/6));q.parent=D
        move(D,lambda t,x=x,i=i:dict(loc=(x,-.070,.115),rot=(math.pi/2,(1 if i else -1)*(1.7*sm(t,B[10]-.2+i*.5,B[10]+1.2+i*.5)-.9*sm(t,B[10]+1.6+i*.4,B[10]+2.6+i*.4)),0)))
        P('dial%d'%i,(x,-.102,.17))
    box('hasp',(.06,.03,.10),(-.13,-.08,-.10),ch,.008);box('pk',(.115,.045,.10),(-.13,-.112,-.225),br,.014,3);torus('sk',.036,.0085,(-.13,-.112,-.175),ch,rx,48,16,math.pi);[cyl('sl',.0085,.03,(-.13+s*.036,-.112,-.195),ch,0,16) for s in(-1,1)];cyl('ky',.010,.004,(-.13,-.1335,-.232),dk,.001,20,rx);P('pad',(-.10,-.135,-.225))
    cyl('seal',.040,.012,(.13,-.078,-.205),paint('rd',(.62,.05,.03),.3,20),.005,48,rx,bseg=3);torus('sr',.029,.003,(.13,-.0905,-.205),paint('rd2',(.75,.09,.05),.3),rx,48);torus('wr',.055,.0025,(.13,-.075,-.150),ch,rx,48);P('seal',(.135,-.092,-.20))
    wrn=emit('bulb',(1,.72,.34),16);bu=revolve('bulb',[(0,-.062),(.018,-.060),(.034,-.050),(.043,-.034),(.045,-.018),(.040,0),(.028,.020),(.018,.036),(.016,.05)],wrn,48);bu.location=(.02,.20,.52);cyl('sc',.018,.055,(.02,.20,.565),br,.004,32);cyl('wi',.004,.8,(.02,.20,.62),dk,0,12);P('bulb',(.02,.17,.50));light((.02,.17,.46),(.02,.3,-.5),(.1,.1),14,(1,.72,.38))
    light((-.8,-1.1,.9),(0,0,0),(.5,.7),26,(1,.92,.80));light((.9,-.8,.1),(0,0,0),(.3,.9),11,(.55,.76,1));light((0,.1,1.2),(0,.7,-.3),(1.4,.5),20,(1,.8,.5));camera(lambda t:(lambda u:((.40-.42*u,-1.62+.12*u,.02+.10*u),(0,0,.045+.03*u),-1.5+1.5*u))((t-B[10])/(B[11]-B[10])),42)
# ---------------- S6 many owners; a payment is a bar that changes rooms
def rooms():
    world('studio',.30,(.004,.008,.014),(.010,.018,.030),rot=10);g=gold('g',attr=True);wl=paint('wl',(.055,.12,.155),.36,3);tp=steel('tp',(.60,.63,.67),(.2,.34),scale=5);fl=steel('fl',(.11,.125,.14),(.16,.30),scale=3,bump=.02);b=bar('s',g,False);box('floor',(16,16,.1),(0,2,-.05),fl,0);n=0
    for r in range(4):
        for c in range(5):
            x,y=(c-2)*1.10,r*1.45;H_=(9,13,7,11,15,6,12,8,14,10,5,9,16,7,12,8,11,13,6,10)[(r*5+c)%20]
            if (r,c)==(0,1):H_=8
            if (r,c)==(0,2):H_=7
            for sx in(-1,1):box('w',(.05,1.0,.56),(x+sx*.50,y,.28),wl,.008);box('t',(.056,1.0,.012),(x+sx*.50,y,.566),tp,.003)
            box('w',(1.05,.05,.56),(x,y+.5,.28),wl,.008);box('t',(1.056,.056,.012),(x,y+.5,.566),tp,.003);box('w',(1.05,.05,.24),(x,y-.5,.12),wl,.008);box('t',(1.056,.056,.012),(x,y-.5,.246),tp,.003)
            stack('g%d'%n,g,(x-.39,y-.13,0),3,6,lambda i,j,h=H_:h-[0,1,0,2,1][(i*2+j)%5],'x',n+3,src=b)
            if r<2 and 0<=(r*5+c)<9:quad('lb',.62,.16,(x,y-.527,.125),(math.pi/2,0,0),picture('c%d'%n,TEX+'c'+'DABECFGHI'[n]+'.png',.4,.25))
            n+=1
    bpy.data.objects.remove(b)
def S6a():
    rooms();light((-3,-3,5),(0,1.5,0),(2.5,2.5),330,(1,.90,.74));light((4,1,3.5),(0,1,0),(1,3),170,(.5,.73,1));light((0,7,4),(0,3,0),(5,1),260,(1,.8,.52));P('g1',(0,1.45,.45));camera(lambda t:(lambda u:((2.7-2.0*u,-3.4+.35*u,4.5-.5*u),(.15-.25*u,1.75-.35*u,.0),4-4*u))((t-B[11])/(B[12]-B[11])),32)
MT=(w_('l11','pays')-.1,w_('l11','next')+.30)
def S6b():
    rooms();hb=bar('hero',gold('hero',TEX+'stamp.png'),True,1.7);x0,x1=-1.10,0.
    def f(t):u=sm5(t,*MT);a=sm(t,MT[0]-.9,MT[0]);d=sm(t,MT[1],MT[1]+.25);return dict(loc=(x0+(x1-x0)*u,-.33,.02+(.40+.42*math.sin(math.pi*u))*a*(1-d)+.0),rot=(0,math.radians(14)*math.sin(math.pi*2*u),.06+math.radians(8)*math.sin(math.pi*u)))
    move(hb,f);light((-3,-3,4),(-.4,0,0),(2,2),230,(1,.90,.74));light((3,-1,3),(0,0,0),(.8,2.4),110,(.5,.73,1));light((0,5,4),(0,1.5,0),(5,1),240,(1,.8,.52));P('bar',(0,0,.05),hb);P('A',(-1.1,-.53,.125));P('B',(0,-.53,.125));camera(lambda t:(lambda u:((-1.45+.75*u,-3.0+.15*u,2.05-.15*u),(-.56+.06*u,.02,.22)))((t-B[12])/(B[13]-B[12])),35)
# ---------------- S7 the dollar in your pocket; the bar leaves, the shopping arrives
OUT=(w_('l12a','gold')-.05,w_('l12a','back')+.75);SH=s_('l13')-.35
def S7():
    world('courtyard',.55,(.035,.022,.014),(.11,.072,.042),rot=200);wd=Mat('wood');v=wd.co((1.2,14,8));n=wd.noise(3,8,.7,.8,v);wd.set(Base_Color=wd.ramp(n,[(.28,(.11,.045,.018)),(.5,(.27,.125,.05)),(.72,(.42,.22,.10))]),Roughness=.36,Normal=wd.bump(n,.12,.002));box('table',(5,3,.05),(0,.7,-.025),wd,0);box('wall',(7,.1,4),(0,2.1,1.5),paint('wa',(.05,.16,.19),.7,1),0)
    nt=picture('note',TEX+'note.png',.55);N=24;V=[];U=[];F=[];W_,H_=.300,.131
    for j in range(9):
        for i in range(N+1):u=i/N;w=j/8;V.append(((u-.5)*W_,.010*math.cos((u-.5)*5)+.006*w*w,(w)*H_));U.append((u,w))
    for j in range(8):
        for i in range(N):a=j*(N+1)+i;F.append((a,a+1,a+N+2,a+N+1))
    o=obj('note',V,F,nt,True,uv=U);move(o,lambda t:dict(loc=(0,-.045,.003),rot=(math.radians(-13+2.2*math.sin((t-OUT[0])*7)*math.exp(-max(0,t-OUT[0])*1.6)*(t>OUT[0])),0,math.radians(-5))));[box('clip',(.018,.05,.018),(x,-.035-x*.09,.009),paint('ck',(.03,.03,.035),.3),.004) for x in(-.118,.118)]
    E0=bpy.data.objects.new('pile',None);bpy.context.collection.objects.link(E0);gg=gold('g2')
    for k,(x,z) in enumerate(((-.108,0),(.0,0),(.108,0),(-.054,1),(.054,1),(0,2))):q=bar('pb%d'%k,gg,True,1.62);q.location=(x*1.30,0,z*.0655);q.rotation_euler=(0,0,math.pi/2+.02*(k%3-1));q.parent=E0
    move(E0,lambda t:dict(loc=(.0+1.7*sm(t,*OUT)**1.6,.30,.0),rot=(0,0,math.radians(-3))))
    pp=paint('mk',(.86,.88,.90),.42,14,.95);bl=paint('mb',(.05,.22,.55),.4);rd=paint('ap',(.62,.045,.03),.18,16,.6);crust=Mat('cr');cn=crust.noise(9,6,.6);crust.set(Base_Color=crust.ramp(cn,[(.3,(.36,.15,.045)),(.7,(.66,.36,.13))]),Roughness=.55,Normal=crust.bump(crust.noise(60,4),.3,.003))
    m=box('milk',(.085,.085,.17),(0,0,0),pp,.004);ro=obj('roof',[(-.0425,-.0425,.17),(.0425,-.0425,.17),(.0425,.0425,.17),(-.0425,.0425,.17),(-.0425,0,.212),(.0425,0,.212)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],bl,False);fn=box('fin',(.085,.006,.024),(0,0,.218),bl,.001);bd=box('band',(.0862,.0862,.05),(0,0,.075),bl,.004);bk='milk'
    for q in(ro,fn,bd):q.parent=m;q.location.z-=.085
    br=box('bread',(.24,.105,.115),(0,0,.058),crust,.045,8);ap=revolve('apple',[(0,.014),(.012,.006),(.026,.004),(.038,.018),(.043,.040),(.038,.062),(.024,.074),(.010,.070),(0,.062)],rd,64);sk=cyl('stk',.002,.022,(0,0,.064),paint('sk',(.10,.05,.02),.6),0,10,(.25,0,0));sk.parent=ap;eg=paint('eg',(.80,.60,.43),.45,30,.93);E_=[revolve('egg',[(0,0),(.012,.003),(.020,.014),(.022,.026),(.018,.042),(.010,.052),(0,.056)],eg,48) for _ in range(2)]
    K_=(1.03,1.20,1.25,1.15,1.15)
    for i,(q,x,y,r,z) in enumerate(((m,-.10,.20,.3,.085),(br,.085,.21,-.12,.058),(ap,.165,.045,0,0),(E_[0],-.19,.06,0,0),(E_[1],-.225,.11,0,0))):
        move(q,lambda t,x=x,y=y,r=r,i=i,z=z:(lambda u:dict(loc=((x-1.6*(1-u)),y,z*K_[i]),scale=(K_[i],)*3,rot=(0,0,r)))(sm(t,SH-.45+i*.10,SH+.75+i*.10)))
    light((-1.0,-.8,1.3),(0,.05,.08),(.9,.9),44,(1,.90,.74));light((1.1,.3,.8),(0,.1,.1),(.4,1.0),12,(.62,.80,1));light((0,1.5,1.9),(0,.4,0),(2.4,.4),40,(1,.78,.5));P('note',(.09,-.01,.115),o);P('bar',(.10,-.17,.14),E0)
    camera(lambda t:(lambda u:((-.26+.38*u,-1.04+.06*u,.44-.05*u),(0,.06,.090)))((t-B[13])/(B[14]-B[13])),53)
SUB=dict(S7x=('S7',int((OUT[0]+.35)*30),int((OUT[1]+.02)*30),4),S7y=('S7',int((SH-.42)*30),int((SH+1.05)*30),4))      # denser keys where things move fast
S7x=S7y=S7
_qa,_qb=int(QT[0]*30)-1,math.ceil(QT[1]*30)+1;_qm=(_qa+_qb)//2;SUB['S4cx']=('S4c',_qa,_qm,1);SUB['S4cy']=('S4c',_qm,_qb,1);S4cx=S4cy=S4c      # the turn of the cylinder: every frame rendered, no in-betweens (edges broke up at 6-frame spacing)
# ---------------- S8 next time: inside a cash machine
def S8():
    world('studio',.5,(.003,.006,.012),(.008,.016,.030),rot=80);st=steel('st',(.50,.54,.58),(.16,.3),(1,30,30),12);dk=paint('dk',(.03,.045,.06),.32,9);rb=paint('rb',(.035,.035,.04),.6,40);cy=emit('cy',(.05,.75,1),10);rd=emit('rd',(1,.08,.04),18);nt=picture('note',TEX+'note.png',.5,.12);wt=paint('wt',(.75,.80,.82),.5);W=.26
    for s in(-1,1):
        if s<0:box('sd',(.02,.9,1.3),(-W/2-.05,.05,.10),dk,.006)
    box('bk',(.4,.02,1.3),(0,.5,.10),dk,.004);box('fr',(.40,.035,.10),(0,-.40,.315),st,.012);box('fr',(.40,.035,.16),(0,-.40,.125),st,.012);box('slot',(.30,.012,.006),(0,-.422,.262),cy,.001);box('slot',(.30,.012,.006),(0,-.422,.207),cy,.001)
    path=[(.18,-.27),(.18,-.12),(.17,0.0),(.10,.10),(0.0,.165),(-.12,.20),(-.25,.225),(-.40,.235),(-.60,.235)];Q=np.array(path);seg=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];TT=np.linspace(0,seg[-1],200);from scipy.interpolate import CubicSpline;cs=CubicSpline(seg,Q)
    pos=lambda s:cs(min(seg[-1]-.001,max(.0,s)))
    R_=[]
    for i,s in enumerate(np.linspace(.07,seg[-1]-.20,5)):
        p,d=cs(s),cs(s,1);d/=np.hypot(*d);n_=np.array((-d[1],d[0]))
        for sg,r in((1,.017),(-1,.026)):
            c=p+n_*sg*(r+.0015);ax=[cyl('ro',r,.035,(x,0,0),rb,.004,40) for x in((-.09,-.02,.05) if sg<0 else (-.02,))]
            e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e)
            for k,a in enumerate(ax):a.parent=e;a.location=(0,0,-.10+k*.085 if sg<0 else -.0175)
            sh=cyl('sh',.008,.30,(0,0,-.15),st,.001,16);sh.parent=e
            for k in range(3 if sg<0 else 1):
                for h_ in(0,1,2):mk=box('mk',(.006,.006,.036),((r-.0015)*math.cos(h_*2.09),(r-.0015)*math.sin(h_*2.09),(-.10+k*.085 if sg<0 else -.0175)+.0175),wt,0);mk.parent=e
            e.rotation_mode='ZYX';move(e,lambda t,c=c,sg=sg:dict(loc=(0,float(c[0]),float(c[1])),rot=(sg*t*3.0,math.pi/2,0)))
    box('cas',(.30,.24,.26),(0,.18,-.44),st,.012);ln=Mat('ln');sx=ln.n.new('ShaderNodeSeparateXYZ');ln.l.new(ln.tc.outputs['Object'],sx.inputs[0]);wv=ln.math('FRACT',ln.math('MULTIPLY',sx.outputs[2],260.));ln.set(Base_Color=ln.ramp(wv,[(.2,(.30,.40,.34)),(.6,(.74,.80,.70))]),Roughness=.7);box('stk',(.24,.105,.05),(0,.18,-.285),ln,.001,1)
    T0=B[14]-1.9;v=.30;NN=13;L_=.105
    for i in range(NN):
        M=8;mats=nt;Vv=[];Uu=[];Ff=[]
        for j in range(M+1):
            for k in(0,1):Vv.append(((k-.5)*.235,(j/M-.5)*L_,0));Uu.append((k,j/M))
        for j in range(M):Ff.append((2*j,2*j+1,2*j+3,2*j+2))
        o=obj('nt',Vv,Ff,nt,True,uv=Uu)
        def f(t,i=i):
            s=.02+(t-T0)*v-i*.155;s=max(.0,min(seg[-1]+.06*0-.02,s));p=pos(s);d=cs(min(seg[-1]-.001,s),1);return dict(loc=(0,float(p[0]),float(p[1])),rot=(math.atan2(d[1],d[0]),0,0))
        move(o,f)
    box('se',(.05,.03,.03),(.06,.135,.205),dk,.004);cyl('las',.0016,.16,(.06,.10,.06),rd,0,8,(-.55,0,0));P('sensor',(.06,.118,.19));P('roll',(.11,-.12,.23))
    light((.8,-.5,.8),(0,0,.1),(.4,.6),30,(1,.92,.82));light((.9,.7,.2),(0,.1,.0),(.3,.9),30,(.20,.70,1));light((.3,-.2,-.6),(0,.1,-.1),(.6,.2),5,(1,.45,.75));camera(lambda t:(lambda u:((.60-.12*u,-.72+.06*u,.80-.04*u),(.0,-.10,.105+.02*u),0))((t-B[14])/(B[15]-B[14])),40)
