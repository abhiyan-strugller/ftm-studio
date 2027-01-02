"""Props of this film, all invented: dies, collar and discs that can be cut open like a cake, a press with flywheel and crank, strip and punches, oven, edge wheel, one-cent chips, magnet, radio towers."""
from kit import *
import cairocffi as C,cv2
from lib import tube
from fonts import font
NIK=(.74,.74,.76);COP=(.93,.40,.19);TOOL=(.17,.175,.21);VIO=(.030,.022,.105);COR=(.86,.105,.050);ICE=(.80,.90,1.);CORL=(1.,.36,.22);VIOL=(.48,.40,1.);WHT=(1.,.96,.93)
HOOK=[];TAU=2*math.pi
def P(name,p,o=None):PTS[name]=(o,p)
def empty(fn=None,parent=None):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.parent=parent
    if fn:move(e,fn)
    return e
def kid(o,e):o.parent=e;return o
def tex(name,w,h,fn):
    """draw once, keep as a picture"""
    os.makedirs(TEX,exist_ok=True);f=TEX+name+'.png'
    if not os.path.exists(f):s=C.ImageSurface(C.FORMAT_RGB24,w,h);fn(C.Context(s),w,h);q=f+'.%d.png'%os.getpid();s.write_to_png(q);os.replace(q,f)
    return f
# ---------------- the coin design, drawn once as a height picture
def ring_text(c,s,r,z,mid,up=True):
    c.set_font_face(font('rd'));c.set_font_size(z);w=[c.text_extents(q)[4]+z*.10 for q in s];a=mid-(sum(w)/2)/r*(1 if up else -1)
    for q,ww in zip(s,w):
        b=a+(ww/2)/r*(1 if up else -1);c.save();c.translate(r*math.cos(b),r*math.sin(b));c.rotate(b+(math.pi/2 if up else -math.pi/2));x=c.text_extents(q);c.move_to(-x[4]/2,z*.35);c.show_text(q);c.restore();a+=ww/r*(1 if up else -1)
def design():
    f=TEX+'design.png';os.makedirs(TEX,exist_ok=True)
    if not os.path.exists(f):
        n=1400;s=C.ImageSurface(C.FORMAT_RGB24,n,n);c=C.Context(s);c.translate(n/2,n/2);c.scale(n/2,n/2);g=lambda v:c.set_source_rgb(v,v,v)
        g(1);c.set_line_width(.075);c.arc(0,0,.9625,0,7);c.stroke();g(.75)
        for k in range(72):c.new_path();c.arc(.885*math.cos(k*TAU/72),.885*math.sin(k*TAU/72),.0135,0,7);c.fill()
        g(1);ring_text(c,'SPECIMEN',.745,.175,-math.pi/2);ring_text(c,'our own design',.745,.118,math.pi/2,False)
        c.set_line_width(.024);c.new_path();c.arc(0,0,.60,0,7);c.stroke()
        for k in range(12):
            a=k*TAU/12+.13
            for d,v in((-1,.95),(1,.50)):c.new_path();c.move_to(.24*math.cos(a),.24*math.sin(a));c.line_to(.555*math.cos(a),.555*math.sin(a));c.line_to(.30*math.cos(a+d*.24),.30*math.sin(a+d*.24));c.close_path();g(v);c.fill()
        g(.85);c.new_path();c.arc(0,0,.215,0,7);c.fill();g(0);c.new_path();c.arc(0,-.045,.070,0,7);c.fill();c.move_to(-.030,-.02);c.line_to(.030,-.02);c.line_to(.058,.13);c.line_to(-.058,.13);c.close_path();c.fill()
        s.write_to_png(f+'.%d.png'%os.getpid());os.replace(f+'.%d.png'%os.getpid(),f)
    return f
_h=None
def HT(r,a,flip=False):
    """height 0..1 of the design at radius r, angle a"""
    global _h
    if _h is None:_h=cv2.GaussianBlur(cv2.imread(design(),0).astype(np.float32)/255,(0,0),3.4)
    r,a=np.broadcast_arrays(np.asarray(r,np.float32),np.asarray(a,np.float32));x=r*np.cos(a)*(-1 if flip else 1);y=r*np.sin(a);n=_h.shape[0]-1;sh=r.shape;k=sh if len(sh)==2 else (1,-1);q=cv2.remap(_h,((.5+.5*x)*n).reshape(k).astype(np.float32),((.5-.5*y)*n).reshape(k).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE);return q.reshape(sh)
# ---------------- bodies of revolution that may be cut open
def shell(r,zt,zb,a,nz,closed):
    na=len(a);r,zt,zb=(np.broadcast_to(np.asarray(q,float),(na,np.shape(q)[-1])) for q in(r,zt,zb));m=r.shape[1];ca,sa=np.cos(a)[:,None],np.sin(a)[:,None];V=[];F=[];M=[];U=[];o=0
    def patch(X,Y,Z,u,v,mi,wrap):
        nonlocal o
        p,q=X.shape;V.append(np.stack([X,Y,Z],-1).reshape(-1,3));U.append(np.stack([np.broadcast_to(u,(p,q)),np.broadcast_to(v,(p,q))],-1).reshape(-1,2));i=np.arange(p*q).reshape(p,q)+o;j=np.vstack([i,i[:1]]) if wrap else i;f=np.stack([j[:-1,:-1],j[1:,:-1],j[1:,1:],j[:-1,1:]],-1).reshape(-1,4);F.append(f);M.append(np.full(len(f),mi));o+=p*q
    rm=max(1e-6,r.max());lv=np.linspace(0,1,nz+1)
    for z in(zt,zb):patch(r*ca,r*sa,z,.5+.5*r*ca/rm,.5+.5*r*sa/rm,0,closed)
    for k in((m-1,0) if r[:,0].min()>1e-5 else (m-1,)):z=zb[:,k:k+1]*(1-lv)+zt[:,k:k+1]*lv;patch(np.repeat(r[:,k:k+1]*ca,nz+1,1),np.repeat(r[:,k:k+1]*sa,nz+1,1),z,np.linspace(0,1,na)[:,None],lv[None],1,closed)
    if not closed:
        for i in(0,na-1):z=zb[i][:,None]*(1-lv)+zt[i][:,None]*lv;patch(np.repeat((r[i]*ca[i,0])[:,None],nz+1,1),np.repeat((r[i]*sa[i,0])[:,None],nz+1,1),z,(r[i]/rm)[:,None],lv[None],2,False)
    return np.concatenate(V),np.concatenate(F),np.concatenate(M),np.concatenate(U)
def solid(name,r,zt,zb,mats,a0=0,a1=TAU,na=192,nz=1,to=None):
    """mats = (faces, wall, cut face). to = (r,zt,zb) of a second state: shape key for flex"""
    closed=a1-a0>TAU-1e-4;a=np.linspace(a0,a1,na,endpoint=not closed);ev=lambda q:q(a) if callable(q) else q;V,F,M,U=shell(ev(r),ev(zt),ev(zb),a,nz,closed);o=obj(name,V,F,None,True,uv=U)
    for m in mats:o.data.materials.append(mm(m))
    o.data.polygons.foreach_set('material_index',M.astype(np.int32))
    if to:W=shell(*[ev(q) for q in to],a,nz,closed)[0];o.shape_key_add(name='Basis');k=o.shape_key_add(name='b');k.data.foreach_set('co',W.astype(np.float32).ravel())
    return o
teeth=lambda a:np.clip(.5+1.1*np.sin(119*a),0,1)
def rads(n):return np.concatenate([np.linspace(0,.97,n),[.982,.991,.997,1.]])
DIP=lambda q:np.where(q>.9965,.016,np.where(q>.99,.006,np.where(q>.981,.0015,0.)))
sst=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def state(kind,n,TH=.145,TH0=.165,hs=.030,rot=0.,rimh=.024):
    """(r, top, bottom) of our disc: 'flat', 'rim' (after the edge wheel), 'struck'"""
    q=rads(n)
    if kind=='struck':return (lambda a:q[None]-.014*(q[None]>.98)*teeth(a)[:,None]*np.clip((q[None]-.98)/.011,0,1),lambda a:TH+hs*HT(q[None],a[:,None]+rot)-DIP(q)[None],lambda a:-hs*HT(q[None],a[:,None]+rot,True)+DIP(q)[None])
    rim=rimh*sst(q,.86,.91) if kind=='rim' else 0*q;return (q*.965,TH0+rim-DIP(q)*1.3,-rim+DIP(q)*1.3)
def coin(name,kind='struck',to=None,n=110,na=952,a0=0,a1=TAU,mats=None,**k):
    s=state(kind,n,**k);return solid(name,*s,mats or coinmats(),a0,a1,na,6,to=state(to,n,**k) if to else None)
def dies(lo=True,up=True,a0=0,a1=TAU,hs=.030,n=110,na=720,fn=None,lofn=None,rot=0.,mats=None,shoulder=True):
    """lower die (face at z=0) and upper die (its face is z=0 of its own frame, moved by fn)"""
    fm,tl,cu=mats or (mirror(),tool(),cutface());q=rads(n);O=[]
    for w,s in((lo,-1),(up,1)):
        if not w:continue
        e=empty(fn if s>0 else lofn);f=lambda a,s=s:s*hs*HT(q[None]*1.0,a[:,None]+rot,s<0);b=q*0+s*.62
        kid(solid('neck',q*.994,b if s>0 else f,f if s>0 else b,(fm,tl,cu),a0,a1,na,1),e);O.append(e)
        if shoulder:
            r=np.array([0,1.30,1.38,1.42]);z0=np.array([.62,.62,.64,.70]);z1=np.array([2.2,2.2,2.18,2.12]);kid(solid('sh',r,z1 if s>0 else -z0,z0 if s>0 else -z1,(tl,tl,cu),a0,a1,160,1),e)
    return O
def collar(a0=0,a1=TAU,z0=-.42,z1=.19,ro=1.95,na=1428,mats=None):
    tl,cu=mats or (tool('coltool',(.30,.31,.36),(.10,.24)),cutface());b=np.array([0,.016,.05,.6,.90,.96]);zt=z1-np.array([.030,.008,0,0,.0,.05]);r=lambda a:np.concatenate([(1.006-.014*teeth(a))[:,None]+b[None]*0+np.array([0,.018,.05,.55,.885,.945])[None]],1);return solid('collar',r,zt,np.full(6,z0),(tl,tl,cu),a0,a1,na,2)
# ---------------- materials
def tool(name='tool',col=TOOL,rough=(.20,.36)):
    """turned tool steel: fine lines round the axis, hardly any clouds"""
    m=Mat(name);n=m.noise(1.3,2,.5);f=m.noise(7,3,.6,0,m.co((.25,.25,9)));return m.set(Base_Color=m.ramp(n,[(.3,tuple(x*.90 for x in col)),(.7,col)]),Metallic=1.,Roughness=m.ramp(f,[(.3,rough[0]),(.7,rough[1])]),Normal=m.bump(f,.06,.004))
def mirror():return steel('mirror',(.72,.74,.80),(.05,.11),None,6,.02)
def cutface():m=Mat('cutface');n=m.noise(9,4,.6);return m.set(Base_Color=m.ramp(n,[(.3,(.30,.022,.014)),(.7,(.46,.040,.024))]),Roughness=m.ramp(n,[(.3,.22),(.7,.40)]),Coat_Weight=.5,Coat_Roughness=.12)
def metal(name='nik',col=NIK,rough=(.13,.26)):
    m=Mat(name);n=m.noise(1.6,3,.5,.3);f=m.noise(60,2,.5);return m.set(Base_Color=m.ramp(n,[(.3,tuple(x*.88 for x in col)),(.7,col)]),Metallic=1.,Roughness=m.ramp(n,[(.3,rough[0]),(.7,rough[1])]),Normal=m.bump(f,.012,.003))
def sand(name='sand',stops=((0.,NIK),(.16,NIK),(.18,COP),(.82,COP),(.84,NIK)),rough=.24,em=.0,met=1.):
    """layers, seen on the edge and on every cut: UV.y runs through the thickness"""
    m=Mat(name);x=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.tc.outputs['UV'],x.inputs[0]);c=m.ramp(x.outputs[1],list(stops));m.set(Base_Color=c,Metallic=met,Roughness=rough)
    if em:m.set(Emission_Color=c,Emission_Strength=em)
    return m
def coinmats(face=None,**k):s=sand(**k);return (face or metal(),s,s)
def lacq(name='lacq',col=VIO,rough=.18):m=Mat(name);n=m.noise(3.,4,.6);f=m.noise(40,3,.6);return m.set(Base_Color=m.ramp(n,[(.3,tuple(x*.7 for x in col)),(.7,col)]),Roughness=m.ramp(f,[(.3,rough),(.75,rough+.16)]),Coat_Weight=.8,Coat_Roughness=.07,Normal=m.bump(f,.03,.004))
def warmup(m,col,fn):
    """a second life for a material: it starts to glow with fn(t)"""
    v=m.n.new('ShaderNodeValue');m.set(Emission_Color=col,Emission_Strength=v.outputs[0]);ANIM.append((v.outputs[0],lambda t:dict(em=fn(t))));return m
# ---------------- light and room
def room(k=1.,cor=.85,vio=1.,top=1.,z=.2,s=1.,back=True,key=1.,strips=7):
    world('studio',.34,(.0045,.0035,.014),(.016,.010,.046),(.85,.88,1.25));L=lambda p,sz,pw,c:light(tuple(s*x for x in p[:2])+(z+s*p[2],),(0,0,z),(s*sz[0],s*sz[1]),pw*s*s*k,c)
    L((-3.2,-6.5,5.5),(3.5,3.5),330*key,ICE);L((.5,-9.5,.2),(9,6.5),300*key,WHT);L((-.5,6.8,6.6),(9,5),430*top,(.86,.90,1.));L((0,-5.5,9.),(8,4),230*key,ICE);L((4.6,2.6,3.2),(1.6,4.5),420*cor,CORL);L((-4.8,3.4,2.4),(1.6,4.5),330*vio,VIOL)
    if back:
        v=emit('vst',VIOL,.55);c=emit('cst',CORL,1.5);w=lacq('wall',(.014,.011,.040),.35)
        for i in range(strips):x=(i-(strips-1)/2)*2.5;box('pil',(1.5*s,.5*s,16*s),(x*s,8.6*s,z),w,.06*s);box('str',(.10*s,.06*s,16*s),((x+1.25)*s,8.3*s,z),v,0)
        for x,zz in((-5.6,1.9),(-1.9,3.4),(3.2,2.5),(6.,.3),(-3.9,-1.4)):cyl('lamp',.17*s,.05*s,(x*s,8.1*s,z+zz*s),c,0,24,(math.pi/2,0,0))
def floor(z=0.,col=(.010,.008,.026),rough=.16):return box('floor',(60,60,.2),(0,0,z-.1),lacq('floor',col,rough).set(Coat_Weight=.10,Specular_IOR_Level=.14),0)
# ---------------- the press
CZ0,EC,ROD=6.5,.50,3.1
def press(phi,cutaway=True,flywheel=True):
    """phi(t) = crank angle; 0 = ram highest. Flywheel, crank, rod and ram are one chain: no oil pressure anywhere"""
    vi=lacq();tl=tool();ms=metal('ms',(.55,.57,.63),(.16,.30));co=lacq('colacq',COR,.22);ram=lambda t:CZ0+EC*math.cos(phi(t))-math.sqrt(ROD**2-(EC*math.sin(phi(t)))**2)
    for s in(-1,1):box('col',(1.25,2.4,9.6),(s*3.05,.2,2.1),vi,.14,4);box('guide',(.22,1.5,4.6),(s*2.36,-.1,3.1),ms,.04,2);box('trim',(.10,.06,8.6),(s*3.05,-1.02,2.1),co,.02,2)
    box('bed',(7.6,3.2,2.0),(0,.2,-3.4),vi,.16,4);box('bed2',(3.6,2.4,.5),(0,-.1,-2.25),tl,.08,3)
    box('crownb',(7.4,.5,3.2),(0,1.3,CZ0),vi,.12,4);box('crownt',(7.4,2.6,.5),(0,.2,CZ0+1.75),vi,.14,4)
    for s in(-1,1):box('crowns',(1.0,2.4,3.0),(s*3.2,.2,CZ0),vi,.12,4)
    box('ram',(4.3,1.7,1.5),(0,0,0),ms,.10,3);bpy.data.objects['ram'].location=(0,0,0);r=bpy.data.objects['ram'];move(r,lambda t:dict(loc=(0,-.1,ram(t)-.35)));h=cyl('hold',1.55,.6,(0,0,0),tl,.06);move(h,lambda t:dict(loc=(0,-.1,ram(t)-1.68)))
    pin=cyl('pin',.26,.5,(0,0,0),co,.03,48,(math.pi/2,0,0));move(pin,lambda t:dict(loc=(0,-.95,ram(t))))
    def rod(t):x=EC*math.sin(phi(t));z=CZ0+EC*math.cos(phi(t));return dict(loc=(x/2,-1.02,(z+ram(t))/2),rot=(0,-math.asin(x/ROD)*-1,0))
    move(box('rod',(.52,.30,ROD+.5),(0,0,0),ms,.10,3),rod)
    e=empty(lambda t:dict(loc=(0,0,CZ0),rot=(0,phi(t),0)));d=kid(cyl('disc',1.12,.34,(0,-.50,0),co,.05,96,(math.pi/2,0,0)),e);kid(cyl('cpin',.27,.62,(0,-.80,EC),ms,.03,48,(math.pi/2,0,0)),e)
    if flywheel:
        kid(torus('fly',3.25,.36,(0,2.4,0),ms,(math.pi/2,0,0),128,18),e);kid(cyl('hub',.8,.7,(0,2.75,0),co,.06,64,(math.pi/2,0,0)),e)
        for k in range(6):kid(box('sp',(.34,.28,2.9),(1.75*math.sin(k*TAU/6),2.4,1.75*math.cos(k*TAU/6)),vi,.06,2,(0,k*TAU/6,0)),e)
    return ram
def spot(o,x,y,z,rx=0,ry=0,rz=0,s=1.):o.location=(x,y,z);o.rotation_euler=(rx,ry,rz);o.scale=(s,s,s);return o
def heap(name,src,Ts,mats):
    """many copies of one coin as one mesh that keeps its three materials"""
    o=merge(name,src,Ts,mats[0],False);me=src.data;mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi)
    for m in mats[1:]:o.data.materials.append(mm(m))
    o.data.polygons.foreach_set('material_index',np.tile(mi,len(Ts)))
    u=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',u);o.data.uv_layers.new().data.foreach_set('uv',np.tile(u,len(Ts)));return o
