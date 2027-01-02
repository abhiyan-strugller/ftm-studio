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
    v=v*K.get_voice_style('am_fenrir')+(1-v)*K.get_voice_style('am_michael')
    a,sr=K.create(t,voice=v,speed=s,lang='en-us');e=np.abs(a)>.006;i=np.where(e)[0];return a[max(0,i[0]-int(.02*sr)):i[-1]+int(.09*sr)],sr
def melody(a,sr):p=f0(a,sr);p=p[(p>np.percentile(p,4))&(p<np.percentile(p,96))];return float(p.std())
NUM=[('u.s.','us'),('dye','die'),('fibre','fiber'),('2025','twenty twenty-five'),('119','a hundred nineteen'),('one hundred','a hundred'),('100 metric','a hundred metric'),('14.5 cents','fourteen and a half cents'),('14.5¢','fourteen and a half cents'),('14 and a half','fourteen and a half'),('14½','fourteen and a half'),('$0.25','twenty-five cents'),('25 cents','twenty-five cents'),('25¢','twenty-five cents'),('10 cents','ten cents'),('10¢','ten cents'),('13 cents','thirteen cents'),('13¢','thirteen cents'),('about 8','about eight'),('3 cents','three cents'),('3¢','three cents'),('12 coins','twelve coins'),('1 die','one die'),('1 above','one above'),('1 disc','one disc'),('one disk','one disc'),('missed 1','missed one'),('1 little','one little')]
RW=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=one('whisper','*encoder.int8.onnx'),decoder=one('whisper','*decoder.int8.onnx'),tokens=one('whisper','*tokens.txt'),language='en',task='transcribe',num_threads=4)
def hw(a,sr):b=soxr.resample(np.concatenate([np.zeros(int(.2*sr)),a,np.zeros(int(.4*sr))]),sr,16000).astype(np.float32);s=RW.create_stream();s.accept_waveform(16000,b);RW.decode_stream(s);return s.result.text.strip()
def norm(s):
    s=s.lower()
    for a,b in NUM:s=s.replace(a,b)
    return re.sub(r"[^a-z0-9' ]",'',s.replace('-',' ')).split()
if __name__=='__main__':
    L=json.load(open('code/lines.json'));log={}
    for x in L:
        if len(sys.argv)>1 and x['id'] not in sys.argv[1:]:continue
        best=None;C=[]
        for mix in(.6,.45,.75):
            for s in(.90,.95,1.,1.05,1.10):
                a,sr=say(x['text'],mix,x['speed']*s);h=[hear(a,sr)];h.append(hw(a,sr));n=sum(norm(q)==norm(x['text']) for q in h);C.append((n*100+melody(a,sr),a,sr,mix,s,h))
        best=max(C,key=lambda c:c[0]);sf.write(f"audio/lines/{x['id']}.wav",best[1],best[2]);log[x['id']]=[best[3],round(x['speed']*best[4],4)]
        print(x['id'],('BAD','HALF','OK')[int(best[0]//100)],sum(c[0]>=200 for c in C),'of 15',best[3:5],'melody',round(best[0]%100,2),'dur',round(len(best[1])/best[2],2),'|','' if best[0]>=200 else best[5],flush=True)
    if os.path.exists('code/takes.json'):log={**json.load(open('code/takes.json')),**log}
    json.dump(log,open('code/takes.json','w'))
