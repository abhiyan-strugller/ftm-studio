"""python code/linecheck.py audio/mix.wav: every line of the finished sound (voice, music and effects together) cut out and read by both recognisers, numbers included"""
import sys;sys.path.insert(0,'code');from voice import *
a,sr=sf.read(sys.argv[1]);a=a.mean(1) if a.ndim>1 else a;L=json.load(open('code/lines.json'));T=json.load(open('code/timeline.json'))['lines'];bad=0
for x in L:
    s,e=T[x['id']];q=a[max(0,int((s-.12)*sr)):int((e+.15)*sr)];h=[hear(q,sr),hw(q,sr)];ok=[norm(k)==norm(x['text']) for k in h]
    if not all(ok):bad+=not any(ok);print(x['id'],'parakeet' if not ok[0] else '','whisper' if not ok[1] else '','|',h[0] if not ok[0] else '','|',h[1] if not ok[1] else '')
print('lines',len(L),'wrong in both:',bad);sys.exit(int(bad>0))
