"""Music for a machine: a tight groove at about 100 beats a minute in A minor made of roller ticks, paper flutters, a round bass and glassy mallets. It empties out for the blind spot, tightens for the mix-up and opens to C major at the end. All sounds are synthesised here."""
import sys,os,numpy as np,soundfile as sf,subprocess,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import film as Z
from film import B,E,w_,s_,e_,C0
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D=Z.FR/30;N=int(D*SR);r=np.random.default_rng(2026)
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
env=lambda d,a,b:np.minimum(1,T(d)/a)*np.minimum(1,(d-T(d))/b)
# ---------------- instruments
nb=int(round(D/(4*60/100)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
def bass(m,d=.34,v=1.):t=T(d);p=2*np.pi*f0(m)*t;return np.tanh(1.5*(np.sin(p+1.6*np.exp(-t*16)*np.sin(p))+.25*np.sin(2*p)))*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.05)*np.exp(-t*2.2)*v
def glass(m,d=1.5,v=1.):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t+1.4*np.exp(-t*9)*np.sin(2*np.pi*3.01*f*t))*np.exp(-t*4.2)+.25*np.sin(2*np.pi*4.02*f*t)*np.exp(-t*11))*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.1)*v
def pad(ms,d,cut=1500):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.09,0,.08):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6)
            for k in range(1,8):o+=np.sin(k*ph)/k**1.3
    return bp(o,120,cut)/len(ms)*env(d,d*.3,d*.35)
def kick(d=.30):t=T(d);return np.sin(2*np.pi*(46*t+70*(1-np.exp(-t*38))/38))*np.exp(-t*11)
def tock(f=1500,d=.05):t=T(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*150)+.7*bp(noise(d),1800,7000)*np.exp(-t*210))
def flick(d=.10,lo=1400,hi=9000):t=T(d);return bp(noise(d),lo,hi)*np.minimum(1,t/.012)*np.exp(-t*38)*(1+.5*np.sin(2*np.pi*70*t))
def slap(d=.16):t=T(d);return bp(noise(d),700,5200)*np.exp(-t*30)*(1+.8*(t<.012))
# ---------------- groove
mi=[(33,(57,60,64,69)),(29,(57,60,65,69)),(36,(55,60,64,67)),(31,(55,59,62,67)),(33,(57,60,64,71)),(38,(57,62,65,69)),(29,(57,60,65,72)),(28,(56,59,64,68))]
ma=[(36,(55,60,64,67)),(33,(57,60,64,69)),(29,(57,60,65,69)),(31,(55,59,62,67))]
hush0,hush1=B['S11']-.15,B['S12']-.1;warm=B['S17']-.2;alert0,alert1=B['S13a'],B['S15']
bl=(0,None,12,None,0,0,None,7)
for b in range(nb):
    t0=b*bar;mj=t0+.6>=warm;ro,ch=ma[b%4] if mj else mi[b%8];last=b>=nb-1
    if last:ro,ch=36,(60,64,67,72)
    add(M,pad([c for c in ch[:3]]+([ro+24] if mj else []),bar*1.35,2300 if mj else 1300),t0-.2,.022 if mj else .014)
    for k in range(16):
        t=t0+k*bt/4
        if hush0<t<hush1:continue
        al=alert0<t<alert1;early=t<B['S2']
        if k%2==0 and not last and bl[k//2] is not None:add(M,bass(ro+(bl[k//2] if not al else (0,0,1,0,0,0,1,0)[k//2])),t,.17)
        if k%8==0 or (k==10 and b%2):add(M,kick(),t,.24)
        if k%8==4:add(M,slap(),t,.050,.1)
        add(M,tock(1500 if k%4 else 1900),t+r.normal(0,.002),(.030,.012,.020,.012)[k%4],-.35 if k%2 else .35)
        if k%4==2:add(M,flick(),t,.020,.25)
        if not early and k in((0,3,6,10,13) if b%2==0 else (2,5,8,11,14)):q={0:0,3:2,6:1,10:3,13:2,2:1,5:3,8:2,11:0,14:1}[k];add(M,glass(ch[q]+12),t,.030 if not mj else .036,-.4+.2*q)
    if alert0<t0<alert1:add(M,pad((ro+12,ro+13),bar*1.2,900),t0-.1,.012)
add(M,pad((33,40,45),hush1-hush0+1.2,500),hush0-.3,.055)
for k in range(5):add(M,tock(900,.08),hush0+.45+k*bt*1.5,.05,(-.4,.4)[k%2])
M=verb(M,1.7,.20,260,2)
# ---------------- effects
S=np.zeros((N,2))
def hitm(f=140,d=.9,br=.5):
    t=T(d);o=np.sin(2*np.pi*f*.5*t)*np.exp(-t*12)
    for k,(q,a,dc) in enumerate(((1,.8,9),(2.76,.5,12),(5.4,.35,16),(8.9,.2,24),(12.1,.12,32))):o+=br*a*np.sin(2*np.pi*f*q*t+k)*np.exp(-t*dc)
    return o+.5*bp(noise(d),300,3200)*np.exp(-t*70)
def thud(d=1.,f=44):t=T(d);return np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*22))/22))*np.exp(-t*5)+.4*bp(noise(d),40,260)*np.exp(-t*10)
def swish(d=.4,lo=300,hi=3000):t=T(d);return bp(noise(d),lo,hi)*np.sin(np.pi*t/d)**2
def beep(f,d=.09):t=T(d);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.03)
def servo(d,a=180,b=420):t=T(d);u=t/d;f=a+(b-a)*np.sin(np.pi*u);p=2*np.pi*np.cumsum(f)/SR;return bp(np.tanh(2*np.sin(p))+.5*np.sin(2.01*p)+.3*noise(d),200,3400)*env(d,.06,.1)
def buzz(d=.32,f=150):t=T(d);return bp(np.sign(np.sin(2*np.pi*f*t))+np.sign(np.sin(2*np.pi*f*1.5*t)),120,1800)*env(d,.01,.05)
def flutter(d=.22,rate=60):t=T(d);return bp(noise(d),900,8000)*(.55+.45*np.sign(np.sin(2*np.pi*rate*t)))*env(d,.02,.12)
def shimmer(d=1.2,b=1046):t=T(d);return sum(np.sin(2*np.pi*b*q*t+k)*np.exp(-t*(3+k*.7))*np.minimum(1,np.maximum(0,t-k*.05)/.01) for k,q in enumerate((1,1.25,1.5,2,2.5,3)))/6
for a in list(B.values())[1:]:add(S,swish(.38,350,3200),a-.20,.055)
a,b=Z.DO;add(S,buzz(.16,220),.0,.05);add(S,hitm(92,1.3,.4),.06,.20);add(S,bp(noise(1.2),40,420)*env(1.2,.08,.4),a,.34);add(S,servo(1.1,90,170),a,.05);add(S,thud(1.2,42),b-.05,.30);add(S,hitm(120,1.),b-.05,.10);add(S,shimmer(1.4),w_('l1a','$160,000')-.05,.040)
for k in range(4):add(S,bp(noise(.5),150,1800)*env(.5,.05,.2),.5+.1*k,.05,-.3+.2*k)
a,b=Z.SC;t=T(b-a);add(S,np.sin(2*np.pi*np.cumsum(500+900*t/(b-a))/SR)*env(b-a,.1,.2),a,.022);add(S,beep(990,.12),a+.55,.045,-.3);add(S,beep(990,.12),a+1.05,.045,.3)
a=w_('l2',"let's")-.3;add(S,hitm(160,.5,.4),a,.11);add(S,servo(1.3,70,150),a,.05);add(S,swish(1.2,200,1500),a,.06);add(S,shimmer(1.2,784),a+.8,.022)
add(S,tock(700,.09),Z.KEY,.16);add(S,beep(1175,.10),Z.KEY+.04,.045);add(S,beep(1568,.14),w_('l3','five')-.05,.035)
for k in range(4):add(S,tock(1100,.06),B['S4']+.2+.45*k,.05)
add(S,hitm(240,.6,.4),w_('l4','just')-.05,.07);add(S,shimmer(1.,880),w_('l4','one')-.1,.026)
T5=Z.lt('S5');t=B['S5'];o=w_('l5','grab')-.30
for k in range(-1,3):
    x=o+k*T5
    if B['S5']-.2<x<E['S5']-.4:add(S,servo(T5*.8,60,130),x+.15,.035);add(S,flutter(.5,44),x+T5*.30,.085);add(S,swish(.5,900,7000),x+T5*.34,.05)
t=T(.9);add(S,bp(noise(.9),1500,8000)*(np.sin(2*np.pi*38*t*(1+t))>.2)*env(.9,.1,.3),w_('l6a','stick')-.25,.050);add(S,buzz(.14,330),w_('l6a','together')+.05,.020)
T6=Z.lt('S6b');x=w_('l6b','squeezed')+.15-2*T6
while x<E['S6b']-.2:
    if x>B['S6b']-.1:add(S,swish(.55,700,5200),x-.27,.060);add(S,tock(420,.10),x-.30,.13);add(S,beep(1320,.05),x-.20,.028,.4);add(S,tock(360,.10),x+.32,.08)
    x+=T6
add(S,servo(Z.CL[1]-Z.CL[0],140,260),Z.CL[0],.040);add(S,hitm(520,.9,.5),Z.CL[1]-.03,.15);add(S,shimmer(1.4,1318),Z.CL[1]+.02,.026)
for k in range(3):add(S,buzz(.20,150),s_('l8')+.02+k*.30,.045)
add(S,servo(.5,120,300),Z.FT[0],.06);add(S,hitm(180,.5,.5),Z.FT[1]-.03,.13);add(S,flutter(.6,36),w_('l8','drop')-.1,.12);add(S,thud(.5,80),w_('l8','box')+.05,.20);add(S,hitm(130,.7,.4),w_('l8','box')+.05,.08);add(S,flutter(.7,50),w_('l8','never')-.1,.035,.3)
for k in range(5):x=C0+.6*k;add(S,beep((784,880,988,1047,1319)[k],.13),x-.02,.060);add(S,flutter(.24,64),x-.12,.115,(-.25,.25)[k%2]);add(S,tock(800,.06),x,.08)
add(S,servo(2.2,50,120),B['S9'],.030);add(S,flutter(.9,26),B['S9']+.7,.04)
a=w_('l10','shutter')-.12;add(S,servo(.7,160,380),a,.065);add(S,hitm(210,.6,.5),a+.75,.12);x=w_('l10','opens')+.1;add(S,flutter(.75,48),x,.12);add(S,shimmer(1.6,1046),w_('l10','$100')-.02,.050)
add(S,swish(1.8,120,700),B['S11'],.05);add(S,hitm(66,2.0,.3),w_('l11','never')-.03,.16)
a=w_('l12','filled')+.45;add(S,swish(1.2,250,1800),a-1.4,.05);add(S,thud(.8,58),a-.12,.30);add(S,hitm(170,.7,.4),a-.12,.10)
a=w_('l13','where')+.30;add(S,swish(1.1,250,1800),a-1.2,.05);add(S,thud(.8,52),a-.10,.32);add(S,hitm(150,.7,.4),a-.10,.10);add(S,buzz(.3,110),w_('l13','tens'),.045);add(S,buzz(.3,110),w_('l13','tens')+.4,.035)
for k,x in enumerate(Z.SP):add(S,flutter(.40,52),x+.12,.13,-.3+.08*k);add(S,tock(600,.07),x+.55,.05)
for k in range(9):
    x=B['S14']+62.2-(Z.SP[8-k]+.85);q=flutter(.40,52)[::-1]
    if x<E['S14']-.3:add(S,q,x,.11,.3-.1*k)
add(S,swish(1.6,200,2600)[::-1],B['S14']+.2,.05);add(S,hitm(98,1.0,.5),w_('l14b','sued')-.03,.15);add(S,thud(.8,50),w_('l14b','sued')-.03,.16)
for k in range(6):add(S,tock(900+60*k,.06),B['S15']+.35+k*.17,.060,(-.3,.3)[k%2])
add(S,shimmer(1.2,988),w_('l15','$360')-.02,.032)
for k,x in enumerate(Z.FL):add(S,swish(.5,600,5200),x+.08,.09,(-.4,.4,-.4)[k]);add(S,tock(420-40*k,.12),x+.76,.15,(-.4,.4,-.4)[k])
add(S,buzz(.35,98),w_('l15','$120')+.35,.030)
d=E['S16']-B['S16'];t=T(d);add(S,(np.sin(2*np.pi*220*t)+.5*np.sin(2*np.pi*331*t)*(.6+.4*np.sin(2*np.pi*3*t)))*env(d,.3,.3),B['S16'],.018)
for k in range(4):add(S,sum(beep(f,.06)*q for f,q in((1480,1),(1976,.6))),B['S16']+.45+k*1.067,.030,.3);add(S,flutter(.4,30),B['S16']+.3+k*1.067,.05)
for k in range(3):add(S,beep(784,.07),B['S9b']+.35+k*.97,.038);add(S,flutter(.3,40),B['S9b']+.25+k*.97,.06)
for k in range(5):add(S,flick(.16),B['S17']+.12+.09*k,.13,-.3+.15*k)
add(S,shimmer(1.6,784),w_('l17','right')-.02,.030);add(S,beep(660,.14),w_('l17','call')-.05,.032);add(S,beep(880,.2),w_('l17','call')+.12,.032)
for k in range(12):add(S,tock(1700,.04),w_('l17',"there's")-.05+k*.1,.028 if k%2 else .045)
for k in range(16):x=B['S18']+.5+k*.27;add(S,beep(float(r.choice((1175,1397,1568,1760,2093))),.045),x,.017,float(r.uniform(-.6,.6))) if x<D-.4 else None
add(S,shimmer(2.2,1046),w_('l18','tiny')-.05,.050);add(S,hitm(131,1.5,.3),w_('l18','card')+.25,.10)
rm_=bp(noise(D)[:N],50,300)*.0045;S+=np.stack([rm_,np.roll(rm_,900)],1);S=verb(S,1.1,.18,220,3)
# ---------------- voice, balance, loudness
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,65,None);v=v+.12*bp(v,2800,7500)+.10*bp(v,110,240)
en=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(en[en>.01],80);g=np.where(en>.004,np.minimum(1.6,(ref/np.maximum(en,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
V=verb(np.stack([v,v],1)*.80,.35,.030,500,5);act=uniform_filter1d(maximum_filter1d((en>.012).astype(float),int(.30*SR)),int(.22*SR));on=en>.02;rms=lambda x:20*np.log10(np.sqrt((x[on]**2).mean())+1e-9)
M*=10**((rms(V)-rms(M)-2.0)/20);M*=(1-act*(1-10**(-9.0/20)))[:,None];S*=(1-act*.45)[:,None];fo=np.minimum(1,(D-np.arange(N)/SR)/.6)[:,None];M*=fo;S*=fo
Q=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| effects',round(rms(V)-rms(S),1),'| voice minus everything else',round(rms(V)-rms(Q),1));mix=V+Q
def limit(x,c=.70):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I_,P_=lufs('audio/mix.wav');print('LUFS',I_,'true peak',P_);g*=10**((-14-I_)/20)
    if abs(I_+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
lv=lambda X:[(int(k*5),round(20*np.log10(np.sqrt((X[int(k*5*SR):int((k*5+5)*SR)]**2).mean())+1e-9),1)) for k in range(int(D/5))];print('music per 5s',lv(M));print('sfx per 5s',lv(S))
