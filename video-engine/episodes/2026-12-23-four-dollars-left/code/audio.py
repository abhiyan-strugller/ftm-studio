"""Felt piano, upright-bass pulse and soft brushes, plus small real-room sounds (coins, paper, cup, card). Everything synthesised here."""
import json,numpy as np,soundfile as sf,subprocess,re
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=json.load(open('code/timeline.json'));D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(23);WT=TL['words']
def bp(x,lo,hi,o=2):
    s=butter(o,[lo,hi],'band',fs=SR,output='sos') if lo and hi else butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos');return sosfilt(s,x,axis=0)
T=lambda d:np.arange(int(d*SR))/SR
noise=lambda d:r.standard_normal(int(d*SR))
def add(B,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(B)-i)]
    if len(x):a=(pan+1)*np.pi/4;B[i:i+len(x),0]+=x*g*np.cos(a)*1.414;B[i:i+len(x),1]+=x*g*np.sin(a)*1.414
def verb(x,d=1.6,wet=.25,hp=300,seed=1):
    q=np.random.default_rng(seed);t=T(d);ir=q.standard_normal((len(t),2))*np.exp(-t*5/d)[:,None];ir=bp(ir,hp,5200);ir/=np.sqrt((ir**2).sum(0));return x+wet*np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in(0,1)],1)
f0=lambda m:440*2**((m-69)/12)
# ---------------- music, 88 bpm, D major with a wistful B minor
M=np.zeros((N,2));bt=60/88;bar=4*bt
def felt(m,v=1,d=2.6):
    t=T(d);f=f0(m);y=0
    for h in range(1,9):
        fh=f*h*np.sqrt(1+.00035*h*h)
        if fh>9000:break
        y=y+np.sin(2*np.pi*fh*t+h)*np.exp(-t*(1.5+.9*h)*(f/260)**.35)/h**(1.75-.35*v)
    knock=bp(r.standard_normal(len(t)),180,1400)*np.exp(-t*70)*.10;return bp((y*np.minimum(1,t/.006)+knock)*np.minimum(1,(d-t)/.3),60,3000)*v
def bass(m,d=1.1):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*np.exp(-t*2.6)*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.1)
PR=[(35,(59,62,66,69)),(31,(59,62,66,71)),(38,(57,62,66,69)),(33,(57,61,64,69))];TOP=[78,None,74,None,73,74,None,69, 71,None,74,78,None,76,74,None, 73,None,69,None,74,None,78,81, 79,None,76,None,73,None,None,None]
nb=int(np.ceil(D/bar))+1
for b in range(nb):
    t0=b*bar;ro,ch=PR[b%4];lift=1.0 if b>=2 else .85
    for k,m in enumerate(ch):add(M,felt(m,.55),t0+k*.018+r.normal(0,.004),.075,-.25+.16*k)
    for k,m in((1.5,ch[2]),(2.5,ch[1]),(3.,ch[3])):add(M,felt(m,.42),t0+k*bt+r.normal(0,.006),.055,.2)
    add(M,bass(ro),t0,.17);add(M,bass(ro+(7 if b%2 else 12),.7),t0+2.5*bt,.10)
    for k in range(8):
        m=TOP[(b%4)*8+k]
        if m and (b//4)%2==0 or (m and k%4==0):add(M,felt(m,.5),t0+k*bt/2+r.normal(0,.007),.060*lift,.3)
    if b>=2:
        for k in(1,3):t=T(.22);add(M,bp(r.standard_normal(len(t)),1800,6500)*np.exp(-((t-.03)/.05)**2),t0+k*bt,.014,-.15)
        for k in range(8):t=T(.05);add(M,bp(r.standard_normal(len(t)),6500,None)*np.exp(-t*90),t0+k*bt/2,.007 if k%2 else .011,.25)
M=verb(M,1.9,.28,220,2);M*=np.interp(np.arange(N)/SR,[0,.04,D-.30,D],[.7,1,1,.6])[:,None]
# ---------------- effects
S=np.zeros((N,2));W=np.zeros((N,2))
def coin(f=3300,d=.55,g=1):
    t=T(d);y=sum(a*np.sin(2*np.pi*f*q*t+i)*np.exp(-t*(9+5*i)) for i,(q,a) in enumerate(((1,1),(1.47,.7),(2.09,.5),(2.76,.35))));return (y+.5*bp(noise(d),3000,9000)*np.exp(-t*160))*g
def glasshit(d=.8):t=T(d);return sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t*(10+3*i)) for i,(f,a) in enumerate(((1480,.7),(2590,1),(4120,.5),(5710,.3))))
def air(d=.7,lo=250,hi=1900,pk=.55):x=noise(d);u=np.linspace(0,1,len(x));e=np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.7);return bp(x,lo,hi)*e
def paper(d=.5,g=1):
    x=bp(noise(d),1400,7000);n=len(x);e=np.zeros(n)
    for _ in range(16):c=r.uniform(.04,d-.05);e+=r.uniform(.3,1)*np.exp(-((np.arange(n)/SR-c)/r.uniform(.006,.03))**2)
    return x*e*g
def thud(f=95,d=.3):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*18)+.3*bp(noise(d),500,2600)*np.exp(-t*90)
for k in range(15):u=k/15;add(S,coin(2900+90*k,.16,.6),.10+.95*(.5-.5*np.cos(np.pi*u))*.92,.030,-.4+.05*k)       # the count runs down
add(S,glasshit(),1.02,.075,.05);add(S,coin(3420),1.04,.10,.05);add(S,coin(2870),1.17,.06,-.1);add(S,coin(3900),1.26,.035,.15)
C=[5.85,14.0,22.95,30.85,38.85,46.1]
for t in C:add(S,air(),t-.40,.060,r.uniform(-.3,.3))
add(S,paper(.7),5.95,.075,-.1);add(S,paper(.35),9.25,.04,.1);pop=lambda t,p=0:(add(S,felt(86,.6,.8),t,.030,p),add(S,thud(120,.2),t,.09,p))
for t,p in((10.80,-.3),(12.95,.3),(15.40,0),(21.0,0),(24.50,0),(28.93,.3),(33.0,0),(44.25,0)):pop(t,p)
add(S,thud(150,.25),14.1,.10);add(S,thud(180,.35),23.1,.12);add(S,glasshit(.5),23.12,.020)
u=np.arange(N)/SR;wind=bp(noise(D)[:N],160,620)*np.interp(u,[22.5,23.4,30.4,31.2],[0,1,1,0])*(.7+.3*np.sin(u*1.7));W+=wind[:,None]*.020
room=bp(noise(D)[:N],90,420)*.0035;W+=np.stack([room,np.roll(room,777)],1)
add(S,coin(3300),31.0,.05,.1);add(S,coin(2700),31.13,.035,-.1);add(S,coin(3100),36.05,.03);add(S,glasshit(.5),37.6,.03)
add(S,paper(.5),38.95,.065);add(S,thud(170,.2),39.6,.10,.1);add(S,coin(3300),46.25,.05)
for k in range(6):add(S,coin(3000+60*k,.14,.6),D-.62+k*.09,.018,.05*k)
S=verb(S,.7,.14,350,3)
# ---------------- voice: light clean-up only, keep it human
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max();V=verb(np.stack([v,v],1)*.80,.28,.035,500,5)
act=uniform_filter1d(maximum_filter1d((env>.012).astype(float),int(.30*SR)),int(.22*SR));on=env>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean()))
M*=10**((rms(V)-rms(M)-0.6)/20);M*=(1-act*(1-10**(-9.5/20)))[:,None];M*=.92;S*=(1-act*.35)[:,None]
B=M+W+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| voice minus everything else',round(rms(V)-rms(B),1));mix=V+B
def limit(x,c=.79):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I,P=lufs('audio/mix.wav');print('LUFS',I,'true peak',P);g*=10**((-14-I)/20)
    if abs(I+14)<.15:break
for n,x in(('music',M),('sfx',S+W),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
