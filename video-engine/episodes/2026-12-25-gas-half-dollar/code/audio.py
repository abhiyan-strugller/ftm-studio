"""Late-night-drive music: warm electric piano, round bass, brushed drums, a soft pad, about 86 bpm in F major. Plus pump counter ticks, a turning drum on every cut, a nozzle click, running fuel, a valve creak, a truck rumble, winter wind. Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(335)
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
# ---------------- music: 4/4, whole bars fill the film so the loop closes
nb=int(round(D/(4*60/86)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
def ep(m,v=.6,d=2.6):
    """tine piano: FM bell on top of a round body, slow tremolo"""
    t=T(d);f=f0(m);i=1.5*v*np.exp(-t*5);o=np.sin(2*np.pi*f*t+i*np.sin(2*np.pi*f*t))+.16*np.sin(2*np.pi*f*14*t)*np.exp(-t*26)*v;return o*np.exp(-t*(1.0+m/90))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.25)*v*(1+.13*np.sin(2*np.pi*4.3*t))
def bass(m,d=.9,v=.7):t=T(d);f=f0(m);return np.tanh(1.4*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)*np.exp(-t*7)))*np.exp(-t*2.2)*np.minimum(1,t/.007)*np.minimum(1,(d-t)/.08)*v
def pad(ms,d):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.08,.05):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6)
            for k,a in((1,1),(2,.35),(3,.16)):o+=a*np.sin(k*ph)
    return bp(o,None,1500)/len(ms)*np.sin(np.pi*np.minimum(1,t/d))**.8
def kick(d=.30):t=T(d);return np.sin(2*np.pi*(52*t+34*(1-np.exp(-t*34))/34))*np.exp(-t*14)
def brush(d=.17):t=T(d);return bp(noise(d),1800,8200)*np.minimum(1,t/.012)*np.exp(-t*24)
def hat(d=.05):t=T(d);return bp(noise(d),7000,14000)*np.exp(-t*80)
CHD=[(41,(57,60,64,67)),(38,(57,60,65,69)),(46,(58,62,65,69)),(48,(58,62,64,67)),(45,(57,60,64,67)),(38,(57,60,65,72)),(43,(58,62,65,69)),(48,(58,60,64,70))]
MEL=[(None,76,72,None),(74,None,None,69),(None,74,77,None),(76,None,74,None),(None,79,76,None),(77,None,None,72),(None,74,None,70),(72,None,74,None)]
q0,q1=O.c3,O.c4
for b in range(nb):
    t0=b*bar;ro,ch=CHD[b%8] if b<nb-1 else CHD[7];calm=q0-.6<t0<q1-.8;h=lambda:r.normal(0,.006)
    add(M,pad(ch,bar*1.35),t0-.2,.020)
    for q,v in((0,.62),(1.5,.44),(2.5,.50)):
        if calm and q:continue
        for k,m in enumerate(ch):add(M,ep(m,v*(.85+.1*k)),t0+q*bt+h()+k*.009,.050,-.32+.2*k)
    add(M,bass(ro),t0+h(),.16);add(M,bass(ro+7 if ro<44 else ro,.5,.5),t0+2.5*bt+h(),.12)
    for k,m in enumerate(MEL[b%8]):
        if m and not calm:add(M,ep(m+0,.55,1.8),t0+k*bt+h(),.060,.30)
    if b>=1 and not calm:
        add(M,kick(),t0,.13);add(M,kick(),t0+2.5*bt,.08);add(M,brush(),t0+bt,.045,.1);add(M,brush(),t0+3*bt,.050,.1)
        for k in range(8):add(M,hat(),t0+k*bt*.5+(.03 if k%2 else 0),.010 if k%2 else .016,.35)
M=verb(M,1.9,.22,260,2)
# ---------------- effects
S=np.zeros((N,2))
def tick(f=900,d=.04):t=T(d);return bp(noise(d),1500,7500)*np.exp(-t*260)+.45*np.sin(2*np.pi*f*t)*np.exp(-t*190)
def clunk(f=120,d=.22):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*26)+.5*np.sin(2*np.pi*f*3.7*t)*np.exp(-t*48)+.4*bp(noise(d),500,3500)*np.exp(-t*80)
def whirr(d=.46):t=T(d);u=t/d;g=.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(20+34*np.sin(np.pi*u))/SR));return bp(noise(d),350,2600)*np.sin(np.pi*u)**1.2*(.45+.55*g)
def beep(f,d=.07):t=T(d);return np.sin(2*np.pi*f*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.01)
def flow(d):t=T(d);return bp(noise(d),260,1500)*(.75+.25*np.sin(2*np.pi*7*t+2*np.sin(2*np.pi*1.7*t)))*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.12)
def creak(d=.7):t=T(d);f=170+70*t/d+10*np.sin(2*np.pi*9*t);p=2*np.pi*np.cumsum(f)/SR;return bp(np.sign(np.sin(p))*.4+.3*np.sin(3*p),200,2200)*np.sin(np.pi*t/d)**.7*(.4+.6*(np.sin(2*np.pi*17*t)>-.3))
def rumble(d):t=T(d);return (np.sign(np.sin(2*np.pi*31*t+.6*np.sin(2*np.pi*3*t)))*.35+np.sin(2*np.pi*62*t))*np.sin(np.pi*np.minimum(1,t/d))**.8+.5*bp(noise(d),50,260)*np.sin(np.pi*t/d)
def wind(d):t=T(d);x=bp(noise(d),260,900);return x*(.55+.45*np.sin(2*np.pi*.37*t+1))*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
W=O.word
for i,(s,a,b) in enumerate(O.CUT[1:]):add(S,whirr(),a-.26,.085,.2 if i%2 else -.2);add(S,clunk(),a+.17,.075,.1)
for k in range(13):add(S,tick(1100-25*k),.27+k*.085,.055,.1)          # the display counts down from a month ago
add(S,beep(1250),O.tf,.030);add(S,beep(1250),O.tf+.10,.030)
for k in range(8):add(S,tick(900+60*k),W('l1','last')+k*.065,.050,.1)
for t0,t1,L in O.REC[:-1]:
    for l in L:
        if l[0]=='d':
            n=sum(c.isdigit() for c in l[1])
            for k in range(15):add(S,tick(760+18*k),l[3]+.03+.92*(k/15)**1.35,.048*(1-.3*k/15),-.1)
            add(S,clunk(170,.16),l[3]+.62+.16*(n-1),.075)
        elif l[5]>.1 and l[2]>70:add(S,clunk(210,.12),l[5]+.02,.035)
add(S,clunk(260),O.c1+.35,.10,.3);add(S,flow(O.c3-O.c1-.9),O.c1+.5,.030,.2);add(S,clunk(320,.15),O.c3-.42,.10,.2)
add(S,creak(),W('l3a','choked')-.05,.045,.15)
for k in range(17):add(S,tick(1000-22*k),O.c4+.38+2.2*k/17,.040,.1)
add(S,rumble(O.c7-O.c5),O.c5,.050,-.1);add(S,wind(O.c9-O.c8+.4),O.c8-.2,.050,.0)
for k in(0,.09):add(S,beep(1250),O.c10+.35+k,.028)
rm=bp(noise(D)[:N],60,420)*.0028;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.7,.14,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths in the longer gaps
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2a','l3a','l4a','l5','l6a','l7'):d=.27;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
V=verb(np.stack([v,v],1)*.80,.28,.035,500,5);act=uniform_filter1d(maximum_filter1d((env>.012).astype(float),int(.30*SR)),int(.22*SR));on=env>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean()))
M*=10**((rms(V)-rms(M)-1.5)/20);M*=(1-act*(1-10**(-9.0/20)))[:,None];S*=(1-act*.35)[:,None]
B=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| voice minus everything else',round(rms(V)-rms(B),1));mix=V+B
def limit(x,c=.71):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I,P_=lufs('audio/mix.wav');print('LUFS',I,'true peak',P_);g*=10**((-14-I)/20)
    if abs(I+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
