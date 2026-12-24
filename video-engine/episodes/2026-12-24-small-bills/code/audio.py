"""Plucked nylon strings, a warm electric piano and a light hand-clap groove, plus small real-room sounds (felt pen, drawer, machine, paper, flashlight click). Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(41)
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
# ---------------- music: 100 bpm, G major leaning to E minor
M=np.zeros((N,2));bt=60/100;bar=4*bt;_c={}
def string(m,d=1.6,br=.45):
    """plucked string (Karplus-Strong): a short burst of noise running round a delay line"""
    k=(m,d,br)
    if k not in _c:
        p=int(round(SR/f0(m)));n=int(d*SR);x=np.zeros(n);b=bp(r.standard_normal(p*2),None,900+4200*br)[-p:];x[:p]=b-b.mean();g=.9965-.0009*max(0,(m-60)/12);a=np.zeros(p+2);a[0]=1;a[p]=-g*.5;a[p+1]=-g*.5;y=lfilter([1.],a,x);y=bp(y,70,5200)*np.minimum(1,(d-T(d)[:n])/.2);_c[k]=y/np.abs(y).max()
    return _c[k]
def ep(m,v=.5,d=2.6):t=T(d);f=f0(m);e=np.exp(-t*1.4);return (np.sin(2*np.pi*f*t+(.9*v*np.exp(-t*3.2))*np.sin(2*np.pi*f*t)+.10*np.exp(-t*9)*np.sin(2*np.pi*f*14*t))*e)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.4)*v*(1+.10*np.sin(2*np.pi*4.6*t))
def bass(m,d=.9):t=T(d);f=f0(m);return np.tanh(1.4*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.exp(-t*2.9)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.1)
CH=[(43,(59,62,67,71)),(40,(59,64,67,71)),(48,(60,64,67,74)),(38,(57,62,66,72))];AR=[0,2,1,3,2,1,3,2];MEL=[None,None,79,None,78,None,74,None,None,None,76,None,74,71,None,None,None,None,76,None,79,None,81,None,None,None,78,None,74,None,None,None]
b4,b6,b7=O.b4,O.b6,O.b7;nb=int(np.ceil(D/bar))+1
for b in range(nb):
    t0=b*bar;ro,ch=CH[b%4];calm=b4-.3<t0<b4+2.2
    for k,m in enumerate(ch):add(M,ep(m,.42),t0+k*.012,.062,-.35+.22*k)
    for k in range(8):add(M,string(ch[AR[k]]+(12 if k in(3,6) else 0),1.3,.35+.2*(k%2)),t0+k*bt/2+r.normal(0,.005)+(.018 if k%2 else 0),(.070 if k%4 else .088)*(.6 if calm else 1),.32 if k%2 else -.22)
    add(M,bass(ro),t0,.20);add(M,bass(ro,.5),t0+1.75*bt,.10);add(M,bass(ro+7,.6),t0+2.5*bt,.13)
    for k in range(8):
        m=MEL[(b%4)*8+k]
        if m and b>=2 and not calm:add(M,string(m,1.8,.6),t0+k*bt/2+r.normal(0,.006),.062,.12)
    if b>=1 and not calm:
        for k in(1,3):      # soft claps
            for j in range(3):t=T(.12);add(M,bp(r.standard_normal(len(t)),900,3800)*np.exp(-t*60),t0+k*bt+j*.011,.020,-.1+.1*j)
        for k in range(8):t=T(.04);add(M,bp(r.standard_normal(len(t)),7000,None)*np.exp(-t*110),t0+k*bt/2+(.018 if k%2 else 0),.010 if k%2 else .006,.3)
        for k in(0,2):t=T(.22);add(M,np.sin(2*np.pi*(52*t+34*(1-np.exp(-t*34))/34*1.6))*np.exp(-t*15),t0+k*bt,.17)
M=verb(M,1.5,.20,250,2);M*=np.interp(np.arange(N)/SR,[0,.03,D-.25,D],[.75,1,1,.7])[:,None]
# ---------------- effects
S=np.zeros((N,2))
def pen(d=.45,g=1):      # felt tip on paper: squeaky band of noise that follows the stroke
    t=T(d);u=t/d;x=bp(noise(d),1500,5200)*np.sin(np.pi*np.minimum(1,u*1.15))**.6*(.75+.25*np.sin(2*np.pi*38*t));return (x+.10*np.sin(2*np.pi*(1500+500*u)*t)*np.sin(np.pi*u)*(.5+.5*np.sin(2*np.pi*60*t)))*g
def tick():return np.concatenate([pen(.07),np.zeros(int(.03*SR)),pen(.13)])
def air(d=.6,lo=250,hi=1700,pk=.55):x=noise(d);u=np.linspace(0,1,len(x));e=np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.7);return bp(x,lo,hi)*e
def paper(d=.5):
    x=bp(noise(d),1400,7000);n=len(x);e=np.zeros(n)
    for _ in range(16):c=r.uniform(.04,d-.05);e+=r.uniform(.3,1)*np.exp(-((np.arange(n)/SR-c)/r.uniform(.006,.03))**2)
    return x*e
def thud(f=95,d=.3):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*18)+.3*bp(noise(d),500,2600)*np.exp(-t*90)
def ting(f=3000,d=.4):t=T(d);return sum(a*np.sin(2*np.pi*f*q*t+i)*np.exp(-t*(11+5*i)) for i,(q,a) in enumerate(((1,1),(1.47,.7),(2.09,.5),(2.76,.35))))
def beep(f,d=.13):t=T(d);return np.sin(2*np.pi*f*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)
def click():t=T(.05);return bp(noise(.05),1800,8000)*np.exp(-t*220)+.6*np.sin(2*np.pi*420*t)*np.exp(-t*130)
def motor(d=.9):t=T(d);u=t/d;f=95+55*np.sin(np.pi*u);ph=2*np.pi*np.cumsum(f)/SR;return bp(np.sign(np.sin(ph))*.4+.5*r.standard_normal(len(t))*(.5+.5*np.sin(ph*2)),180,2200)*np.sin(np.pi*u)**.4
add(S,thud(78,.4),.0,.30);add(S,ting(2700,.25),.02,.030,-.3);add(S,ting(3400,.22),.07,.020,.3);add(S,pen(.5),.14,.085)      # the drawer lands open, then the pen
for s,a,b in O.CUT[1:]:add(S,air(),a-.36,.050,r.uniform(-.3,.3))
W=O.word;add(S,paper(.6),O.b0,.060,-.1);add(S,pen(),W('l1b','checklist')-.1,.07);add(S,tick(),O.s_('l2')+.15,.07,-.2);add(S,tick(),O.b1+.3,.06,-.2);add(S,pen(1.9),O.b1+.45,.060,.05);add(S,pen(.4),W('l2','small',1)-.12,.05)
add(S,motor(.9),O.b2+.15,.050,.05);add(S,beep(880),O.s_('l3b')-.02,.030,.1);add(S,beep(660),O.s_('l3b')+.15,.030,.1);add(S,pen(.5),W('l3b','5s')-.05,.07)
for k in range(4):add(S,thud(120-9*k,.22),O.b3+.05+k*.12,.12-.018*k,-.2+.12*k);add(S,paper(.16),O.b3+.05+k*.12,.05)
add(S,pen(.5),W('l4','above')+.1,.065);add(S,pen(.5),W('l4','enough')-.1,.07);add(S,thud(70,.5),W('l5a','no')-.03,.24);add(S,pen(.3),W('l5a','no'),.07);add(S,pen(.5),W('l5b',"doesn't")-.05,.065)
add(S,ting(2900,.3),O.b5+.1,.022,-.3);add(S,pen(.6),W('l6','not'),.065);add(S,click(),b6+.02,.16,-.35);add(S,click(),b6+.22,.05,-.35);add(S,pen(.5),W('l7a',"isn't")-.05,.06);add(S,pen(.5),W('l7b','cash'),.06)
add(S,thud(150,.25),b7+.05,.12,.1);add(S,ting(3100,.35),b7+.30,.03,.3);add(S,pen(.5),W('l8b','wallet')-.15,.075);add(S,air(.5),D-.5,.05)
hum=bp(noise(D)[:N],90,420)*.0035;S+=np.stack([hum,np.roll(hum,777)],1);S=verb(S,.6,.14,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths in the longer gaps
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2','l4','l6','l7a','l8b'):d=.27;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.013
V=verb(np.stack([v,v],1)*.80,.28,.035,500,5);act=uniform_filter1d(maximum_filter1d((env>.012).astype(float),int(.30*SR)),int(.22*SR));on=env>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean()))
M*=10**((rms(V)-rms(M)-0.5)/20);M*=(1-act*(1-10**(-9.5/20)))[:,None];M*=.92;S*=(1-act*.35)[:,None]
B=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| voice minus everything else',round(rms(V)-rms(B),1));mix=V+B
def limit(x,c=.79):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I,P=lufs('audio/mix.wav');print('LUFS',I,'true peak',P);g*=10**((-14-I)/20)
    if abs(I+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
