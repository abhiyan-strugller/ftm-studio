"""Muted upright bass, brushed hi-hat and a soft vibraphone in D minor, about 84 bpm, opening to F major when the advice starts. Plus a drawer on rollers, flipped folders on every cut, typewriter keys, the rubber stamp, the relay of the lamp, one bell, cracking ice, winter air. Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(101)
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
nb=int(round(D/(4*60/84)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
def vib(m,d,v=1.):
    """vibraphone: struck bar with a slow motor"""
    t=T(d);f=f0(m);y=np.sin(2*np.pi*f*t)*np.exp(-t*1.5)+.24*v*np.sin(2*np.pi*3.98*f*t)*np.exp(-t*7)+.05*v*np.sin(2*np.pi*10.6*f*t)*np.exp(-t*22);return y*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.15)*(1+.20*np.sin(2*np.pi*5.1*t))
def ubass(m,d,v=1.):
    """plucked string on a wooden body, the hand damps it"""
    t=T(d);f=f0(m)*(1+.006*np.exp(-t*40));y=sum(a*np.sin(2*np.pi*f*k*t+.3*k)*np.exp(-t*(2.2+1.9*k)) for k,a in((1,1.),(2,.55),(3,.28),(4,.16),(5,.08)));th=bp(r.standard_normal(len(t)),300,1400)*np.exp(-t*70)*.22;return np.tanh(1.2*(y+th*v))*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.06)
def brush(d=.22,hi=True):t=T(d);return bp(noise(d),3800 if hi else 1800,11000)*(np.minimum(1,t/.03)*np.exp(-t*15))
def hat(d=.06):t=T(d);return bp(noise(d),6000,13000)*np.exp(-t*70)
def rim(d=.07):t=T(d);return (np.sin(2*np.pi*820*t)+.6*np.sin(2*np.pi*1710*t))*np.exp(-t*90)
# Dm9 | Bbmaj7 | Gm9 | A7 ; from the advice on: Fmaj9 | Dm7 | Bbmaj9 | C9
LO=[(38,(65,69,72,76)),(34,(62,65,69,74)),(43,(65,70,74,77)),(33,(61,64,67,73))];HI=[(41,(64,67,69,72)),(38,(65,69,72,77)),(34,(62,65,69,72)),(36,(62,64,67,70))]
WALK={38:(0,7,10,12),34:(0,4,7,9),43:(0,-2,-5,-7),33:(0,4,7,4),41:(0,4,7,9),36:(0,4,7,10)}
for b in range(nb):
    t0=b*bar;hi=t0+bt>O.cF-.2 and t0<O.cY-.3;quiet=t0>O.cY-.5;ro,ch=(HI if hi else LO)[b%4] if b<nb-1 else LO[0];h=lambda:r.normal(0,.006);wk=WALK[ro]
    for k,m in enumerate(ch):add(M,vib(m,bt*3.4,.5),t0+k*.022+h(),.026,-.45+.3*k)
    for q,(st,i) in enumerate(((1.5,3),(2.5,2),(3.0,1)) if b%2 else ((2.0,2),(3.5,3))):
        if not quiet:add(M,vib(ch[i]+(12 if q==0 and hi else 0),bt*1.8,.8),t0+st*bt+h(),.030,.35-.3*q)
    for q,st in enumerate((0,1,2,3) if b>=2 and not quiet else (0,2.5)):add(M,ubass(ro+wk[q if b>=2 and not quiet else 2*q],bt*(.92 if q else 1.15),1.),t0+st*bt+h(),.150 if q==0 else .105)
    if b>=1 and not quiet:
        for q in range(4):
            add(M,brush(.24,q%2==0),t0+q*bt+h(),.030 if q%2 else .018,-.2);add(M,hat(),t0+(q+.66)*bt+h(),.013,.3)
        add(M,rim(),t0+1*bt+h(),.026,.1);add(M,rim(),t0+3*bt+h(),.030,.1)
M=verb(M,1.9,.22,260,2)
S=np.zeros((N,2))
def click(f=2400,d=.03):t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.63*t))*np.exp(-t*240)+.5*noise(d)*np.exp(-t*500)
def key():
    """typewriter: type bar on paper over a hard roller"""
    d=.055;t=T(d);f=r.uniform(1500,2300);return bp(noise(d),900,7500)*np.exp(-t*130)+.5*np.sin(2*np.pi*f*t)*np.exp(-t*190)+.5*np.sin(2*np.pi*240*t)*np.exp(-t*90)
def thud(d=.34):t=T(d);return np.sin(2*np.pi*(74*t+46*(1-np.exp(-t*42))/42))*np.exp(-t*17)+.55*bp(noise(d),250,2600)*np.exp(-t*60)+.25*bp(noise(d),2500,7000)*np.exp(-np.abs(t-.075)*120)*(t>.06)
def swish(d=.62):t=T(d);u=t/d;e=sum(np.exp(-((u-c)/.075)**2) for c in(.24,.40,.56,.72));return (bp(noise(d),700,3800)*.8+bp(noise(d),200,700)*.5)*e*np.sin(np.pi*u)
def drawer_(d=1.15):t=T(d);u=t/d;return (bp(noise(d),90,520)*1.1+.35*bp(noise(d),900,3000)*(.5+.5*np.sin(2*np.pi*31*t*(1-.3*u))))*np.sin(np.pi*np.minimum(1,u*1.05)**.7)**1.3
def paper_(d=.5):t=T(d);return bp(noise(d),1800,8500)*(.35+.65*np.abs(np.sin(2*np.pi*7*t+2*np.sin(9*t))))*np.sin(np.pi*t/d)**1.5
def bell(d=3.0):t=T(d);f=1870;return sum(a*np.sin(2*np.pi*f*k*t+p)*np.exp(-t*q) for k,a,q,p in((1,1,1.7,0),(1.006,.5,1.9,1),(2.42,.5,3.6,1),(4.15,.25,7,2)))*np.minimum(1,t/.001)*np.minimum(1,(d-t)/.3)
def relay():return np.concatenate([click(1100,.03),np.zeros(int(.03*SR)),click(760,.04)])
def hum(d):t=T(d);return (np.sin(2*np.pi*118*t)+.4*np.sin(2*np.pi*236*t)+.15*np.sin(2*np.pi*590*t))*(.6+.4*np.sin(2*np.pi*.52*t+.6))*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.3)
def crack(seed,d=.5):
    q=np.random.default_rng(seed);y=np.zeros(int((d+.1)*SR))
    for _ in range(11):t0=q.beta(.9,2.4)*d;tt=T(.06);f=q.uniform(1600,5200);x=(np.sin(2*np.pi*f*tt)*.7+q.standard_normal(len(tt))*.6)*np.exp(-tt*q.uniform(90,320));i=int(t0*SR);y[i:i+len(x)]+=x[:len(y)-i]*q.uniform(.2,1)
    return bp(y,700,9000)
def wind(d):t=T(d);x=bp(noise(d),240,820);return x*(.6+.4*np.sin(2*np.pi*.33*t+1))*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
W=O.word
add(S,drawer_(),.06,.085,-.1);add(S,paper_(.9),.12,.050,.1);add(S,thud(.25),1.18,.045);add(S,paper_(.9),D-1.30,.040,.1);add(S,thud(.25),D-.16,.050)
GL={('A','P'),('E','T'),('G','U')};NM=[c[0] for c in O.CUT]
for i,(s,a,b) in enumerate(O.CUT[1:]):
    if (NM[i],s) in GL:add(S,paper_(.45),a-.22,.022,0)
    else:add(S,swish(),a-.33,.115,.25 if i%2 else -.25)
for t0,t1,nm,L in O.REC[:-1]:
    for l in L:
        st=O.start(l)
        if st<.05:
            continue
        if l[0]=='s':add(S,thud(),st+.05,.165);add(S,paper_(.2),st+.10,.020)
        elif l[0]=='t':
            n=len(l[1]);sp=1/O.CPS*min(1,22/n)
            for k in range(0,n,2):add(S,key(),st+k*sp+r.normal(0,.006),.021*r.uniform(.6,1.15),-.35+.7*k/n)
        else:add(S,thud(.2),st+.04,.06)
add(S,relay(),O.cC+.16,.10,.1);add(S,hum(O.cD-O.cC),O.cC,.012)
for k in range(3):add(S,click(560,.05),O.cC+.35+k/.52*1.,.035,.2)
add(S,bell(),O.cE+.55,.042,-.25);add(S,click(900,.05),O.cT+.15,.05,.3);add(S,crack(3),O.cF+.45,.090,-.1);add(S,crack(9,.3),O.cF+2.6,.045,.2);add(S,wind(O.cY-O.cG+.4),O.cG-.1,.050)
rm=bp(noise(D+.1)[:N],60,420)*.0024;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.8,.14,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths between the thoughts
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2','l3','l4a','l5','l6','l7a','l8'):d=.26;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
V=verb(np.stack([v,v],1)*.80,.28,.035,500,5);act=uniform_filter1d(maximum_filter1d((env>.012).astype(float),int(.30*SR)),int(.22*SR));on=env>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean()))
M*=10**((rms(V)-rms(M)-2.)/20);M*=(1-act*(1-10**(-9.0/20)))[:,None];S*=(1-act*.35)[:,None]
B=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| voice minus everything else',round(rms(V)-rms(B),1));mix=V+B
def limit(x,c=.71):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I,P_=lufs('audio/mix.wav');print('LUFS',I,'true peak',P_);g*=10**((-14-I)/20)
    if abs(I+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
