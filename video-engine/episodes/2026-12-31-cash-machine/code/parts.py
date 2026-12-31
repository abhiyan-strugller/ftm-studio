"""Machine parts used in more than one scene. One unit = 10 cm, so a note is 1.56 x 0.667."""
from kit import *
from lib import grid
NW,NH=1.56,.667;TINT={5:(.42,.62,1.),10:(.60,.42,1.),20:(.38,.90,.56),50:(1.,.42,.46),100:(1.,.60,.20)}
CY,GR,RD,AM,VI=(.03,.72,1.),(.05,1.,.32),(1.,.035,.02),(1.,.36,.02),(.45,.12,1.)
def P(n,p,o=None):PTS[n]=(o,p)
def rubber(name='rub'):
    m=Mat(name);n=m.noise(9,4,.6);m.set(Base_Color=(.012,.013,.016),Roughness=m.ramp(n,[(.3,.16),(.7,.34)]),Coat_Weight=.6,Coat_Roughness=.12,Normal=m.bump(m.noise(70,2),.05,.004));return m
def dsteel(name='dst',col=(.24,.27,.32),brush=(1.5,60,60),rough=(.18,.36)):return steel(name,col,rough,brush,6,.05)
def clear(name='clr',tint=(.62,.90,1.),a=.16,rough=.05):
    """thin clear cover: mostly see-through, shiny on top"""
    m=Mat(name);m.set(Base_Color=tint,Roughness=rough,Metallic=0.);tr=m.n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*[1-(1-x)*.35 for x in tint],1);mx=m.n.new('ShaderNodeMixShader');fr=m.n.new('ShaderNodeLayerWeight');fr.inputs[0].default_value=.35;f=m.math('ADD',m.math('MULTIPLY',fr.outputs['Facing'],.45),a);m.l.new(f,mx.inputs[0]);m.l.new(tr.outputs[0],mx.inputs[1]);m.l.new(m.p.outputs[0],mx.inputs[2]);m.l.new(mx.outputs[0],m.o.inputs[0]);return m
def paper(den,glow=.10,two=False):
    """two=True: the back is printed the right way round as well (seen from behind, a plain picture is mirrored)"""
    m=Mat('pap%d'%den);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(TEX+'note%d.png'%den,check_existing=True);i.extension='EXTEND';uv=m.tc.outputs['UV']
    if two:
        g=m.n.new('ShaderNodeNewGeometry');x=m.n.new('ShaderNodeSeparateXYZ');y=m.n.new('ShaderNodeCombineXYZ');m.l.new(uv,x.inputs[0]);q=m.math('ADD',x.outputs[0],m.math('MULTIPLY',g.outputs['Backfacing'],m.math('SUBTRACT',1.,m.math('MULTIPLY',x.outputs[0],2.))));m.l.new(q,y.inputs[0]);m.l.new(x.outputs[1],y.inputs[1]);uv=y.outputs[0]
    m.l.new(uv,i.inputs[0]);m.set(Base_Color=i.outputs[0],Roughness=.55,Emission_Color=i.outputs[0],Emission_Strength=glow,Normal=m.bump(m.noise(26,4,.6),.10,.012));return m
def noteo(name,mat,curl=None,lead='long',nu=26,nv=12):
    """one note in the XY plane, face up. lead='short': X is the short side (for paths)"""
    c=curl or (lambda x,y:0*x)
    if lead=='long':f=lambda u,v:np.stack([(u-.5)*NW,(v-.5)*NH,c(u-.5,v-.5)],1);return grid(name,f,nu,nv,mat)
    o=grid(name,lambda u,v:np.stack([(u-.5)*NH,(v-.5)*NW,c(u-.5,v-.5)],1),nu,nv,mat);L=o.data.uv_layers[0].data;q=np.empty(len(L)*2,np.float32);L.foreach_get('uv',q);q=q.reshape(-1,2);L.foreach_set('uv',np.stack([1-q[:,1],q[:,0]],1).ravel().astype(np.float32));return o
def flexible(o,c):
    """second shape of a note, bent by c(x,y); move() blends to it with flex=0..1"""
    o.shape_key_add(name='flat');k=o.shape_key_add(name='bent')
    for v,p in zip(o.data.vertices,k.data):p.co=(v.co.x,v.co.y,v.co.z+float(c(v.co.x/NW,v.co.y/NH)))
    return o
def edges(den):
    m=Mat('edg%d'%den);a=m.n.new('ShaderNodeAttribute');a.attribute_name='rnd';t=TINT[den];d=tuple(x*.34 for x in t);h=tuple(.45+.55*x for x in t);m.set(Base_Color=m.ramp(a.outputs['Fac'],[(0,d),(.35,t),(.8,h),(1,(.95,.96,.90))]),Roughness=.7);return m
def block(name,den,depth,n=70,seed=1,jit=.007,face=True):
    """a pack of notes standing on its long side; front face at y=0 looking to -Y, pack goes back along +Y. bottom at z=0"""
    R=random.Random(seed);e=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(e);th=depth/n;src=box('src',(NW,th*.86,NH),(0,0,0),None,0)
    o=merge(name+'m',src,[Matrix.Translation((R.uniform(-jit,jit),th*(k+.5),NH/2+R.uniform(-jit,jit)*.8)) for k in range(n)],edges(den),True,seed);bpy.data.objects.remove(src);o.parent=e
    if face:q=noteo(name+'f',paper(den),nu=3,nv=3);q.parent=e;q.rotation_euler=(math.pi/2,0,0);q.location=(0,-.004,NH/2)
    return e
def roller(name,r,w,mat,hub,n=18,depth=.045,bolts=6):
    """grooved rubber wheel on the X axis, centre at the origin; looks the same every 360/6 degrees"""
    bm=bmesh.new();K=8;R=[]
    for i in range(n*K):
        f=(i%K)/K;R.append(r*(1-(depth if f<.22 else 0)))
    b=r*.05;rows=[(-w/2,-b),(-w/2+b,0),(w/2-b,0),(w/2,-b)];V=[[bm.verts.new((x,(q+d)*math.cos(2*math.pi*i/(n*K)),(q+d)*math.sin(2*math.pi*i/(n*K)))) for i,q in enumerate(R)] for x,d in rows]
    for a,c in zip(V,V[1:]):
        for i in range(n*K):j=(i+1)%(n*K);bm.faces.new((a[i],a[j],c[j],c[i]))
    bm.faces.new(V[0]);bm.faces.new(V[-1]);o=finish(bm,name,mat,True,40)
    for s in(-1,1):
        h=cyl(name+'h',r*.62,.012,(s*(w/2-.002),0,0),hub,.004,48,(0,s*math.pi/2,0));h.parent=o;h2=cyl(name+'c',r*.20,.05,(s*(w/2-.002),0,0),hub,.008,32,(0,s*math.pi/2,0));h2.parent=o
        for k in range(bolts):a=2*math.pi*k/bolts;q=cyl(name+'b',r*.075,.018,(s*(w/2+.008),r*.42*math.cos(a),r*.42*math.sin(a)),mat,.003,12,(0,s*math.pi/2,0));q.parent=o
    return o
def shaft(r,x0,x1,y,z,mat):return cyl('shaft',r,x1-x0,(x0,y,z),mat,.004,40,(0,math.pi/2,0))
def screw(loc,mat,r=.035,rot=(math.pi/2,0,0),slot=None):
    o=cyl('scr',r,r*.5,loc,mat,r*.15,24,rot);return o
def glow(size,loc,col,k=8,rot=(0,0,0),name='glw'):return box(name,size,loc,emit(name+'%d'%random.randrange(10**6),col,k),0,rot=rot)
def cassette(den,notes=None,z=0,x=0,y=0,depth=1.5,lit=True,fill=1.,label=True,col=None):
    """money box: steel frame, clear front with the first note behind it, label strip, coloured light line"""
    notes=notes or den;L=[];st=dsteel('cst%d'%random.randrange(10**6));H=.92;W=1.86
    L+=[box('cb',(W,depth+.2,.05),(x,y+depth/2,z+.025),st,.012),box('ct',(W,depth+.2,.045),(x,y+depth/2,z+H-.02),st,.012)]+[box('cs',(.07,depth+.2,H),(x+s*(W/2-.035),y+depth/2,z+H/2),st,.012) for s in(-1,1)]
    b=block('blk',notes,depth*fill,int(60*fill),seed=den+int(z*10)+90);b.location=(x,y+.03,z+.075);L.append(b)
    L.append(box('cf',(W-.14,.012,H-.10),(x,y-.05,z+H/2),clear('cf%d'%random.randrange(10**6),tuple(.5+.5*q for q in TINT[den]),.05),0))
    if label:q=quad('lb',.40,.206,(x-.60,y-.085,z+.135),(math.pi/2,0,0),picture('lb%d%d'%(den,random.randrange(10**6)),TEX+'b%d.png'%den,.35,.5));L+=[q,box('lbb',(.44,.03,.24),(x-.60,y-.066,z+.135),st,.01)]
    if lit:L.append(glow((W-.16,.02,.022),(x,y-.075,z+H-.055),col or TINT[den],9))
    return L
def path(name,pts):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    c.twist_mode='MINIMUM';o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);return o
def ride(o,cu):m=o.modifiers.new('c','CURVE');m.object=cu;m.deform_axis='POS_X';return o
def sample(ctrl,n=140):
    from lib import smooth_prof
    p=np.array(ctrl,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3];m=max(2,int(np.linalg.norm(c-b)/.03))
        for k in range(m):t=k/m;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[-1]);return [tuple(x) for x in o]
