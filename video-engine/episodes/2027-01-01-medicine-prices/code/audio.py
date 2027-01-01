"""A soft electric piano, a round bass and a shaker that is a bottle of pills, about 96 bpm, F major, with a minor turn for the two limits that go up. Plus the puff, ticking counter wheels, a label printer, the plastic bottle rolling by on every cut, coins, a pencil, winter air. Everything synthesised here."""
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
def ep(m,d,v=1.):
    """tine piano: a sine with a bell-like modulator that fades, slow tremolo"""
    t=T(d);f=f0(m);md=(1.5*v*np.exp(-t*5.5)+.16)*np.sin(2*np.pi*f*t)+.34*v*np.exp(-t*16)*np.sin(2*np.pi*f*14*t) ;y=np.sin(2*np.pi*f*t+md)*np.exp(-t*(1.3+.006*m))+.22*np.sin(2*np.pi*2*f*t)*np.exp(-t*3.2);return y*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.12)*(1+.10*np.sin(2*np.pi*4.6*t))
def bass(m,d):t=T(d);f=f0(m);return np.tanh(1.3*(np.sin(2*np.pi*f*t)+.28*np.sin(4*np.pi*f*t)*np.exp(-t*5)))*np.exp(-t*1.5)*np.minimum(1,t/.010)*np.minimum(1,(d-t)/.07)
def pills(d=.11,n=9,seed=None,lo=1500,hi=6500):
    """tablets against thin plastic"""
    q=np.random.default_rng(seed if seed is not None else r.integers(1<<30));y=np.zeros(int((d+.06)*SR))
    for _ in range(n):t0=q.beta(1.5,2.2)*d;tt=T(.05);f=q.uniform(lo,hi);x=np.sin(2*np.pi*f*tt+q.uniform(0,6))*np.exp(-tt*q.uniform(140,380))+.5*q.standard_normal(len(tt))*np.exp(-tt*420);i=int(t0*SR);y[i:i+len(x)][:]+=x[:len(y)-i]*q.uniform(.25,1)
    return bp(y,900,9000)
def kick(d=.24):t=T(d);return np.sin(2*np.pi*(50*t+40*(1-np.exp(-t*34))/34))*np.exp(-t*13)
def snapb(d=.10):t=T(d);return bp(noise(d),1200,5200)*np.exp(-t*60)*np.minimum(1,t/.002)
# F maj9 | Dm9 | Bbmaj9 | C9sus ; the minor turn: Dm9 | Gm9 | Bbmaj7 | A7
CH=[(41,(57,60,64,67)),(38,(53,57,60,64)),(46-12,(58,62,65,69)),(36,(58,62,65,67))];MI=[(38,(53,57,60,64)),(43,(58,62,65,69)),(34,(58,62,65,70)),(33,(55,61,64,67))]
MEL={0:(72,76),1:(74,77),2:(77,74),3:(76,72)}
for b in range(nb):
    t0=b*bar;low=O.cE-.3<t0+bt<O.cL-.2;quiet=t0>O.cY-.6;ro,ch=(MI if low else CH)[b%4] if b<nb-1 else CH[0];h=lambda:r.normal(0,.005)
    for q,(st,ln) in enumerate(((0,1.6),(1.5,1.1),(2.5,1.5))):
        if quiet and q==1:continue
        for k,m in enumerate(ch):add(M,ep(m,ln*bt*1.35,.55+.12*(q==0)),t0+st*bt+k*.012+h(),.040*(1. if q==0 else .72),-.35+.22*k)
    if b%2==1 or not low:
        for k,m in enumerate(MEL[b%4]):add(M,ep(m-(2 if low else 0) if not low else ch[2+k%2]+12,1.1,.8),t0+(3+.5*k)*bt+h(),.030,.3-.5*k)
    add(M,bass(ro,bt*1.4),t0+h(),.135)
    if b>=1:add(M,bass(ro+(12 if not low else 7),bt*.6),t0+1.75*bt,.060);add(M,bass(ro,bt*1.1),t0+2.5*bt+h(),.105)
    if b>=1 and not quiet:
        add(M,kick(),t0,.15);add(M,kick(),t0+2.5*bt,.11)
        for q in(1,3):add(M,snapb(),t0+q*bt+h(),.042,.15)
        for q in range(8):add(M,pills(.05,5),t0+q*bt/2+h(),.014*(1.5 if q%2 else .8),-.32)
M=verb(M,1.7,.20,280,2)
S=np.zeros((N,2))
def click(f=2400,d=.03):t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.63*t))*np.exp(-t*240)+.5*noise(d)*np.exp(-t*500)
def ting(f,d=.8):t=T(d);return sum(a*np.sin(2*np.pi*f*k*t+p)*np.exp(-t*q) for k,a,q,p in((1,1,5,0),(2.756,.5,9,1),(5.404,.28,15,2)))*np.minimum(1,t/.0008)
def spray(d=1.15):t=T(d);e=np.minimum(1,t/.012)*(np.exp(-t*3.6)+.25*np.exp(-t*1.6));return (bp(noise(d),2200,9500)*.9+bp(noise(d),500,2000)*.45)*e*np.minimum(1,(d-t)/.2)
def printer(d):t=T(d);return (bp(noise(d),1400,5200)*(.35+.65*(np.sin(2*np.pi*58*t)>0))+.22*np.sin(2*np.pi*410*t)*(np.sin(2*np.pi*58*t)>0))*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.02)
def roll(d=.60):
    t=T(d);u=t/d;y=bp(noise(d),260,1500)*np.sin(np.pi*u)**2.2;return y+.55*np.pad(pills(d*.72,34,None,1300,5200),(int(.08*SR),SR))[:len(t)]*np.sin(np.pi*u)**1.2
def knock(f=190,d=.25):t=T(d);return np.sin(2*np.pi*(f*t+20*(1-np.exp(-t*50))/50))*np.exp(-t*26)+.25*bp(noise(d),300,2000)*np.exp(-t*90)
def wind(d):t=T(d);x=bp(noise(d),260,850);return x*(.6+.4*np.sin(2*np.pi*.33*t+1))*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.6)
def scratch(d=.28):t=T(d);return bp(noise(d),2200,7000)*(.5+.5*np.sin(2*np.pi*13*t))*np.sin(np.pi*t/d)
W=O.word
add(S,click(900,.05),.07,.10,-.1);add(S,spray(),.12,.20,-.25)
for i,(s,a,b) in enumerate(O.CUT[1:]):add(S,roll(),a-.31,.085,.25 if i%2 else -.25)
for t0,t1,bd,L in O.REC[:-1]:
    for l in L:
        st=O.start(l)
        if l[0]=='r':
            tt=l[6];dur=.85 if t0==0 else .75
            for k in range(26):u=(k+.5)/26;add(S,click(1700+500*(l[7]>0)*u+300*(k%3)),tt+dur*(.5-.5*np.cos(np.pi*u)),.024*(.6+.8*np.sin(np.pi*u)),-.2+.4*u)
            add(S,ting(1320 if l[7]<0 else 740,1.0),tt+dur,.030)
        elif l[0]=='s' and l[7]<1e6:add(S,printer(.30),l[7],.012)
        elif l[0] in 'tn' and st>.05:add(S,printer(.24),st,.011)
        if l[0]=='n' and len(l)>5:add(S,scratch(),l[5],.040)
add(S,pills(.42,26),O.cB+.15,.050);add(S,click(1500,.05),O.cC+.18,.05);add(S,ting(2900,.5),O.cD+.28,.016,-.3);add(S,ting(3350,.45),O.cD+.44,.012,.2);add(S,ting(2650,.4),W('l3','fixed'),.012)
for k in range(3):add(S,click(1300+200*k,.05),O.cE+.22+.16*k,.040,-.3+.3*k)
add(S,pills(.85,60),O.cF+.10,.055);add(S,knock(150,.2),O.cF+.10,.07);add(S,pills(.30,14),O.cL+.15,.030);add(S,click(700,.06),O.cG+.20,.10);add(S,pills(.12,5),O.cG+.24,.04)
add(S,scratch(.35),O.cH+.35,.035,.2);add(S,scratch(.25),W('l7','is'),.028,.2);add(S,scratch(.25),W('l7',"what's"),.028,.2);add(S,wind(O.cY-O.cI+.5),O.cI-.2,.045)
rm=bp(noise(D+.1)[:N],60,420)*.0024;S+=np.stack([rm,np.roll(rm,777)],1);S=verb(S,.7,.12,350,3)
# ---------------- voice: light clean-up only, plus quiet breaths between the thoughts
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,70,None);v=v+.10*bp(v,2800,7000)+.08*bp(v,120,260)
env=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(env[env>.01],80);g=np.where(env>.004,np.minimum(1,(ref/np.maximum(env,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
for l in('l2a','l3','l4a','l5a','l6','l7','l8','l9'):d=.26;t=T(d);x=bp(noise(d),700,4200)*np.sin(np.pi*t/d)**1.6*(.7+.3*t/d);i=int((O.s_(l)-d-.03)*SR);v[i:i+len(x)]+=x*.012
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
