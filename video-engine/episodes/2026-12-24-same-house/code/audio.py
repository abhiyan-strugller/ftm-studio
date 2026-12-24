"""A slow waltz: vibraphone, soft upright bass, brushes and a low warm pad in F major, plus small door, key, plate, pen and calculator sounds. Everything synthesised here."""
import json,sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,'code');import overlay as O
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;TL=O.TL;D=TL['frames']/30;N=int(D*SR);r=np.random.default_rng(77)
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
# ---------------- music: 3/4 at 96, stretched a hair so that whole bars fill the film and the loop closes
nb=int(round(D/(3*60/96)));bar=D/nb;bt=bar/3;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
def vib(m,v=.6,d=2.6):t=T(d);f=f0(m);tr=1+.16*np.sin(2*np.pi*5.1*t);return (np.sin(2*np.pi*f*t)*np.exp(-t*1.5)+.30*v*np.sin(2*np.pi*f*4*t)*np.exp(-t*6)+.07*np.sin(2*np.pi*f*9.9*t)*np.exp(-t*22))*tr*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.3)*v
def bass(m,d=1.1):t=T(d);f=f0(m);return np.tanh(1.3*(np.sin(2*np.pi*f*t+.5*np.exp(-t*30))+.40*np.sin(4*np.pi*f*t)*np.exp(-t*5)))*np.exp(-t*2.5)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.12)
def pad(ms,d):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.06,.05):f=f0(m+dt);o+=np.sin(2*np.pi*f*t+r.uniform(0,6))+.35*np.sin(4*np.pi*f*t+r.uniform(0,6))+.12*np.sin(6*np.pi*f*t)
    return o/len(ms)*np.sin(np.pi*np.minimum(1,t/d))**.55
def brush(d=.16,lo=2200,hi=9000):t=T(d);return bp(noise(d),lo,hi)*np.minimum(1,t/.02)*np.exp(-t*20)
CH=[(41,(57,60,64,69)),(38,(57,60,65,69)),(46,(58,62,65,69)),(48,(58,62,64,67)),(41,(57,60,64,67)),(45,(55,60,64,69)),(43,(58,62,65,70)),(48,(58,60,64,67))]
MEL=[(72,None,76),(77,None,None),(74,None,77),(76,72,None),(69,None,72),(76,None,None),(74,70,None),(67,None,None)]
b4,b5=O.b4,O.b5
for b in range(nb):
    t0=b*bar;ro,ch=CH[b%8] if b<nb-1 else CH[7];calm=b4-.5<t0<b5-.6
    add(M,pad([ro+12]+list(ch[:3]),bar*1.35),t0-.12,.030,-.1)
    for k,m in enumerate(ch):
        if k<3:add(M,vib(m,.42),t0+bt*(1 if k<2 else 2)+r.normal(0,.006),.060,-.30+.2*k)
    add(M,vib(ch[3],.42),t0+2*bt,.055,.25)
    for k,m in enumerate(MEL[b%8]):
        if m:add(M,vib(m,.7,3.),t0+k*bt+r.normal(0,.006),.105 if not calm else .075,.18)
    if not calm:
        add(M,bass(ro),t0,.21)
        if b%2:add(M,bass(ro+7,.6),t0+2*bt,.10)
        if b>=1:
            for k in(1,2):add(M,brush(),t0+k*bt+.004,.030,-.25+.3*k)
            add(M,brush(.30,1500,6000),t0+r.normal(0,.004),.016,.1);add(M,brush(.06,5000,12000),t0+2.66*bt,.012,.3)
M=verb(M,1.9,.24,240,2)
# ---------------- effects
S=np.zeros((N,2))
def air(d=.55,lo=180,hi=1300,pk=.5):x=noise(d);u=np.linspace(0,1,len(x));e=np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.7);return bp(x,lo,hi)*e
def thud(f=95,d=.3):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*18)+.3*bp(noise(d),500,2600)*np.exp(-t*90)
def ting(f=3000,d=.4):t=T(d);return sum(a*np.sin(2*np.pi*f*q*t+i)*np.exp(-t*(11+5*i)) for i,(q,a) in enumerate(((1,1),(1.47,.7),(2.09,.5),(2.76,.35))))
def click(f=420):t=T(.05);return bp(noise(.05),1800,8000)*np.exp(-t*220)+.6*np.sin(2*np.pi*f*t)*np.exp(-t*130)
def enam(f=640,d=.5):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*15)+.6*np.sin(2*np.pi*f*2.63*t)*np.exp(-t*22)+.4*np.sin(2*np.pi*f*4.1*t)*np.exp(-t*30))*np.minimum(1,t/.001)+.5*bp(noise(d),700,3500)*np.exp(-t*85)      # an enamel plate taps the wood
def latch():x=np.zeros(int(.35*SR));a=click(260);b=click(180);x[:len(a)]+=a*.7;i=int(.085*SR);x[i:i+len(b)]+=b;return x
def pen(d=.8):t=T(d);u=t/d;return bp(noise(d),1500,5200)*np.sin(np.pi*np.minimum(1,u*1.1))**.6*(.75+.25*np.sin(2*np.pi*31*t))
def bell(m,d=1.1):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*8))*np.exp(-t*5)*np.minimum(1,t/.002)
W=O.word;P=lambda t,g=.12,f=640,p=0:add(S,enam(f),t,g,p)
P(.0,.15,560);add(S,ting(2600,.5),.05,.030,.2);add(S,ting(3500,.4),.13,.018,.3);P(O.s_('l1b')-.02,.15,600);add(S,latch(),O.s_('l1b')+.02,.10,-.1)
for i,(s,a,b) in enumerate(O.CUT[1:]):add(S,air(),a-.30,.075,.3 if i%2 else -.3);add(S,latch(),a+.10,.055,-.3 if i%2 else .3)
add(S,thud(82,.4),O.b0+.2,.13,-.1);P(W('l3a','7.21%')-.15,.13);P(W('l3b','6.18%')-.12,.12,720,.1)
for k in range(4):add(S,click(520+30*k),W('l4','$400,000')+.1+k*.13,.075,-.2+.1*k)
P(W('l4','$2,718')-.02,.13);P(W('l4','$2,445')-.02,.12,720,.1)
for i,q in O.KR:add(S,bell(77+[0,2,4,7,9,12,14][i%7]-(5 if i<7 else 0)),q,.022+.0006*i,-.4+.8*(i%7)/6)
P(O.KR[-1][1],.10,600);add(S,latch(),O.b4+.3,.09);add(S,pen(.85),O.s_('l7a')+.45,.060,.25);P(W('l7b','15%')-.35,.12);P(O.s_('l7c')+.05,.11,600);P(W('l7c','twice'),.07,660)
for j in range(3):add(S,bell(81+[0,3,5,8][j]),W('l8a','ask')+.05+j*.32,.034,-.3+.2*j);add(S,ting(3100+200*j,.3),W('l8a','ask')+.05+j*.32,.012)
add(S,click(600),W('l8b','4')-.05,.08);P(W('l8b','$1,200')-.05,.13);P(O.b8+.45,.11,600);P(W('l9','now'),.07,660);add(S,air(.6),D-.55,.05)
rm=bp(noise(D)[:N],60,420)*.0030;wi=O.CUT[2];tt=np.arange(N)/SR;wd=bp(noise(D)[:N],260,900)*.006*np.clip((tt-wi[1]+.3)/.6,0,1)*np.clip((wi[2]+.2-tt)/.6,0,1)*(.7+.3*np.sin(tt*1.7));S+=np.stack([rm+wd,np.roll(rm,777)+np.roll(wd,331)],1);S=verb(S,.7,.16,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths in the longer gaps
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2','l4','l6a','l7a','l8a','l9'):d=.27;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
V=verb(np.stack([v,v],1)*.80,.28,.035,500,5);act=uniform_filter1d(maximum_filter1d((env>.012).astype(float),int(.30*SR)),int(.22*SR));on=env>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean()))
M*=10**((rms(V)-rms(M)-0.5)/20);M*=(1-act*(1-10**(-9.5/20)))[:,None];M*=.92;S*=(1-act*.35)[:,None]
B=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| voice minus everything else',round(rms(V)-rms(B),1));mix=V+B
def limit(x,c=.71):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I,P_=lufs('audio/mix.wav');print('LUFS',I,'true peak',P_);g*=10**((-14-I)/20)
    if abs(I+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
