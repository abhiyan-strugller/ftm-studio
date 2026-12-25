"""Photographs for "Stuck payment": card reader with a stuck card, patch panel, kitchen tap, lobby mailboxes, two envelopes with a fir twig, a phone lying on its face.
python scenes.py <shot> <scale> <samples> <out.png> [d]   d = also write a depth map. Screen spots of named parts go to points_<shot>.json"""
import sys,os,math,random,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
from textures import KEYS
from bpy_extras.object_utils import world_to_camera_view as w2c
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex'));PTS={}
rad=math.radians
def empty(loc=(0,0,0),rot=(0,0,0)):e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.location=loc;e.rotation_euler=rot;return e
def cp(d,r,u):bpy.context.view_layer.update();return bpy.context.scene.camera.matrix_world@Vector((r,u,-d))
def bokeh(n,d,rx,ux,seed,cols,p=(6,22),s=(.010,.016)):
    R=random.Random(seed)
    for _ in range(n):
        D=R.uniform(*d);o=revolve('b',[(math.sin(t),math.cos(t)) for t in np.linspace(0,math.pi,11)],glow(R.choice(cols),R.uniform(*p)),18);q=R.uniform(*s);o.scale=(q,q,q);o.location=cp(D,R.uniform(*rx)*D,R.uniform(*ux)*D)
WARM=[(1,.66,.34),(1,.72,.42),(1,.60,.26)];XM=WARM*3+[(1,.16,.08),(.25,.9,.40)]
def plain(name,col,r=.5,**k):m=Mat(name);m.set(Base_Color=m.mix(1,col,m.ramp(m.noise(60,5,.65),[(.3,.84),(.7,1.08)]),'MULTIPLY'),Roughness=m.ramp(m.noise(45,5),[(.3,max(.02,r-.07)),(.7,r+.08)]),Normal=m.bump(m.noise(1300,3),.08,.0002),**k);return m
def imgquad(path,w,h,loc,par=None,r=.4,emit=0,coat=0,rot=(0,0,0)):
    m=Mat('im');t=m.img(path,None,'EXTEND','sRGB');m.set(Base_Color=t,Roughness=r)
    if emit:m.set(Emission_Color=t,Emission_Strength=emit)
    if coat:m.p.inputs['Coat Weight'].default_value=coat;m.p.inputs['Coat Roughness'].default_value=.04
    o=obj('q',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,False,np.array([(0,0),(1,0),(1,1),(0,1)]));o.location=loc;o.rotation_euler=rot;o.parent=par;return o
def slate(col=(.060,.075,.070)):
    m=Mat('slate');n=m.noise(9,8,.65,.8);c=m.mix(1,col,m.ramp(n,[(.3,.65),(.7,1.35)]),'MULTIPLY');v=m.ramp(m.noise(3.4,7,.7,2.4),[(.485,0.),(.50,1.),(.515,0.)]);c=m.mix(m.math('MULTIPLY',v,.30),c,(.42,.44,.42));sp=m.ramp(m.noise(700,3,.7),[(.66,0.),(.72,1.)]);c=m.mix(m.math('MULTIPLY',sp,.25),c,(.30,.32,.31));m.set(Base_Color=c,Roughness=m.ramp(m.noise(26,7,.6,1.),[(.35,.20),(.72,.40)]),Normal=m.bump(m.noise(260,5,.6),.06,.0004));return m
# ---------------- A: card reader, card stuck in the slot
LAMP=[(-.0205+.0137*i) for i in range(4)]
def reader(lamps,lcd='lcd'):
    slab(slate(),y0=-1.0,y1=1.1);T=[];e=empty((0,0,.004),(rad(13),0,.20));W,H=.080,.172;bd=abs_plastic((.030,.033,.036),.34);fc=plain('fc',(.013,.014,.015),.20)
    def a(o):T.append(o);return o
    a(rbox('body',(W,H,.024),.0085,bd,8,(0,0,.030)));a(rbox('neck',(W*.80,H*.72,.020),.006,bd,5,(0,.018,.012)));a(rbox('top',(W-.008,.082,.0016),.0007,fc,4,(0,.040,.0423)))
    a(rbox('scr',(.0600,.0360,.0008),.0003,plain('bz',(.004,.004,.005),.10),2,(0,.036,.0433)));imgquad(f'{TEX}/{lcd}.png',.0560,.0320,(0,.036,.04385),e,.18,.75,.8)
    a(rbox('lampbar',(.066,.0095,.0007),.0003,fc,2,(0,.0685,.0433)))
    for i,x in enumerate(LAMP):
        if lamps=='red':m=Mat('lr');m.set(Base_Color=(.5,.02,.01),Emission_Color=(1.,.035,.015),Emission_Strength=16. if i==0 else 9.,Roughness=.3)
        else:m=plain('lo',(.30,.31,.30),.25)
        a(rbox('lamp',(.0082,.0030,.0010),.0004,m,3,(x,.0685,.0438)));PTS[f'l{i}']=('L',x,.0685,.0445)
    for i,k in enumerate(KEYS):
        x=(i%3-1)*.0215;y=-.0105-(i//3)*.0128;m=Mat('k');m.set(Base_Color=m.mix(1,m.img(f'{TEX}/k{i}.png',m.co((1/.0180,1/.0098,1),(0,0,0),'Object',(.5,.5,0)),'EXTEND','sRGB'),m.ramp(m.noise(70,5,.65),[(.3,.80),(.7,1.05)]),'MULTIPLY'),Roughness=m.ramp(m.noise(120,5,.6),[(.3,.34),(.7,.52)]),Normal=m.bump(m.noise(1400,2),.08,.0002));a(rbox('key',(.0186,.0100,.0040),.0017,m,5,(x,y,.0428)))
    a(rbox('slot',(.0600,.0100,.0052),.0016,plain('sl',(.004,.004,.004),.5),4,(0,-H/2+.0012,.0300)))
    # the card: plain green plastic, a chip, no name, no number
    cm=Mat('card');wv=m2=cm.ramp(cm.noise(14,3,.5,1.2),[(.42,(.012,.115,.085)),(.58,(.030,.215,.155))]);cm.set(Base_Color=cm.mix(cm.ramp(cm.noise(1,2,.6,0,cm.co((1500,20,20),(0,0,.7))),[(.71,0.),(.76,.35)]),wv,(.5,.6,.55)),Roughness=.24,Normal=cm.bump(cm.noise(900,2),.04,.0002));cm.p.inputs['Coat Weight'].default_value=.4
    c=curve2d('card',[rrect(.0540,.0856,.0032)],.00030,.00010,cm,(0,-H/2-.0290,.0300));a(c)
    gd=Mat('gold');gd.set(Base_Color=(.78,.58,.27),Metallic=1.,Roughness=.28);dk=plain('dk',(.05,.04,.02),.5)
    st=plain('st',(.16,.36,.29),.30);a(curve2d('strip',[rrect(.0300,.0009,.0004,3)],.00004,.00002,st,(-.0050,-H/2-.0290-.0345,.03045)))
    for o in T:o.parent=e
    bpy.context.view_layer.update();M=e.matrix_world
    for k,p in list(PTS.items()):
        if p[0]=='L':PTS[k]=tuple(M@Vector(p[1:]))
    PTS['card']=tuple(M@Vector((0,-H/2-.040,.031)));PTS['screen']=tuple(M@Vector((0,.036,.044)));return M
def lightA():
    area((-.45,.50,.62),(0,0,0),(.55,.35),13,(.80,.92,1.));area((.60,-.35,.55),(0,0,0),(.35,.5),5.5,(1,.80,.58));area((.1,.9,.35),(0,.0,.03),(.9,.25),7,(.86,.95,1.))
def shot_A():
    """card stuck in a card reader, red lamps"""
    world('interior',.60,.22,0,(.80,.95,1.));M=reader('red');lightA();camera((.085,-.350,.330),(.004,.042,.030),56,3.0,tuple(M@Vector((0,.018,.044))),-3);bokeh(70,(1.6,2.6),(-.22,.22),(.12,.42),4,XM,(4,14),(.012,.020))
def shot_H():
    """the four lamps, close; dark, the light is added in the film"""
    world('interior',.60,.20,0,(.80,.95,1.));M=reader('off','lcd2');lightA();camera((-.070,-.135,.215),(-.004,.078,.050),58,3.2,tuple(M@Vector((.0,.0640,.044))),4);bokeh(60,(1.2,2.0),(-.25,.25),(.10,.50),9,XM,(3,10),(.012,.018))
# ---------------- B: patch panel
def rack():
    pn=abs_plastic((.030,.032,.034),.40);R=random.Random(7);jk=plain('jk',(.010,.010,.011),.45);fr=plain('fr',(.060,.064,.066),.38);cl=glass('plug',(.96,.99,.98),.10,False);gp=Mat('gp');gp.set(Base_Color=(.80,.60,.28),Metallic=1.,Roughness=.25)
    COL=[plain('c1',(.52,.55,.55),.42),plain('c2',(.025,.150,.105),.40),plain('c3',(.055,.135,.250),.40),plain('c4',(.42,.020,.016),.40)]
    for j in range(5):
        z0=.110-j*.0890;o=rbox('panel',(.482,.012,.0436),.0012,pn,3,(0,.006,z0));rbox('blank',(.482,.012,.0436),.0012,steel(0,(.10,.11,.115),.38),3,(0,.007,z0-.0445))
        for sx in(-.232,.232):s=revolve('scr',[(0,.0030),(.0026,.0029),(.0042,.0016),(.0044,0)],chrome(.2),30);s.rotation_euler=(rad(90),0,0);s.location=(sx,0,z0+.012)
        for i in range(24):
            x=(i-11.5)*.0182+(.004 if i%12>5 else -.004)*0;z=z0-.002;rbox('jack',(.0150,.0050,.0150),.0008,fr,2,(x,-.0012,z));rbox('hole',(.0118,.0052,.0098),.0004,jk,2,(x,-.0014,z-.0008))
            for s in(-1,1):
                dead=(j in(1,2) and i%12>2) or R.random()<.10;c=(1.,.035,.012) if dead else ((.10,1.,.30) if R.random()<.8 else (1.,.50,.05));m=Mat('led');m.set(Base_Color=tuple(q*.3 for q in c),Emission_Color=c,Emission_Strength=11. if dead else 6.,Roughness=.3);rbox('led',(.0024,.0010,.0015),.0003,m,2,(x+s*.0044,-.0040,z+.0060))
                if dead:PTS[f'd{j}_{i}_{(s+1)//2}']=(x+s*.0044,-.0045,z+.0060)
            if R.random()<(.80 if j!=1 else .62):
                k=R.choices((0,1,2,3),(5,4,3,1.2))[0];m=COL[k];rbox('plug',(.0112,.0170,.0078),.0008,cl,2,(x,-.0085,z-.0008));rbox('boot',(.0104,.0130,.0084),.0020,m,4,(x,-.0225,z-.0008));L=R.uniform(.055,.10);sw=R.uniform(-.045,.045)+(-.02 if i<12 else .02);y=-.029
                tube('cab',[(x,y,z-.001),(x,y-.020,z-.002),(x+sw*.12,y-L*.42,z-.010),(x+sw*.45,y-L*.52,z-.045),(x+sw*.85,y-L*.40,z-.095),(x+sw*1.2,y-L*.34-.01,z-.19),(x+sw*1.5,y-L*.36,z-.34)],.0027,m,12)
    for sx in(-.262,.262):rbox('rail',(.030,.030,1.4),.002,steel(1,(.30,.31,.32),.32),3,(sx,.012,0))
    rbox('back',(3,.02,3),.002,plain('bk',(.01,.011,.012),.6),2,(0,.20,0))
def lightB():
    area((-.55,-.55,.45),(0,0,0),(.35,.7),9.5,(.80,.92,1.));area((.7,-.35,.1),(.1,0,0),(.20,.9),4.2,(1,.78,.54));area((0,-.7,.8),(0,0,0),(.9,.3),4.5,(.86,.95,1.))
def shot_B():
    """network patch panel, a block of lamps gone red"""
    world('interior',.60,.12,0,(.75,.92,1.));rack();lightB();camera((-.235,-.330,.100),(.022,-.010,-.010),50,2.8,(-.010,-.006,.018),-4);PTS.update(red=(.02,-.004,.021))
def shot_K():
    world('interior',.60,.12,0,(.75,.92,1.));rack();lightB();camera((.150,-.300,.205),(.004,-.012,.004),66,2.8,(.004,-.004,.024),4);PTS.update(red=(.004,-.004,.027))
# ---------------- C: kitchen tap
def shot_C():
    """a kitchen tap, one drop"""
    world('interior',.36,.70,0,(.90,.98,1.));ch=chrome(.045);X=0;P=[(X,.20,-.30),(X,.20,-.05),(X,.20,.115),(X,.185,.185),(X,.135,.232),(X,.075,.235),(X,.022,.198),(X,.004,.135),(X,.0,.090)]
    tube('neck',P,.0125,ch,48);tp=revolve('tip',smooth_prof([(0,.0),(.0095,.0),(.0128,.0006),(.0142,.0030),(.0144,.0200),(.0148,.0215),(.0148,.0450),(.0136,.0480),(.0126,.0560)],3),ch,160);tp.location=(0,0,.036);g=revolve('aer',[(0,.0350),(.0090,.0350),(.0096,.0362)],plain('ae',(.05,.055,.055),.35),80)
    rg=revolve('ring',[(.0146,.0),(.0152,.0006),(.0152,.0016),(.0146,.0022)],plain('rg',(.03,.03,.03),.4),120);rg.location=(0,0,.0565)
    w=Mat('water');w.set(Base_Color=(.97,1,1),Roughness=0.,IOR=1.33,Transmission_Weight=1.);d=revolve('drop',smooth_prof([(0,-.0118),(.0026,-.0111),(.0042,-.0088),(.0044,-.0066),(.0034,-.0038),(.0022,-.0014),(.0028,.0004),(.0042,.0012)],5),w,80);d.location=(.0005,-.0040,.0350);PTS.update(drop=(.0005,-.004,.0275),tip=(.0,-.014,.062))
    st=steel(0,(.50,.52,.52),.30);rbox('sinkback',(1.2,.02,.30),.012,st,6,(0,.27,-.30));rbox('sinkfl',(1.2,.8,.02),.012,st,6,(0,-.10,-.42));rbox('deck',(1.6,.22,.035),.008,slate((.22,.24,.23)),5,(0,.32,-.135));rbox('base',(.055,.055,.012),.005,ch,6,(0,.20,-.113))
    wl=Mat('tile');wl.set(Base_Color=wl.mix(1,(.48,.56,.53),wl.ramp(wl.noise(5,5),[(.3,.86),(.7,1.06)]),'MULTIPLY'),Roughness=.16,Normal=wl.bump(wl.noise(14,3),.10,.004));R=random.Random(3)
    for j in range(7):
        for i in range(12):rbox('t',(.0985,.012,.0485),.0022,wl,3,((i-5.5)*.10+(j%2)*.05,.440+R.uniform(-.0006,.0006),-.09+j*.050))
    rbox('grout',(1.6,.01,.6),.001,plain('gr',(.42,.44,.42),.8),2,(0,.447,.05));fr=plain('wf',(.72,.73,.71),.4);gl=glow((.80,.92,1.),3.4)
    rbox('winlight',(1.4,.01,.9),.001,gl,2,(0,.62,.72));rbox('sill',(1.6,.09,.022),.005,fr,4,(0,.42,.255))
    for x in(-.24,.24):rbox('mun',(.026,.03,.8),.004,fr,4,(x,.45,.66))
    pot=revolve('pot',smooth_prof([(0,0),(.028,0),(.031,.004),(.037,.055),(.040,.058),(.040,.066),(.036,.067),(.034,.058),(0,.056)],3),plain('tc',(.38,.15,.075),.7),80);pot.location=(.105,.405,.266);lf=plain('lf',(.040,.130,.045),.42);R=random.Random(5)
    for i in range(46):a=R.uniform(0,6.28);t=R.uniform(.25,1.1);l=R.uniform(.05,.10);q=Vector((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t)));o=revolve('leaf',[(.0,.0),(.0045,.25*1),(.0060,.55),(.0035,.85),(0,1.)],lf,10);o.scale=(1.4,.35,l);o.rotation_euler=q.to_track_quat('Z','Y').to_euler();o.location=(.105,.405,.325)
    area((-.55,-.35,.45),(0,0,.08),(.30,.7),6.5,(.85,.95,1.));area((.55,-.45,.25),(0,0,.08),(.18,.6),4.,(1,.84,.64));area((0,-.9,.0),(0,0,.1),(1.2,.10),2.5);camera((-.115,-.400,.062),(.006,.02,.074),58,2.8,(0,-.013,.045),1.5)
# ---------------- D: mailboxes in a lobby
def shot_D():
    """brass mailboxes in an apartment lobby"""
    world('interior',.66,.34,0,(1.,.96,.90));R=random.Random(11);W,H=.128,.092;hn=plain('hin',(.10,.075,.04),.5);dk=plain('in',(.004,.004,.004),.7);en=paper((.80,.79,.76),.6,.1);en2=paper((.62,.52,.38),.6,.1)
    br=[]
    for k in range(4):
        m=Mat('br');sc=m.noise(1,5,.65,0,m.co((4,700,700)));t=m.noise(26+k*5,7,.68,.8);pt=m.ramp(t,[(.42,0.),(.72,1.)]);c=m.mix(m.math('MULTIPLY',pt,.45),(.52+.03*k,.375+.012*k,.175),(.19,.115,.050));c=m.mix(1,c,m.ramp(sc,[(.3,.84),(.7,1.08)]),'MULTIPLY');m.set(Base_Color=c,Metallic=1.,Roughness=m.math('ADD',m.ramp(sc,[(.3,.24),(.7,.36)]),m.math('MULTIPLY',pt,.16)),Normal=m.bump(sc,.12,.0002,m.bump(m.noise(5,2),.05,.004)));br.append(m)
    rbox('frame',(1.5,.02,1.2),.002,dk,2,(0,.020,0));n=1
    for j in range(7):
        for i in range(7):
            x=(i-3)*(W+.0075);z=(3-j)*(H+.0075);m=R.choice(br);e=empty((x-W/2,0,z),(0,0,0));op=(i,j)==(4,3);T=[]
            T.append(rbox('door',(W,.0042,H),.0016,m,4,(W/2,0,0)));T.append(rbox('rim',(W-.016,.0020,H-.016),.0014,m,4,(W/2,-.0024,0)));T.append(rbox('hinge',(.0050,.0050,H*.92),.0022,m,5,(.0012,-.0020,0)))
            for q in range(3):T.append(rbox('vent',(.052,.0012,.0030),.0005,dk,2,(W*.40,-.0033,.016+q*.0075)));T.append(rbox('lip',(.054,.0026,.0012),.0005,m,2,(W*.40,-.0040,.0182+q*.0075)))
            lk=revolve('lock',[(0,.0058),(.0052,.0058),(.0066,.0050),(.0070,.0032),(.0088,.0026),(.0092,.0)],chrome(.18),60);lk.rotation_euler=(rad(90),0,0);lk.location=(W*.84,-.0030,.004);T.append(lk);T.append(rbox('kh',(.0012,.0006,.0062),.0002,dk,2,(W*.84,-.0090,.004)))
            T.append(imgquad(f'{TEX}/n{n}.png',.026,.016,(W*.40,-.0040,-.022),None,.35,0,.3,(rad(90),0,0)));T.append(rbox('pl',(.0300,.0014,.0200),.0006,m,3,(W*.40,-.0032,-.022)))
            for o in T:o.parent=e
            n+=1
            if False:
                k=R.uniform(-.10,.10);q=rbox('env',(.098,.0007,.055),.0002,en if R.random()<.7 else en2,2,(x+R.uniform(-.006,.006),-.0085,z+H/2+.006),(rad(R.uniform(6,12)),k,0));q2=rbox('env',(.094,.0006,.050),.0002,en,2,(x+R.uniform(-.010,.010),-.0065,z+H/2+.012),(rad(R.uniform(3,7)),k-.05,0)) if R.random()<.6 else None
    area((-.9,-.55,.9),(0,0,0),(.35,.9),15,(1,.88,.70));area((.9,-.9,.1),(.1,0,0),(.5,1.0),6.5,(.72,.88,1.));area((0,-1.3,1.0),(0,0,0),(1.6,.25),7,(1,.95,.88));camera((-.300,-.470,.085),(.030,.0,.000),50,3.2,(.0,-.004,.010),-2);PTS.update(num=(.128*-.10,-.004,-.022),lock=(.0435,-.009,.004))
# ---------------- E: two envelopes that look the same, fir twig
def twig(loc,rz,L,seed,mat,wd):
    R=random.Random(seed);e=empty(loc,(0,0,rz));P=lambda t:Vector((L*t,.018*math.sin(t*2.4),.010+.012*math.sin(t*3)));o=tube('tw',[tuple(P(t)) for t in np.linspace(0,1,8)],[.0022*(1-.6*t) for t in np.linspace(0,1,8)],wd,10);o.parent=e;v=[];f=[]
    def needles(p,d,n,ln):
        d=d.normalized();a=d.cross(Vector((0,0,1))).normalized();b=d.cross(a)
        for _ in range(n):
            t=R.random();q=p+d*ln*t;an=R.uniform(0,6.28);w=(d*R.uniform(.45,.8)+(a*math.cos(an)+b*math.sin(an))*1.).normalized();l=R.uniform(.013,.021);s=w.cross(Vector((.3,.5,.8))).normalized()*.00055;u=w.cross(s).normalized()*.00040;k=len(v);v.extend([q+s,q+u,q-s,q-u,q+w*l*.7+s*.8,q+w*l*.7+u*.8,q+w*l*.7-s*.8,q+w*l*.7-u*.8,q+w*l]);f.extend([(k+i,k+(i+1)%4,k+4+(i+1)%4) for i in range(4)]+[(k+i,k+4+(i+1)%4,k+4+i) for i in range(4)]+[(k+4+i,k+4+(i+1)%4,k+8) for i in range(4)])
    for i in range(14):needles(P(i/14),P((i+1)/14)-P(i/14),40,L/14)
    for i in range(11):
        t=.10+i*.078;s=1 if i%2 else -1;p=P(t);d=Vector((1,s*R.uniform(.8,1.2),R.uniform(-.05,.18))).normalized();l=(.075-.045*t)*R.uniform(.85,1.1);o=tube('tw',[tuple(p+d*l*q) for q in(0,.35,.7,1)],[.0012,.0010,.0008,.0005],wd,8);o.parent=e;needles(p,d,150,l)
    v=[(q.x,q.y,max(q.z,.0006-loc[2])) for q in v];o=obj('needles',v,f,mat,False);o.parent=e;return e
def envelope(loc,rz,mat,seed):
    e=empty(loc,(0,0,rz));W,H=.220,.110
    def fn(u,v,k):x=(u-.5)*W;y=(v-.5)*H;return np.stack([x,y,.0004+k+.0005*np.sin(u*math.pi)*np.sin(v*math.pi)+.0002*np.sin(u*9+seed)],1)
    a=sheet(mat,lambda u,v:fn(u,v,0),80,50,.0003);a.parent=e;b=sheet(mat,lambda u,v:fn(u,v,.0004),80,50,.0002);b.parent=e
    pf=[];sw,sh,r,n=.0225,.0265,.00075,12
    for i in range(n):x=-sw/2+(i+.5)*sw/n;pf+=[(x-r*.95,-sh/2),(x-r*.5,-sh/2+r*.8),(x+r*.5,-sh/2+r*.8),(x+r*.95,-sh/2)]
    m=14
    for i in range(m):y=-sh/2+(i+.5)*sh/m;pf+=[(sw/2,y-r*.95),(sw/2-r*.8,y-r*.5),(sw/2-r*.8,y+r*.5),(sw/2,y+r*.95)]
    for i in range(n):x=sw/2-(i+.5)*sw/n;pf+=[(x+r*.95,sh/2),(x+r*.5,sh/2-r*.8),(x-r*.5,sh/2-r*.8),(x-r*.95,sh/2)]
    for i in range(m):y=sh/2-(i+.5)*sh/m;pf+=[(-sw/2,y+r*.95),(-sw/2+r*.8,y+r*.5),(-sw/2+r*.8,y-r*.5),(-sw/2,y-r*.95)]
    s=curve2d('stamp',[pf],.00006,.00002,plain('sb',(.80,.79,.76),.6),(W/2-.021,H/2-.022,.0022),(0,0,.02));s.parent=e;imgquad(f'{TEX}/stamp.png',sw*.94,sh*.95,(W/2-.021,H/2-.022,.00232),e,.5,0,0,(0,0,.02))
    wn=plain('win',(.60,.64,.65),.10);wn.p.inputs['Coat Weight'].default_value=.5;q=curve2d('win',[rrect(.090,.030,.004)],.00004,.00002,wn,(-.040,-.012,.00185));q.parent=e
    ln=plain('ln',(.17,.18,.20),.6)
    for k,w in enumerate((.050,.064,.040)):o=rbox('l',(w,.0019,.00004),.00001,ln,1,(-.080+w/2,-.004-k*.0075,.00195));o.parent=e
    return e
def shot_G():
    """the fir twig and the stamp, close"""
    shot_E();rd=plain('berry2',(.42,.012,.010),.15)
    for x,y,q in((.004,.148,.0064),(.019,.156,.0058),(.013,.139,.0054)):o=revolve('b',[(math.sin(t)*q,math.cos(t)*q) for t in np.linspace(0,math.pi,24)],rd,40);o.location=(x,y,q+.012)
    camera((.070,-.080,.270),(.014,.196,.004),56,3.0,(.004,.143,.014),-4)
def shot_E():
    """the same envelope twice"""
    world('interior',.64,.48,0,(.92,.98,1.));slab(wood(2),y0=-1,y1=1.);ma=paper((.84,.83,.80),.55,.04);a=envelope((.012,.046,.0005),.10,ma,1);b=envelope((-.004,-.078,.0005),-.05,ma,2);nd=Mat('nd');nd.set(Base_Color=nd.mix(1,(.030,.105,.050),nd.ramp(nd.noise(60,4),[(.3,.55),(.7,1.6)]),'MULTIPLY'),Roughness=.42);wd=plain('wd',(.13,.075,.040),.8);twig((-.165,.118,.001),.12,.30,3,nd,wd);twig((.150,.185,.001),2.75,.24,8,nd,wd)
    rd=plain('berry',(.40,.012,.012),.16);R=random.Random(2)
    for x,y,s in((-.070,.142,.0062),(-.056,.150,.0056),(-.062,.134,.0052),(.045,.150,.0058)):o=revolve('b',[(math.sin(t)*s,math.cos(t)*s) for t in np.linspace(0,math.pi,24)],rd,40);o.location=(x,y,s+.008)
    pb=abs_plastic((.012,.060,.045),.20);st=chrome();pen=empty((.118,-.150,.0056),(0,rad(90),2.05))
    for pr,mt in(([(0,0),(.0004,.0001),(.0006,.0025),(.0016,.007),(.0036,.018),(.0043,.028),(.0044,.030)],st),([(.0044,.030),(.0048,.0305),(.0050,.05),(.0050,.080),(.0048,.082)],pb),([(.0048,.082),(.0051,.0823),(.0051,.0845),(.0049,.085)],st),([(.0049,.085),(.0050,.09),(.0047,.132),(.0040,.134),(.0025,.1342),(.0024,.139),(.0018,.1398),(0,.14)],pb)):revolve('pp',pr,mt,80).parent=pen
    crumbs(140,((-.2,.2),(-.25,.3)),dust(),0,(.00012,.0005),9);area((-.70,.55,.55),(0,0,0),(.45,.7),15,(.90,.97,1.));area((.7,-.4,.5),(0,0,0),(.4,.5),4.,(1,.80,.56));camera((-.030,-.420,.430),(.004,.026,.0),50,3.6,(.01,-.010,.002),2);PTS.update(e1=(.012,.046,.003),e2=(-.004,-.078,.003),s1=(.098,.090,.003),s2=(.080,-.050,.003))
# ---------------- F: phone on its face, light leaks out
def shot_F():
    """a phone lying face down on a bedside table, its screen lights the wood"""
    world('night',.50,.05,0,(.65,.85,1.));slab(wood(0),y0=-.8,y1=.9);e=empty((.0,.0,.0),(0,0,.34));W,H=.0735,.150;gl=Mat('back');gl.set(Base_Color=gl.mix(1,(.020,.050,.046),gl.ramp(gl.noise(3,3),[(.3,.8),(.7,1.2)]),'MULTIPLY'),Roughness=gl.ramp(gl.noise(30,6,.65,1.),[(.40,.12),(.75,.30)]));gl.p.inputs['Coat Weight'].default_value=.6;gl.p.inputs['Coat Roughness'].default_value=.05;al=steel(1,(.42,.45,.45),.26)
    T=[curve2d('frame',[rrect(W,H,.0120,16)],.0027,.0012,al,(0,0,.0062)),curve2d('back',[rrect(W-.0030,H-.0030,.0107,16)],.0004,.0005,gl,(0,0,.0100))];bp=abs_plastic((.016,.034,.032),.14)
    T.append(curve2d('bump',[rrect(.0420,.0180,.0088,14)],.0009,.0006,gl,(0,.0560,.0118)))
    for x,y in((-.0118,.0560),(.0118,.0560),(0,.0560)):
        if x:T.append(revolve('ln',[(.0058,.0),(.0066,.0),(.0068,.0012),(.0064,.0020),(.0058,.0018)],al,70));T[-1].location=(x,y,.0130);l=Mat('len');l.set(Base_Color=(.004,.006,.010),Roughness=.03);l.p.inputs['Coat Weight'].default_value=1.;T.append(revolve('g',[(0,.0013),(.0040,.0012),(.0059,.0008)],l,60));T[-1].location=(x,y,.0130)
        else:T.append(revolve('fl',[(0,.0008),(.0026,.0007),(.0030,.0)],plain('fl',(.75,.70,.55),.3),40));T[-1].location=(x,y,.0130)
    for s,y,h in((1,.030,.018),(-1,.040,.010),(-1,.022,.016)):T.append(rbox('btn',(.0012,h,.0026),.0005,al,3,(s*(W/2+.0012),y,.0062)))
    T.append(curve2d('screen',[rrect(W-.0044,H-.0044,.0098,14)],.00005,.00002,glow((.62,.88,1.),34.),(0,0,.0016)))
    for o in T:o.parent=e
    s2=empty((0,0,0),(0,0,0));cer=plain('cup',(.55,.56,.53),.20);cup=revolve('cup',smooth_prof([(0,.004),(.026,.003),(.030,.0),(.034,.004),(.040,.030),(.0415,.085),(.0405,.0865),(.0385,.085),(.0370,.030),(.030,.010),(0,.010)],4),cer,140);cup.location=(-.110,.150,0);t=revolve('tea',[(0,.072),(.0382,.072)],Mat('tea').set(Base_Color=(.10,.030,.008),Roughness=.03),80);t.location=(-.110,.150,0);h=tube('hd',[(-.110-.039,.150,.070),(-.110-.062,.150,.070),(-.110-.068,.150,.045),(-.110-.058,.150,.022),(-.110-.037,.150,.022)],.0048,cer,16)
    area((-.55,.65,.55),(0,0,0),(.5,.5),5.5,(.55,.78,1.));area((.60,.35,.45),(0,.05,0),(.25,.25),4.6,(1,.68,.36));area((.0,-.6,.6),(0,0,0),(.7,.3),1.6,(.8,.92,1.));camera((.070,-.330,.260),(-.002,.012,.004),54,2.8,(.010,-.030,.010),-3);bokeh(55,(1.3,2.2),(-.25,.25),(.10,.45),6,XM,(3,10),(.012,.019));PTS.update(edge=(.0,-.085,.001),phone=(.01,-.02,.011))
EXP=dict(A=.25,H=.35,B=.40,K=.45,C=.0,D=.15,E=.05,F=.45,G=.05)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP[s]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
