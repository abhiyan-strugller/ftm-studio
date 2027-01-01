"""Kokoro, line by line, several takes each; both recognisers read every take; the liveliest correct one is kept."""
import sys,os,json,re,numpy as np,soundfile as sf,soxr,sherpa_onnx,glob
from kokoro_onnx import Kokoro
M=os.environ['ASR_DIR'];K=Kokoro(M+'/kokoro/kokoro-v1.0.onnx',M+'/kokoro/voices-v1.0.bin')
one=lambda kind,p:sorted(glob.glob(f'{M}/{kind}/**/{p}',recursive=True))[0]
RP=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=one('parakeet','encoder*.onnx'),decoder=one('parakeet','decoder*.onnx'),joiner=one('parakeet','joiner*.onnx'),tokens=one('parakeet','tokens.txt'),model_type='nemo_transducer',num_threads=4)
def hear(a,sr):
    b=soxr.resample(np.concatenate([np.zeros(int(.15*sr)),a,np.zeros(int(.3*sr))]),sr,16000).astype(np.float32);s=RP.create_stream();s.accept_waveform(16000,b);RP.decode_stream(s);return s.result.text.strip()
def f0(a,sr):
    n=int(.04*sr);h=int(.01*sr);o=[]
    for i in range(0,len(a)-n,h):
        w=a[i:i+n]*np.hanning(n)
        if np.sqrt((w**2).mean())<.012:continue
        r=np.fft.irfft(np.abs(np.fft.rfft(w,4*n))**2)[:n];lo,hi=int(sr/380),int(sr/70);k=lo+int(r[lo:hi].argmax())
        if r[k]>.45*r[0]:o.append(12*np.log2(sr/k/55))
    return np.array(o)
def say(t,v,s):
    if '+' in v:a,b=v.split('+');v=.6*K.get_voice_style(a)+.4*K.get_voice_style(b)
    a,sr=K.create(t,voice=v,speed=s,lang='en-us');e=np.abs(a)>.006;i=np.where(e)[0];return a[max(0,i[0]-int(.02*sr)):i[-1]+int(.09*sr)],sr
def melody(a,sr):p=f0(a,sr);p=p[(p>np.percentile(p,4))&(p<np.percentile(p,96))];return float(p.std())
NUM={'1 out of':'one out of','15 billion':'fifteen billion','18 quintillion':'eighteen quintillion','87 percent':'eighty-seven percent','87%':'eighty-seven percent','2027':'twenty twenty-seven','$4 trillion':'four trillion dollars','4 trillion':'four trillion','mastercards':'mastercards'}
def norm(s):
    s=s.lower().replace('u.s.','us').replace('u.s','us')
    for a,b in NUM.items():s=s.replace(a,b)
    return re.sub(r"[^a-z0-9' ]",'',s.replace('-',' ')).split()
if __name__=='__main__':
    L=json.load(open('code/lines.json'))
    for x in L:
        if len(sys.argv)>1 and x['id'] not in sys.argv[1:]:continue
        best=None
        for s in[x['speed']*k for k in(.94,.97,1.,1.03,1.06)]:
            a,sr=say(x['text'],x['voice'],s);m=melody(a,sr);h=hear(a,sr);ok=norm(h)==norm(x['text']);sc=m+(100 if ok else 0)
            if best is None or sc>best[0]:best=(sc,a,sr,s,h)
        sf.write(f"audio/lines/{x['id']}.wav",best[1],best[2]);print(x['id'],'OK ' if best[0]>=100 else 'BAD',round(best[3],2),'melody',round(best[0]%100,2),'dur',round(len(best[1])/best[2],2),'|',best[4],flush=True)
