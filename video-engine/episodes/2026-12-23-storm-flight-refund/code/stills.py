import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
import shots,time,os
w,h,spp,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
t=time.time();s=shots.setup(w,h,spp);s.cycles.denoising_quality=os.environ.get('Q','BALANCED');s.cycles.denoising_prefilter=os.environ.get('PF','FAST');print('build',round(time.time()-t,1))
for a in sys.argv[5:]:
    sh,ts=a.split(':')
    for x in ts.split(','):shots.render(sh,[int(round(float(x)*30))],out,4)
