"""Join the voice lines with natural pauses, get real word times from speech recognition, write audio/voice.wav and code/timeline.json"""
import json,re,subprocess,sys,difflib,numpy as np,soundfile as sf,soxr
ASR=sys.argv[1];SR=48000;L=json.load(open('code/lines.json'))
GAP=dict(l1a=.30,l1b=.42,l2=.40,l3a=.20,l3b=.50,l4a=.30,l4b=.50,l5=.45,l6=.55,l7a=.30,l7b=.45,l8=.55,l9a=.22,l9b=1.15)
# caption words -> how many spoken words each one covers
SHOW={'l1a':'Four dollars.','l1b':"That's about what America had left, from every $100|1 it took home last month.",'l2':"That's from the government report that came out this morning.",'l3a':'In November, income grew 0.3%|5.','l3b':'Spending grew 0.4%|2.',
 'l4a':'And prices? Up 3.8%|4 from a year ago.','l4b':'So what cost $100|3 back then, costs about $104|4 now, on average.','l5':'Month to month, though, prices barely moved.','l6':"And in Canada, it's calmer. Prices there are up 2.4%|4 in a year.",
 'l7a':'So what does it mean for you?','l7b':'That 4%|2 is the whole country, added together. Some people save more. Some save nothing.','l8':"But it's easy to compare. If you take home $4,000|2 a month, the same share is about $170|5.",'l9a':'So, be honest.','l9b':'Out of your last $100|2, how many did you keep?'}
n=lambda w:re.sub(r"[^a-z0-9']",'',w.lower());V=[];t=.22;V.append(np.zeros(int(t*SR)));W=[];LN={}
for x in L:
    a,sr=sf.read(f"audio/lines/{x['id']}.wav");b=soxr.resample(a,sr,SR);d=len(b)/SR;f=int(.006*SR);b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f);LN[x['id']]=(round(t,3),round(t+d,3))
    sp=re.findall(r"[A-Za-z']+",x['text']);sf.write('audio/one.wav',np.concatenate([np.zeros(4800),b,np.zeros(9600)]),SR);subprocess.run([sys.executable,ASR,'audio/one.wav','parakeet'],check=True,capture_output=True);A=json.load(open('audio/one.wav.words.json'))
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
    for tok in SHOW[x['id']].split():
        mm=re.match(r'^(.*)\|(\d+)([.,?]?)$',tok);w,c=(mm[1]+mm[3],int(mm[2])) if mm else (tok,1);W.append(dict(w=w,s=round(t+st[k],3),e=round(t+min(st[k+c],d),3),line=x['id']));k+=c
    assert k==len(sp),(x['id'],k,len(sp),sp)
    g=GAP[x['id']];V+=[b,np.zeros(int(g*SR))];t+=d+g
v=np.concatenate(V);sf.write('audio/voice.wav',v,SR);N=int(round(len(v)/SR*30));json.dump(dict(frames=N,lines=LN,words=W),open('code/timeline.json','w'),indent=0);print('frames',N,'seconds',N/30);print(LN)
print(' '.join(f"{w['w']}@{w['s']}" for w in W))
