"""python render.py <worker> <workers> <outdir> [w h spp]  - restartable: frames already on disk are skipped"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
import shots
k,n,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];w,h,spp=(int(x) for x in(sys.argv[4:7] or (810,1440,2)))
shots.setup(w,h,spp);X=shots.X
for sh in 'ADECFJGHIK':
    a,b,_=shots.SH[sh];a=a-(X if a>0 else 0);b=b+(X if b<shots.END else 0)
    shots.render(sh,list(range(a,b))[k::n],out,1)
print('WORKER DONE',flush=True)
