"""Join the voice lines (long pauses tightened) and work out word times. Writes audio/voice.wav (48k mono) and code/timeline.json"""
import json,re,itertools,numpy as np,soundfile as sf,soxr
FPS=30
lines=json.load(open('code/lines.json'));SR=24000
GAP={"L1":.42,"L2":.20,"L3":.42,"L4":.40,"L5":.36,"L6":.34,"L7":.36,"L8":.30,"L9":.85}
LEAD=.12;KEEP=.25
def syl(w):
    w=re.sub(r'[^a-z0-9.$-]','',w.lower())
    sp={'forty-nine':3,'forty-eight':3,'u.s.':2,'non-refundable':5,'canada':3}
    if w in sp:return sp[w]+.4
    n=len(re.findall(r'[aeiouy]+',w))
    if w.endswith('e') and n>1 and not w.endswith('le'):n-=1
    if w.endswith('ed') and n>1 and not w.endswith(('ted','ded')):n-=1
    return max(1,n)+.12*len(w)*.5
def pauses(a):
    h=int(.01*SR);e=np.array([np.sqrt((a[k:k+h]**2).mean()) for k in range(0,len(a)-h,h)]);q=e<.012
    out=[];s=None
    for k,v in enumerate(list(q)+[False]):
        if v and s is None:s=k
        if not v and s is not None:
            if k-s>=9:out.append([s/100,k/100])
            s=None
    return out
t=LEAD;buf=[np.zeros(int(LEAD*SR))];words=[];spans={}
for L in lines:
    a,_=sf.read(f"audio/raw/{L['id']}.wav");P=pauses(a);D=len(a)/SR
    # trailing silence off
    if P and P[-1][1]>D-.05: a=a[:int((P[-1][0]+.06)*SR)];P=P[:-1];D=len(a)/SR
    # phrases = split at punctuation; matched to the LONGEST pauses
    parts=[p for p in re.split(r'(?<=[,.?!])\s+(?!S\.)',L['text']) if p]
    # choose which pauses are the phrase boundaries: phrase lengths must fit the syllable weights
    best=None;W=lambda ps:sum(syl(x) for p in ps for x in p.split())
    for m in range(len(parts)):
        for bi in itertools.combinations(range(1,len(parts)),m):
            grp=[parts[i:j] for i,j in zip((0,)+bi,bi+(len(parts),))]
            wt=np.array([W(g) for g in grp]);wt=wt/wt.sum()
            for ps in itertools.combinations(P,m):
                ed=[0]+[x for p in ps for x in p]+[D];du=np.array([ed[2*i+1]-ed[2*i] for i in range(m+1)])
                c=((du/du.sum()-wt)**2/wt).sum()+.012*(len(parts)-1-m)-.02*sum(min(p[1]-p[0],.5) for p in ps)
                if best is None or c<best[0]:best=(c,[' '.join(g) for g in grp],list(ps))
    parts,big=best[1],best[2]
    out=[];segs=[];cur=0;new=0
    edges=[0]+[x for p in big for x in p]+[D]
    for i,p in enumerate(parts):
        s,e=edges[2*i],edges[2*i+1]
        seg=a[int(s*SR):int(e*SR)];out.append(seg);segs.append((new,new+len(seg)/SR,p));new+=len(seg)/SR
        if i<len(parts)-1:
            g=edges[2*i+2]-e;k=min(g,KEEP);sil=a[int(e*SR):int((e+k)*SR)].copy();
            n=min(240,len(sil));sil[-n:]*=np.linspace(1,0,n);out.append(sil);new+=len(sil)/SR
    y=np.concatenate(out);buf.append(y)
    for s,e,p in segs:
        ws=p.split();w=np.array([syl(x) for x in ws]);c=np.concatenate([[0],np.cumsum(w)/w.sum()])
        s2=s+.02
        for i,x in enumerate(ws):words.append(dict(w=x,s=round(t+s2+(e-s2)*c[i],3),e=round(t+s2+(e-s2)*c[i+1],3),line=L['id'],phrase=p))
    spans[L['id']]=[round(t,3),round(t+len(y)/SR,3)]
    print(L['id'],spans[L['id']],[(round(t+s,2),round(t+e,2),p) for s,e,p in segs])
    t+=len(y)/SR+GAP[L['id']];buf.append(np.zeros(int(GAP[L['id']]*SR)))
v=np.concatenate(buf);n=int(np.ceil(len(v)/SR*FPS));v=np.pad(v,(0,max(0,int(n/FPS*SR)-len(v))))[:int(n/FPS*SR)]
sf.write('audio/voice.wav',soxr.resample(v,SR,48000),48000)
json.dump(dict(frames=n,fps=FPS,dur=n/FPS,spans=spans,words=words),open('code/timeline.json','w'),indent=0)
print('frames',n,n/FPS)
