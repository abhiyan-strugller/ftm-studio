"""Music box + warm pad + machine sounds, all synthesised here. Writes audio/music.wav, audio/sfx.wav, audio/voice_fx.wav, audio/mix.wav"""
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=json.load(open('code/timeline.json'));D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(11)
def bp(x,lo,hi,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x,axis=0)
def T(d):return np.arange(int(d*SR))/SR
def add(B,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(B)-i)]
    if len(x)==0:return
    a=(pan+1)*np.pi/4;B[i:i+len(x),0]+=x*g*np.cos(a)*1.414;B[i:i+len(x),1]+=x*g*np.sin(a)*1.414
def verb(x,d=1.6,wet=.25,hp=300,seed=1):
    q=np.random.default_rng(seed);t=T(d);ir=q.standard_normal((len(t),2))*np.exp(-t*5/d)[:,None];ir=bp(ir,hp,6500);ir/=np.sqrt((ir**2).sum(0));return x+wet*np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in(0,1)],1)
f0=lambda m:440*2**((m-69)/12)
# ---------------- music: music box waltz-ish line over pads, A minor -> C major when the money comes back
M=np.zeros((N,2));bpm=96;bt=60/bpm
def box_(m,g=1):
    t=T(1.9);f=f0(m);return g*(np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.42*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*7)+.2*np.sin(2*np.pi*f*5.42*t)*np.exp(-t*13)+.06*r.standard_normal(len(t))*np.exp(-t*300))
def pad(ms,d,g=1,br=1400):
    t=T(d);y=np.zeros((len(t),2))
    for m in ms:
        for k,dt in enumerate((-.10,.0,.09)):
            f=f0(m+dt);ph=r.random()*6.28;s=sum(np.sin(2*np.pi*f*h*t+ph*h)/h**1.6 for h in range(1,7));y[:,0]+=s*(1-.3*k/2);y[:,1]+=s*(.7+.3*k/2)
    e=np.minimum(1,t/.7)*np.minimum(1,(d-t)/.8);return bp(y,120,br)*e[:,None]*g/len(ms)
bar=4*bt;prog=[(57,60,64),(53,57,60),(48,55,64),(55,59,62)];bright=[(48,55,64),(55,59,62),(57,60,64),(53,57,60)]
nb=int(np.ceil(D/bar));mel=[76,None,72,71,69,None,72,None, 69,None,65,69,72,None,71,None, 67,72,76,None,79,None,76,None, 74,None,71,67,71,None,74,None]
for b in range(nb):
    t0=b*bar;P=(bright if 23<=t0+.5<33 or t0+.5>=38.4 else prog)[b%4];y=pad(P,bar+.8,.17);i=int(t0*SR);n=min(len(y),N-i);M[i:i+n]+=y[:n]
    for k in(0,2):
        t=T(bt*1.7);f=f0(P[0]-12);s=np.tanh(1.6*np.sin(2*np.pi*f*t+.5*np.exp(-t*20)))*np.exp(-t*2.6)*np.minimum(1,t/.008);add(M,bp(s,None,420),t0+k*bt,.15)
    for k in range(8):
        m=mel[(b%4)*8+k]
        if m:add(M,box_(m+12 if (b//4)%2 else m),t0+k*bt/2+r.normal(0,.004),.085*(1 if k%2==0 else .8),(-.35,.35)[k%2])
    if b>=2:
        for k in range(8):
            t=T(.09);add(M,bp(r.standard_normal(len(t)),7000,None)*np.exp(-t*60),t0+k*bt/2,.016 if k%2 else .026,.25)
        for k in(1,3):
            t=T(.16);add(M,bp(r.standard_normal(len(t)),1500,5200)*np.exp(-t*34),t0+k*bt,.028,-.1)
M=verb(M,2.2,.30,260,2)
M*=np.interp(np.arange(N)/SR,[0,.05,D-.35,D],[.6,1,1,.55])[:,None]
# ---------------- effects
S=np.zeros((N,2));W=np.zeros((N,2))
def noise(d):return r.standard_normal(int(d*SR))
def whoosh(d,lo=250,hi=2600,pk=.6):
    x=noise(d);t=np.linspace(0,1,len(x));e=np.where(t<pk,(t/pk)**2.2,((1-t)/(1-pk))**1.8);a=bp(x,lo,hi*.45);b=bp(x,hi*.4,hi);m=np.clip(t/pk,0,1);return (a*(1-.6*m)+b*m*.8)*e
def thunk(f=90,d=.35,click=1):
    t=T(d);return np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*30))/30*3))*np.exp(-t*15)+click*.45*bp(noise(d),900,5000)*np.exp(-t*110)
def metal(fs,d=1.0,dec=6,click=.4):
    t=T(d);return sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*dec*(1+.35*k))/(1+.4*k) for k,f in enumerate(fs))*.5+click*bp(noise(d),2000,8000)*np.exp(-t*120)
def clack(p=1):
    t=T(.07);return bp(noise(.07),700*p,4200*p)*np.exp(-t*75)+.5*np.sin(2*np.pi*310*p*t)*np.exp(-t*60)
def ping(b=1):
    f=r.uniform(2300,4300)*b;t=T(.34);return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.51*t+1)+.4*np.sin(2*np.pi*f*2.32*t))*np.exp(-t*r.uniform(14,26))
def coins(a,b,rate,g,pan,b0=1):
    t=a
    while t<b:add(S,ping(b0),t,g*r.uniform(.35,1)*min(1,(t-a)/.4+.3)*min(1,(b-t)/.5+.2),pan+r.uniform(-.25,.25));t+=r.exponential(1/rate)
def ratchet(a,b,n,g,pan=0,p=1.5):
    for t in np.linspace(a,b,n):add(S,clack(p*r.uniform(.92,1.08)),t,g,pan)
def sweep(d,f1,f2):
    t=T(d);f=np.linspace(f1,f2,len(t));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(len(t))
# wind bed: outside and in the storm
x=noise(D);w1=bp(x,180,700);w2=bp(noise(D),500,1500);t=np.arange(N)/SR;g=np.interp(t,[0,3.6,5,10.6,11.6,15.6,16.3,40.3,41,45.5,46,47.4,48,D],[.8,.8,.5,.55,1.5,1.5,0,0,.6,.6,0,0,.7,.8]);lf=.65+.35*np.sin(t*1.9)*np.sin(t*.73+1)
W[:,0]=(w1*lf+w2*.35*lf**3)*g*.045;W[:,1]=(np.roll(w1,900)*lf[::-1]+np.roll(w2,1300)*.35*lf**2)*g*.045
hum=bp(np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*110*t+1)+.25*np.sin(2*np.pi*165*t),None,400)*np.interp(t,[16,16.6,33.2,33.6,45.7,45.9,47.5,47.7],[0,1,1,0,0,1,1,0])*.012;W+=hum[:,None]
add(S,thunk(62,.9,.3),0,.42);add(S,whoosh(1.0,300,3200,.25),0,.16)
for k in(.75,1.55):add(S,sweep(.16,740,740),k,.05)
add(S,metal([523,1190,1870,2710],.8,8),2.21,.17);add(S,thunk(120,.35),2.21,.40)
add(S,whoosh(1.5,250,2400,.55),3.55,.17,-.2);add(S,whoosh(1.3,300,3400,.62),10.35,.24)
for i in range(4):
    c=13.80+i*.17+.20;ratchet(c-.17,c-.02,6,.09,.1,1.7);add(S,clack(.8),c,.30,.1)
add(S,whoosh(.9,250,2200,.6),15.6,.18)
add(S,thunk(82,.5),17.52,.42,-.2);ratchet(17.42,17.86,9,.10,-.15);coins(18.5,22.1,24,.042,-.25);add(S,thunk(55,1.1,.6),22.33,.62,-.2);add(S,metal([207,411,655,987],1.3,5),22.33,.16,-.2);ratchet(22.45,23.0,8,.07,-.2,1.2)
add(S,whoosh(.7,250,2000,.6),22.75,.12)
for k in(0,.17):add(S,bp(np.sign(sweep(.14,196,196)),None,1200),24.05+k,.055,-.2)
add(S,thunk(100,.4),24.33,.36,.2);ratchet(24.2,24.7,10,.09,.1);coins(25.3,28.7,30,.046,.25,1.08)
for k,m in enumerate((72,76,79,84)):add(S,box_(m+12),25.82+k*.09,.055,.2)
x=bp(noise(.8),1200,5000)*np.hanning(int(.8*SR));add(S,x,28.55,.045);add(S,clack(1.2),29.33,.22);add(S,metal([1568,2349,3136],1.0,6,0),29.36,.05)
add(S,whoosh(.65,300,3000,.7),31.12,.20,-.2)
for k in range(7):add(S,clack(1.0),31.74+k*.045,.12,.2)
add(S,thunk(66,.8,.8),32.07,.60,.15);add(S,metal([311,622,938,1490],.9,7),32.07,.13,.15)
add(S,whoosh(.8,250,2200,.6),33.0,.13)
tk=34.6;k=0
while tk<38.4:add(S,clack(2.1 if k%2 else 1.7),tk,.13,(-.12,.12)[k%2]);tk+=.24-.10*(tk-34.6)/3.8;k+=1
add(S,metal([1318,2637,3520,5274],1.8,3.2,.2),38.45,.12);add(S,thunk(110,.35),38.60,.25);coins(39.1,41.2,34,.046,0,1.05)
add(S,whoosh(.7,250,2200,.6),40.2,.12)
add(S,box_(88),42.15,.10);add(S,box_(95),42.27,.09)
add(S,sweep(.45,420,900),44.32,.035);add(S,clack(.9),44.78,.20);add(S,thunk(82,.5),45.13,.55,-.1)
x=whoosh(.42,600,5200,.8);add(S,x,46.42,.17);add(S,thunk(95,.4),46.85,.40)
for k in(0,.17):add(S,bp(np.sign(sweep(.14,185,185)),None,1100),46.98+k,.045)
add(S,whoosh(.8,250,2000,.5),47.3,.12);add(S,whoosh(1.7,250,3600,.8),49.55,.20)
import sys;sys.path.insert(0,'code')
from overlay import HEAD
for h in HEAD[1:]:                      # the headline board flutters
    for t0,L in((h[0],h[1]),(h[3],h[4])):
        for i in range(0,len(L),2):add(S,clack(2.2*r.uniform(.9,1.1)),t0+.05+i*.02,.030,-.1+.02*i)
S=verb(S,.9,.16,350,3)
# ---------------- voice
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,75,None);v=v+.22*bp(v,2600,6500)+.10*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);gain=np.minimum(1,(ref/np.maximum(env,1e-6))**.35);gain=np.where(env>.004,gain*np.where(env<ref,1,1),1);v=v*uniform_filter1d(gain,int(.02*SR));v/=np.abs(v).max();V=np.stack([v,v],1)*.80;V=verb(V,.35,.045,500,5)
act=maximum_filter1d((env>.012).astype(float),int(.30*SR));act=uniform_filter1d(act,int(.22*SR));rms=lambda x,m:np.sqrt((x[m]**2).mean());on=env>.02
lev=lambda x:20*np.log10(rms(x,on))
M*=10**((lev(V)-lev(M)-1.5)/20)
duck=1-act*(1-10**(-10.5/20));M=M*duck[:,None]*.95;W=W*(1-act*.45)[:,None];S=S*(1-act*.42)[:,None]
B=M+W+S;print('voice minus music dB',round(lev(V)-lev(M),1),'| voice minus everything else',round(lev(V)-lev(B),1))
mix=V+B
def limit(x,c=.80):
    n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
import subprocess,re
def lufs(f):
    o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.0
for _ in range(5):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I,P=lufs('audio/mix.wav');print('LUFS',I,'true peak',P);g*=10**((-14.0-I)/20)
    if abs(I+14)<.15:break
for n,x in(('music',M),('sfx',S+W),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
