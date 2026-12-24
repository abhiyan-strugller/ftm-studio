"""Photographs for "Same house": front door with a key in it, window in the snow, calculator, fourteen keys on hooks, moving boxes, calendar page.
python scenes.py <shot> <scale> <samples> <out.png> [d]   d = also write a depth map. Screen spots of named parts go to points_<shot>.json"""
import sys,os,math,random,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
from textures import KEYS,kcol,DARK,LITE
from bpy_extras.object_utils import world_to_camera_view as w2c
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex'));PTS={}
def empty(loc=(0,0,0),rot=(0,0,0)):e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.location=loc;e.rotation_euler=rot;return e
def put(o,xa,nrm,loc,par=None):
    """lay a flat object: local x -> xa, local z -> nrm"""
    x=Vector(xa).normalized();z=Vector(nrm);z=(z-x*z.dot(x)).normalized();y=z.cross(x);m=Matrix((x,y,z)).transposed().to_4x4();m.translation=Vector(loc);o.matrix_world=m
    if par:o.parent=par
    return o
def enamel(col,r=.30,wear=.5):
    """old gloss paint: brush lines, small chips, dust that sits in the pores"""
    m=Mat('enamel');br=m.noise(1,4,.6,0,m.co((420,420,9)));d=m.ramp(m.noise(24,8,.72,.6),[(.45,0.),(.80,1.)]);c=m.mix(1,col,m.ramp(m.noise(7,5),[(.3,.80),(.7,1.10)]),'MULTIPLY');c=m.mix(m.math('MULTIPLY',d,.16*wear),c,(.36,.33,.30));ch=m.ramp(m.noise(120,6,.7,.5),[(.735,0.),(.75,1.)]);c=m.mix(m.math('MULTIPLY',ch,.6*wear),c,tuple(min(1,x*.35+.10) for x in col))
    m.set(Base_Color=c,Roughness=m.math('ADD',m.ramp(m.noise(40,6,.6),[(.35,r-.06),(.7,r+.10)]),m.math('MULTIPLY',d,.15)),Normal=m.bump(br,.22,.0004,m.bump(m.noise(30,3),.06,.002,m.bump(ch,-.25,.0003))));return m
def brass(r=.24,col=(.66,.47,.20),old=1.):
    m=Mat('brass');t=m.noise(90,7,.68,.8);sc=m.ramp(m.noise(1,3,.6,0,m.co((1500,1500,60),(0,.4,.5))),[(.66,0.),(.73,1.)]);pt=m.ramp(t,[(.38,0.),(.70,1.)]);c=m.mix(m.math('MULTIPLY',pt,.62*old),col,(.17,.10,.045));m.set(Base_Color=c,Metallic=1.,Roughness=m.math('ADD',m.ramp(t,[(.3,r-.06),(.7,r+.16)]),m.math('MULTIPLY',sc,-.05)),Normal=m.bump(sc,-.12,.00015,m.bump(m.noise(300,4),.05,.0003)));return m
HEAD=dict(r=[(.0125*math.cos(t),.0118*math.sin(t)) for t in np.linspace(.36,2*math.pi-.36,44)],
 h=[(.0115,.0045),(.0095,.0105),(.0,.0125),(-.0090,.0085),(-.0122,.0),(-.0090,-.0085),(.0,-.0125),(.0095,-.0105),(.0115,-.0045)],
 s=[(.0120,.0045),(.0110,.0105),(.0085,.0122),(-.0085,.0122),(-.0118,.0095),(-.0122,.0),(-.0118,-.0095),(-.0085,-.0122),(.0085,-.0122),(.0110,-.0105),(.0120,-.0045)])
def key(kind,mat,seed=0,L=.046):
    """a real door key: head with a hole, milled groove, cuts of random depth"""
    R=random.Random(seed);b=[(.0125,-.0041),(L-.002,-.0041),(L+.0015,-.0012),(L-.0025,.0030)];x=L-.004;n=5;st=(L-.0225)/n
    for i in range(n):q=R.uniform(.0006,.0032);b+=[(x-.0008,.0040-q*.4),(x-st*.32,.0040-q),(x-st*.62,.0040-q),(x-st*.95,.0037)];x-=st
    b+=[(.0150,.0041),(.0125,.0041)];hd=HEAD[kind];hd=hd if kind=='r' else hd;hole=[(-.0072+.0027*math.cos(t),.0027*math.sin(t)) for t in np.linspace(0,-2*math.pi,24,False)]
    e=empty();o=curve2d('key',[hd+b,hole],.00090,.00022,mat);o.parent=e
    for s in(1,-1):g=rbox('groove',(L-.018,.0011,.0002),.00005,Mat('gd').set(Base_Color=(.06,.05,.04),Metallic=.9,Roughness=.5),2,((L+.016)/2,-.0014,s*.00108));g.parent=e
    return e
def ring(c,r,mat,xa,ya,th=.00085,turns=2):
    """split ring in the plane spanned by xa, ya"""
    X,Y=Vector(xa).normalized(),Vector(ya).normalized();N=X.cross(Y);P=[tuple(Vector(c)+X*r*math.cos(t)+Y*r*math.sin(t)+N*(.0009*(t/(2*math.pi)-turns/2))) for t in np.linspace(0,2*math.pi*turns,30*turns)];return tube('ring',P,th,mat,12)
def cp(d,r,u):
    """world point at depth d, r to the right, u up, seen from the camera"""
    bpy.context.view_layer.update();return bpy.context.scene.camera.matrix_world@Vector((r,u,-d))
def bokeh(n,d,rx,ux,seed,cols,p=(6,22),s=(.010,.016)):
    R=random.Random(seed)
    for _ in range(n):
        D=R.uniform(*d);o=revolve('b',[(math.sin(t),math.cos(t)) for t in np.linspace(0,math.pi,11)],glow(R.choice(cols),R.uniform(*p)),18);q=R.uniform(*s);o.scale=(q,q,q);o.location=cp(D,R.uniform(*rx)*D,R.uniform(*ux)*D)
WARM=[(1,.60,.26),(1,.66,.32),(1,.55,.20),(1,.70,.40)];XM=WARM*3+[(1,.16,.08),(.25,.9,.35),(.30,.50,1.),(1,.16,.08)]
# ---------------- shots
def door():
    d=empty((0,0,0),(0,0,math.radians(13)));red=enamel((.235,.020,.018),.27);T=[]
    T.append(rbox('core',(.80,.030,2.0),.002,red,3,(-.345,.026,0)))
    for x0,x1,z0,z1 in((-.062,.055,-1.,1.),(-.745,-.062,-.145,.02),(-.745,-.062,.72,1.)):T.append(rbox('st',(x1-x0-.0006,.014,z1-z0),.0028,red,5,((x0+x1)/2,.007,(z0+z1)/2)))
    for z0,z1 in((.02,.72),(-1.,-.145)):      # sunk panel with a raised middle
        T.append(rbox('pn',(.60,.008,z1-z0-.075),.0045,red,6,(-.4035,.0085,(z0+z1)/2)))
        T.append(rbox('bd',(.010,.008,z1-z0),.0036,red,5,(-.068,.0075,(z0+z1)/2)))
        for z in(z0+.005,z1-.005):T.append(rbox('bd',(.68,.008,.010),.0036,red,5,(-.403,.0075,z)))
    br=brass();dk=Mat('hole');dk.set(Base_Color=(.004,.004,.004),Roughness=.8)
    ro=revolve('ros',smooth_prof([(0,.0135),(.0185,.0135),(.0215,.0128),(.0262,.0085),(.0292,.0068),(.0318,.0048),(.0326,.0015),(.0326,0)],3),br,160);cy=revolve('cyl',[(0,.0152),(.0122,.0152),(.0128,.0148),(.0130,.0125)],brass(.30,(.60,.45,.22),.7),100);sl=rbox('slot',(.0022,.0105,.0006),.0002,dk,2,(0,0,.01535))
    for o in(ro,cy,sl):o.rotation_euler=(math.radians(90),0,0);T.append(o)
    sl.location=(0,-.01535,0);kb=revolve('knob',smooth_prof([(0,.066),(.012,.0655),(.0215,.0610),(.0268,.0525),(.0262,.0440),(.0200,.0370),(.0128,.0320),(.0112,.0240),(.0125,.0160),(.0200,.0120),(.0290,.0095),(.0322,.0060),(.0328,0)],4),br,180);kb.rotation_euler=(math.radians(90),0,0);kb.location=(0,0,-.128);T.append(kb)
    ni=chrome(.16);kb2=brass(.20,(.72,.52,.24),.5);k=key('r',kb2,3);put(k,(0,1,0),(1,0,0),(0,-.0375,0));T.append(k)
    hz=(0,-.0375-.0072,0);c=(0,hz[1],-.0116);T.append(ring(c,.0125,ni,(1,0,0),(0,.10,1)));b0=(0,hz[1]-.001,-.0243)
    for kd,m,xa,off,sd in(('h',ni,(-.42,.10,-1),(-.0035,-.0022,-.0045),5),('s',ni,(.28,.12,-1),(.0045,.0026,-.0045),8)):q=key(kd,m,sd);X=Vector(xa).normalized();put(q,xa,(.25,-1,0),tuple(Vector(b0)+Vector(off)+X*.0040));T.append(q)
    wo=leather((.20,.095,.040));L=[(-.0195,-.022),(.0195,-.022),(.0195,.004),(.0238,.004),(0,.0245),(-.0238,.004),(-.0195,.004)][::1];ho=[(.0018*math.cos(t),.0155+.0018*math.sin(t)) for t in np.linspace(0,-2*math.pi,20,False)];dr=[(-.0045,-.0221),(-.0045,-.008),(.0045,-.008),(.0045,-.0221)]
    fb=empty();o=curve2d('fob',[L,ho],.0014,.0005,wo);o.parent=fb;th=Mat('thread');th.set(Base_Color=(.70,.60,.44),Roughness=.85);In=[(-.0165,-.019),(.0165,-.019),(.0165,.0065),(0,.0205),(-.0165,.0065)]
    for a,b in zip(In,In[1:]+In[:1]):
        a,b=np.array(a),np.array(b);n=max(3,int(np.hypot(*(b-a))/.0031))
        for i in range(n):p,q=a+(b-a)*((i+.18)/n),a+(b-a)*((i+.82)/n);t=tube('st',[(*p,.0019),(*((p*2+q)/3),.0023),(*((p+q*2)/3),.0023),(*q,.0019)],.00030,th,8);t.parent=fb
    for x0,x1,y0,y1 in((-.0115,-.0035,-.0035,.0045),(.0035,.0115,-.0035,.0045),(-.0040,.0040,-.0185,-.0075)):w=rbox('pr',(x1-x0,y1-y0,.0006),.0004,leather((.075,.034,.016)),3,((x0+x1)/2,(y0+y1)/2,.0018));w.parent=fb
    T.append(ring((.0005,b0[1]-.004,b0[2]-.0066),.0066,ni,(.2,1,0),(0,0,1),.0006,1));put(fb,(1,.10,-.05),(.10,-1,.03),(.0008,b0[1]-.0085,b0[2]-.0130-.0155));T.append(fb)
    for o in T:
        if o.parent is None:o.parent=d
    return d
def shot_A():
    """front door ajar, key in the lock, warm room behind"""
    world('interior',.62,.10,0,(1.,.74,.48));d=door();camera((.335,-.560,.085),(.012,.0,-.030),58,2.6,(.0,-.045,-.035),1.5)
    bokeh(95,(2.6,3.6),(-.10,.24),(-.22,.26),4,XM,(5,20),(.008,.013));bg=Mat('w');bg.set(Base_Color=(.30,.17,.09),Roughness=.9);o=rbox('wall',(5,.05,4),.01,bg,2,tuple(cp(4.3,0,0)));o.rotation_euler=(0,0,math.radians(31));p=cp(3.6,.9,.6);area(tuple(p),tuple(cp(4.3,.3,0)),(.5,.5),60,(1,.62,.30))
    area((.75,-.75,.75),(0,0,-.02),(.30,.40),9.5,(1,.86,.68));area((-.55,-.95,.35),(0,0,-.02),(.6,.9),6.5,(.45,.62,1.));area(tuple(cp(1.6,.25,.1)),(.05,.02,0),(.5,.9),5,(1,.66,.36))
    bpy.context.view_layer.update();M=d.matrix_basis.to_3x3();PTS.update(key=tuple(M@Vector((0,-.040,.004))),fob=tuple(M@Vector((.0,-.056,-.060))),edge=(.055,.02,.05))
def shot_G():
    """a window in the snow, a candle light inside"""
    world('sunset',.30,.16,0,(.42,.60,1.),.6);wh=enamel((.60,.60,.58),.36,.8);sd=enamel((.145,.185,.215),.48,.9)
    for i in range(16):z=-.62+i*.098;b=rbox('clap',(1.1,.016,.112),.002,sd,3,(-.92,.022,z),(math.radians(-4.2),0,0));b=rbox('clap',(1.1,.016,.112),.002,sd,3,(.92,.022,z),(math.radians(-4.2),0,0))
    for i in range(6):rbox('clap',(3,.016,.112),.002,sd,3,(0,.022,-.72+i*.098+.012),(math.radians(-4.2),0,0))
    for x in(-.330,.330):rbox('cas',(.085,.030,1.5),.004,wh,4,(x,.002,.68))
    rbox('sill',(.80,.105,.030),.006,wh,5,(0,-.022,-.085),(math.radians(5),0,0));rbox('ap',(.72,.022,.07),.004,wh,4,(0,.004,-.134))
    for x in(-.262,.262):rbox('sash',(.050,.034,1.3),.003,wh,4,(x,.034,.60))
    rbox('sash',(.53,.034,.062),.003,wh,4,(0,.034,-.036))
    for z in(.262,.545):rbox('mun',(.50,.026,.019),.004,wh,5,(0,.034,z))
    rbox('mun',(.0184,.0252,1.2),.004,wh,5,(0,.0342,.60))
    for z in(.262,.545):rbox('joint',(.0180,.0240,.0180),.0004,wh,2,(0,.0344,z))
    g=Mat('pane');gl=g.n.new('ShaderNodeBsdfGlossy');gl.inputs[1].default_value=.02;tr=g.n.new('ShaderNodeBsdfTransparent');fr=g.n.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.45;fg=g.ramp(g.math('ADD',g.noise(7,8,.7,1.5),g.ramp(g.co((1,1,1)),[(0.,.0),(1.,.0)])),[(.46,0.),(.76,.42)]);di=g.n.new('ShaderNodeBsdfTranslucent');di.inputs[0].default_value=(.75,.82,.9,1);a=g.n.new('ShaderNodeMixShader');g.l.new(fr.outputs[0],a.inputs[0]);g.l.new(tr.outputs[0],a.inputs[1]);g.l.new(gl.outputs[0],a.inputs[2]);b=g.n.new('ShaderNodeMixShader');g.l.new(fg,b.inputs[0]);g.l.new(a.outputs[0],b.inputs[1]);g.l.new(di.outputs[0],b.inputs[2]);g.l.new(b.outputs[0],g.o.inputs[0]);obj('pane',[(-.25,.036,-.02),(.25,.036,-.02),(.25,.036,1.2),(-.25,.036,1.2)],[(0,1,2,3)],g,False)
    sn=Mat('snow');sn.set(Base_Color=(.86,.89,.93),Roughness=.62,Normal=sn.bump(sn.noise(900,4,.75),.45,.0008,sn.bump(sn.noise(120,5,.6),.35,.004)));sn.p.inputs['Subsurface Weight'].default_value=.45;sn.p.inputs['Subsurface Radius'].default_value=(.004,.006,.010)
    def mound(x0,x1,y0,y1,z,h,seed):
        def fn(u,v):
            x=x0+(x1-x0)*u;y=y0+(y1-y0)*v;e=np.clip(np.minimum(u,1-u)*(x1-x0)/h*.9,0,1)*np.clip(np.minimum(v*1.0,1.6-v)*(y1-y0)/h*1.2,0,1);e=np.sqrt(np.clip(1-(1-e)**2,0,1));w=.74+.20*np.sin(x*17+seed)+.13*np.sin(x*41+seed*2+y*30)+.07*np.sin(x*97+y*80+seed);lo=.0035*np.sin(x*63+seed);return np.stack([x,y+lo*(v<.05),z+h*e*w],1)
        grid('snow',fn,260,60,sn)
    mound(-.385,.385,-.066,.020,-.071,.046,1.)
    for x0,x1 in((-.236,-.010),(.010,.236)):
        for z in(.2712,.5542):mound(x0,x1,.019,.036,z,.010,z*30+x0*9)
        mound(x0,x1,.016,.036,-.0055,.020,x0*30)
    cu=paper((.80,.74,.62),.8,.45,strength=.3)      # curtain, candle light on the inner sill
    for s in(-1,1):
        def fn(u,v,s=s):x=s*(.27-.125*u*(1-.35*np.sin(v*2.2)));return np.stack([x,.135+.012*np.sin(u*26+s)+.004*np.sin(u*61+v*3),-.08+1.4*v],1)
        grid('cur',fn,160,30,cu)
    iv=Mat('iv');iv.set(Base_Color=(.80,.74,.60),Roughness=.45);iv.p.inputs['Subsurface Weight'].default_value=.3;iv.p.inputs['Subsurface Radius'].default_value=(.01,.006,.003);bz=brass(.22);rbox('in',(.9,.16,.02),.004,wh,4,(0,.13,-.052))
    X=-.112;c=revolve('cd',[(0,0),(.036,0),(.038,.003),(.034,.010),(.013,.014),(.0125,.022),(0,.022)],bz,100);c.location=(X,.105,-.042);c=revolve('cs',smooth_prof([(.0108,.018),(.0108,.120),(.0102,.128),(.0062,.130),(0,.130)],3),iv,60);c.location=(X,.105,-.042)
    bl=revolve('fl',smooth_prof([(0,.0),(.0045,.002),(.0078,.012),(.0072,.021),(.0040,.033),(.0012,.043),(0,.046)],4),glow((1.,.50,.17),26),40);bl.location=(X,.105,.090);l=bpy.data.lights.new('p','POINT');l.energy=1.5;l.color=(1,.60,.28);l.shadow_soft_size=.02;lo=bpy.data.objects.new('p',l);bpy.context.collection.objects.link(lo);lo.location=(X,.095,.112)
    camera((.20,-1.10,.165),(.004,.03,.108),64,2.8,(X,.07,.06),-1);bg=Mat('w');bg.set(Base_Color=(.34,.20,.11),Roughness=.9);rbox('wall',(6,.05,4),.01,bg,2,(0,3.6,0));area((.6,2.4,1.3),(0,3.6,.1),(.5,.5),55,(1,.62,.30))
    bokeh(80,(3.0,4.2),(-.13,.16),(-.12,.20),7,XM,(5,18),(.011,.017));area((-1.2,-1.6,1.5),(0,0,0),(1.6,1.6),26,(.42,.60,1.));area((1.3,-.9,.9),(.1,0,0),(.3,.3),5,(1,.68,.38));PTS.update(candle=(X,.105,.112),snow=(.12,-.03,-.03))
def shot_B():
    """a desk calculator on a table with loose papers and a pencil"""
    world('interior',.60,.55);slab(wood(0),y1=.7);c=empty((.0,.0,.0),(0,0,.16));bd=abs_plastic((.030,.032,.036),.36);T=[];W,H=.106,.152;tl=math.radians(4)
    T.append(rbox('body',(W,H,.015),.0042,bd,6,(0,0,.0095)));T.append(rbox('face',(W-.008,H-.008,.0012),.0005,abs_plastic((.060,.063,.070),.30),3,(0,0,.0172)));T.append(rbox('bez',(W-.016,.034,.0014),.0006,abs_plastic((.012,.012,.013),.16),3,(0,.050,.0180)))
    def quad(w,h,loc,mat):x,y,z=loc;o=obj('q',[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],[(0,1,2,3)],mat,False,np.array([(0,0),(1,0),(1,1),(0,1)]));T.append(o);return o
    lc=Mat('lcd');lc.set(Base_Color=lc.img(f'{TEX}/lcd.png',None,'EXTEND','sRGB'),Roughness=.20,Normal=lc.bump(lc.noise(300,3),.02,.0002));lc.p.inputs['Coat Weight'].default_value=.6;lc.p.inputs['Coat Roughness'].default_value=.05;quad(.078,.0200,(0,.050,.01875),lc)
    lin=lambda c:tuple(((x+.055)/1.055)**2.4 if x>.04 else x/12.92 for x in c)
    for i,k in enumerate(KEYS):
        x=(i%5-2)*.0186;y=.0165-(i//5)*.0190;col=lin(kcol(i,k)[::1]);m=Mat('k');m.set(Base_Color=m.mix(1,m.img(f'{TEX}/k{i}.png',m.co((1/.0140,1/.0118,1),(0,0,0),'Object',(.5,.5,0)),'EXTEND','sRGB'),m.ramp(m.noise(70,5,.65),[(.3,.82),(.7,1.05)]),'MULTIPLY'),Roughness=m.ramp(m.noise(120,5,.6),[(.3,.26),(.7,.44)]),Normal=m.bump(m.noise(1400,2),.08,.0002));o=rbox('key',(.0152,.0130,.0052),.0017,m,5,(x,y,.0196));T.append(o)
    for o in T:o.parent=c
    pp=paper((.83,.825,.80),.55,.05)
    for x,y,rz,z in((.075,.10,-.30,.0004),(.030,.15,.12,.0044)):
        def fn(u,v,z=z):return np.stack([(u-.5)*.21,(v-.5)*.28,z+.0005*np.sin(u*4+v*3)+.004*np.maximum(0,u-.85)*(z>.002)+.0003*np.sin(v*7)],1)
        o=sheet(pp,fn,60,80);o.location=(x,y,0);o.rotation_euler=(0,0,rz)
    bodyc=Mat('yel');bodyc.set(Base_Color=bodyc.mix(bodyc.ramp(bodyc.noise(300,5,.7),[(.66,0.),(.70,.8)]),(.62,.33,.030),(.36,.24,.13)),Roughness=.30);wd=Mat('pw');wd.set(Base_Color=(.60,.42,.25),Roughness=.7);gr=Mat('gr');gr.set(Base_Color=(.05,.05,.055),Metallic=.4,Roughness=.35);al=chrome(.25);ru=Mat('ru');ru.set(Base_Color=(.62,.26,.22),Roughness=.7);p=empty((-.083,-.082,.0040),(0,math.radians(90),1.28))
    for pr,m,sg in(([(0,0),(.0007,.0024)],gr,24),([(.0007,.0024),(.0036,.0150)],wd,24),([(.0036,.0150),(.0037,.0155),(.0037,.150)],bodyc,6),([(.0037,.150),(.0039,.151),(.0038,.153),(.0040,.155),(.0038,.157),(.0040,.159),(.0038,.162)],al,40),([(.0036,.162),(.0036,.170),(.0028,.1725),(0,.173)],ru,40)):
        o=revolve('pc',pr,m,sg);o.parent=p
        if sg==6:
            for q in o.data.polygons:q.use_smooth=False
    crumbs(200,((-.2,.2),(-.2,.3)),dust(),0,(.00012,.0005),9);area((-.70,.40,.55),(0,0,0),(.5,.7),14,(1,.90,.74));area((.8,-.5,.6),(0,0,0),(.5,.5),2.2,(.70,.82,1));camera((-.095,-.445,.330),(.003,.004,.010),72,3.2,(.002,.030,.019),-2.5);bokeh(26,(1.5,2.2),(-.2,.2),(.10,.30),5,WARM,(4,10),(.012,.018));M=c.matrix_basis;R=Matrix.Rotation(.16,3,'Z');P=lambda x,y,z=.019:tuple(R@Vector((x,y,z)));PTS.update(lcd=P(.018,.050),eq=P(.0372,-.0595,.023),plus=P(.0372,-.0405,.023),l0=P(-.039,.040),l1=P(.039,.040),l2=P(.039,.060),l3=P(-.039,.060))
def shot_C():
    """fourteen keys on a hook board by the door"""
    world('interior',.64,.50);bd=wood(1);wl=enamel((.36,.39,.37),.55,.9);rbox('wall',(3,.03,3),.002,wl,2,(0,.030,0))
    b=rbox('board',(.30,.018,.235),.004,bd,5,(0,.006,0));br=brass(.22);ni=chrome(.17);b2=brass(.24,(.70,.50,.23),.8);b3=brass(.27,(.52,.33,.19),1.);R=random.Random(12);n=0
    for j in range(2):
        for i in range(7):
            x=(i-3)*.0365;z=.078-j*.100;y=-.003;q=revolve('hb',[(0,.0032),(.0046,.0030),(.0052,.0016),(.0055,0)],br,40);q.rotation_euler=(math.radians(90),0,0);q.location=(x,y,z);tube('hook',[(x,y,z),(x,y-.007,z),(x,y-.0095,z-.001),(x,y-.0100,z-.006),(x,y-.0125,z-.0115),(x,y-.0175,z-.0105),(x,y-.0200,z-.0055),(x,y-.0200,z-.0020)],.00125,br,12)
            hp=Vector((x,y-.0135,z-.0118));a=R.gauss(0,.055);xa=Vector((math.sin(a),R.uniform(.02,.09),-math.cos(a))).normalized();k=key('rhs'[R.randint(0,2)],(ni,b2,ni,b3,b2)[R.randint(0,4)],n*7+1,R.choice((.044,.047,.050)));nr=(R.uniform(-.40,.40),-1,.05);put(k,xa,nr,tuple(hp+xa*(.0072-.0016)));PTS[f'k{n}']=tuple(hp+xa*.0085);n+=1
    area((-.75,-.35,.55),(0,0,0),(.45,.6),11,(1,.90,.76));area((.7,-.8,.2),(0,0,0),(.5,.6),2.4,(.62,.78,1));camera((-.150,-.88,.078),(.0,.0,-.012),63,3.5,(-.01,-.012,-.005),0)
def cardboard():
    m=Mat('card');fl=m.noise(1,1,.4,0,m.co((2,2,330)));f=m.noise(900,5,.75);cl=m.noise(3.5,3,.5);c=m.mix(1,(.325,.200,.108),m.ramp(cl,[(.3,.84),(.7,1.10)]),'MULTIPLY');c=m.mix(1,c,m.ramp(m.noise(1,3,.6,0,m.co((60,60,900))),[(.3,.90),(.7,1.07)]),'MULTIPLY');sp=m.ramp(m.noise(1300,3,.7),[(.64,0.),(.70,1.)]);c=m.mix(m.math('MULTIPLY',sp,.35),c,(.16,.09,.045));s=m.ramp(m.noise(1,3,.6,0,m.co((8,8,240),(0,.8,.3))),[(.72,0.),(.78,1.)]);c=m.mix(m.math('MULTIPLY',s,.22),c,(.55,.40,.26));pt=m.ramp(m.geo('Pointiness'),[(.51,0.),(.60,1.)]);c=m.mix(m.math('MULTIPLY',pt,.55),c,(.58,.43,.29))
    m.set(Base_Color=c,Roughness=.82,Normal=m.bump(fl,.16,.0010,m.bump(f,.10,.0003,m.bump(m.noise(4.5,1,.4),.30,.020))));m.p.inputs['Specular IOR Level'].default_value=.22;return m
def shot_D():
    """moving boxes in an empty room, low winter sun through a window"""
    world('interior',.25,.30);R=random.Random(4);wl=enamel((.60,.565,.50),.62,.7)
    for i in range(26):
        for j in range(3):
            w=wood(1) if (i*3+j)%7 in(0,3) else None
    m1,m2=wood(1),wood(1);W=.125
    for i in range(22):
        y=-1.6+i*W;x0=-3+R.uniform(0,1.2);k=0
        while x0<2.6:L=R.uniform(1.1,1.9);o=rbox('pl',(L-.0012,W-.0012,.02),.0012,m1 if (i+k)%2 else m2,2,(x0+L/2,y,-.010));x0+=L;k+=1
    rbox('wall',(6,.05,3),.003,wl,2,(0,1.12,1.5));rbox('sk',(6,.022,.145),.005,enamel((.70,.69,.66),.34,.8),4,(0,1.085,.0725));cb=cardboard();tp=Mat('tape');tp.set(Base_Color=(.36,.19,.065),Roughness=.16,Normal=tp.bump(tp.noise(60,5,.6,1),.30,.0015));tp.p.inputs['Coat Weight'].default_value=.5
    def box(w,d,h,loc,rz,open_=False):
        e=empty(loc,(0,0,rz));t=.0045
        for sx,sy,a,b in((0,-1,w,t),(0,1,w,t),(-1,0,t,d),(1,0,t,d)):o=rbox('s',(a,b,h),.0016,cb,3,(sx*(w-t)/2,sy*(d-t)/2,h/2));o.parent=e
        if open_:
            for s in(-1,1):o=rbox('f',(w-.006,d*.48,t),.0014,cb,3,(0,s*(d/2+d*.24*math.cos(1.0)),h-d*.24*math.sin(1.0)*(-1 if s<0 else 1)*0-.02-.06),(s*-1.05,0,0));o.parent=e
        else:
            for s in(-1,1):o=rbox('f',(w-.002,d/2-.0016,t),.0014,cb,3,(0,s*d/4,h+.0015+.001*R.random()),(s*R.uniform(-.004,.010),0,0));o.parent=e
            o=rbox('tp',(w+.0012,.048,.0004),.0001,tp,2,(0,.002,h+.0052));o.parent=e
            for s in(-1,1):o=rbox('tp',(.0004,.048,.075),.0001,tp,2,(s*(w/2+.0005),.002,h-.034));o.parent=e
        return e
    box(.46,.40,.36,(-.10,.42,0),.16);box(.38,.32,.27,(-.12,.40,.366),-.10);box(.42,.36,.30,(.40,.62,0),-.24);box(.34,.28,.20,(.22,.02,0),-.42);box(.40,.34,.40,(-.62,.70,0),.05)
    ink=Mat('ink');ink.set(Base_Color=(.045,.030,.022),Roughness=.8);e3=empty((-.12,.40,.366),(0,0,-.10))      # "this side up" print and keys on the upper box
    for k in(-1,1):
        x=-.085+k*.017;a=curve2d('ar',[[(x-.005,-.028),(x+.005,-.028),(x+.005,.004),(x+.013,.004),(x,.024),(x-.013,.004),(x-.005,.004)]],.00006,.00002,ink,(.215,-.1602,.105),(math.radians(90),0,0));a.parent=e3
    a=curve2d('ar',[[(-.120,-.040),(-.050,-.040),(-.050,-.035),(-.120,-.035)]],.00006,.00002,ink,(.215,-.1602,.105),(math.radians(90),0,0));a.parent=e3
    kz=.6465;k=key('r',brass(.20,(.72,.52,.24),.5),3);put(k,(.9,-.45,0),(0,0,1),(.012,.292,kz));k2=key('h',chrome(.17),6);put(k2,(.7,-.75,0),(.05,.05,1),(.004,.288,kz+.0024));ring((-.003,.298,kz+.002),.0125,chrome(.14),(1,0,0),(0,1,.08))
    ro=paper((.86,.85,.80),.7,.05);q=revolve('roll',[(.026,0),(.026,.048),(.052,.048),(.052,0),(.026,0)],tp,80);q.location=(-.17,.40,.642);q=revolve('roll2',[(.0245,-.0005),(.0245,.0485),(.027,.0485),(.027,-.0005)],cardboard(),60);q.location=(-.17,.40,.642)
    su=bpy.data.lights.new('s','SUN');su.energy=5.2;su.color=(1,.80,.58);su.angle=math.radians(.8);so=bpy.data.objects.new('s',su);bpy.context.collection.objects.link(so);dv=Vector((.74,.62,-.46));so.rotation_euler=dv.to_track_quat('-Z','Y').to_euler();bl=Mat('bl');bl.set(Base_Color=(.05,.05,.05),Roughness=.9);X=-2.6
    def bar(y0,y1,z0,z1):o=rbox('g',(.03,y1-y0,z1-z0),.002,bl,2,(X,(y0+y1)/2,(z0+z1)/2));o.visible_camera=False
    bar(-6,-2.35,-1,6);bar(-1.0,6,-1,6);bar(-2.35,-1.0,-1,1.05);bar(-2.35,-1.0,2.6,6);bar(-1.70,-1.65,1,2.7);bar(-2.35,-1.0,1.80,1.85)
    area((-2.2,-1.6,1.7),(0,.4,.2),(1.1,1.4),46,(.62,.76,1.));area((1.6,-1.8,1.9),(0,.5,.3),(1.2,1.2),10,(1,.86,.70));camera((.50,-1.28,1.10),(-.005,.32,.485),58,2.0,(.0,.27,.62),-1);PTS.update(box=(-.02,.24,.52),keys=(.02,.285,.65))
def shot_E():
    """a January page on a table, a pen and a house key next to it"""
    world('interior',.66,.60);slab(wood(2),y1=.6);PW,PH=.200,.156;rz=-.10;R=Matrix.Rotation(rz,3,'Z');pg=paper((.92,.915,.89),.5,.05,f'{TEX}/cal.png');un=paper((.80,.79,.76),.6,.05)
    for k,m in((0,un),(1,un),(2,pg)):
        def fn(u,v,k=k):return np.stack([(u-.5)*PW,(v-.5)*PH,.0005+.0009*k+.0007*np.sin(u*3.3)*(1-v)+(.050 if k==2 else .0)*np.maximum(0,u-.70)**1.8*np.maximum(0,.55-v)+.0003*np.sin(v*9)],1)
        o=sheet(m,fn,120,100);o.rotation_euler=(0,0,rz)
    wi=chrome(.14)
    for i in range(30):x=(i-14.5)*.00645;c=R@Vector((x,PH/2-.0015,.0035));P=[tuple(c+R@Vector((0,.0050*math.cos(t),.0050*math.sin(t)))) for t in np.linspace(0,2*math.pi,14,False)];tube('w',P,.00052,wi,8,True)
    b2=brass(.22,(.72,.52,.24),.6);k=key('r',b2,3);put(k,(.85,-.5,0),(0,0,1),(-.050,-.106,.0024));k2=key('h',chrome(.17),6);put(k2,(.95,.12,0),(.05,.05,1),(-.056,-.098,.0050));ring((-.0625,-.1005,.0034),.0115,wi,(1,0,0),(0,1,.08))
    pb=abs_plastic((.20,.012,.012),.22);st=chrome();pen=empty((.052,.016,.0068),(0,math.radians(90),.72))
    for pr,mt in(([(0,0),(.0004,.0001),(.0006,.0025),(.0016,.007),(.0036,.018),(.0043,.028),(.0044,.030)],st),([(.0044,.030),(.0048,.0305),(.0050,.05),(.0050,.080),(.0048,.082)],pb),([(.0048,.082),(.0051,.0823),(.0051,.0845),(.0049,.085)],st),([(.0049,.085),(.0050,.09),(.0047,.132),(.0040,.134),(.0025,.1342),(.0024,.139),(.0018,.1398),(0,.14)],pb)):revolve('pp',pr,mt,80).parent=pen
    rbox('clip',(.0022,.0009,.040),.0004,st,3,(0,.0066,.110)).parent=pen
    crumbs(160,((-.2,.2),(-.2,.3)),dust(),0,(.00012,.0005),9);area((-.65,.45,.50),(0,0,0),(.45,.6),13,(1,.92,.80));area((.8,-.5,.6),(0,0,0),(.5,.5),2.4,(.68,.80,1))
    camera((-.045,-.42,.400),(.0,-.006,.0),58,4.0,(.01,-.008,.002),-2);P=lambda px,py:tuple(R@Vector(((px/2000-.5)*PW,(.5-py/1560)*PH,.0032)));gx,gy,cw,ch=100,470,257,172;q=15-1+5;cx,cy=gx+(q%7+.36)*cw,gy+(q//7+.33)*ch;PTS.update(day=P(cx,cy))
    for i in range(16):t=-2.2+i/15*2*math.pi*1.06;PTS[f'c{i}']=P(cx+(102+i*.9)*math.cos(t),cy+(76-i*.5)*math.sin(t))
# second camera positions in the same sets
ALT=dict(H=('A',lambda:camera((.150,-.430,.045),(.004,.0,-.006),74,2.4,(.0,-.030,.0),-2)),J=('C',lambda:camera((.200,-.40,-.030),(.040,-.01,-.052),62,2.2,(.030,-.014,-.045),2)),L=('E',lambda:camera((.150,-.335,.250),(.030,-.012,.002),66,2.8,(.040,.004,.003),4)),K=('B',lambda:camera((.165,-.30,.235),(.012,.030,.016),70,2.6,(.012,.046,.019),3)))
EXP=dict(A=.25,B=-.1,C=.1,D=.0,E=-.15,G=.35)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    base=ALT[s][0] if s in ALT else s;reset(sc,n,EXP[base]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));globals()['shot_'+base]();s in ALT and ALT[s][1]();bpy.context.view_layer.update();S=bpy.context.scene
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
