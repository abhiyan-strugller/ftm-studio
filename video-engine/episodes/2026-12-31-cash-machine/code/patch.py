"""DO NOT USE "make": the untouched frames of a part get a little darker by the second encoding, so the new ones flash. Compose the whole part again instead (parts.sh). "list" is fine.
Recompose only some frames and splice them into the finished parts. patch.py make <file with frame numbers> | patch.py list   (list: frames in which a word panel is still opening)"""
import sys,os,subprocess,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,overlay as O
def opening():
    F=set()
    for t0,t1,L in O.REC:
        for k in range(int(t0*30)-1,min(int(t1*30)+1,O.FR)):
            t=k/30
            if t0<=t<t1:
                hh=sum(O.LH(l)*O.smooth((t-l[5])/.22) for l in L)
                if 2<=hh<41:F.add(k)
    return sorted(F)
if sys.argv[1]=='list':print(*opening())
else:
    import comp as C
    F=[int(x) for x in open(sys.argv[2]).read().split()];PT=O.Z.HERE+'/../frames/';S=sorted(int(f.split('_')[-1][:-4]) for f in glob.glob(PT+'part_*.mp4'))
    for p in S:
        n=int(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',PT+f'part_{p}.mp4'],capture_output=True,text=True).stdout.strip().strip(','));W=[k for k in F if p<=k<p+n]
        if not W:continue
        v=subprocess.run(['ffmpeg','-v','error','-i',PT+f'part_{p}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;B=1080*1920*3;e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-qp','6','-pix_fmt','yuv420p',PT+f'tmpp_{p}.mp4'],stdin=subprocess.PIPE)
        assert len(v)==n*B
        for i in range(n):e.stdin.write(C.frame(p+i).tobytes() if p+i in W else v[i*B:(i+1)*B])
        e.stdin.close();assert e.wait()==0;os.replace(PT+f'tmpp_{p}.mp4',PT+f'part_{p}.mp4');print('patched',p,W,flush=True)
