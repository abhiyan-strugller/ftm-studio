"""Photographs for "Oil Jump": a yellow oil drum in a wet yard (plate, the drum at six heights, its shadow at five), a goose feather, 42 glass jugs (empty, full, mask), a car console with two blank coins, a gas price sign in the snow.
python scenes.py <shot> <scale> <samples> <out.png> [d]   d = also write a depth map. Screen spots of named parts go to points_<shot>.json"""
import sys,os,math,random,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
from bpy_extras.object_utils import world_to_camera_view as w2c
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex'));PTS={};rad=math.radians;WIN=(.90,.95,1.);WRM=(1,.74,.46);SAGE=(.20,.33,.25);CREAM=(.74,.71,.63)
def empty(loc=(0,0,0),rot=(0,0,0)):e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.location=loc;e.rotation_euler=rot;return e
def cp(d,r,u):bpy.context.view_layer.update();return bpy.context.scene.camera.matrix_world@Vector((r,u,-d))
def bokeh(n,d,rx,ux,seed,cols,p=(6,22),s=(.010,.016)):
    R=random.Random(seed)
    for _ in range(n):D=R.uniform(*d);o=revolve('b',[(math.sin(t),math.cos(t)) for t in np.linspace(0,math.pi,11)],glow(R.choice(cols),R.uniform(*p)),18);q=R.uniform(*s);o.scale=(q,q,q);o.location=cp(D,R.uniform(*rx)*D,R.uniform(*ux)*D)
def recam(*a):o=bpy.context.scene.camera;bpy.data.objects.remove(o);camera(*a)
def plain(name,col,r=.5,sc=60,**k):m=Mat(name);m.set(Base_Color=m.mix(1,col,m.ramp(m.noise(sc,5,.65),[(.3,.84),(.7,1.08)]),'MULTIPLY'),Roughness=m.ramp(m.noise(45,5),[(.3,max(.02,r-.07)),(.7,r+.08)]),Normal=m.bump(m.noise(1300,3),.08,.0002),**k);return m
def plastic(col,r=.32,sss=.15):
    """moulded plastic: soft sheen, hairline scratches, finger smudges"""
    m=Mat('pl');sm=m.ramp(m.noise(36,6,.62,1.1),[(.42,0.),(.76,1.)]);s1=m.ramp(m.noise(1,3,.6,0,m.co((60,1900,1900),(.2,.3,.3))),[(.68,0.),(.74,1.)]);c=m.mix(m.math('MULTIPLY',sm,.14),col,(.34,.31,.27));c=m.mix(m.math('MULTIPLY',s1,.22),c,(.75,.74,.70))
    m.set(Base_Color=c,Roughness=m.math('ADD',m.math('ADD',r,m.math('MULTIPLY',sm,.14)),m.math('MULTIPLY',s1,.12)),Normal=m.bump(m.noise(1100,3),.10,.0002,m.bump(m.noise(30,3),.05,.002)));m.p.inputs['Subsurface Weight'].default_value=sss;m.p.inputs['Subsurface Radius'].default_value=(.004,.003,.002);m.p.inputs['Subsurface Scale'].default_value=1.;return m
def clear(col,rough=.05,shadow=None):
    """see-through coloured plastic that throws coloured light"""
    m=Mat('cl');sm=m.ramp(m.noise(40,6,.6,.6),[(.45,rough),(.78,rough+.12)]);s1=m.ramp(m.noise(1,3,.6,0,m.co((1700,1700,50),(.1,.2,0))),[(.68,0.),(.74,1.)]);m.set(Base_Color=col,Roughness=m.math('ADD',sm,m.math('MULTIPLY',s1,.2)),IOR=1.47,Transmission_Weight=1.,Normal=m.bump(m.noise(60,3),.06,.001));lp=m.n.new('ShaderNodeLightPath');tr=m.n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*(shadow or tuple(x**.5 for x in col)),1);mx=m.n.new('ShaderNodeMixShader');m.l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);m.l.new(m.p.outputs[0],mx.inputs[1]);m.l.new(tr.outputs[0],mx.inputs[2]);m.l.new(mx.outputs[0],m.o.inputs[0]);return m
def chalk(col=(.80,.79,.75)):
    """pressed powder"""
    m=Mat('chalk');g=m.noise(1700,4,.7);v=m.vor(900,'Distance');m.set(Base_Color=m.mix(1,col,m.ramp(m.noise(420,5,.7),[(.3,.90),(.7,1.04)]),'MULTIPLY'),Roughness=.72,Normal=m.bump(m.math('ADD',g,m.math('MULTIPLY',v,.5)),.34,.00018));m.p.inputs['Subsurface Weight'].default_value=.25;m.p.inputs['Subsurface Radius'].default_value=(.0016,.0013,.0010);m.p.inputs['Subsurface Scale'].default_value=1.;return m
_M={}
def M_(k,f):
    if k not in _M:_M[k]=f()
    return _M[k]
MAN=(.62,.43,.21);OX=(.30,.028,.022);BLU=(.105,.135,.165);COLD=(.80,.91,1.)
def manila(col=MAN):
    """buff card: fibres, grease, edges worn lighter, every folder a little different"""
    m=Mat('man');v=m.rnd();f=m.noise(700,5,.7,1);sp=m.ramp(m.noise(1500,3,.7),[(.60,0.),(.72,1.)]);st=m.ramp(m.noise(16,6,.6,1.2),[(.42,0.),(.80,1.)]);c=m.mix(v,tuple(x*.80 for x in col),tuple(min(1,x*1.18) for x in col));c=m.mix(1,c,m.ramp(f,[(.3,.88),(.7,1.06)]),'MULTIPLY');c=m.mix(m.math('MULTIPLY',sp,.22),c,(.28,.17,.08));c=m.mix(m.math('MULTIPLY',st,.26),c,(.30,.19,.09));m.set(Base_Color=c,Roughness=.62,Normal=m.bump(f,.16,.0003,m.bump(m.noise(14,4),.16,.006)));m.p.inputs['Specular IOR Level'].default_value=.35;return m
def painted(col=BLU,r=.42):
    """steel with baked paint: fingerprints, rubbed corners that show metal, small chips"""
    m=Mat('pnt');pt=m.ramp(m.math('ADD',m.geo('Pointiness'),m.math('MULTIPLY',m.noise(60,6,.7),.05)),[(.545,0.),(.585,1.)]);sm=m.ramp(m.noise(18,6,.6,.8),[(.42,0.),(.76,1.)]);sc=m.ramp(m.noise(1,3,.6,0,m.co((20,900,900),(.1,.4,.5))),[(.69,0.),(.74,1.)]);S=m.math('ADD',pt,m.math('MULTIPLY',sc,.35),True);c=m.mix(m.math('MULTIPLY',sm,.20),col,tuple(min(1,x*1.9) for x in col));c=m.mix(S,c,(.46,.44,.41));m.set(Base_Color=c,Metallic=m.math('MULTIPLY',S,.9),Roughness=m.math('ADD',r,m.math('MULTIPLY',sm,.12)),Normal=m.bump(m.noise(420,3),.07,.0006,m.bump(S,.25,.0004)));return m
def brass(r=.24):
    m=Mat('brs');d=m.ramp(m.noise(70,6,.68,.5),[(.36,0.),(.66,1.)]);m.set(Base_Color=m.mix(d,(.16,.085,.028),(.72,.50,.20)),Metallic=1.,Roughness=m.ramp(d,[(0.,r+.26),(1.,r)]),Normal=m.bump(m.noise(300,4),.08,.0003));return m
# ---------------- materials of this film
import cv2
def fbmt(seed,n=512,cells=(5,11,23,47,95,190),p=.6):
    q=np.random.default_rng(seed);o=np.zeros((n,n),np.float32);a=1.
    for c in cells:o+=a*cv2.resize(q.standard_normal((c,c)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);a*=p
    return (o-o.mean())/o.std()
def lk(F,u,v):n=F.shape[0]-1;return F[np.clip((v*n).astype(int),0,n),np.clip((u*n).astype(int),0,n)]
def drumpaint(col=(.66,.37,.035)):
    """sun-faded enamel on sheet steel: rust from the rims and hoops, runs, scrapes, grime"""
    m=Mat('dp');pt=m.ramp(m.math('ADD',m.geo('Pointiness'),m.math('MULTIPLY',m.noise(38,7,.75),.10)),[(.555,0.),(.600,1.)]);n1=m.noise(5.5,9,.72,.5);sp=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],sp.inputs[0]);z=sp.outputs[2]
    low=m.ramp(z,[(.02,.17),(.16,.0),(.80,.0),(.875,.13)]);band=m.ramp(m.math('ABSOLUTE',m.math('SUBTRACT',m.math('ABSOLUTE',m.math('SUBTRACT',z,.44)),.14)),[(.0,.085),(.035,0.)]);patch=m.ramp(m.math('ADD',n1,m.math('ADD',low,band)),[(.615,0.),(.645,1.)]);run=m.ramp(m.noise(1,5,.7,0,m.co((34,34,1.6))),[(.60,0.),(.74,1.)]);sc=m.ramp(m.noise(1,3,.6,0,m.co((260,260,9),(.25,.1,0))),[(.700,0.),(.73,1.)]);ru=m.math('ADD',m.math('ADD',patch,m.math('MULTIPLY',pt,.85),True),m.math('MULTIPLY',sc,.55),True)
    fade=m.ramp(m.noise(2.6,6,.6),[(.3,.80),(.7,1.12)]);c=m.mix(1,col,fade,'MULTIPLY');c=m.mix(m.math('MULTIPLY',run,.42),c,(.20,.085,.022));c=m.mix(m.math('MULTIPLY',m.ramp(m.noise(70,8,.75),[(.45,0.),(.8,1.)]),.30),c,(.16,.12,.07));rc=m.ramp(m.noise(44,8,.78),[(.3,(.050,.020,.010)),(.5,(.15,.050,.016)),(.72,(.27,.105,.034))]);c=m.mix(ru,c,rc)
    m.set(Base_Color=c,Roughness=m.mix(ru,m.ramp(m.noise(12,7,.65),[(.3,.24),(.7,.44)]),(.82,.82,.82)),Metallic=0.,Normal=m.bump(m.math('ADD',m.math('MULTIPLY',ru,-.6),m.math('MULTIPLY',m.noise(150,6,.7),m.math('MULTIPLY',ru,.8))),.55,.0016,m.bump(m.noise(4,3),.10,.02)),Coat_Weight=m.math('MULTIPLY',m.math('SUBTRACT',1.,ru),.25),Coat_Roughness=.12);return m
def wet(seed=0.,scale=1.,lvl=.50):
    """old concrete after rain: pores, stains, water lying in the low spots"""
    m=Mat('wet');big=m.noise(1.15*scale,6,.55,.35,m.co((1,1,1),(0,0,0),'Object',(seed,seed*.7,0)));pu=m.ramp(big,[(lvl,0.),(lvl+.035,1.)]);dm=m.ramp(big,[(lvl-.16,0.),(lvl,1.)]);f=m.noise(60,9,.75);g=m.noise(420,4,.8);st=m.ramp(m.noise(3.2,8,.7,.8),[(.3,.62),(.7,1.14)]);c=m.mix(1,m.ramp(m.math('ADD',m.math('MULTIPLY',f,.6),m.math('MULTIPLY',g,.4)),[(.3,(.105,.102,.098)),(.7,(.255,.25,.24))]),st,'MULTIPLY');c=m.mix(dm,c,m.mix(1,c,(.42,.43,.45),'MULTIPLY'));jw=m.noise(1.1,7,.7,0,m.co((1,1,1),(0,0,0),'Object',(4.,2.,0)));cr=m.ramp(m.math('ABSOLUTE',m.math('SUBTRACT',jw,.5)),[(.0,0.),(.0022,1.)]);c=m.mix(m.math('ADD',cr,m.ramp(m.noise(.9,3),[(.45,1.),(.55,0.)]),True),(.03,.03,.03),c)
    m.pu=pu;h=m.math('MULTIPLY',m.math('ADD',f,m.math('MULTIPLY',g,.5)),m.math('SUBTRACT',1.,pu));m.set(Base_Color=c,Roughness=m.mix(pu,m.mix(dm,(.78,.78,.78),(.30,.30,.30)),(.015,.015,.015)),IOR=1.36,Normal=m.bump(h,.55,.0035,m.bump(m.noise(7,2),m.p.inputs['Metallic'].default_value+.012,.004)));return m
def brickwall(col=(.33,.34,.33)):
    """painted blockwork with the paint coming off"""
    m=Mat('bw');q=m.n.new('ShaderNodeTexBrick');m.l.new(m.co((1,1,1),(rad(90),0,0)),q.inputs['Vector']);q.inputs['Scale'].default_value=1.;q.inputs['Brick Width'].default_value=.40;q.inputs['Row Height'].default_value=.20;q.inputs['Mortar Size'].default_value=.008;q.inputs['Mortar Smooth'].default_value=.3;q.inputs['Color1'].default_value=(.8,.8,.8,1);q.inputs['Color2'].default_value=(1,1,1,1);q.inputs['Mortar'].default_value=(.45,.45,.45,1)
    pe=m.ramp(m.noise(2.3,10,.75,.6),[(.56,0.),(.585,1.)]);run=m.ramp(m.noise(1,5,.6,0,m.co((2.2,2.2,.35))),[(.3,.62),(.7,1.08)]);c=m.mix(1,m.mix(pe,col,(.25,.215,.19)),q.outputs['Color'],'MULTIPLY');c=m.mix(1,c,run,'MULTIPLY');m.set(Base_Color=c,Roughness=.72,Normal=m.bump(m.math('ADD',q.outputs['Fac'],m.math('MULTIPLY',pe,.35)),-.7,.006,m.bump(m.noise(90,7,.75),.35,.003)));return m
# ---------------- the drum
HS=[0,.05,.12,.20,.29,.38]
def drum(parent=None):
    R_=.291;P=[(0,.018),(.268,.018),(.276,.016),(.281,.004),(.2835,.0),(.2945,.0),(.2975,.003),(.2975,.017),(.2955,.021),(R_,.026)]
    for zc in(.300,.580):P+=[(R_,zc-.030),(R_+.0008,zc-.022),(R_+.0060,zc-.015),(R_+.0130,zc-.007),(R_+.0150,zc),(R_+.0130,zc+.007),(R_+.0060,zc+.015),(R_+.0008,zc+.022),(R_,zc+.030)]
    for zc in(.100,.150,.440,.730,.780):P+=[(R_,zc-.008),(R_-.0022,zc),(R_,zc+.008)]
    P.sort(key=lambda p:0) if 0 else None;body=sorted([p for p in P[10:]],key=lambda p:p[1]);P=P[:10]+body+[(R_,.852),(.2955,.858),(.2975,.862),(.2975,.877),(.2945,.880),(.2835,.880),(.281,.877),(.278,.866),(.272,.861),(.20,.860),(.195,.863),(0,.863)]
    Q=[]
    for a,b in zip(P,P[1:]):
        n=max(1,int(abs(b[1]-a[1])/.012));Q+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    Q.append(P[-1]);D=[(-1.9,.20,.20,.07,.011),(-1.15,.66,.16,.06,.009),(-2.5,.50,.25,.05,.008),(-.7,.38,.14,.08,.007),(-1.45,.44,.30,.04,.004)]
    def wob(a,z,r):
        if r<.28:return r
        for t,zz,wa,wz,dd in D:
            q=(a-t+math.pi)%(2*math.pi)-math.pi;r-=dd*math.exp(-(q/wa)**2-((z-zz)/wz)**2)
        return r+.0009*math.sin(3*a+z*9)+.0006*math.sin(7*a-z*14)
    pm=drumpaint();O=[revolve('drum',Q,pm,260,wob)];st=steel(0,(.42,.40,.37),.4)
    for x,y,r in((.175,-.06,.036),(-.19,.05,.019)):o=revolve('bung',[(0,.874),(r*.45,.874),(r*.5,.879),(r*.9,.879),(r,.875),(r,.861),(0,.861)],st,60);o.location=(x,y,0);O.append(o)
    e=empty()
    for o in O:o.parent=e
    return e,O
def pose(e,h):k=h/.38;e.location=(0,0,h);e.rotation_euler=(rad(5.5*k),rad(-8.0*k),rad(5*k))
CAMY=((.0,-3.72,1.28),(.0,0,.455),51,1.7,(0,-.29,.60),0)
def yard(mode,k=0):
    """mode p = empty yard, g = yard with an invisible drum (only its shadow and mirror image), d = the drum alone on a clear ground"""
    world('courtyard',.30,.50,0,(.80,.92,1.08),.5);O=[]
    O.append(rbox('ground',(14,12,.02),.001,wet(3.4,1.,.47),1,(0,2,-.01)));O.append(rbox('wl',(14,.2,5),.002,brickwall(),1,(0,3.1,2.5)))
    gs=plain('gs',(.050,.085,.080),.45,3);O.append(rbox('door',(1.05,.05,2.15),.006,gs,3,(-1.30,2.985,1.075)));O+= [rbox('fr',(.07,.09,2.25),.004,gs,3,(-1.30+s*.56,2.98,1.12)) for s in(-1,1)]+[rbox('fr2',(1.20,.09,.07),.004,gs,3,(-1.30,2.98,2.20))]
    pp=plain('pp',(.13,.135,.13),.5,4);O.append(tube('pipe',[(1.05,2.94,5),(1.05,2.94,2),(1.05,2.94,.35),(1.05,2.80,.14),(1.05,2.70,.10)],.050,pp,20));O+=[rbox('cl',(.15,.05,.03),.003,pp,3,(1.05,2.96,z)) for z in(.9,2.1)]
    wd=wood(2)
    for i in range(7):                                     # a pallet leaning on the wall
        O.append(rbox('pl',(1.05,.020,.095),.003,wd,3,(.20,2.78+.036*i*.5,.10+i*.165),(rad(-9),0,rad(R0.uniform(-.8,.8)))))
    O+=[rbox('pls',(.09,.085,1.12),.003,wd,3,(x,2.86,.57),(rad(-9),0,0)) for x in(-.27,.20,.67)]
    O.append(crumbs(900,((-2.2,2.2),(-2.6,2.6)),dust(),0,(.0008,.005),5))
    lf=plain('leaf',(.20,.095,.030),.5,40)
    for i in range(0):
        x,y=R0.uniform(-1.5,1.5),R0.uniform(-1.5,2.2);w=R0.uniform(.02,.04);a=R0.uniform(0,6)
        if x*x+y*y<.16:continue
        g=grid('lf',lambda u,v:np.stack([(u-.5)*w*np.sin(np.pi*np.clip(v,.02,.98))**.7*1.3,(v-.5)*w*2,.004+.010*(u-.5)**2/.25*1.+.004*np.sin(v*5+i)],1),10,12,lf);g.location=(x,y,0);g.rotation_euler=(0,0,a);O.append(g)
    area((-2.7,-1.3,2.7),(0,0,.4),(.9,1.5),205,(.82,.92,1.));area((2.4,1.5,2.6),(0,0,.5),(.5,1.6),95,(1,.86,.70));area((.3,-3.6,2.9),(0,0,.5),(2.,.8),34,(.9,.96,1.));camera(*CAMY)
    if mode!='p':
        e,D=drum();pose(e,HS[k] if k<6 else 9.);bpy.context.view_layer.update()
        if mode=='g':
            for o in D:o.visible_camera=False
        else:
            for o in O:o.visible_camera=False
            r=bpy.context.scene.render;r.film_transparent=True;r.image_settings.color_mode='RGBA'
    for h in [round(.02*i,2) for i in range(20)]+[.5,.8,1.2,1.8,2.6]:
        k=min(1,h/.38);T=Matrix.Translation((0,0,h))@Matrix.Rotation(rad(5*k),4,'Z')@Matrix.Rotation(rad(-8*k),4,'Y')@Matrix.Rotation(rad(5.5*k),4,'X');PTS['b%.2f'%h]=tuple(T@Vector((0,0,0)));PTS['t%.2f'%h]=tuple(T@Vector((0,0,.88)))
    PTS.update(side=(.27,-.10,.52),lid=(.06,-.12,.868),foot=(0,-.30,0))
R0=random.Random(5)
def shot_A():yard('p')
for _k in range(6):
    globals()['shot_d%d'%_k]=lambda k=_k:yard('d',k);globals()['shot_g%d'%_k]=lambda k=_k:yard('g',k)
globals()['shot_g6']=lambda:yard('g',6)
def shot_F():
    """a white goose feather on a clear ground"""
    world('courtyard',.30,.9,0,(.9,.96,1.05),.3);R=random.Random(4);ax=lambda s:np.array([.020*math.sin(s*2.1)-.010*s*s*3,0,(s-.5)*.28]);V=[];F=[]
    def strip(P,w):
        b=len(V)
        for i,(p,q) in enumerate(zip(P,w)):V.append(tuple(p[0]) if 0 else tuple(p-q));V.append(tuple(p+q))
        for i in range(len(P)-1):F.append((b+2*i,b+2*i+1,b+2*i+3,b+2*i+2))
    for sd in(-1,1):
        cl=0.
        for i in range(620):
            s=.10+.895*i/620
            if R.random()<.035:cl=R.uniform(-.09,.09)
            wd_=(.030 if sd<0 else .024)*(np.sin(np.pi*min(1,(s-.06)/.94)**.72))**.62+.002;L=wd_*R.uniform(.94,1.03);an=(1.00-.52*s)+cl*.5+R.uniform(-.012,.012);dwn=max(0,(.26-s)/.16);P=[];a=an;p=ax(s)+np.array([0,0,0.]);n=9
            for j in range(n+1):
                P.append(p.copy());t=j/n;aa=a-.55*t*t+(dwn*.9*math.sin(j*1.3+i*2.1+R.random())if dwn else 0);p=p+np.array([sd*math.sin(aa),.10*math.sin(t*2)*(-1)+(dwn*.5*math.sin(i+j)),math.cos(aa)])*L/n
            w=[np.array([0,0,1.])*.00030*(1-.75*(j/n)**2)*(1.15 if not dwn else .35) for j in range(n+1)];strip(P,w)
    m=Mat('fe');c=m.mix(m.noise(18,5),(.80,.80,.78),(.93,.93,.92));m.set(Base_Color=c,Roughness=.6);t=m.n.new('ShaderNodeBsdfTranslucent');t.inputs[0].default_value=(.9,.9,.88,1);x=m.n.new('ShaderNodeMixShader');x.inputs[0].default_value=.38;m.l.new(m.p.outputs[0],x.inputs[1]);m.l.new(t.outputs[0],x.inputs[2]);m.l.new(x.outputs[0],m.o.inputs[0]);obj('barbs',V,F,m,True)
    S_=np.linspace(-.07,1.,24);tube('rachis',[tuple(ax(s)+np.array([0,-.0006,0])) for s in S_],[max(.00025,.0019*(1-.9*max(0,s))) for s in S_],plain('ra',(.74,.70,.60),.35),12)
    area((-.5,-.6,.5),(0,0,0),(.5,.5),9,(.86,.94,1.));area((.5,.35,.2),(0,0,0),(.3,.5),7,(1,.92,.82));camera((0,-1.5,0),(0,0,-.004),170,16,(0,0,0),0);r=bpy.context.scene.render;r.film_transparent=True;r.image_settings.color_mode='RGBA';r.resolution_x,r.resolution_y=500,1700
# ---------------- 42 jugs in front of the drum
def shot_w():
    """where water lies: white = puddle"""
    yard('p');m=wet(3.4,1.,.47);e=m.n.new('ShaderNodeEmission');m.l.new(m.pu,e.inputs[0]);m.l.new(e.outputs[0],m.o.inputs[0])
    for o in bpy.data.objects:
        if o.type=='MESH' or o.type=='CURVE':o.hide_render=o.name!='ground'
    o=bpy.data.objects['ground'];o.data.materials.clear();o.data.materials.append(m.m);S=bpy.context.scene;S.world.node_tree.nodes['Background'].inputs[1].default_value=0;S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.cycles.use_denoising=False
def jugs(mode):
    """mode e = empty, f = full of crude oil, m = mask: red = which jug, green = height in the jug"""
    world('courtyard',.30,.60,0,(.82,.93,1.07),.45);gl=glass('jg',(.955,.985,.965),.0,True);pr=smooth_prof([(0,.004),(.050,.003),(.070,.004),(.0765,.011),(.0780,.030),(.0780,.165),(.0765,.182),(.066,.205),(.046,.226),(.030,.240),(.0235,.252),(.0225,.268)],4);pr=[(r,z) for r,z in pr]+[(.0250,.270),(.0255,.276),(.0225,.279),(.0195,.276)];ins=[(max(0,r-.0032),z+(.004 if z<.02 else 0)) for r,z in pr[:-4]][::-1]
    J=revolve('jug',pr+ins,gl,96);oil=Mat('crude');oil.set(Base_Color=(.010,.0058,.0030),Roughness=.03,IOR=1.47,Coat_Weight=.6,Coat_Roughness=.02);lv=.190;lq=[(max(0,r-.0036),z+.0042) for r,z in pr[:-4] if z+.0042<lv];lq=lq+[(lq[-1][0]-.0004,lv+.0010),(lq[-1][0]-.004,lv-.0006),(0,lv-.0008)];Lq=revolve('oil',lq,oil,80);hd=tube('hand',[(.0225,0,.262),(.040,0,.264),(.050,0,.250),(.046,0,.232),(.036,0,.2345)],.0042,gl,12);R=random.Random(9);nm=0
    if mode=='m':
        Lq.data.materials.clear();Lq.scale=(1.045,1.045,1.0)
    for r in range(7):
        for c in range(6):
            x=(c-2.5)*.192+R.uniform(-.005,.005);y=-.66+r*.196+R.uniform(-.006,.006);a=R.uniform(0,6.3)
            if mode!='m':
                for o in(J,hd):q=o.copy();bpy.context.collection.objects.link(q);q.location=(x,y,0);q.rotation_euler=(0,0,a)
            if mode!='e':
                q=Lq.copy();bpy.context.collection.objects.link(q);q.location=(x,y,0);q.rotation_euler=(0,0,a)
                if mode=='m':
                    q.data=Lq.data.copy();m=Mat('mk');m.n.remove(m.p);e=m.n.new('ShaderNodeEmission');s=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],s.inputs[0]);cb=m.n.new('ShaderNodeCombineColor');cb.inputs[0].default_value=(nm+1)/43;m.l.new(m.math('DIVIDE',s.outputs[2],.22),cb.inputs[1]);cb.inputs[2].default_value=1.;m.l.new(cb.outputs[0],e.inputs[0]);m.l.new(e.outputs[0],m.o.inputs[0]);q.data.materials.append(m.m)
            nm+=1
            if r==0 and c==2:PTS['jug']=(x,y-.05,.13);PTS['neck']=(x,y,.27)
            if r==3 and c==5:PTS['side']=(x,y-.05,.16)
    for o in(J,Lq,hd):o.location=(0,0,-9)
    if mode!='m':
        rbox('ground',(14,12,.02),.001,wet(7.9,1.1,.545),1,(0,2,-.01));rbox('wl',(14,.2,5),.002,brickwall(),1,(0,3.1,2.5));e,D=drum();e.location=(.02,1.06,0);e.rotation_euler=(0,0,rad(70));crumbs(500,((-1.5,1.5),(-1.6,1.6)),dust(),0,(.0006,.004),8)
        wd=wood(2);[rbox('pl',(1.05,.020,.095),.003,wd,3,(1.15,2.70+.018*i,.10+i*.165),(rad(-9),0,0)) for i in range(7)]
    else:
        S=bpy.context.scene;S.world.node_tree.nodes['Background'].inputs[1].default_value=0;S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.cycles.use_denoising=False;S.cycles.pixel_filter_type='BOX';S.cycles.filter_width=.01
    area((-2.4,-1.2,2.6),(0,0,.2),(1.4,1.4),135,(.82,.92,1.));area((2.2,1.8,1.5),(0,0,.1),(.4,1.8),150,(1,.84,.66));area((.2,-2.6,2.4),(0,0,.2),(1.6,.5),26,(.9,.96,1.));camera((.10,-2.78,1.98),(.0,.02,.085),42,4.0,(0,-.45,.15),-1)
def shot_Be():jugs('e')
def shot_Bf():jugs('f')
def shot_Bm():jugs('m')
# ---------------- car console with two coins
def coin(loc,rot):
    """a blank token, no value and no picture on it"""
    g=M_('gold',lambda:(lambda m:m.set(Base_Color=m.mix(m.ramp(m.noise(260,7,.72),[(.36,0.),(.64,1.)]),(.30,.17,.052),(.80,.56,.215)),Metallic=1.,Roughness=m.ramp(m.noise(120,7,.7),[(.3,.20),(.7,.42)]),Normal=m.bump(m.noise(700,4),.10,.0002,m.bump(m.ramp(m.noise(1,3,.6,0,m.co((90,2600,90),(.2,0,.5))),[(.69,0.),(.73,1.)]),.25,.0001))))(Mat('gold')));r=.01325
    pr=[(0,.00150),(.0060,.00152),(.0112,.00150),(.01145,.00165),(.0116,.0020),(.0128,.0020),(.0131,.0018),(r,.0015),(r,-.0001)];pr=pr+[(a,-b+.0001) for a,b in pr[::-1]];o=revolve('coin',pr,g,300,lambda a,z,q:q+(.00011*math.sin(150*a) if q>.0131 else 0));o.location=loc;o.rotation_euler=rot;return o
def console(mode,k=0):
    """a worn centre console: two cup wells, a paper cup, a car key, coins. mode p = no coins, c = coin k alone on a clear ground, f = both coins"""
    world('interior',.20,.42,0,(.86,.95,1.05),.7);bk=plain('con',(.0085,.0088,.0095),.50,160);bk.p.inputs['Specular IOR Level'].default_value=.30;R1=.040;C1,C2=(-.049,.030),(.049,.030);O=[]
    def z_(x,y):
        z=np.zeros_like(x)
        for c in(C1,C2):q=np.hypot(x-c[0],y-c[1]);z=np.minimum(z,-.046*(1-np.clip((q-R1+.004)/.005,0,1)**2*(3-2*np.clip((q-R1+.004)/.005,0,1))));z=z+.0013*np.exp(-((q-R1-.0030)/.0017)**2)
        t=np.clip((-.030-y)/.006,0,1);ix=np.clip((.098-np.abs(x))/.006,0,1);iy=np.clip((y+.118)/.006,0,1);return z-.011*(t*t*(3-2*t))*(ix*ix*(3-2*ix))*(iy*iy*(3-2*iy))
    O.append(grid('con',lambda u,v:(lambda x,y:np.stack([x,y,z_(x,y)],1))((u-.5)*.30,-.17+v*.34),900,1000,bk));rb=plain('rub',(.020,.020,.022),.72,300);O+=[rbox('mat',(.184,.076,.0016),.0006,rb,2,(0,-.074,-.0100))]+[rbox('rib',(.176,.0016,.0010),.0004,rb,2,(0,-.106+i*.0054,-.0088)) for i in range(13)]
    le=leather((.030,.030,.033))
    for s in(-1,1):O.append(rbox('seat',(.20,.60,.16),.045,le,8,(s*.268,.02,-.035),(0,rad(s*-8),0)));O.append(tube('st',[(s*.176,-.3+i*.05,.030) for i in range(13)],.0006,plain('th',(.5,.5,.48),.7),6))
    cup=paper((.83,.81,.77),.5,.05);e=empty((C1[0],C1[1],-.044));o=revolve('cup',smooth_prof([(0,.002),(.027,.002),(.0285,.0),(.0290,.004),(.0385,.108),(.0392,.1115)],4),cup,120);o.parent=e;O.append(o);ld=plastic((.035,.034,.036),.34,0.);o=revolve('lid',smooth_prof([(.0400,.104),(.0414,.106),(.0416,.1120),(.0402,.1145),(.0392,.121),(.0375,.1225),(.0350,.1195),(.012,.1185),(0,.1185)],4),ld,120);o.parent=e;O.append(o);sl=paper((.33,.215,.12),.8,.0);o=revolve('slv',[(.0330,.030),(.0387,.092),(.0399,.092),(.0340,.030)],sl,120);o.parent=e;O.append(o)
    ke=empty((.052,-.078,-.0045),(0,rad(4),rad(63)));kb=plastic((.022,.022,.024),.36,0.);ch=chrome(.16)
    for q in(rbox('kh',(.030,.050,.010),.0048,kb,6,(0,.012,0)),rbox('kb1',(.016,.011,.0014),.0006,plastic((.06,.06,.065),.5,0.),4,(0,.022,.0050)),rbox('kb2',(.016,.011,.0014),.0006,plastic((.06,.06,.065),.5,0.),4,(0,.006,.0050)),rbox('bl',(.0088,.047,.0021),.0005,ch,3,(0,-.036,0)),rbox('gr',(.0022,.042,.0024),.0003,plain('dk',(.03,.03,.03),.5),2,(-.0008,-.034,0))):q.parent=ke;O.append(q)
    rg=tube('ring',[(.013*math.cos(t),.046+.013*math.sin(t),.001) for t in np.linspace(0,2*math.pi,25)[:-1]],.0009,ch,10,True);rg.parent=ke;O.append(rg);crumbs(260,((-.09,.09),(-.11,-.035)),dust(),-.0094,(.0001,.0005),5);O.append(bpy.data.objects['crumbs'])
    area((-.35,.48,.62),(0,-.03,0),(.5,.28),10.5,(.82,.92,1.));area((.55,-.05,.30),(0,-.05,0),(.12,.4),3.8,(1,.78,.54));area((0,-.55,.55),(0,0,0),(.4,.2),1.6,(.9,.96,1.));camera((-.022,-.335,.285),(-.012,-.056,-.010),55,6.3,(-.03,-.075,-.005),2)
    P=[((-.050,-.070,-.0062),(rad(1.5),rad(1),rad(30))),((-.0315,-.0815,-.0035),(rad(-7.),rad(-12),rad(80)))];X=[coin(*p) for p in P] if mode!='p' else []
    if mode=='c':
        for o in O:o.visible_camera=False
        X[1-k].visible_camera=False;r=bpy.context.scene.render;r.film_transparent=True;r.image_settings.color_mode='RGBA'
    PTS.update(c0=P[0][0],c1=P[1][0],cup=(C1[0],C1[1]-.03,.05))
def shot_C():console('p')
def shot_Cf():console('f')
def shot_c0():console('c',0)
def shot_c1():console('c',1)
# ---------------- price sign in the snow
def signs(full):
    """a hand-changed gas price sign by a winter road; full = the number tiles are in"""
    world('forest',.42,.36,4,(.74,.86,1.),.5);fr=painted((.045,.075,.095),.38);wh=Mat('ac');wh.set(Base_Color=wh.mix(1,(.66,.67,.66),wh.mix(wh.ramp(wh.noise(1,6,.7,0,wh.co((16,16,1.2))),[(.40,0.),(.75,1.)]),(1,1,1),(.66,.63,.57)),'MULTIPLY'),Roughness=.30,Normal=wh.bump(wh.noise(9,3),.05,.01));W_,H_=1.46,.92;zc=2.05;e=empty((0,0,0),(0,0,rad(-11)));P=[rbox('back',(W_,.10,H_),.012,wh,5,(0,0,zc))]
    for s in(-1,1):P.append(rbox('fv',(.055,.16,H_+.11),.010,fr,5,(s*(W_/2+.02),0,zc)));P.append(rbox('fh',(W_+.095,.16,.055),.010,fr,5,(0,0,zc+s*(H_/2+.02))));P.append(rbox('post',(.10,.10,2.2),.008,fr,5,(s*.50,.02,.58)))
    al=steel(0,(.52,.53,.54),.34);zb=zc-.36;ht=.50
    for z in(zb-.012,zb+ht+.012):P.append(rbox('rail',(W_-.06,.022,.022),.004,al,3,(0,-.060,z)))
    hd=paper((.07,.15,.20),.4,0.,f'{TEX}/head.png',.02);hd=Mat('hd');hd.set(Base_Color=hd.img(f'{TEX}/head.png',None,'EXTEND','sRGB'),Roughness=.32);P.append(grid('hd',lambda u,v:np.stack([(u-.5)*1.36,-.0512+0*u,zc+.195+v*.215],1),2,2,hd));X=[-.475,-.170,.135,.475];wd_=[.285,.285,.285,.330]
    for i,(x,w) in enumerate(zip(X,wd_)):
        if full:m=Mat('t%d'%i);c=m.img(f'{TEX}/t{i}.png',None,'EXTEND','sRGB');c=m.mix(1,c,m.ramp(m.noise(5,7,.7),[(.3,.80),(.7,1.05)]),'MULTIPLY');m.set(Base_Color=c,Roughness=m.ramp(m.noise(20,6),[(.3,.20),(.7,.38)]),Normal=m.bump(m.noise(6,2),.05,.01));o=grid('tl',lambda u,v:np.stack([(u-.5)*w,-.0035*np.sin(np.pi*u)-.0*u,v*ht],1),16,4,m);o.modifiers.new('s','SOLIDIFY').thickness=.004;o.location=(x,-.066,zb);o.rotation_euler=(rad((-.5,.4,-.3,.6)[i]),0,rad((.5,-.6,.3,-.4)[i]));P.append(o)
        for a,b,n in((-.5,0,'bl'),(.5,0,'br'),(-.5,1,'tl'),(.5,1,'tr')):PTS[f'{n}{i}']=(x+a*w,-.068,zb+b*ht)
    FB=fbmt(12);sn=Mat('snow');sn.set(Base_Color=(.86,.90,.95),Roughness=.55,Normal=sn.bump(sn.noise(120,6,.75),.55,.006,sn.bump(sn.noise(20,5),.45,.02)));sn.p.inputs['Subsurface Weight'].default_value=.4;sn.p.inputs['Subsurface Radius'].default_value=(.02,.028,.04);sn.p.inputs['Subsurface Scale'].default_value=1.
    FS=fbmt(21,512,(4,9,19),.55);FQ=fbmt(22,512,(40,90,190),.6)
    def cap(u,v):
        x=(u-.5)*2;y=(v-.5)*2;a=np.clip((1-np.abs(x)+.010*lk(FS,u,v))/.055,0,1);b=np.sqrt(np.clip(1-np.abs(y)**2.6,0,1));H_s=.085*(1+.34*lk(FS,u,.3+.1*v))*np.sqrt(a)+.0022*lk(FQ,u,v*.3);return np.stack([x*(W_/2+.040),y*(.088+.010*lk(FS,u,.8+0*v)),zc+H_/2+.044+np.maximum(H_s,0)*b-.006],1)
    P.append(grid('cap',cap,600,70,sn))
    for o in P:o.parent=e
    bpy.context.view_layer.update()
    for k,v in list(PTS.items()):PTS[k]=tuple(e.matrix_world@Vector(v))
    grid('ground',lambda u,v:np.stack([(u-.5)*40,-2+v*40,-.25+.20*lk(FB,u,v)+.05*np.sin(v*60+u*25)],1),400,400,sn);R=random.Random(7)
    bk=plain('bark',(.05,.042,.036),.8,20)
    for i in range(16):
        x=R.uniform(-7,7);y=R.uniform(11,22);r=R.uniform(.07,.17);tube('tr',[(x,y,-.5),(x+R.uniform(-.1,.1),y,2),(x+R.uniform(-.3,.3),y,4.5),(x+R.uniform(-.5,.5),y,8)],[r,r*.85,r*.6,r*.2],bk,10)
        for j in range(9):
            z=R.uniform(1.6,6);s=R.choice((-1,1));l=R.uniform(.5,1.6);tube('br',[(x,y,z),(x+s*l*.4,y,z+l*.45),(x+s*l*.8,y,z+l*.7),(x+s*l,y,z+l*1.1)],[r*.35,r*.25,r*.14,.004],bk,6)
    area((-3.0,-4.,4.6),(0,0,2),(1.6,1.6),330,(.80,.90,1.));area((2.6,-2.2,2.9),(0,0,2.),(.35,.6),62,(1,.70,.42));camera((.28,-4.55,1.50),(.0,0,1.865),49,2.0,(0,-.07,2.0),-.8);bokeh(12,(9,17),(-.24,.24),(-.10,.05),3,[(1,.62,.28),(1,.72,.40),(.95,.98,1.)],(4,11),(.03,.06))
def shot_D():signs(False)
def shot_Df():signs(True)
EXP=dict(A=.0,F=-.1,Be=.0,Bf=.0,Bm=0,C=.0,Cf=.0,c0=.0,c1=.0,D=.0,Df=.0)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP.get(s,0));bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));import time;t0=time.time();globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene;print('built',round(time.time()-t0,1))
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
