"""Make the approved voice again from code/takes.json (blend and speed of every kept take); every line goes back to its stored start, so no cut moves."""
import sys,json;sys.path.insert(0,'code');from voice import *
L=json.load(open('code/lines.json'));T=json.load(open('code/timeline.json'));K_=json.load(open('code/takes.json'));LN=T['lines'];SR=48000;out=np.zeros(int(round(T['frames']/30*SR)));worst=0;wrong=[]
os.makedirs('audio/lines',exist_ok=True)
for x in L:
    i=x['id'];mix,sp=K_[i];a,sr=say(x['text'],mix,sp);b=soxr.resample(a,sr,SR);d=abs(len(b)/SR-(LN[i][1]-LN[i][0]));worst=max(worst,d);ok=any(norm(q)==norm(x['text']) for q in(hear(a,sr),hw(a,sr)));f=int(.006*SR);b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f);p=int(round(LN[i][0]*SR));n=min(len(b),len(out)-p);out[p:p+n]+=b[:n];sf.write(f'audio/lines/{i}.wav',a,sr)
    if d>.03 or not ok:wrong.append(i)
sf.write('audio/voice.wav',out,SR);print('longest difference',round(worst*1000,1),'ms, lines to look at:',wrong);sys.exit(1 if wrong else 0)
