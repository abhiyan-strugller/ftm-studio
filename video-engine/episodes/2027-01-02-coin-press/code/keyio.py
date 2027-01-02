"""Reads one rendered key (colour, depth, motion) and turns its light into film colour with Blender's own AgX transform."""
import OpenEXR,numpy as np,os,glob,sysconfig,cv2
try:import PyOpenColorIO as OC
except Exception:OC=None
_p=None
def agx():
    global _p
    if _p is None:
        c=glob.glob(os.path.join(sysconfig.get_paths()['purelib'],'bpy','*','datafiles','colormanagement','config.ocio'))[0];cfg=OC.Config.CreateFromFile(c);t=OC.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX');g=OC.LegacyViewingPipeline();g.setDisplayViewTransform(t);g.setLooksOverrideEnabled(True);g.setLooksOverride('AgX - Punchy')
        _p=g.getProcessor(cfg).getDefaultCPUProcessor()
    return _p
def load(path):
    """-> BGR float32 0..1 (display), depth, vec(4)"""
    f=OpenEXR.File(path,separate_channels=True);ch={k:v for q in f.parts for k,v in q.channels.items()};g={k.split('.',1)[1]:v.pixels for k,v in ch.items() if '.' in k};k0=lambda s:next(v for k,v in g.items() if k.endswith(s))
    rgb=np.stack([k0('Combined.'+c) for c in 'RGB'],-1).astype(np.float32);z=(next((v for k,v in g.items() if k.startswith('Depth')),None)).astype(np.float32);v=np.stack([k0('Vector.'+c) for c in 'XYZW'],-1).astype(np.float32);return rgb,z,v
def tone(rgb,exposure=1.):
    a=np.ascontiguousarray(np.maximum(rgb*exposure,0).astype(np.float32));agx().apply(OC.PackedImageDesc(a,a.shape[1],a.shape[0],3));return np.clip(a,0,1)[...,::-1].copy()
