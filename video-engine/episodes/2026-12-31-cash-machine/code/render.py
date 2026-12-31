"""python render.py keys <samples> <threads> S1 S2a ...  |  python render.py still <scale> <samples> <u 0..1> S1 ...   (keys: EXR with colour, depth, motion; skips finished files)"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots as Z;from parts import *
mode=sys.argv[1];FULL=('S1b','S2','S4','S17','S18')      # slow shots with fine print: full size
OUT=HERE+'/../frames/keys';os.makedirs(OUT,exist_ok=True);os.makedirs(HERE+'/../frames/still',exist_ok=True)
if mode=='keys':
    sp,th=min(3,int(sys.argv[2])),int(sys.argv[3])
    for k in sys.argv[4:]:
        T=Z.keys(k);todo=[i for i in range(len(T)) if not os.path.exists(f'{OUT}/{k}_{i:03d}.exr')]
        if not todo:continue
        s=reset(sp,1. if k in FULL else .85);s.render.threads_mode='FIXED';s.render.threads=th;getattr(Z,k)();bake(T);points(f'{OUT}/{k}.json',T);exr();t0=time.time()
        for i in (todo[::-1] if os.environ.get('REV') else todo):      # REV=1: a second process helps from the other end
            if os.path.exists(f'{OUT}/{k}_{i:03d}.exr'):continue
            s.frame_set(i+1);TMP=f'{OUT}/tmp{os.getpid()}_{k}_{i:03d}.exr';s.render.filepath=TMP;s.cycles.seed=0 if k in Z.LOOP else i;bpy.ops.render.render(write_still=True);os.replace(TMP,f'{OUT}/{k}_{i:03d}.exr')
        print(time.strftime('%H:%M:%S'),k,len(todo),'keys',round((time.time()-t0)/len(todo),1),'s each',flush=True)
    print('DONE',sys.argv[4:],flush=True)
else:
    sc,sp,us=float(sys.argv[2]),int(sys.argv[3]),[float(x) for x in sys.argv[4].split(',')]
    for k in sys.argv[5:]:
        try:
            T=Z.keys(k);s=reset(sp,sc);getattr(Z,k)();bake(T);points(f'{HERE}/../frames/still/{k}.json',T);i_=s.render.image_settings;i_.file_format='PNG';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy'
            for u in us:t0=time.time();s.frame_set(1+int(round(u*(len(T)-1))));s.render.filepath=f'{HERE}/../frames/still/{k}_{int(u*100):03d}.png';bpy.ops.render.render(write_still=True);print(k,u,round(time.time()-t0,1),flush=True)
        except Exception as e:
            import traceback;print('FAIL',k,traceback.format_exc()[-700:],flush=True)
