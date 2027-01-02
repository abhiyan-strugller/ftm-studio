"""Small photographic toolkit on top of bpy/Cycles: real scale (metres), node materials with layered wear, lens, light, depth."""
import bpy,math,random,os,numpy as np
from mathutils import Vector
def hdr_path(n):
    import glob,sysconfig
    r=glob.glob(os.path.join(sysconfig.get_paths()['purelib'],'bpy','*','datafiles','studiolights','world',n+'.exr'))
    if not r:raise SystemExit('no hdr '+n)
    return r[0]
def reset(scale=1.0,samples=128,exposure=0.0,look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;r=s.render;r.engine='CYCLES';c=s.cycles
    c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.012;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=14;c.transmission_bounces=12;c.transparent_max_bounces=16;c.caustics_refractive=False;c.caustics_reflective=False;c.sample_clamp_indirect=6;c.blur_glossy=.6;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.7
    r.resolution_x,r.resolution_y=1080,1920;r.resolution_percentage=int(scale*100);r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
    s.view_settings.view_transform='AgX';s.view_settings.look=look;s.view_settings.exposure=exposure;return s
def world(name,u0,strength=1.0,pitch=0,tint=None,sat=1.0):
    """HDR light; u0 = which column of the panorama (0..1) sits straight behind the subject (camera looks to +Y)"""
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;n.clear()
    tc=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.radians(pitch),0,math.radians(-(u0-.5)*360-90));e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(hdr_path(name));e.interpolation='Cubic'
    hs=n.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=sat;b=n.new('ShaderNodeBackground');b.inputs['Strength'].default_value=strength;o=n.new('ShaderNodeOutputWorld')
    l.new(tc.outputs['Generated'],mp.inputs[0]);l.new(mp.outputs[0],e.inputs[0]);l.new(e.outputs[0],hs.inputs['Color']);src=hs.outputs[0]
    if tint:
        m=n.new('ShaderNodeVectorMath');m.operation='MULTIPLY';m.inputs[1].default_value=tint;l.new(src,m.inputs[0]);src=m.outputs[0]
    l.new(src,b.inputs[0]);l.new(b.outputs[0],o.inputs[0]);return b
def camera(loc,target,lens=85,f=2.8,focus=None,roll=0,shift=(0,0)):
    cd=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cd);bpy.context.collection.objects.link(c);bpy.context.scene.camera=c;c.location=loc
    c.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.rotation_euler.rotate_axis('Z',math.radians(roll));cd.lens=lens;cd.sensor_width=36;cd.clip_start=.005;cd.clip_end=500;cd.shift_x,cd.shift_y=shift
    cd.dof.use_dof=True;cd.dof.aperture_fstop=f;cd.dof.aperture_blades=9;cd.dof.aperture_rotation=.3
    fp=Vector(focus if focus is not None else target);cd.dof.focus_distance=(fp-Vector(loc)).dot((c.rotation_euler.to_matrix()@Vector((0,0,-1))));return c
def area(loc,target,size,power,col=(1,1,1),shape='RECTANGLE',spread=180):
    d=bpy.data.lights.new('a','AREA');d.shape=shape;d.size=size[0];d.size_y=size[1];d.energy=power;d.color=col;d.spread=math.radians(spread);o=bpy.data.objects.new('a',d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
# ---------------- node material builder
class Mat:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.n=s.m.node_tree.nodes;s.l=s.m.node_tree.links;s.n.clear();s.p=s.n.new('ShaderNodeBsdfPrincipled');s.o=s.n.new('ShaderNodeOutputMaterial');s.l.new(s.p.outputs[0],s.o.inputs[0]);s.tc=s.n.new('ShaderNodeTexCoord')
    def set(s,**k):
        for a,v in k.items():s.plug(v,s.p.inputs[a.replace('_',' ')])
        return s
    def plug(s,v,i):
        if hasattr(v,'is_output'):s.l.new(v,i)
        elif isinstance(v,(tuple,list)) and len(v)==3 and i.type=='RGBA':i.default_value=(*v,1)
        else:i.default_value=v
    def co(s,scale=(1,1,1),rot=(0,0,0),kind='Object',loc=(0,0,0)):
        q=s.n.new('ShaderNodeMapping');q.inputs['Scale'].default_value=scale;q.inputs['Rotation'].default_value=rot;q.inputs['Location'].default_value=loc;s.l.new(s.tc.outputs[kind],q.inputs[0]);return q.outputs[0]
    def noise(s,scale,detail=4,rough=.55,dist=0,v=None):
        q=s.n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=scale;q.inputs['Detail'].default_value=detail;q.inputs['Roughness'].default_value=rough;q.inputs['Distortion'].default_value=dist;s.l.new(v or s.tc.outputs['Object'],q.inputs['Vector']);return q.outputs[0]
    def vor(s,scale,out='Distance',feature='F1',v=None,rand=1):
        q=s.n.new('ShaderNodeTexVoronoi');q.feature=feature;q.inputs['Scale'].default_value=scale;q.inputs['Randomness'].default_value=rand;s.l.new(v or s.tc.outputs['Object'],q.inputs['Vector']);return q.outputs[out]
    def ramp(s,f,stops,interp='LINEAR'):
        q=s.n.new('ShaderNodeValToRGB');e=q.color_ramp;e.interpolation=interp
        while len(e.elements)<len(stops):e.elements.new(.5)
        for el,(p,c) in zip(e.elements,stops):el.position=p;el.color=(*c,1) if isinstance(c,tuple) else (c,c,c,1)
        s.l.new(f,q.inputs[0]);return q.outputs[0]
    def math(s,op,a,b=0.,clamp=False):
        q=s.n.new('ShaderNodeMath');q.operation=op;q.use_clamp=clamp;s.plug(a,q.inputs[0]);s.plug(b,q.inputs[1]);return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.n.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=mode;s.plug(f,q.inputs[0]);s.plug(a,q.inputs[6]);s.plug(b,q.inputs[7]);return q.outputs[2]
    def bump(s,h,strength=.3,dist=.001,normal=None):
        q=s.n.new('ShaderNodeBump');q.inputs['Strength'].default_value=strength;q.inputs['Distance'].default_value=dist;s.l.new(h,q.inputs['Height'])
        if normal:s.l.new(normal,q.inputs['Normal'])
        return q.outputs[0]
    def img(s,path,v=None,ext='CLIP',cs='Non-Color'):
        q=s.n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(path);q.image.colorspace_settings.name=cs;q.extension=ext;q.interpolation='Cubic';s.l.new(v or s.tc.outputs['UV'],q.inputs[0]);return q.outputs[0]
    def rnd(s):q=s.n.new('ShaderNodeObjectInfo');return q.outputs['Random']
    def geo(s,k):q=s.n.new('ShaderNodeNewGeometry');return q.outputs[k]
# ---------------- geometry
def obj(name,v,f,mat=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        L=me.uv_layers.new();idx=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',idx);L.data.foreach_set('uv',np.asarray(uv,np.float32)[idx].ravel())
    if mat:me.materials.append(mat.m if isinstance(mat,Mat) else mat)
    return o
def revolve(name,prof,mat,seg=160,wob=None,close=False):
    """profile = [(r,z)...]; wob(theta,z,r)->r gives handmade unevenness"""
    P=len(prof);v=[];f=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof:
            q=wob(a,z,r) if wob else r;v.append((q*math.cos(a),q*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(P if close else P-1):
            m=(k+1)%P;f.append((i*P+k,j*P+k,j*P+m,i*P+m))
    o=obj(name,v,f,mat);import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-7);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();return o
def smooth_prof(p,n=4):
    """Catmull-Rom through profile points"""
    p=np.array(p,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(q)-2):
        for k in range(n):
            t=k/n;a,b,c,d=q[i-1:i+3];o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(p[-1]);o=np.array(o);o[:,0]=np.maximum(o[:,0],0);return [tuple(x) for x in o]
def grid(name,fn,nu,nv,mat,smooth=True):
    """fn(U,V)->(n,3) for U,V in 0..1"""
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv));u,v=u.ravel(),v.ravel();P=fn(u,v);i=np.arange(nu*nv).reshape(nv,nu);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);return obj(name,P,f,mat,smooth,uv=np.stack([u,v],1))
def rbox(name,size,rad,mat,seg=5,loc=(0,0,0),rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);m=o.modifiers.new('b','BEVEL');m.width=rad;m.segments=seg;m.limit_method='NONE';o.data.polygons.foreach_set('use_smooth',[True]*6);o.location=loc;o.rotation_euler=rot
    w=o.modifiers.new('wn','WEIGHTED_NORMAL');w.keep_sharp=False;o.data.materials.append(mat.m);return o
def tube(name,pts,r,mat,seg=20,cyc=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=seg//4;c.use_fill_caps=True;c.resolution_u=12;s=c.splines.new('BEZIER' if 0 else 'NURBS');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,1);s.points[i].radius=r[i] if isinstance(r,(list,tuple)) else r
    s.use_endpoint_u=True;s.order_u=4;s.use_cyclic_u=cyc;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(mat.m);return o
def crumbs(n,area_,mat,z=0,r=(.0002,.0007),seed=1,avoid=None):
    R=random.Random(seed);v=[];f=[]
    for _ in range(n):
        x,y=R.uniform(*area_[0]),R.uniform(*area_[1])
        if avoid and avoid(x,y):continue
        q=r[0]*(r[1]/r[0])**(R.random()**2);b=len(v)
        for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):v.append((x+d[0]*q*R.uniform(.5,1.4),y+d[1]*q*R.uniform(.5,1.4),z+q*.5+d[2]*q*R.uniform(.3,.9)))
        for a in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)):f.append([b+i for i in a])
    return obj('crumbs',v,f,mat,False)
def glass(name='glass',tint=(.985,1,.992),rough=.0,smudge=True):
    m=Mat(name);sm=m.ramp(m.noise(38,6,.6,.4),[(.45,rough),(.78,rough+(.10 if smudge else 0))]);wav=m.bump(m.noise(55,2),.035,.002)
    m.set(Base_Color=tint,Roughness=sm,IOR=1.5,Transmission_Weight=1.0,Normal=wav)
    lp=m.n.new('ShaderNodeLightPath');tr=m.n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.93,.95,.94,1);mx=m.n.new('ShaderNodeMixShader');m.l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);m.l.new(m.p.outputs[0],mx.inputs[1]);m.l.new(tr.outputs[0],mx.inputs[2]);m.l.new(mx.outputs[0],m.o.inputs[0]);return m
def depth(path,near=None,far=None):
    """distance along the lens axis for a 270x480 grid, white = near, saved as 8-bit PNG"""
    import cv2
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();c=s.camera;mw=c.matrix_world;fr=[mw@v for v in c.data.view_frame(scene=s)];o=mw.translation;ax=(mw.to_3x3()@Vector((0,0,-1))).normalized();tr,br,bl,tl=fr;W,H=(54,96) if len(s.objects)>900 else (135,240);D=np.full((H,W),1e3,np.float32)
    for y in range(H):
        for x in range(W):
            u,v=(x+.5)/W,(y+.5)/H;p=tl+(tr-tl)*u+(bl-tl)*v;d=(p-o).normalized();h,q,*_=s.ray_cast(dg,o+d*.01,d)
            if h:D[y,x]=(q-o).dot(ax)
    ok=D<900;n=near or np.percentile(D[ok],1);f=far or np.percentile(D[ok],97);z=np.clip((1/np.maximum(D,1e-4)-1/f)/(1/n-1/f),0,1);cv2.imwrite(path,(z*255).astype(np.uint8))
def render(path):
    s=bpy.context.scene;s.render.filepath=path;import time;t=time.time();bpy.ops.render.render(write_still=True);print('rendered',path,round(time.time()-t,1),'s',flush=True)
