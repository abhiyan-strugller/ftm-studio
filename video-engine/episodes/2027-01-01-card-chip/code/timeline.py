"""Join the voice lines with natural pauses, take real word times from speech recognition, write audio/voice.wav and code/timeline.json"""
import json,re,subprocess,sys,difflib,os,numpy as np,soundfile as sf,soxr
SR=48000;L=json.load(open('code/lines.json'));HERE=os.path.dirname(os.path.abspath(__file__))
GAP=dict(l1=.45,l2a=.30,l2b=.38,l2c=.95,l3a=.25,l3b=.42,l4=.40,l5=.75,l6a=.38,l6b=.50,l7=.45,l8=.55,l9a=.38,l9b=.95,l10a=.38,l10b=.75,l11=.85,l12a=.26,l12b=.48,l13=.55,l14=1.284,l15=0.5131,l16=.60,l17=.42,l18a=.32,l18b=.60,l19=1.75)
SHOW=dict(l1="There are over 15 billion of these tiny computers on Earth.",l9b="One out of 18 quintillion.",l14="At US|2 shops that switched to chips, Visa says copied-card|2 fraud fell 87%|3.",l15="But a US shop that can't read chips usually pays for the fakes.",l16="From April 2027|3, US|2 banks can leave the stripe off new Mastercards.",l19="Next time, the quiet system moving over $4 trillion|2 a day.")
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
