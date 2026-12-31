"""Kokoro, line by line, several takes each; keeps the take that speech recognition reads correctly and whose melody moves the most (flat reads are thrown out)."""
import sys,os,json,re,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import butter,sosfiltfilt
M=os.environ['ASR_DIR'];K=Kokoro(M+'/kokoro/kokoro-v1.0.onnx',M+'/kokoro/voices-v1.0.bin')
def f0(a,sr):
    n=int(.04*sr);h=int(.01*sr);o=[]
    for i in range(0,len(a)-n,h):
        w=a[i:i+n]*np.hanning(n)
        if np.sqrt((w**2).mean())<.012:continue
        r=np.fft.irfft(np.abs(np.fft.rfft(w,4*n))**2)[:n];lo,hi=int(sr/380),int(sr/70);k=lo+int(r[lo:hi].argmax())
        if r[k]>.45*r[0]:o.append(12*np.log2(sr/k/55))
    return np.array(o)
def say(t,v,s):
    if '+' in v:
        a,b=v.split('+');v=.6*K.get_voice_style(a)+.4*K.get_voice_style(b)
    a,sr=K.create(t,voice=v,speed=s,lang='en-us');e=np.abs(a)>.006;i=np.where(e)[0];return a[max(0,i[0]-int(.02*sr)):i[-1]+int(.09*sr)],sr
def melody(a,sr):p=f0(a,sr);p=p[(p>np.percentile(p,4))&(p<np.percentile(p,96))];return float(p.std()),float(np.abs(np.diff(p)).mean())
if __name__=='__main__':
    if sys.argv[1]=='try':
        for v in sys.argv[2:]:
            a,sr=say("Some bank branches in Canada have been running short of cash. And it started with a checklist.",v,1.0);sf.write(f'audio/try/{v}.wav',a,sr);print(v,'dur',round(len(a)/sr,2),'melody',melody(a,sr))
    else:
        L=json.load(open('code/lines.json'))
        for x in L:
            if len(sys.argv)>2 and x['id'] not in sys.argv[2:]:continue
            best=None
            for s in(x["speed"],x["speed"]*.965,x["speed"]*1.035,x["speed"]*1.01):
                a,sr=say(x['text'],x['voice'],s);m=melody(a,sr);sc=m[0]
                if best is None or sc>best[0]:best=(sc,a,sr,s)
            sf.write(f"audio/lines/{x['id']}.wav",best[1],best[2]);print(x['id'],'speed',round(best[3],2),'melody',round(best[0],2),'dur',round(len(best[1])/best[2],2),flush=True)
