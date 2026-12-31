"""Photographs for "Pressed in plastic": worn bank cards, a clipped stack of pages, a cart in a shop, tokens, a jar on a sill, a mug in the snow, calendar blocks.
python scenes.py <shot> <scale> <samples> <out.png> [d]   d = also write a depth map. Screen spots of named parts go to points_<shot>.json"""
import sys,os,math,random,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
from bpy_extras.object_utils import world_to_camera_view as w2c
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex'));PTS={}
rad=math.radians
def empty(loc=(0,0,0),rot=(0,0,0)):e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.location=loc;e.rotation_euler=rot;return e
def cp(d,r,u):bpy.context.view_layer.update();return bpy.context.scene.camera.matrix_world@Vector((r,u,-d))
def bokeh(n,d,rx,ux,seed,cols,p=(6,22),s=(.010,.016)):
    R=random.Random(seed)
    for _ in range(n):
        D=R.uniform(*d);o=revolve('b',[(math.sin(t),math.cos(t)) for t in np.linspace(0,math.pi,11)],glow(R.choice(cols),R.uniform(*p)),18);q=R.uniform(*s);o.scale=(q,q,q);o.location=cp(D,R.uniform(*rx)*D,R.uniform(*ux)*D)
WARM=[(1,.66,.34),(1,.72,.42),(1,.60,.26)];ROAD=WARM*2+[(1,.14,.07),(1,.93,.82),(1,.14,.07),(.25,.9,.55)];XM=WARM*4+[(1,.16,.08),(.25,.9,.40)]
def plain(name,col,r=.5,**k):m=Mat(name);m.set(Base_Color=m.mix(1,col,m.ramp(m.noise(60,5,.65),[(.3,.84),(.7,1.08)]),'MULTIPLY'),Roughness=m.ramp(m.noise(45,5),[(.3,max(.02,r-.07)),(.7,r+.08)]),Normal=m.bump(m.noise(1300,3),.08,.0002),**k);return m
def imgquad(path,w,h,loc,par=None,r=.4,emit=0,coat=0,rot=(0,0,0)):
    m=Mat('im');t=m.img(path,None,'EXTEND','sRGB');m.set(Base_Color=t,Roughness=r)
    if emit:m.set(Emission_Color=t,Emission_Strength=emit)
    if coat:m.p.inputs['Coat Weight'].default_value=coat;m.p.inputs['Coat Roughness'].default_value=.04
    o=obj('q',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,False,np.array([(0,0),(1,0),(1,1),(0,1)]));o.location=loc;o.rotation_euler=rot;o.parent=par;return o
def painted(col,r=.32,scale=60,chip=(.10,.075,.055),amt=.70,rust=True):
    """enamel over metal: chips on the edges, rust in the chips, dust, fine scratches"""
    m=Mat('paint');pt=m.ramp(m.geo('Pointiness'),[(.505,0.),(.56,1.)]);n=m.noise(scale,8,.72,.5);ch=m.ramp(m.math('ADD',m.math('MULTIPLY',pt,.22),n),[(amt,0.),(amt+.03,1.)]);sc=m.ramp(m.noise(1,3,.6,0,m.co((50,1700,50),(.2,.4,.6))),[(.70,0.),(.76,1.)])
    base=m.mix(1,col,m.ramp(m.noise(scale*.25,6,.65),[(.3,.72),(.7,1.10)]),'MULTIPLY');base=m.mix(m.math('MULTIPLY',sc,.25),base,(.5,.5,.48));ru=m.mix(m.noise(scale*5,5,.7),(.055,.022,.010),(.24,.095,.030)) if rust else chip;c=m.mix(ch,base,ru)
    m.set(Base_Color=c,Roughness=m.math('ADD',m.ramp(m.noise(scale*.6,6,.6,.8),[(.3,r-.08),(.72,r+.16)]),m.math('MULTIPLY',ch,.35)),Normal=m.bump(m.math('SUBTRACT',m.math('MULTIPLY',m.noise(scale*18,3),.10),m.math('MULTIPLY',ch,.9)),.35,.0004));return m
def rubber(col=(.018,.018,.019),r=.52):
    m=Mat('rub');d=m.ramp(m.noise(30,8,.7,.6),[(.42,0.),(.78,1.)]);m.set(Base_Color=m.mix(m.math('MULTIPLY',d,.40),col,(.12,.11,.095)),Roughness=m.math('ADD',m.ramp(m.noise(90,5),[(.3,r-.08),(.7,r+.08)]),m.math('MULTIPLY',d,.18)),Normal=m.bump(m.noise(900,4,.6),.20,.0003));return m
def water():
    m=Mat('water');m.set(Base_Color=(.98,.99,1),Roughness=0.,IOR=1.33,Transmission_Weight=1.);m.p.inputs['Specular IOR Level'].default_value=.8;lp=m.n.new('ShaderNodeLightPath');tr=m.n.new('ShaderNodeBsdfTransparent');mx=m.n.new('ShaderNodeMixShader');any_=m.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']);thin=m.n.new('ShaderNodeMixShader');thin.inputs[0].default_value=.62;gl=m.n.new('ShaderNodeBsdfTransparent');gl.inputs[0].default_value=(.90,.92,.94,1);m.l.new(m.p.outputs[0],thin.inputs[1]);m.l.new(gl.outputs[0],thin.inputs[2]);m.l.new(any_,mx.inputs[0]);m.l.new(thin.outputs[0],mx.inputs[1]);m.l.new(tr.outputs[0],mx.inputs[2]);m.l.new(mx.outputs[0],m.o.inputs[0]);return m
def drops(n,place,seed,r=(.0004,.0026)):
    """rain beads: flat domes joined in one mesh; place(R) -> (point, normal) or None"""
    R=random.Random(seed);v=[];f=[];A,B=12,5
    for _ in range(n):
        q=place(R)
        if q is None:continue
        p,nn=Vector(q[0]),Vector(q[1]).normalized();s=r[0]*(r[1]/r[0])**(R.random()**1.7);a=nn.orthogonal().normalized();b=nn.cross(a);k=len(v);e=[R.uniform(.85,1.2) for _ in range(3)];ph=R.uniform(0,6)
        for j in range(B):
            t=math.pi/2*j/(B-1)
            for i in range(A):
                th=2*math.pi*i/A;w=1+.10*math.sin(2*th+ph)+.06*math.sin(3*th+ph);v.append(p+a*(s*math.cos(t)*math.cos(th)*w*e[0])+b*(s*math.cos(t)*math.sin(th)*w*e[1])+nn*(s*.62*math.sin(t)-s*.02))
        for j in range(B-1):
            for i in range(A):f.append((k+j*A+i,k+j*A+(i+1)%A,k+(j+1)*A+(i+1)%A,k+(j+1)*A+i))
    return obj('drops',v,f,water())
def loft(name,path,secs,mat,n=40,cap=True):
    """path = points, secs = (half width across x, half height, squareness) : a moulded body along a line in the YZ plane"""
    path=[Vector(p) for p in path];v=[];f=[];N=len(path)
    for i,(p,(a,b,sq)) in enumerate(zip(path,secs)):
        d=(path[min(N-1,i+1)]-path[max(0,i-1)]).normalized();x=Vector((1,0,0));u=d.cross(x).normalized()
        for k in range(n):
            t=2*math.pi*k/n;c,s=math.cos(t),math.sin(t);e=2/(2+sq*3);v.append(p+x*(a*math.copysign(abs(c)**e,c))+u*(b*math.copysign(abs(s)**e,s)))
    for i in range(N-1):
        for k in range(n):f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    if cap:
        for i in(0,N-1):v.append(path[i]);f+=[(i*n+k,i*n+(k+1)%n,len(v)-1) for k in range(n)]
    return obj(name,v,f,mat)
def cr(P,m=6):
    """Catmull-Rom through tuples of any length"""
    p=np.array(P,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for k in range(m):
            t=k/m;a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(p[-1]);return np.array(o)
def asphalt(wet=.55,s=1.):
    m=Mat('asph');st=m.vor(170*s,'Distance');n=m.noise(420*s,5,.7);p=m.ramp(m.noise(1.7,4,.55,.4),[(wet-.06,0.),(wet+.06,1.)]);c=m.mix(1,(.050,.050,.052),m.ramp(m.math('ADD',st,m.math('MULTIPLY',n,.4)),[(.2,1.7),(.75,.45)]),'MULTIPLY');c=m.mix(p,m.mix(1,c,(.45,.45,.47),'MULTIPLY'),c)
    h=m.math('MULTIPLY',m.math('ADD',m.math('MULTIPLY',st,-1.),m.math('MULTIPLY',n,.35)),m.math('ADD',m.math('MULTIPLY',p,.94),.06));m.set(Base_Color=c,Roughness=m.ramp(p,[(0.,.035),(1.,.50)]),Normal=m.bump(h,.8,.004));return m
def recam(*a):o=bpy.context.scene.camera;bpy.data.objects.remove(o);camera(*a)
def multiply(m,path,w,h,off=(0,0),fac=1.):
    """lay a print over the finished base colour of a material, on the front (XZ) side, placed in object space (metres)"""
    i=m.p.inputs['Base Color'];src=i.links[0].from_socket;s=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],s.inputs[0]);c=m.n.new('ShaderNodeCombineXYZ');m.l.new(m.math('ADD',m.math('MULTIPLY',s.outputs[0],1/w),.5-off[0]/w),c.inputs[0]);m.l.new(m.math('ADD',m.math('MULTIPLY',s.outputs[2],1/h),.5-off[1]/h),c.inputs[1])
    t=m.img(path,c.outputs[0],'EXTEND','sRGB');m.set(Base_Color=m.mix(fac,src,t,'MULTIPLY'));return m
# ---------------- bank cards
CW,CH=.0856,.0540
def cardmat(n):
    m=Mat(f'card{n}');v=m.co((1/CW,1/CH,1),(0,0,0),'Object',(.5,.5,0));t=m.img(f'{TEX}/card{n}.png',v,'EXTEND','sRGB')
    s1=m.ramp(m.noise(1,3,.62,0,m.co((60,2600,60),(0,0,.32))),[(.655,0.),(.70,1.)]);s2=m.ramp(m.noise(1,3,.62,0,m.co((2300,70,60),(0,0,.18))),[(.675,0.),(.72,1.)]);S=m.math('ADD',s1,s2,True);sm=m.ramp(m.noise(42,6,.62,1.1),[(.42,0.),(.74,1.)])
    # rubbed rim: the print is worn away close to the edge
    g=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],g.inputs[0]);ex=m.math('MAXIMUM',m.math('SUBTRACT',m.math('ABSOLUTE',g.outputs[0]),CW/2-.0016),m.math('SUBTRACT',m.math('ABSOLUTE',g.outputs[1]),CH/2-.0016));rim=m.ramp(m.math('ADD',m.math('MULTIPLY',ex,300.),m.math('MULTIPLY',m.noise(330,6,.75),.9)),[(.72,0.),(.98,1.)])
    c=m.mix(m.math('MULTIPLY',S,.42),t,(.62,.60,.58));c=m.mix(m.math('MULTIPLY',rim,.75),c,(.66,.63,.58));c=m.mix(m.math('MULTIPLY',sm,.10),c,(.45,.42,.38))
    m.set(Base_Color=c,Roughness=m.math('ADD',m.math('ADD',.20,m.math('MULTIPLY',sm,.17)),m.math('MULTIPLY',S,.18)),Normal=m.bump(m.math('SUBTRACT',m.math('MULTIPLY',m.noise(900,3),.05),m.math('MULTIPLY',S,.5)),.30,.00012,m.bump(m.noise(26,2),.03,.003)));m.p.inputs['Specular IOR Level'].default_value=.5;return m
def goldchip():
    m=Mat('chip');v=m.co((1/.0126,1/.0112,1),(0,0,0),'Object',(.5,.5,0));h=m.img(f'{TEX}/chip.png',v,'EXTEND');n=m.noise(900,5,.7);sc=m.ramp(m.noise(1,3,.6,0,m.co((90,3600,90),(0,0,.5))),[(.62,0.),(.70,1.)]);ta=m.ramp(m.noise(210,6,.7,.6),[(.40,0.),(.72,1.)])
    c=m.mix(ta,(.74,.56,.28),(.46,.32,.17));c=m.mix(m.ramp(h,[(.2,1.),(.7,0.)]),c,(.10,.075,.05));m.set(Base_Color=c,Metallic=1.,Roughness=m.math('ADD',m.ramp(n,[(.3,.20),(.7,.34)]),m.math('MULTIPLY',ta,.14)),Normal=m.bump(m.math('SUBTRACT',h,m.math('MULTIPLY',sc,.10)),.75,.00016));return m
CHIP=(-CW/2+.0161,CH/2-.0207,.0009)
def bankcard(n,loc,rz,tilt=(0,0)):
    e=empty(loc,(tilt[0],tilt[1],rz));core=plain('core',(.74,.72,.68),.5);mt=cardmat(n);q=lambda d:[rrect(CW-d,CH-d,.00318-d/2,12)]
    T=[curve2d('core',q(0),.00020,.00004,core,(0,0,.00038)),curve2d('top',q(.00006),.00008,.00005,mt,(0,0,.00069)),curve2d('bot',q(.00006),.00006,.00005,mt,(0,0,.00012)),curve2d('well',[rrect(.0131,.0117,.0021,10)],.00001,.0,plain('wl',(.03,.025,.02),.6),(CHIP[0],CHIP[1],.000823)),curve2d('chip',[rrect(.0126,.0112,.0019,12)],.00001,.00003,goldchip(),(CHIP[0],CHIP[1],.00084))]
    for o in T:o.parent=e
    return e
def at(e,p):bpy.context.view_layer.update();return tuple(e.matrix_world@Vector(p))
def ceramic(col=(.62,.60,.55),r=.16):
    m=Mat('cer');sp=m.ramp(m.noise(700,3,.6),[(.66,0.),(.70,1.)]);m.set(Base_Color=m.mix(m.math('MULTIPLY',sp,.6),m.mix(1,col,m.ramp(m.noise(28,5),[(.3,.90),(.7,1.04)]),'MULTIPLY'),(.12,.085,.06)),Roughness=m.ramp(m.noise(60,5),[(.3,r-.05),(.7,r+.10)]),Normal=m.bump(m.noise(60,3),.08,.002));m.p.inputs['Coat Weight'].default_value=.5;return m
def coffee(z,r):cf=Mat('cof');cf.set(Base_Color=(.030,.012,.005),Roughness=.03);return revolve('coffee',[(0,z),(r-.0006,z),(r,z+.0006)],cf,120)
def cup(loc,s=1.):
    m=ceramic();o=revolve('cup',smooth_prof([(0,.004),(.020,.004),(.022,.0),(.026,.001),(.032,.010),(.0385,.030),(.041,.055),(.0415,.078),(.0405,.0805),(.0390,.079),(.0380,.055),(.034,.025),(.024,.011),(0,.009)],5),m,180);k=coffee(.066,.0382);h=tube('h',[(.0400,0,.064),(.052,0,.069),(.066,0,.060),(.068,0,.042),(.058,0,.026),(.0385,0,.022)],[.0052,.0046,.0044,.0044,.0046,.0055],m,20);h.rotation_euler=(0,0,.5)
    for q in(o,k,h):q.scale=(s,)*3;q.location=loc
WIN=(.93,.965,1.);LAMPS=[(1,.80,.56),(1,.9,.74)]
def shot_A():
    """worn card on a walnut table"""
    world('interior',.60,.30,0,(.94,.97,1.));slab(wood(0),y0=-1,y1=1.3);bankcard(2,(-.018,.040,.0002),.62);bankcard(1,(.034,.026,.0010),-.42,(rad(.6),0));e=bankcard(0,(.002,-.002,.0021),.20,(rad(-1.2),rad(.5)));cup((-.085,.165,0),1.05)
    sheet(paper((.70,.68,.64),.65,.08),lambda u,v:np.stack([.10+(u-.5)*.21,.27+(v-.5)*.28+.02*u,.0008+.006*np.maximum(0,.15-v)**1.2+.0008*np.sin(u*7+v*3)],1))
    crumbs(170,((-.12,.14),(-.12,.16)),dust(),0,(.00012,.00055),7,lambda x,y:abs(x)<.05 and abs(y)<.06);area((-.75,.35,.62),(0,.02,0),(.55,.8),13,WIN);area((.55,-.35,.35),(0,0,0),(.3,.3),1.2,(1,.80,.58));area((-.2,.9,.5),(0,.05,0),(.8,.35),5,(1,.95,.88))
    camera((.052,-.232,.186),(.003,.013,.002),52,3.2,at(e,(.0,-.004,.001)),-4);bokeh(26,(1.4,2.4),(-.3,.3),(.15,.5),4,LAMPS,(3,8),(.012,.022));PTS.update(chip=at(e,CHIP),word=at(e,(.018,.020,.001)),edge=at(e,(CW/2,-.01,.0007)))
def shot_K():
    """chip, macro"""
    shot_A();recam((.036,-.098,.070),(-.022,.003,.003),68,4.2,(-.0285,.001,.003),6)
def shot_Q():
    """the card from the other side of the table"""
    shot_A();recam((-.150,-.160,.120),(-.002,.012,.003),58,3.0,(-.02,-.004,.003),3)
def shot_D():
    """stack of cards, edge on"""
    world('interior',.42,.32,0,(.94,.97,1.));slab(wood(0),y0=-1,y1=1.3);R=random.Random(5);z=.0002
    for i,n in enumerate((4,2,1,3,0,2,1,4,3,0)):bankcard(n,(R.uniform(-.006,.006),R.uniform(-.005,.005),z),R.uniform(-.16,.16)+(.32 if i in(3,8) else 0));z+=.00098
    PTS.update(edge=(.02,-.026,z*.55),top=(0,-.02,z));bankcard(2,(.098,.062,.0002),.9);cup((-.10,.20,0),1.05)
    crumbs(150,((-.14,.14),(-.12,.16)),dust(),0,(.00012,.0005),9,lambda x,y:abs(x)<.055 and abs(y)<.045);area((-.70,.30,.55),(0,0,0),(.5,.8),12,WIN);area((.5,-.5,.25),(0,0,0),(.3,.4),1.6,(1,.80,.58));area((.1,.9,.5),(0,0,0),(.8,.3),6,(1,.95,.88))
    camera((.105,-.215,.105),(.004,.006,.006),60,5.0,(.010,-.027,.007),-2);bokeh(26,(1.4,2.4),(-.3,.3),(.05,.5),7,LAMPS,(3,8),(.012,.022))
# ---------------- the minutes: a clipped stack of pages on a folder
X_CLIP=-.030
def shot_B():
    """clipped pages"""
    world('interior',.62,.30,0,(.94,.97,1.));slab(wood(2),y0=-1,y1=1.4);rbox('folder',(.250,.330,.012),.004,leather((.055,.022,.030)),5,(0,.169,.006));q=np.random.default_rng(2);z=.0122;PW,PH=.2159,.2794;N=46;wh=paper((.83,.82,.79),.6,.05);pr=paper((.86,.85,.82),.6,.03,f'{TEX}/page0.png')
    dx=np.cumsum(q.normal(0,.00012,N));dy=np.cumsum(q.normal(0,.00010,N))
    for i in range(N):
        a=q.normal(0,.0028);top=i==N-1
        def pg(u,v):x=(u-.5)*PW;y=(v-.5)*PH;return np.stack([x*math.cos(a)-y*math.sin(a)+dx[i],y+x*math.sin(a)+PH/2+.004+dy[i],z+.00017*i+.0011*(i/N)*np.maximum(0,np.sin(v*math.pi))**.7+(.012 if top else 0)*np.maximum(0,v-.80)**1.5*np.maximum(0,u-.3)*4],1)
        grid('pg',pg,24 if i>N-8 else 6,40,pr if top else wh)
    T=.00017*N;zm=z+T/2;L=.050;X=X_CLIP;bk=Mat('clip');sc=bk.ramp(bk.noise(1,3,.6,0,bk.co((50,1900,1900),(0,.2,.4))),[(.68,0.),(.74,1.)]);bk.set(Base_Color=bk.mix(sc,(.012,.012,.013),(.16,.15,.14)),Roughness=bk.ramp(bk.noise(70,5),[(.3,.20),(.7,.34)]),Normal=bk.bump(bk.noise(1200,3),.10,.0002));bk.p.inputs['Coat Weight'].default_value=.4
    P=cr([(.0125,T/2+.0024),(.0118,T/2+.0006),(.0100,T/2+.0005),(-.006,T/2+.0070),(-.0125,T/2+.0098),(-.0142,T/2+.0088),(-.0146,.0),(-.0142,-T/2-.0088),(-.0125,-T/2-.0098),(-.006,-T/2-.0070),(.0,-T/2-.0040)],8);n=len(P)
    def body(u,v):i=np.clip((v*(n-1)).astype(int),0,n-1);return np.stack([X+(u-.5)*L,P[i,0]-.0002,zm+P[i,1]],1)
    sheet(bk,body,12,n,.0005);wr=chrome(.10);w=[(-.0165,.0126),(-.0165,.020),(-.0120,.036),(-.0085,.0445),(-.0040,.0480),(.0040,.0480),(.0085,.0445),(.0120,.036),(.0165,.020),(.0165,.0126)];tube('wire',[(X+a,b-.0002,zm+T/2+.0022+.0009*math.sin(math.pi*min(1,(b-.0126)/.036))) for a,b in w],.00095,wr,16);tube('hinge',[(X-.0215,.0124,zm+T/2+.0019),(X+.0215,.0124,zm+T/2+.0019)],.0012,wr,14)
    pn=empty((.060,.085,z+T+.0064),(0,0,rad(62)));bl=plain('pen',(.045,.020,.040),.18);br=steel(1,(.80,.66,.40),.18)
    for prof,mt in(([(0,-.070),(.0006,-.070),(.0010,-.066),(.0030,-.052),(.0042,-.048)],br),([(.0044,-.048),(.0050,-.040),(.0051,.000)],bl),([(.0053,.000),(.0053,.003)],br),([(.0051,.003),(.0050,.050),(.0046,.060),(.0030,.064),(0,.0645)],bl)):o=revolve('pen',smooth_prof(prof,3),mt,60);o.rotation_euler=(0,rad(90),0);o.parent=pn
    o=rbox('pc',(.040,.0024,.0010),.0004,br,3,(.040,0,.0058));o.parent=pn
    area((-.80,.45,.70),(0,.08,0),(.55,.9),15,WIN);area((.6,-.4,.4),(0,0,0),(.3,.4),1.6,(1,.80,.58));area((.1,1.1,.5),(0,.1,0),(.9,.3),7,(1,.95,.88));crumbs(90,((-.2,.2),(-.16,-.02)),dust(),0,(.00015,.0005),3)
    cup((.150,.420,0),1.1);camera((.085,-.245,.215),(-.004,.052,.014),50,3.4,(X+.006,.016,z+T),-3);bokeh(26,(1.5,2.6),(-.3,.3),(.12,.5),12,LAMPS,(3,8),(.012,.022));PTS.update(clip=(X,-.006,zm+T/2+.007),page=(.0,.10,z+T))
def shot_M():
    """clip, close"""
    shot_B();recam((-.165,-.120,.075),(-.022,.012,.018),64,3.6,(X_CLIP+.004,-.002,.024),4)
# ---------------- an empty cart in a shop
def shot_C():
    """wire cart, blurred shelves"""
    world('interior',.60,.55,0,(.96,.98,1.),.5);w=chrome(.16);pl=abs_plastic((.33,.030,.028),.34);zt,zb=1.0,.60;W0,W1=.27,.22;Y1=.86
    X=lambda y,s:s*(W0+(W1-W0)*(y/Y1));zf=lambda y:zb-.06*(1-y/Y1);zr=lambda y:zt+.05*(1-y/Y1)
    for s in(-1,1):
        tube('rim',[(X(y,s),y,zr(y)) for y in np.linspace(0,Y1,8)],.0050,w,20)
        for y in np.linspace(.03,Y1-.02,21):tube('v',[(X(y,s)*1.012,y,zr(y)),(X(y,s),y,(zt+zf(y))/2),(X(y,s)*.93,y,zf(y)+.02),(X(y,s)*.88,y,zf(y))],.0021,w,12)
        for k in(.22,.45,.70,.90):tube('h',[(X(y,s)*(1.0-.10*k**3),y,zr(y)-k*(zr(y)-zf(y))) for y in np.linspace(.0,Y1,8)],.0030,w,14)
        tube('arm',[(s*.285,-.075,1.075),(s*.288,-.03,1.068),(s*.272,.02,1.05),(s*.272,.06,1.045)],.0085,w,20);rbox('end',(.030,.045,.045),.012,pl,5,(s*.232,-.075,1.075))
    tube('rimF',[(X(Y1,-1),Y1,zt),(0,Y1+.012,zt),(X(Y1,1),Y1,zt)],.0050,w,20)
    for x in np.linspace(-.20,.20,15):tube('fr',[(x,Y1+.008,zt),(x*.97,Y1,(zt+zb)/2),(x*.92,Y1-.02,zb)],.0021,w,12);tube('fl',[(x,0,zf(0)),(x*.95,Y1/2,zf(Y1/2)),(x*.92,Y1-.02,zb)],.0021,w,12)
    for y in np.linspace(.05,Y1-.06,8):tube('fc',[(X(y,-1)*.90,y,zf(y)-.004),(0,y,zf(y)-.006),(X(y,1)*.90,y,zf(y)-.004)],.0030,w,12)
    for k in(.25,.55,.85):tube('fh',[(X(Y1,-1),Y1+.004,zt-k*.38),(0,Y1+.010,zt-k*.38),(X(Y1,1),Y1+.004,zt-k*.38)],.0030,w,14)
    tube('bar',[(-.30,-.075,1.075),(.30,-.075,1.075)],.0125,w,28);tube('grip',[(-.215,-.075,1.075),(.215,-.075,1.075)],.0165,pl,32)
    for x in np.linspace(-.235,.235,14):tube('bk',[(x,.0,1.047),(x,.023,.90),(x,.049,.758)],.0021,w,12)
    for z in(1.047,.95,.85,.758):xk=.27*(1-.10*((1.05-z)/.51)**3);yo=(1.047-z)*.17;tube('bk2',[(-xk,0,z),(-xk*.96,yo*.8,z),(-xk*.88,yo,z),(0,yo,z),(xk*.88,yo,z),(xk*.96,yo*.8,z),(xk,0,z)],.0030,w,14)
    for s in(-1,1):tube('post',[(s*.27*(1-.10*k**3),0,1.052-k*.512) for k in(0,.15,.3,.45,.6,.75,.9,1.)],.0045,w,18)
    # the shop: shelves with cartons on both sides and at the end, light strips, polished floor
    fl=Mat('floor');fl.set(Base_Color=fl.mix(1,(.52,.50,.47),fl.ramp(fl.noise(3,5),[(.3,.85),(.7,1.05)]),'MULTIPLY'),Roughness=.16);rbox('floor',(12,20,.02),.002,fl,2,(0,8,-.01));rbox('ceil',(12,20,.02),.002,plain('ce',(.62,.62,.60),.8),2,(0,8,3.3));R=random.Random(8);sh=plain('sh',(.55,.55,.54),.4)
    PM=[plain(f'c{i}',c,.45) for i,c in enumerate([(.42,.10,.08),(.55,.36,.12),(.12,.20,.32),(.17,.28,.16),(.62,.59,.52),(.30,.15,.22),(.48,.22,.11),(.12,.27,.28),(.66,.64,.61),(.60,.55,.46)])]
    for sx in(-1,1):
        rbox('bk',(.05,9,2.6),.004,sh,2,(sx*1.82,5.6,1.3))
        for lv in range(6):
            z0=.16+lv*.40;rbox('shelf',(.50,9,.03),.004,sh,2,(sx*1.55,5.6,z0-.015));y=1.3
            while y<9.8:
                m=R.choice(PM);wd=R.uniform(.10,.24);hh=R.uniform(.18,.33)
                for _ in range(R.randint(1,4)):rbox('pk',(R.uniform(.22,.34),wd*.93,hh),.008,m,2,(sx*(1.50+R.uniform(0,.05)),y,z0+hh/2));y+=wd
    for lv in range(6):
        x=-1.2;rbox('shelf',(2.6,.4,.03),.004,sh,2,(0,10.6,.18+lv*.42))
        while x<1.2:wd=R.uniform(.12,.25);hh=R.uniform(.2,.32);rbox('pk',(wd*.93,.3,hh),.008,R.choice(PM),2,(x,10.6,.2+lv*.42+hh/2));x+=wd
    for x in(-.75,.75):
        for y in np.arange(1.2,10,1.5):rbox('lamp',(.14,1.2,.03),.004,glow((1,.96,.90),9),2,(x,y,3.2))
    area((0,1.5,3.0),(0,.5,.9),(1.6,2.4),60,(1,.97,.92));area((-1.3,-1.2,1.9),(0,.3,.95),(.6,.9),16,WIN);camera((-.335,-.46,1.335),(.055,.42,.895),40,2.6,(-.10,-.07,1.085),-3);PTS.update(grip=(-.02,-.09,1.085),rim=(.24,.45,1.02))
# ---------------- tokens
def coin_mat(k,tone,R):
    m=Mat(f'coin{k}');q=m.co((1/(2*R),1/(2*R),1),(0,0,0),'Object',(.5,.5,0));h=m.img(f'{TEX}/coin{k}.png',q,'EXTEND');lo,hi={'n':((.20,.185,.165),(.66,.635,.59)),'c':((.16,.065,.035),(.62,.34,.21)),'b':((.20,.13,.05),(.70,.55,.29))}[tone]
    gr=m.noise(420,6,.65);d=m.math('ADD',m.math('MULTIPLY',h,1.25),m.math('MULTIPLY',m.math('SUBTRACT',gr,.5),.55));c=m.mix(m.ramp(d,[(.02,0.),(.42,1.)]),lo,hi);c=m.mix(1,c,m.ramp(m.noise(130,4,.6,.6),[(.3,.72),(.7,1.06)]),'MULTIPLY');m.set(Base_Color=c,Metallic=1.,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',h,-.35),m.noise(260,5,.6)),[(.1,.24),(.62,.5)]),Normal=m.bump(h,1.,.00055));return m
def coin(k,tone,loc,rot,R=.0121):
    T=.0009;p=[(0,-T),(R*.90,-T),(R*.965,-T*1.12),(R,-T*.7),(R,T*.7),(R*.965,T*1.12),(R*.915,T*1.12),(R*.90,T),(R*.5,T),(0,T)];o=revolve(f'coin{k}',p,coin_mat(k,tone,R),120);o.location=loc;o.rotation_euler=rot;return o
def shot_E():
    """one token, stacks behind"""
    world('interior',.62,.34,0,(.94,.97,1.));st=Mat('stone');vn=st.ramp(st.noise(6,8,.62,2.2),[(.47,0.),(.50,1.),(.53,0.)]);st.set(Base_Color=st.mix(st.math('MULTIPLY',vn,.35),st.mix(st.noise(45,6),(.050,.042,.052),(.085,.070,.080)),(.40,.36,.36)),Roughness=st.ramp(st.noise(24,6),[(.3,.16),(.7,.34)]),Normal=st.bump(st.noise(320,3),.05,.0004));slab(st,y0=-1,y1=1.3);R=random.Random(12);T2=.00205
    coin(1,'b',(.0,-.012,.0011),(0,0,.35),.0125)
    for x,y,n in((-.036,.062,4),(-.004,.076,9),(.030,.090,16)):
        for i in range(n):coin(i%2 if i<n-1 else 1,'b' if (i+n)%5 else 'c',(x+R.uniform(-.0011,.0011),y+R.uniform(-.0011,.0011),.0011+i*T2),(0,0,R.uniform(0,6)),.0125)
    coin(0,'n',(.052,.030,.0011),(0,0,1.),.0112);coin(1,'c',(-.060,.022,.0011),(0,0,2.),.0100)
    crumbs(140,((-.1,.1),(-.08,.12)),dust(),0,(.0001,.0004),5);area((-.55,.35,.45),(0,.02,0),(.4,.6),7.5,WIN);area((.45,-.30,.25),(0,0,0),(.25,.3),1.2,(1,.80,.58));area((0,.75,.35),(0,.03,0),(.7,.25),4,(1,.95,.88));cup((-.13,.30,0),1.1)
    camera((.026,-.155,.070),(.002,-.007,.007),56,3.6,(.0,-.016,.002),-2);bokeh(28,(1.3,2.3),(-.3,.3),(.08,.5),21,LAMPS,(3,8),(.012,.022));PTS.update(one=(.003,-.014,.002),s1=(-.036,.055,.008),s3=(.030,.082,.034))
def shot_S():
    """the stacks"""
    shot_E();recam((-.105,-.085,.052),(.004,.074,.018),62,2.8,(.018,.082,.028),3)
def jarset(n,seed):
    """glass jar with tokens that really fell into it (rigid bodies)"""
    s=bpy.context.scene;gl=glass('jar',(.985,1,.99),.0,True);prof=smooth_prof([(.0,.0045),(.030,.0045),(.041,.0040),(.0455,.008),(.0475,.020),(.0475,.085),(.0465,.098),(.041,.108),(.0385,.112),(.0385,.126),(.0370,.1275),(.0352,.126),(.0352,.112),(.0380,.106),(.0428,.097),(.0437,.085),(.0437,.022),(.0415,.0125),(.030,.0105),(0,.0105)],4);revolve('jar',prof,gl,160)
    for i in range(3):revolve('thr',[(.0384,.1145+i*.0040),(.0394,.1155+i*.0040),(.0384,.1165+i*.0040)],gl,120)
    act=lambda o:setattr(bpy.context.view_layer.objects,'active',o)
    bpy.ops.rigidbody.world_add();c=revolve('col',[(0,-.004),(.05,-.004),(.05,.62),(.0430,.62),(.0430,.022),(.0408,.0130),(.030,.0112),(0,.0112)],plain('x',(1,1,1)),48);c.hide_render=True;act(c);bpy.ops.rigidbody.object_add();b=c.rigid_body;b.type='PASSIVE';b.collision_shape='MESH';b.use_margin=True;b.collision_margin=.0001;b.friction=.5
    R=random.Random(seed);C_=[]
    for i in range(n):
        o=coin(i%2,R.choice('bbbcn'),(R.uniform(-.024,.024),R.uniform(-.024,.024),.03+i*.0044),(R.uniform(-1.2,1.2),R.uniform(-1.2,1.2),R.uniform(0,6)),R.choice((.0125,.0112,.0100)));act(o);bpy.ops.rigidbody.object_add();b=o.rigid_body;b.collision_shape='CYLINDER';b.mass=.006;b.friction=.45;b.restitution=.15;b.use_margin=True;b.collision_margin=.0001;b.angular_damping=.3;C_.append(o)
    w=s.rigidbody_world;w.substeps_per_frame=30;w.solver_iterations=30;w.point_cache.frame_end=140
    for f in range(1,141):s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();M=[o.evaluated_get(dg).matrix_world.copy() for o in C_];bpy.ops.rigidbody.world_remove();bpy.data.objects.remove(c)
    for o,m in zip(C_,M):o.matrix_world=m
    top=max(m.translation.z for m in M);print('tokens: highest at',round(top,4),'lowest',round(min(m.translation.z for m in M),4),'widest',round(max(math.hypot(m.translation.x,m.translation.y) for m in M),4));return top
def sill():
    wh=painted((.70,.69,.65),.36,40,(.42,.33,.22),.74,False);rbox('sill',(1.4,.24,.035),.006,wh,5,(0,.05,-.0175));rbox('fr',(1.4,.045,.070),.006,wh,5,(0,.205,.035))
    for x in(-.36,.30):rbox('mull',(.045,.040,1.2),.005,wh,4,(x,.205,.64))
def shot_J():
    """a jar full of tokens on a window sill"""
    world('courtyard',.52,.95,6,(.86,.94,1.),.75);sill();top=jarset(120,3)
    coin(1,'b',(.070,-.020,.0011),(0,0,.4),.0125);coin(0,'c',(.092,.008,.0011),(0,0,2.4),.0100);crumbs(120,((-.2,.2),(-.06,.17)),dust(),0,(.00012,.0005),5)
    area((-.45,.75,.65),(0,0,.05),(.5,.6),9,WIN);area((.55,-.55,.40),(0,0,.05),(.35,.5),3.6,(1,.82,.62));area((-.6,-.35,.25),(0,0,.05),(.2,.5),2.,(.9,.95,1.))
    camera((.095,-.375,.160),(.006,.0,.042),56,3.2,(.0,-.042,.035),-2);PTS.update(jar=(.0,-.044,top*.75),lone=(.070,-.020,.002))
def shot_L():
    """the same jar, nearly empty"""
    world('courtyard',.60,.80,6,(.86,.94,1.),.75);sill();jarset(5,8);crumbs(120,((-.2,.2),(-.06,.17)),dust(),0,(.00012,.0005),6)
    area((-.45,.75,.65),(0,0,.05),(.5,.6),8,WIN);area((.55,-.55,.40),(0,0,.05),(.35,.5),2.6,(1,.82,.62));area((-.6,-.35,.25),(0,0,.05),(.2,.5),2.,(.9,.95,1.))
    camera((-.115,-.330,.185),(.0,.004,.034),55,3.4,(.0,-.022,.014),3);PTS.update(jar=(.012,-.030,.014))
# ---------------- a mug on a snowy railing
def shot_G():
    """enamel mug, snow, dusk trees"""
    world('forest',.50,.55,2,(.80,.92,1.),.35);sn=Mat('snow');sn.set(Base_Color=(.82,.87,.93),Roughness=.55,Normal=sn.bump(sn.noise(900,5,.7),.7,.0012,sn.bump(sn.noise(95,8,.72),.75,.007)));sn.p.inputs['Subsurface Weight'].default_value=.25;sn.p.inputs['Subsurface Radius'].default_value=(.012,.016,.022);sn.p.inputs['Subsurface Scale'].default_value=1.
    wd=wood(2);rbox('rail',(3,.14,.036),.005,wd,5,(0,0,-.018));rbox('rail2',(3,.040,.090),.004,wd,4,(0,.0,-.085))
    for x in np.arange(-1.4,1.5,.13):rbox('bal',(.034,.034,.8),.003,wd,3,(x+.03,.0,-.52))
    def snow(u,v):
        x=(u-.5)*1.6;t=(v-.5)*2;y=t*(.066+.004*np.sin(x*23)+.003*np.sin(x*61+2));q=np.sqrt(np.clip(1-np.abs(t)**3.2,0,1));hole=np.exp(-((x/.052)**2+((y+.004)/.052)**2)**3);return np.stack([x,y,.001+(.026+.005*np.sin(x*9+1)+.003*np.sin(x*31+y*40)+.0012*np.sin(x*140+y*190))*q*(1-hole*.97)-.006*np.abs(t)**8],1)
    grid('sn',snow,520,90,sn)
    m=Mat('enam');ch=m.ramp(m.noise(95,7,.72,.6),[(.735,0.),(.75,1.)]);z=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],z.inputs[0]);b=m.math('GREATER_THAN',m.math('ADD',z.outputs[2],m.math('MULTIPLY',m.noise(60,3),.0012)),.0798);sp=m.ramp(m.noise(480,3,.6),[(.69,0.),(.73,1.)]);c=m.mix(b,(.70,.70,.67),(.030,.050,.12));c=m.mix(m.math('MULTIPLY',sp,.55),c,(.10,.12,.20));c=m.mix(ch,c,(.035,.022,.016))
    m.set(Base_Color=c,Roughness=m.math('ADD',m.ramp(m.noise(40,5),[(.3,.10),(.7,.24)]),m.math('MULTIPLY',ch,.5)),Normal=m.bump(ch,-.5,.0005,m.bump(m.noise(24,3),.06,.003)));m.p.inputs['Coat Weight'].default_value=.5
    revolve('mug',[(0,.002),(.034,.002),(.0385,.004),(.0400,.008),(.0405,.030),(.0408,.078),(.0412,.0815),(.0424,.0828),(.0424,.0842),(.0410,.0848),(.0398,.0838),(.0396,.078),(.0392,.030),(.038,.010),(.030,.005),(0,.005)],m,200,lambda a,z,r:r*(1+.004*math.sin(3*a+1)));coffee(.069,.0394)
    tube('h',[(.0400,0,.068),(.050,0,.072),(.063,0,.070),(.069,0,.058),(.066,0,.040),(.054,0,.026),(.0400,0,.022)],.0043,m,22).rotation_euler=(0,0,-.5)
    R=random.Random(6);tr=plain('trunk',(.035,.026,.022),.85)
    for i in range(18):o=revolve('tr',[(R.uniform(.07,.16),-3),(R.uniform(.05,.11),6)],tr,20);o.location=(R.uniform(-4,4),R.uniform(4.5,9),0)
    grid('ground',lambda u,v:np.stack([(u-.5)*30,1.5+v*18,-1.1+.12*np.sin(u*40)+.1*np.sin(v*30+u*9)],1),120,80,sn)
    area((-.9,-.5,.9),(0,0,.04),(.5,.8),12,(.82,.92,1.));area((.8,.6,.45),(0,0,.05),(.3,.4),9,(1,.70,.42));area((.2,-.9,.3),(0,0,.04),(.8,.3),2.2,(.92,.96,1.));camera((-.085,-.410,.165),(.010,.0,.044),52,2.6,(-.005,-.040,.055),-2);bokeh(34,(4.5,7.),(-.40,.40),(-.02,.26),6,WARM,(8,22),(.028,.045));PTS.update(mug=(-.01,-.041,.045),rim=(0,0,.086),snow=(-.09,-.03,.025))
# ---------------- calendar blocks
def shot_H():
    """wooden calendar blocks on a shelf"""
    world('interior',.60,.34,0,(.94,.97,1.));slab(wood(0),y0=-.6,y1=.60);wl=Mat('wall');wl.set(Base_Color=wl.mix(1,(.36,.31,.33),wl.ramp(wl.noise(4,5),[(.3,.88),(.7,1.06)]),'MULTIPLY'),Roughness=.8,Normal=wl.bump(wl.noise(180,5,.7),.25,.001));rbox('wall',(4,.03,3),.002,wl,2,(0,.62,.8))
    def block(img,w,d,h,loc,rz,iw,ih):return rbox(img,(w,d,h),.0022,multiply(wood(1),f'{TEX}/{img}.png',iw,ih,(0,0),.93),5,loc,(0,0,rz))
    base=wood(1);rbox('tray',(.142,.080,.014),.003,base,5,(0,.0,.007));rbox('lip',(.142,.008,.026),.003,base,4,(0,.036,.013));z=.0142
    block('mon',.130,.018,.030,(.001,-.026,z+.015),.012,.120,.0276);rbox('step',(.128,.046,.0240),.002,wood(1),4,(0,.0085,z+.0120));z+=.0242;block('d2',.060,.044,.060,(-.0315,.0085,z+.030),.035,.056,.056);block('d7',.060,.044,.060,(.0325,.0075,z+.030),-.03,.056,.056)
    R=random.Random(3);z=0
    for w,h,c in((.20,.030,(.20,.06,.08)),(.185,.024,(.08,.17,.18)),(.17,.034,(.45,.36,.22))):rbox('bk',(w,.14,h),.003,plain('b',c,.6),4,(.20+R.uniform(-.01,.01),.22,z+h/2),(0,0,R.uniform(-.15,.15)));z+=h+.0004
    v=revolve('vase',smooth_prof([(0,.002),(.030,.002),(.042,.020),(.046,.055),(.034,.095),(.016,.120),(.015,.140),(.019,.148),(.017,.149),(.012,.140),(0,.130)],5),ceramic((.50,.47,.42),.30),120);v.location=(-.155,.20,0);tw=plain('twig',(.10,.06,.04),.8);bd=plain('bd',(.72,.68,.60),.8)
    for k in range(6):
        a=R.uniform(0,6.28);P=[(-.155,.20,.13)]
        for i in range(6):P.append((P[-1][0]+.016*math.cos(a)+R.uniform(-.010,.010),P[-1][1]+.012*math.sin(a),P[-1][2]+.045))
        tube('tw',P,[.0016,.0015,.0013,.0011,.0009,.0007,.0005],tw,8)
        for p in P[2:]:o=revolve('bud',[(math.sin(t)*.0045,math.cos(t)*.007) for t in np.linspace(0,math.pi,10)],bd,16);o.location=(p[0]+.003,p[1],p[2]);o.rotation_euler=(R.uniform(-.6,.6),R.uniform(-.6,.6),0)
    crumbs(120,((-.2,.2),(-.14,.1)),dust(),0,(.00015,.0006),8,lambda x,y:abs(x)<.073 and abs(y)<.045);area((-.85,-.10,.62),(0,0,.04),(.5,.8),11,WIN);area((.6,-.6,.35),(0,0,.04),(.3,.4),2.4,(1,.80,.58));area((.0,-.3,1.0),(0,.1,.0),(.8,.3),2.5,(1,.96,.90));camera((.098,-.385,.125),(-.002,.0,.050),55,3.6,(.0,-.026,.050),-1.5);PTS.update(day=(.0,-.016,.05),mon=(.03,-.036,.029))
EXP=dict(A=.25,K=.25,Q=.25,D=.20,B=.0,M=.10,C=.12,E=.35,S=.35,J=.05,L=.05,G=.10,H=.10)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP[s]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
