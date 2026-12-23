"""Shot list: camera moves + what the machine does. render(shot, frames)"""
import sys,os,json,math,time
import numpy as np
from scipy.interpolate import PchipInterpolator
import bpy
from mathutils import Vector
from kit import R
import world as W
from world import O,ss,slam,lerp,flow,tank
FPS=30;X=5   # X = extra frames each side for dissolves
TL=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/timeline.json'));END=TL['frames']
# shot: (first frame, last frame+1, what is visible)
OUTS=('OUT','LO','CAB','TOP','GIN');INS=('LI','CAB','INT')
f=lambda t:int(round(t*FPS))
SH=dict(A=(0,f(11.0),OUTS),C=(f(11.0),f(16.08),('GIN','TOP','LO','OUT')),D=(f(16.08),f(23.1),INS),E=(f(23.1),f(28.22),INS),F=(f(28.22),f(33.48),INS),
        G=(f(33.48),f(40.58),('CAN','LC')),H=(f(40.58),f(44.24),('PH','LP')),I=(f(44.24),f(45.80),OUTS),K=(f(45.80),f(47.62),INS),J=(f(47.62),END,OUTS+('INT','LI')))
FIRST=((-.95,-1.75,7.42),(-.95,.62,6.03),40,-5)
CAM=dict(
 A=[(0,)+FIRST,(1.9,(-.82,-1.25,7.22),(-.95,.62,6.03),40,-1),(3.3,(-.70,-1.55,7.15),(-.90,.62,6.08),38,0),(4.7,(.35,-3.0,7.15),(.72,.7,6.42),39,1.5),(6.6,(1.0,-3.55,7.0),(1.0,.7,6.50),41,0),(9.0,(1.25,-3.0,6.9),(1.0,.7,6.50),38,-.6),(11.2,(1.55,-1.75,6.72),(1.0,.7,6.52),34,-1.5)],
 C=[(10.8,(1.52,.02,6.26),(1.0,.74,6.36),62,-4),(13.4,(1.16,-.02,6.36),(.965,.80,6.45),62,0),(16.3,(.88,.08,6.42),(.952,.83,6.47),62,1.5)],
 D=[(15.8,(.55,-5.6,5.3),(0,.7,4.3),37,2),(17.6,(.10,-5.0,4.3),(-.22,.7,3.75),40,0),(19.7,(-.30,-4.7,3.9),(-.80,.7,3.72),42,-1),(21.4,(-.55,-4.0,2.5),(-1.05,.7,1.52),40,0),(23.4,(-.70,-3.8,1.9),(-1.10,.7,1.20),40,0)],
 E=[(22.9,(-1.1,-4.3,4.3),(-.95,.7,3.95),38,-2),(24.3,(-.60,-4.6,4.0),(-.58,.7,3.58),41,-.5),(26.2,(.75,-3.8,2.7),(1.02,.7,1.95),40,1),(28.5,(.80,-4.0,2.05),(1.13,.7,1.28),40,0)],
 F=[(28.0,(-.60,-2.75,1.30),(0,.3,1.72),38,3),(29.6,(-.20,-2.60,1.62),(0,.3,1.70),37,1),(31.0,(.02,-2.75,1.75),(.10,.3,1.68),39,0),(32.2,(.85,-4.1,1.85),(1.14,.3,1.40),42,-1),(33.8,(1.05,-3.8,1.82),(1.17,.3,1.38),41,0)],
 G=[(33.3,(18.7,-5.6,4.6),(20,1,3.65),42,-3),(35.2,(19.7,-6.6,3.9),(20,1,3.28),42,0),(37.9,(20.25,-6.1,3.3),(20,1,3.02),42,0),(39.4,(20.35,-4.2,2.2),(20,.7,1.35),42,.5),(40.8,(20.3,-3.7,1.9),(20,.7,1.12),42,1)],
 H=[(40.4,(-21.2,-5.2,2.3),(-20,.4,1.95),38,-3),(42.3,(-20.3,-4.7,2.0),(-20,.4,2.02),39,0),(44.5,(-19.6,-4.2,1.85),(-20,.4,2.0),38,1.5)],
 I=[(44.0,(-1.75,-1.45,6.95),(-.95,.62,6.02),40,3),(46.0,(-1.15,-1.15,7.35),(-.95,.62,5.98),34,0)],
 K=[(45.6,(.65,-2.9,2.05),(0,.3,1.74),38,-2),(47.9,(.25,-2.55,1.78),(0,.3,1.74),37,1)],
 J=[(47.4,(.35,-4.5,1.75),(.56,.5,1.42),42,-1.5),(48.7,(.65,-4.7,1.95),(.56,.5,1.46),42,0),(49.75,(-.1,-8.4,4.6),(-.1,.7,4.0),43,0),(50.95,(-.93,-2.2,7.43),(-.95,.62,6.02),40,-4.6),(END/FPS,)+FIRST])
_c={}
def cam(sh,t):
    if sh not in _c:
        K=CAM[sh];T=[k[0] for k in K];Y=np.array([[*k[1],*k[2],k[3],k[4]] for k in K],float);_c[sh]=PchipInterpolator(T,Y,axis=0) if len(K)>2 else (lambda t,T=T,Y=Y:Y[0]+(Y[1]-Y[0])*min(1.1,max(-.1,(t-T[0])/(T[1]-T[0]))))
    y=np.array(_c[sh](t));s=.012*(3 if sh=='J' else .25 if sh in'C' else 1);k=min(1,t/.8)*min(1,(END/FPS-t)/.8) if sh in 'AJ' else 1
    y[0]+=k*s*math.sin(t*1.3);y[2]+=k*s*math.sin(t*1.7+1)
    if sh=='A':y[2]+=.02*math.exp(-9*max(0,t-2.22))*math.sin(60*(t-2.22))*(t>2.22)
    if sh=='D':y[2]+=.016*math.exp(-8*max(0,t-22.35))*math.sin(55*(t-22.35))*(t>22.35)
    if sh=='F':y[2]+=.016*math.exp(-8*max(0,t-32.08))*math.sin(55*(t-32.08))*(t>32.08)
    return y
def setcam(sh,t):
    y=cam(sh,t);c=bpy.context.scene.camera;c.location=y[:3];d=Vector(y[3:6])-Vector(y[:3]);q=d.to_track_quat('-Z','Y');c.rotation_mode='QUATERNION'
    from mathutils import Quaternion
    c.rotation_quaternion=q@Quaternion((0,0,1),R(y[7]));c.data.angle=R(y[6])
def pulse(t):return .22+.26*(.5+.5*math.sin(t*2*math.pi*1.25-1.2))
def state(sh,t):
    O['back'].location.z=15.4+(1.2 if sh in'AI' else 1.6 if sh=='C' else 1.2*ss(48.8,50.5,t) if sh=='J' else 0)
    W.rest() if state.last!=sh else None;state.last=sh
    S=sh
    if S=='A':
        W.button(0,slam(1.93,2.22,t),pulse(t) if t<2.0 else lerp(pulse(2.0),.12,ss(2.1,2.5,t)));W.globe_planes(t);W.board(t,99)
    if S=='C':
        W.globe_planes(t,2);W.board(t,13.80);O['beac'].hide_render=(t*1.6)%1>.5
    if S=='D':
        k=ss(17.35,17.75,t);W.pressrod(k,-1);W.gears(-.47*ss(17.40,17.85,t));flow(O['fl'],O['PL'],t,17.75,38,None);tank(1-.80*ss(17.8,21.2,t))
        W.port(t,True,lerp(-.11,.11,ss(16.1,23.1,t)));c=slam(21.75,22.35,t);O['door'].rotation_euler=(0,0,R(-86*(1-c)));O['wheel'].rotation_euler=(0,R(200)*ss(22.35,23.2,t),0)
    if S=='E':
        W.pressrod(1-ss(23.0,23.5,t),-1);O['door'].rotation_euler=(0,0,0);flow(O['fl'],O['PL'],t,0,30,None,True)
        W.port(t,t<24.05,.10);k=ss(24.15,24.55,t);W.pressrod(k,1);W.gears(lerp(-.47,.47,ss(24.2,24.7,t)));flow(O['fr'],O['PR'],t,24.6,42,None);tank(1-.85*ss(24.65,27.6,t))
    if S=='F':
        W.gears(.47);W.pressrod(1,1);O['door'].rotation_euler=(0,0,0);flow(O['fl'],O['PL'],t,0,30,None,True);flow(O['fr'],O['PR'],t,0,30,None,True);tank(.15);W.port(t,False,.1)
        z=2.30-.62*ss(28.55,29.35,t);g=ss(31.15,31.75,t);W.credit(z-.05*g,.32-2.6*g*g,rx=R(-4)*math.sin(t*2)*ss(29.3,29.8,t)*(1-g)+R(-25)*g,rz=R(7)*math.sin(t*1.5)*ss(29.3,29.8,t)*(1-g),x=-.75*g*g)
        O['cred'].hide_render=g>.985;W.shutter(slam(31.72,32.08,t));W.lamp(t<31.2)
    if S=='G':
        a=ss(34.6,38.45,t)*.55+.45*min(1,max(0,(t-34.6)/3.85));n=48*a;O['hand'].rotation_euler=(0,2*math.pi*a,0)
        for i,(on,off) in enumerate(O['ticks']):on.hide_render=i<n-.01 and a>0;off.hide_render=not on.hide_render
        for i,e in enumerate(O['seats']):e.location.x=O['cx']-2.6+((i*1.04+(t-33)*.62)%5.2);
        O['hatch'].rotation_euler=(R(-118)*ss(38.55,38.95,t),0,0);flow(O['fc'],None,t,38.80,60,(O['cx'],.98,1.12))
    if S=='H':
        O['ptex'][0].hide_render=t>=42.15;O['ptex'][1].hide_render=t<42.15;u=(t-42.0)/2.6;O['pplane'].location=(-20-5.5+9.5*u,7.5,4.3+1.5*u);O['pplane'].rotation_euler=(R(18),R(-9),0);W.hide(O['pplane'],t<41.9)
    if S=='I':W.button(ss(45.02,45.20,t)-.6*ss(45.3,45.6,t),1-ss(44.30,44.78,t),pulse(t)+.22*ss(45.02,45.15,t)*(1-ss(45.25,45.8,t)));W.globe_planes(t);W.board(t,-9)
    if S=='K':
        W.port(t,True,.2);tank(.9);W.credit(1.68+.62*ss(46.55,46.85,t),rz=R(5)*math.sin(t*2)*(1-ss(46.4,46.6,t)));W.lamp(t<46.55)
    if S=='J':
        T=t-END/FPS;W.button(0,0,pulse(T));W.globe_planes(T);W.board(t,99);W.credit(1.68);tank(1);flow(O['fr'],O['PR'],t,0,30,None,True);W.gears(.0)
        for n,e in(('li',270),('li2',80)):bpy.data.lights[n].energy=e*(1-ss(49.3,50.6,t))+.001
state.last=None
def flakes(sh,t):
    T=t-END/FPS if sh=='J' else t          # J ends exactly where A starts
    a=W.snow_out(T) if sh in 'AIJ' else [(x-20,y,z*.8-.4,q) for x,y,z,q in W.snow_out(t)] if sh=='H' else []
    b=W.snow_globe(T,.35) if sh in'AIJ' else W.snow_globe(t,1) if sh=='C' else []
    return a,b
def setup(w,h,spp):
    M=W.build();s=bpy.context.scene;c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.sensor_fit='VERTICAL';c.clip_start=.01;c.clip_end=200
    r=s.render;r.engine='CYCLES';r.resolution_x=w;r.resolution_y=h;r.use_persistent_data=True;r.image_settings.file_format='JPEG';r.image_settings.quality=97
    y=s.cycles;y.samples=spp;y.use_adaptive_sampling=False;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.denoising_quality='BALANCED';y.denoising_prefilter='FAST';y.max_bounces=4;y.diffuse_bounces=2;y.glossy_bounces=3;y.transmission_bounces=2;y.transparent_max_bounces=10
    y.sample_clamp_indirect=3;y.sample_clamp_direct=12;y.caustics_reflective=False;y.caustics_refractive=False;y.blur_glossy=1.0;y.use_light_tree=False
    v=s.view_settings;v.view_transform='Khronos PBR Neutral';v.exposure=0
    from kit import coll
    for n in('GIN','TOP'):pass
    for o in bpy.data.objects:
        if o.type in('MESH','CURVE') and o.data.materials and o.data.materials[0] and o.data.materials[0].name in('gl','pipe','globe'):o.visible_shadow=False;o.visible_diffuse=False
    return s
def render(sh,frames,out,thr=1):
    s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=thr;W.shotvis(SH[sh][2]);os.makedirs(f'{out}/{sh}',exist_ok=True)
    s.cycles.seed=0
    for fr in frames:
        p=f'{out}/{sh}/{fr:04d}.jpg'
        if os.path.exists(p) and os.path.getsize(p)>9000:continue
        t=fr/FPS;state(sh,t);setcam(sh,t);s.cycles.seed=fr*7+3;q=time.time();s.render.filepath=p[:-4]+f'.tmp{os.getpid()}.jpg';bpy.ops.render.render(write_still=True);os.replace(s.render.filepath,p);print('F',sh,fr,round(time.time()-q,2),flush=True)
