"""Photographs for "Behind the wall": an opened house wall with copper pipes and cable, stripped strands, tube ends, copper plates in a warehouse and in the snow, pipe fittings on a bench, spools of bare wire.
python scenes.py <shot> <scale> <samples> <out.png> [d]   d = also write a depth map. Screen spots of named parts go to points_<shot>.json"""
import sys,os,math,random,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from props import *
from bpy_extras.object_utils import world_to_camera_view as w2c
PTS={};rad=math.radians;WIN=(.90,.95,1.);WRM=(1,.74,.46)
def cp(d,r,u):bpy.context.view_layer.update();return bpy.context.scene.camera.matrix_world@Vector((r,u,-d))
def bokeh(n,d,rx,ux,seed,cols,p=(6,22),s=(.010,.016)):
    R=random.Random(seed)
    for _ in range(n):D=R.uniform(*d);o=revolve('b',[(math.sin(t),math.cos(t)) for t in np.linspace(0,math.pi,11)],glow(R.choice(cols),R.uniform(*p)),18);q=R.uniform(*s);o.scale=(q,q,q);o.location=cp(D,R.uniform(*rx)*D,R.uniform(*ux)*D)
def plain(name,col,r=.5,sc=60,**k):m=Mat(name);m.set(Base_Color=m.mix(1,col,m.ramp(m.noise(sc,5,.65),[(.3,.84),(.7,1.08)]),'MULTIPLY'),Roughness=m.ramp(m.noise(45,5),[(.3,max(.02,r-.07)),(.7,r+.08)]),Normal=m.bump(m.noise(1300,3),.08,.0002),**k);return m
def copper(age=.5,sc=24,r=.17,green=0.,bump=.25,bs=700,bd=.0003):
    """real copper: bright where rubbed, brown where touched, dark spots, hairline scratches, a little green if it stood outside"""
    m=Mat('cu');t=m.ramp(m.noise(sc,7,.66,.9),[(.62-.40*age,0.),(.92-.30*age,1.)]);sp=m.ramp(m.noise(sc*7,6,.72,.4),[(.64,0.),(.76,1.)]);s1=m.ramp(m.noise(1,3,.6,0,m.co((50,1900,1900),(.1,.2,.3))),[(.68,0.),(.75,1.)])
    c=m.mix(t,(.93,.53,.36),(.50,.215,.12));c=m.mix(m.math('MULTIPLY',sp,.55),c,(.20,.085,.050));c=m.mix(m.math('MULTIPLY',s1,.30),c,(1.,.70,.52));ro=m.math('ADD',m.math('ADD',r,m.math('MULTIPLY',t,.16)),m.math('MULTIPLY',sp,.22));me=1.
    if green:g=m.ramp(m.noise(sc*1.6,8,.72,.7),[(.70-.22*green,0.),(.80-.18*green,1.)]);c=m.mix(g,c,(.085,.30,.25));ro=m.math('ADD',ro,m.math('MULTIPLY',g,.4));me=m.math('SUBTRACT',1.,m.math('MULTIPLY',g,.9))
    m.set(Base_Color=c,Metallic=me,Roughness=ro,Normal=m.bump(m.noise(bs,4,.6),bump,bd,m.bump(m.noise(sc*1.3,3),.10,.002)));return m
def rubber(col=(.018,.018,.019),r=.52):
    m=Mat('rub');d=m.ramp(m.noise(30,8,.7,.6),[(.42,0.),(.78,1.)]);m.set(Base_Color=m.mix(m.math('MULTIPLY',d,.40),col,(.12,.11,.095)),Roughness=m.math('ADD',m.ramp(m.noise(90,5),[(.3,r-.08),(.7,r+.08)]),m.math('MULTIPLY',d,.18)),Normal=m.bump(m.noise(900,4,.6),.20,.0003));return m
def path(name,P,r,mat,seg=28):return tube(name,P,r,mat,seg)
def line3(a,b,n=6):a,b=Vector(a),Vector(b);return [tuple(a+(b-a)*k/(n-1)) for k in range(n)]
def elbow(p,d0,d1,r,mat,sol,R=None):
    """fitting at corner p that joins a pipe going along d0 with one along d1; wider sockets, a bead of solder at each end"""
    R=R or r*1.9;p,d0,d1=Vector(p),Vector(d0),Vector(d1);a,b=p+d0*R,p+d1*R;c=p+(d0+d1)*R;P=[c+(a-c)*math.cos(t)+(b-c)*math.sin(t) for t in np.linspace(0,math.pi/2,14)];path('elb',[tuple(a+d0*r*.3)]+[tuple(x) for x in P]+[tuple(b+d1*r*.3)],r*1.10,mat,36)
    for q,d in((a,d0),(b,d1)):sock(q,d,r,mat,sol)
def sock(q,d,r,mat,sol,L=1.35):
    q=Vector(q);d=Vector(d);path('sock',line3(q-d*r*.1,q+d*r*L),r*1.17,mat,40);ring_=bpy.ops.mesh.primitive_torus_add(major_radius=r*1.09,minor_radius=r*.10,major_segments=64,minor_segments=12,location=tuple(q+d*r*L));o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(sol.m);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
def solder():m=Mat('sol');m.set(Base_Color=m.mix(m.noise(300,4),(.62,.61,.58),(.30,.29,.27)),Metallic=1.,Roughness=.34,Normal=m.bump(m.noise(500,3),.5,.0006));return m
def cable(P,mat,w=.0055,h=.0028,name='cab'):
    """flat house cable: two round edges joined, as a scaled round tube would twist"""
    P=[Vector(p) for p in P];up=Vector((0,0,1));o=[]
    for k in(-1,-.33,.33,1):o.append(path(name,[tuple(p+up*(w-h)*k) for p in P],h*(1.0 if abs(k)==1 else 1.05),mat,24))
    return o
def osb():
    m=Mat('osb');q=lambda o,sc,rt:(lambda n:(m.l.new(m.vor(1.,'Color','F1',m.co(sc,rt)),n.inputs[0]),n.outputs[0])[1])(m.n.new('ShaderNodeSeparateColor'));k=m.math('MULTIPLY',m.math('ADD',q(0,(18,30,95),(0,.35,0)),q(1,(70,30,22),(0,-.5,0))),.5);gr=m.noise(1,5,.7,0,m.co((700,700,30),(0,.35,0)));dt=m.ramp(m.noise(5,6,.65),[(.3,.72),(.7,1.06)])
    c=m.ramp(k,[(.10,(.32,.205,.112)),(.5,(.38,.25,.14)),(.90,(.44,.305,.178))]);c=m.mix(1,c,m.ramp(gr,[(.3,.78),(.7,1.08)]),'MULTIPLY');m.set(Base_Color=m.mix(1,c,dt,'MULTIPLY'),Roughness=.66,Normal=m.bump(m.math('ADD',k,m.math('MULTIPLY',gr,.4)),.45,.0012));return m
def pine():
    m=wood(1);return m
def jag(x0,x1,z0,z1,amp,seed,step=.012,rnd=.03):
    """a hand-cut hole: wobbly saw line, broken corners"""
    q=np.random.default_rng(seed);P=[];w=x1-x0;h=z1-z0;base=rrect(w,h,rnd,6);base=[(a+(x0+x1)/2,b+(z0+z1)/2) for a,b in base];n=len(base);D=[]
    for i in range(n):
        a,b=np.array(base[i]),np.array(base[(i+1)%n]);L=np.hypot(*(b-a));k=max(1,int(L/step))
        for j in range(k):D.append(a+(b-a)*j/k)
    D=np.array(D);e=np.cumsum(q.normal(0,1,len(D)));e-=np.linspace(e[0],e[-1],len(e));e/=np.abs(e).max()+1e-6;c=D.mean(0);v=D-c;v/=np.hypot(*v.T)[:,None];D=D+v*(amp*(.7*e+.45*q.normal(0,1,len(D)))[:,None]);return [tuple(p) for p in D]
def wall():
    world('interior',.55,.22,0,(.90,.95,1.));X0,X1,Z0,Z1=-.185,.205,-.40,.40
    gy=Mat('gyp');gy.set(Base_Color=gy.mix(gy.noise(90,6,.7),(.80,.79,.76),(.58,.56,.52)),Roughness=.92,Normal=gy.bump(gy.noise(260,6,.75),.9,.003));pt=Mat('paint');pt.set(Base_Color=pt.mix(1,(.040,.135,.140),pt.ramp(pt.noise(7,5),[(.3,.86),(.7,1.08)]),'MULTIPLY'),Roughness=pt.ramp(pt.noise(25,5),[(.3,.42),(.7,.56)]),Normal=pt.bump(pt.noise(420,4,.6),.30,.0008));kp=plain('kraft',(.40,.36,.30),.8)
    out=[(-1.6,-2),(1.6,-2),(1.6,2),(-1.6,2)];rt=(rad(90),0,0);curve2d('gyp',[out,jag(X0,X1,Z0,Z1,.0035,3)],.0060,.0,gy,(0,.0075,0),rt);curve2d('kr',[out,jag(X0-.003,X1+.003,Z0-.003,Z1+.003,.0030,5)],.0003,.0,kp,(0,.0009,0),rt);curve2d('pt',[out,jag(X0-.007,X1+.006,Z0-.007,Z1+.006,.0042,8)],.0002,.0,pt,(0,.0003,0),rt)
    pn=pine();st=lambda x,w=.038:rbox('stud',(3.,.089,w),.0025,pn,4,(x,.0585,0),(0,rad(90),0));st(-.222);st(.236);rbox('osb',(1.6,.012,3.),.001,osb(),2,(0,.112,0))
    a,b,sol=copper(.30,30),copper(.62,30),solder();r=.0111
    path('p1',line3((-.105,.052,-1.2),(-.105,.052,1.2),12),r,a,40);path('p2l',line3((.000,.050,-1.2),(.000,.050,.030),10),r,b,40);elbow((.000,.050,.055),(0,0,-1),(1,0,0),r,copper(.15,40),sol);path('p2h',line3((.020,.050,.055),(.60,.050,.055),8),r,b,40)
    for z in(.215,-.205):path('t',line3((-.105,.052,z-.026),(-.105,.052,z+.026)),r*1.17,copper(.18,40),40);sock((-.105,.052,z),(0,0,1),r,copper(.18,40),sol,2.4);sock((-.105,.052,z),(0,0,-1),r,copper(.18,40),sol,2.4)
    path('t2',line3((-.105,.052,-.205),(-.30,.052,-.205)),r,a,40);sock((-.105,.052,-.205),(-1,0,0),r,copper(.18,40),sol,2.6)
    for z in(.10,-.30):o=rbox('strap',(.050,.0016,.013),.0006,copper(.7,60),3,(-.105,.0385,z))
    ye=plain('ye',(.72,.45,.050),.40);wh=plain('wh',(.72,.71,.67),.42);cable([(-.40,.075,.150),(-.20,.076,.150),(-.10,.080,.137),(.02,.082,.128),(.14,.078,.142),(.22,.076,.152),(.40,.076,.152)],ye);cable([(-.40,.074,.262),(-.20,.074,.262),(-.08,.078,.246),(.06,.080,.243),(.16,.076,.256),(.22,.075,.264),(.4,.075,.264)],wh)
    for x,z in((-.2025,.150),(.2165,.152),(-.2025,.262),(.2165,.264),(.2165,.055)):o=revolve('hole',[(0,0),(.0165,0)],plain('hl',(.030,.018,.010),.9),40);o.rotation_euler=(0,rad(90 if x<0 else -90),0);o.location=(x+(.0006 if x<0 else -.0006),.075 if z>.1 else .050,z)
    # a blue box with stripped wires
    bl=abs_plastic((.030,.105,.30),.36);bx,bz=.184,-.185;rbox('tab',(.004,.022,.030),.0008,bl,3,(bx+.0325,.030,bz+.030))
    for s,l in(((.004,.060,.100),(bx-.030,.040,bz)),((.004,.060,.100),(bx+.030,.040,bz)),((.060,.060,.004),(bx,.040,bz+.050)),((.060,.060,.004),(bx,.040,bz-.050)),((.060,.004,.100),(bx,.070,bz))):rbox('box',s,.0012,bl,4,l)
    cable([(bx-.010,.068,1.2),(bx-.013,.068,.34),(bx-.009,.068,.16),(bx-.013,.068,.045),(bx-.012,.064,-.06),(bx-.012,.058,bz+.050),(bx-.012,.055,bz+.030)],ye);cu=copper(.12,60,.15);bk=plain('bk',(.018,.018,.019),.35)
    for k,(mt,dx,dz,ex) in enumerate(((bk,-.022,.000,.018),(wh,.006,-.018,.022),(cu,-.006,-.030,.0))):
        P=[(bx-.012+.003*(k-1),.055,bz+.032),(bx-.012+dx*.3,.040,bz+.012),(bx-.006+dx,.012,bz-.004+dz*.6),(bx-.004+dx*1.2,-.012,bz-.018+dz),(bx+.002+dx*1.4,-.020,bz-.036+dz)];path('w',P,.0016 if k<2 else .00102,mt,20)
        if ex:e=Vector(P[-1]);d=(e-Vector(P[-2])).normalized();path('we',[tuple(e-d*.002),tuple(e+d*ex*.5),tuple(e+d*ex+Vector((.002,0,0)))],.00102,cu,20)
    crumbs(260,((X0,X1),(.002,.10)),gy,Z0+.001,(.0003,.0022),4)
    area((-.55,-.95,.75),(0,.05,.05),(.35,.35),15,WRM);area((.75,-.7,.1),(.05,.05,-.05),(.25,.7),6.5,WIN);area((.02,.02,-.39),(0,.06,.1),(.25,.05),.40,WRM);PTS.update(pipe=(-.105,.041,.02),cable=(bx-.012,.064,-.045),elbow=(.005,.040,.050),wire=(bx-.01,-.02,bz-.045))
def shot_A():
    """inside the wall"""
    wall();camera((.115,-.665,.075),(.008,.045,.005),34,4.0,(-.01,.040,.03),-1.5)
def shot_W():
    """the same wall before it is opened: paint and a light switch"""
    world('interior',.55,.22,0,(.90,.95,1.));pt=Mat('paint');pt.set(Base_Color=pt.mix(1,(.040,.135,.140),pt.ramp(pt.noise(7,5),[(.3,.86),(.7,1.08)]),'MULTIPLY'),Roughness=pt.ramp(pt.noise(25,5),[(.3,.42),(.7,.56)]),Normal=pt.bump(pt.noise(420,4,.6),.30,.0008));rbox('wall',(4,.02,4),.001,pt,2,(0,.01,0));wp=plain('sw',(.70,.69,.65),.30);rbox('plate',(.074,.006,.118),.0028,wp,6,(.105,-.003,-.165));rbox('rock',(.034,.006,.068),.0020,wp,5,(.105,-.0065,-.165),(rad(3),0,0))
    for z in(.048,-.048):o=revolve('scr',[(0,.0012),(.0020,.0011),(.0030,.0004),(.0032,0)],steel(0),40);o.rotation_euler=(rad(90),0,0);o.location=(.105,-.0062,-.165+z)
    area((-.55,-.95,.75),(0,.05,.05),(.35,.35),15,WRM);area((.75,-.7,.1),(.05,.05,-.05),(.25,.7),6.5,WIN);camera((.115,-.665,.075),(.008,.045,.005),34,4.0,(-.01,.0,.03),-1.5)
def shot_I():
    """the same wall, close to the box with the wires"""
    wall();camera((.010,-.345,-.060),(.128,.030,-.142),40,2.2,(.172,-.004,-.200),2.0)
# ---------------- stripped strands
def strands(o,d,R0,n,Lb,mt,ins,seed,flare=.35,tw=5.):
    """one cable: black insulation, then a bundle of twisted strands that opens towards the cut end"""
    q=random.Random(seed);o=Vector(o);d=Vector(d).normalized();a=d.orthogonal().normalized();b=d.cross(a);rs=R0/(1+2*n)*.985;path('ins',[tuple(o-d*k) for k in(.30,.20,.10,.05,.0)],R0*1.32,ins,48);rim=path('rim',[tuple(o-d*.0008),tuple(o+d*.0003)],R0*1.34,ins,48)
    for l in range(n+1):
        for i in range(max(1,6*l)):
            th0=2*math.pi*i/max(1,6*l);jx,jy=q.gauss(0,1),q.gauss(0,1);L=Lb*(1+q.uniform(-.05,.05));P=[]
            for k in range(11):
                s=k/10*L;f=1+flare*(s/Lb)**2.2*3.2;th=th0+tw*s/Lb*.55;rr=2*rs*l*f+rs*.0;P.append(tuple(o+d*(s-.004)+(a*math.cos(th)+b*math.sin(th))*rr+(a*jx+b*jy)*rs*1.3*(s/Lb)**2))
            tube('s',P,rs,mt,12)
def shot_B():
    """cut cable ends, macro"""
    world('interior',.40,.30,0,(.92,.96,1.));slab(wood(2),y0=-1,y1=1.2);ins=rubber((.016,.016,.018),.42);cu=[copper(.05,90,.15),copper(.22,90,.17),copper(.0,90,.14)]
    strands((.012,.030,.0125),(-.42,-1,.10),.0085,3,.046,cu[0],ins,2,.30);strands((-.030,.050,.0118),(-.10,-1,.04),.0078,3,.040,cu[1],ins,5,.22);strands((.052,.055,.0118),(-.62,-1,.05),.0078,3,.042,cu[2],ins,9,.26);strands((-.012,.085,.0330),(-.25,-1,-.16),.0085,3,.042,cu[0],ins,12,.25);R=random.Random(4)
    for k in range(26):
        x,y,a=R.uniform(-.09,.09),R.uniform(-.075,.02),R.uniform(0,6.28);L=R.uniform(.004,.016);path('clip',[(x,y,.0006),(x+L*.5*math.cos(a),y+L*.5*math.sin(a),.0006+R.uniform(0,.002)),(x+L*math.cos(a+.3),y+L*math.sin(a+.3),.0006)],.00055,cu[k%3],10)
    crumbs(140,((-.12,.12),(-.10,.12)),dust(),0,(.00010,.0004),7);area((-.40,.20,.36),(0,0,.01),(.25,.4),4.6,WIN);area((.35,-.30,.20),(0,0,.01),(.16,.2),1.6,WRM);area((0,.6,.3),(0,0,.01),(.5,.2),3,WRM);camera((.020,-.205,.088),(-.004,.018,.014),62,4.6,(-.010,-.012,.017),-3);bokeh(26,(1.0,1.9),(-.3,.3),(.05,.5),4,[(1,.72,.40),(1,.62,.30),(.5,.9,.9)],(3,9),(.010,.020));PTS.update(cut=(-.008,-.014,.017))
# ---------------- tube ends
def shot_D():
    """a bundle of tube ends"""
    world('interior',.52,.42,0,(.92,.96,1.));R=random.Random(3);mats=[copper(a,36,.16) for a in(.05,.22,.40,.60,.30)];r=.0143;t=.0012;dz=2*r*math.sqrt(3)/2
    for j in range(-9,10):
        for i in range(-6,7):
            x=(i+(.5 if j%2 else 0))*2*r;z=j*dz;y=R.uniform(-.006,.006)+(R.uniform(-.020,-.010) if R.random()<.16 else 0);p=[(r,.0006),(r-.0002,.0002),(r-.0005,0),(r-t+.0003,0),(r-t,.0004),(r-t,.40),(r,.40)];o=revolve('tb',p,R.choice(mats),72,None,True);o.rotation_euler=(rad(-90),0,R.uniform(0,.004));o.location=(x+R.uniform(-.0002,.0002),y,z)
    bk=rbox('back',(.8,.01,.8),.001,plain('bk',(.02,.015,.012),.8),2,(0,.41,0));area((-.35,-.55,.40),(0,0,0),(.2,.4),6,WRM);area((.45,-.40,-.05),(0,0,0),(.12,.5),3.4,WIN);area((0,-.2,.6),(0,0,0),(.6,.1),3,WIN);camera((.135,-.315,.060),(.006,.0,-.004),50,3.4,(.0,-.004,.0),5);PTS.update(tube=(.0,-.004,.0))
# ---------------- refined copper plates
def plates(n,x,y,z,mt,seed,S=.94,T=.0125,hi=False):
    q=np.random.default_rng(seed)
    for k in range(n):
        a=q.normal(0,.006);dx,dy=q.normal(0,.006,2);ph=q.uniform(0,6,6);N=(150 if hi and k>=n-3 else 60)
        def fn(u,v):
            X=(u-.5);Y=(v-.5);ed=np.maximum(np.abs(X),np.abs(Y))*2;w=.0035*np.sin(Y*38+ph[0])+.0025*np.sin(Y*97+ph[1]);w2=.0035*np.sin(X*41+ph[2])+.0025*np.sin(X*103+ph[3]);X=X*S+np.sign(X)*w*(ed**8);Y=Y*S+np.sign(Y)*w2*(ed**8);Z=.0016*np.sin(X*9+ph[4])*np.sin(Y*7+ph[5])+.0022*ed**10;return np.stack([x+dx+X*math.cos(a)-Y*math.sin(a),y+dy+X*math.sin(a)+Y*math.cos(a),z+T*(k+1)+Z],1)
        o=sheet(mt[k%len(mt)],fn,N,N,T*.93)
    return z+n*T
def cath(age=.4,green=0.):
    m=copper(age,5.,.24,green,.0,300);nd=m.vor(120,'Distance','SMOOTH_F1');n2=m.noise(75,7,.7,.4);h=m.math('ADD',m.math('MULTIPLY',nd,-.8),n2);m.set(Normal=m.bump(h,.75,.0032,m.bump(m.noise(700,4,.7),.35,.0006)));return m
def bands(x,y,z0,z1,S=.94):
    st=steel(0,(.42,.42,.43),.30)
    for o in(-.22,.22):rbox('bd',(.022,S+.038,.0012),.0004,st,2,(x+o,y,z1+.004));[rbox('bv',(.022,.0012,z1-z0+.004),.0004,st,2,(x+o,y+s*(S/2+.019),(z0+z1)/2+.002)) for s in(-1,1)];rbox('seal',(.030,.040,.004),.001,st,3,(x+o,y-S*.28,z1+.006))
def hall(rows,seed=2,cool=1.):
    fl=Mat('fl');fl.set(Base_Color=fl.mix(1,(.20,.195,.185),fl.ramp(fl.noise(2.2,7,.66),[(.3,.62),(.7,1.12)]),'MULTIPLY'),Roughness=fl.ramp(fl.noise(1.6,6,.6),[(.35,.16),(.65,.46)]),Normal=fl.bump(fl.noise(60,6,.7),.18,.002));rbox('fl',(30,40,.05),.002,fl,2,(0,12,-.025));w=plain('w',(.24,.27,.28),.7,3);rbox('wl',(30,.2,9),.01,w,2,(0,17,4.5));[rbox('ws',(.2,40,9),.01,w,2,(s*7.,12,4.5)) for s in(-1,1)];rbox('ce',(30,40,.2),.01,plain('c',(.10,.11,.115),.8,3),2,(0,12,6.6))
    for y in range(2,16,3):
        rbox('bm',(14,.18,.35),.01,plain('bm',(.12,.13,.135),.6),2,(0,y,6.2))
        for x in(-3.6,0,3.6):rbox('lp',(.35,1.3,.06),.01,glow((1,.93,.80),16),2,(x,y+1.2,5.9))
    for x in(-6.8,6.8):
        for y in range(3,17,4):rbox('co',(.25,.25,6.5),.01,plain('co',(.42,.30,.06),.5),2,(x*.98,y,3.2))
def pallet(x,y):w=wood(1);[rbox('pl',(.98,.10,.022),.003,w,3,(x,y+o,.095)) for o in(-.44,-.22,0,.22,.44)];[rbox('pb',(.09,.98,.080),.003,w,3,(x+o,y,.042)) for o in(-.42,0,.42)]
def shot_C():
    """refined copper plates, close"""
    world('interior',.52,.35,0,(.92,.96,1.));hall(1);mt=[cath(.25),cath(.50),cath(.38)];z=plates(30,0,0,.106,mt,3,hi=True);pallet(0,0);bands(0,0,.106,z);R=random.Random(6)
    for i,(x,y) in enumerate(((1.35,.1),(-1.35,.25),(0,1.6),(1.4,1.75),(-1.4,1.8),(.1,3.2),(1.5,3.3),(-1.3,3.4))):n=R.randint(24,34);pallet(x,y);bands(x,y,.106,plates(n,x,y,.106,mt[i%3:i%3+1],20+i))
    area((-1.7,-1.6,1.9),(0,0,.4),(.8,1.2),95,WIN);area((1.8,-1.2,1.2),(0,0,.4),(.5,.9),42,WRM);camera((.98,-1.28,.88),(.10,-.06,.385),40,4.,(.28,-.47,.44),-2);PTS.update(plate=(.18,-.47,.40),top=(.0,-.1,z))
def shot_M():
    """the corner of the stack, close"""
    shot_C();o=bpy.context.scene.camera;bpy.data.objects.remove(o);camera((.90,-1.02,.60),(.36,-.42,.385),50,5.,(.46,-.48,.41),3);PTS.clear();PTS.update(plate=(.40,-.475,.40))
def shot_N():
    """the bench from the other side, close"""
    shot_E();o=bpy.context.scene.camera;bpy.data.objects.remove(o);camera((-.105,-.170,.098),(-.006,.004,.012),56,3.8,(-.018,-.006,.018),3)
def shot_G():
    """a warehouse full of it: four built stacks, the rest are copies that share the same meshes"""
    world('interior',.52,.35,0,(.92,.96,1.));hall(1);dw=wood(1);mt=[cath(.25),cath(.50),cath(.38)];R=random.Random(9);A=bpy.context.collection;V=[]
    for v in range(4):
        n0=set(A.objects);z=plates(23,0,0,0,mt[v%3:v%3+1],50+v);bands(0,0,0,z);V.append([o for o in A.objects if o not in n0])
    n0=set(A.objects);pallet(0,0);V.append([o for o in A.objects if o not in n0]);n0=set(A.objects);[rbox('ds',(.09,.95,.07),.003,dw,3,(o,0,-.037)) for o in(-.35,0,.35)];V.append([o for o in A.objects if o not in n0]);bpy.context.view_layer.update()
    BM=[[(o,o.matrix_world.copy()) for o in g] for g in V]
    def put_(v,x,y,h,rz):
        M=Matrix.Translation((x,y,h))@Matrix.Rotation(rz,4,'Z')
        for o,m in BM[v]:c=o.copy();A.objects.link(c);c.matrix_world=M@m
    for i in range(7):
        for j,x in enumerate((-2.55,-1.35,1.35,2.55)):
            y=.2+i*1.35;h=.106;put_(4,x,y,0,0)
            for l in range(2 if (i*3+j)%4 else 3):
                if l:put_(5,x,y,h,0)
                put_((i+j+l)%4,x+R.uniform(-.03,.03),y+R.uniform(-.02,.02),h,R.choice((0,math.pi))+R.uniform(-.02,.02));h+=z+.080
    for g in V:
        for o in g:o.location.z-=50
    area((-.3,-1.8,2.6),(0,2,.4),(1.2,1.2),190,WIN);area((.4,5,4.5),(0,5,0),(1.5,4),260,(1,.90,.74));camera((-.12,-1.30,1.20),(-.62,1.6,.60),28,4.5,(-.88,.35,.70),1.5);PTS.update(row=(-.88,.3,.72))
def shot_H():
    """the plates outside, in the snow"""
    world('forest',.50,.60,2,(.80,.92,1.),.40);sn=Mat('snow');sn.set(Base_Color=(.82,.87,.93),Roughness=.55,Normal=sn.bump(sn.noise(700,5,.7),.7,.0016,sn.bump(sn.noise(45,8,.72),.75,.012)));sn.p.inputs['Subsurface Weight'].default_value=.25;sn.p.inputs['Subsurface Radius'].default_value=(.02,.03,.04);sn.p.inputs['Subsurface Scale'].default_value=1.
    mt=[cath(.45,.35),cath(.62,.15),cath(.35,.25)];z=plates(26,0,0,.106,mt,4,hi=True);pallet(0,0);bands(0,0,.106,z);z2=plates(22,1.3,.7,.106,mt[1:2],8);pallet(1.3,.7);z3=plates(24,-1.35,.9,.106,mt[:1],9);pallet(-1.35,.9)
    def cap(x0,y0,zt,s):
        q=np.random.default_rng(s).uniform(0,6,4)
        def f(u,v):X=(u-.5)*2;Y=(v-.5)*2;e=np.maximum(np.abs(X),np.abs(Y));k=np.sqrt(np.clip(1-e**7,0,1));return np.stack([x0+X*(.486+.010*np.sin(Y*9+q[0])+.006*np.sin(Y*31)),y0+Y*(.486+.010*np.sin(X*8+q[1])+.006*np.sin(X*27)),zt+.010+(.060+.012*np.sin(X*4+q[2])*np.sin(Y*3+q[3])+.004*np.sin(X*17+Y*11))*k-.012*e**9],1)
        grid('cap',f,220,220,sn)
    cap(0,0,z,1);cap(1.3,.7,z2,2);cap(-1.35,.9,z3,3);grid('ground',lambda u,v:np.stack([(u-.5)*40,-3+v*32,.02+.05*np.sin(u*60)+.05*np.sin(v*40+u*20)+.02*np.sin(u*170+v*90)],1),260,200,sn);area((-1.8,-1.4,2.),(0,0,.4),(1.,1.4),90,(.84,.93,1.));area((1.8,-.9,.9),(0,0,.35),(.4,.6),40,(1,.70,.42));camera((-.92,-1.38,.88),(-.04,-.05,.36),40,3.6,(-.25,-.47,.38),2);bokeh(40,(8,13),(-.45,.45),(-.02,.25),6,[(1,.72,.42),(1,.62,.30)],(8,22),(.05,.085));PTS.update(plate=(-.15,-.47,.34),snow=(0,-.3,z+.05))
# ---------------- fittings on a bench
def shot_E():
    """pipe, elbow, tee and a tape measure on a bench"""
    world('interior',.60,.34,0,(.94,.97,1.));slab(wood(1),y0=-1,y1=1.2);sol=solder();r=.0111
    def free(p,d0,d1,mt):
        R=r*1.9;elbow(p,d0,d1,r,mt,mt,R)
        for d in(Vector(d0),Vector(d1)):q=revolve('open',[(r*1.17,0),(r*1.17,r*.95),(r*1.14,r*1.0),(r*1.05,r*1.0),(r*1.03,r*.95),(r*1.03,0)],mt,72);q.rotation_euler=d.to_track_quat('Z','Y').to_euler();q.location=tuple(Vector(p)+d*(R+r*1.30))
    c=copper(.10,40);z=r*1.17+.0003;free((-.030,.010,z),(1,0,0),(0,1,0),c);free((.045,-.030,z),(-.6,.8,0),(-.8,-.6,0),copper(.35,40));o=copper(.45,30)
    def hollow(a,ln,rz,mt,zz=r):q=revolve('hp',[(r,.0006),(r-.0002,.0002),(r-.0005,0),(r-.0011,0),(r-.0013,.0004),(r-.0013,ln),(r,ln)],mt,80,None,True);q.rotation_euler=(rad(90),0,rz);q.location=(a[0],a[1],zz)
    hollow((.030,.085,0),.0,0,o) if 0 else None;hollow((-.075,-.035,0),.50,rad(180-14),o);hollow((-.108,-.010,0),.55,rad(180-12),copper(.22,30));hollow((-.090,.000,0),.50,rad(180-13),copper(.6,30),r+.0195)
    # tape measure blade, plain marks, no words
    tp=Mat('tape');s=tp.n.new('ShaderNodeSeparateXYZ');tp.l.new(tp.tc.outputs['Object'],s.inputs[0]);fr=tp.math('FRACT',tp.math('MULTIPLY',s.outputs[0],100.));f5=tp.math('FRACT',tp.math('MULTIPLY',s.outputs[0],20.));k1=tp.math('MULTIPLY',tp.math('LESS_THAN',fr,.09),tp.math('GREATER_THAN',s.outputs[1],.004));k2=tp.math('LESS_THAN',f5,.022);tp.set(Base_Color=tp.mix(tp.math('MAXIMUM',k1,k2),tp.mix(1,(.80,.58,.06),tp.ramp(tp.noise(60,6,.7),[(.3,.82),(.7,1.05)]),'MULTIPLY'),(.03,.025,.02)),Roughness=.32)
    b=grid('blade',lambda u,v:np.stack([(u-.5)*.36,(v-.5)*.0250,.0022+.0024*((v-.5)*2)**2+.0006*np.sin(u*9)],1),200,24,tp);b.rotation_euler=(0,0,rad(24));b.location=(.040,-.082,.0003);so=b.modifiers.new('s','SOLIDIFY');so.thickness=.0003
    pc=rbox('pc',(.0072,.150,.0072),.0014,plain('pcl',(.42,.060,.040),.35),4,(.098,.055,.0038),(0,0,rad(-32)));crumbs(220,((-.16,.16),(-.14,.18)),copper(.1,90),0,(.00012,.0007),3);crumbs(160,((-.16,.16),(-.14,.18)),dust(),0,(.00012,.0006),5)
    area((-.60,.35,.55),(0,0,.01),(.45,.6),10,WIN);area((.5,-.45,.28),(0,0,.01),(.25,.3),2.2,WRM);area((.1,.9,.45),(0,0,0),(.8,.3),6,WIN);camera((.060,-.300,.205),(-.004,.006,.006),50,3.6,(-.004,-.006,.018),-3);bokeh(24,(1.4,2.4),(-.3,.3),(.15,.5),9,[(1,.75,.45),(1,.85,.65)],(3,8),(.012,.022));PTS.update(elbow=(-.022,.014,z+.012),pipe=(-.10,.05,.03))
# ---------------- spools of bare wire
def spool(x,y,z,R0,R1,W,mt,fm,seed,rz=0.,wr=.0011):
    """standing spool, axis along X: flanges, one visible layer of tight turns, one loose end"""
    q=random.Random(seed);e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.location=(x,y,z+R1);e.rotation_euler=(0,0,rz);n=int(W/(2*wr));P=[]
    for i in range(n):
        for a in range(8):th=math.pi*a/7;P.append((R0+wr*math.sin(th)+.0004*math.sin(i*.31+seed),-W/2+(i+.5-.5*math.cos(th))*W/n))
    o=revolve('wd',P,mt,220,lambda a,zz,r:r*(1+.0016*math.sin(2*a+zz*90)));o.rotation_euler=(0,rad(90),0);o.parent=e
    for s in(-1,1):
        f=revolve('fl',[(.012,0),(R1-.003,0),(R1,.0015),(R1,.0055),(R1-.003,.007),(.012,.007)],fm,160,None,True);f.rotation_euler=(0,rad(90),0);f.location=(s*W/2-(.007 if s<0 else 0),0,0);f.parent=e
    for k in range(3):
        a0=q.uniform(-2.2,-.9);u0=q.uniform(-.3,.3)*W;t=path('lw',[(u0+W*.10*j/14+.0006*math.sin(j),(R0+wr*2.7)*math.cos(a0+j*.13),(R0+wr*2.7)*math.sin(a0+j*.13)+0) for j in range(15)],wr*.98,mt,12);t.parent=e
    return e
def shot_F():
    """spools of bare copper wire on a shelf"""
    world('interior',.44,.34,0,(.92,.96,1.));sh=steel(0,(.40,.42,.44),.36);rbox('sf',(2.4,.6,.02),.003,wood(2),4,(0,.10,-.01));fm=abs_plastic((.020,.075,.085),.34);f2=abs_plastic((.025,.025,.027),.34);cu=[copper(.05,60,.15),copper(.25,60,.17),copper(.0,60,.14)]
    X=0.
    for i,x in enumerate((-.255,-.128,0,.128,.256)):spool(x+.004*math.sin(i*3),.012*math.sin(i*2.2),0,.066-.006*(i%2),.082,.098,cu[i%3],fm if i%2==0 else f2,i,.02*math.sin(i*5))
    for i,x in enumerate((-.32,-.19,-.06,.07,.20,.33)):spool(x,.235,0,.064,.082,.098,cu[(i+1)%3],f2 if i%2 else fm,10+i,.0)
    for i,x in enumerate((-.19,-.062,.066,.194)):spool(x,.11+.01*math.sin(i),.158,.060,.078,.098,cu[(i+2)%3],fm if i%2 else f2,30+i,.03*math.sin(i*4))
    rbox('bk',(2.4,.02,1.4),.003,plain('bk',(.10,.11,.11),.7,6),2,(0,.42,.5));area((-.60,-.55,.62),(0,0,.09),(.35,.45),14,WIN);area((.65,-.45,.25),(0,0,.09),(.2,.5),6,WRM);area((0,.1,1.0),(0,0,.1),(1.,.2),7,WRM);camera((.215,-.480,.225),(.015,.020,.112),46,3.6,(.0,-.068,.095),-2);PTS.update(wire=(.0,-.062,.105))
EXP=dict(M=.30,N=.05,A=.30,W=.35,I=.45,B=.25,D=.15,C=.25,G=.35,H=-.12,E=.05,F=.25)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP[s]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
