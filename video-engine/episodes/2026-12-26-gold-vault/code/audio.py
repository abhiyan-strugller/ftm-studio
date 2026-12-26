"""Vault music: plucked strings (string model), a low bowed drone and a soft pulse in D minor that opens to D major at the kitchen table. Heavy steel, lift, clocks, bolts, trolley, note counter. All synthesised here."""
import sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import overlay as O
from overlay import Z,B,w_,s_,e_
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D=O.FR/30;N=int(D*SR);r=np.random.default_rng(1924)
def bp(x,lo,hi,o=2):
    s=butter(o,[lo,hi],'band',fs=SR,output='sos') if lo and hi else butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos');return sosfilt(s,x,axis=0)
T=lambda d:np.arange(int(d*SR))/SR
noise=lambda d:r.standard_normal(int(d*SR))
def add(Q,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(Q)-i)]
    if len(x):a=(pan+1)*np.pi/4;Q[i:i+len(x),0]+=x*g*np.cos(a)*1.414;Q[i:i+len(x),1]+=x*g*np.sin(a)*1.414
def verb(x,d=1.6,wet=.25,hp=250,seed=1,lp=5200):
    q=np.random.default_rng(seed);t=T(d);ir=q.standard_normal((len(t),2))*np.exp(-t*5/d)[:,None];ir=bp(ir,hp,lp);ir/=np.sqrt((ir**2).sum(0));return x+wet*np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in(0,1)],1)
f0=lambda m:440*2**((m-69)/12)
# ---------------- music
nb=int(round(D/(4*60/88)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1));turn=int(round(B[13]/bar))
def pluck(m,v=.6,d=2.2,br=.45):
    P=SR/f0(m);p=int(P-.5);n=int(d*SR);x=np.zeros(n);e=bp(r.uniform(-1,1,p),None,900+5200*v);x[:p]=e/np.abs(e).max();y=lfilter([1],np.r_[1,np.zeros(p-1),-.997*(1-br*.5),-.997*br*.5],x);t=T(d)[:n];return y*np.minimum(1,(d-t)/.2)*v
def drone(ms,d,cut=700):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.06,.0,.07):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6)
            for k in range(1,7):o+=np.sin(k*ph)/k**1.15
    return bp(o,None,cut)/len(ms)*np.minimum(1,t/(d*.3))*np.minimum(1,(d-t)/(d*.3))
def pulse(m,d=.42):t=T(d);return np.tanh(1.6*np.sin(2*np.pi*f0(m)*t+1.2*np.exp(-t*30)))*np.exp(-t*7)*np.minimum(1,t/.006)
def shaker(d=.07):t=T(d);return bp(noise(d),5000,11000)*np.minimum(1,t/.02)*np.exp(-t*50)
def boom(d=1.6):t=T(d);return np.sin(2*np.pi*(38*t+30*(1-np.exp(-t*16))/16))*np.exp(-t*3.0)
mi=[(38,(62,65,69,74)),(34,(58,62,65,70)),(41,(60,65,69,72)),(36,(60,64,67,72)),(38,(62,65,69,76)),(43,(58,62,67,70)),(45,(61,64,69,73)),(45,(61,64,67,73))]
ma=[(38,(62,66,69,74)),(43,(59,62,67,71)),(40,(59,64,67,71)),(45,(61,64,69,73))]
pat=(0,2,1,3,2,1,3,2)
for b in range(nb):
    t0=b*bar;maj=b>=turn;ro,ch=ma[(b-turn)%4] if maj else mi[b%8];last=b>=nb-2;calm=B[7]-1<t0<B[9]-.8
    if last:ro,ch=(45,(61,64,69,73)) if b==nb-2 else (38,(62,66,69,74))
    add(M,drone((ro,ro+7,ro+12),bar*1.4,1100 if maj else 620),t0-.25,.026)
    if maj:add(M,drone(ch[:3],bar*1.35,1900),t0-.2,.016)
    for k in range(8):
        if calm and k%4:continue
        add(M,pluck(ch[pat[k]]+(0 if k%8 else 0),.50+.18*(k%4==0)+r.uniform(-.05,.05)),t0+k*bt/2+r.normal(0,.004),.120,-.35+.1*k)
    if b>0 and not calm:
        for k in range(8):add(M,pulse(ro if k%8!=6 else ro+7),t0+k*bt/2,.055 if k%2 else .085)
        for k in range(16):add(M,shaker(),t0+k*bt/4,.010 if k%4 else .018,.4)
    if b%4==0:add(M,boom(),t0,.13)
    if b in(4,8,12,16,20,24) and not calm:add(M,pluck(ch[3]+12,.7,3.),t0+bt*3.5,.10,.3)
M=verb(M,2.4,.30,220,2)
# ---------------- effects
S=np.zeros((N,2))
def env(d,a,b):t=T(d);return np.minimum(1,t/a)*np.minimum(1,(d-t)/b)
def steelhit(f=140,d=.9,br=.5):
    t=T(d);o=np.sin(2*np.pi*f*.5*t)*np.exp(-t*12)
    for k,(q,a,dc) in enumerate(((1,.8,9),(2.76,.5,12),(5.4,.35,16),(8.9,.2,24),(12.1,.12,32))):o+=br*a*np.sin(2*np.pi*f*q*t+k)*np.exp(-t*dc)
    return o+.5*bp(noise(d),300,3200)*np.exp(-t*70)
def thud(d=1.1,f=44):t=T(d);return np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*22))/22))*np.exp(-t*5)+.4*bp(noise(d),40,240)*np.exp(-t*9)
def roll(d,lo=50,hi=420,rate=9):t=T(d);x=bp(noise(d),lo,hi);return x*(.7+.3*np.sin(2*np.pi*rate*t+2*np.sin(2*np.pi*rate*.37*t)))*env(d,.25,.3)
def groan(d,f=62):t=T(d);p=2*np.pi*np.cumsum(f+10*np.sin(2*np.pi*.7*t)+4*np.sin(2*np.pi*5.3*t))/SR;return bp(np.tanh(3*np.sin(p))+.5*np.sin(2.02*p),60,900)*env(d,.35,.35)
def tick(f=2100,d=.05,g=1.):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*160)+.6*bp(noise(d),2500,9000)*np.exp(-t*240))*g
def swish(d=.4,lo=300,hi=3000):t=T(d);return bp(noise(d),lo,hi)*np.sin(np.pi*t/d)**2
def beep(f,d=.08):t=T(d);return np.sin(2*np.pi*f*t)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.02)
def shimmer(d=1.4):t=T(d);return sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*(2.5+k*.6))*np.minimum(1,np.maximum(0,t-k*.05)/.02) for k,f in enumerate((1174,1480,1760,2349,2960,3520)))/6
def paper(d=.09):t=T(d);return bp(noise(d),1800,9000)*np.minimum(1,t/.004)*np.exp(-t*55)
add(S,thud(1.4,40),.02,.26);add(S,steelhit(96,1.4,.35),.05,.09);add(S,roll(2.8,45,380,7),.08,.42);add(S,groan(2.3,58),.2,.030);add(S,steelhit(120,1.),2.75,.07);add(S,shimmer(),w_('l1','gold')-.05,.030)
for a in B[1:-1]:add(S,swish(.46,250,2400),a-.24,.075,0)
q=s_('l3a')+.10;add(S,swish(1.0,200,1200),q-1.0,.05);add(S,steelhit(190,1.0,.45),q,.17);add(S,thud(.5,70),q,.14)
for k in range(9):add(S,beep(900+40*k,.045),w_('l3a','weighs')+.08+k*.09,.016,.1)
add(S,shimmer(1.8),B[2]+.7,.026,-.2);add(S,shimmer(1.6),w_('l3b','million')-.05,.022,.2)
ta,tb=s_('l4')+.5,e_('l4')-.1;d=tb-ta;t=T(d);p=2*np.pi*np.cumsum(118-46*Z.np.clip(t/d,0,1))/SR;add(S,(np.sin(p)+.4*np.sin(2*p)+.25*np.sin(3.01*p))*env(d,.5,.4)+.8*bp(noise(d),80,500)*env(d,.5,.4),ta,.030);add(S,steelhit(110,.9,.4),tb,.11);add(S,thud(.8,48),tb,.12)
for z_ in range(1,6):add(S,tick(1300,.05),ta+d*z_/6,.035,.3)
wv=T(2.2);add(S,bp(noise(2.2),300,1600)*np.sin(np.pi*wv/2.2)**2*(.6+.4*np.sin(2*np.pi*1.4*wv)),w_('l4','sea')-.9,.040,-.5)
add(S,groan(3.2,48),B[5]+.2,.022);a,b_=Z.QT;add(S,roll(b_-a+.3,38,330,5),a-.05,.52);add(S,groan(b_-a+.1,52),a,.048);add(S,thud(1.3,40),b_-.02,.26);add(S,steelhit(84,1.2,.4),b_-.02,.08)
a,b_=Z.DT;h=T(b_-a+.25);add(S,bp(noise(b_-a+.25),1500,7000)*np.minimum(1,h/.3)*np.clip((b_-a+.12-h)/.25,0,1),a,.030);add(S,groan(b_-a+.1,44),a,.040);add(S,thud(1.8,36),b_,.34);add(S,steelhit(70,1.4,.3),b_,.07)
for k in range(int((B[9]-B[8])*4)):add(S,tick(2300 if k%2 else 1900,.05),B[8]+.05+k*.25,.055,(-.3,.3)[k%2])
for i in range(3):add(S,roll(.45,120,900,20),Z.BT[0]+i*.07,.05);add(S,steelhit(150+22*i,.7,.5),Z.BT[1]+i*.07,.13,-.2+.2*i)
d=B[10]-B[9]+.2;ct=T(d);add(S,bp(noise(d),140,1100)*(.5+.5*(np.sin(2*np.pi*6.1*ct)>.55))*env(d,.15,.5),B[9]-.1,.050)
for k in range(7):add(S,steelhit(420,.18,.25),B[9]+.25+k*.52,.022,.2)
for i in(0,1):
    for k in range(12):add(S,tick(2700-300*i,.03),B[10]+.02+i*.5+k*.085,.038,-.2+.4*i)
bz=T(1.0);add(S,np.sign(np.sin(2*np.pi*120*bz))*np.exp(-bz*3)*(np.sin(2*np.pi*17*bz)>-.2),w_('l9b','light')-.08,.012);add(S,tick(3300,.06),w_('l9b','light')-.1,.05)
a,b_=Z.MT;add(S,steelhit(260,.5,.35),a-.55,.06,-.4);add(S,swish(b_-a,180,1300),a,.075);add(S,steelhit(190,.9,.45),b_+.22,.15,.1);add(S,thud(.5,64),b_+.22,.14);add(S,shimmer(1.2),b_+.28,.022)
a,b_=Z.OUT;add(S,roll(b_-a+.2,120,900,12),a,.13,.3);add(S,swish(.6),b_-.6,.05,.6)
for i in range(5):add(S,swish(.5,250,1800),Z.SH-.35+i*.1,.038,-.5);add(S,thud(.3,90),Z.SH+.62+i*.1,.045,-.2+.1*i)
for k in range(int((D-B[14])*8)):add(S,paper(),B[14]+.05+k*.125,.050 if k%4 else .085,(-.2,.2)[k%2])
for k in range(8):
    x=w_('l14','watch')+k*.5
    if x<D-.1:add(S,beep(1320,.05),x,.022,.2)
d=D-B[14];mt=T(d);add(S,(np.sin(2*np.pi*140*mt)+.4*np.sin(2*np.pi*281*mt))*env(d,.3,.5),B[14],.014)
rm=bp(noise(D)[:N],45,260)*.0050;S+=np.stack([rm,np.roll(rm,900)],1);S=verb(S,1.5,.24,200,3)
# ---------------- voice
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,65,None);v=v+.12*bp(v,2800,7500)+.10*bp(v,110,240)
en=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(en[en>.01],80);g=np.where(en>.004,np.minimum(1.6,(ref/np.maximum(en,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
V=verb(np.stack([v,v],1)*.80,.35,.030,500,5);act=uniform_filter1d(maximum_filter1d((en>.012).astype(float),int(.30*SR)),int(.22*SR));on=en>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean())+1e-9)
M*=10**((rms(V)-rms(M)-2.0)/20);M*=(1-act*(1-10**(-9.0/20)))[:,None];S*=(1-act*.30)[:,None];fo=np.minimum(1,(D-np.arange(N)/SR)/.6)[:,None];M*=fo;S*=fo
Q=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| effects',round(rms(V)-rms(S),1),'| voice minus everything else',round(rms(V)-rms(Q),1));mix=V+Q
def limit(x,c=.70):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I_,P_=lufs('audio/mix.wav');print('LUFS',I_,'true peak',P_);g*=10**((-14-I_)/20)
    if abs(I_+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
st=[(round(k*5,0),round(20*np.log10(np.sqrt((S[int(k*5*SR):int((k*5+5)*SR)]**2).mean())+1e-9),1)) for k in range(15)];print('sfx rms per 5s',st)
