"""Photographs for "Half a dollar more": pump face at night, nozzle in a car, pipeline valve, truck wheel and fuel tank, kraft parcels, a red fuel can in snow, a fuel gauge.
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
# ---------------- A: the face of a petrol pump at night, rain beads on the enamel
def shot_A():
    """pump face, hero display: price per gallon"""
    world('night',.40,.30,0,(.75,.88,1.));pn=painted((.050,.110,.145),.24,22,amt=.93);bz=abs_plastic((.020,.021,.023),.36);st=steel(0,(.56,.56,.55),.26);W=.40
    rbox('panel',(W,.05,1.1),.010,pn,6,(-.02,.025,0));rbox('side',(.026,.30,1.1),.006,st,5,(W/2-.012,.16,0));rbox('trim',(W-.012,.010,.010),.003,st,4,(-.02,-.003,.150));rbox('trim',(W-.012,.010,.010),.003,st,4,(-.02,-.003,-.068))
    def win(z,w,h,tx,em,x=-.022):
        rbox('bz',(w+.036,.016,h+.034),.006,bz,6,(x,-.003,z));rbox('in',(w+.006,.004,h+.006),.0015,plain('blk',(.004,.004,.004),.4),2,(x,-.0102,z));imgquad(f'{TEX}/{tx}.png',w,h,(x,-.0124,z),None,.22,em,.85,(rad(90),0,0))
        for a in(-1,1):s=revolve('scr',[(0,.0016),(.0020,.0015),(.0030,.0007),(.0031,0)],chrome(.2),24);s.rotation_euler=(rad(90),0,0);s.location=(x+a*(w/2+.0125),-.0108,z+h/2+.009)
    win(.035,.300,.112,'lcd',.30);win(.262,.300,.084,'lcd2',.16);x0=-.022
    for k,(a,b) in dict(q0=(-.5,.5),q1=(.5,.5),q2=(.5,-.5),q3=(-.5,-.5)).items():PTS[k]=(x0+a*.300,-.0124,.035+b*.112)
    imgquad(f'{TEX}/l1.png',.210,.021,(x0,-.0006,.127),None,.35,0,.3,(rad(90),0,0));imgquad(f'{TEX}/l2.png',.130,.013,(x0,-.0006,.196),None,.35,0,.3,(rad(90),0,0));imgquad(f'{TEX}/l3.png',.180,.018,(x0,-.0006,-.086),None,.35,0,.3,(rad(90),0,0))
    for i in range(3):
        x=x0+(i-1)*.108;rbox('b',(.092,.012,.092),.010,st,7,(x,-.003,-.150));rbox('b2',(.080,.012,.080),.008,plain('yl',(.80,.56,.045),.34),7,(x,-.0065,-.150));imgquad(f'{TEX}/o{i}.png',.066,.066,(x,-.01262,-.150),None,.30,0,.5,(rad(90),0,0));PTS[f'b{i}']=(x,-.013,-.150)
    def pl(R):
        x,z=R.uniform(-.215,.165),R.uniform(-.34,.34);inw=abs(x-x0)<.158 and (abs(z-.035)<.064 or abs(z-.262)<.05)
        if inw and R.random()>.16:return None
        d=-.0126 if inw else 0
        for i in range(3):
            if abs(x-x0-(i-1)*.108)<.044 and abs(z+.150)<.044:d=-.0129
        return ((x,d-.0001,z),(0,-1,0))
    drops(1500,pl,4,(.0005,.0029))
    area((-.75,-.55,.95),(0,0,.0),(.45,.45),16,(1,.80,.56));area((.55,-.95,.35),(0,0,0),(.20,1.0),7,(.62,.84,1.));area((0,-.5,1.3),(0,0,.1),(.9,.18),11,(.93,.97,1.));camera((-.235,-.830,-.020),(-.006,.0,.046),42,2.4,(-.03,-.012,.035),2.5);bokeh(110,(3.,6.),(.12,.42),(-.45,.50),5,XM,(8,30),(.030,.055))
# ---------------- B: nozzle in the filler neck of a parked car
def shot_B():
    """nozzle in a car"""
    world('night',.62,.45,0,(.80,.90,1.));cp_=Mat('car');fl=cp_.vor(5200,'Color');cp_.set(Base_Color=cp_.mix(.25,(.085,.125,.160),fl,'SOFT_LIGHT'),Metallic=.65,Roughness=.34);cp_.p.inputs['Coat Weight'].default_value=1.;cp_.p.inputs['Coat Roughness'].default_value=.03;bk=rubber((.014,.014,.015),.55)
    curve=lambda x,z:.10*(x*x)*.55+.26*z*z*(1 if z>0 else .6)
    def body(u,v):
        a=u*2*math.pi;r=.084+(1.6-.084)*v**2.4;x,z=r*np.cos(a),r*np.sin(a);lip=np.exp(-((r-.084)/.004)**2)*.004;return np.stack([x,curve(x,z)*np.where(z>0,1,1)+lip+np.where(z>.20,(z-.20)**1.5*.9,0),z],1)
    curve=lambda x,z:.055*x*x+np.where(z>0,.26,.15)*z*z
    grid('fender',body,240,120,cp_);bowl=revolve('bowl',smooth_prof([(.0845,.001),(.0840,-.010),(.0800,-.022),(.0700,-.040),(.0480,-.046),(.0,-.046)],5),bk,160);bowl.rotation_euler=(rad(90),0,0)
    neck=revolve('neck',[(.018,.012),(.027,.012),(.029,.008),(.029,-.046)],plain('nk',(.03,.03,.032),.4),100);neck.rotation_euler=(rad(90),0,0);neck.location=(0,.045,0)
    # the little door, open to the left
    d=curve2d('door',[rrect(.160,.160,.055,18)],.0016,.0012,cp_,(-.150,-.085,.0),(rad(90),0,rad(62)));dk=curve2d('door2',[rrect(.146,.146,.050,18)],.0012,.0008,bk,(-.1475,-.0835,0),(rad(90),0,rad(62)));rbox('arm',(.050,.010,.030),.003,bk,4,(-.100,-.020,0),(0,0,rad(-40)))
    # nozzle: spout, guard, body, handle, lever
    e=empty((0,.030,.004),(rad(-15),0,0));al=steel(1,(.60,.60,.58),.30);gr=abs_plastic((.012,.095,.052),.34);T=[]
    T.append(tube('spout',[(0,.09,-.03),(0,.03,-.004),(0,-.02,.0),(0,-.075,0)],.0115,al,28))
    g=revolve('guard',cr([(.013,0),(.030,.002),(.036,.006),(.030,.010),(.024,.014),(.033,.018),(.038,.022),(.030,.027),(.022,.031),(.031,.036),(.034,.041),(.024,.047),(.020,.052)],4).tolist(),bk,120);g.rotation_euler=(rad(90),0,0);g.location=(0,-.018,0);T.append(g)
    P=cr([(-.066,.000,.019,.019,.2),(-.085,.000,.024,.025,.3),(-.120,.000,.028,.031,.35),(-.165,-.003,.029,.035,.4),(-.205,-.010,.027,.032,.45),(-.240,-.022,.022,.023,.4),(-.275,-.042,.0185,.0190,.3),(-.315,-.070,.0180,.0180,.25),(-.355,-.100,.0185,.0185,.2),(-.385,-.124,.0205,.0205,.15),(-.400,-.137,.0205,.0205,.1)],6)
    T.append(loft('body',[(0,p[0],p[1]) for p in P],[(p[2],p[3],max(0,p[4])) for p in P],gr,56));cap=revolve('cap',smooth_prof([(0,.014),(.012,.0135),(.017,.010),(.019,.0),(.019,-.006)],4),al,80);cap.location=(0,-.158,.034);T.append(cap)
    gd=cr([(-.135,-.030),(-.150,-.066),(-.185,-.104),(-.240,-.128),(-.300,-.146),(-.345,-.150),(-.372,-.134)],5);T.append(loft('hand',[(0,p[0],p[1]) for p in gd],[(.0085,.0050,.5)]*len(gd),gr,24))
    lv=cr([(-.150,-.030),(-.175,-.052),(-.215,-.064),(-.265,-.082),(-.310,-.106),(-.330,-.112)],5);T.append(loft('lever',[(0,p[0],p[1]) for p in lv],[(.0095,.0022,.8)]*len(lv),al,20))
    d0=(-.400,-.137);sw=revolve('swv',[(0,.0),(.0215,.0),(.0230,.002),(.0230,.012),(.0195,.014),(.0195,.022),(.0240,.024),(.0240,.040),(.0205,.043),(.0185,.060),(0,.060)],al,90);sw.rotation_euler=Vector((0,-.77,-.64)).to_track_quat('Z','Y').to_euler();sw.location=(0,*d0);T.append(sw)
    T.append(tube('hose',[(0,-.430,-.162),(0,-.480,-.205),(.004,-.540,-.275),(.02,-.565,-.38),(.06,-.53,-.55),(.12,-.45,-.80),(.2,-.4,-1.1)],.0150,bk,28));lb=imgquad(f'{TEX}/o0.png',.030,.030,(0,0,0),None,.35,0,.4,(rad(90),0,rad(90)));lb.location=(.0292,-.150,.002);T.append(lb)
    for o in T:o.parent=e
    def pl(R):
        a,r=R.uniform(0,6.283),.09+.55*R.random()**.7;x,z=r*math.cos(a),r*math.sin(a);y=float(curve(x,np.float64(z)));y+=(z-.20)**1.5*.9 if z>.20 else 0;return ((x,y-.0002,z),(-.11*x,-1,.5*z))
    drops(1900,pl,9,(.0006,.0032));PTS.update(noz=(.028,-.165,.05),cap=(0,-.02,.02),hose=(0,-.45,-.03))
    area((.95,-.55,.95),(0,-.1,0),(.5,.30),19,(1,.82,.58));area((-.70,-.95,.35),(0,-.1,0),(.18,1.1),13,(.62,.84,1.));area((.2,-.6,1.45),(0,-.1,0),(1.6,.22),22,(.95,.98,1.));area((.9,-1.2,-.5),(0,-.1,-.2),(.7,.5),7,(1,.86,.70));camera((.560,-.760,.200),(.000,-.165,-.004),41,2.8,(.022,-.130,.010),2)
# ---------------- G: fuel gauge (the needle is drawn in the film)
def shot_G():
    """fuel gauge on a dashboard"""
    world('night',.30,.10,0,(.7,.85,1.));e=empty((0,0,0),(0,0,0));imgquad(f'{TEX}/gauge.png',.100,.100,(0,0,0),None,.55,2.6,0,(rad(90),0,0));al=steel(0,(.55,.55,.54),.20);bk=abs_plastic((.016,.017,.018),.50)
    ring=revolve('ring',smooth_prof([(.0470,-.001),(.0478,.006),(.0495,.0095),(.0515,.0105),(.0530,.009),(.0540,.004),(.0545,-.004)],4),al,220);ring.rotation_euler=(rad(90),0,0);cone=revolve('cone',smooth_prof([(.0545,.002),(.0580,.010),(.0640,.024),(.0700,.034),(.0760,.036),(.0900,.032),(.2,.018),(.6,.0)],5),bk,220);cone.rotation_euler=(rad(90),0,0)
    for x in(-.155,.165):
        r2=revolve('ring',smooth_prof([(.0470,-.001),(.0478,.006),(.0495,.0395),(.0515,.0405),(.0530,.039),(.0540,.004)],4),al,160);r2.rotation_euler=(rad(90),0,0);r2.location=(x,0,-.005)
    hub=revolve('hub',smooth_prof([(0,.0075),(.0050,.0073),(.0066,.0060),(.0070,.0)],4),plain('hb',(.010,.010,.011),.30),100);hub.rotation_euler=(rad(90),0,0);hub.location=(0,0,-.01125)
    k=.100/1600;PTS.update(c=(0,-.0042,-.01125),qx=(.010,-.0042,-.01125),qz=(0,-.0042,-.00125),f=(.0265,0,.0045))
    crumbs(160,((-.045,.045),(-.045,.045)),dust(),0,(.00006,.00022),3).rotation_euler=(rad(90),0,0)
    area((-.30,-.25,.35),(0,0,0),(.10,.30),1.3,(.62,.84,1.));area((.32,-.18,.20),(0,0,0),(.08,.25),.8,(1,.72,.42));area((0,-.12,.40),(0,.0,.03),(.35,.05),.9,(.95,.98,1.));camera((-.052,-.200,.026),(-.001,.0,.009),51,2.6,(.0,-.002,.012),-3)
# ---------------- C: pipeline valve
def shot_C():
    """red handwheel on a pipe, dusk"""
    world('sunset',.60,.75,4,(.92,.95,1.));rd=painted((.50,.028,.018),.30,55,amt=.67);gy=painted((.36,.38,.37),.42,30,amt=.70);st=chrome(.22);e=empty((0,0,.33),(rad(74),0,rad(-20)));T=[]
    R,r=.155,.0135;rim=revolve('rim',[(R+r*math.cos(t)*(1.0),r*math.sin(t)) for t in np.linspace(0,2*math.pi,29)[:-1]],rd,220,lambda a,z,q:q+.0007*math.sin(a*5+z*90),True);T.append(rim)
    for i in range(5):
        a=2*math.pi*i/5+.3;u=Vector((math.cos(a),math.sin(a),0));P=cr([(.022,-.012,.0150,.0095,.3),(.050,-.017,.0115,.0080,.3),(.095,-.011,.0095,.0075,.3),(.138,-.002,.0115,.0085,.3),(.153,.0,.0140,.0095,.3)],5)
        o=loft('spk',[(0,p[0],p[1]) for p in P],[(p[2],p[3],p[4]) for p in P],rd,24);o.rotation_euler=(0,0,a-math.pi/2);T.append(o)
    T.append(revolve('hub',smooth_prof([(.0135,.012),(.026,.012),(.031,.008),(.033,-.004),(.031,-.022),(.026,-.030),(.0135,-.030)],4),rd,120));T.append(revolve('nut',[(0,.030),(.0085,.030),(.0095,.028),(.0095,.012)],st,60));nt=revolve('hex',[(0,.024),(.0170,.024),(.0190,.022),(.0190,.012),(0,.012)],st,6);T.append(nt)
    T.append(revolve('stem',[(.0095,.02),(.0095,-.20)],st,60));T.append(revolve('bon',smooth_prof([(.018,-.055),(.030,-.058),(.033,-.075),(.030,-.090),(.036,-.110),(.055,-.135),(.062,-.170),(.062,-.200)],4),gy,140));fl=revolve('fl',[(.0,-.196),(.092,-.196),(.095,-.199),(.095,-.219),(.092,-.222),(0,-.222)],gy,160);T.append(fl)
    for i in range(8):
        a=2*math.pi*(i+.5)/8
        for z,h in((-.196,.013),):b=revolve('bolt',[(0,h),(.0105,h),(.0120,h-.002),(.0120,0),(0,0)],st,6);b.location=(.077*math.cos(a),.077*math.sin(a),z);T.append(b);b=revolve('bt',[(0,.024),(.0060,.024),(.0066,.022),(.0066,0)],st,30);b.location=(.077*math.cos(a),.077*math.sin(a),z);T.append(b)
    T.append(revolve('bdy',smooth_prof([(.085,-.222),(.085,-.26),(.105,-.32),(.125,-.40),(.110,-.50)],4),gy,140))
    for o in T:o.parent=e
    bpy.context.view_layer.update();M=e.matrix_world;c0=M@Vector((0,0,-.40))
    def pipe(x0,x1,rr_):o=revolve('pipe',[(rr_,0),(rr_,x1-x0)],gy,120);o.rotation_euler=(0,rad(90),0);o.location=(c0.x+x0,c0.y,c0.z)
    pipe(-2.2,-.20,.110);pipe(.20,2.2,.110)
    for x in(-.24,.20):
        f1=revolve('pf',[(0,0),(.168,0),(.172,.003),(.172,.030),(.168,.033),(0,.033)],gy,160);f1.rotation_euler=(0,rad(90),0);f1.location=(c0.x+x,c0.y,c0.z)
        for i in range(12):a=2*math.pi*i/12;b=revolve('b',[(0,.018),(.0135,.018),(.015,.016),(.015,0)],st,6);b.rotation_euler=(0,rad(-90 if x<0 else 90),0);b.location=(c0.x+x+(0 if x<0 else .033),c0.y+.142*math.cos(a),c0.z+.142*math.sin(a))
    o=revolve('p2',[(.09,0),(.09,5)],gy,100);o.rotation_euler=(0,rad(90),0);o.location=(-2.5,1.35,.10);o=revolve('p3',[(.09,0),(.09,5)],gy,100);o.rotation_euler=(0,rad(90),0);o.location=(-2.5,1.75,.52)
    for x in(-.85,.55):o=revolve('p4',[(.06,-1),(.06,2.5)],gy,80);o.location=(x,2.1,0)
    rbox('gnd',(30,30,.02),.002,asphalt(.40,.5),2,(0,8,-.55))
    def pl(R):
        a=R.uniform(0,6.283);t=R.uniform(-.2,2.6);n=Vector((math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t)));p=Vector((R_*math.cos(a),R_*math.sin(a),0))+n*r;return (M@p,M.to_3x3()@n)
    R_=R;drops(420,pl,3,(.0007,.0026));PTS.update(wheel=tuple(M@Vector((0,R,0))),hub=tuple(M@Vector((0,0,.02))))
    area((-1.2,-.7,1.3),(0,0,.3),(.5,.9),34,(1,.76,.50));area((1.1,-1.0,.6),(0,0,.3),(.35,1.1),16,(.60,.82,1.));camera((-.060,-.810,.600),(.012,.0,.355),41,3.2,tuple(M@Vector((0,-R*.2,0))),2);bokeh(50,(6,10),(-.4,.4),(.0,.45),8,WARM+[(.7,.9,1)],(10,30),(.05,.08))
# ---------------- D: truck wheel and fuel tank on a wet road
def shot_D():
    """truck wheel, polished fuel tank, wet road"""
    world('sunrise',.40,.55,2,(.72,.86,1.));rb=rubber((.016,.016,.017),.58);al=steel(1,(.72,.72,.71),.16);ch=chrome(.08);bk=plain('fr',(.016,.017,.018),.5);R0=.515
    def tyre(x,y):
        prof=[(.300,-.125),(.312,-.138),(.360,-.146),(.400,-.149),(.440,-.146),(.478,-.136),(.500,-.124)]
        side=[tuple(p) for p in cr(prof,8)];tr=[(R0-.004*abs(t)**3,t*.120) for t in np.linspace(-1,1,61)];P=side+tr+[(r,-z) for r,z in reversed(side)]
        def wob(a,z,r):
            if r>.505:
                g=0
                for gz in(-.072,-.024,.024,.072):g=max(g,1 if abs(z-gz-.0035*math.sin(a*60))<.0060 else 0)
                if abs(z)>.076 and math.sin(a*74+z*40)>.72:g=1
                elif abs(z)<=.076 and math.sin(a*74+z*95)>.90:g=max(g,.55)
                return r-.016*g
            if .330<r<.336 or .462<r<.467:return r
            return r
        o=revolve('tyre',P,rb,1100,wob);o.rotation_euler=(rad(90),0,0);o.location=(x,y,R0)
        for q in(.335,.345,.445,.468):t=revolve('rib',[(q-.002,0),(q-.001,.0016),(q+.001,.0016),(q+.002,0)],rb,200);t.rotation_euler=(rad(90),0,0);t.location=(x,y-.1445 if q>.34 else y-.1385,R0)
        if y>.1:return
        w=revolve('whl',smooth_prof([(.304,.128),(.298,.134),(.290,.130),(.284,.112),(.272,.060),(.262,.030),(.240,.018),(.205,.022),(.180,.030),(.165,.030),(.140,.030)],5),al,240);w.rotation_euler=(rad(90),0,0);w.location=(x,y,R0)
        for i in range(10):
            a=2*math.pi*i/10+.16;h=revolve('hh',[(0,.0),(.0235,.0),(.0260,.0025),(.0275,.0)],bk,40);h.rotation_euler=(rad(90),0,0);h.location=(x+.226*math.cos(a),y-.0235,R0+.226*math.sin(a));h2=revolve('hr',[(.0245,.0),(.0262,.0040),(.0285,.0042),(.0305,.0)],al,40);h2.rotation_euler=(rad(90),0,0);h2.location=h.location
            a+=math.pi/10;n=revolve('lug',[(0,.034),(.0110,.033),(.0165,.028),(.0165,.006),(.0195,.004),(.0195,0)],ch,6);n.rotation_euler=(rad(90),0,0);n.location=(x+.1675*math.cos(a),y-.030,R0+.1675*math.sin(a))
        hb=revolve('hub',smooth_prof([(0,.118),(.050,.117),(.072,.110),(.080,.095),(.084,.060),(.092,.036),(.140,.030)],5),ch,160);hb.rotation_euler=(rad(90),0,0);hb.location=(x,y,R0)
    tyre(0,0);tyre(-1.32,0);tyre(0,.34)
    rbox('gnd',(40,40,.02),.002,asphalt(.52,.55),2,(0,14,-.010))
    tk=revolve('tank',[(0,0),(.29,.0),(.312,.010),(.318,.03),(.318,1.30),(.312,1.32),(0,1.33)],al,200);tk.rotation_euler=(0,rad(90),0);tk.location=(.66,.19,.67)
    for x in(.90,1.45):s=revolve('strap',[(.3195,-.026),(.3225,-.024),(.3225,.024),(.3195,.026)],ch,160);s.rotation_euler=(0,rad(90),0);s.location=(x,.19,.67)
    c=revolve('cap',smooth_prof([(0,.040),(.040,.040),(.048,.036),(.050,.010),(.056,.0)],4),plain('gc',(.010,.12,.05),.35),100);a=rad(-38);c.location=(.79,.19+.318*math.sin(a),.67+.318*math.cos(a));c.rotation_euler=(-a,0,0);PTS['cap']=(.79,.19+.36*math.sin(a),.67+.36*math.cos(a))
    imgquad(f'{TEX}/diesel.png',.200,.050,(.795,.19-.3196*math.cos(rad(22)),.67+.3196*math.sin(rad(22))),None,.35,0,.4,(rad(68),0,0));PTS['lab']=(.795,-.115,.79)
    rbox('rail',(6,.08,.26),.006,bk,3,(0,.62,1.04));rbox('box',(7,2.4,2.4),.02,plain('tr',(.55,.56,.56),.35),4,(-1.6,1.55,2.52));rbox('fend',(1.35,.55,.012),.004,al,3,(0,.17,1.10))
    for i in range(5):rbox('mk',(.09,.02,.035),.006,glow((1,.36,.05),14),4,(-2.6+i*.85,.335,1.36))
    fp=rbox('flap',(.012,.56,.62),.003,rb,3,(-.66,.17,.62))
    area((-1.6,-2.2,1.8),(0,0,.5),(.6,1.6),70,(.70,.88,1.));area((2.2,-1.6,.9),(.2,0,.5),(.4,1.2),42,(1,.70,.40));area((0,-2.0,3.0),(0,0,.5),(2.4,.3),50,(.95,.98,1.));PTS.update(tyre=(0,-.12,.94),hub=(0,-.118,R0));camera((-.62,-2.02,.330),(.350,.0,.560),38,2.8,(.05,-.06,.52),-1.5);bokeh(70,(12,22),(-.5,.5),(-.02,.16),3,ROAD,(20,60),(.07,.12))
# ---------------- E: kraft parcels
def bow(e,mat,z):
    for s in(-1,1):
        P=[(0,0,z),(s*.018,.010,z+.012),(s*.040,.018,z+.020),(s*.052,.006,z+.016),(s*.040,-.008,z+.010),(s*.016,-.004,z+.007),(0,0,z+.002)];o=tube('bow',P,.0016,mat,16);o.parent=e;P=[(0,0,z),(s*.016,-.014,z+.004),(s*.030,-.034,z+.0015),(s*.036+.004,-.056,z+.0018)];o=tube('end',P,.0016,mat,16);o.parent=e
    k=revolve('knot',[(math.sin(t)*.0048,math.cos(t)*.0036) for t in np.linspace(0,math.pi,14)],mat,24);k.parent=e;k.location=(0,0,z+.003)
def parcel(size,loc,rz,km,sm,both=True,bw=True):
    W,D,H=size;e=empty(loc,(0,0,rz));o=rbox('par',size,.0022,km,4,(0,0,H/2));o.parent=e;q=.0016
    for off in(-.0022,.0022):
        L=[(off,-D/2-q,q),(off,-D/2-q,H/2),(off,-D/2-q,H+q*.2),(off,-D/2,H+q),(off,0,H+q),(off,D/2,H+q),(off,D/2+q,H),(off,D/2+q,0)];o=tube('st',L,q,sm,14);o.parent=e
        if both:L=[(-W/2-q,off,q),(-W/2-q,off,H/2),(-W/2-q,off,H+q*.2),(-W/2,off,H+q*1.6),(0,off,H+q*2.2),(W/2,off,H+q*1.6),(W/2+q,off,H),(W/2+q,off,0)];o=tube('st',L,q,sm,14);o.parent=e
    for s in(-1,1):
        o=rbox('fold',(W*.52,.0006,H*.60),.0002,km,1,(0,s*(D/2+.0004),H*.5));o.parent=e
    if bw:bow(e,sm,H+q*2)
    return e
def kraft():
    m=Mat('kraft');f=m.noise(1,5,.7,0,m.co((60,900,60)));cz=m.vor(34,'Distance','DISTANCE_TO_EDGE');c=m.mix(1,(.47,.30,.165),m.ramp(f,[(.3,.84),(.7,1.08)]),'MULTIPLY');c=m.mix(1,c,m.ramp(m.noise(12,5),[(.3,.86),(.7,1.06)]),'MULTIPLY');m.set(Base_Color=c,Roughness=.62,Normal=m.bump(m.noise(16,6,.62,1.2),.32,.004,m.bump(f,.12,.0003)));return m
def twine(col):
    m=Mat('tw');q=m.n.new('ShaderNodeTexWave');q.inputs['Scale'].default_value=260;q.bands_direction='DIAGONAL';m.l.new(m.tc.outputs['Object'],q.inputs['Vector']);w=q.outputs[1];m.set(Base_Color=m.mix(1,col,m.ramp(w,[(.0,.45),(.6,1.25)]),'MULTIPLY'),Roughness=.75,Normal=m.bump(w,.6,.0006));return m
def shot_E():
    """three kraft parcels by the tree"""
    world('interior',.60,.22,0,(1.,.90,.80));slab(wood(0),y0=-1,y1=1.6);k,s,s2=kraft(),twine((.55,.022,.018)),twine((.72,.68,.58));parcel((.250,.185,.092),(-.015,.0,0),.24,k,s,True,False);parcel((.165,.130,.074),(.004,.006,.0948),-.20,k,s2);parcel((.150,.150,.150),(.205,.175,0),-.35,k,s);parcel((.22,.16,.10),(-.24,.20,0),.5,k,s2)
    for x,y,q,col in((-.150,-.125,.030,(.36,.010,.010)),(.165,-.090,.024,(.60,.40,.15))):
        m=Mat('bl');m.set(Base_Color=col,Metallic=.75,Roughness=m.ramp(m.noise(30,5),[(.3,.10),(.7,.22)]));m.p.inputs['Coat Weight'].default_value=.6;o=revolve('ball',[(math.sin(t)*q,math.cos(t)*q) for t in np.linspace(0,math.pi,60)],m,120);o.location=(x,y,q);o.rotation_euler=(.9,.4,.2);c=revolve('cp',[(0,.009),(.0055,.009),(.0062,.007),(.0062,-.002)],chrome(.2),50);c.parent=o;c.location=(0,0,q)
    crumbs(220,((-.4,.4),(-.35,.3)),dust(),0,(.00015,.0006),5);area((-.75,.30,.70),(0,0,.05),(.4,.6),13,(1,.80,.56));area((.80,-.55,.55),(0,0,.05),(.3,.7),6,(.66,.85,1.));area((0,-.9,.9),(0,0,.05),(.9,.2),5,(1,.92,.82));camera((-.160,-.640,.330),(.010,.02,.072),50,2.6,(.0,-.055,.125),1.5);bokeh(120,(1.7,3.2),(-.34,.34),(.02,.50),11,XM,(5,18),(.011,.019));PTS.update(box=(.0,.0,.175))
# ---------------- F: red fuel can in the snow
def shot_F():
    """a red fuel can on a snowy driveway, dusk"""
    world('forest',.50,.30,0,(.60,.80,1.),.18);sn=Mat('snow');n=sn.noise(700,5,.7);sn.set(Base_Color=(.80,.86,.93),Roughness=.55,Normal=sn.bump(n,.7,.0016,sn.bump(sn.noise(75,8,.72),.75,.010)));sn.p.inputs['Subsurface Weight'].default_value=.25;sn.p.inputs['Subsurface Radius'].default_value=(.012,.016,.022);sn.p.inputs['Subsurface Scale'].default_value=1.
    rg=np.random.default_rng(4);K=[(rg.uniform(2,26),rg.uniform(0,6.28),rg.uniform(0,6.28)) for _ in range(26)]
    hgt=lambda x,y:sum(np.sin((x*math.cos(a)+y*math.sin(a))*f+p)/f for f,a,p in K)*.018
    base=lambda x,y:hgt(x,y)-.022*np.exp(-((x/.17)**2+(y/.12)**2)**2)
    grid('snow',lambda u,v:(lambda x,y:np.stack([x,y,base(x,y)],1))((u-.5)*5,-1.3+v**1.6*7),420,420,sn)
    def hd(frost):
        rd=Mat('hd');du=rd.ramp(rd.noise(17,9,.74,.9),[(.46,0.),(.74,1.)]);s1=rd.ramp(rd.noise(1,3,.6,0,rd.co((40,1300,40),(.3,.2,.5))),[(.66,0.),(.73,1.)]);s2=rd.ramp(rd.noise(1,3,.65,0,rd.co((900,30,60),(.1,.5,.9))),[(.67,0.),(.74,1.)]);sf=rd.math('MULTIPLY',rd.ramp(rd.noise(24,6,.7,.5),[(.50,0.),(.66,1.)]),rd.ramp(rd.noise(420,4,.8),[(.45,0.),(.62,1.)]));S=rd.math('ADD',s1,s2,True)
        c=rd.mix(1,(.36,.013,.009),rd.ramp(rd.noise(7,5,.65),[(.3,.66),(.7,1.12)]),'MULTIPLY');c=rd.mix(rd.math('MULTIPLY',sf,.42),c,(.60,.27,.23));c=rd.mix(rd.math('MULTIPLY',S,.38),c,(.66,.36,.32));c=rd.mix(rd.math('MULTIPLY',du,.34),c,(.20,.15,.13));ro=rd.math('ADD',rd.ramp(rd.noise(11,7,.7,.6),[(.3,.30),(.7,.58)]),rd.math('ADD',rd.math('MULTIPLY',sf,.18),rd.math('MULTIPLY',du,.16)))
        if frost:
            z=rd.n.new('ShaderNodeSeparateXYZ');rd.l.new(rd.tc.outputs['Object'],z.inputs[0]);h=rd.ramp(rd.math('ADD',rd.math('MULTIPLY',z.outputs[2],7.5),rd.math('MULTIPLY',rd.math('SUBTRACT',rd.noise(34,6,.7),.5),.55)),[(.72,0.),(1.,1.)]);g=rd.ramp(rd.math('ADD',rd.noise(1100,4,.75),rd.math('MULTIPLY',h,.34)),[(.70,0.),(.80,1.)]);f=rd.math('MULTIPLY',g,rd.math('MULTIPLY',h,.85));c=rd.mix(f,c,(.78,.83,.90));ro=rd.math('ADD',ro,rd.math('MULTIPLY',f,.3))
        nb=rd.bump(rd.noise(900,3),.20,.0003,rd.bump(rd.math('ADD',S,rd.math('MULTIPLY',sf,.6)),-.16,.0004,rd.bump(rd.noise(13,3),.10,.004)));rd.set(Base_Color=c,Roughness=ro,Normal=nb);rd.p.inputs['Subsurface Weight'].default_value=.06;rd.p.inputs['Subsurface Radius'].default_value=(.02,.004,.003);return rd
    rd=hd(False);rf=hd(True);bk=abs_plastic((.016,.016,.017),.42);yl=plain('yl',(.80,.50,.02),.40)
    e=empty((0,0,-.034),(0,0,.42));T=[];T.append(rbox('can',(.270,.165,.265),.024,rf,10,(0,0,.1325)));P=lambda s:[curve2d('rib',[rrect(.200,.175,.026,10),rrect(.178,.153,.017,10)],.0022,.0020,rd,(0,s*.0825,.128),(rad(90),0,0))]
    T+=P(-1)+P(1)
    for a in(38,-38):
        for s in(-1,1):T.append(rbox('x',(.200,.0060+(.0008 if a>0 else 0),.016),.0028,rd,5,(0,s*.0832,.128),(0,rad(a),0)))
    for s in(-1,1):T.append(rbox('xc',(.034,.0066,.034),.003,rd,5,(0,s*.0834,.128)))
    H=cr([(-.095,.255),(-.092,.300),(-.060,.322),(.000,.326),(.050,.318),(.066,.285),(.068,.252)],6);T.append(loft('hd',[(0,p[0],p[1]) for p in H],[(.0135,.0120,.35)]*len(H),rd,32));T[-1].rotation_euler=(0,0,-math.pi/2)
    nk=revolve('nk',[(.030,0),(.030,.022),(.027,.024)],rd,100);nk.location=(.098,0,.258);T.append(nk)
    cap=revolve('cp',[(0,.040),(.028,.040),(.0325,.037),(.0335,.034),(.0335,.004),(.032,.0)],bk,216,lambda a,z,r:r-(.0014 if (math.sin(a*36)>0 and .004<z<.034 and r>.030) else 0));cap.location=(.098,0,.276);T.append(cap);sp=revolve('sp',smooth_prof([(.016,.0),(.0155,.010),(.012,.018),(.0095,.050),(.0085,.075),(.0070,.076)],4),yl,80);sp.location=(.098,0,.314);T.append(sp)
    # snow on top of the can
    def capf(u,v):
        x,y=(u-.5)*.238,(v-.5)*.134;q=np.clip(1-np.maximum(np.abs(x)/(.115+.004*np.sin(y*150)),np.abs(y)/(.063+.004*np.sin(x*110+1)+.002*np.sin(x*300)))**4,0,1);hole=1-np.exp(-(((x-.098)/.040)**2+(y/.040)**2)**2)
        z=.264+.030*np.sqrt(q)*hole*(1+.12*np.sin(x*60+y*40)+.10*np.sin(y*90)+.09*np.sin(x*170-y*60)+.07*np.sin(x*90+y*240))-.016*(1-q)+(.0011*np.sin(x*410+y*330)+.0009*np.sin(x*700-y*520))*np.sqrt(q);return np.stack([x,y,z],1)
    T.append(grid('sc',capf,120,80,sn))
    for o in T:o.parent=e
    R=random.Random(6);tr=plain('trunk',(.030,.022,.018),.85)
    for i in range(16):o=revolve('tr',[(R.uniform(.06,.14),-.3),(R.uniform(.05,.10),5)],tr,20);o.location=(R.uniform(-3.4,3.4),R.uniform(4.2,7.5),0)
    area((-1.0,-.8,1.1),(0,0,.15),(.5,.8),15,(.66,.84,1.));area((1.3,.7,.6),(0,0,.15),(.35,.5),34,(1,.62,.30));area((.3,-1.6,.6),(0,0,.12),(.9,.4),4,(.86,.94,1.));camera((-.190,-.640,.150),(.022,.0,.176),45,2.0,(-.045,-.095,.17),-2);bokeh(46,(4.5,7.),(-.40,.40),(.02,.24),6,XM,(8,24),(.028,.045));PTS.update(can=(.0,-.08,.15),spout=(.09,.02,.36))
# ---------------- the same places from other angles
def recam(*a):
    o=bpy.context.scene.camera;bpy.data.objects.remove(o);camera(*a)
def shot_S():
    """the hero display, close, from the other side"""
    shot_A();recam((.150,-.720,-.055),(-.022,.0,.062),40,2.4,(-.03,-.012,.035),-3)
def shot_R():
    """the nozzle, close, from above"""
    shot_B();recam((.330,-.520,.330),(-.006,-.085,.012),50,2.8,(.024,-.110,.012),-3);PTS['noz']=(.028,-.100,.030)
def shot_T():
    """the fuel tank, close"""
    shot_D();recam((.330,-1.250,.980),(.985,.0,.740),44,2.8,(.80,-.11,.80),2)
EXP=dict(S=.35,R=.35,T=.10,A=.35,B=.35,G=.0,C=.0,D=.15,E=.30,F=.15)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP[s]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
