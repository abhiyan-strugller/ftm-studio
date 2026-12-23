"""Small modelling kit on top of bpy."""
import bpy,bmesh,math,os
from mathutils import Vector,Matrix,noise
HERE=os.path.dirname(os.path.abspath(__file__));R=math.radians
FONT={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for k,f in dict(xb='Inter-ExtraBold.ttf',sb='Inter-SemiBold.ttf',mono='JetBrainsMono-SemiBold.ttf').items():FONT[k]=bpy.data.fonts.load('/home/user/ftm-studio/public/fonts/'+f)
def coll(n):
    c=bpy.data.collections.get(n)
    if not c:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
    return c
def put(o,c,parent=None):
    coll(c).objects.link(o)
    if parent:o.parent=parent
    return o
def empty(n,c,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(n,None);o.location=loc;return put(o,c,parent)
def _nt(m):m.use_nodes=True;return m.node_tree
def mat(n,col,metal=0,rough=.5,emit=None,es=1,coat=0,noise_r=0,bump=0,scale=8,tex=None,texemit=0,stretch=None,sub=0):
    m=bpy.data.materials.new(n);t=_nt(m);b=t.nodes['Principled BSDF'];I=b.inputs
    I['Base Color'].default_value=(*col,1);I['Metallic'].default_value=metal;I['Roughness'].default_value=rough
    if coat:I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.08
    if emit:I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    if noise_r or bump:
        tc=t.nodes.new('ShaderNodeTexCoord');nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=scale;nz.inputs['Detail'].default_value=3
        src=tc.outputs['Object']
        if stretch:
            mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;t.links.new(src,mp.inputs[0]);src=mp.outputs[0]
        t.links.new(src,nz.inputs['Vector'])
        if noise_r:
            mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=max(.03,rough-noise_r);mr.inputs['To Max'].default_value=rough+noise_r
            t.links.new(nz.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],I['Roughness'])
        if bump:
            bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;t.links.new(nz.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],I['Normal'])
    if tex:
        im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(HERE+'/tex/'+tex);im.name='IMG'
        t.links.new(im.outputs[0],I['Base Color'])
        if texemit:t.links.new(im.outputs[0],I['Emission Color']);I['Emission Strength'].default_value=texemit
    if emit or texemit:m.cycles.emission_sampling='NONE'
    return m
def emis(n,col,s):
    m=bpy.data.materials.new(n);t=_nt(m);t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;e.name='E';t.links.new(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE';return m
def emtex(n,tex,s):
    m=emis(n,(1,1,1),s);t=m.node_tree;im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(HERE+'/tex/'+tex);im.name='IMG';t.links.new(im.outputs[0],t.nodes['E'].inputs[0]);return m
def glass(n,tint=(.85,.95,1),clear=.93,rough=.03,ior=1.45,edge=1.0):
    """thin see-through glass without refraction: clear in the middle, reflective at the edge (cheap and clean at few samples)"""
    m=bpy.data.materials.new(n);t=_nt(m);t.nodes.clear();N=t.nodes.new
    o=N('ShaderNodeOutputMaterial');mx=N('ShaderNodeMixShader');tr=N('ShaderNodeBsdfTransparent');gl=N('ShaderNodeBsdfGlossy');fr=N('ShaderNodeFresnel');ml=N('ShaderNodeMath')
    tr.inputs[0].default_value=(*[x*clear for x in tint],1);gl.inputs['Roughness'].default_value=rough;fr.inputs[0].default_value=ior;ml.operation='MULTIPLY';ml.inputs[1].default_value=edge
    L=t.links.new;L(fr.outputs[0],ml.inputs[0]);L(ml.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(gl.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0]);return m
def mesh(n,bm,m,c,loc=(0,0,0),rot=(0,0,0),parent=None,ang=35,smooth=True):
    me=bpy.data.meshes.new(n);bm.normal_update();bm.to_mesh(me);bm.free()
    if smooth:me.shade_smooth();me.set_sharp_from_angle(angle=R(ang))
    if m:me.materials.append(m)
    o=bpy.data.objects.new(n,me);o.location=loc;o.rotation_euler=rot;return put(o,c,parent)
def box(n,size,loc,m,c,bev=.02,rot=(0,0,0),parent=None,seg=2):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.45),segments=seg,affect='EDGES',profile=.5)
    return mesh(n,bm,m,c,loc,rot,parent)
def lathe(n,prof,m,c,loc=(0,0,0),rot=(0,0,0),parent=None,seg=48,ang=35):
    """profile = [(radius,z)...] spun round z"""
    bm=bmesh.new();rings=[]
    for r,z in prof:
        if r<1e-5:rings.append([bm.verts.new((0,0,z))]);continue
        rings.append([bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)])
    for a,b in zip(rings,rings[1:]):
        for i in range(seg):
            j=(i+1)%seg
            if len(a)==1 and len(b)==1:continue
            if len(a)==1:bm.faces.new((a[0],b[j],b[i]))
            elif len(b)==1:bm.faces.new((a[i],a[j],b[0]))
            else:bm.faces.new((a[i],a[j],b[j],b[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return mesh(n,bm,m,c,loc,rot,parent,ang)
def cyl(n,r,d,loc,m,c,rot=(0,0,0),bev=.01,parent=None,seg=48):
    b=min(bev,r*.4,d*.4);return lathe(n,[(0,-d/2),(r-b,-d/2),(r,-d/2+b),(r,d/2-b),(r-b,d/2),(0,d/2)],m,c,loc,rot,parent,seg)
def ring(n,ro,ri,d,loc,m,c,rot=(0,0,0),bev=.012,parent=None,seg=64):
    b=bev;return lathe(n,[(ri,-d/2+b),(ri+b,-d/2),(ro-b,-d/2),(ro,-d/2+b),(ro,d/2-b),(ro-b,d/2),(ri+b,d/2),(ri,d/2-b),(ri,-d/2+b)],m,c,loc,rot,parent,seg)
def tube(n,pts,r,m,c,parent=None,res=10):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts):p.co=(*q,1)
    cu.materials.append(m);sp.use_smooth=True;return put(bpy.data.objects.new(n,cu),c,parent)
def text(n,s,size,loc,m,c,rot=(R(90),0,0),ext=.01,f='xb',parent=None,al='CENTER',bev=0):
    cu=bpy.data.curves.new(n,'FONT');cu.body=s;cu.font=FONT[f];cu.size=size;cu.extrude=ext;cu.align_x=al;cu.align_y='CENTER';cu.bevel_depth=bev;cu.resolution_u=5;cu.materials.append(m)
    o=bpy.data.objects.new(n,cu);o.location=loc;o.rotation_euler=rot;return put(o,c,parent)
def card(n,w,h,m,c,loc=(0,0,0),rot=(0,0,0),parent=None,th=.02,edge=None,rad=.05):
    """rounded card standing in the x-z plane facing -y, picture on the front"""
    bm=bmesh.new();uv=bm.loops.layers.uv.new();pts=[]
    for cx,cz,a0 in((w/2-rad,h/2-rad,0),(-w/2+rad,h/2-rad,90),(-w/2+rad,-h/2+rad,180),(w/2-rad,-h/2+rad,270)):
        for k in range(7):a=R(a0+k*15);pts.append((cx+rad*math.cos(a),cz+rad*math.sin(a)))
    f=[bm.verts.new((x,-th/2,z)) for x,z in pts];b=[bm.verts.new((x,th/2,z)) for x,z in pts]
    ff=bm.faces.new(f);bb=bm.faces.new(b[::-1])
    for fc in(ff,bb):
        for l in fc.loops:l[uv].uv=(l.vert.co.x/w+.5,l.vert.co.z/h+.5)
    for i in range(len(pts)):
        j=(i+1)%len(pts);q=bm.faces.new((f[i],b[i],b[j],f[j]));q.material_index=1
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=mesh(n,bm,m,c,loc,rot,parent);o.data.materials.append(edge or m);return o
def gear(n,r,teeth,d,m,c,loc,rot=(R(90),0,0),parent=None,hole=.3):
    bm=bmesh.new();th=.09*r+.012;out=[]
    for i in range(teeth):
        for k,(da,rr) in enumerate(((-.27,r-th),(-.15,r+th*.9),(.15,r+th*.9),(.27,r-th))):
            a=2*math.pi*(i+da)/teeth;out.append((rr*math.cos(a),rr*math.sin(a)))
    N=len(out);inn=[(hole*r*math.cos(2*math.pi*i/N),hole*r*math.sin(2*math.pi*i/N)) for i in range(N)]
    V=lambda P,z:[bm.verts.new((x,y,z)) for x,y in P]
    a,b,p,q=V(out,-d/2),V(out,d/2),V(inn,-d/2),V(inn,d/2)
    for i in range(N):
        j=(i+1)%N;bm.faces.new((a[i],a[j],b[j],b[i]));bm.faces.new((p[j],p[i],q[i],q[j]));bm.faces.new((b[i],b[j],q[j],q[i]));bm.faces.new((a[j],a[i],p[i],p[j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return mesh(n,bm,m,c,loc,rot,parent,30)
def snowcap(n,w,d,h,loc,m,c,seed=0,holes=(),nx=56,ny=26,parent=None,over=.05):
    """lumpy snow sheet over a w x d top; holes=[(x,y,r)] melt it down round objects"""
    bm=bmesh.new();g=[]
    for j in range(ny+1):
        row=[]
        for i in range(nx+1):
            u,v=i/nx*2-1,j/ny*2-1;x,y=u*(w/2+over),v*(d/2+over)
            e=max(0,1-max(abs(u),abs(v))**8);z=h*(.45+.75*noise.noise(Vector((x*1.3+seed,y*1.3,seed)))+.25*noise.noise(Vector((x*4,y*4,seed+3))))
            z=max(.012,z)*e**.5
            for hx,hy,hr in holes:
                q=math.hypot(x-hx,y-hy);z=z*min(1,max(0,(q-hr)/.16))**.6-.05*max(0,min(1,(hr+.02-q)/.05)) if q<hr+.16 else z
            row.append(bm.verts.new((x,y,z-(h*(.65+.3*noise.noise(Vector((x*3,y*3,9))))if e<=0.001 else 0))))
        g.append(row)
    for j in range(ny):
        for i in range(nx):bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    return mesh(n,bm,m,c,loc,(0,0,0),parent,80)
def area(n,loc,target,size,energy,col,c,sy=None):
    l=bpy.data.lights.new(n,'AREA');l.energy=energy;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new(n,l);o.location=loc;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return put(o,c)
def inst(o,c,parent=None,**k):
    q=bpy.data.objects.new(o.name,o.data)
    for a,b in k.items():setattr(q,a,b)
    return put(q,c,parent)
