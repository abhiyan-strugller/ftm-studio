"""Photographs for "Amber": an inhaler on a bathroom shelf, pill bottles, an injection pen, coins, a pill box for seven days, a spilled bottle, a tablet broken in four, a notepad, pens by a snowy window.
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
AMB=lambda:M_('amb',lambda:clear((.97,.40,.045),.05,(1,.60,.22)));WHT=lambda:M_('wht',lambda:plastic((.74,.73,.69),.36))
# ---------------- pill bottle
def patch(path,r,h,z,a0,a1,mat):
    return grid('lab',lambda u,v:np.stack([r*np.sin(a0+(a1-a0)*u),-r*np.cos(a0+(a1-a0)*u),z+h*v],1),60,8,mat)
def bottle(loc=(0,0,0),rz=0.,lab=0,cap=True,s=1.,pills=None,tilt=0.,cx=0.):
    """orange pharmacy vial, standing on z=0; pills = number of tablets inside"""
    e=empty(loc,(tilt,0,rz));R=.0165;H=.066;t=.0011;P=[revolve('vial',[(0,0),(R-.0016,0),(R-.0004,.0005),(R,.0018),(R,H),(R-t,H),(R-t,.0026),(R-.0026,.0014),(0,.0014)],AMB(),96)]
    for z in(H-.010,H-.0065):P.append(revolve('rib',[(R-.0002,z-.0009),(R+.0009,z),(R-.0002,z+.0009)],AMB(),96))
    if lab is not None:
        lm=M_(f'lab{lab}',lambda:paper((.94,.93,.90),.42,.05,f'{TEX}/lab{lab}.png',.05));P.append(patch(None,R+.00016,.036,.011,rad(-98),rad(98),lm))
    if cap:P.append(capo((0,0,H-.0125)))
    if pills:
        q=random.Random(lab or 0);mt=M_('tab',chalk);n=0
        for l in range(pills):
            for k in range(7):
                a=k*math.pi/3+l*.5;rr=0 if k==6 else .0092;o=tablet((rr*math.cos(a)+q.gauss(0,.0006),rr*math.sin(a)+q.gauss(0,.0006),.0042+l*.0046+q.gauss(0,.0004)),(q.gauss(0,.28),q.gauss(0,.28),0),mt);P.append(o)
    for o in P:o.parent=e
    e.scale=(s,s,s);return e
def capo(loc,rot=(0,0,0)):
    """ribbed child-safe cap"""
    R=.0190;o=revolve('cap',[(0,.0168),(R-.0035,.0168),(R-.0016,.0162),(R-.0003,.0148),(R,.0030),(R,.0004),(R-.0004,0),(R-.0016,0),(R-.0016,.0140),(0,.0150)],WHT(),180,lambda a,z,r:r+(.00042*max(0,math.sin(36*a))**.6 if r>.0185 and .001<z<.0148 else 0));o.location=loc;o.rotation_euler=rot;return o
_T={}
def tablet(loc,rot=(0,0,0),mt=None,R=.0046,h=.0040):
    """round white tablet with a score line; the mesh is shared"""
    k=(mt.m.name,R,h)
    if k not in _T:
        p=[(0,-h/2)]+[(R*.55,-h/2+.0001),(R*.86,-h*.40),(R*.97,-h*.28),(R,-h*.20),(R,h*.20),(R*.97,h*.28),(R*.86,h*.40),(R*.55,h/2-.0001),(R*.25,h/2),(0,h/2)];o=revolve('tab',p,mt,48)
        for v in o.data.vertices:
            if v.co.z>h*.25 and abs(v.co.y)<.0005:v.co.z-=.0005
        _T[k]=o.data;bpy.data.objects.remove(o)
    o=bpy.data.objects.new('tab',_T[k]);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;return o
def capsule(loc,rot,a,b,R=.0029,L=.0150):
    """two-piece capsule along x"""
    k=(a.m.name,b.m.name,R)
    if k not in _T:
        h=L/2-R;o=revolve('cps',[(R*math.sin(t),-h-R*math.cos(t)) for t in np.linspace(0,math.pi/2,9)]+[(R,.0006),(R*1.045,.0006),(R*1.045,h)]+[(R*1.045*math.cos(t),h+R*1.045*math.sin(t)) for t in np.linspace(0,math.pi/2,9)][1:],a,40);o.data.materials.append(b.m)
        for f in o.data.polygons:f.material_index=1 if f.center.z>.0006 else 0
        _T[k]=o.data;bpy.data.objects.remove(o)
    o=bpy.data.objects.new('cps',_T[k]);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Matrix.Rotation(rot[2],3,'Z')@Matrix.Rotation(rot[1],3,'Y')@Matrix.Rotation(rot[0],3,'X')@Matrix.Rotation(rad(90),3,'Y')).to_euler();return o
def drop(items,walls,frames=130):
    """let things really fall (rigid bodies), then freeze them"""
    s=bpy.context.scene;act=lambda o:setattr(bpy.context.view_layer.objects,'active',o);bpy.ops.rigidbody.world_add()
    for c in walls:act(c);bpy.ops.rigidbody.object_add();b=c.rigid_body;b.type='PASSIVE';b.collision_shape='MESH';b.use_margin=True;b.collision_margin=.0001;b.friction=.6
    for o in items:act(o);bpy.ops.rigidbody.object_add();b=o.rigid_body;b.collision_shape='CAPSULE' if o.data.materials and len(o.data.materials)>1 else 'CYLINDER';b.mass=.004;b.friction=.55;b.restitution=.1;b.use_margin=True;b.collision_margin=.0001;b.angular_damping=.35;b.linear_damping=.1
    w=s.rigidbody_world;w.substeps_per_frame=14;w.solver_iterations=16;w.point_cache.frame_end=frames
    for f in range(1,frames+1):s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();Q=[o.evaluated_get(dg).matrix_world.copy() for o in items];bpy.ops.rigidbody.world_remove()
    for o,m in zip(items,Q):o.matrix_world=m
    for c in walls:
        if c.name.startswith('x'):bpy.data.objects.remove(c)
def pastel():return [M_('tab',chalk),M_('tab2',lambda:chalk((.80,.66,.50))),M_('tab3',lambda:chalk((.60,.70,.62)))],[(M_('ca',lambda:plastic((.62,.20,.06),.16,.3)),M_('cb',lambda:plastic((.78,.74,.64),.16,.3))),(M_('cc',lambda:plastic((.10,.30,.22),.16,.3)),M_('cb',None))]
def linen(col=(.60,.56,.47),x=.5,y0=-.4,y1=.7):
    m=Mat('lin');a=m.noise(1,3,.7,0,m.co((900,90,90)));b=m.noise(1,3,.7,0,m.co((90,900,90)));s=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],s.inputs[0]);w=lambda o:m.math('ABSOLUTE',m.math('SINE',m.math('MULTIPLY',s.outputs[o],3900.)));h=m.math('ADD',m.math('MULTIPLY',m.math('MULTIPLY',w(0),w(1)),.9),m.math('ADD',a,b));m.set(Base_Color=m.mix(1,col,m.ramp(h,[(.5,.70),(1.5,1.10)]),'MULTIPLY'),Roughness=.9,Normal=m.bump(h,.55,.0005,m.bump(m.noise(9,3),.25,.010)));return grid('linen',lambda u,v:np.stack([(u-.5)*2*x,y0+(y1-y0)*v,.0016*np.sin(u*19+v*7)+.0012*np.sin(v*31-u*9)-.0026],1),140,140,m)
def tiles(y,col,s=.098,nx=9,nz=8,z0=-.1):
    m=Mat('tile');m.set(Base_Color=m.mix(1,col,m.ramp(m.math('ADD',m.math('MULTIPLY',m.rnd(),.5),m.math('MULTIPLY',m.noise(12,5),.5)),[(.2,.82),(.8,1.06)]),'MULTIPLY'),Roughness=m.ramp(m.noise(20,5),[(.3,.10),(.7,.24)]),Normal=m.bump(m.noise(14,3),.12,.004));o=rbox('tile',(s-.003,.008,s-.003),.0016,m,4);o.location=(0,y,z0);rbox('grout',(3,.004,3),.001,plain('gr',(.50,.48,.43),.9),2,(0,y+.004,.3))
    for i in range(-nx,nx+1):
        for j in range(nz+1):
            if i or j:q=o.copy();bpy.context.collection.objects.link(q);q.location=(i*s,y+random.Random(i*31+j).uniform(-.0005,.0005),z0+j*s)
def tumbler(loc,brush=True,s=1.):
    g=M_('glass',lambda:glass('tum',(.985,1,.99),.0,True));e=empty(loc);P=[revolve('tum',smooth_prof([(0,.007),(.026,.007),(.0300,.010),(.0345,.095),(.0350,.0965),(.0362,.0965),(.0366,.095),(.0325,.008),(.0290,.001),(0,.001)],4),g,120)]
    if brush:
        for k,(c,a) in enumerate((((.66,.64,.58),.20),(SAGE,-.24))):
            m=plastic(c,.25);o=path_('br',[(-math.sin(a)*.026,.004*k,.010),(0,.0+.006*k,.07),(math.sin(a)*.046,.006*k,.125),(math.sin(a)*.060,.008*k,.165)],[.0032,.0042,.0040,.0034],m);h=rbox('hd',(.010,.0055,.026),.0022,m,4,(math.sin(a)*.066,.008*k,.176),(0,a*.6,0));b=rbox('bs',(.009,.011,.022),.0012,plain('bs',(.80,.80,.77),.8,900),2,(math.sin(a)*.066,.008*k-.008,.177),(0,a*.6,0));P+=[o,h,b]
    for o in P:o.parent=e
    e.scale=(s,)*3;return e
def path_(n,P,r,mat,seg=24):return tube(n,P,r,mat,seg)
# ---------------- inhaler
def loft(C_,T_,A,B,mat,n=3.2,seg=72,thick=.0015):
    """tube with a rounded-box section along a path in the YZ plane; A = half width (x), B = half height"""
    V=[];F=[];K=len(C_)
    for c,t,a,b in zip(C_,T_,A,B):
        t=Vector(t).normalized();nn=Vector((1,0,0)).cross(t)
        for i in range(seg):th=2*math.pi*i/seg;cs,sn=math.cos(th),math.sin(th);V.append(tuple(Vector(c)+Vector((1,0,0))*a*math.copysign(abs(cs)**(2/n),cs)+nn*b*math.copysign(abs(sn)**(2/n),sn)))
    for k in range(K-1):
        for i in range(seg):j=(i+1)%seg;F.append((k*seg+i,k*seg+j,(k+1)*seg+j,(k+1)*seg+i))
    o=obj('loft',V,F,mat);import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick;s.offset=-1;w=o.modifiers.new('b','BEVEL');w.width=.0004;w.segments=3;w.limit_method='ANGLE';w.angle_limit=rad(50);return o
def inhaler(loc=(0,0,0),rz=0.,col=SAGE):
    """a generic puffer: plastic elbow, metal can on top, mouthpiece to the front (-y)"""
    e=empty(loc,(0,0,rz));bm=plastic(col,.30);S=[];zt=.074
    for z in np.linspace(zt,.030,9):S.append(((0,0,z),(0,0,-1),.0158,.0136))
    q=np.linspace(0,1,12)[1:];c0=np.array([0,0,.030]);
    for u in q:
        a=u*rad(82);r=.0165;c=(0,-r*(1-math.cos(a)),.030-r*math.sin(a)) ;S.append((c,(0,-math.sin(a),-math.cos(a)),.0158-.0014*u,.0136-.0020*u))
    c=S[-1][0];t=S[-1][1]
    for d in np.linspace(0,.026,8)[1:]:S.append(((0,c[1]+t[1]*d,c[2]+t[2]*d),t,.0144-.0010*d/.026,.0116-.0008*d/.026))
    dz=.0015-min(s[0][2]-s[3] for s in S[-8:]);S=[((a[0],a[1],a[2]+dz),b,c_,d) for a,b,c_,d in S];P=[loft(*zip(*S),bm)];m=S[-1]
    for k in range(4):y=.040+k*.0050;P.append(rbox('rb',(.016,.0012,.0018),.0005,bm,3,(0,-.0137,y+dz)))                         # grip ribs
    P.append(loft([(0,0,zt+dz-.0012),(0,0,zt+dz+.0010)],[(0,0,1)]*2,[.0166]*2,[.0144]*2,bm));al=steel(1,(.64,.635,.62),.24);R=.0111;zc=.040
    P.append(revolve('can',smooth_prof([(0,zc),(R*.9,zc),(R,zc+.002),(R,.0915),(R-.0006,.0955),(R-.0028,.0974),(R-.0046,.0966),(R-.0060,.0950),(0,.0945)],4),al,120));lm=paper((.88,.87,.83),.40,.03,f'{TEX}/lab0.png',.04);P.append(patch(None,R+.00014,.0150,.0745+dz,rad(-120),rad(120),lm));pass
    for o in P:o.parent=e
    bpy.context.view_layer.update();PTS['mouth']=tuple(e.matrix_world@Vector((0,m[0][1]-.002,m[0][2]+.001)));PTS['can']=tuple(e.matrix_world@Vector((0,-R,.090)));return e
def shelf():
    wd=wood(1);rbox('shelf',(1.5,.34,.022),.003,wd,5,(0,.06,-.011));tiles(.245,(.060,.105,.085));tumbler((.105,.150,0));bottle((-.085,.165,0),.5,1,s=1.05,pills=4);bottle((-.132,.135,0),-.4,0,s=.92,pills=3)
    tw=linen.__globals__['Mat']('tw');tw.set(Base_Color=tw.mix(1,(.66,.55,.40),tw.ramp(tw.noise(300,5,.7),[(.3,.75),(.7,1.1)]),'MULTIPLY'),Roughness=.95,Normal=tw.bump(tw.noise(900,5,.7),.9,.0015))
    for k in range(3):rbox('tw',(.17,.12,.026),.012,tw,6,(.245,.150,.0135+k*.0262),(0,0,.04*k-.05))
def shot_A():
    """inhaler on a bathroom shelf"""
    world('interior',.58,.36,0,(.92,.96,1.));shelf();inhaler((-.004,-.002,0),rad(-56),(.70,.67,.58));cp_=loft([(0,0,0),(0,0,.013),(0,0,.015)],[(0,0,1)]*3,[.0152,.0150,.0135],[.0124,.0122,.0108],plastic((.58,.21,.035),.32,.05),thick=.0013);cp_.location=(.046,-.040,.0);cp_.rotation_euler=(0,0,.5);top=curve2d('ct',[rrect(.0262,.0206,.008,10)],.0004,.0003,plastic((.58,.21,.035),.32,.05),(.046,-.040,.0148),(0,0,.5))
    crumbs(120,((-.14,.14),(-.10,.12)),dust(),0,(.00012,.0005),7);area((-.62,-.10,.48),(0,0,.04),(.45,.7),11,WIN);area((.50,-.42,.28),(0,0,.05),(.22,.3),3.0,WRM);area((-.15,.16,.60),(0,.02,.03),(.5,.2),4,WIN);camera((.060,-.432,.118),(-.022,.0,.055),50,3.2,(.000,-.016,.045),-1.5)
def shot_Z():
    """the same inhaler, closer, from the other side"""
    shot_A();recam((-.190,-.250,.080),(-.008,.0,.056),52,3.0,(-.018,-.018,.035),2)
# ---------------- fifteen bottles on a shelf
def shot_B():
    """fifteen bottles"""
    world('interior',.50,.34,0,(.92,.96,1.));wh=plastic((.66,.64,.58),.42,.0);R=random.Random(5);k=0
    for j in range(3):
        z=j*.094;rbox('sh',(1.4,.11,.009),.0015,wh,4,(0,.020,z-.0045))
        for i in range(5):bottle(((i-2)*.060+R.uniform(-.0025,.0025),R.uniform(-.004,.004),z),R.uniform(-.45,.45),(k*2+j)%3,pills=R.choice((2,3,4,5)));k+=1
    bk=Mat('bk');bk.set(Base_Color=(.52,.56,.48),Roughness=.6);rbox('back',(2,.01,1.2),.001,bk,2,(0,.16,.1));area((0,.135,.16),(0,-.2,.16),(.60,.44),3.6,(1,.93,.82));area((-.55,-.60,.50),(0,0,.1),(.45,.7),13,WIN);area((.55,-.45,.05),(0,0,.1),(.2,.5),3.0,WRM);rbox('top',(1.4,.13,.030),.002,wood(1),4,(0,.012,.300));rbox('bot',(1.4,.13,.05),.002,wood(1),4,(0,.014,-.034));camera((.085,-.900,.190),(.0,.0,.128),50,4.5,(.0,-.014,.13),-1);PTS.update(b=(.060,-.0168,.036+.094))
# ---------------- injection pen
def pen(loc,rot,cols=((.74,.73,.69),SAGE,(.72,.33,.06)),cap=True,bare=False):
    """a generic injection pen along +x, cap end first"""
    e=empty(loc,rot);a,b,c=[M_(f'pen{k}',lambda q=q:plastic(q,.26)) for k,q in enumerate(cols)];P=[];R=.0079
    def part(prof,m,seg=100,wob=None):o=revolve('pn',prof,m,seg,wob);o.rotation_euler=(0,rad(90),0);P.append(o);return o
    part(smooth_prof([(R*.90,-.004),(R,.000),(R*1.02,.030),(R,.072),(R*.94,.0745),(0,.0745)],4),a);part([(0,.0745),(R*.80,.0745),(R*.80,.0775),(0,.0775)],b);part([(0,.0775),(R*.94,.0775),(R*.98,.0785),(R*.98,.0945),(R*.90,.0960),(0,.0960)],c,144,lambda t,z,r:r*(1+(.030*math.sin(30*t) if .0785<=z<=.0945 and r>R*.95 else 0)))
    w=rbox('win',(.0125,.0060,.0012),.0005,plain('wn',(.03,.03,.03),.12),3,(.056,0,R*1.0));d=rbox('drm',(.0100,.0042,.0004),.0002,plain('dr',(.80,.79,.74),.35),2,(.056,0,R*1.0+.0006));P+=[w,d]
    for k in range(5):P.append(rbox('mk',(.0006,.0022+.0010*(k==2),.0002),.0001,plain('mk',(.03,.03,.03),.5),1,(.0525+k*.0018,0,R+.0009)))
    lm=paper((.90,.89,.85),.35,.03,f'{TEX}/lab0.png',.04);g=grid('pl',lambda u,v:np.stack([.006+.036*u,-(R*1.022+.0001)*np.sin((v-.5)*3.4),(R*1.022+.0001)*np.cos((v-.5)*3.4)],1),30,40,lm);P.append(g)
    if bare:                                                # cap off: clear holder with the glass cartridge
        cl=M_('hold',lambda:clear((.93,.96,.94),.03));lq=M_('liq',lambda:clear((.97,.98,.99),.0));part([(R*.66,-.004),(R*.72,-.010),(R*.72,-.040),(R*.52,-.044),(R*.40,-.046),(R*.40,-.053),(R*.30,-.053),(R*.30,-.045),(R*.60,-.039),(R*.60,-.004)],cl);part([(0,-.008),(R*.56,-.008),(R*.56,-.0385),(R*.28,-.042),(0,-.042)],lq);part([(0,-.006),(R*.57,-.006),(R*.57,-.0135),(0,-.0135)],plain('stop',(.10,.10,.10),.5));part(smooth_prof([(R*.84,-.0400),(R*.86,-.0410),(R*.84,-.0500),(R*.66,-.0520),(R*.52,-.0560),(R*.44,-.0760),(R*.36,-.0780),(0,-.0785)],4),M_('ncap',lambda:plastic((.70,.36,.10),.30)),100,lambda t,z,r:r*(1+(.035*math.sin(18*t) if -.0505<z<-.0395 and r>R*.8 else 0)))
    else:part(smooth_prof([(R*1.00,-.003),(R*1.07,-.006),(R*1.07,-.055),(R*.95,-.066),(R*.55,-.0705),(0,-.0710)],4),b);P.append(rbox('clip',(.040,.0034,.0014),.0006,b,3,(-.030,0,R*1.07+.0026)));P.append(rbox('cf',(.006,.0034,.0030),.0006,b,3,(-.050,0,R*1.07+.0012)))
    for o in P:o.parent=e
    return e
def pencap(loc,rot):
    R=.0079;b=M_('pen1',lambda:plastic(SAGE,.26));e=empty(loc,rot);P=[revolve('pc',smooth_prof([(R*.98,0),(R*1.07,.0),(R*1.07,.050),(R*.95,.062),(R*.55,.0665),(0,.0670)],4),b,100)];P[0].rotation_euler=(0,rad(90),0);P[0].modifiers.new('s','SOLIDIFY').thickness=.0011;P.append(rbox('clip',(.040,.0034,.0014),.0006,b,3,(.026,0,R*1.07+.0026)))
    for o in P:o.parent=e
def shot_C():
    """injection pen on linen, cap off"""
    world('interior',.60,.32,0,(.92,.96,1.));linen((.30,.33,.27));pen((.006,.004,.0074),(rad(-28),0,rad(38)),bare=True);pencap((.022,-.044,.0074),(rad(20),0,rad(12)));bottle((-.070,.130,-.001),.3,0,pills=4);tumbler((.075,.170,-.001),False);R=random.Random(3);tb,cc=pastel()
    for p in((-.052,-.030),(-.064,-.010)):tablet((*p,.0012),(0,0,R.uniform(0,3)),tb[0])
    area((-.60,.22,.50),(0,0,0),(.40,.6),9.5,WIN);area((.48,-.38,.26),(0,0,0),(.22,.3),2.6,WRM);area((0,.8,.45),(0,0,0),(.7,.25),4.5,WIN);camera((.026,-.330,.235),(.003,.012,.032),50,4.0,(-.012,-.014,.012),-3);bokeh(22,(1.3,2.2),(-.3,.3),(.10,.5),5,[(1,.74,.44),(1,.86,.66)],(3,8),(.012,.022));PTS.update(pen=(-.028,-.021,.010),knob=(.066,.052,.012))
# ---------------- coins
def coin_mat(k,tone,R):
    m=Mat(f'coin{k}');q=m.co((1/(2*R),1/(2*R),1),(0,0,0),'Object',(.5,.5,0));h=m.img(f'{TEX}/coin{k}.png',q,'EXTEND');lo,hi={'n':((.20,.185,.165),(.66,.635,.59)),'c':((.16,.065,.035),(.62,.34,.21)),'b':((.20,.13,.05),(.70,.55,.29))}[tone];gr=m.noise(420,6,.65);d=m.math('ADD',m.math('MULTIPLY',h,1.25),m.math('MULTIPLY',m.math('SUBTRACT',gr,.5),.55));c=m.mix(m.ramp(d,[(.02,0.),(.42,1.)]),lo,hi);c=m.mix(1,c,m.ramp(m.noise(130,4,.6,.6),[(.3,.72),(.7,1.06)]),'MULTIPLY');m.set(Base_Color=c,Metallic=1.,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',h,-.35),m.noise(260,5,.6)),[(.1,.24),(.62,.5)]),Normal=m.bump(h,1.,.00055));return m
def coin(k,tone,loc,rot,R=.0121):T=.0009;o=revolve(f'coin{k}',[(0,-T),(R*.90,-T),(R*.965,-T*1.12),(R,-T*.7),(R,T*.7),(R*.965,T*1.12),(R*.915,T*1.12),(R*.90,T),(R*.5,T),(0,T)],M_(f'coin{k}{tone}{R}',lambda:coin_mat(k,tone,R)),110);o.location=loc;o.rotation_euler=rot;return o
def shot_D():
    """the same small stack of coins in front of a bottle"""
    world('interior',.60,.34,0,(.92,.96,1.));slab(wood(1),y0=-1,y1=1.2);bottle((.022,.050,0),-.25,1,pills=6,s=1.05);R=random.Random(4)
    for x,y,n,t in((-.030,.006,5,'n'),(-.004,-.020,3,'b')):
        for i in range(n):coin((i+n)%2,t,(x+R.uniform(-.0008,.0008),y+R.uniform(-.0008,.0008),.0011+i*.00205),(0,0,R.uniform(0,6) if i<n-1 else -.15),.0122 if t=='n' else .0118)
    coin(1,'b',(.026,-.046,.0011),(0,0,-.10),.0122);coin(0,'n',(-.030,-.050,.0011),(0,0,-.22),.0122);capo((.072,.005,.0168),(rad(180),0,0));tb,cc=pastel();tablet((.062,-.030,.0020),(0,0,1),tb[0]);tablet((.058,-.012,.0020),(0,0,2),tb[0])
    crumbs(140,((-.12,.12),(-.09,.12)),dust(),0,(.0001,.0004),5);tumbler((-.085,.190,0),False,1.05);area((-.58,.24,.46),(0,.02,0),(.40,.6),8.5,WIN);area((.48,-.36,.26),(0,0,0),(.24,.3),2.2,WRM);area((.05,.8,.42),(0,.03,0),(.7,.25),5,(1,.92,.80));camera((-.046,-.256,.158),(.003,-.019,.002),50,5.0,(-.006,-.032,.004),-2);bokeh(24,(1.3,2.3),(-.3,.3),(.08,.5),21,[(1,.74,.44),(1,.86,.66)],(3,8),(.012,.022));PTS.update(coin=(-.004,-.030,.006),bottle=(.010,.034,.05))
# ---------------- pill box for seven days
def text3(s,size,loc,rot,mat):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=bpy.data.fonts.load('/home/user/ftm-studio/public/fonts/Inter-ExtraBold.ttf',check_existing=True);c.size=size;c.extrude=.00012;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;c.materials.append(mat.m);return o
def weekbox(loc,rz):
    e=empty(loc,(0,0,rz));W=.0235;D=.033;H=.0190;t=.0013;bd=M_('box',lambda:clear((.62,.80,.70),.16,(.80,.90,.84)));ld=M_('lid',lambda:clear((.72,.86,.78),.10,(.85,.93,.88)));ink=M_('ink',lambda:plain('ink',(.06,.13,.10),.5));P=[];L=W*7+t;tb,cc=pastel();R=random.Random(9);op={1:112,2:104,4:118}
    P.append(rbox('bt',(L,D,t),.0005,bd,3,(0,0,t/2)))
    for s in(-1,1):P.append(rbox('lw',(L,t,H),.0005,bd,3,(0,s*(D/2-t/2),H/2)))
    for i in range(8):P.append(rbox('cw',(t,D-.0008,H),.0004,bd,3,(-L/2+t/2+i*W,0,H/2)))
    for i,ch in enumerate('SMTWTFS'):
        x=-L/2+t/2+(i+.5)*W;h=empty((x,D/2-.0004,H+.0012),(rad(op.get(i,0)),0,0));h.parent=e;q=rbox('ld',(W-.0010,D+.0016,.0012),.0005,ld,3,(0,-D/2,0));lip=rbox('lp',(.010,.0022,.0016),.0005,ld,3,(0,-D-.0016,0));hg=tube('hg',[(-W/2+.002,0,0),(W/2-.002,0,0)],.0011,ld,14);tx=text3(ch,.0125,(0,-D/2,.0008),(0,0,0),ink)
        for o in(q,lip,hg,tx):o.parent=h
        sp=[(-.0050,-.0075),(.0050,-.0078),(-.0048,.0035),(.0050,.0040)];R.shuffle(sp)
        for k,(px,py) in enumerate(sp[:R.choice((2,3,3)) if i not in op else 3]):P.append(tablet((x+px,py,t+.0021),(0,0,R.uniform(0,3)),R.choice(tb)))
        a,b=R.choice(cc);P.append(capsule((x+R.uniform(-.002,.002),.0115 if 0 else R.uniform(-.001,.001),t+.0070),(0,rad(R.uniform(-5,5)),R.uniform(1.2,1.9)),a,b))
    for o in P:o.parent=e
    return e
def shot_E():
    """pill box, three lids open"""
    world('interior',.60,.32,0,(.92,.96,1.));slab(wood(1),y0=-1,y1=1.2);weekbox((.006,.004,0),rad(24));bottle((-.050,.105,0),.25,0,pills=5);tb,cc=pastel();bottle((.072,.140,0),-.3,2,pills=4)
    for p,m in(((-.046,-.056),0),((-.030,-.066),0),((-.070,-.060),1)):tablet((*p,.0020),(0,0,p[0]*50),tb[m])
    capsule((-.008,-.060,.0030),(0,0,.5),*cc[0]);crumbs(120,((-.12,.12),(-.09,.12)),dust(),0,(.0001,.0004),5);area((-.58,.24,.48),(0,.02,0),(.40,.6),9,WIN);area((.48,-.36,.26),(0,0,0),(.24,.3),2.4,WRM);area((.05,.8,.42),(0,.03,0),(.7,.25),5,(1,.92,.80));camera((.070,-.345,.215),(.012,.010,.034),48,4.8,(-.006,-.012,.015),-3);bokeh(24,(1.3,2.3),(-.3,.3),(.08,.5),15,[(1,.74,.44),(1,.86,.66)],(3,8),(.012,.022));PTS.update(box=(-.050,-.030,.019),open=(-.045,-.018,.01))
def shot_K():
    """pill box, closer from the left"""
    shot_E();recam((-.120,-.255,.165),(-.022,-.002,.030),58,9.0,(-.034,-.022,.016),2)
# ---------------- spilled bottle
def shot_F():
    """tablets and capsules that really fell out of a bottle"""
    world('interior',.60,.32,0,(.92,.96,1.));top=slab(wood(0),y0=-1,y1=1.2);tb,cc=pastel();R=random.Random(7);fl=rbox('xfl',(.6,.6,.02),.0001,plain('x',(1,1,1)),1,(0,0,-.010));b=bottle((.060,.036,.0168),0,1,cap=False);b.rotation_euler=(rad(90),0,rad(-52));bpy.context.view_layer.update();col=revolve('xcol',[(0,0),(.0165,0),(.0165,.066),(.0153,.066),(.0153,.0016),(0,.0016)],plain('x2',(1,1,1)),40);col.matrix_world=b.matrix_world.copy();I=[];ax=(b.matrix_world.to_3x3()@Vector((0,0,1))).normalized();o0=b.matrix_world.translation
    for k in range(20):q=o0+ax*(.006+.0028*k);I.append(tablet((q.x,q.y,q.z-.005+.005*(k%3)),(R.uniform(0,3),R.uniform(0,3),0),tb[0]))
    m=o0+ax*.088
    for k in range(95):
        c=R.random()<.24;p=(m.x+R.gauss(0,.013),m.y+R.gauss(0,.012),.010+k*.0026);r=(R.uniform(0,6),R.uniform(0,6),R.uniform(0,6));I.append(capsule(p,r,*cc[R.random()<.3]) if c else tablet(p,r,tb[0 if R.random()<.72 else R.choice((1,2))]))
    drop(I,[fl,col],90);capo((-.060,.060,.0168),(rad(180),0,0));bottle((-.085,.150,0),.3,0,pills=5);crumbs(260,((-.06,.05),(-.06,.04)),M_('tab',chalk),0,(.0001,.0006),5);area((-.56,.26,.46),(0,.0,0),(.38,.6),8.5,WIN);area((.48,-.36,.26),(0,0,0),(.24,.3),2.4,WRM);area((.05,.8,.42),(0,.03,0),(.7,.25),5,(1,.92,.80));camera((-.040,-.250,.150),(.006,.004,.030),50,4.5,(-.004,-.020,.008),3);bokeh(24,(1.3,2.3),(-.3,.3),(.08,.5),11,[(1,.74,.44),(1,.86,.66)],(3,8),(.012,.022));PTS.update(pills=(m.x-.01,m.y-.015,.010),bottle=tuple(o0+ax*.035+Vector((0,0,.016))))
def shot_L():
    """the heap, closer"""
    shot_F();recam((.090,-.165,.085),(-.004,-.012,.018),58,3.2,(-.006,-.022,.010),-3)
# ---------------- one tablet in four parts
def quarter(k,off,R=.0105,h=.0054,rz=0.):
    mt=M_('big',lambda:chalk((.82,.81,.77)));br=M_('brk',lambda:chalk((.84,.83,.79)));q=np.random.default_rng(k);zt=lambda r:h/2-.0011*np.clip((r/R-.80)/.20,0,1)**2;a0=k*math.pi/2;ph=q.uniform(0,6,8)
    import cv2
    def field(seed):
        n=np.random.default_rng(seed);o=np.zeros((128,256),np.float32);a=1.
        for c in(4,9,19,41,83):o+=a*cv2.resize(n.standard_normal((max(3,c//2+1),c)).astype(np.float32),(256,128),interpolation=cv2.INTER_CUBIC);a*=.56
        return o
    FL={0:field(k*2+50),3:field(k*2+51)};edge=lambda r,z,i:.00030*FL[i][np.clip(((z/h+.5)*127).astype(int),0,127),np.clip((r/R*255).astype(int),0,255)]
    def P3(r,th,z):return np.stack([r*np.cos(th),r*np.sin(th),z],1)
    G=[];gr=lambda d:.0010*np.exp(-(d/.0009)**2)
    def top(u,v):
        r=R*u;th=a0+(math.pi/2)*v;x,y=r*np.cos(th),r*np.sin(th);z=zt(r)-gr(np.abs(np.sin(th-a0))*r)-gr(np.abs(np.cos(th-a0))*r);return np.stack([x,y,z],1)
    G.append(grid('t',top,60,60,mt));G.append(grid('b',lambda u,v:P3(R*u,a0+math.pi/2*v,-zt(R*u)),30,30,mt));G.append(grid('r',lambda u,v:P3(R*np.ones_like(u),a0+math.pi/2*u,-zt(R)+(2*zt(R)-gr(np.sin(math.pi/2*u)*R)-gr(np.cos(math.pi/2*u)*R))*v),90,16,mt))
    for i,th0 in((0,a0),(3,a0+math.pi/2)):
        def face(u,v,th0=th0,i=i):
            r=R*u;zz=zt(r)-.0010;z=-zt(r)+(zz+zt(r))*v;n=edge(r,z,i)*np.clip(np.minimum(v,1-v)*8,0,1)*np.clip(np.minimum(u,1-u)*12,0,1);s=1 if i else -1;return np.stack([r*np.cos(th0)-s*n*np.sin(th0),r*np.sin(th0)+s*n*np.cos(th0),z],1)
        G.append(grid('f',face,90,50,br))
    e=empty((off[0],off[1],h/2+.0002),(0,0,rz))
    for o in G:o.parent=e;m=o.modifiers.new('s','SOLIDIFY');m.thickness=.00005
    return e
def shot_G():
    """one scored tablet, one quarter pushed aside"""
    world('interior',.60,.30,0,(.92,.96,1.));m=Mat('tray');m.set(Base_Color=m.mix(1,(.050,.095,.075),m.ramp(m.noise(30,5),[(.3,.8),(.7,1.15)]),'MULTIPLY'),Roughness=m.ramp(m.noise(40,6),[(.3,.34),(.7,.50)]),Normal=m.bump(m.noise(900,3),.10,.0002,m.bump(m.noise(20,3),.05,.003)));slab(m,y0=-1,y1=1.2);g=.0011;rz=rad(18);c,s=math.cos(rz),math.sin(rz)
    for k in range(4):
        d=(math.cos(k*math.pi/2+math.pi/4),math.sin(k*math.pi/2+math.pi/4));f=g if k!=2 else .0098;x,y=d[0]*f,d[1]*f
        quarter(k,(x*c-y*s,x*s+y*c),rz=rz-(.22 if k==2 else 0))
    crumbs(420,((-.022,.012),(-.022,.012)),M_('tab',chalk),0,(.00006,.0006),5);crumbs(90,((-.05,.05),(-.05,.05)),M_('tab',chalk),0,(.00005,.0003),9);bottle((-.030,.090,0),.2,0,pills=6);tb,cc=pastel();tablet((.040,.022,.0021),(0,0,1),tb[0]);capsule((.046,.036,.0030),(0,0,.9),*cc[0])
    area((-.42,.20,.34),(0,0,0),(.26,.4),5.0,WIN);area((.36,-.26,.20),(0,0,0),(.16,.2),1.6,WRM);area((.05,.55,.30),(0,.0,0),(.5,.2),2.6,(1,.92,.80));camera((.0238,-.133,.088),(-.001,-.002,.0042),58,5.6,(-.002,-.006,.005),-4);bokeh(22,(1.1,1.9),(-.3,.3),(.08,.5),31,[(1,.74,.44),(1,.86,.66)],(3,8),(.010,.020));PTS.update(q=(-.0095*c+.0095*s,-.0095*s-.0095*c,.0055))
# ---------------- notepad
def shot_H():
    """notepad, pencil, bottle"""
    world('interior',.60,.34,0,(.92,.96,1.));slab(wood(0),y0=-1,y1=1.2);pm=paper((.90,.89,.85),.6,.04,f'{TEX}/pad.png');wp=paper((.84,.83,.79),.6,.04);e=empty((0,0,0),(0,0,rad(7)));P=[rbox('bd',(.107,.148,.002),.0008,plain('bd',(.10,.20,.16),.6),3,(0,.0,.001))]
    for i in range(16):
        top=i==15;f=lambda u,v,i=i,top=top:np.stack([(u-.5)*.105+.0002*math.sin(i*5),(v-.5)*.146+.0002*math.cos(i*3),.0022+.00022*i+(.0060*np.maximum(0,.20-v)**1.3*np.maximum(0,u-.35)*6 if top else 0*u)],1);P.append(grid('pg',f,30 if top else 3,40 if top else 3,pm if top else wp))
    wr=chrome(.12)
    for i in range(21):
        x=-.049+i*.0049;P.append(tube('sp',[(x+.0022*math.sin(a*.15),.0735+.0042*math.cos(a),.0036+.0044*math.sin(a)) for a in np.linspace(-2.6,2.9,12)],.00055,wr,10))
    for o in P:o.parent=e
    pn=empty((.036,-.016,.0098),(0,rad(1.5),rad(62)));yl=plastic((.66,.30,.05),.30);wd=plain('wd',(.62,.42,.24),.7);gp=plain('gp',(.05,.05,.055),.3);al=steel(0,(.60,.58,.50),.3);er=plain('er',(.55,.22,.20),.8)
    for prof,mt,sg in(([(0,-.090),(.0007,-.0885),(.0011,-.085)],gp,30),([(.0011,-.085),(.0036,-.072)],wd,30),([(.0037,-.072),(.0037,.060),(0,.060)],yl,6),([(.0037,.058),(.0039,.059),(.0039,.070),(.0035,.071)],al,40),([(.0034,.070),(.0034,.078),(.0026,.080),(0,.0805)],er,30)):o=revolve('pcl',prof,mt,sg);o.rotation_euler=(0,rad(90),0);o.parent=pn;(o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)) if sg==6 else None)
    bottle((-.055,.135,0),.35,0,pills=5);bottle((-.012,.158,0),-.3,1,pills=4);tb,cc=pastel();tablet((-.078,.060,.0020),(0,0,1),tb[0]);capsule((-.072,.036,.0030),(0,0,.9),*cc[1]);tumbler((.085,.165,0),False);crumbs(120,((-.14,.14),(-.10,.14)),dust(),0,(.0001,.0004),5,lambda x,y:abs(x)<.06 and abs(y)<.08)
    area((-.62,.28,.52),(0,.02,0),(.42,.6),10.5,WIN);area((.50,-.38,.28),(0,0,0),(.24,.3),2.6,WRM);area((.05,.9,.45),(0,.03,0),(.7,.25),5,(1,.92,.80));camera((-.035,-.262,.235),(.000,.022,.018),48,4.2,(-.012,-.010,.006),2);bokeh(24,(1.3,2.3),(-.3,.3),(.12,.5),15,[(1,.74,.44),(1,.86,.66)],(3,8),(.012,.022));bpy.context.view_layer.update();PTS.update(b1=tuple(e.matrix_world@Vector((-.0255,.0215,.006))),b2=tuple(e.matrix_world@Vector((-.0255,-.015,.006))))
# ---------------- window in the snow
def shot_I():
    """two pens in a glass on a window sill, snow outside"""
    world('forest',.50,.62,3,(.80,.91,1.),.35);wh=plain('pt',(.68,.67,.62),.36,8);rbox('sill',(1.4,.24,.035),.006,wh,5,(0,.05,-.0175));rbox('fr',(1.4,.045,.050),.006,wh,5,(0,.205,.025))
    for x in(-.30,.135):rbox('mull',(.034,.036,1.2),.005,wh,4,(x,.205,.64))
    tumbler((.0,.0,0),False,1.05);p1=pen((.004,-.006,.106),(rad(20),rad(79),rad(20)));p2=pen((-.006,.012,.081),(rad(-75),rad(-81),rad(-15)));bottle((-.078,.060,0),.3,2,pills=5);tb,cc=pastel();tablet((.056,-.024,.0020),(0,0,1),tb[0]);tablet((.046,-.040,.0020),(0,0,2),tb[0])
    sn=Mat('snow');sn.set(Base_Color=(.80,.86,.93),Roughness=.55,Normal=sn.bump(sn.noise(300,5,.7),.7,.002,sn.bump(sn.noise(40,8,.72),.7,.01)));sn.p.inputs['Subsurface Weight'].default_value=.2;sn.p.inputs['Subsurface Radius'].default_value=(.012,.016,.022);sn.p.inputs['Subsurface Scale'].default_value=1.;grid('led',lambda u,v:np.stack([(u-.5)*1.6,.245+v*.16,.018+.030*np.sin(np.pi*np.clip(v*1.2,0,1))**.5+.008*np.sin(u*17)+.003*np.sin(u*70+v*9)],1),240,40,sn)
    R=random.Random(6);tr=plain('trunk',(.030,.024,.020),.85)
    for i in range(16):o=revolve('tr',[(R.uniform(.07,.16),-3),(R.uniform(.05,.11),6)],tr,20);o.location=(R.uniform(-3.5,3.5),R.uniform(4.5,9),0)
    grid('ground',lambda u,v:np.stack([(u-.5)*30,1.2+v*18,-.8+.12*np.sin(u*40)+.1*np.sin(v*30+u*9)],1),120,80,sn);crumbs(100,((-.2,.2),(-.06,.17)),dust(),0,(.00012,.0005),5);area((-.55,.80,.65),(0,0,.05),(.6,.6),11,(.86,.93,1.));area((.55,-.50,.40),(0,0,.06),(.35,.5),4.2,(1,.80,.58));area((-.55,-.40,.30),(0,0,.06),(.2,.5),2.2,(.9,.95,1.));camera((.060,-.420,.150),(.002,.0,.084),48,3.0,(.0,-.030,.060),-1.5);bokeh(16,(5.,8.),(-.35,.35),(-.05,.10),6,[(1,.66,.34),(1,.72,.42)],(7,18),(.03,.05));PTS.update(pen=(.0,-.02,.120),glass=(.0,-.036,.05))
EXP=dict(A=-.15,Z=-.15,B=-.10,C=-.05,D=-.10,E=-.10,K=-.10,F=-.05,L=-.05,G=.05,H=-.15,I=-.10)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,EXP[s]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));bpy.context.scene.render.threads_mode='FIXED';bpy.context.scene.render.threads=int(os.environ.get('TH','4'));import time;t0=time.time();globals()['shot_'+s]();bpy.context.view_layer.update();S=bpy.context.scene;print('built',round(time.time()-t0,1))
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
