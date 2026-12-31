"""Muted plucked strings, round bass, finger snaps and a soft bowed pad, about 92 bpm, E minor that opens to G major for the savers. Plus a press for every raised digit, a stripe swipe on every cut, paper, cart, coins, glass, winter air, a wooden block. Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(2712)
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
nb=int(round(D/(4*60/92)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
_pc={}
def pluck(m,d=1.5,mute=.985,bright=2600):
    """a plucked string: noise burst in a tuned delay loop, damped by the palm"""
    k=(m,d,mute)
    if k not in _pc:
        P=SR/f0(m)-.5;n=int(P);fr=P-n;x=np.zeros(int(d*SR));b=bp(r.standard_normal(n+400),None,bright)[400:];x[:n]=b-b.mean();a=np.zeros(n+3);a[0]=1;g=mute;a[n]=-g*.5*(1-fr);a[n+1]=-g*.5;a[n+2]=-g*.5*fr;y=lfilter([1.],a,x);y=bp(y,70,None);_pc[k]=y/np.abs(y).max()*np.minimum(1,(d-T(d))/.1)
    return _pc[k]
def bass(m,d=1.1,v=.8):t=T(d);f=f0(m);return np.tanh(1.3*(np.sin(2*np.pi*f*t)+.30*np.sin(4*np.pi*f*t)*np.exp(-t*6)))*np.exp(-t*1.9)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.1)*v
def bow(ms,d):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.07,.06):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6)+.012*f0(m)*.02*np.sin(2*np.pi*4.6*t)
            for k,a in((1,1),(2,.5),(3,.33),(4,.18),(5,.12)):o+=a*np.sin(k*ph)
    return bp(o,150,1700)/len(ms)*np.sin(np.pi*np.minimum(1,t/d))**.7
def snap(d=.14):t=T(d);return (bp(noise(d),1400,4200)*np.exp(-t*60)+.5*np.sin(2*np.pi*1750*t)*np.exp(-t*90))*np.minimum(1,t/.001)
def tap(d=.12):t=T(d);return np.sin(2*np.pi*(92*t+14*(1-np.exp(-t*50))/50))*np.exp(-t*24)
EM=[(40,(59,64,67,71)),(36,(60,64,67,71)),(43,(59,62,67,69)),(42,(57,62,66,69))];GM=[(43,(59,62,67,71)),(36,(60,64,67,74)),(45,(57,60,64,72)),(38,(57,62,66,69))]
PAT=[(0,0),(.5,2),(1,1),(1.5,3),(2,2),(2.5,1),(3,3),(3.5,2)]
for b in range(nb):
    t0=b*bar;good=O.c8-.8<t0<O.c10-.8;calm=O.c11-.6<t0<O.c12-1.;ro,ch=(GM if good else EM)[b%4] if b<nb-1 else EM[3];h=lambda:r.normal(0,.005)
    add(M,bow([m-12 if m>66 else m for m in ch[:3]],bar*1.3),t0-.2,.030 if calm else .022)
    for q,k in PAT:
        if calm and q%2:continue
        add(M,pluck(ch[k]+(12 if (b+int(q*2))%7==3 else 0),1.6 if calm else 1.1,.992 if calm or good else .972),t0+q*bt+h(),.085*(1.15 if q%2==0 else .8)*r.uniform(.85,1.1),-.35+.23*k)
    add(M,bass(ro),t0+h(),.20)
    if not calm:add(M,bass(ro+(7 if ro<41 else 0),.6,.6),t0+2.5*bt+h(),.15)
    if b>=1 and not calm:
        for q in(1,3):add(M,snap(),t0+q*bt+h(),.050,.18)
        add(M,tap(),t0,.11);add(M,tap(),t0+1.5*bt,.05);add(M,tap(),t0+2.5*bt,.07)
    if good:
        for q,m in((.0,83),(1.5,79),(3,86)):add(M,pluck(m,1.4,.994,5000),t0+q*bt+h(),.040,.4)
M=verb(M,1.7,.20,280,2)
S=np.zeros((N,2))
def press(d=.16):t=T(d);return np.sin(2*np.pi*(70*t+34*(1-np.exp(-t*60))/60))*np.exp(-t*30)*np.minimum(1,t/.002)+.30*bp(noise(d),900,3800)*np.exp(-t*120)
def click(f=2300,d=.03):t=T(d);return bp(noise(d),1800,7000)*np.exp(-t*300)+.4*np.sin(2*np.pi*f*t)*np.exp(-t*230)
def swipe(d=.62):t=T(d);u=t/d;x=noise(d);return (bp(x,500,2400)*np.sin(np.pi*u)**2*(1-u)+bp(x,2200,7500)*np.sin(np.pi*u)**2*u*.8)
def ring(f,d=1.1,v=1.):t=T(d);return v*sum(a*np.sin(2*np.pi*f*k*t+p)*np.exp(-t*q) for k,a,q,p in((1,1,5,0),(2.32,.6,8,1),(3.85,.4,12,2),(5.4,.25,18,3)))
def paper(d=.5):t=T(d);return bp(noise(d),1500,6500)*(np.interp(t,np.linspace(0,d,14),r.uniform(0,1,14))**2)*np.sin(np.pi*t/d)
def knock(f=310,d=.2):t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*40))*np.exp(-t*38)+.3*bp(noise(d),300,2500)*np.exp(-t*110)
def wind(d):t=T(d);x=bp(noise(d),240,800);return x*(.6+.4*np.sin(2*np.pi*.33*t+1))*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6)
W=O.word
for i,(s,a,b) in enumerate(O.CUT[1:]):add(S,swipe(),a-.30,.075,.25 if i%2 else -.25);add(S,click(1500),a+.10,.030,.1)
for t0,t1,L in O.REC[:-1]:
    for l in L:
        if l[0]=='e':
            for k in range(len(l[1])):add(S,press(),l[4]+k*.085+.02,.12,-.05);add(S,click(2300+90*k),l[4]+k*.085+.05,.030,-.05)
        elif l[5]>.2 and l[2]>=74:add(S,press(.12),l[5]+.02,.045)
add(S,paper(),O.c1+.25,.055,.2);add(S,knock(420,.12),O.c2+.12,.05,-.3)
for k,(q,g) in enumerate(((.0,1),(.05,.6),(.11,.8),(.19,.4),(.26,.3))):add(S,ring(1350+170*k,.35),O.c3+.10+q,.012*g,.3);add(S,knock(190,.12),O.c3+.10+q,.04*g,.3)
add(S,knock(520,.10),O.c4+.15,.05,-.1);add(S,knock(560,.10),O.c4+.27,.03,-.1)
add(S,ring(3950,1.2),W('l5a','dollar')-.05,.020,.1);add(S,ring(4060,.5),W('l5a','dollar')+.14,.009,.1)
for k in range(5):add(S,ring(3600+130*k,.5),O.s_('l5b')+.1+k*.11,.010,.25)
for k in range(9):add(S,ring(r.uniform(3300,5200),.5),O.c8+.2+r.uniform(0,.6),.008,r.uniform(-.3,.3))
add(S,ring(4300,.8),O.c9+.35,.012);add(S,ring(2100,.9),O.c9+.35,.008)
add(S,wind(O.c11-O.c10+.4),O.c10-.2,.045);add(S,knock(280),O.c11+.20,.09,-.1);add(S,knock(300),O.w_('l8','january')-.05,.09,.1);add(S,knock(540,.1),O.c12+.15,.05,.1)
rm=bp(noise(D+.1)[:N],60,420)*.0026;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.7,.13,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths between the thoughts
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2','l3a','l4a','l5a','l6a','l7','l8','l9'):d=.26;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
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
