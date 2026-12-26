"""This film's workshop: gold, steel, rock, cut faces, and key-frame rendering with exact motion vectors."""
import bpy,bmesh,math,os,sys,json,random,time,numpy as np
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from lib import Mat,obj,revolve,area,hdr_path
TEX=HERE+'/../frames/tex/';FONT=None
TL=json.load(open(HERE+'/timeline.json'));LN=TL['lines'];FR=TL['frames']
s_=lambda k:LN[k][0];e_=lambda k:LN[k][1]
def w_(line,w,k=0):return [x['s'] for x in TL['words'] if x['line']==line and x['w'].lower().strip('.,?!:')==w][k]
def sm(t,a,b):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def sm5(t,a,b):x=min(1,max(0,(t-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def lerp(a,b,u):return tuple(x+(y-x)*u for x,y in zip(a,b))
def reset(samples=6,scale=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST'
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=3;c.transparent_max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=3;c.sample_clamp_direct=20;c.blur_glossy=1.0;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.5
    r.resolution_x,r.resolution_y=1080,1920;r.resolution_percentage=int(scale*100);r.use_motion_blur=False;r.use_persistent_data=True;v=s.view_layers[0];v.use_pass_vector=True;v.use_pass_z=True;s.view_settings.view_transform='Raw';bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR';ANIM.clear();PTS.clear();return s
ANIM=[];PTS={}
def world(hdr='studio',strength=.5,cam=(.004,.006,.010),cam2=None,tint=(1,1,1),rot=0):
    """HDR lights and reflections; the camera itself sees a plain dark gradient"""
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;n.clear();tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,math.radians(rot));e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(hdr_path(hdr));l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],e.inputs[0]);m=n.new('ShaderNodeVectorMath');m.operation='MULTIPLY';m.inputs[1].default_value=tuple(strength*x for x in tint);l.new(e.outputs[0],m.inputs[0])
    b=n.new('ShaderNodeBackground');l.new(m.outputs[0],b.inputs[0]);b2=n.new('ShaderNodeBackground');sx=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sx.inputs[0]);rp=n.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.35;rp.color_ramp.elements[1].position=.75;rp.color_ramp.elements[0].color=(*cam,1);rp.color_ramp.elements[1].color=(*(cam2 or cam),1);ma=n.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.5;ma.inputs[2].default_value=.5;l.new(sx.outputs[2],ma.inputs[0]);l.new(ma.outputs[0],rp.inputs[0]);l.new(rp.outputs[0],b2.inputs[0])
    lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');o=n.new('ShaderNodeOutputWorld');l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);l.new(b.outputs[0],mx.inputs[1]);l.new(b2.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
# ------------ materials
def gold(name='gold',stamp=None,rough=(.16,.34),attr=False):
    m=Mat(name);n1=m.noise(9,5,.6,.3);n2=m.noise(60,3,.6)
    col=m.ramp(n1,[(.3,(.93,.44,.065)),(.7,(1.,.60,.13))])
    if attr:
        a=m.n.new('ShaderNodeAttribute');a.attribute_name='rnd';r=a.outputs['Fac'];col=m.mix(1,col,m.ramp(r,[(0,(.70,.62,.52)),(.5,(1,.97,.9)),(1,(1,1,1))]),'MULTIPLY');ro=m.math('ADD',m.ramp(n1,[(.3,rough[0]),(.75,rough[1])]),m.math('MULTIPLY',r,.10));m.set(Base_Color=col,Metallic=1.,Roughness=ro);return m
    ro=m.ramp(m.math('ADD',m.math('MULTIPLY',n1,.7),m.math('MULTIPLY',n2,.3)),[(.35,rough[0]),(.7,rough[1])]);nb=m.bump(m.noise(26,3,.5),.10,.004);nb=m.bump(m.noise(220,2,.5),.05,.0006,nb)
    if stamp:
        im=m.img(stamp,m.co((1/.205,1/.0601,1),(0,0,0),'Object',(.5,.5,0)));z=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.geo('Normal'),z.inputs[0]);k=m.math('MULTIPLY',im,m.math('GREATER_THAN',z.outputs[2],.8));nb=m.bump(m.math('MULTIPLY',k,-1.),1.0,.0016,nb);col=m.mix(m.math('MULTIPLY',k,.62),col,(.30,.13,.02));ro=m.math('ADD',ro,m.math('MULTIPLY',k,.12))
    return m.set(Base_Color=col,Metallic=1.,Roughness=ro,Normal=nb)
def steel(name='steel',col=(.52,.55,.58),rough=(.20,.36),brush=None,scale=8,bump=.05):
    m=Mat(name);n1=m.noise(scale,5,.6,.2);v=m.co(brush) if brush else None;n2=m.noise(scale*4,4,.7,0,v);d=tuple(x*.72 for x in col);m.set(Base_Color=m.ramp(n1,[(.3,d),(.65,col)]),Metallic=1.,Roughness=m.ramp(n2,[(.3,rough[0]),(.7,rough[1])]),Normal=m.bump(n2,bump,.004));return m
def paint(name,col,rough=.42,scale=5,var=.75):
    m=Mat(name);n=m.noise(scale,6,.65,.2);return m.set(Base_Color=m.ramp(n,[(.3,tuple(x*var for x in col)),(.65,col)]),Roughness=m.ramp(n,[(.3,rough),(.7,rough+.15)]),Normal=m.bump(m.noise(scale*14,2),.04,.003))
def concrete(name='conc',col=(.42,.40,.37),scale=3.,stones=True):
    m=Mat(name);n=m.noise(scale*2,7,.7);c=m.ramp(n,[(.3,tuple(x*.62 for x in col)),(.7,col)])
    if stones:v=m.vor(scale*5,'Distance');c=m.mix(m.ramp(v,[(.16,1.),(.24,0.)]),c,m.ramp(m.noise(scale*3,2),[(.35,(.20,.19,.19)),(.65,(.55,.47,.38))]))
    return m.set(Base_Color=c,Roughness=.82,Normal=m.bump(m.noise(scale*10,4),.25,.01))
def emit(name,col,k):m=Mat(name);m.set(Base_Color=(0,0,0),Emission_Color=col,Emission_Strength=k);return m
def picture(name,path,rough=.5,emitk=0,metal=0):
    m=Mat(name);i=m.n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path);i.extension='EXTEND';m.l.new(m.tc.outputs['UV'],i.inputs[0]);m.set(Base_Color=i.outputs[0],Roughness=rough,Metallic=metal)
    if emitk:m.set(Emission_Color=i.outputs[0],Emission_Strength=emitk)
    return m
def mm(m):return m.m if isinstance(m,Mat) else m
# ------------ geometry
def finish(bm,name,mat,smooth=True,angle=35):
    me=bpy.data.meshes.new(name);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if smooth:
        for f in bm.faces:f.smooth=True
        for e in bm.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(angle):e.smooth=False
    bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if mat:me.materials.append(mm(mat))
    return o
def box(name,size,loc,mat,bev=.01,seg=2,rot=(0,0,0),top=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        k=top if (top and v.co.z>0) else 1;v.co=Vector((v.co.x*size[0]*(k if top else 1),v.co.y*size[1]*(k if top else 1),v.co.z*size[2]))
    if bev:bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=bev,segments=seg,profile=.5,affect='EDGES')
    o=finish(bm,name,mat,True,50);o.location=loc;o.rotation_euler=rot;return o
def cyl(name,r,h,loc,mat,bev=.01,seg=96,rot=(0,0,0),r2=None,bseg=2):
    """standing on z=0 of its own frame, r at the bottom, r2 at the top"""
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h);bmesh.ops.translate(bm,verts=bm.verts,vec=(0,0,h/2))
    if bev:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.8],offset=bev,segments=bseg,profile=.5,affect='EDGES')
    o=finish(bm,name,mat);o.location=loc;o.rotation_euler=rot;return o
def cut(o,cutter,op='DIFFERENCE',hide=True):
    m=o.modifiers.new('b','BOOLEAN');m.object=cutter;m.operation=op;m.solver='EXACT'
    try:m.material_mode='TRANSFER'
    except Exception:pass
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='b');o.select_set(False)
    if hide:bpy.data.objects.remove(cutter)
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    for f in bm.faces:f.smooth=True
    for e in bm.edges:
        if len(e.link_faces)==2:e.smooth=e.calc_face_angle(0)<math.radians(35)
        else:e.smooth=False
    bm.to_mesh(me);bm.free();return o
def torus(name,R,r,loc,mat,rot=(0,0,0),seg=96,s2=16,arc=2*math.pi):
    full=arc>6.28;P=[];F=[];n=seg if full else seg+1
    for i in range(n):
        a=arc*i/seg
        for j in range(s2):b=2*math.pi*j/s2;P.append(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b)))
    for i in range(seg):
        for j in range(s2):F.append((i*s2+j,((i+1)%n)*s2+j,((i+1)%n)*s2+(j+1)%s2,i*s2+(j+1)%s2))
    o=obj(name,P,F,mat);o.location=loc;o.rotation_euler=rot;return o
def merge(name,src,Ts,mat,rnd=True,seed=1):
    """copy one mesh many times into a single mesh (4x4 matrices); every copy gets its own random number"""
    me=src.data if hasattr(src,'data') else src;n=len(me.vertices);V=np.empty(n*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);F=[tuple(p.vertices) for p in me.polygons];sz=np.array([len(f) for f in F]);fl=np.concatenate([np.array(f) for f in F]);k=len(Ts);T=np.array([np.array(x) for x in Ts],np.float32);A=(np.einsum('kij,nj->kni',T[:,:3,:3],V)+T[:,None,:3,3]).reshape(-1,3)
    out=bpy.data.meshes.new(name);out.vertices.add(n*k);out.vertices.foreach_set('co',A.ravel());L=(fl[None]+np.arange(k)[:,None]*n).ravel();out.loops.add(len(L));out.loops.foreach_set('vertex_index',L);S=np.tile(sz,k);out.polygons.add(len(S));out.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(S)[:-1]]));sh=np.empty(len(F),bool);me.polygons.foreach_get('use_smooth',sh);out.update(calc_edges=True);out.polygons.foreach_set('use_smooth',np.tile(sh,k))
    if rnd:a=out.attributes.new('rnd','FLOAT','POINT');a.data.foreach_set('value',np.repeat(np.random.default_rng(seed).random(k),n).astype(np.float32))
    out.materials.append(mm(mat));o=bpy.data.objects.new(name,out);bpy.context.collection.objects.link(o);return o
BL,BW,BH=.250,.080,.040
def bar(name,mat,hero=True,scale=1):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:k=v.co.z>0;v.co=Vector((v.co.x*(BL-(.022 if k else 0)),v.co.y*(BW-(.016 if k else 0)),(v.co.z+.5)*BH))*scale
    if hero:
        bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=.0058*scale,segments=5,profile=.55,affect='EDGES');o=finish(bm,name,mat,True,60)
        m=o.modifiers.new('w','WEIGHTED_NORMAL');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier='w');o.select_set(False);return o
    bmesh.ops.bevel(bm,geom=list(bm.edges)+list(bm.verts),offset=.0052*scale,segments=2,profile=.5,affect='EDGES');return finish(bm,name,mat,False)
def stack(name,mat,origin,nx,ny,heights,along='x',seed=1,jit=.003,scale=1,src=None):
    """layers of bars; along = direction of the long side; heights(ix,iy)->layers"""
    R=random.Random(seed);b=src or bar('src',mat,False,scale);T=[];L,W,H=(BL+.004)*scale,(BW+.003)*scale,(BH+.0006)*scale;dx,dy=(L,W) if along=='x' else (W,L)
    for i in range(nx):
        for j in range(ny):
            for k in range(int(heights(i,j))):T.append(Matrix.Translation((origin[0]+(i+.5)*dx+R.uniform(-jit,jit)*scale,origin[1]+(j+.5)*dy+R.uniform(-jit,jit)*scale,origin[2]+k*H))@Matrix.Rotation((0 if along=='x' else math.pi/2)+R.uniform(-.012,.012),4,'Z'))
    o=merge(name,b,T,mat,True,seed)
    if src is None:bpy.data.objects.remove(b)
    return o
def quad(name,w,h,loc,rot,mat):return_=obj(name,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],mat,False,uv=[(0,0),(1,0),(1,1),(0,1)]);return_.location=loc;return_.rotation_euler=rot;return return_
def gear(name,r,n,th,mat,loc,rot=(0,0,0),hole=.3):
    P=[]
    for i in range(n):
        for a,q in((.0,.90),(.18,.90),(.30,1.),(.62,1.),(.74,.90)):an=2*math.pi*(i+a)/n;P.append((r*q*math.cos(an),r*q*math.sin(an)))
    m=len(P);V=[];F=[]
    for z in(0,th):V+=[(x,y,z) for x,y in P]
    for z in(0,th):V+=[(r*hole*math.cos(math.atan2(y,x)),r*hole*math.sin(math.atan2(y,x)),z) for x,y in P]
    for i in range(m):j=(i+1)%m;F+=[(i,j,m+j,m+i),(2*m+i,3*m+i,3*m+j,2*m+j),(m+i,m+j,3*m+j,3*m+i),(j,i,2*m+i,2*m+j)]
    o=obj(name,V,F,mat,False);o.location=loc;o.rotation_euler=rot;return o
def light(loc,target,size,power,col=(1,1,1),cam=False):
    o=area(loc,target,size,power,col);o.visible_camera=cam;return o
# ------------ animation, tag points, rendering
def move(o,fn):
    """fn(t)->dict(loc=,rot=,scale=)"""
    ANIM.append((o,fn));return o
def camera(fn,lens=40):
    cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(c);bpy.context.scene.camera=c;cd.lens=lens;cd.sensor_width=36;cd.clip_start=.01;cd.clip_end=400
    def f(t):
        l,tg=fn(t)[:2];q=(Vector(tg)-Vector(l)).to_track_quat('-Z','Y').to_euler();r=fn(t)[2] if len(fn(t))>2 else 0
        if r:m=q.to_matrix()@Matrix.Rotation(math.radians(r),3,'Z');q=m.to_euler()
        return dict(loc=l,rot=q)
    move(c,f);return c
def bake(times):
    """scene frame k+1 = key k; one extra key on both sides so the Vector pass is right at the ends"""
    n=len(times);d=times[1]-times[0];TT=[times[0]-d]+list(times)+[times[-1]+d]
    for i,t in enumerate(TT):
        for o,fn in ANIM:
            q=fn(t)
            for a,p in(('loc','location'),('rot','rotation_euler'),('scale','scale')):
                if a in q:setattr(o,p,q[a]);o.keyframe_insert(p,frame=i)
    s=bpy.context.scene;s.frame_start,s.frame_end=1,n
def points(path,times):
    from bpy_extras.object_utils import world_to_camera_view as W
    s=bpy.context.scene;out={k:[] for k in PTS}
    for i in range(len(times)):
        s.frame_set(i+1)
        for k,(o,p) in PTS.items():
            v=Vector(p) if o is None else o.matrix_world@Vector(p);q=W(s,s.camera,v);out[k].append([round(q.x,5),round(1-q.y,5),round(q.z,4)])
    json.dump(dict(times=[round(t,4) for t in times],pts=out),open(path,'w'))
def exr(on=True):
    i=bpy.context.scene.render.image_settings
    if on:i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';i.exr_codec='ZIP'
