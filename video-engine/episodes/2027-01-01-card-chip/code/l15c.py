"""l15 with a clearer first word, judged on the whole film voice by both recognisers and by its timing (the pictures follow 'usually' and 'pays')"""
from reroll import *
T=json.load(open('code/timeline.json'));L=T['lines'];v,_=sf.read('audio/voice.wav');a0=int(L['l15'][0]*48000);a1=int(L['l16'][0]*48000);t16=[w['s'] for w in T['words'] if w['line']=='l15' and w['w'] in('usually','pays')]
def put(a):b=soxr.resample(a,24000,48000);q=np.zeros(a1-a0);q[:min(len(b),len(q))]=b[:len(q)];return np.concatenate([v[:a0],q,v[a1:]])
def whole(a):
    x=soxr.resample(put(a),48000,16000).astype(np.float32);out=[];i=0;n=len(x);C=28*16000
    while i<n:
        j=min(n,i+C)
        if j<n:w=x[j-6*16000:j]**2;h=1600;e=[w[k:k+h].mean() for k in range(0,len(w)-h,h)];j=j-6*16000+int(np.argmin(e))*h+h//2
        if j>L['l15'][0]*16000 and i<L['l15'][1]*16000:s=RW.create_stream();s.accept_waveform(16000,x[i:j]);RW.decode_stream(s);out.append(s.result.text.strip())
        i=j
    return cl(' '.join(out))
def times(a):
    x=soxr.resample(np.concatenate([np.zeros(2400),a,np.zeros(4800)]),24000,16000).astype(np.float32);s=RP.create_stream();s.accept_waveform(16000,x);RP.decode_stream(s);R=s.result;W=[]
    for t,ts in zip(R.tokens,R.timestamps):
        if t.startswith((' ','\u2581')) or not W:W.append([t.strip(' \u2581'),float(ts)-.1])
        else:W[-1][0]+=t
    return [L['l15'][0]+q for w,q in W if w in('usually','pays')],W
if __name__=='__main__':
    best=None;k=0
    for t in ["But a U.S. shop that can't read chips usually pays for the fakes.","But a US shop that can't read chips usually pays for the fakes.","But, a U.S. shop that can't read chips usually pays for the fakes."]:
        for vo in V[:3]:
            for s in(.98,1.02,1.06,1.10):
                a,sr=make(t,vo,s);h=[cl(hear(a,sr)),cl(hw(a,sr))];k+=1
                if not all(x=='but a us shop that can\'t read chips usually pays for the fakes' for x in h):print('no',h,flush=True);continue
                w=whole(a);tt,W=times(a);ok='but a us shop that' in w;off=max(abs(x-y) for x,y in zip(tt,t16)) if len(tt)==2 else 9;m=melody(a,sr);print(vo[0],s,'whole',ok,'dur',round(len(a)/sr,2),'off',round(off,2),'melody',round(m,2),'' if ok else w[w.find('87'):][:60],flush=True)
                if ok and off<.16 and len(a)/sr<4.25 and(best is None or m>best[0]):best=(m,a,t,vo[0],s,W,k);sf.write('audio/takes/l15c_%d.wav'%k,a,sr)
    if best:sf.write('audio/takes/l15c.wav',best[1],24000);json.dump(best[5],open('audio/takes/l15c.json','w'));print('KEPT',best[2:5],round(len(best[1])/24000,2),best[5])
    else:print('NONE')
