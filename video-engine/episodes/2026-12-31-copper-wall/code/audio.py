"""Struck copper tubes with a soft mallet, a round sub bass, brushes and a quiet pad, about 104 bpm, D dorian, brighter where the news is calm. Plus a crumbling wall, a wire that bends for every number, air through a pipe on every cut, heavy plates, winter air. Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(3112)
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
    q=np.random.default_rng(seed);t=T(d);ir=q.standard_normal((len(t),2))*np.exp(-t*5/d)[:,None];ir=bp(ir,hp,5600);ir/=np.sqrt((ir**2).sum(0));return x+wet*np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in(0,1)],1)
f0=lambda m:440*2**((m-69)/12)
nb=int(round(D/(4*60/104)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
_pc={}
def bar_(m,d=1.6,soft=.5):
    """a struck copper tube: the partials of a free bar, soft mallet"""
    k=(m,d,soft)
    if k not in _pc:
        t=T(d);f=f0(m);y=np.zeros(len(t))
        for q,a,dc in((1,1.,2.6),(2.756,.42*soft,5.5),(5.404,.20*soft,10.),(8.933,.08*soft,17.)):
            if f*q<9000:y+=a*np.sin(2*np.pi*f*q*t+r.uniform(0,.4))*np.exp(-t*dc)
        y+=.10*bp(r.standard_normal(len(t)),700,3200)*np.exp(-t*160);_pc[k]=y*np.minimum(1,t/.0015)*np.minimum(1,(d-t)/.1)
    return _pc[k]
def sub(m,d=.9):t=T(d);f=f0(m);return np.tanh(1.5*np.sin(2*np.pi*f*t+.25*np.sin(2*np.pi*f*t)))*np.exp(-t*2.1)*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.1)
def pad(ms,d):
    t=T(d);o=np.zeros((len(t),2))
    for m in ms:
        for c,dt in((0,-.06),(1,.06),(0,.03),(1,-.02)):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6);o[:,c]+=np.sin(ph)+.45*np.sin(2*ph)+.20*np.sin(3*ph)+.10*np.sin(4*ph)
    return bp(o,140,1500)/len(ms)*(np.sin(np.pi*np.minimum(1,t/d))**.6)[:,None]
def add2(B,x,t,g):i=int(max(0,t)*SR);x=x[:max(0,len(B)-i)];B[i:i+len(x)]+=x*g
def shake(d=.07):t=T(d);return bp(noise(d),5200,11000)*np.exp(-t*55)*np.minimum(1,t/.006)
def kick(d=.22):t=T(d);return np.sin(2*np.pi*(54*t+46*(1-np.exp(-t*38))/38))*np.exp(-t*15)
def rim(d=.09):t=T(d);return (np.sin(2*np.pi*820*t)+.6*np.sin(2*np.pi*1320*t))*np.exp(-t*85)+.4*bp(noise(d),1500,6000)*np.exp(-t*120)
# D dorian: Dm9 | G | Am7 | C ; brighter for "small, next to the price of a house"
CH=[(38,(62,65,69,72,76)),(43,(59,62,67,71,74)),(45,(60,64,67,69,72)),(36,(60,64,67,71,74))];BR=[(41,(60,65,69,72,76)),(36,(60,64,67,72,79)),(43,(59,62,67,74,79)),(45,(60,64,69,72,76))]
PAT=[0,3,1,4,2,3,1,2]
for b in range(nb):
    t0=b*bar;good=O.c6-.6<t0<O.c7-.4 or O.c8-.4<t0<O.c9-.8;end=t0>O.c10-.5;ro,ch=(BR if good else CH)[b%4] if b<nb-1 else CH[0];h=lambda:r.normal(0,.004)
    add2(M,pad([m-12 if m>69 else m for m in ch[:4]],bar*1.25),t0-.15,.020)
    for q,k in enumerate(PAT):
        if (end or b==0) and q%2:continue
        add(M,bar_(ch[k]+(12 if (b*3+q)%11==5 else 0),1.6,.8 if good else .45),t0+q*bt/2+h(),.072*(1.2 if q in(0,3,6) else .75)*r.uniform(.85,1.1),-.5+.22*k)
    add(M,sub(ro),t0+h(),.17);add(M,sub(ro,.5),t0+1.5*bt+h(),.12)
    if b>=1 and not end:
        add(M,sub(ro+(7 if ro<43 else 0),.5),t0+3*bt+h(),.11);add(M,kick(),t0,.14);add(M,kick(),t0+2.5*bt,.09)
        for q in(1,3):add(M,rim(),t0+q*bt+h(),.030,.2)
        for q in range(8):add(M,shake(),t0+q*bt/2+h(),.013*(1.5 if q%2 else .8),-.3)
M=verb(M,1.9,.22,260,2)
S=np.zeros((N,2))
def ting(f,d=1.,v=1.):t=T(d);return v*sum(a*np.sin(2*np.pi*f*k*t+p)*np.exp(-t*q) for k,a,q,p in((1,1,4.5,0),(2.756,.55,8,1),(5.404,.32,14,2),(8.93,.15,22,3)))*np.minimum(1,t/.0008)
def bend(d=.5):t=T(d);u=t/d;f=620+900*u**1.5;return (.5*np.sin(2*np.pi*np.cumsum(f)/SR+1.5*np.sin(2*np.pi*31*t))*np.sin(np.pi*u)**1.2+.5*bp(noise(d),1800,5200)*np.sin(np.pi*u)**2)
def tunnel(d=.62):t=T(d);u=t/d;x=noise(d);return bp(x,180,900)*np.sin(np.pi*u)**2+.5*bp(x,900,3800)*np.sin(np.pi*u)**4
def crumble(d=1.4):
    y=np.zeros(int(d*SR));q=np.random.default_rng(4)
    for _ in range(170):t0=q.beta(1.6,1.9)*(d-.12);L=q.uniform(.01,.05);tt=T(L);x=bp(q.standard_normal(len(tt)),q.uniform(300,1200),q.uniform(2200,6000))*np.exp(-tt*q.uniform(60,220));i=int(t0*SR);y[i:i+len(x)]+=x*q.uniform(.1,1)**2
    t=T(d);return y+.35*bp(noise(d),90,420)*np.sin(np.pi*np.minimum(1,t/d))**2
def knock(f=190,d=.25):t=T(d);return np.sin(2*np.pi*(f*t+20*(1-np.exp(-t*50))/50))*np.exp(-t*26)+.25*bp(noise(d),300,2000)*np.exp(-t*90)
def wind(d):t=T(d);x=bp(noise(d),240,800);return x*(.6+.4*np.sin(2*np.pi*.33*t+1))*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6)
W=O.word
add(S,crumble(),.10,.26);add(S,knock(150),.12,.16);add(S,ting(1180,1.6),1.22,.022,-.2)
for i,(s,a,b) in enumerate(O.CUT[1:-1]):add(S,tunnel(),a-.34,.115,.2 if i%2 else -.2);add(S,ting(720+90*(i%4),.9),a+.06,.020,.15)
for t0,t1,L in O.REC[:-1]:
    for l in L:
        if l[0]=='e':
            for k in range(len(l[1])):add(S,bend(.44),l[4]+k*.075,.017,-.1+.05*k)
            add(S,ting(1560,.8),l[4]+.42+.075*len(l[1]),.016)
        elif l[5]>.2 and l[2]>=70:add(S,knock(230,.12),l[5]+.02,.035)
for k in range(6):add(S,ting(900+r.uniform(-90,240),.5),O.c1+.25+k*.10+r.uniform(0,.04),.008,r.uniform(-.4,.4))
add(S,knock(82,.4),O.c2+.12,.16);add(S,ting(410,.9),O.c2+.13,.014)
for k in range(7):add(S,ting(r.uniform(3200,5200),.22),O.c4+.2+k*.07,.006,r.uniform(-.3,.3))
add(S,ting(1320,.7),O.c5+.30,.020,-.2);add(S,ting(1510,.6),O.c5+.52,.013,.2)
add(S,knock(88,.4),O.c8+.15,.13);add(S,wind(O.c10-O.c9+.4),O.c9-.2,.045)
rm=bp(noise(D+.1)[:N],60,420)*.0026;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.7,.13,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths between the thoughts
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2a','l3a','l4','l5a','l6','l7','l8','l9'):d=.26;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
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
