"""Props of this film: the coral SPECIMEN card with its real contact plate, the counter at night, reader, cup, phone, copper loop, and a city that wakes as one wave of light."""
from chipset import *
import cairocffi as C;from lib import smooth_prof,tube,grid
from fonts import font
CORAL=(.82,.105,.055);OR=(1.,.33,.05);WHT=(1.,.93,.82);MAG=(1.,.06,.50);LIM=(.50,1.,.06);VIO=(.40,.12,1.)
CW,CH,TH=17.12,10.8,.17;CX,CY=5.55,-.62        # card in units of 5 mm, origin = middle of the gold plate
HOOK=[]                                      # fn(t) called before every picture (for things that bend)
def P(name,p,o=None):PTS[name]=(o,p)
def empty(fn=None,parent=None):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.parent=parent
    if fn:move(e,fn)
    return e
def kid(o,e):o.parent=e;return o
# ---------------- drawings
def canvas(w,h):s=C.ImageSurface(C.FORMAT_ARGB32,w,h);return s,C.Context(s)
def text(c,s,x,y,z,f='sb',col=(1,1,1,1),al=0):
    c.set_font_face(font(f));c.set_font_size(z);w=c.text_extents(s)[4];c.move_to(x-w*al,y);c.set_source_rgba(*col);c.show_text(s);return w
def art():
    """front and back of our own invented card, screens, paper"""
    os.makedirs(TEX,exist_ok=True);w,h=2568,1620
    if not os.path.exists(TEX+'front.png'):
        s,c=canvas(w,h);g=C.LinearGradient(0,0,w,h);g.add_color_stop_rgb(0,.97,.42,.32);g.add_color_stop_rgb(.55,.93,.30,.24);g.add_color_stop_rgb(1,.80,.17,.20);c.set_source(g);c.paint()
        for k in range(26):c.new_path();c.arc(w*.90,h*1.05,120+k*62,0,7);c.set_line_width(3+k*.25);c.set_source_rgba(1,.86,.70,.19-.004*k);c.stroke()
        text(c,'SPECIMEN',w-130,230,118,'rd',(1,.93,.86,.95),1)
        for q in range(4):
            for i in range(4):c.new_path();c.arc(250+q*470+i*92,1090,26,0,7);c.set_source_rgba(1,.93,.86,.92);c.fill()
        text(c,'invented card, not real',170,1400,86,'rr',(1,.93,.86,.9));s.write_to_png(TEX+'front.png')
        for nm,st in(('back',1),('clean',0)):
            s,c=canvas(w,h);g=C.LinearGradient(0,0,w,h);g.add_color_stop_rgb(0,.93,.34,.27);g.add_color_stop_rgb(1,.80,.19,.20);c.set_source(g);c.paint()
            if st:c.rectangle(0,140,w,380);c.set_source_rgb(.035,.033,.035);c.fill()
            c.rectangle(130,700,1500,230);c.set_source_rgb(.90,.87,.82);c.fill();text(c,'SPECIMEN',190,860,130,'rr',(.45,.40,.38,.9));s.write_to_png(TEX+nm+'.png')
        s,c=canvas(w,h);g=C.LinearGradient(0,0,w,h);g.add_color_stop_rgb(0,.93,.34,.27);g.add_color_stop_rgb(1,.80,.19,.20);c.set_source(g);c.paint();s.write_to_png(TEX+'plain.png')
        s,c=canvas(1280,860);c.set_source_rgb(.030,.012,.006);c.paint();text(c,'coffee',640,190,110,'rr',(1,.62,.30,1),.5);text(c,'$4.50',640,520,330,'rd',(1,.93,.82,1),.5);text(c,'our example',640,720,84,'rr',(1,.62,.30,.9),.5);s.write_to_png(TEX+'price.png')
        s,c=canvas(1280,860);c.set_source_rgb(.030,.012,.006);c.paint();text(c,'tap',640,500,280,'rd',(1,.62,.30,1),.5);s.write_to_png(TEX+'tap.png')
        s,c=canvas(1280,860);c.set_source_rgb(.030,.012,.006);c.paint();text(c,'insert',640,500,280,'rd',(1,.62,.30,1),.5);s.write_to_png(TEX+'insert.png')
        s,c=canvas(1000,1300);c.set_source_rgb(.95,.93,.88);c.paint();text(c,'who pays?',90,230,150,'rd',(.12,.10,.10,1))
        for k in range(5):c.rectangle(90,380+k*110,(560,430,610,500,380)[k],26);c.set_source_rgba(.2,.18,.18,.35);c.fill();c.rectangle(770,380+k*110,140,26);c.fill()
        c.rectangle(90,950,820,8);c.set_source_rgb(.2,.18,.18);c.fill();text(c,'fake card',90,1090,96,'rr',(.12,.10,.10,1));text(c,'bill',910,1090,96,'rd',(.80,.17,.12,1),1);text(c,'SPECIMEN',90,1230,70,'rr',(.2,.18,.18,.6));s.write_to_png(TEX+'bill.png')
def billpic():
    """the paper that asks who pays: wide and short, everything on it large enough to read on a phone"""
    f=TEX+'bill2.png'
    if not os.path.exists(f):
        s,c=canvas(1300,783);c.set_source_rgb(.95,.93,.88);c.paint();text(c,'who pays?',80,250,215,'rd',(.12,.10,.10,1));c.rectangle(80,340,1140,10);c.set_source_rgb(.2,.18,.18);c.fill();text(c,'fake card',80,500,128,'rr',(.12,.10,.10,1));text(c,'bill',1220,500,128,'rd',(.80,.17,.12,1),1)
        c.rectangle(80,570,1140,6);c.set_source_rgba(.2,.18,.18,.45);c.fill();text(c,'SPECIMEN',80,695,88,'rr',(.2,.18,.18,.72));s.write_to_png(f+'.tmp.png');os.replace(f+'.tmp.png',f)
    return f
def backpic():
    """the back of the card for the stripe shot: the word sits at the far end of the strip, clear of the captions"""
    f=TEX+'back13.png';w,h=2568,1620
    if not os.path.exists(f):
        s,c=canvas(w,h);g=C.LinearGradient(0,0,w,h);g.add_color_stop_rgb(0,.93,.34,.27);g.add_color_stop_rgb(1,.80,.19,.20);c.set_source(g);c.paint();c.rectangle(0,140,w,380);c.set_source_rgb(.035,.033,.035);c.fill();c.rectangle(130,700,1500,230);c.set_source_rgb(.90,.87,.82);c.fill();text(c,'SPECIMEN',1262,842,70,'rd',(.40,.36,.34,.9));s.write_to_png(f+'.tmp.png');os.replace(f+'.tmp.png',f)
    return f
# ---------------- materials
def cardskin(name,path,glow=.03,coat=.45,rough=.30,dim=1.):
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='EXTEND';m.l.new(m.tc.outputs['UV'],i.inputs[0]);n=m.noise(34,4,.7);n2=m.noise(.55,3,.5);m.set(Base_Color=m.mix(1.,i.outputs[0],m.ramp(m.math('ADD',m.math('MULTIPLY',n,.5),m.math('MULTIPLY',n2,.5)),[(.34,(.52*dim,.40*dim,.42*dim)),(.64,(dim,dim,dim))]),'MULTIPLY'),Roughness=rough,Coat_Weight=coat,Coat_Roughness=.12,Normal=m.bump(n,.16,.006),Emission_Color=i.outputs[0],Emission_Strength=glow);return m
def walnut(name='walnut',s=1.,bright=1.):
    m=Mat(name);v=m.co((.05*s,.62*s,.3*s));a=m.noise(1.,6,.62,1.6,v);b=m.noise(6.,4,.6,.4,m.co((.10*s,2.2*s,1)));k=lambda c:tuple(x*bright for x in c)
    d=m.mix(.35,m.ramp(a,[(.30,k((.030,.012,.006))),(.48,k((.105,.044,.020))),(.62,k((.20,.090,.040))),(.74,k((.085,.034,.016)))]),m.ramp(b,[(.3,k((.02,.009,.005))),(.7,k((.22,.10,.045)))]));m.set(Base_Color=d,Roughness=m.ramp(b,[(.3,.24),(.7,.40)]),Coat_Weight=.35,Coat_Roughness=.10,Normal=m.bump(b,.10,.02/s));return m
def ceramic(name='ceramic',col=(.70,.62,.52)):m=Mat(name);return m.set(Base_Color=col,Roughness=.16,Coat_Weight=.6,Coat_Roughness=.05)
def soft(name,col,rough=.42,glow=0.):m=Mat(name);n=m.noise(18,3,.6);return m.set(Base_Color=col,Roughness=rough,Coat_Weight=.15,Coat_Roughness=.25,Normal=m.bump(n,.03,.004),Emission_Color=col,Emission_Strength=glow)
def livepic(name,path,fn,rough=.25):
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='EXTEND';m.l.new(m.tc.outputs['UV'],i.inputs[0]);v=m.n.new('ShaderNodeValue');ANIM.append((v.outputs[0],lambda t:dict(em=fn(t))));m.set(Base_Color=(.01,.01,.012),Roughness=rough,Emission_Color=i.outputs[0],Emission_Strength=v.outputs[0]);return m
def parcel(name,col,k=1.):
    """a parcel of light: deep colour in the middle, burning at the edges"""
    m=Mat(name);lw=m.n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;e=m.ramp(lw.outputs['Facing'],[(0,.42*k),(.45,.75*k),(1,3.4*k)]);m.set(Base_Color=tuple(.35*x for x in col),Roughness=.22,Coat_Weight=.5,Emission_Color=col,Emission_Strength=e);return m
# ---------------- shapes
def slab(name,w,h,th,r,top,side,bottom=None,bev=.02,seg=10,e=None,loc=(0,0,0)):
    """rounded plate, bottom at z=0; the pictures are laid flat over the top and the bottom"""
    pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(seg+1):a=math.radians(a0+90*k/seg);pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    n=len(pts);V=[];rings=[(0+bev,0),(0,bev*.0),(0,bev),(0,th-bev),(bev*.3,th-bev*.3),(bev,th)];off=lambda d:[(x*(1-2*d/w),y*(1-2*d/h)) for x,y in pts]
    rings=[(bev,0.),(bev*.3,bev*.3),(0.,bev),(0.,th-bev),(bev*.3,th-bev*.3),(bev,th)]
    for d,z in rings:V+=[(x,y,z) for x,y in off(d)]
    F=[tuple(range(n))[::-1]];mi=[2]
    for q in range(len(rings)-1):
        for i in range(n):j=(i+1)%n;F.append((q*n+i,q*n+j,(q+1)*n+j,(q+1)*n+i));mi.append(1)
    F.append(tuple((len(rings)-1)*n+i for i in range(n)));mi.append(0)
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for m in(top,side,bottom or side):me.materials.append(mm(m))
    me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',[1<=k<len(F)-1 for k in range(len(F))])
    L=me.uv_layers.new();idx=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',idx);A=np.array(V);uv=np.stack([A[:,0]/w+.5,A[:,1]/h+.5],1)[idx]
    for p,m_ in zip(me.polygons,mi):
        if m_==2:
            for l in p.loop_indices:uv[l,0]=1-uv[l,0]
    L.data.foreach_set('uv',uv.astype(np.float32).ravel());o.location=loc
    if e:o.parent=e
    return o
def pathtube(name,pts,r,mat,s2=10):
    """tube along a dense path; every point knows how far along the path it lies (attribute u)"""
    A=np.array(pts,float);n=len(A);d=np.gradient(A,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;up=np.array([0,0,1.]);V=[];F=[];ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))];ln/=ln[-1]
    nrm=np.cross(up,d[0]) if abs(d[0][2])<.95 else np.array([1.,0,0]);nrm/=np.linalg.norm(nrm)
    for i in range(n):
        nrm=nrm-d[i]*nrm.dot(d[i]);nrm/=np.linalg.norm(nrm)+1e-9;b=np.cross(d[i],nrm)
        for k in range(s2):a=2*math.pi*k/s2;V.append(A[i]+r*(math.cos(a)*nrm+math.sin(a)*b))
    for i in range(n-1):
        for k in range(s2):F.append((i*s2+k,i*s2+(k+1)%s2,(i+1)*s2+(k+1)%s2,(i+1)*s2+k))
    F+=[tuple(range(s2))[::-1],tuple((n-1)*s2+k for k in range(s2))];o=obj(name,V,F,mat);a=o.data.attributes.new('u','FLOAT','POINT');a.data.foreach_set('value',np.repeat(ln,s2).astype(np.float32));return o
def copper(name,p=None,rest=.0):
    """bare copper; p(t) = how far the pulse has run (0..1), the wire behind it keeps a glow"""
    m=Mat(name);n=m.noise(9,4,.6);m.set(Base_Color=m.ramp(n,[(.3,(.70,.25,.10)),(.7,(.98,.46,.22))]),Metallic=1.,Roughness=.22)
    if p:
        v=m.n.new('ShaderNodeValue');ANIM.append((v.outputs[0],lambda t:dict(em=p(t))));q=m.n.new('ShaderNodeAttribute');q.attribute_name='u';d=m.math('SUBTRACT',v.outputs[0],q.outputs['Fac']);on=m.math('GREATER_THAN',d,0.);tail=m.math('POWER',m.math('SUBTRACT',1.,m.math('MULTIPLY',d,9.),True),2.)
        m.set(Emission_Color=OR,Emission_Strength=m.math('MULTIPLY',on,m.math('ADD',rest,m.math('MULTIPLY',tail,7.))));m.m.cycles.emission_sampling='NONE'
    return m
# ---------------- the card
def plate(e=None,z=.012,under=None,padglow=None,openfn=None):
    """closed gold plate; under = material seen through the thin lines"""
    g=gold('gp');L=[]
    q=quad('film',2.60,2.36,(0,0,z-.008),(0,0,0),under or soft('dk',(.01,.008,.008)));kid(q,e) if e else None
    for k in PAD:
        o=padmesh('pad%d'%k,outline(k),.045,padglow(k) if padglow else g);o.location=(0,0,z);kid(o,e) if e else None;L.append(o)
    c=padmesh('mid',[(-.30,-1.14),(.30,-1.14),(.30,1.14),(-.30,1.14)],.045,g);c.location=(0,0,z);kid(c,e) if e else None;return L
def card(fn=None,S=1.,lines=None,back='back',edge=None,skin=.03,plateon=True):
    """whole card, origin at the middle of the gold plate, front face at z=0"""
    art();e0=empty(fn);e=empty(None,e0);e.scale=(S,)*3
    side=live('edge%d'%len(ANIM),OR,edge) if edge else soft('side%d'%len(bpy.data.materials),(.62,.085,.05),.4,.02)
    slab('card',CW,CH,TH,.64,cardskin('front%d'%len(bpy.data.materials),TEX+'front.png',skin),side,cardskin('back%d'%len(bpy.data.materials),TEX+back+'.png',skin),.03,10,e,(CX,CY,-TH))
    if plateon:plate(e,.012,live('ln%d'%len(ANIM),OR,lines) if lines else None)
    return e0
def coil(turns=5,gap=.17,m=.45,n=14,z=.05):
    """the copper loop: five rounded turns around the edge, then to the gold plate"""
    A=[]
    for k in range(turns):
        w,h=CW/2-m-k*gap,CH/2-m-k*gap;r=1.1-.1*k
        for cx,cy,a0 in((-w+r,-h+r,180),(w-r,-h+r,270),(w-r,h-r,0),(-w+r,h-r,90)):
            for i in range(n):a=math.radians(a0+90*i/(n-1));A.append((cx+r*math.cos(a)+CX,cy+r*math.sin(a)+CY,z))
        w2=w-gap
    x0=-CW/2+m+turns*gap+CX;A+=[(x0,1.3,z),(x0,.72,z),(x0+.03,.46,z),(x0+.12,.32,z*.9),(-1.42,.28,z*.5),(-1.30,.28,-.04),(-1.12,.28,-.13)]
    B_=[A[0]]                                             # even, dense steps
    for a,b in zip(A,A[1:]):
        d=math.dist(a,b);k=max(1,int(d/.12));B_+=[tuple(a[i]+(b[i]-a[i])*(j+1)/k for i in range(3)) for j in range(k)]
    return B_
# ---------------- the counter at night (1 unit = 1 cm)
def counter(z=0.,bright=1.,w=260,rot=0):o=quad('counter',w,w,(0,0,z),(0,0,rot),walnut('wal',.55,bright));return o
def cup(loc,e=None,S=1.):
    c=ceramic();pr=[(0,.25),(2.4,.25),(2.9,.5),(3.6,1.8),(4.1,4.0),(4.35,6.6),(4.42,6.75),(4.30,6.8),(4.15,6.6),(3.9,4.0),(3.4,1.9),(2.6,.8),(0,.75)];o=revolve('cup',[(r*S,z*S) for r,z in smooth_prof(pr,4)],c,96);o.location=loc
    f=Mat('cof');n=f.noise(1.6,5,.6,.8);f.set(Base_Color=f.ramp(n,[(.35,(.030,.010,.003)),(.62,(.20,.080,.024))]),Roughness=.10);q=cyl('coffee',4.12*S,.05,(loc[0],loc[1],loc[2]+5.9*S),f,0,72)
    h=torus('hd',1.7*S,.38*S,(loc[0]+4.9*S,loc[1],loc[2]+3.7*S),c,(math.pi/2,0,0),48,14);s=revolve('sau',[(r*S,z*S) for r,z in smooth_prof([(0,.05),(3,.05),(5.6,.5),(7.0,1.1),(7.1,1.25),(6.9,1.25),(5.4,.75),(3,.28),(0,.28)],4)],c,96);s.location=loc;return o
RW,RL,RA=8.2,12.4,math.atan(.20)                  # reader: width, length, slope of its face
def reader(loc=(0,0,0),rz=0,screen='price.png',k=1.6,on_=None,ring=None,slot=None):
    """our own invented reader, a dark wedge: screen above, landing spot below, slot in front"""
    art();e=empty(None);e.location=loc;e.rotation_euler=(0,0,rz);b=soft('rbody%d'%len(bpy.data.materials),(.030,.028,.032),.38);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:y=v.co.y*RL;v.co=Vector((v.co.x*RW,y,0. if v.co.z<0 else 2.4+.20*y))
    bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=.55,segments=5,profile=.5,affect='EDGES');kid(finish(bm,'rb',b,True,60),e)
    on=lambda x,y,d=.02:(x,y*math.cos(RA)-d*math.sin(RA),2.4+y*math.sin(RA)+d*math.cos(RA))
    f=box('fr',(7.0,4.9,.10),on(0,3.0,.0),soft('fr%d'%len(bpy.data.materials),(.008,.008,.010),.2),.04,2,(RA,0,0));kid(f,e)
    q=quad('scr',6.5,4.37,on(0,3.0,.065),(RA,0,0),livepic('sc%d'%len(bpy.data.materials),TEX+screen,on_) if on_ else picture('sc%d'%len(bpy.data.materials),TEX+screen,.25,k));kid(q,e)
    r=torus('ring',1.75,.055,on(0,-2.4,.03),live('rg%d'%len(ANIM),OR,ring) if ring else live('rg%d'%len(ANIM),OR,lambda t:1.2),(RA,0,0),72,10);kid(r,e)
    s=box('slot',(6.2,.3,.42),(0,-RL/2+.05,.62),live('sl%d'%len(ANIM),OR,slot) if slot else soft('sl%d'%len(bpy.data.materials),(.004,.004,.004)),.05);kid(s,e);return e
def face(y,d=0.,x=0.):"""point above the reader's face, d = distance from it""";return (x,y*math.cos(RA)-d*math.sin(RA),2.4+y*math.sin(RA)+d*math.cos(RA))
def night(k=.10,cam=(.010,.007,.012),cam2=(.022,.014,.030),rot=30):world('night',k,cam,cam2,rot=rot)
def bokeh(y=60,n=26,seed=4,cols=((1,.45,.12),(1,.25,.08),(.35,.45,1.),(1,.75,.45)),z=(6,34),w=60,k=2.2):
    R=random.Random(seed);box('wall',(300,1,120),(0,y+14,20),soft('wall',(.020,.013,.020),.7),0)
    for i in range(n):c=R.choice(cols);cyl('bk%d'%i,R.uniform(.5,1.0),.1,(R.uniform(-w,w),y+R.uniform(-6,8),R.uniform(*z)),emit('bk%d'%i,c,k*R.uniform(.4,1.)),0,20,(math.pi/2,0,0))
# ---------------- the city, woken by one wave of light
def block(name,col,fn,f,lit,fade=(9.,15.),k=1.,film=.62):
    """dark polished block; windows light up when the wave v reaches the block (attribute seq). Far windows melt into an even glow, so nothing sparkles"""
    m=Mat(name);g=m.n.new('ShaderNodeNewGeometry');N=m.n.new('ShaderNodeSeparateXYZ');m.l.new(g.outputs['True Normal'],N.inputs[0]);Q=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['Object'],Q.inputs[0])
    def at(n):r=m.n.new('ShaderNodeAttribute');r.attribute_name=n;return r.outputs['Fac']
    r=at('rnd');q=at('seq');up=m.math('GREATER_THAN',m.math('ABSOLUTE',N.outputs[2]),.5);sx=m.math('GREATER_THAN',m.math('ABSOLUTE',N.outputs[0]),.5);u=m.mix(sx,Q.outputs[0],Q.outputs[1]);u=m.math('MULTIPLY',u,f[0]*2);z=m.math('MULTIPLY',Q.outputs[2],f[1]*2)
    cell=m.n.new('ShaderNodeCombineXYZ');m.l.new(m.math('FLOOR',u),cell.inputs[0]);m.l.new(m.math('FLOOR',z),cell.inputs[1]);m.l.new(m.math('MULTIPLY',r,97.),cell.inputs[2]);wn=m.n.new('ShaderNodeTexWhiteNoise');m.l.new(cell.outputs[0],wn.inputs[0]);on=m.math('LESS_THAN',wn.outputs[0],lit)
    fu,fz=m.math('FRACT',u),m.math('FRACT',z);w=m.math('MULTIPLY',m.math('MULTIPLY',m.math('GREATER_THAN',fu,.22),m.math('LESS_THAN',fu,.80)),m.math('MULTIPLY',m.math('GREATER_THAN',fz,.30),m.math('LESS_THAN',fz,.72)));w=m.math('MULTIPLY',m.math('MULTIPLY',w,on),m.math('ADD',.6,m.math('MULTIPLY',wn.outputs[0],1.1)))
    cd=m.n.new('ShaderNodeCameraData');far=m.math('DIVIDE',m.math('SUBTRACT',cd.outputs['View Distance'],fade[0]),fade[1]-fade[0],True);w=m.math('ADD',m.math('MULTIPLY',w,m.math('SUBTRACT',1.,far)),m.math('MULTIPLY',far,.58*.42*lit*.95));w=m.math('MULTIPLY',w,m.math('SUBTRACT',1.,up))
    v=m.n.new('ShaderNodeValue');ANIM.append((v.outputs[0],lambda t:dict(em=fn(t))));late=m.math('MULTIPLY',m.math('SUBTRACT',v.outputs[0],m.math('ADD',q,m.math('MULTIPLY',r,.14))),9.,True)
    lx=m.n.new('ShaderNodeAttribute');lx.attribute_name='loc';sl=m.n.new('ShaderNodeSeparateXYZ');m.l.new(lx.outputs['Vector'],sl.inputs[0]);rim=m.math('MULTIPLY',up,m.math('GREATER_THAN',m.math('MAXIMUM',m.math('ABSOLUTE',sl.outputs[0]),m.math('ABSOLUTE',sl.outputs[1])),.415));w=m.math('ADD',w,m.math('MULTIPLY',rim,.42))
    e=m.math('MULTIPLY',m.math('MULTIPLY',w,late),2.5*k);lw=m.n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.4;a=m.math('FRACT',m.math('ADD',m.math('MULTIPLY',lw.outputs['Facing'],1.3),m.math('MULTIPLY',r,.55)))
    f_=m.ramp(a,[(0,(.10,.03,.42)),(.2,(.02,.16,.60)),(.4,(.0,.40,.40)),(.58,(.30,.42,.10)),(.76,(.76,.26,.10)),(.9,(.60,.05,.40)),(1,(.10,.03,.42))]);m.set(Base_Color=m.mix(m.math('MULTIPLY',up,film),(.026,.026,.040),f_),Metallic=.85,Roughness=.17,Emission_Color=col,Emission_Strength=e);m.m.cycles.emission_sampling='NONE';return m
MET=[('mem',-2.75,2.35,4.3,4.6,.25,(.14,.30),0),('sea',2.4,3.15,4.6,3.0,.24,(.20,.95),0),('cpu',2.35,-.55,4.4,3.7,.31,(.35,2.3),0),('pow',-3.1,-2.55,3.4,4.3,.40,(.25,1.0),0),('io',1.7,-3.75,5.6,1.9,.30,(.20,.95),0)]
DCOL=dict(mem=(.02,.95,.50),sea=(.42,.16,1.),cpu=(1.,.62,.26),pow=(1.,.36,.04),io=(1.,.14,.20))
def metro(z=0.,S=1.,wave=lambda t:1.5,seq=lambda x,y:.5,skip=lambda x,y:False,dist=None,seed=3,tracks=60,fade=(9.,15.),k=1.,win=1.,floor=True,hk=1.):
    """the whole chip. wave(t) runs from 0 to about 1.3, seq(x,y) in 0..1 says when a block is reached"""
    R=random.Random(seed);os.makedirs(TEX,exist_ok=True);p=TEX+'plan.png';D=dist or MET
    if not os.path.exists(p):plan(p)
    if floor:quad('die',10.4*S,10.4*S,(0,0,z),(0,0,0),silicon('sil',p))
    for q_,(n,cx,cy,w,h,pt,hh,col) in enumerate(D):
        col=DCOL.get(n,col)
        a=[];sq=[];nx,ny=int(w/pt),int(h/pt);src=box('s',(1,1,1),(0,0,.5),None,.035,2)
        for i in range(nx):
            for j in range(ny):
                x,y=cx-w/2+(i+.5)*pt,cy-h/2+(j+.5)*pt
                if skip(x,y) or (n!='mem' and R.random()>.93):continue
                c=math.exp(-((x-cx)**2+(y-cy)**2)/(.16*(w*w+h*h)));H=hh[0]*R.choice((1.,1.,1.25)) if n=='mem' else hh[0]+(hh[1]-hh[0])*(R.random()**2.4*(.35+.9*c)+.22*c);q=pt*(.80 if n=='mem' else R.uniform(.62,.90));a.append(Matrix.Translation((x*S,y*S,z))@Matrix.Diagonal((q*S,q*S*(1 if n=='mem' else R.uniform(.7,1)),H*S*hk,1)));sq.append(seq(x,y))
        o=merge('c'+n,src,a,block('b%s%d'%(n,q_),col,wave,(win*7/S,win*4.8/S),(.62,.45,.50,.55,.55)[q_%5],(fade[0]*S,fade[1]*S),k),True,q_+1);nv=len(src.data.vertices);t=o.data.attributes.new('seq','FLOAT','POINT');t.data.foreach_set('value',np.repeat(np.array(sq,np.float32),nv));lv=np.array([tuple(v.co) for v in src.data.vertices],np.float32);tl=o.data.attributes.new('loc','FLOAT_VECTOR','POINT');tl.data.foreach_set('vector',np.tile(lv,(len(a),1)).ravel());bpy.data.objects.remove(src)
    for i in range(tracks):                          # tracks of light between the districts
        x,y=R.uniform(-4.8,4.8),R.uniform(-4.8,4.8);l=R.uniform(.8,3.6);v=R.random()<.5;col=DCOL.get(D[i%len(D)][0],D[i%len(D)][7]);q=seq(x,y);box('tr',(l*S,.016*S,.010*S) if v else (.016*S,l*S,.010*S),(x*S,y*S,z+.008*S),live('t%d'%i,col,lambda t,q=q:2.4*k*min(1,max(0,(wave(t)-q-.05)*8))),0)
