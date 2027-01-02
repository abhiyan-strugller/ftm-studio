"""Join the voice lines with natural pauses, take real word times from speech recognition, write audio/voice.wav and code/timeline.json"""
import json,re,subprocess,sys,difflib,os,numpy as np,soundfile as sf,soxr
SR=48000;L=json.load(open('code/lines.json'));HERE=os.path.dirname(os.path.abspath(__file__))
GAP=dict(l1a=.16,l1b=.36,l2=.24,l3a=.16,l3b=.40,l4=.42,l5a=.20,l5b=.42,l6a=.34,l6b=.42,l7=.42,l8=1.15)
SHOW=dict(l1a='Oil just jumped 7%|2. In one day.',l2='On Thursday, a barrel of oil went up $6|2. But one barrel is 42|2 gallons.',l3a="Spread it out, and that's about 14|1 cents a gallon.",l3b='$2|2 on a 15-gallon|2 tank, if all of it reaches the pump.',l4='Around Toronto, gas was set to jump about 7|1 cents a litre this morning.',l6b='The St. Louis Fed checked 35|2 years of prices. The pump reacts faster on the way up.',l7='So next time oil makes the news, remember this. $1|2 on a barrel is a little over 2|1 cents a gallon. In Canada, about a cent a litre.')
n=lambda w:re.sub(r"[^a-z0-9']",'',w.lower());V=[np.zeros(int(.16*SR))];t=.16;W=[];LN={}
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
