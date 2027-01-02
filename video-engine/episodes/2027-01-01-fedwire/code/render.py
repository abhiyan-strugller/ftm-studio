"""python render.py keys <samples> <threads> S1 S2a ...  |  python render.py still <scale> <samples> <u 0..1,...> S1 ...   (keys: EXR with colour, depth, motion; skips finished files)"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots as Z;from parts import *
mode=sys.argv[1];FULL=();OUT=HERE+'/../'+os.environ.get('FRM','frames')+'/keys';ST=HERE+'/../frames/still';os.makedirs(OUT,exist_ok=True);os.makedirs(ST,exist_ok=True)
def cams(path,T):
    """camera at every film frame, so light can be drawn later at exact places in space"""
    f=[fn for o,fn in ANIM if getattr(o,'type','')=='CAMERA'][0];a,b=int(round(T[0]*30))-1,int(round(T[-1]*30))+1;R=[]
    from mathutils import Euler
    for k in range(a,b+1):q=f(k/30);m=q['rot'].to_matrix() if hasattr(q['rot'],'to_matrix') else Euler(q['rot']).to_matrix();R.append([round(float(x),6) for x in q['loc']]+[round(float(m[i][j]),7) for i in range(3) for j in range(3)])
    J=json.load(open(path));J['cam0']=a;J['cam']=R;J['lens']=bpy.context.scene.camera.data.lens;json.dump(J,open(path,'w'))
def setup(k,sp,sc,path):T=Z.keys(k);s=reset(sp,sc);s.cycles.use_light_tree=k in('S7','S1a');HOOK.clear();getattr(Z,k)();bake(T);points(path,T);cams(path,T);return s,T
if __name__=='__main__':
    if mode=='plan':
        for k in sys.argv[2:] or [k for k in Z.IDS if k not in Z.NOPIC and k not in Z.BACK]:setup(k,1,.1,f'{OUT}/{k}.json');print(k,len(Z.keys(k)),flush=True)
    elif mode=='keys':
        sp,th=int(sys.argv[2]),int(sys.argv[3])
        for k in sys.argv[4:]:
            T=Z.keys(k);name=lambda t:f'{OUT}/{k}_{int(round(t*30)):04d}.exr';todo=[i for i in range(len(T)) if not os.path.exists(name(T[i]))]
            if not todo:continue
            s,T=setup(k,sp,float(os.environ.get('RS','1')),f'{OUT}/{k}.json');s.render.threads_mode='FIXED';s.render.threads=th;exr();t0=time.time()
            for i in (todo[::-1] if os.environ.get('REV') else todo):
                if os.path.exists(name(T[i])):continue
                [h(T[i]) for h in HOOK];s.frame_set(i+1);TMP=f'{OUT}/tmp{os.getpid()}_{k}.exr';s.render.filepath=TMP;s.cycles.seed=i;bpy.ops.render.render(write_still=True)
                if os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize<3e8 or os.path.getsize(TMP)<(5e6 if os.environ.get('RS','1')=='1' else 1e5):os.remove(TMP);sys.exit('DISK FULL or broken picture, stopped at '+name(T[i]))
                os.replace(TMP,name(T[i]))
            print(time.strftime('%H:%M:%S'),k,len(todo),'keys',round((time.time()-t0)/len(todo),1),'s each',flush=True)
        print('DONE',sys.argv[4:],flush=True)
    elif mode=="test":
        sc,sp,us=float(sys.argv[2]),int(sys.argv[3]),[float(x) for x in sys.argv[4].split(",")];TD=HERE+"/../frames/test";os.makedirs(TD,exist_ok=True)
        for k in sys.argv[5:]:
            try:
                s,T=setup(k,sp,sc,f"{TD}/{k}.json");s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','1'));exr();t0=time.time()
                for u in us:i=int(round(u*(len(T)-1)));[h(T[i]) for h in HOOK];s.frame_set(1+i);s.render.filepath=f"{TD}/{k}_{int(round(T[i]*30)):04d}.exr";bpy.ops.render.render(write_still=True);print("OK",k,int(round(T[i]*30)),flush=True)
                print(k,round((time.time()-t0)/len(us),1),"s each",flush=True)
            except Exception:
                import traceback;print("FAIL",k,traceback.format_exc()[-900:],flush=True)
    else:
        sc,sp,us=float(sys.argv[2]),int(sys.argv[3]),[float(x) for x in sys.argv[4].split(',')]
        for k in sys.argv[5:]:
            try:
                s,T=setup(k,sp,sc,f'{ST}/{k}.json');i_=s.render.image_settings;i_.file_format='PNG';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=.25
                for u in us:i=int(round(u*(len(T)-1)));t0=time.time();[h(T[i]) for h in HOOK];s.frame_set(1+i);s.render.filepath=f'{ST}/{k}_{int(u*100):03d}.png';bpy.ops.render.render(write_still=True);print(k,u,round(time.time()-t0,1),flush=True)
            except Exception:
                import traceback;print('FAIL',k,traceback.format_exc()[-900:],flush=True)
