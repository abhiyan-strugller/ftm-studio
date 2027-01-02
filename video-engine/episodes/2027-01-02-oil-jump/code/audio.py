"""A steel drum band in E minor, about 96 bpm: tuned oil drums (the instrument is made from them), a plucked bass, shaker and a soft kick; it turns to G major for the rule of thumb. Plus the drum that slams down, water, a feather of air, glugging jugs, two coins, number tiles, winter wind, and thick oil on every cut. Everything synthesised here."""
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
nb=int(round(D/(4*60/96)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
def pan_(m,d,v=1.):
    """a steel pan: hammered note, the octave and the twelfth bloom a moment later, a little beating"""
    t=T(d);f=f0(m)*(1+.004*np.exp(-t*30));y=np.sin(2*np.pi*f*t)*np.exp(-t*3.4)+.62*v*np.sin(2*np.pi*2.003*f*t+.4)*np.minimum(1,t/.018)*np.exp(-t*4.6)+.28*v*np.sin(2*np.pi*3.01*f*t+1)*np.minimum(1,t/.010)*np.exp(-t*7.5)+.10*v*np.sin(2*np.pi*4.13*f*t)*np.exp(-t*14);y+=.10*v*bp(r.standard_normal(len(t)),900,4200)*np.exp(-t*130);return y*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.08)*(1+.10*np.sin(2*np.pi*6.1*t+m))
def bass(m,d,v=1.):t=T(d);f=f0(m)*(1+.008*np.exp(-t*45));y=sum(a*np.sin(2*np.pi*f*k*t+.2*k)*np.exp(-t*(2.0+1.6*k)) for k,a in((1,1.),(2,.45),(3,.22),(4,.10)));return np.tanh(1.3*y)*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.05)
def shk(d=.09,v=1.):t=T(d);return bp(noise(d),4200,12000)*np.minimum(1,t/.018)*np.exp(-t*42)*v
def kick(d=.22):t=T(d);return np.sin(2*np.pi*(52*t+48*(1-np.exp(-t*36))/36))*np.exp(-t*15)
# Em7 | Cmaj7 | G | D ; rule of thumb: G | D/F# | Cmaj7 | G
LO=[(28,(64,67,71,74)),(36,(64,67,71,72)),(31,(62,67,71,74)),(38,(62,66,69,74))];HI=[(31,(67,71,74,79)),(30,(66,69,74,78)),(36,(67,71,72,76)),(31,(67,71,74,79))]
PAT=[(0,0),(.75,2),(1.5,1),(2.,3),(2.75,2),(3.5,1)];PT2=[(0,1),(.5,3),(1.5,2),(2.25,0),(3.,3)]
for b in range(nb):
    t0=b*bar;hi=t0+bt>O.cV-.2 and t0<O.cY;thin=O.cW-.3<t0<O.cR or t0>O.cY;ro,ch=(HI if hi else LO)[b%4] if b<nb-1 else LO[0];h=lambda:r.normal(0,.005)
    for st,i in (PAT if b%2==0 else PT2)[:3 if thin else 9]:add(M,pan_(ch[i],bt*1.6,.9),t0+st*bt+h(),.052*r.uniform(.8,1.1),-.35+.24*i)
    if not thin and b%4==3:add(M,pan_(ch[3]+12,bt*1.2,.7),t0+3.5*bt+h(),.026,.45)
    for st,iv,g in(((0,0,1.),(1.5,7,.6),(2.5,0,.8),(3.5,-5 if ro>33 else 5,.55)) if not thin else ((0,0,1.),)):add(M,bass(ro+iv,bt*(1.1 if st==0 else .7)),t0+st*bt+h(),.165*g)
    if not thin and b>=1:
        for q in range(8):add(M,shk(v=1. if q%2 else .6),t0+q*bt/2+h(),.030,.3)
        for st in(0,2,2.75):add(M,kick(),t0+st*bt,.11)
M=verb(M,1.5,.20,280,2)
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
def slam(v=1.):
    """an almost empty steel drum hits concrete: thud, ringing hoops, rattle"""
    d=1.3;t=T(d);y=1.3*np.sin(2*np.pi*(46*t+62*(1-np.exp(-t*30))/30))*np.exp(-t*9);y+=sum(a*np.sin(2*np.pi*f*t+p)*np.exp(-t*k) for f,a,k,p in((143,.55,5,0),(227,.42,6,1),(391,.30,7.5,2),(613,.20,9,.5),(1043,.12,13,1.4),(1720,.07,18,2.2)));y+=.55*bp(noise(d),300,5200)*np.exp(-t*45)+.16*bp(noise(d),1500,7000)*(np.exp(-np.abs(t-.11)*70)+.6*np.exp(-np.abs(t-.19)*70));return y*v
def whoosh(d,lo,hi):t=T(d);return bp(noise(d),lo,hi)*np.sin(np.pi*t/d)**1.7
def splash(d=.7):t=T(d);return bp(noise(d),1400,8500)*np.minimum(1,t/.02)*np.exp(-t*8)*(.6+.4*np.sin(2*np.pi*23*t+np.sin(60*t)))
def glug(k):d=.17;t=T(d);f=r.uniform(230,330)+k*5;return np.sin(2*np.pi*(f*t+f*1.3*t*t))*np.sin(np.pi*t/d)**1.4+.10*bp(noise(d),500,2500)*np.exp(-t*20)
def coin(f=3100,d=.5):t=T(d);return sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*k) for q,a,k in((1,1,11),(1.47,.7,14),(2.09,.5,19),(2.9,.3,26)))+.5*noise(d)*np.exp(-t*420)
def clack():d=.16;t=T(d);return (np.sin(2*np.pi*410*t)+.6*np.sin(2*np.pi*930*t)+.4*np.sin(2*np.pi*1510*t))*np.exp(-t*48)+.8*bp(noise(d),700,6000)*np.exp(-t*110)
def rattle(d):t=T(d);return (bp(noise(d),180,900)*.7+.25*bp(noise(d),1500,4200))*np.abs(np.sin(2*np.pi*10.7*t))**3*(.55+.45*np.sin(2.1*t))*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.3)
def goo(d=.95):t=T(d);u=t/d;return (bp(noise(d),90,620)*1.2+.16*bp(noise(d),900,2600)*(.5+.5*np.sin(2*np.pi*17*t)))*np.sin(np.pi*u)**1.4
def wind(d):t=T(d);x=bp(noise(d),240,820);return x*(.6+.4*np.sin(2*np.pi*.33*t+1))*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
add(S,rattle(.24),.02,.05);add(S,whoosh(.45,300,2400),.18,.07);add(S,slam(),.86,.235);add(S,splash(),.87,.07,.2);add(S,slam(.5),1.10,.10);add(S,whoosh(.35,300,2000),1.98,.04);add(S,slam(.6),2.42,.13);add(S,splash(.5),2.43,.04,-.2)
GL={('B','U'),('E','W')};NM=[c[0] for c in O.CUT]
for i,(s_,a,b) in enumerate(O.CUT[1:]):
    if (NM[i],s_) not in GL:add(S,goo(),a-.42,.120,.2 if i%2 else -.2)
    else:add(S,whoosh(.6,200,1200),a-.3,.018)
for k in range(42):add(S,glug(k%9),O.jt(k)+.10,.030*r.uniform(.7,1.1),-.5+(k%6)*.2)
for a,f in((O.k0,3050),(O.k1,3420)):add(S,coin(f),a,.060,-.15);add(S,coin(f*1.01,.3),a+.12,.022,-.15);add(S,coin(f*.99,.2),a+.19,.012,-.15)
for i in range(4):add(S,clack(),O.tt(i),.075,-.3+.2*i)
add(S,wind(O.cE-O.cD+.4),O.cD-.1,.040);add(S,rattle(O.cR-O.cE),O.cE,.022);add(S,rattle(.6),O.rU-.55,.030);add(S,whoosh(.5,300,2600),O.rU-.05,.075);add(S,whoosh(2.2,250,900),O.rD,.012);add(S,slam(.35),O.rE,.05);add(S,whoosh(1.2,500,2400),O.END-1.3,.010)
for n,rc in enumerate(O.REC[:-1]):
    for l in rc[2]:
        if l[4]>.05 and l[0]=='n':add(S,clack(),l[4]+.03,.030)
rm=bp(noise(D+.1)[:N],60,420)*.0024;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.8,.14,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths between the thoughts
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2','l3a','l4','l5a','l6a','l6b','l7','l8'):d=.26;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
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
