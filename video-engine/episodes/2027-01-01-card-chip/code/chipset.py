"""Prototype: a bank card's contact plate and the silicon city under it. 1 unit = 5 mm for the plate; the city is not to scale."""
from kit import *
import cv2
GOLD=(1.,.66,.26)
def gold(name='gold',rough=(.16,.30)):
    m=Mat(name);n=m.noise(3.2,6,.62,.3);f=m.noise(60,3,.6,0,m.co((1,9,1)));m.set(Base_Color=m.ramp(n,[(.3,(.88,.42,.12)),(.68,(1.,.575,.205))]),Metallic=1.,Roughness=m.ramp(f,[(.3,rough[0]),(.7,rough[1])]),Normal=m.bump(f,.05,.003));return m
def plastic(name,col,glow=.05,rough=.30):
    m=Mat(name);n=m.noise(240,2,.5);m.set(Base_Color=col,Roughness=rough,Coat_Weight=.35,Coat_Roughness=.15,Emission_Color=col,Emission_Strength=glow,Normal=m.bump(n,.06,.002));return m
def silicon(name,path,mask=None,k=0.):
    """mirror-dark silicon: thin-film colours that turn with the viewing angle, drawn floor plan, lit tracks"""
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='EXTEND';m.l.new(m.tc.outputs['UV'],i.inputs[0])
    lw=m.n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.4;w=m.noise(.9,3,.5);a=m.math('FRACT',m.math('ADD',m.math('MULTIPLY',lw.outputs['Facing'],1.5),m.math('MULTIPLY',w,1.4)))
    film=m.ramp(a,[(0,(.10,.03,.42)),(.18,(.02,.20,.62)),(.36,(.0,.46,.42)),(.52,(.36,.52,.08)),(.68,(.86,.36,.05)),(.84,(.72,.06,.36)),(1,(.10,.03,.42))])
    c=m.mix(.62,i.outputs[0],film,'OVERLAY');m.set(Base_Color=c,Metallic=.92,Roughness=.20,Normal=m.bump(i.outputs[0],.25,.01));return m
def plan(path,n=2600,seed=5):
    """floor plan of a chip as a picture: memory fields, sea of gates, wide tracks"""
    R=np.random.default_rng(seed);I=np.full((n,n,3),(40,26,30),np.uint8)
    def field(x0,y0,x1,y1,p,c,j=18):
        for y in range(y0,y1-p,p):
            for x in range(x0,x1-p,p):q=int(R.integers(-j,j));cv2.rectangle(I,(x+2,y+2),(x+p-3,y+p-3),tuple(int(np.clip(v+q,0,255)) for v in c),-1)
    def gates(x0,y0,x1,y1,c):
        for y in range(y0,y1,14):
            x=x0
            while x<x1:w=int(R.integers(8,46));q=int(R.integers(-40,50));cv2.rectangle(I,(x,y),(min(x1,x+w-3),y+9),tuple(int(np.clip(v+q,0,255)) for v in c),-1);x+=w
    field(140,140,1180,1180,26,(150,96,60));field(1340,140,2460,820,20,(96,130,60));gates(1340,900,2460,1760,(140,80,130));field(140,1340,900,2460,34,(60,110,170));gates(1000,1860,2460,2460,(130,110,70));gates(980,1300,1280,1760,(90,90,150))
    for k in range(150):
        x=int(R.integers(80,n-80));y=int(R.integers(80,n-80));L=int(R.integers(200,1200))
        cv2.line(I,(x,y),(min(n-60,x+L),y) if k%2 else (x,min(n-60,y+L)),(170,190,220),2)
    cv2.imwrite(path,I)
# contact positions of ISO 7816-2, seen from the front: left column C1..C4, right column C5..C8
PAD={1:(-1,3),2:(-1,1),3:(-1,-1),4:(-1,-3),5:(1,3),6:(1,1),7:(1,-1),8:(1,-3)}
def outline(k,W=2.52,H=2.28,g=.035):
    """pad outlines of a typical eight-contact plate: pads outside, one tongue in the middle belongs to C5 (ground)"""
    sx,row=PAD[k];y=row*H/8;x0,x1=(.36,W/2);p=[(x0,-H/8+g/2),(x1,-H/8+g/2),(x1,H/8-g/2),(x0,H/8-g/2)];return [(sx*x,y+q) for x,q in p]
def padmesh(name,P,th,mat,bev=.014):
    bm=bmesh.new();a=[bm.verts.new((x,y,0)) for x,y in P]
    if sum((P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1]) for i in range(len(P)))<0:a=a[::-1]
    f=bm.faces.new(a);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,th));v=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>th*.5];bmesh.ops.bevel(bm,geom=v,offset=.07,segments=5,profile=.5,affect='EDGES')
    top=[e for e in bm.edges if min(e.verts[0].co.z,e.verts[1].co.z)>th*.98 and len(e.link_faces)==2 and e.calc_face_angle(0)>.8];bmesh.ops.bevel(bm,geom=top,offset=bev,segments=3,profile=.6,affect='EDGES');return finish(bm,name,mat,True,40)
def tower(name,col,fn,f=(9.,16.),base=(.030,.030,.045),lit=.42,film=True,k=1.):
    """dark polished block with lit windows; every block and window has its own random number, fn(t) = how awake"""
    m=Mat(name);g=m.n.new('ShaderNodeNewGeometry');N=m.n.new('ShaderNodeSeparateXYZ');m.l.new(g.outputs['True Normal'],N.inputs[0]);P=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],P.inputs[0]);r=m.n.new('ShaderNodeAttribute');r.attribute_name='rnd';r=r.outputs['Fac']
    up=m.math('GREATER_THAN',m.math('ABSOLUTE',N.outputs[2]),.5);sx=m.math('GREATER_THAN',m.math('ABSOLUTE',N.outputs[0]),.5);u=m.mix(sx,P.outputs[0],P.outputs[1]);u=m.math('MULTIPLY',u,f[0]*2);z=m.math('MULTIPLY',P.outputs[2],f[1]*2)
    cell=m.n.new('ShaderNodeCombineXYZ');m.l.new(m.math('FLOOR',u),cell.inputs[0]);m.l.new(m.math('FLOOR',z),cell.inputs[1]);m.l.new(m.math('MULTIPLY',r,97.),cell.inputs[2]);wn=m.n.new('ShaderNodeTexWhiteNoise');m.l.new(cell.outputs[0],wn.inputs[0]);on=m.math('LESS_THAN',wn.outputs[0],lit)
    fu,fz=m.math('FRACT',u),m.math('FRACT',z);w=m.math('MULTIPLY',m.math('MULTIPLY',m.math('GREATER_THAN',fu,.22),m.math('LESS_THAN',fu,.80)),m.math('MULTIPLY',m.math('GREATER_THAN',fz,.30),m.math('LESS_THAN',fz,.72)));w=m.math('MULTIPLY',m.math('MULTIPLY',w,on),m.math('SUBTRACT',1.,up))
    v=m.n.new('ShaderNodeValue');ANIM.append((v.outputs[0],lambda t:dict(em=fn(t))));late=m.math('MULTIPLY',m.math('SUBTRACT',v.outputs[0],m.math('MULTIPLY',r,.6)),2.6,True)      # blocks wake one after another
    e=m.math('MULTIPLY',m.math('MULTIPLY',w,late),m.math('ADD',2.2*k,m.math('MULTIPLY',wn.outputs[0],4.*k)));lw=m.n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.4;a=m.math('FRACT',m.math('ADD',m.math('MULTIPLY',lw.outputs['Facing'],1.3),m.math('MULTIPLY',r,.55)))
    f_=m.ramp(a,[(0,(.10,.03,.42)),(.2,(.02,.16,.60)),(.4,(.0,.40,.40)),(.58,(.30,.42,.10)),(.76,(.76,.26,.10)),(.9,(.60,.05,.40)),(1,(.10,.03,.42))]);m.set(Base_Color=m.mix(m.math('MULTIPLY',up,.85),base,f_) if film else base,Metallic=.85,Roughness=.17,Emission_Color=col,Emission_Strength=e);m.m.cycles.emission_sampling='NONE';return m
DIST=[('mem',-2.75,2.35,4.3,4.6,.17,(.10,.22),(.05,.95,.55)),('sea',2.4,3.15,4.6,3.0,.145,(.10,.42),(.50,.22,1.)),('cpu',2.35,-.55,4.4,3.7,.21,(.18,1.05),(.75,.80,1.)),('pow',-3.1,-2.55,3.4,4.3,.36,(.18,.52),(1.,.42,.05)),('io',1.7,-3.75,5.6,1.9,.18,(.08,.34),(1.,.16,.34))]
def city(z=0.,S=1.,wake=lambda t,k:1.,seed=3,dens=1.,win=1.):
    """districts of blocks on the silicon floor; wake(t,k) = how awake district k is"""
    R=random.Random(seed);os.makedirs(TEX,exist_ok=True);p=TEX+'plan.png'
    if not os.path.exists(p):plan(p)
    quad('die',10.4*S,10.4*S,(0,0,z),(0,0,0),silicon('sil',p))
    for k,(n,cx,cy,w,h,pt,hh,col) in enumerate(DIST):
        a=[];nx,ny=int(w/pt),int(h/pt);src=box('s',(1,1,1),(0,0,.5),None,.035,2)
        for i in range(nx):
            for j in range(ny):
                if n!='mem' and R.random()>.93*dens:continue
                x,y=cx-w/2+(i+.5)*pt,cy-h/2+(j+.5)*pt;c=math.exp(-((x-cx)**2+(y-cy)**2)/(.16*(w*w+h*h)));H=hh[0]+(hh[1]-hh[0])*(R.random()**2.4*(.35+.9*c)+.22*c);H=hh[0]*R.choice((1.,1.,1.25)) if n=='mem' else H;q=pt*(.80 if n=='mem' else R.uniform(.62,.90));a.append(Matrix.Translation((x*S,y*S,z))@Matrix.Diagonal((q*S,q*S*(1 if n=='mem' else R.uniform(.7,1)),H*S,1)))
        merge('c'+n,src,a,tower('b'+n,col,lambda t,k=k:1.6*wake(t,k),(win*(5 if n!='pow' else 3.2)/S,win*(9 if n!='pow' else 6)/S),lit=(.62,.45,.50,.55,.55)[k]),True,k);bpy.data.objects.remove(src)
    for k in range(60):                                    # tracks of light between the districts
        x,y=R.uniform(-4.8,4.8),R.uniform(-4.8,4.8);l=R.uniform(.8,3.6);v=R.random()<.5;col=DIST[k%5][7];box('tr',(l*S,.014*S,.010*S) if v else (.014*S,l*S,.010*S),(x*S,y*S,z+.008*S),live('t%d'%k,col,lambda t,k=k:5*wake(t,k%5)),0)
def wires(n=7,S=1.,z=0.,r=.035,side=-1):
    """hair-thin gold wires, here as big as bridges, from the edge of the chip up and out"""
    g=gold('gw',(.10,.18));W=[]
    for k in range(n):
        x=-4.2+8.4*k/(n-1);P_=[(x,side*4.75,z+.02),(x,side*4.78,z+.9),(x*1.08,side*5.5,z+2.1),(x*1.22,side*7.2,z+2.2),(x*1.42,side*9.6,z+.9),(x*1.5,side*10.6,z-.4)];from lib import tube
        W.append(tube('w%d'%k,[tuple(q*S for q in p) for p in P_],r*S,g,16));b=cyl('ball%d'%k,.13*S,.07*S,(x*S,side*4.75*S,z),g,.03*S,32);W.append(b)
    return W
def hatch(t0=0.,open_=lambda t:0.,z=0.):
    """gold contact plate as a double door: left contacts slide left, right contacts slide right"""
    g=gold();L=[]
    for k in PAD:
        o=padmesh('pad%d'%k,outline(k),.05,g);sx=PAD[k][0];move(o,lambda t,sx=sx,k=k:dict(loc=(sx*1.02*open_(t-.03*(k%4)),0,z+.03*min(1,8*open_(t-.03*(k%4)))),rot=(0,0,0)));L.append(o)
    c=padmesh('mid',[(-.30,-1.14),(.30,-1.14),(.30,1.14),(-.30,1.14)],.05,g);move(c,lambda t:dict(loc=(0,2.3*open_(t-.02),z+.03*min(1,8*open_(t-.02)))));L.append(c);return L
