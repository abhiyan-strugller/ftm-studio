"""Where every tagged part and snowflake lands on screen, for every frame (no rendering)."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
import shots,json,bpy,math
from bpy_extras.object_utils import world_to_camera_view as wv
from mathutils import Vector
s=shots.setup(810,1440,1);cam=s.camera
P=dict(A=dict(button=(-.55,.45,6.02),guard=(-.70,.08,6.20),globe=(1.52,.90,6.76),runway=(1.0,.3,6.16),plane=None),C=dict(board=(1.10,.80,6.345),plane=(1.0,.5,6.17)),
 D=dict(money=(.42,.36,4.5),flap=(-.12,.72,3.2),porthole=(-1.40,1.3,4.42),safe=(-1.15,.6,1.0),door=(-.80,.2,1.5)),E=dict(porthole=(-1.40,1.3,4.42),pipe=(1.18,.5,2.75),tray=(1.45,.5,.80),card=(1.5,.95,1.6)),
 F=dict(credit=(.2,.3,1.55),shutter=(1.2,.08,1.6)),G=dict(dial=(20.7,1.1,4.5),seat=(20.3,.5,2.4),coins=(20.2,.4,1.0)),H=dict(status=(-20,.2,1.6)),I=dict(button=(-.6,.45,6.0)),K=dict(credit=(.25,.3,1.7)),J=dict(button=(-.95,.3,6.0),globe=(1.0,.3,6.9),credit=(0,.3,1.68),cash=(1.17,.5,.95)))
out={}
for sh,(a,b,_) in shots.SH.items():
    out[sh]={}
    for fr in range(a-(shots.X if a else 0),b+(shots.X if b<shots.END else 0)):
        t=fr/30;shots.setcam(sh,t);bpy.context.view_layer.update();d={}
        for n,p in P[sh].items():
            if p:q=wv(s,cam,Vector(p));d[n]=[round(q.x,4),round(1-q.y,4),round(q.z,3)]
        f=[]
        for L in shots.flakes(sh,t):
            for x,y,z,r in L:
                q=wv(s,cam,Vector((x,y,z)))
                if q.z>.05 and -.1<q.x<1.1 and -.1<q.y<1.1:f.append([round(q.x,4),round(1-q.y,4),round(r/(2*q.z*math.tan(cam.data.angle/2)),5),round(q.z,3)])
        out[sh][fr]=dict(p=d,f=f)
json.dump(out,open(__file__.rsplit('/',1)[0]+'/../frames/meta.json','w'));print('meta ok',sum(len(v) for v in out.values()))
