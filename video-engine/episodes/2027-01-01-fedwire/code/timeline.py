"""Join the voice lines with natural pauses, take real word times from speech recognition, write audio/voice.wav and code/timeline.json"""
import json,re,subprocess,sys,difflib,os,numpy as np,soundfile as sf,soxr
SR=48000;L=json.load(open('code/lines.json'));HERE=os.path.dirname(os.path.abspath(__file__))
GAP=dict(l1=.50,l2=.95,l3a=.30,l3b=.60,l4a=.55,l4b=.75,l5a=.35,l5b=.70,l6=.65,l7a=.35,l7b=.60,l8a=.40,l8b=.45,l9a=.50,l9b=1.0,l10=.70,l11=.65,l12=.95,l13=.80,l14a=.45,l14b=.75,l15=.95,l16=.95,l17a=.40,l17b=.70,l18=1.05,l19=.80,l20=1.60)
SHOW=dict(l1="Every second it's open, about $58|2 million|2 changes hands in here.",l4b="In 1918|2, the Fed moved that to Morse code.",l5b="You're buying a house, so you wire $60,000|3.",l7b="Take $60,000|2 from us. Give it to them.",l10="Every payment goes alone. About 11 every second.",l11="Half of them are around $18,000|3, or less.",l12="The biggest one allowed? One cent under $10 billion.",l13="In 7 working days, it handles more than America's economy makes in a year.",l14a="Your bank may charge you $25|3.",l14b="The Fed usually charges your bank under $1|2.",l19="On a working day, about $5 billion|2 changes hands in a video this long.",l20="Next time, the machine that stamps 12 coins every second.")
n=lambda w:re.sub(r"[^a-z0-9']",'',w.lower());V=[np.zeros(int(.25*SR))];t=.25;W=[];LN={}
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
        mm=re.match(r'^(.*)\|(\d+)([.,?!]?)$',tok);w,c=(mm[1]+mm[3],int(mm[2])) if mm else (tok,1);W.append(dict(w=w,s=round(t+st[k],3),e=round(t+min(st[k+c],d),3),line=x['id']));k+=c
    assert k==len(sp),(x['id'],k,len(sp),sp);g=GAP[x['id']];V+=[b,np.zeros(int(g*SR))];t+=d+g
v=np.concatenate(V);sf.write('audio/voice.wav',v,SR);N=int(round(len(v)/SR*30));json.dump(dict(frames=N,lines=LN,words=W),open('code/timeline.json','w'),indent=0);print('frames',N,'seconds',N/30);print(LN)
print(' '.join(f"{w['w']}@{w['s']}" for w in W))
