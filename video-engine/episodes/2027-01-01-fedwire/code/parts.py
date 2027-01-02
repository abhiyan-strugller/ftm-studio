"""Props of this film, all invented: ivory number drums in petrol-green enamel, brass gears, glass tubes, a capsule of light, a telegraph key, coins, a glass bank, a dial with eleven lamps, a coin press."""
from kit import *
import cairocffi as C;from lib import smooth_prof,tube,grid
from fonts import font
GRN=(.012,.085,.070);BRS=(.80,.50,.17);NKL=(.62,.61,.58);IVO=(.86,.80,.66);AMB=(1.,.52,.14);MNT=(.20,1.,.62);REDL=(1.,.05,.025);WARM=(1.,.80,.52);COOL=(.55,.85,1.)
HOOK=[]
def P(name,p,o=None):PTS[name]=(o,p)
def empty(fn=None,parent=None):
    e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);e.parent=parent
    if fn:move(e,fn)
    return e
def kid(o,e):o.parent=e;return o
# ---------------- drawings
def canvas(w,h):s=C.ImageSurface(C.FORMAT_ARGB32,w,h);return s,C.Context(s)
def text(c,s,x,y,z,f='rd',col=(1,1,1,1),al=0,fit=0):
    c.set_font_face(font(f));c.set_font_size(z);w=c.text_extents(s)[4]
    if fit and w>fit:z*=fit/w;c.set_font_size(z);w=fit
    c.move_to(x-w*al,y);c.set_source_rgba(*col);c.show_text(s);return w
def tex(name,w,h,fn,bg=(0,0,0)):
    """draw once, keep as a picture"""
    os.makedirs(TEX,exist_ok=True);f=TEX+name+'.png'
    if not os.path.exists(f):s,c=canvas(w,h);c.set_source_rgb(*bg);c.paint();fn(c,w,h);s.write_to_png(f+'.%d.png'%os.getpid());os.replace(f+'.%d.png'%os.getpid(),f)
    return f
INK=(.055,.050,.045,1)
def strip(marks='0123456789',col=(.93,.89,.79),ink=INK):
    def d(c,w,h):
        for k,s in enumerate(marks):
            y=h*((1-(.55-.1*k))%1)
            c.rectangle(0,(y+h*.05)%h-2,w,4);c.set_source_rgba(.3,.25,.2,.35);c.fill();c.set_font_face(font('dg'));c.set_font_size(470);x,yb,q,hh=c.text_extents(s)[:4];q=max(q,1);c.save();k_=min(1.,(w-46)/q);c.translate(w/2,y);c.scale(k_,1);c.move_to(-q/2-x,-hh/2-yb);c.set_source_rgba(*ink);c.show_text(s);c.restore()
    return tex('strip_'+''.join(ch if ch.isalnum() else '%x'%ord(ch) for ch in ''.join(marks))[:24]+'%d'%int(col[0]*100),420,5080,d,col)
def smear():
    """the same drum, too fast to read"""
    import cv2;f=TEX+'smear.png'
    if not os.path.exists(f):
        a=cv2.imread(strip()).astype(np.float32);b=np.repeat(a.mean(0,keepdims=True),a.shape[0],0);k=cv2.blur(np.vstack([a]*3),(1,701))[a.shape[0]:2*a.shape[0]];cv2.imwrite(f+'.%d.png'%os.getpid(),b*.72+k*.28);os.replace(f+'.%d.png'%os.getpid(),f)
    return f
# ---------------- materials
def enamel(name='enamel',col=GRN,rough=.16):
    m=Mat(name);n=m.noise(3.,4,.6);f=m.noise(46,3,.6);return m.set(Base_Color=m.ramp(n,[(.3,tuple(x*.72 for x in col)),(.7,col)]),Roughness=m.ramp(f,[(.3,rough),(.75,rough+.16)]),Coat_Weight=.7,Coat_Roughness=.07,Normal=m.bump(f,.035,.004))
def brass(name='brass',col=BRS,rough=(.14,.30),scale=7):return steel(name,col,rough,None,scale,.05)
def nickel(name='nickel',rough=(.13,.28)):return steel(name,NKL,rough,None,9,.04)
def brushed(name,col,v=(1,40,1),rough=(.20,.38)):return steel(name,col,rough,v,5,.09)
def dark(name='dark',col=(.012,.016,.016),rough=.38):return paint(name,col,rough)
def drumskin(name,path):
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='REPEAT';i.interpolation='Cubic';m.l.new(m.tc.outputs['UV'],i.inputs[0]);n=m.noise(9,5,.65);m.set(Base_Color=m.mix(1.,i.outputs[0],m.ramp(n,[(.28,(.80,.74,.64)),(.62,(1,1,1))]),'MULTIPLY'),Roughness=m.ramp(n,[(.3,.22),(.7,.36)]),Coat_Weight=.5,Coat_Roughness=.08,Emission_Color=i.outputs[0],Emission_Strength=.035);return m
def panel(name,path,glow=0.,rough=.4,metal=0.,coat=0.,fn=None):
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='EXTEND';i.interpolation='Cubic';m.l.new(m.tc.outputs['UV'],i.inputs[0]);m.set(Base_Color=i.outputs[0],Roughness=rough,Metallic=metal,Coat_Weight=coat,Coat_Roughness=.06)
    if glow or fn:
        m.set(Emission_Color=i.outputs[0],Emission_Strength=glow);m.m.cycles.emission_sampling='NONE'
        if fn:v=m.n.new('ShaderNodeValue');v.name='em';m.l.new(v.outputs[0],m.p.inputs['Emission Strength']);ANIM.append((v.outputs[0],lambda t:dict(em=fn(t))))
    return m
def clearglass(name='clear',col=(.75,1.,.93),k=.10,f=.55):
    """thin glass without refraction: mostly see-through, bright where it turns away from us"""
    m=Mat(name);n=m.n;l=m.l;tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*(1-(1-x)*.25 for x in col),1);gl=n.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.06;gl.inputs[0].default_value=(*col,1);fr=n.new('ShaderNodeLayerWeight');fr.inputs[0].default_value=.28;a=m.math('ADD',m.math('MULTIPLY',fr.outputs['Facing'],f),k,True);mx=n.new('ShaderNodeMixShader');l.new(a,mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(gl.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],m.o.inputs[0]);return m
def walnut(name='walnut',s=1.,bright=1.):
    m=Mat(name);v=m.co((.05*s,.62*s,.3*s));a=m.noise(1.,6,.62,1.6,v);b=m.noise(6.,4,.6,.4,m.co((.10*s,2.2*s,1)));k=lambda c:tuple(x*bright for x in c)
    d=m.mix(.35,m.ramp(a,[(.30,k((.030,.012,.006))),(.48,k((.105,.044,.020))),(.62,k((.20,.090,.040))),(.74,k((.085,.034,.016)))]),m.ramp(b,[(.3,k((.02,.009,.005))),(.7,k((.22,.10,.045)))]));return m.set(Base_Color=d,Roughness=m.ramp(b,[(.3,.24),(.7,.40)]),Coat_Weight=.35,Coat_Roughness=.10,Normal=m.bump(b,.10,.02/s))
def polished(name='floor',col=(.010,.030,.028),rough=(.07,.22),s=.6):m=Mat(name);n=m.noise(s,6,.65,.4);n2=m.noise(s*9,4,.6);return m.set(Base_Color=m.ramp(n,[(.35,tuple(x*.5 for x in col)),(.55,col),(.60,tuple(x*2.2 for x in col)),(.64,col)]),Roughness=m.ramp(n2,[(.3,rough[0]),(.7,rough[1])]),Specular_IOR_Level=.6)
# ---------------- number drums
R0=1.;DW=.50;PIT=.535
def drummesh(name,w,mat,rim,seg=120,R=R0):
    """ivory ring with brass edges; digit k sits at the front when the drum is turned by k*36 degrees"""
    pr=[(-w/2,.50),(-w/2,.93*R),(-w/2+.018,.985*R),(-w/2+.030,R),(w/2-.030,R),(w/2-.018,.985*R),(w/2,.93*R),(w/2,.50)];n=len(pr);V=[];UV=[];F=[];M_=[]
    for j in range(seg+1):
        v=j/seg;th=(v-.55)*2*math.pi
        for x,r in pr:V.append((x,-r*math.cos(th),r*math.sin(th)));UV.append((min(1,max(0,x/w+.5)),v))
    for j in range(seg):
        for i in range(n-1):a=j*n+i;F.append((a,a+1,a+n+1,a+n));M_.append(0 if i in(2,3,4) else 1)
    o=obj(name,V,F,mat,True,UV);o.data.materials.append(mm(rim));o.data.polygons.foreach_set('material_index',M_);return o
def carry(q,k):
    """position of drum k (0 = the one that is turned by hand): higher drums move only while the lower one passes from 9 to 0"""
    for _ in range(k):
        f=math.floor(q/10);q=f+max(0.,q-10*f-9.)
    return q
def layout(groups):
    """x of every digit, a small gap between groups of three"""
    x=0;X=[]
    for g in groups:
        for _ in range(g):X.append(x);x+=PIT
        x+=.13
    m=(X[0]+X[-1])/2;return [a-m for a in X]
def counter(par,groups,fixed,roll=None,rollat=0,fast=None,enam=None,plate=None,sign='$',roll0=0.,cheek=True,mats={}):
    """a row of drums. fixed = digits (text); roll(t) = value in units of the drum number rollat (counted from the right); fast = {index from the left: speed} smeared drums"""
    br=mats.get('br') or brass('br');nk=mats.get('nk') or nickel('nk');en=enam or enamel('en');sk=drumskin('sk',strip());X=layout(groups);n=len(X);out=[]
    for i,x in enumerate(X):
        k=n-1-i-rollat
        if fast is not None and i in fast and not callable(fast[i]) and fast[i]>2.2:o=drummesh('dr',DW,drumskin('sm',smear()),br);f=(lambda t,s=fast[i],i=i:dict(loc=(x0,0,0),rot=(-(t*.37*s+i*1.3),0,0)))
        else:o=drummesh('dr',DW,sk,br)
        o.parent=par;x0=x
        if fast is not None:
            s=fast.get(i,0);move(o,lambda t,x=x,s=s,d=int(fixed[i]):dict(loc=(x,0,0),rot=(-(d+(s(t) if callable(s) else s*t))*math.pi/5,0,0)))
        elif roll is not None and k>=0:
            b0=10*math.floor(carry(roll(roll0),k)/10)
            move(o,lambda t,x=x,k=k,b0=b0:dict(loc=(x,0,0),rot=(-(carry(roll(t),k)-b0)*math.pi/5,0,0)))
        else:o.location=(x,0,0);o.rotation_euler=(-int(fixed[i])*math.pi/5,0,0)
        out.append(o)
    if sign:
        s=drummesh('sg',DW,drumskin('ss',strip([sign]*10)),br);s.parent=par;s.location=(X[0]-PIT-.13,0,0);X0=X[0]-PIT-.13
    else:X0=X[0]
    a,b=X0-DW/2-.05,X[-1]+DW/2+.05;w=b-a;cx=(a+b)/2
    kid(cyl('core',.49,w,(a,0,0),dark('cr'),0,48,(0,math.pi/2,0)),par)
    if cheek:
        for s,x in((-1,a-.17),(1,b+.17)):
            kid(box('ck',(.30,2.10,2.34),(x,.10,0),en,.11,4),par);kid(cyl('cap',.34,.10,(x+s*.15,0,0),br,.03,48,(0,s*math.pi/2,0)),par);kid(cyl('cap2',.13,.16,(x+s*.15,0,0),nk,.03,32,(0,s*math.pi/2,0)),par)
        for z in(1.,-1.):
            kid(box('cw',(w+.06,.95,.44),(cx,-.30,z*1.02),en,.10,4),par);kid(box('tr',(w+.02,.05,.055),(cx,-.80,z*.84),br,.018,2),par)
        for x in(a+.02,b-.02):
            s=1 if x<cx else -1;q=obj('ix',[(0,-1.03,.07),(0,-1.03,-.07),(s*.14,-1.03,0),(0,-1.09,.07),(0,-1.09,-.07),(s*.14,-1.09,0)],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)],br,False);q.location=(x-s*.02,0,0);kid(q,par)
        if plate:
            f=tex('plate2_'+plate.replace(' ','_'),1400,230,lambda c,W,H:(c.rectangle(14,14,W-28,H-28),c.set_source_rgba(.10,.05,.02,.9),c.set_line_width(7),c.stroke(),text(c,plate,W/2,172,172,'rd',(.07,.035,.012,1),.5)),(.66,.45,.17));q=quad('pl',1.95,.32,(cx,-.782,1.02),(math.pi/2,0,0),panel('pl',f,.02,.30,.55));kid(q,par)
    return X,(a,b)
def spin(o,ax='Y'):o.data.transform(Matrix.Rotation(math.pi/2,4,ax));o.data.update();return o
def wheel(name,r,n,th,mat,hub=None,spokes=6,hole=.16):
    """spoked gear standing upright, axis along x"""
    o=gear(name,r,n,th,mat,(0,0,0),(0,0,0),.80);bm=bmesh.new();bm.from_mesh(o.data)
    for k in range(spokes):
        a=2*math.pi*k/spokes;m=Matrix.Rotation(a,4,'Z')@Matrix.Translation((r*.47,0,th*.5))@Matrix.Diagonal((r*.74,r*.11,th*.66,1));bmesh.ops.create_cube(bm,size=1,matrix=m)
    bm.to_mesh(o.data);bm.free();h=cyl('hub',r*.20,th*1.5,(0,0,-th*.25),hub or mat,.03,48);h.parent=o;spin(o);h.data.transform(Matrix.Translation((0,0,-th*.25)));h.location=(0,0,0);h.data.transform(Matrix.Rotation(math.pi/2,4,'Y'));return o
def capsule(par,k=1.,col=AMB,fn=None,glow=9.):
    """the payment: a small glass cartridge full of warm light"""
    lv=live('cap',col,fn or (lambda t:glow)) ;o=[];b=cyl('cp',.13*k,.50*k,(-.25*k,0,0),lv,.06*k,32,(0,math.pi/2,0),None,4);kid(b,par)
    for s in(-1,1):kid(torus('cr',.135*k,.028*k,(s*.19*k,0,0),brass('cb'),(0,math.pi/2,0),32,10),par)
    l=bpy.data.lights.new('cl','POINT');l.energy=70*k*k;l.color=col;l.shadow_soft_size=.15*k;q=bpy.data.objects.new('cl',l);bpy.context.collection.objects.link(q);q.parent=par;q.visible_camera=False;return b
def hall(n=7,w=7.5,z=-3.4,step=4.2,y0=5.,lamp=3.2):
    """a long machine hall: ribs, lamps, polished floor; distance dissolves in comp"""
    en=enamel('hen',(.010,.050,.045),.24);br=brass('hbr');fl=polished();box('fl',(60,80,.2),(0,20,z-.1),fl,0)
    rib=box('rib',(.55,.5,13),(0,0,0),en,.08,2);arch=torus('ar',w,.28,(0,0,0),en,(math.pi/2,0,0),64,8,math.pi)
    T=[];A=[];G=[];g=cyl('gl',.22,.34,(0,0,0),en,.10,24,bseg=3)
    for k in range(n):
        y=y0+k*step
        for s in(-1,1):T.append(Matrix.Translation((s*w,y,z+4.)));G.append(Matrix.Translation((s*(w-.55),y-.1,z+4.6)))
        A.append(Matrix.Translation((0,y,z+10.)))
    merge('ribs',rib,T,en);merge('arcs',arch,A,en);L=emit('lamp',WARM,lamp);merge('lamps',g,G,L)
    for o in(rib,arch,g):bpy.data.objects.remove(o)

def disc(name,r,z,mat,seg=96):
    V=[(0,0,z)]+[(r*math.cos(2*math.pi*k/seg),r*math.sin(2*math.pi*k/seg),z) for k in range(seg)];return obj(name,V,[(0,1+k,1+(k+1)%seg) for k in range(seg)],mat,False,uv=[(.5+x/r/2,.5+y/r/2) for x,y,_ in V])
