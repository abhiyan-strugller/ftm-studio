"""Make the approved voice again. The length stored in code/timeline.json tells which take was kept; every line goes back to its stored start, so no cut moves."""
import sys,json;sys.path.insert(0,'code');from reroll import *
L=json.load(open('code/lines.json'));T=json.load(open('code/timeline.json'));LN=T['lines'];SR=48000;out=np.zeros(int(round(T['frames']/30*SR)));worst=0;wrong=[]
for x in L:
    i=x['id'];want=LN[i][1]-LN[i][0];C=[]
    def add(r,how):a,sr=r;b=soxr.resample(a,sr,SR);C.append((abs(len(b)/SR-want),b,a,sr,how))
    for k in(.94,.97,1.,1.03,1.06):add(say(x['text'],x['voice'],x['speed']*k),('first pass',k))
    if min(c[0] for c in C)>.002:
        for t in [x['text']]+(J[i][0] if i in J and i!='l15' else []):
            for v in V:
                for s in(.88,.90,.92,.94,.96,.98,1.,1.02,1.04,1.06,1.08,1.1):add(make(t,v,s),(t[:24],v[0],s))
    d,b,a,sr,how=min(C,key=lambda c:c[0]);h=[cl(hear(a,sr)),cl(hw(a,sr))];right=[q==cl(x['text']) for q in h];worst=max(worst,d);f=int(.006*SR);b=b.copy();b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f)
    p=int(round(LN[i][0]*SR));n=min(len(b),len(out)-p);out[p:p+n]+=b[:n];sf.write(f'audio/lines/{i}.wav',a,sr);print(i,'off by',round(d*1000,1),'ms',how,'heard right',right,'' if all(right) else h,flush=True)
    if d>.03 or not any(right):wrong.append(i)
sf.write('audio/voice.wav',out,SR);print('longest difference',round(worst*1000,1),'ms, lines to look at:',wrong);sys.exit(1 if wrong else 0)
