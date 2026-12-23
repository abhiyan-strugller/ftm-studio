"""The refund machine: a brass-and-enamel cabinet in the snow. Big red button = you cancel. Snow globe airport = the airline cancels.
Everything moves as a pure function of time, so any frame can be rendered on its own."""
import bpy,math,random,bisect
from mathutils import Vector
from kit import *
rng=random.Random(23)
def ss(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def lerp(a,b,x):return a+(b-a)*x
def slam(a,b,t):   # accelerates, hits, tiny bounce
    if t<=a:return 0
    x=(t-a)/(b-a)
    if x<1:return x**2.4
    y=(t-b)/.16
    return 1-.05*math.exp(-3*y)*abs(math.sin(math.pi*y)) if y<3 else 1
O={}   # named moving objects
G=(1.0,.70,6.15)          # airport floor inside the globe
BT=(-.95,.70,5.62)        # button base
def build():
    reset();M={}
    M['navy']=mat('navy',(.012,.035,.14),0,.30,coat=.5)
    M['teal']=mat('teal',(.012,.15,.19),0,.40)
    M['teal2']=mat('teal2',(.02,.21,.25),0,.38)
    M['cream']=mat('cream',(.80,.72,.55),0,.4)
    M['brass']=mat('brass',(.93,.58,.18),1,.24)
    M['gold']=mat('gold',(1,.67,.17),1,.17)
    M['steel']=mat('steel',(.60,.65,.72),1,.30)
    M['dark']=mat('dark',(.03,.035,.05),.6,.4)
    M['red']=mat('red',(.85,.012,.018),0,.16,emit=(1,.02,.02),es=.35,coat=1)
    M['redm']=mat('redm',(.62,.012,.016),0,.35,coat=.25)
    M['blue']=mat('blue',(.02,.16,.66),0,.35,coat=.25)
    M['yel']=mat('yel',(1,.62,.03),0,.3,coat=.5)
    M['snow']=mat('snow',(.86,.91,1),0,.85,bump=.25,scale=16)
    M['white']=mat('white',(.86,.88,.92),0,.25,coat=.4)
    M['orange']=mat('orange',(1,.30,.03),0,.3,coat=.4)
    M['ink']=mat('ink',(.015,.02,.04),0,.5)
    M['pine']=mat('pine',(.02,.10,.08),0,.8)
    M['seat']=mat('seat',(.02,.13,.42),0,.6)
    M['gl']=glass('gl',(.94,.98,1),.98,.03,1.4,.45);M['pipe']=glass('pipe',(.90,.97,1),.96,.04,1.38,.8);M['globe']=glass('globe',(.96,.98,1),.985,.02,1.33,.75)
    M['warm']=emis('warm',(1,.60,.24),1.5);M['cool']=emis('cool',(.40,.70,1),1.6)
    M['lg']=emis('lg',(.04,.86,.26),1.0);M['lr']=emis('lr',(1,.045,.03),1.05);M['la']=emis('la',(1,.47,.04),1.1)
    M['wtxt']=mat('wtxt',(.95,.96,1),0,.4,emit=(1,1,1),es=.35);M['wem']=emis('wem',(1,1,1),1.6)
    M['credit']=mat('credit',(1,1,1),0,.22,coat=.7,tex='credit.png',texemit=.35);M['bank']=mat('bank',(1,1,1),0,.25,coat=.6,tex='bank.png',texemit=.35)
    M['flake']=emis('flake',(.9,.95,1),1.1)
    # ---------- outside ----------
    O['back']=card('back',46,46,emtex('back','back.png',1.0),'OUT',(0,17,15.4),th=.01,rad=.01)
    import bmesh
    from mathutils import noise
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=70,y_segments=70,size=20)
    for v in bm.verts:
        r=math.hypot(v.co.x,v.co.y-1);v.co.z=.5*noise.noise(v.co*.22)*min(1,max(0,(r-3)/5))+.05*noise.noise(v.co*1.1)
    mesh('ground',bm,M['snow'],'OUT',(0,0,0),ang=80)
    for x,y,s in((-4.6,6,1.2),(-3.3,8.5,1.6),(4.4,6.4,1.35),(6.2,8.6,1.8),(-7,9.5,1.9),(3.2,10.5,1.5),(-5.8,4.2,.9),(6.4,4.6,1.0)):
        e=empty('tree','OUT',(x,y,0))
        for k in range(4):
            z=.5+k*.62;r=1.0-k*.22
            lathe('tr',[(0,z+.95),(.10*r,z+.8),(r,z),(r*.8,z-.05),(0,z)],M['pine'],'OUT',parent=e,seg=18);lathe('ts',[(0,z+.98),(.13*r,z+.80),(r*.72,z+.30),(r*.60,z+.32),(0,z+.8)],M['snow'],'OUT',parent=e,seg=18)
        e.scale=(s,s,s)
    area('key',(-5,-7,11),(0,.7,4.5),4,760,(1,.78,.56),'LO');area('rim',(5,6,10),(0,.7,5.6),4,720,(.42,.60,1),'LO');area('frl',(3,-9,5),(0,0,3.6),5,200,(.72,.84,1),'LO')
    # ---------- cabinet ----------
    for s in(-1,1):
        box('side',(.16,1.6,5.6),(s*2.0,.72,2.8),M['navy'],'CAB',.04)
        box('trim',(.09,.09,5.3),(s*1.90,-.07,2.8),M['brass'],'CAB',.03);box('strip',(.035,.03,4.7),(s*1.83,-.02,2.8),M['warm'],'CAB',0)
    box('deck',(4.3,1.8,.18),(0,.72,5.62),M['navy'],'CAB',.05);box('base',(4.4,1.9,.42),(0,.72,.12),M['navy'],'CAB',.06)
    box('trt',(3.9,.09,.09),(0,-.07,5.44),M['brass'],'CAB',.03);box('trb',(3.9,.09,.09),(0,-.07,.40),M['brass'],'CAB',.03);box('floor',(3.9,1.5,.06),(0,.72,.36),M['dark'],'CAB',.01)
    for i in range(4):
        for j in range(5):box('pan',(.95,.05,1.0),(-1.455+i*.97,1.42,.90+j*1.02),M['teal'] if (i+j)%2 else M['teal2'],'CAB',.025)
    for i in range(5):
        for j in range(6):cyl('riv',.035,.04,(-1.94+i*.97,1.385,.39+j*1.02),M['brass'],'CAB',(R(90),0,0),.012,seg=12)
    box('sign',(2.5,.07,.44),(0,-.13,5.38),M['cream'],'CAB',.03);text('signt','REFUND MACHINE',.27,(0,-.18,5.38),M['ink'],'CAB',ext=.01)
    # ---------- button ----------
    e=empty('btn','TOP',BT);O['btn_root']=e
    lathe('collar',[(0,0),(.70,0),(.70,.05),(.62,.10),(.60,.22),(.56,.25),(.505,.25),(.50,.1),(0,.1)],M['brass'],'TOP',parent=e,seg=72)
    ring('cring',.545,.505,.03,(0,0,.262),M['steel'],'TOP',parent=e)
    p=empty('press','TOP',(0,0,0),e);O['press']=p
    lathe('cap',[(0,.05),(.49,.05),(.49,.30),(.478,.345),(.45,.375),(.41,.39),(.30,.397),(0,.40)],M['red'],'TOP',parent=p,seg=80)
    text('bt','CANCEL',.235,(0,.04,.402),M['wtxt'],'TOP',(0,0,0),.012,parent=p);text('bt2','MY TRIP',.135,(0,-.175,.402),M['wtxt'],'TOP',(0,0,0),.010,parent=p)
    for i in range(10):
        a=2*math.pi*(i+.5)/10;cyl('bolt',.030,.03,(.655*math.cos(a),.655*math.sin(a),.085),M['steel'],'TOP',parent=e,seg=6)
    h=empty('guard','TOP',(0,.70,.22),e);O['guard']=h;w,d,ht=1.26,1.32,.36
    import bmesh as B
    bm=B.new();B.ops.create_cube(bm,size=1);B.ops.scale(bm,vec=(w,d,ht),verts=bm.verts);bot=[f for f in bm.faces if f.normal.z<-.5];B.ops.delete(bm,geom=bot,context='FACES_ONLY');B.ops.bevel(bm,geom=[x for x in bm.edges if not x.is_boundary],offset=.06,segments=4,affect='EDGES',profile=.5)
    mesh('gcover',bm,M['gl'],'TOP',(0,-d/2,ht/2),parent=h)
    W,D=w/2,d
    tube('gf',[(-W,0,0),(-W,-D,0),(W,-D,0),(W,0,0),(-W,0,0)],.034,M['yel'],'TOP',h,6);tube('gf2',[(-W,-.02,ht),(-W,-D,ht),(W,-D,ht),(W,-.02,ht),(-W,-.02,ht)],.016,M['yel'],'TOP',h,4)
    for x in(-W,W):tube('gp',[(x,-D,0),(x,-D,ht)],.016,M['yel'],'TOP',h,4)
    cyl('hinge',.05,1.1,(0,0,0),M['steel'],'TOP',(0,R(90),0),.01,parent=h)
    box('gl_lab',(.62,.03,.17),(0,-D-.035,ht-.085),M['yel'],'TOP',.02,parent=h);text('gl_t','NOT YET',.125,(0,-D-.055,ht-.085),M['ink'],'TOP',ext=.006,parent=h)
    snowcap('dsnow',4.25,1.75,.15,(0,.72,5.70),M['snow'],'TOP',2,((BT[0],BT[1]-.72,.74),(G[0],G[1]-.72,.98)),130,60)
    # ---------- snow globe ----------
    g=empty('globe','TOP',(G[0],G[1],5.70));O['globe']=g
    lathe('gbase',[(0,0),(1.0,0),(1.0,.08),(.95,.12),(.90,.30),(.93,.34),(.93,.40),(.84,.44),(0,.44)],M['brass'],'TOP',parent=g,seg=80)
    ring('gband',.945,.90,.10,(0,0,.21),M['navy'],'TOP',parent=g)
    zc=.40+.47;r=.92;prof=[(r*math.sin(a),zc+r*math.cos(a)) for a in[R(k*4.5) for k in range(0,28)]]
    lathe('gshell',[(max(0,x),z) for x,z in prof],M['globe'],'TOP',parent=g,seg=96,ang=80)
    # ---------- airport in the globe ----------
    a=empty('air','GIN',G);O['air']=a
    lathe('agr',[(0,.0),(.60,.0),(.78,-.012),(.80,-.05)],M['snow'],'GIN',parent=a,seg=64)
    rw=box('rw',(1.34,.17,.006),(0,-.40,.004),M['dark'],'GIN',.001,parent=a);box('apr',(.98,.30,.004),(0,-.12,.003),mat('apron',(.13,.14,.18),0,.6),'GIN',.001,parent=a)
    for i in range(9):box('dash',(.07,.012,.003),(-.56+i*.14,-.40,.009),M['white'],'GIN',0,parent=a)
    for i in range(14):
        for y in(-.50,-.30):cyl('rl',.0075,.014,(-.62+i*.0955,y,.010),M['la'] if i%2 else M['cool'],'GIN',parent=a,seg=8)
    box('term',(.92,.20,.13),(0,.20,.065),M['white'],'GIN',.012,parent=a);box('roof',(.98,.25,.02),(0,.19,.138),M['navy'],'GIN',.008,parent=a)
    for i in range(12):box('win',(.058,.006,.075),(-.40+i*.0727,.098,.066),M['warm'],'GIN',0,parent=a)
    snowcap('rsn',.96,.23,.022,(0,.19,.148),M['snow'],'GIN',3,nx=40,ny=14,parent=a,over=.0)
    tw=empty('tw','GIN',(.52,.26,0),a);lathe('twr',[(0,0),(.055,0),(.036,.10),(.034,.36),(.06,.40),(.06,.41),(0,.41)],M['white'],'GIN',parent=tw,seg=24);lathe('cab',[(.058,.41),(.078,.475)],M['warm'],'GIN',parent=tw,seg=12);lathe('twt',[(0,.475),(.09,.475),(.085,.495),(.02,.52),(0,.52)],M['navy'],'GIN',parent=tw,seg=24);lathe('tws',[(0,.535),(.05,.52),(.083,.498),(0,.497)],M['snow'],'GIN',parent=tw,seg=24)
    cyl('ant',.004,.09,(0,0,.565),M['steel'],'GIN',parent=tw,seg=8);O['beac']=cyl('bea',.011,.02,(0,0,.615),M['lr'],'GIN',parent=tw,seg=10)
    # status board on the roof
    bd=empty('bd','GIN',(-.05,.13,.335),a);O['board']=bd
    box('bdb',(.47,.035,.36),(0,.02,0),M['ink'],'GIN',.012,parent=bd);ring_=[(-.24,0,-.185),(.24,0,-.185),(.24,0,.185),(-.24,0,.185),(-.24,0,-.185)];tube('bdf',ring_,.009,M['brass'],'GIN',bd,4)
    for x in(-.18,.18):cyl('bdl',.009,.10,(x,.03,-.20),M['steel'],'GIN',parent=bd,seg=10)
    text('bdh','DEPARTURES',.047,(-.215,-.004,.142),M['la'],'GIN',ext=.001,parent=bd,al='LEFT')
    O['flip']=[]
    for i in range(4):
        z=.076-i*.073;text('g%d'%i,('A1','A2','B1','B2')[i],.050,(-.215,-.004,z),M['wem'],'GIN',ext=.001,parent=bd,al='LEFT')
        f=empty('fl%d'%i,'GIN',(.055,-.008,z),bd);box('flb',(.325,.010,.060),(0,0,0),mat('flb%d'%i,(.05,.06,.09),0,.5),'GIN',.003,parent=f)
        text('on','ON TIME',.046,(0,-.0065,0),M['lg'],'GIN',ext=.0005,parent=f);text('ca','CANCELLED',.046,(0,.0065,0),M['lr'],'GIN',(R(-90),0,0),.0005,parent=f)
        O['flip'].append(f)
    snowcap('bsn',.49,.06,.028,(0,.018,.18),M['snow'],'GIN',8,nx=36,ny=8,parent=bd,over=0)
    # planes
    def plane(n,c,parent,loc,rz,s,snow=True,rot=None):
        e=empty(n,c,loc,parent);e.scale=(s,s,s);e.rotation_euler=rot or (0,0,rz)
        lathe('fus',[(0,-.5),(.016,-.49),(.03,-.42),(.056,-.25),(.06,-.1),(.06,.28),(.054,.38),(.036,.46),(.016,.493),(0,.5)],M['white'],c,(0,0,.105),(0,R(90),0),e,20,80)
        for sg in(-1,1):
            bm=bmesh.new();P=[(.13,.04*sg,.088),(-.05,.04*sg,.088),(-.20,.47*sg,.118),(-.13,.47*sg,.118)];v=[bm.verts.new((x,y,z+q)) for q in(-.006,.006) for x,y,z in P]
            for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):bm.faces.new([v[k] for k in f])
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces);mesh('wing',bm,M['white'],c,parent=e,smooth=False)
            bm=bmesh.new();P=[(-.38,.02*sg,.125),(-.47,.02*sg,.125),(-.52,.17*sg,.135),(-.47,.17*sg,.135)];v=[bm.verts.new((x,y,z+q)) for q in(-.004,.004) for x,y,z in P]
            for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):bm.faces.new([v[k] for k in f])
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces);mesh('stab',bm,M['orange'],c,parent=e,smooth=False)
            lathe('eng',[(0,-.05),(.022,-.05),(.028,.03),(.026,.055),(.018,.05),(0,.03)],M['orange'],c,(.045,.17*sg,.066),(0,R(90),0),e,16)
            for k in range(11):box('pw',(.013,.004,.015),(.26-k*.048,.0585*sg,.122),M['ink'],c,0,parent=e)
            cyl('wh',.018,.014,(-.06,.05*sg,.018),M['ink'],c,(R(90),0,0),.002,e,12)
        bm=bmesh.new();P=[(-.34,0,.15),(-.47,0,.15),(-.55,0,.31),(-.48,0,.31)];v=[bm.verts.new((x,q,z)) for q in(-.006,.006) for x,y,z in P]
        for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):bm.faces.new([v[k] for k in f])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);mesh('fin',bm,M['orange'],c,parent=e,smooth=False)
        cyl('wn',.016,.014,(.36,0,.018),M['ink'],c,(R(90),0,0),.002,e,12);box('cock',(.03,.066,.018),(.432,0,.128),M['ink'],c,.006,parent=e)
        if snow:snowcap('ps',.72,.075,.035,(-.02,0,.155),M['snow'],c,rng.random()*9,nx=26,ny=8,parent=e,over=0)
        return e
    for i,x in enumerate((-.36,0.0,.36)):plane('pk%d'%i,'GIN',a,(x,-.13,.006),R(-90+(-8,3,10)[i]),.27)
    O['fly']=[plane('fly%d'%i,'GIN',a,(0,0,.6),0,.22,False) for i in range(3)]
    # ---------- machine inside ----------
    I='INT'
    area('li',(0,-4.2,5.0),(0,.8,2.4),3.2,270,(1,.90,.76),'LI');area('li2',(-2.6,-3.0,1.4),(.4,.8,2.4),2,80,(.50,.72,1),'LI')
    # tank
    T=empty('tank',I,(0,.72,4.42));W,Dp,H=1.24,.72,1.02
    for s in(-1,1):box('tg',(.02,Dp,H),(s*W/2,0,0),M['gl'],I,0,parent=T)
    for z in(-H/2,H/2):tube('tr',[(-W/2,-Dp/2,z),(W/2,-Dp/2,z),(W/2,Dp/2,z),(-W/2,Dp/2,z),(-W/2,-Dp/2,z)],.035,M['brass'],I,T,6)
    for sx in(-1,1):
        for sy in(-1,1):tube('tp',[(sx*W/2,sy*Dp/2,-H/2),(sx*W/2,sy*Dp/2,H/2)],.028,M['brass'],I,T,6)
    lathe('hop',[(.66,.06),(.64,-.02),(.30,-.22),(.27,-.40),(.30,-.42),(.30,-.36),(.34,-.24),(.68,-.04),(.69,.06)],M['brass'],I,(0,.72,3.90)).scale=(1,.62,1)
    box('tpl',(.92,.04,.20),(0,.30,4.98),M['cream'],I,.02);text('tplt','YOUR MONEY',.135,(0,.272,4.98),M['ink'],I,ext=.006)
    # junction and flap
    for y in(.41,1.03):tube('jf',[(-.37,y,2.91),(.37,y,2.91),(.37,y,3.53),(-.37,y,3.53),(-.37,y,2.91)],.024,M['brass'],I,None,5)
    fl=empty('flap',I,(0,.72,3.02));O['flap']=fl;box('flp',(.045,.54,.50),(0,0,.24),M['redm'],I,.015,parent=fl);cyl('fax',.045,1.0,(0,-.08,0),M['steel'],I,(R(90),0,0),parent=fl)
    # pipes
    def bez(P,n=26):
        out=[]
        for k in range(n+1):
            u=k/n;q=[Vector(p) for p in P]
            while len(q)>1:q=[a.lerp(b,u) for a,b in zip(q,q[1:])]
            out.append(q[0])
        return out
    PL=bez([(-.20,.72,3.16),(-.62,.72,3.02),(-1.20,.72,3.02),(-1.17,.72,2.55),(-1.17,.72,1.98)]);PR=[Vector((-p.x,p.y,p.z)) for p in PL]
    O['PL'],O['PR']=PL,PR
    for n,P,mm in(('pl',PL,'redm'),('pr',PR,'blue')):
        tube(n,P,.235,M['pipe'],I,res=14)
        for k in(3,11,18,26):
            d=(P[min(k+1,26)]-P[max(k-1,0)]).normalized();o=ring('pc',.275,.235,.07,P[k],M['brass'],I,parent=None);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    # gears + push rods
    g1=(-.485,.33,3.63-.28);
    O['g0']=gear('g0',.24,14,.07,M['brass'],I,(0,.34,3.02));O['gl']=gear('gl',.32,18,.07,M['redm'],I,(-.485,.34,3.30));O['gr']=gear('gr',.32,18,.07,M['blue'],I,(.485,.34,3.30))
    for s,m,n in((-1,'redm','rodl'),(1,'blue','rodr')):
        e=empty(n,I,(s*.845,.34,0));O[n]=e;box('rod',(.07,.06,2.50),(0,0,4.42),M[m],I,.012,parent=e)
        for k in range(12):box('tt',(.05,.055,.055),(-s*.045,0,3.05+k*.112*1.0),M[m],I,.012,parent=e)
        for z in(5.1,4.3):box('gui',(.17,.10,.06),(s*.845,.34,z),M['brass'],I,.012)
    # airline safe (left)
    sx=-1.17;box('sfb',(1.24,.05,1.52),(sx,1.24,1.18),M['navy'],I,.01)
    for x in(-.60,.60):box('sfs',(.07,.92,1.52),(sx+x,.80,1.18),M['steel'],I,.02)
    for z in(.42,1.92):box('sft',(1.27,.92,.08),(sx,.80,z),M['steel'],I,.02)
    d=empty('door',I,(sx-.60,.33,1.18));O['door']=d;box('dr',(1.20,.11,1.46),(.60,0,0),M['steel'],I,.03,parent=d);ring('drr',.40,.33,.05,(.60,-.07,-.12),M['brass'],I,(R(90),0,0),parent=d)
    wh=empty('wheel',I,(.60,-.13,-.12),d);O['wheel']=wh;ring('whr',.25,.205,.05,(0,0,0),M['brass'],I,(R(90),0,0),parent=wh)
    for k in range(3):cyl('spk',.022,.46,(0,0,0),M['brass'],I,(0,R(60*k),0),parent=wh,seg=12)
    text('drt','AIRLINE',.19,(.60,-.065,.50),M['ink'],I,ext=.008,parent=d)
    box('spl',(1.05,.04,.20),(sx,.31,2.10),M['cream'],I,.02);text('splt','AIRLINE KEEPS IT',.105,(sx,.282,2.10),M['ink'],I,ext=.005)
    # your side (right): card + tray
    tx=1.17;O['bank']=card('bank',1.16,.735,M['bank'],I,(tx,1.02,1.42),(R(-10),0,0),th=.03,edge=M['steel'],rad=.06)
    lathe('tray',[(0,.0),(.50,0),(.60,.10),(.64,.24),(.67,.24),(.63,.07),(.52,-.05),(0,-.05)],M['brass'],I,(tx,.84,.52),seg=64).scale=(1,.72,1)
    box('tpr',(1.05,.04,.20),(tx,.0,2.16),M['cream'],I,.02);text('tprt','BACK TO YOU',.125,(tx,-.028,2.16),M['ink'],I,ext=.005)
    O['slats']=[]
    for k in range(9):O['slats'].append((box('sl',(1.24,.06,.165),(tx,.13,0),M['steel'],I,.03),.45+k*.172))
    q=empty('shl',I,(tx,.085,0));box('shlb',(1.02,.03,.24),(0,0,0),M['redm'],I,.02,parent=q);text('sht','CASH CLOSED',.125,(0,-.02,0),M['wtxt'],I,ext=.006,parent=q);O['slats'].append((q,1.14))
    box('shh',(1.38,.30,.36),(tx,.16,2.16),M['navy'],I,.05)
    for s in(-1,1):box('shr',(.05,.09,1.7),(tx+s*.645,.13,1.18),M['dark'],I,.01)
    # credit slot (middle)
    box('slot',(1.0,.32,.62),(0,.38,2.30),M['navy'],I,.05);box('slm',(.92,.10,.05),(0,.24,2.00),M['brass'],I,.015);text('slt','CREDIT',.16,(-.05,.212,2.14),M['wtxt'],I,ext=.006)
    O['slamp']=[cyl('sla',.030,.03,(.40,.21,2.14),M[k],I,(R(90),0,0),.008,seg=16) for k in('lg','lr')]
    O['cred']=card('cred',.86,.545,M['credit'],I,(0,.32,2.1),(0,0,0),th=.016,edge=M['white'],rad=.045)
    # porthole: is the plane flying?
    ph=empty('port',I,(-1.40,1.36,4.15));O['port']=ph;ring('por',.40,.31,.10,(0,-.03,0),M['brass'],I,(R(90),0,0),.03,ph);O['sky']=[cyl('sky',.32,.02,(0,.03,0),emis('sk%d'%k,c,s),I,(R(90),0,0),0,ph) for k,(c,s) in enumerate((((.10,.42,.95),1.1),((.30,.33,.42),.7)))]
    O['pfly']=plane('pfly',I,ph,(0,-.02,-.04),0,.42,False,(R(0),0,0));O['pglass']=lathe('pgl',[(.31,0),(.24,.05),(.12,.08),(0,.09)],M['globe'],I,(0,-.05,0),(R(90),0,0),ph,40)
    O['plab']=[]
    for k,(s,mm) in enumerate((('STILL FLYING','lg'),('CANCELLED','lr'))):
        q=empty('pl%d'%k,I,(0,-.06,-.50),ph);box('plb',(.86,.04,.17),(0,.02,0),M['ink'],I,.02,parent=q);text('plt',s,.098,(0,-.006,0),M[mm],I,ext=.002,parent=q);O['plab'].append(q)
    # ---------- coins ----------
    bm=bmesh.new();import kit
    coin=lathe('coinm',[(0,-.012),(.098,-.012),(.102,-.020),(.122,-.020),(.128,-.013),(.128,.013),(.122,.020),(.102,.020),(.098,.012),(0,.012)],M['gold'],'COIN',seg=32);coin.location=(0,0,-60)
    tx1=bpy.data.curves.new('ds','FONT');tx1.body='$';tx1.font=FONT['xb'];tx1.size=.16;tx1.extrude=.019;tx1.align_x='CENTER';tx1.align_y='CENTER';tx1.resolution_u=3;to=bpy.data.objects.new('ds',tx1);coll('COIN').objects.link(to);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(to.evaluated_get(dg));bm=bmesh.new();bm.from_mesh(coin.data);bm.from_mesh(me)
    for f in bm.faces:f.material_index=0
    bm.to_mesh(coin.data);bm.free();coin.data.materials.clear();coin.data.materials.append(M['gold']);bpy.data.objects.remove(to)
    def coins(n,c):return [inst(coin,c,location=(0,0,-60)) for _ in range(n)]
    O['tank']=[]
    for o in coins(230,I):
        x,y,z=rng.uniform(-.50,.50),rng.uniform(.46,.98),rng.uniform(3.80,4.80);O['tank'].append((o,x,y,z,rng.gauss(0,.55),rng.gauss(0,.55),rng.uniform(0,6)))
    def pile(cx,cy,z0,rx,ry,h,n):
        P=[]
        for _ in range(n):
            u=math.sqrt(rng.random());a=rng.uniform(0,6.283);hh=rng.random()*h*(1-u*u*.95);P.append((cx+rx*u*math.cos(a),cy+ry*u*math.sin(a),z0+hh))
        P.sort(key=lambda p:p[2]);return P
    O['fl']=[(o,p,[rng.uniform(-1,1) for _ in range(6)]) for o,p in zip(coins(120,I),pile(sx,.80,.50,.46,.30,.80,120))]
    O['fr']=[(o,p,[rng.uniform(-1,1) for _ in range(6)]) for o,p in zip(coins(130,I),pile(tx,.84,.58,.46,.26,.66,130))]
    # ---------- Canada module ----------
    C='CAN';cx=20;O['cx']=cx
    red=mat('cred2',(.62,.02,.03),0,.3,coat=.5,noise_r=.06,scale=5);box('cbk',(7,.1,11),(cx,1.42,3.4),red,C,.02)
    for s in(-1,1):box('cwp',(1.0,.06,11),(cx+s*2.05,1.36,3.4),M['white'],C,.02)
    lathe('dial',[(0,0),(1.12,0),(1.12,.06),(1.22,.10),(1.30,.10),(1.33,.02),(1.33,-.06),(0,-.06)],M['brass'],C,(cx,1.22,3.86),(R(90),0,0),seg=96);cyl('dface',1.11,.03,(cx,1.15,3.86),M['cream'],C,(R(90),0,0),0,seg=96)
    O['ticks']=[]
    for k in range(48):
        a=math.pi/2-2*math.pi*(k+.5)/48;p=(cx+.98*math.cos(a),1.10,3.86+.98*math.sin(a));o1=box('tk',(.05,.05,.16),p,M['lr'],C,.012,(0,-(a-math.pi/2),0));o2=box('tk0',(.05,.03,.16),p,mat('tkoff%d'%k,(.42,.36,.28),0,.6) if k==0 else O['tkm'],C,.008,(0,-(a-math.pi/2),0));O['tkm']=o2.data.materials[0];O['ticks'].append((o1,o2))
    hd=empty('hand',C,(cx,1.08,3.86));O['hand']=hd;box('hdb',(.075,.04,.88),(0,0,.36),M['navy'],C,.015,parent=hd);cyl('hub',.13,.10,(0,0,0),M['brass'],C,(R(90),0,0),.02,hd)
    text('d48','48 HOURS',.25,(cx,1.035,3.42),M['ink'],C,ext=.006);text('d48b','to find you a seat',.125,(cx,1.035,3.19),M['ink'],C,ext=.004,f='sb')
    # seats on a conveyor
    for s in(-1,1):cyl('rol',.14,.8,(cx+s*2.0,.70,1.62),M['steel'],C,(R(90),0,0))
    box('belt',(4.2,.74,.05),(cx,.70,1.76),M['ink'],C,.01);tube('bra',[(cx-2.2,.30,1.72),(cx+2.2,.30,1.72)],.045,M['brass'],C)
    O['seats']=[]
    for i in range(5):
        e=empty('seat',C,(cx+i,.72,1.80));e.rotation_euler=(0,0,R(24));box('sq',(.52,.46,.13),(0,0,.17),M['seat'],C,.05,parent=e,seg=3);box('sbk',(.52,.12,.66),(0,.21,.50),M['seat'],C,.055,(R(-9),0,0),e,3);box('hr',(.36,.10,.17),(0,.20,.86),M['cream'],C,.045,(R(-9),0,0),e,3)
        for s in(-1,1):box('arm',(.06,.40,.05),(s*.29,-.01,.34),M['dark'],C,.02,parent=e);box('leg',(.05,.30,.12),(s*.2,0,.06),M['steel'],C,.01,parent=e)
        t_=box('tag',(.42,.03,.17),(0,-.26,.30),M['redm'],C,.02,parent=e);text('tgt','TAKEN',.115,(0,-.28,.30),M['wtxt'],C,ext=.004,parent=e);O['seats'].append(e)
    # payout hatch
    box('hbx',(1.5,.5,.10),(cx,.95,1.42),M['navy'],C,.02);box('hb2',(1.5,.06,.62),(cx,1.18,1.08),M['ink'],C,.01)
    for s in(-1,1):box('hbs',(.08,.5,.72),(cx+s*.74,.95,1.08),M['navy'],C,.02)
    hh=empty('hatch',C,(cx,.70,1.36));O['hatch']=hh;box('hdr',(1.36,.05,.60),(0,0,-.30),M['brass'],C,.02,parent=hh);text('hdt','REFUND',.21,(0,-.032,-.30),M['ink'],C,ext=.006,parent=hh)
    lathe('ctr',[(0,0),(.80,0),(.92,.10),(.98,.22),(1.02,.22),(.96,.05),(.84,-.06),(0,-.06)],M['brass'],C,(cx,.50,.42),seg=64)
    O['fc']=[(o,p,[rng.uniform(-1,1) for _ in range(6)]) for o,p in zip(coins(110,C),pile(cx,.46,.48,.72,.44,.55,110))]
    area('lc',(cx-1.5,-5,6.5),(cx,.9,2.8),3.4,380,(1,.93,.85),'LC');area('lc2',(cx+3,-4,2),(cx,.9,2.2),2.4,110,(.6,.78,1),'LC')
    # ---------- phone in the snow ----------
    P_='PH';px=-20;e=empty('phone',P_,(px,.4,1.62));O['phone']=e;e.rotation_euler=(R(-9),0,0)
    ph1=card('pbody',1.72,3.50,M['steel'],P_,(0,.055,0),parent=e,th=.17,edge=M['steel'],rad=.26);O['ptex']=[card('ps'+s,1.60,3.30,emtex('ps'+s,'ph_%s.png'%s,1.15),P_,(0,-.040,0),parent=e,th=.012,edge=M['ink'],rad=.20) for s in('check','fly')]
    card('pglass',1.62,3.36,M['pipe'],P_,(0,-.056,0),parent=e,th=.004,rad=.21)
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=90,y_segments=60,size=9)
    for v in bm.verts:v.co.z=.30*noise.noise(v.co*.4)+.10*noise.noise(v.co*1.3)+.18*math.exp(-((v.co.x)**2+(v.co.y-.4)**2)/1.2)
    mesh('pgr',bm,M['snow'],P_,(px,0,0),ang=80);card('pback',46,46,bpy.data.materials['back'],P_,(px,15,14.2),th=.01,rad=.01)
    snowcap('pcap',1.45,.16,.09,(px,.74,3.33),M['snow'],P_,4,nx=30,ny=8,over=0)
    O['pplane']=plane('pplane',P_,None,(px,4,3),0,1.3,False)
    area('lp',(px-4,-6,8),(px,.5,1.8),4,480,(1,.80,.62),'LP');area('lp2',(px+4,4,7),(px,.4,2),3,430,(.45,.6,1),'LP')
    # ---------- snowflakes ----------
    O['fo']=[(rng.uniform(.008,.022),rng.uniform(-4.5,4.5),rng.uniform(-3.6,-.35),rng.uniform(0,9),rng.uniform(.6,1.3),rng.uniform(0,6.28)) for _ in range(420)]
    O['fg']=[(rng.uniform(.0026,.0056),.80*math.sqrt(rng.random()),rng.uniform(0,6.28),rng.uniform(0,1),rng.uniform(.5,1.5)) for _ in range(420)]
    # sky light
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;t=w.node_tree;tc=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');cr=t.nodes.new('ShaderNodeValToRGB');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1
    t.links.new(tc.outputs['Generated'],sp.inputs[0]);t.links.new(sp.outputs[2],mr.inputs[0]);t.links.new(mr.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],t.nodes['Background'].inputs[0]);O['sky_s']=t.nodes['Background'].inputs[1];O['sky_s'].default_value=.55
    el=cr.color_ramp.elements;el[0].position=.30;el[0].color=(.20,.27,.45,1);el[1].position=1;el[1].color=(.04,.09,.30,1);x=el.new(.50);x.color=(1,.50,.30,1);x=el.new(.60);x.color=(.45,.32,.50,1)
    return M
# ================= motion =================
def hide(o,b):
    o.hide_render=b
    for c in o.children:hide(c,b)
def path_at(P,u):
    u=min(1,max(0,u))*(len(P)-1);i=min(int(u),len(P)-2);return P[i].lerp(P[i+1],u-i)
def flow(L,P,t,t0,rate,entry,full=False):
    """coins drop from the tank throat, run down the pipe and land on their own spot in the pile"""
    n=0
    for i,(o,p,r) in enumerate(L):
        ti=t0+i/rate+.03*r[0];q=t-ti
        if full or q>3:o.location=p;o.rotation_euler=(r[1]*.35,r[2]*.35,r[3]*3);n+=1;continue
        if q<0:o.location=(0,0,-60);continue
        n+=1;Tf,Tp=.22,.62;jit=Vector((r[1]*.07,r[2]*.10,r[3]*.05))
        if P is None:
            a=Vector(entry)+Vector((r[1]*.5,0,0));Tg=.42+.05*r[4]
            if q<Tg:u=q/Tg;v=Vector((lerp(a.x,p[0],u),lerp(a.y,p[1],u**.8),a.z+(p[2]-a.z)*u*u));o.location=v
            else:o.location=p
            k=min(1,q/Tg)
        elif q<Tf:u=q/Tf;o.location=Vector((0,.72,3.74)).lerp(P[0],u*u*.6+u*.4)+jit*u;k=0
        elif q<Tf+Tp:u=(q-Tf)/Tp;o.location=path_at(P,.45*u+.55*u*u)+jit;k=0
        else:
            e=P[-1]+jit;v0=3.0;g=9.0;h=e.z-p[2];Tg=(-v0+math.sqrt(v0*v0+2*g*max(h,.01)))/g;u=(q-Tf-Tp)/Tg
            if u<1:o.location=(lerp(e.x,p[0],u),lerp(e.y,p[1],u),e.z-v0*u*Tg-.5*g*(u*Tg)**2);k=u
            else:
                b=(q-Tf-Tp-Tg)/.14;o.location=(p[0],p[1],p[2]+(.035*math.sin(math.pi*b) if b<1 else 0));k=1
        s=(1-k)*7;o.rotation_euler=(r[1]*.35+s*q*r[4]+(1-k)*r[5]*2,r[2]*.35+s*q*r[5]+(1-k)*r[1],r[3]*3)
    return n
def tank(level):
    """level 1 = full, 0 = empty: the pile sinks into the hopper"""
    dz=(1-level)*1.02
    for o,x,y,z,a,b,c in O['tank']:
        zz=z-dz
        if zz<3.80:o.location=(0,0,-60);continue
        q=min(1,max(.25,(zz-3.62)/.42));o.location=(x*q,.72+(y-.72)*q,zz);o.rotation_euler=(a,b,c+dz*2)
def snow_out(t,wind=.55):
    """falling snow in front of the machine: [(x,y,z,radius)]"""
    out=[]
    for q,x,y,z,v,p in O['fo']:
        zz=(z-t*v*.9)%9;out.append(((x+.35*math.sin(zz*.6+p)-t*wind*v+5)%10-5,y,zz,q))
    return out
def snow_globe(t,storm=1.0,turn=None):
    out=[];turn=t*(.55+1.6*storm) if turn is None else turn
    for q,r,a,h,v in O['fg']:
        th=a+v*turn*(1.1-.5*r);zz=.02+((h-t*v*.10+.12*math.sin(t*v+a))%1)*1.15;R_=math.sqrt(max(.01,.87**2-(zz-.42)**2))*.95;rr=min(r,R_);x,y=rr*math.cos(th),rr*math.sin(th)
        if y<.04 or zz>.62:out.append((G[0]+x,G[1]+y,G[2]+zz,q))
    return out
def globe_planes(t,n=3):
    for i,e in enumerate(O['fly']):
        a=-t*.62+i*2.09;r=.56;e.location=(r*math.cos(a),r*math.sin(a)*.9,.70+.09*math.sin(t*.8+i*2) );e.rotation_euler=(R(-22),R(0),a-math.pi/2);hide(e,i>=n)
def board(t,t0):
    for i,f in enumerate(O['flip']):f.rotation_euler=(math.pi*slam(t0+i*.17,t0+i*.17+.20,t),0,0)
def shotvis(names):
    for c in('OUT','LO','CAB','TOP','GIN','INT','LI','CAN','LC','PH','LP','FLK','COIN'):
        coll(c).hide_render=c not in names
def pressrod(k,which):
    e=O['rodl' if which<0 else 'rodr'];e.location.z=-.20*k
def gears(ang):   # ang = flap angle; every wheel turns by the matching tooth travel
    O['flap'].rotation_euler=(0,ang,0);O['g0'].rotation_euler=(R(90),ang*2.0,0);O['gl'].rotation_euler=(R(90),-ang*2.0*.24/.32+.17,0);O['gr'].rotation_euler=(R(90),-ang*2.0*.24/.32+.17,0)
def credit(z,y=.32,rx=0,rz=0,x=0):O['cred'].location=(x,y,z);O['cred'].rotation_euler=(rx,0,rz)
def lamp(green):O['slamp'][0].hide_render=not green;O['slamp'][1].hide_render=green
def shutter(k):
    for o,z in O['slats']:
        zz=z+1.62*(1-k);o.location.z=zz;hide(o,zz>2.02)
def port(t,flying,x):
    O['sky'][0].hide_render=not flying;O['sky'][1].hide_render=flying;hide(O['plab'][0],not flying);hide(O['plab'][1],flying)
    O['pfly'].location=(x,-.01,-.05+(.03*math.sin(t*2.2) if flying else -.10));O['pfly'].rotation_euler=(0,R(-6) if flying else 0,0)
def button(press,guard,glow):
    O['press'].location.z=-.13*press;O['guard'].rotation_euler=(R(-108)*(1-guard),0,0)
    bpy.data.materials['red'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=glow
def rest():   # neutral pose of everything
    O['cred'].hide_render=False
    pressrod(0,-1);pressrod(0,1);gears(0);credit(2.30);lamp(True);shutter(0);O['door'].rotation_euler=(0,0,R(-86));O['wheel'].rotation_euler=(0,0,0);port(0,True,0)
    flow(O['fl'],O['PL'],-99,0,30,None);flow(O['fr'],O['PR'],-99,0,30,None);tank(1);button(0,0,.35);O['globe'].rotation_euler=(0,0,0)
