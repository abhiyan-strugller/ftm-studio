"""Photographs for "Old File": a drawer of folders where one comes up by itself, a card cabinet with fifty drawers (seventeen open), a warning lamp, a folder with a bank card, a closed counter with a bell, a card frozen in ice, a letterbox in the snow.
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
# ---------------- materials of this film
MAN=(.62,.43,.21);OX=(.30,.028,.022);BLU=(.105,.135,.165);COLD=(.80,.91,1.)
def manila(col=MAN):
    """buff card: fibres, grease, edges worn lighter, every folder a little different"""
    m=Mat('man');v=m.rnd();f=m.noise(700,5,.7,1);sp=m.ramp(m.noise(1500,3,.7),[(.60,0.),(.72,1.)]);st=m.ramp(m.noise(16,6,.6,1.2),[(.42,0.),(.80,1.)]);c=m.mix(v,tuple(x*.80 for x in col),tuple(min(1,x*1.18) for x in col));c=m.mix(1,c,m.ramp(f,[(.3,.88),(.7,1.06)]),'MULTIPLY');c=m.mix(m.math('MULTIPLY',sp,.22),c,(.28,.17,.08));c=m.mix(m.math('MULTIPLY',st,.26),c,(.30,.19,.09));m.set(Base_Color=c,Roughness=.62,Normal=m.bump(f,.16,.0003,m.bump(m.noise(14,4),.16,.006)));m.p.inputs['Specular IOR Level'].default_value=.35;return m
def painted(col=BLU,r=.42):
    """steel with baked paint: fingerprints, rubbed corners that show metal, small chips"""
    m=Mat('pnt');pt=m.ramp(m.math('ADD',m.geo('Pointiness'),m.math('MULTIPLY',m.noise(60,6,.7),.05)),[(.545,0.),(.585,1.)]);sm=m.ramp(m.noise(18,6,.6,.8),[(.42,0.),(.76,1.)]);sc=m.ramp(m.noise(1,3,.6,0,m.co((20,900,900),(.1,.4,.5))),[(.69,0.),(.74,1.)]);S=m.math('ADD',pt,m.math('MULTIPLY',sc,.35),True);c=m.mix(m.math('MULTIPLY',sm,.20),col,tuple(min(1,x*1.9) for x in col));c=m.mix(S,c,(.46,.44,.41));m.set(Base_Color=c,Metallic=m.math('MULTIPLY',S,.9),Roughness=m.math('ADD',r,m.math('MULTIPLY',sm,.12)),Normal=m.bump(m.noise(420,3),.07,.0006,m.bump(S,.25,.0004)));return m
def brass(r=.24):
    m=Mat('brs');d=m.ramp(m.noise(70,6,.68,.5),[(.36,0.),(.66,1.)]);m.set(Base_Color=m.mix(d,(.16,.085,.028),(.72,.50,.20)),Metallic=1.,Roughness=m.ramp(d,[(0.,r+.26),(1.,r)]),Normal=m.bump(m.noise(300,4),.08,.0003));return m
def tab(u,p,w=.19,e=.018):x=np.abs(u-p);q=np.clip((x-w/2)/e,0,1);return 1-q**2*(3-2*q)
def folder(y,p,mat,z0=0,lean=.05,bow=.002,W=.30,H=.222,seed=0,lab=None,pages=2):
    """a standing folder with a cut tab, a label on the tab and a few sheets inside. Returns its objects"""
    R=random.Random(seed);a,b=R.uniform(0,6),R.uniform(.5,1.3);Y=lambda u,z:y+lean*(z-z0)+bow*np.sin(u*3.1+a)*(z-z0)/H+.0012*np.sin(u*9*b+a);O=[]
    f=lambda u,v:(lambda z:np.stack([(u-.5)*W,Y(u,z),z],1))(z0+v*(H+.0125*tab(u,p)+.0005*np.sin(u*23+a)));o=grid('fold',f,170,12,mat);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.00055;O.append(o)
    wp=M_('sheet',lambda:paper((.78,.765,.72),.6,.10))
    for k in range(pages):
        dz=R.uniform(.010,.022);dx=R.uniform(-.004,.004);q=grid('pg',lambda u,v:(lambda z:np.stack([(u-.5)*W*.93+dx,Y(u,z)+.0016+.0011*k,z],1))(z0+v*(H-dz+.0008*np.sin(u*17+k))),40,6,wp);q.modifiers.new('s','SOLIDIFY').thickness=.00018;O.append(q)
    if lab is not None:
        lm=M_('lb%d'%lab,lambda:paper((.84,.82,.76),.5,.03,f'{TEX}/tab{lab}.png',.06));zt=z0+H+.0125
        g=grid('lb',lambda u,v:(lambda x,z:np.stack([(x-.5)*W,Y(x,z)-.00055,z],1))(p+(u-.5)*.150,zt-.0140+v*.0122),40,4,lm);O.append(g)
    return O
def drawer(rise=0.):
    """a long steel drawer full of folders. rise = how far the one old folder is up"""
    mt=manila();st=painted();old=manila((.52,.31,.135));co=[manila((.17,.22,.26)),manila((.34,.13,.095)),manila((.23,.26,.17))];cq=random.Random(6);R=random.Random(11);y=-.150;P=[.14,.325,.51,.695,.87];k=0;fr=[];bk=[];H=None
    while y<.62:
        hero=k==13;i=(k*2+R.choice((0,0,1)))%5
        if hero:
            H=folder(y,.51,old,rise,.045,.0012,seed=77,lab=9,pages=3);HY=y;fl_=M_('face',lambda:paper((.84,.82,.76),.5,.03,f'{TEX}/face.png',.07));Y9=lambda u,z:y+.045*(z-rise)+.0012*np.sin(u*3.1+random.Random(77).uniform(0,6))*(z-rise)/.222-.0019
            H.append(grid('fl',lambda u,v:np.stack([-.060+.118*u+.0008*v,Y9(.3+.4*u,rise+.128+.056*v),rise+.128+.056*v+.0012*u],1),40,20,fl_))
        else:
            q=folder(y,(.14 if k==12 else .87 if k==14 else P[i]),(cq.choice(co) if cq.random()<.24 and k!=12 else mt),R.uniform(-.003,.003),R.uniform(.03,.07) if k not in(12,14) else .05,R.uniform(.001,.0035),seed=k,lab=R.choice((0,0,1,2,3)),pages=R.choice((1,2,2,3)))
            if k<13:fr+=q
            else:bk+=q
        y+=R.uniform(.0062,.0125) if k not in(12,13) else .0135;k+=1
    for s in(-1,1):bk.append(rbox('side',(.0035,.86,.20),.0012,st,3,(s*.1585,.25,.085)));bk.append(tube('rim',[(s*.1585,-.17,.187),(s*.1585,.1,.187),(s*.1585,.3,.187),(s*.1585,.68,.187)],.0036,st,16))
    fr.append(rbox('front',(.345,.016,.245),.0035,st,5,(0,-.182,.085)));br=M_('brass',brass);fr.append(rbox('hold',(.085,.003,.040),.0010,br,4,(0,-.1915,.135)));bk.append(rbox('floor',(.33,.9,.004),.0005,st,2,(0,.25,-.006)))
    for x in(-.35,.35):bk.append(rbox('cab',(.33,.90,.5),.004,st,4,(x,.25,-.10)))
    PTS.update(u1=(-.15,HY+.01,.222+rise),u2=(.15,HY+.01,.222+rise),d1=(-.15,HY+.01,.222),d2=(.15,HY+.01,.222),face=(.045,HY,rise+.150),tab=(.0,HY-.002,.222+.006+rise),old=(0,HY,.18+rise),low=(0,HY-.002,.222+.006));return H,fr,bk
def lightA():
    world('interior',.25,.11,0,(.78,.90,1.));area((-.42,.02,.95),(0,.05,.24),(.12,.9),11.5,COLD);area((.62,.50,.60),(0,.1,.2),(.22,.22),9.5,(1,.62,.30));area((.10,-.80,.70),(0,0,.26),(.4,.3),3.4,(.90,.95,1.))
def camA():camera((.050,-.455,.600),(.004,.062,.225),44,5.0,(.0,.0,.262),-1.5)
def shot_A():
    """the drawer, the old folder is up"""
    lightA();drawer(.118);camA()
def shot_O():
    """the same drawer, the old folder is down"""
    lightA();drawer(0.);camA()
def shot_M():
    """mask: red = the old folder, green = everything in front of it"""
    H,fr,bk=drawer(.118);camA()
    for L,c in((H,(1,0,0)),(fr,(0,1,0)),(bk,(0,0,0))):
        g=glow(c,1.)
        for o in L:o.data.materials.clear();o.data.materials.append(g.m)
    S=bpy.context.scene;S.view_settings.view_transform='Raw';S.view_settings.look='None';S.view_settings.exposure=0;S.cycles.use_denoising=False
# ---------------- fifty small drawers
OPEN=[3,7,10,14,16,19,21,25,28,30,34,37,39,42,44,46,48]
def shot_B():
    """card cabinet, fifty drawers in ten columns, seventeen pulled out"""
    world('interior',.55,.26,0,(.90,.95,1.));wd=wood(1);dk=wood(0);br=M_('brass',brass);lb=paper((.80,.77,.69),.55,.03);card_=paper((.74,.68,.55),.7,.06);S=.150;Hh=.128;W=S*10;z0=.62;R=random.Random(3)
    def add(o,loc):q=o.copy();bpy.context.collection.objects.link(q);q.location=loc;return q
    rbox('top',(W+.10,.50,.030),.006,dk,5,(0,.24,z0+5*Hh+.018));rbox('base',(W+.08,.48,.050),.006,dk,5,(0,.24,z0-.030));rbox('backp',(W+.04,.02,5*Hh),.002,dk,2,(0,.46,z0+2.5*Hh))
    for s in(-1,1):
        rbox('sd',(.032,.47,5*Hh+.01),.005,dk,4,(s*(W/2+.016),.235,z0+2.5*Hh))
        for yy in(.05,.42):rbox('leg',(.055,.055,.58),.006,dk,4,(s*(W/2-.03),yy,.30))
    for i in range(11):rbox('v',(.010,.44,5*Hh),.0015,dk,2,(-W/2+i*S,.235,z0+2.5*Hh))
    for j in range(6):rbox('h',(W,.44,.010),.0015,dk,2,(0,.235,z0+j*Hh))
    f=rbox('df',(S-.014,.018,Hh-.014),.0035,wd,4);hp=rbox('hp',(.062,.0025,.046),.0010,br,3);lc=rbox('lc',(.050,.0012,.022),.0002,lb,1);pr=tube('pull',[(-.018,0,0),(-.014,-.013,-.003),(0,-.019,-.005),(.014,-.013,-.003),(.018,0,0)],.0034,br,14)
    sd=rbox('ds',(.006,.36,.085),.001,dk,2);bt=rbox('db',(S-.022,.36,.005),.0005,dk,1);cd=[]
    for v in range(3):
        q_=random.Random(v);V=[];F=[]
        for k in range(150):
            y=.0022*k+q_.uniform(0,.0006);h=.074+q_.uniform(-.0015,.0015)+(.007 if q_.random()<.10 else 0);w=.060;b=len(V);V+=[(-w,y,0),(w,y,0),(w,y+.006,h),(-w,y+.006,h)];F.append((b,b+1,b+2,b+3))
        q=obj('cards',V,F,card_,False);q.modifiers.new('s','SOLIDIFY').thickness=.0007;cd.append(q)
    for n in range(50):
        c,r=n%10,4-n//10;x=-W/2+(c+.5)*S;z=z0+(r+.5)*Hh;out=(R.uniform(.135,.20) if n in OPEN else R.uniform(0,.002));y=-.002-out;add(f,(x,y,z));add(hp,(x,y-.010,z+.010));add(lc,(x,y-.0115,z+.018));add(pr,(x,y-.011,z-.002))
        if out>.1:
            for s in(-1,1):add(sd,(x+s*(S/2-.012),y+.19,z-.008))
            add(bt,(x,y+.19,z-.052));add(cd[n%3],(x,y+.014,z-.049))
    for o in[f,hp,lc,pr,sd,bt]+cd:o.location=(0,0,-9)
    wl=Mat('wall');wl.set(Base_Color=wl.mix(1,(.20,.235,.255),wl.ramp(wl.noise(3,7,.65),[(.3,.80),(.7,1.08)]),'MULTIPLY'),Roughness=.75,Normal=wl.bump(wl.noise(160,5),.20,.002));rbox('wl',(8,.05,5),.001,wl,1,(0,.52,1.5));fl=Mat('floor');fl.set(Base_Color=fl.mix(1,(.12,.115,.105),fl.ramp(fl.noise(8,7,.7),[(.3,.7),(.7,1.15)]),'MULTIPLY'),Roughness=fl.ramp(fl.noise(6,5),[(.3,.18),(.7,.36)]));rbox('fl',(8,8,.02),.001,fl,1,(0,-2.5,-.01))
    area((-1.7,-1.0,2.7),(0,0,.9),(.3,1.4),95,COLD);area((1.9,-1.1,1.7),(.2,0,.9),(.4,.4),38,(1,.70,.40));area((0,-3.2,2.6),(0,0,.8),(1.5,.6),30,(.9,.95,1.));camera((-.62,-3.30,1.92),(.0,.05,.985),42,5.6,(-.1,-.12,.95),0);PTS.update(d=(-W/2+4.5*S,-.18,z0+2.5*Hh))
# ---------------- warning lamp
def shot_C():
    """a turning warning lamp on a steel box in front of a painted wall"""
    world('interior',.55,.11,0,(.72,.86,1.));wl=Mat('wall');pe=wl.ramp(wl.noise(7,8,.72,.6),[(.60,0.),(.63,1.)]);wl.set(Base_Color=wl.mix(pe,wl.mix(1,(.17,.215,.235),wl.ramp(wl.noise(5,7,.65),[(.3,.74),(.7,1.10)]),'MULTIPLY'),(.30,.29,.27)),Roughness=.62,Normal=wl.bump(pe,-.5,.0016,wl.bump(wl.noise(90,6),.35,.003)));rbox('wl',(3,.05,3),.001,wl,1,(0,.145,.3))
    bx=painted((.115,.125,.130),.45);rbox('box',(.230,.15,.170),.006,bx,6,(0,.035,-.085));rbox('lid',(.244,.164,.012),.003,bx,5,(0,.033,-.004))
    for x in(-.098,.098):o=revolve('sc',[(0,.0022),(.0030,.0020),(.0048,.0006),(.0050,0)],chrome(.2),40);o.location=(x,-.030,.002)
    bk=abs_plastic((.020,.021,.024),.34);revolve('bs',smooth_prof([(0,.0305),(.046,.0305),(.0495,.0290),(.0520,.0240),(.0535,.0060),(.0570,.0035),(.0575,.0022),(.0560,.002),(0,.002)],3),bk,160,lambda a,z,r:r+(.0006*math.sin(40*a) if r>.050 and .005<z<.024 else 0))
    rd=clear((.93,.045,.020),.06,(1,.22,.12));R_=.0440;prof=smooth_prof([(R_,.0290),(R_,.095),(R_*.985,.103),(R_*.90,.1115),(R_*.66,.1165),(0,.1180)],5);inn=[(max(0,r-.0024),z-(.0022 if z>.1 else 0)) for r,z in prof][::-1];revolve('dome',prof+inn,rd,220,lambda a,z,r:r+(.0009*math.sin(34*a) if .034<z<.100 and r>.040 else 0))
    rf=grid('refl',lambda u,v:np.stack([.024*np.sin((u-.5)*2.4),.028-.022*np.cos((u-.5)*2.4)*-1.-.022,.038+v*.060],1),40,20,chrome(.07));rf.modifiers.new('s','SOLIDIFY').thickness=.001;o=revolve('bulb',[(.0085*math.sin(t),.066-.013*math.cos(t)) for t in np.linspace(0,math.pi,20)],glow((1,.46,.20),58),40);o.location=(0,-.006,0);revolve('sock',[(0,.030),(.009,.030),(.009,.052),(0,.053)],bk,40)
    l=bpy.data.lights.new('p','POINT');l.energy=3.2;l.color=(1,.10,.04);l.shadow_soft_size=.02;o=bpy.data.objects.new('p',l);bpy.context.collection.objects.link(o);o.location=(0,.064,.085)
    tube('cable',[(.050,.03,.012),(.085,.05,.010),(.100,.09,.02),(.104,.108,.08),(.104,.112,.3),(.106,.112,.8)],.0042,bk,18);area((-.62,-.25,.55),(0,0,.05),(.14,.8),8.5,COLD);area((.55,-.45,.15),(0,0,.04),(.1,.5),2.2,(1,.74,.48));crumbs(120,((-.11,.11),(-.04,.10)),dust(),.002,(.0001,.0005),5,lambda x,y:x*x+y*y<.0036);camera((-.110,-.640,.180),(.000,.0,.066),58,3.5,(.0,-.040,.070),-1);PTS.update(lamp=(0,0,.072))
# ---------------- folder on a desk, bank card clipped to it
def cardobj(loc,rot,n=0,s=1.):
    m=Mat('cardm');c=m.img(f'{TEX}/card{n}.png',m.co((1/.0856,1/.054,1),(0,0,0),'Object',(.5,.5,0)),'EXTEND','sRGB');sm=m.ramp(m.noise(50,6,.6,1),[(.42,0.),(.78,1.)]);sc=m.ramp(m.noise(1,3,.6,0,m.co((60,2200,60),(0,0,.5))),[(.69,0.),(.74,1.)]);m.set(Base_Color=m.mix(m.math('MULTIPLY',sc,.28),c,(.6,.58,.55)),Roughness=m.math('ADD',.26,m.math('MULTIPLY',sm,.16)),Coat_Weight=.35,Coat_Roughness=.10,Normal=m.bump(m.noise(900,2),.04,.0002))
    e=empty(loc,rot);P=[curve2d('crd',[rrect(.0856,.0540,.0032,12)],.00034,.00010,m)];g=Mat('chip');h=g.img(f'{TEX}/chip.png',g.co((1/.0122,1/.0108,1),(0,0,0),'Object',(.5,.5,0)),'EXTEND');g.set(Base_Color=g.mix(h,(.10,.07,.03),(.78,.62,.34)),Metallic=1.,Roughness=.28,Normal=g.bump(h,.6,.0002));P.append(curve2d('chp',[rrect(.0122,.0108,.0018,8)],.00006,.00004,g,(-.0265,.0055,.00046)))
    for o in P:o.parent=e
    e.scale=(s,s,s);return e
def clip_(loc,rz,s=1.):
    Pp=[(.000,.004),(.000,.030),(.0035,.0345),(.0070,.030),(.0070,.006),(.0030,.000),(-.0025,.002),(-.0035,.008),(-.0035,.026),(-.0005,.0300),(.0035,.0265),(.0040,.010)];o=tube('pc',[(x*s,y*s,0) for x,y in Pp],.00052*s,chrome(.10),14);o.location=loc;o.rotation_euler=(0,0,rz);return o
def shot_D():
    """manila folder on a dark desk, sheets sticking out, a card under a clip"""
    world('interior',.58,.15,0,(.86,.94,1.));slab(wood(0),y0=-1,y1=1.3);mt=manila((.50,.32,.15));e=empty((.004,.012,0),(0,0,rad(9)));P=[];W,Hh=.225,.290;R=random.Random(2);pg=paper((.86,.85,.81),.6,.05,f'{TEX}/page0.png');wp=paper((.80,.785,.74),.6,.05)
    def sh(f,mat,nu=60,nv=60,t=.0005):o=grid('s',f,nu,nv,mat);o.modifiers.new('s','SOLIDIFY').thickness=t;P.append(o)
    sh(lambda u,v:np.stack([(u-.5)*W,(v-.5)*Hh+.012*tab(u,.76,.26,.02)*(v>.985),.0006+0*u],1),mt,160,60)
    for i in range(9):
        a=R.uniform(-.018,.018);dx,dy=R.uniform(-.004,.005),R.uniform(-.006,.004)-.004;sh(lambda u,v:(lambda x,y:np.stack([x*math.cos(a)-y*math.sin(a)+dx,x*math.sin(a)+y*math.cos(a)+dy,.0016+.00045*i+.0008*np.sin(u*3+v*2+i)**2*v],1))((u-.5)*.214,(v-.5)*.285),pg if i==8 else wp,30,30,.0002)
    sh(lambda u,v:np.stack([(u-.5)*W-.0030,(v-.5)*Hh-.006,.0066+.0016*np.sin(u*2.2+.3)+.020*np.maximum(0,u-.72)**1.6*(1.2-v)],1),mt,90,90)
    nt=paper((.87,.86,.82),.6,.05,f'{TEX}/page0.png');sh(lambda u,v:(lambda x,y:np.stack([x*math.cos(.10)-y*math.sin(.10)+.016,x*math.sin(.10)+y*math.cos(.10)-.030,.0094+.0005*np.sin(u*3)+.010*np.maximum(0,.16-v)**1.2*u],1))((u-.5)*.125,(v-.5)*.160),nt,40,50,.0002);c=cardobj((-.012,-.050,.0122),(rad(.4),rad(.5),rad(-7)),0);c.parent=e;pass
    lb=paper((.84,.82,.76),.5,.03,f'{TEX}/face.png',.06);g=grid('lb',lambda u,v:np.stack([-.062+.090*u,.066+.043*v,.0092+.0004*np.sin(u*3)],1),20,10,lb);P.append(g)
    for o in P:o.parent=e
    for j,(x,y,rz) in enumerate(((-.155,.190,.25),(.150,.235,-.2))):
        for i in range(6):rbox('fs',(.225,.290,.0032),.0009,mt,3,(x+R.uniform(-.005,.005),y+R.uniform(-.005,.005),.0016+i*.0036),(0,0,rz+R.uniform(-.05,.05)))
    crumbs(120,((-.14,.14),(-.16,.14)),dust(),0,(.0001,.0004),5,lambda x,y:abs(x)<.12 and abs(y)<.15)
    area((-.58,.30,.55),(0,0,0),(.16,.9),8.5,COLD);area((.42,.16,.36),(0,-.03,0),(.16,.16),5.2,(1,.68,.38));area((.0,-.8,.5),(0,0,0),(.6,.3),2.0,(.9,.95,1.));camera((.070,-.305,.225),(.002,-.016,.020),52,5.0,(-.008,-.055,.011),-4);bpy.context.view_layer.update();PTS.update(card=tuple(e.matrix_world@Vector((.018,-.056,.011))),lab=tuple(e.matrix_world@Vector((0,.045,.009))))
# ---------------- closed counter
def shot_E():
    """roller shutter down, padlock, a bell on the counter"""
    world('interior',.58,.22,0,(.84,.93,1.));st=painted((.085,.118,.140),.36);pz=.040
    def slat(u,v):z=v*1.3;q=(z/pz)%1.;return np.stack([(u-.5)*1.5,.150-.0070*np.sin(np.pi*np.clip(q/.86,0,1))**.7+.003*(q>.86),.018+z],1)
    grid('shut',slat,3,1300,st);rbox('bar',(1.5,.026,.070),.004,st,4,(0,.143,.0365));al=steel(0,(.50,.50,.49),.30)
    for x in(-.40,.40):rbox('rail',(.050,.055,2.4),.004,al,4,(x,.140,1.2))
    top=Mat('lam');gr=top.noise(900,3,.8);sc=top.ramp(top.noise(1,3,.6,0,top.co((14,900,14),(0,0,.4))),[(.68,0.),(.74,1.)]);top.set(Base_Color=top.mix(top.math('MULTIPLY',sc,.3),top.mix(1,(.125,.105,.085),top.ramp(gr,[(.35,.55),(.65,1.25)]),'MULTIPLY'),(.34,.31,.27)),Roughness=top.ramp(top.noise(16,6,.6),[(.35,.20),(.7,.38)]));slab(top,y0=-.20,y1=.30,th=.035);rbox('wallb',(1.6,.05,.6),.003,painted((.16,.18,.19)),3,(0,-.15,-.335))
    rbox('hp',(.030,.003,.020),.0010,al,3,(.100,.1290,.0610));tube('st',[(.100,.130,.0540),(.100,.1120,.0540),(.100,.1085,.0590),(.100,.1120,.0640),(.100,.130,.0640)],.0021,al,14)
    br=brass(.22);p=empty((.100,.1135,.0218),(0,rad(4),rad(-9)));q=[rbox('pl',(.040,.0135,.031),.0024,br,5,(0,-.0020,-.0030)),tube('shk',[(-.0125,0,.010),(-.0125,0,.026),(-.0100,0,.0345),(0,0,.0385),(.0100,0,.0345),(.0125,0,.026),(.0125,0,.010)],.0031,chrome(.09),18)];kh=revolve('kh',[(0,.0004),(.0026,.0004),(.0028,0)],plain('k',(.02,.02,.02),.5),24);kh.rotation_euler=(rad(90),0,0);kh.location=(0,-.0090,-.0060);q.append(kh)
    for o in q:o.parent=p
    ch=chrome(.045);B=empty((-.018,-.030,0));P=[revolve('bb',smooth_prof([(0,.0125),(.030,.0125),(.0345,.0105),(.0395,.0040),(.0405,.0014),(.0395,0),(0,0)],4),abs_plastic((.024,.024,.027),.28),120),revolve('dm',smooth_prof([(.0385,.0135),(.0388,.0146),(.0378,.0190),(.0345,.0280),(.0270,.0365),(.0160,.0418),(.0055,.0434),(.0,.0435)],5),ch,160),revolve('bt',smooth_prof([(0,.0415),(.0034,.0420),(.0034,.0500),(.0060,.0512),(.0066,.0530),(.0058,.0552),(0,.0562)],4),ch,60)]
    for o in P:o.parent=B
    crumbs(200,((-.3,.3),(-.15,.13)),dust(),0,(.0001,.0006),5)
    o=revolve('pen',smooth_prof([(0,-.07),(.0006,-.069),(.0030,-.058),(.0042,-.050),(.0042,.060),(0,.061)],4),plastic((.040,.055,.085),.24,0.),50);o.rotation_euler=(rad(90),0,rad(62));o.location=(.085,-.055,.0043);tube('chn',[(.138,-.027,.0043),(.160,-.010,.002),(.175,.02,.002),(.168,.06,.002),(.185,.10,.002)],.0011,chrome(.2),8)
    area((-.45,-.35,.95),(0,.05,0),(.9,.14),13,COLD);area((.65,-.45,.45),(0,.05,.02),(.25,.25),5.5,(1,.70,.40));area((-.75,-.2,.25),(0,0,.03),(.2,.5),2.5,COLD);camera((.030,-.500,.200),(.028,.030,.050),48,5.0,(-.005,-.050,.032),1.5);PTS.update(bell=(-.018,-.055,.036),lock=(.105,.104,.020),shut=(-.11,.143,.16))
# ---------------- a card frozen in ice
def shot_F():
    """credit card inside a clear block of ice on wet slate"""
    world('interior',.52,.34,0,(.82,.93,1.));sl=Mat('slate');h=sl.noise(22,8,.68,.4);sl.set(Base_Color=sl.ramp(h,[(.3,(.020,.024,.030)),(.7,(.055,.062,.072))]),Roughness=sl.ramp(sl.noise(13,5),[(.40,.10),(.60,.42)]),Normal=sl.bump(h,.35,.003,sl.bump(sl.noise(300,4),.15,.0005)));slab(sl,y0=-1,y1=1.4)
    ic=Mat('ice');fr=ic.ramp(ic.noise(44,8,.72,.9),[(.50,.0),(.66,.10),(.80,.42)]);ic.set(Base_Color=(.955,.985,1.),Roughness=fr,IOR=1.29,Transmission_Weight=1.,Normal=ic.bump(ic.noise(26,4,.55,.3),.20,.004,ic.bump(ic.noise(190,3),.06,.0008)));lp=ic.n.new('ShaderNodeLightPath');tr=ic.n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.86,.93,.97,1);mx=ic.n.new('ShaderNodeMixShader');ic.l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);ic.l.new(ic.p.outputs[0],mx.inputs[1]);ic.l.new(tr.outputs[0],mx.inputs[2]);ic.l.new(mx.outputs[0],ic.o.inputs[0])
    b=rbox('ice',(.124,.047,.090),.0125,ic,8,(0,0,.0442),(0,0,rad(14)));tx=bpy.data.textures.new('c','CLOUDS');tx.noise_scale=.030;s=b.modifiers.new('sub','SUBSURF');s.subdivision_type='SIMPLE';s.levels=s.render_levels=3;d=b.modifiers.new('d','DISPLACE');d.texture=tx;d.strength=.0075;d.mid_level=.5;d.texture_coords='LOCAL'
    cardobj((.001,.002,.0455),(rad(83),rad(7),rad(14)),3);R=random.Random(8);air=Mat('air');air.set(Base_Color=(.9,.97,1.),Roughness=.03,IOR=.80,Transmission_Weight=1.);c,s_=math.cos(rad(14)),math.sin(rad(14));sph=revolve('bub',[(math.sin(t),-math.cos(t)) for t in np.linspace(0,math.pi,14)],air,24)
    for k in range(90):
        x=R.uniform(-.050,.050);y=R.choice((-1,1))*R.uniform(.006,.015);z=.010+.070*R.random()**.8;q=sph.copy();bpy.context.collection.objects.link(q);r=.0004*(4**R.random()**2);q.scale=(r,r,r*R.choice((1,1,2.6)));q.location=(x*c-y*s_,x*s_+y*c,z)
    cr=Mat('crack');cr.set(Base_Color=(.86,.93,.98),Roughness=.45);cr.plug(cr.ramp(cr.noise(70,7,.72,1.2),[(.50,0.),(.74,.55)]),cr.p.inputs['Alpha'])
    for cx,cz,w_,h_,a_ in((-.047,.060,.016,.030,.5),(.049,.030,.014,.034,-.4),(.044,.074,.020,.014,1.1),(-.044,.018,.018,.014,.9)):o=grid('crk',lambda u,v:np.stack([(u-.5)*w_*2*np.sqrt(np.clip(1-(2*v-1)**2,0,1)),.0045*np.sin(u*5+v*3),(v-.5)*h_],1),30,30,cr);o.location=(cx*c+.006*s_,cx*s_-.006*c,cz);o.rotation_euler=(.3,a_,rad(14)+a_*.5)
    sph.location=(0,0,-1);wt=Mat('water');wt.set(Base_Color=(.97,.99,1),Roughness=.0,IOR=1.33,Transmission_Weight=1.,Normal=wt.bump(wt.noise(40,2),.05,.002));V=[(0,0,.0011)];n=140
    for i in range(n):a=2*math.pi*i/n;r=1+.16*math.sin(a*3+1)+.08*math.sin(a*7+2)+.05*math.sin(a*13);V.append((.086*r*math.cos(a)+.006,.050*r*math.sin(a)-.008,.0010))
    for i in range(n):x,y,_=V[1+i];V.append((x*1.02,y*1.025,.00005))
    obj('pud',V,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],wt)
    for k in range(34):
        x,y=R.uniform(-.14,.14),R.uniform(-.11,.06)
        if (x/.098)**2+((y+.006)/.060)**2<1:continue
        r=R.uniform(.0008,.0034);q=revolve('dr',[(r*math.sin(t),r*.62*math.cos(t)) for t in np.linspace(0,math.pi/2,9)],wt,28,lambda a,z,r_,k=k:r_*(1+.10*math.sin(2*a+k)));q.location=(x,y,0)
    area((-.40,.42,.42),(0,0,.04),(.35,.5),9.5,(.78,.91,1.));area((.34,.34,.22),(0,0,.04),(.14,.4),4.2,(1,.72,.44));area((.10,-.55,.50),(0,0,.04),(.4,.3),3.6,(.9,.96,1.));area((-.50,-.20,.12),(0,0,.04),(.1,.4),2.4,(.8,.92,1.));camera((.040,-.395,.155),(.002,.0,.034),52,5.0,(.0,-.016,.045),-1.5);PTS.update(ice=(-.030,-.030,.075),card=(.02,0,.045))
# ---------------- letterbox in the snow
def shot_G():
    """a plain steel letterbox by the road, door open, post inside, fresh snow on top"""
    world('forest',.50,.34,6,(.70,.84,1.),.55);R_=.082;Hs=.085;L=.46;st=painted((.060,.085,.110),.34);N=40
    def arch(r,h):return [(-r,0),(-r,h*.5),(-r,h)]+[(r*math.cos(t),h+r*math.sin(t)) for t in np.linspace(math.pi,0,N)][1:-1]+[(r,h),(r,h*.5),(r,0)]
    e=empty((0,0,0),(0,0,rad(20)));A=arch(R_,Hs);n=len(A);V=[(x,y,z) for y in(0,L*.33,L*.66,L) for x,z in A];F=[(k*n+i,k*n+i+1,(k+1)*n+i+1,(k+1)*n+i) for k in range(3) for i in range(n-1)];b=obj('body',V,F,st);b.modifiers.new('s','SOLIDIFY').thickness=.0016;P=[b,rbox('flr',(2*R_,L,.004),.001,st,2,(0,L/2,0))]
    P.append(curve2d('bk',[A],.0012,.0003,st,(0,L-.002,0),(rad(90),0,0)));P.append(tube('rim',[(x*1.005,0,z*1.003) for x,z in A],.0026,st,12));P.append(curve2d('door',[[(x*1.045,z*1.02) for x,z in A]],.0011,.0008,st,(0,-.004,.004),(rad(90+97),0,0)));P.append(tube('kn',[(-.012,-.150,-.022),(-.012,-.152,-.034),(.012,-.152,-.034),(.012,-.150,-.022)],.0030,chrome(.2),12))
    rl=painted((.42,.035,.025),.35);P+=[rbox('flag',(.003,.016,.110),.0010,rl,3,(R_+.006,.10,.150)),rbox('flg2',(.003,.060,.038),.0010,rl,3,(R_+.006,.125,.190))]
    wp=paper((.84,.83,.79),.55,.06);ev=paper((.88,.87,.83),.5,.05,f'{TEX}/env.png');km=paper((.58,.44,.28),.6,.04);Rr=random.Random(4)
    def env(y,z,rx,rz,m,w=.118,h=.205,x0=0.):o=grid('ev',lambda u,v:np.stack([(u-.5)*w,(v-.5)*h,.0016*np.sin(u*3.1)+.0035*np.sin(v*2.5)**2],1),20,30,m);o.modifiers.new('s','SOLIDIFY').thickness=.0016;o.location=(x0,y,z);o.rotation_euler=(rx,0,rz);P.append(o)
    for i in range(7):env(.105+Rr.uniform(-.02,.02),.008+i*.0062,rad(Rr.uniform(-.5,1.5)),Rr.uniform(-.08,.08),(km if i==2 else wp),.125,.225,Rr.uniform(-.008,.008))
    env(.050,.0555,rad(3),.06,ev,.118,.235,.004)
    for o in P:o.parent=e
    sn=Mat('snow');sn.set(Base_Color=(.86,.90,.95),Roughness=.55,Normal=sn.bump(sn.noise(420,6,.75),.55,.0016,sn.bump(sn.noise(60,5),.45,.006)));sn.p.inputs['Subsurface Weight'].default_value=.5;sn.p.inputs['Subsurface Radius'].default_value=(.010,.014,.020);sn.p.inputs['Subsurface Scale'].default_value=1.
    import cv2;q=np.random.default_rng(12);FB=np.zeros((512,512),np.float32);am=1.
    for c_ in(5,11,23,47,95,190):FB+=am*cv2.resize(q.standard_normal((c_,c_)).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC);am*=.60
    FB=(FB-FB.mean())/FB.std();lk=lambda u,v:FB[np.clip((v*511).astype(int),0,511),np.clip((u*511).astype(int),0,511)]
    def cap(u,v):
        t=(u-.5)*2;a=t*1.25;f=lk(u,v);cov=1.15-2.3*np.abs(t)**1.7+.62*f-3.2*np.clip(.045-np.minimum(v,1-v),0,1)/.045;h=.0072*np.clip(cov,0,1)**.6*(1+.22*f)+.0026*np.clip(cov*3,0,1)-.0026;r=R_+.0006+h;return np.stack([r*np.sin(a),.002+v*(L-.006),Hs+r*np.cos(a)],1)
    s=grid('cap',cap,300,420,sn);s.parent=e
    ps=wood(2);rbox('post',(.10,.10,1.3),.006,ps,4,(-.06,.17,-.66),(0,0,rad(20)));rbox('arm',(.09,.44,.035),.004,ps,4,(-.07,.20,-.021),(0,0,rad(20)))
    grid('ground',lambda u,v:np.stack([(u-.5)*16,.3+v*9,-1.15+.13*lk(u,v)+.10*np.sin(v*60+u*25+lk(u,v))+.35*v],1),400,400,sn);area((-1.2,-1.3,1.5),(0,0,.1),(.7,.9),17,(.78,.89,1.));area((.95,-.55,.42),(0,0,.09),(.3,.35),9.5,(1,.66,.36));camera((.210,-.760,.330),(.004,.0,.075),50,4.5,(-.01,-.06,.06),-1);bokeh(9,(4.5,8.),(-.20,.20),(.02,.13),3,[(1,.62,.28),(1,.72,.40)],(5,12),(.02,.035));bpy.context.view_layer.update();PTS.update(env=tuple(e.matrix_world@Vector((.01,-.045,.058))),box=tuple(e.matrix_world@Vector((.08,.02,.11))))
EXP=dict(A=.05,O=.05,M=0,B=.10,C=.05,D=-.22,E=.05,F=.05,G=.0)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP[s]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));import time;t0=time.time();globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene;print('built',round(time.time()-t0,1))
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
