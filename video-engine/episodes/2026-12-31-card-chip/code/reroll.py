"""Second pass for lines one recogniser misread: many wordings/blends/speeds; a take only counts if BOTH recognisers read it right, alone AND between its neighbours."""
import sys,json;from voice import *
RW=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=one('whisper','*encoder.int8.onnx'),decoder=one('whisper','*decoder.int8.onnx'),tokens=one('whisper','*tokens.txt'),language='en',task='transcribe',num_threads=4)
def hw(a,sr):b=soxr.resample(np.concatenate([np.zeros(int(.2*sr)),a,np.zeros(int(.4*sr))]),sr,16000).astype(np.float32);s=RW.create_stream();s.accept_waveform(16000,b);RW.decode_stream(s);return s.result.text.strip()
V=[(.6,'am_fenrir','am_michael'),(.45,'am_fenrir','am_michael'),(.75,'am_fenrir','am_michael'),(.3,'am_fenrir','am_michael')]
def make(t,v,s):
    k,a,b=v;q=k*K.get_voice_style(a)+(1-k)*K.get_voice_style(b);a,sr=K.create(t,voice=q,speed=s,lang='en-us');i=np.where(np.abs(a)>.006)[0];return a[max(0,i[0]-int(.02*sr)):i[-1]+int(.09*sr)],sr
J=dict(l14=(["At U.S. shops that switched to chips, Visa says copied card fraud fell eighty-seven percent.","At U.S. shops that switched to chips, Visa says, copied card fraud fell eighty-seven percent."],['copied card fraud'],'l13','l15'),
 l9b=(["One, out of eighteen quintillion.","One out of eighteen quintillion.","One out, of eighteen quintillion."],['one out of'],'l9a','l10a'),
 l15=(["And a U.S. shop that can't read chips usually pays for the fakes.","And a U. S. shop that can't read chips, usually pays for the fakes.","And a US shop that can't read chips usually pays for the fakes."],['and a us shop'],'l14','l16'))
cl=lambda s:' '.join(norm(s))
if __name__=='__main__':
    for id in sys.argv[1:]:
        T,must,pv,nx=J[id];good=[];ctx=lambda a,sr:np.concatenate([sf.read(f'audio/lines/{pv}.wav')[0][-2*sr:],np.zeros(int(.5*sr)),a,np.zeros(int(.5*sr)),sf.read(f'audio/lines/{nx}.wav')[0][:2*sr]])
        for t in T:
            for v in V:
                for s in(.96,1.0,1.04,1.08):
                    a,sr=make(t,v,s);h=[cl(hear(a,sr)),cl(hw(a,sr))]
                    if not all(must[0] in x for x in h):print('  no',id,v[0],s,h,flush=True);continue
                    c=ctx(a,sr);h2=[cl(hear(c,sr)),cl(hw(c,sr))];ok=all(must[0] in x for x in h2);full=all(x.replace('switch to','switched to')==cl(t) for x in h);print(id,v[0],s,'context',ok,'full',full,round(melody(a,sr),2),'|',h[1][:70] if not full else '',flush=True)
                    if ok and full:good.append((melody(a,sr),a,sr,t,v[0],s))
            if len(good)>=4:break
        if good:
            b=max(good,key=lambda q:q[0]);sf.write(f'audio/lines/{id}.wav',b[1],b[2]);print('KEPT',id,b[3:],'melody',round(b[0],2),'dur',round(len(b[1])/b[2],2),flush=True)
        else:print('NONE',id)
