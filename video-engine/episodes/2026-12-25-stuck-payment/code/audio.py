"""Quiet Christmas-morning music: celesta, felt piano, low strings, a soft shaker, 76 bpm in D major. Plus a receipt printer, paper tearing, a failed-payment double beep, relay ticks, water drops, a phone buzz. Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(1225)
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
# ---------------- music: 4/4 near 76, whole bars fill the film so the loop closes
nb=int(round(D/(4*60/76)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
def cel(m,v=.6,d=1.9):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.38*np.sin(2*np.pi*f*4*t)*np.exp(-t*9)+.10*np.sin(2*np.pi*f*7.1*t)*np.exp(-t*24))*np.minimum(1,t/.0015)*np.minimum(1,(d-t)/.2)*v
def pno(m,v=.6,d=2.8):
    t=T(d);f=f0(m);o=sum(a*np.sin(2*np.pi*f*k*(1+.00025*k*k)*t+k)*np.exp(-t*(1.1+.7*k)) for k,a in enumerate((1,.42,.18,.08,.03),1));return (o+.05*bp(noise(d),200,900)*np.exp(-t*60))*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.3)*v
def strg(ms,d):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.07,0,.06):
            f=f0(m+dt);ph=2*np.pi*f*t+.05*np.sin(2*np.pi*4.7*t+r.uniform(0,6))
            for k,a in((1,1),(2,.45),(3,.26),(4,.12)):o+=a*np.sin(k*ph+r.uniform(0,6))
    return bp(o,None,2100)/len(ms)*np.sin(np.pi*np.minimum(1,t/d))**.7
def shk(d=.09):t=T(d);return bp(noise(d),5200,12000)*np.minimum(1,t/.018)*np.exp(-t*42)
CHD=[(38,(57,62,66)),(47,(59,62,66)),(43,(59,62,67)),(45,(57,61,64)),(42,(57,61,66)),(43,(59,62,66)),(40,(59,62,67)),(45,(57,62,64))]
MEL=[(78,None,81,None),(None,78,None,74),(79,None,78,76),(None,73,76,None),(81,None,None,78),(None,79,78,None),(76,None,79,None),(None,76,None,73)]
q0,q1=O.c10,O.c11          # the band thins out for the data question
for b in range(nb):
    t0=b*bar;ro,ch=CHD[b%8] if b<nb-1 else CHD[7];calm=q0-.8<t0<q1-.6
    add(M,strg([ro+12]+list(ch),bar*1.4),t0-.18,.016,-.1);add(M,pno(ro,.8,3.2),t0,.16,-.12);add(M,pno(ro+12,.5),t0+2*bt,.09,-.1)
    for k,m in enumerate((ch[0],ch[1],ch[2],ch[1],ch[2],ch[1])):
        if not(calm and k%2):add(M,pno(m,.42,1.8),t0+(k+1)*bt*.5+(bt*.5 if k>2 else 0)+r.normal(0,.007),.075,-.25+.1*k)
    for k,m in enumerate(MEL[b%8]):
        if m and not calm:add(M,cel(m,.6),t0+k*bt+r.normal(0,.006),.075,.24)
    if b>=1 and not calm:
        for k in range(8):add(M,shk(),t0+k*bt*.5+r.normal(0,.004),.012 if k%2 else .020,.32)
M=verb(M,2.2,.28,240,2)
# ---------------- effects
S=np.zeros((N,2))
def printer(d=.24):
    t=T(d);g=(np.sin(2*np.pi*46*t)>-.2).astype(float);return (bp(noise(d),1500,6500)*.55*g+.20*np.sign(np.sin(2*np.pi*410*t))*g+.12*np.sin(2*np.pi*820*t))*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.02)
def tearing(d=.55):
    t=T(d);u=t/d;x=bp(noise(d),900,7500);g=np.interp(t,np.linspace(0,d,70),r.uniform(.25,1,70));return x*g*np.sin(np.pi*np.minimum(1,u*1.05))**1.3
def beep(f,d=.11):t=T(d);return (np.sin(2*np.pi*f*t)+.25*np.sin(6*np.pi*f*t))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.01)
def tick(f=900):t=T(.05);return bp(noise(.05),1800,8000)*np.exp(-t*240)+.5*np.sin(2*np.pi*f*t)*np.exp(-t*170)
def thud(f=70,d=.45):t=T(d);return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*22))/22))*np.exp(-t*11)+.2*bp(noise(d),300,1800)*np.exp(-t*60)
def drip(f=620,d=.22):t=T(d);return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*26)*np.minimum(1,t/.002)
def bell(m,d=1.2):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9))*np.exp(-t*4.4)*np.minimum(1,t/.002)
def buzz(d=.42):t=T(d);return (np.sin(2*np.pi*158*t)+.5*np.sin(2*np.pi*316*t)+.25*np.sin(2*np.pi*474*t)+.18*bp(noise(d),200,900))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)
W=O.word
add(S,beep(392),.02,.075,.05);add(S,beep(311,.20),.17,.080,.05)          # payment refused
for t0,t1,w,L in O.REC[:-1]:
    for l in L:
        if l[4]>0:add(S,printer(.22 if l[1]>60 else .16),l[4],.040,-.15)
for i,(s,a,b) in enumerate(O.CUT[1:]):add(S,tearing(),a-.28,.085,.25 if i%2 else -.25)
h=W('l2a','hit');add(S,thud(),h-.02,.20)
for k in range(9):add(S,tick(700+40*k),h+.02+k*.045,.050,-.5+.12*k)
for t in np.arange(O.c2+.55,O.c3,1.25):add(S,drip(),t,.055,.1)
for t in np.arange(O.c9+.7,O.c10-.4,1.25):add(S,drip(640),t,.030,.1)
add(S,tick(300),O.c3+.18,.13,.3);add(S,tick(220),O.c3+.27,.11,.3);add(S,tick(800),O.c4+.2,.09)
add(S,thud(60),W('l3a','down'),.13)
for k,(w,m) in enumerate((('coming',78),('stages',81),('weekend',83))):add(S,tick(900),W('l3b',w),.05,-.3+.3*k);add(S,bell(m),W('l3b',w)+.02,.036,-.3+.3*k)
add(S,beep(311,.16),W('l3b','no')-.05,.035,.3);add(S,beep(349),W('l4b','second')-.05,.030,.2);add(S,beep(349),W('l4b','second')+.12,.030,.2)
add(S,buzz(),W('l6b','text')-.12,.060,.1);add(S,buzz(.3),W('l6b','text')+.42,.045,.1);add(S,bell(78),W('l5','paused'),.030,.2)
for k,m in enumerate((74,78,81,86)):add(S,bell(m,1.6),W('l8','merry')-.05+k*.13,.040,-.3+.2*k)
rm=bp(noise(D)[:N],60,420)*.0028;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.7,.16,350,3)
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
