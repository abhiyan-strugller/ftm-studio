"""Join the voice lines with natural pauses, take real word times from speech recognition, write audio/voice.wav and code/timeline.json"""
import json,re,subprocess,sys,difflib,os,numpy as np,soundfile as sf,soxr
SR=48000;L=json.load(open('code/lines.json'));HERE=os.path.dirname(os.path.abspath(__file__))
GAP=dict(l1=.26,l2a=.16,l2b=.36,l3a=.22,l3b=.36,l4=.40,l5a=.24,l5b=.40,l6=.40,l7=.42,l8=.44,l9=1.0)
SHOW=dict(l1="There's about 440|4 pounds of copper inside an average American house.",l2b='At midday in New York, it was up about 10%|2.',l3a="Here's why. Starting January 1|1, the US puts a 15%|2 tax on refined copper from other countries.",l3b='A year later, it doubles to 30%|1.',l5a="So, what does that mean for you? With today's jump, the raw copper in one new house costs about $250|5 more.",l6='But it comes on top. The wire that builders buy was already up almost 19%|2 in a year.',l8='And Canada feels it from the other side. About 99%|3 of its refined copper exports went to the US, in 2024|3.')
n=lambda w:re.sub(r"[^a-z0-9']",'',w.lower());V=[np.zeros(int(.20*SR))];t=.20;W=[];LN={}
for x in L:
    a,sr=sf.read(f"audio/lines/{x['id']}.wav");b=soxr.resample(a,sr,SR);d=len(b)/SR;f=int(.006*SR);b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f);LN[x['id']]=(round(t,3),round(t+d,3))
    sp=re.findall(r"[A-Za-z']+",x['text']);sf.write('audio/one.wav',np.concatenate([np.zeros(4800),b,np.zeros(9600)]),SR);print(x['id'],subprocess.run([sys.executable,HERE+'/asr.py','audio/one.wav','parakeet'],check=True,capture_output=True,text=True).stdout.split('\n')[0]);A=json.load(open('audio/one.wav.words.json'))
    st=[None]*len(sp);m=difflib.SequenceMatcher(None,[n(w) for w in sp],[n(q['w']) for q in A],autojunk=False)
    for i,j,k in m.get_matching_blocks():
        for q in range(k):st[i+q]=max(0,A[j+q]['s']-.1)
    st[0]=0. if st[0] is None else min(st[0],.12);ln=[len(w)+1.5 for w in sp]+[0];i=0;st.append(d)
    while i<len(sp):
        if st[i] is None:
            j=i
            while st[j] is None:j+=1
            s0,tot=st[i-1],sum(ln[i-1:j])
            for k in range(i,j):st[k]=s0+(st[j]-s0)*sum(ln[i-1:k])/tot
            i=j
        i+=1
    k=0
    for tok in SHOW.get(x['id'],x['text']).split():
        mm=re.match(r'^(.*)\|(\d+)([.,?]?)$',tok);w,c=(mm[1]+mm[3],int(mm[2])) if mm else (tok,1);W.append(dict(w=w,s=round(t+st[k],3),e=round(t+min(st[k+c],d),3),line=x['id']));k+=c
    assert k==len(sp),(x['id'],k,len(sp),sp);g=GAP[x['id']];V+=[b,np.zeros(int(g*SR))];t+=d+g
v=np.concatenate(V);sf.write('audio/voice.wav',v,SR);N=int(round(len(v)/SR*30));json.dump(dict(frames=N,lines=LN,words=W),open('code/timeline.json','w'),indent=0);print('frames',N,'seconds',N/30);print(LN)
print(' '.join(f"{w['w']}@{w['s']}" for w in W))
