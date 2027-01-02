"""python code/points.py <shot> : writes frames/s/points_<shot>.json without rendering"""
import sys;sys.path.insert(0,'code');import scenes as S,json,bpy
from mathutils import Vector
s=sys.argv[1];S.reset(1.,1);getattr(S,'shot_'+s)();bpy.context.view_layer.update();C=bpy.context.scene
json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(S.w2c(C,C.camera,Vector(p))))] for k,p in S.PTS.items()},open(f'frames/s/points_{s}.json','w'));print(open(f'frames/s/points_{s}.json').read())
