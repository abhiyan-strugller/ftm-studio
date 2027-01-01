"""l15 once more, judged inside the real stretch of film (whisper reads up to 28 s at a time)"""
from reroll import *
T=json.load(open('code/timeline.json'));v,sr0=sf.read('audio/voice.wav');v=soxr.resample(v,48000,24000);sr=24000;L=T['lines'];A=v[int((L['l12a'][0]-.3)*sr):int((L['l14'][1]+1.1)*sr)];Z_=v[int((L['l15'][1]+.4)*sr):int((L['l16'][1]+.3)*sr)];best=None
for t in ["And a U.S. shop, that can't read chips, usually pays for the fakes.","And, a U.S. shop that can't read chips usually pays for the fakes.","And a U.S. shop that can't read chips, usually pays for the fakes."]:
    for k in V:
        for s in(.94,.98,1.02,1.06):
            a,_=make(t,k,s);h=[cl(hear(a,sr)),cl(hw(a,sr))]
            if not all(x==cl(t) for x in h):continue
            h2=[cl(f(np.concatenate([A,a,Z_]),sr)) for f in(hear,hw)];ok=all('and a us shop' in x for x in h2);print(k[0],s,ok,t[:20],flush=True)
            if ok and(best is None or melody(a,sr)>best[0]):best=(melody(a,sr),a,t,k[0],s)
if best:sf.write('audio/takes/l15_new.wav',best[1],sr);print('KEPT',best[2:],round(len(best[1])/sr,2))
else:print('NONE')
