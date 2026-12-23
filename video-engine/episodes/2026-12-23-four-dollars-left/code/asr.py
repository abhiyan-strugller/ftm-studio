"""Speech check and word timing without Hugging Face (blocked on 2026-12-23). python asr.py <audio-or-video> [parakeet|whisper]
prints the text; parakeet also writes <file>.words.json [{w,s,e}]. Needs: pip install sherpa-onnx, and ASR_DIR with the unpacked models from
https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models : parakeet/ = sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8, whisper/ = sherpa-onnx-whisper-small.en"""
import os,sys,json,subprocess,glob,numpy as np,sherpa_onnx
S=os.environ['ASR_DIR']
f=sys.argv[1];kind=sys.argv[2] if len(sys.argv)>2 else 'parakeet'
raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
a=np.frombuffer(raw,np.float32)
def one(p):
    g=[x for x in glob.glob(f'{S}/{kind}/**/{p}',recursive=True)];return sorted(g)[0]
if kind=='parakeet':
    r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=one('encoder*.onnx'),decoder=one('decoder*.onnx'),joiner=one('joiner*.onnx'),tokens=one('tokens.txt'),model_type='nemo_transducer',num_threads=4)
    s=r.create_stream();s.accept_waveform(16000,a);r.decode_stream(s);R=s.result;print(R.text.strip())
    W=[]
    for t,ts in zip(R.tokens,R.timestamps):
        if t.startswith((' ','\u2581')) or not W: W.append(dict(w=t.strip(' \u2581'),s=round(float(ts),3),e=round(float(ts)+.08,3)))
        else: W[-1]['w']+=t;W[-1]['e']=round(float(ts)+.08,3)
    json.dump(W,open(f+'.words.json','w'),indent=0);print('words',len(W),'->',f+'.words.json')
else:
    r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=one('*encoder.int8.onnx'),decoder=one('*decoder.int8.onnx'),tokens=one('*tokens.txt'),language='en',task='transcribe',num_threads=4)
    out=[];i=0;n=len(a);C=28*16000          # whisper takes 30 s at most: cut at the quietest spot near 28 s
    while i<n:
        j=min(n,i+C)
        if j<n:
            w=a[j-6*16000:j]**2;h=1600;e=[w[k:k+h].mean() for k in range(0,len(w)-h,h)];j=j-6*16000+int(np.argmin(e))*h+h//2
        s=r.create_stream();s.accept_waveform(16000,a[i:j]);r.decode_stream(s);out.append(s.result.text.strip());i=j
    print(' '.join(out))
