"""l15 judged on the whole film voice, cut into pieces exactly as asr.py does it"""
from reroll import *
T=json.load(open('code/timeline.json'))['lines'];v,sr0=sf.read('audio/voice.wav');a0=int(T['l15'][0]*48000);a1=int(T['l15'][1]*48000)
def whole(a):
    x=soxr.resample(np.concatenate([v[:a0],soxr.resample(a,24000,48000),v[a1:]]),48000,16000).astype(np.float32);out=[];i=0;n=len(x);C=28*16000
    while i<n:
        j=min(n,i+C)
        if j<n:w=x[j-6*16000:j]**2;h=1600;e=[w[k:k+h].mean() for k in range(0,len(w)-h,h)];j=j-6*16000+int(np.argmin(e))*h+h//2
        if j>T['l15'][0]*16000 and i<T['l15'][1]*16000:s=RW.create_stream();s.accept_waveform(16000,x[i:j]);RW.decode_stream(s);out.append(s.result.text.strip())
        i=j
    return cl(' '.join(out))
best=None
for t in ["And a U.S. shop that can't read chips usually pays for the fakes.","And, a U.S. shop that can't read chips usually pays for the fakes.","And a U.S. shop, that can't read chips, usually pays for the fakes.","And uh U.S. shop that can't read chips usually pays for the fakes."]:
    for k in V[:3]:
        for s in(.94,.98,1.02,1.06,1.1):
            a,sr=make(t,k,s)
            if cl(hear(a,sr))!=cl(J['l15'][0][0]):continue
            w=whole(a);ok='and a us shop' in w;print(k[0],s,ok,t[:16],w[w.find('87')-10:][:0],flush=True)
            if ok and(best is None or melody(a,sr)>best[0]):best=(melody(a,sr),a,t,k[0],s)
if best:sf.write('audio/takes/l15_whole.wav',best[1],24000);print('KEPT',best[2:],round(len(best[1])/24000,2))
else:print('NONE')
