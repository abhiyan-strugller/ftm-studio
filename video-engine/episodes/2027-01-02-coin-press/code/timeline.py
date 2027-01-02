"""Join the voice lines with natural pauses, take real word times from speech recognition, write audio/voice.wav and code/timeline.json"""
import json,re,subprocess,sys,difflib,os,numpy as np,soundfile as sf,soxr
SR=48000;L=json.load(open('code/lines.json'));HERE=os.path.dirname(os.path.abspath(__file__))
GAP=dict(l1=.30,l2=.55,l3a=.30,l3b=.45,l4=.45,l5a=.30,l5b=.50,l6a=.35,l6b=.35,l7=1.55,l8a=.30,l8b=.55,l9a=.25,l9b=.50,l10=.60,l11a=.30,l11b=.35,l12=.40,l13=.55,l14a=.25,l14b=.60,l15a=.35,l15b=.60,l16a=.35,l16b=.60,l17=1.30)
SHOW=dict(l1="Up to 100|2 metric tons, on one little coin.",l2="12 coins, every second.",l9b="A US quarter gets 119|3 ridges.",l11b="In fiscal 2025|3, a quarter cost about 14.5¢|5 to make.",l12="The Federal Reserve pays the Mint the full 25¢|3.",l13="That's about 10¢|2 extra, and extra like that goes to the US Treasury.",l14a="But a nickel cost over 13¢|2.",l14b="So every nickel lost about 8¢|1.",l16a="And your change jar? Some counting machines keep about 3¢|2 of every quarter.")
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
