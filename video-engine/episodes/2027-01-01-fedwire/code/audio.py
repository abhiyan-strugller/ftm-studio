"""Music and sound for 'two numbers, one shaft'. A clockwork in E minor and G: its smallest step is one eleventh of a second, the pace of the payments. Wooden mallets, a plucked bass, low brass, ticks. Two silences. Everything is synthesised here."""
import sys,os,re,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import film as Z
from film import B,E,w_,s_,e_,sm
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D=Z.FR/30;N=int(D*SR);r=np.random.default_rng(1101);TT=np.arange(N)/SR
def bp(x,lo,hi,o=2):s=butter(o,[lo,hi],'band',fs=SR,output='sos') if lo and hi else butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos');return sosfilt(s,x,axis=0)
T=lambda d:np.arange(int(d*SR))/SR
noise=lambda d:r.standard_normal(int(d*SR))
f0=lambda m:440*2**((m-69)/12)
def add(Q,x,t,g=1,pan=0.):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,len(Q)-i)]
    if len(x):a=(pan+1)*np.pi/4;Q[i:i+len(x),0]+=x*g*np.cos(a)*1.414;Q[i:i+len(x),1]+=x*g*np.sin(a)*1.414
def verb(x,d=1.6,wet=.25,hp=250,seed=1,lp=5200):
    q=np.random.default_rng(seed);t=T(d);ir=q.standard_normal((len(t),2))*np.exp(-t*5.2/d)[:,None];ir=bp(ir,hp,lp);ir/=np.sqrt((ir**2).sum(0));return x+wet*np.stack([fftconvolve(x[:,k],ir[:,k])[:len(x)] for k in(0,1)],1)
env=lambda d,a,b:np.minimum(1,T(d)/a)*np.minimum(1,(d-T(d))/b)
# ---------------- instruments
def mallet(m,v=1.,d=1.1):
    """wooden bar with a tuned fourth partial"""
    t=T(d);f=f0(m);o=np.sin(2*np.pi*f*t)*np.exp(-t*(5.5+f/260))+.30*np.sin(2*np.pi*3.98*f*t)*np.exp(-t*(17+f/120))+.07*np.sin(2*np.pi*9.9*f*t)*np.exp(-t*46);h=bp(noise(.03),300,2600)*np.exp(-T(.03)*190)*.22;o[:len(h)]+=h;return o*np.minimum(1,t/.0025)*np.minimum(1,(d-t)/.1)*v
def pluck(m,d=.8,v=1.):
    t=T(d);f=f0(m);o=sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(2.6+1.7*k))/k**1.25 for k in range(1,8));return np.tanh(1.1*o)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.08)*v
def horn(ms,d,cut=900):
    """low brass: many slightly different saw waves that open slowly"""
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.06,.0,.07):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6)
            for k in range(1,10):o+=np.sin(k*ph)/k*np.exp(-((k-1)/(2.2+5*np.sin(np.pi*np.minimum(1,t/d))))**2)
    return bp(o,60,cut)/len(ms)*env(d,d*.28,d*.38)
def tk(f=3400,d=.035):t=T(d);return (np.sin(2*np.pi*f*t)*.5+bp(noise(d),2500,9000))*np.exp(-t*210)
def thump(d=.4):t=T(d);return np.sin(2*np.pi*(46*t+38*(1-np.exp(-t*30))/30))*np.exp(-t*9)
def bell(m,d=1.8,v=1.):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t+.7*np.exp(-t*7)*np.sin(2*np.pi*2.756*f*t))*np.exp(-t*3.2)+.18*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*11))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.1)*v
def clack(f=240,d=.5,br=1.):
    """heavy metal notch falling into place"""
    t=T(d);o=sum(a*np.sin(2*np.pi*f*q*t+k)*np.exp(-t*dc) for k,(q,a,dc) in enumerate(((1,.9,19),(1.73,.6,24),(2.91,.5,30),(4.6,.3,42),(7.3,.2,60))));return br*o+.9*bp(noise(d),700,6500)*np.exp(-t*150)+.5*bp(noise(d),90,420)*np.exp(-t*50)
# ---------------- the piece
ST=1/11.;t13=s_('l10')-.05;bt=8*ST;bar=4*bt;off=(t13-bt*100)%ST;M=np.zeros((N,2));nb=int(D/bar)+1
CH=[(40,(64,67,71,74)),(36,(60,64,67,71)),(43,(59,62,67,71)),(38,(62,66,69,74))]
CZ=[(36,(60,64,67,74)),(38,(62,66,69,74)),(40,(64,67,71,76)),(36,(60,64,71,76))]
def level(t):
    if t<Z.STOP-.03:return 3
    if t<B['S3']-.05:return 0
    if t<B['S5']:return 2
    if t<B['S6']-.05:return 0
    if t<B['S8']:return 2
    if t<B['S9']:return 1
    if t<Z.R1T-.10:return 3
    if t<B['S13']-.05:return 0
    if t<B['S14']-.1:return -1
    if t<w_('l12','one',1)-.1:return 1
    if t<Z.CLK-1.0:return 3
    if t<B['S20']-.1:return 0
    if t<B['S23']-.1:return 2
    if t<Z.HIT-.25:return 3
    return 0
PAT=((0,0),(3,2),(6,1),(8,3),(11,2),(14,1)),((0,1),(2,3),(6,2),(8,0),(10,3),(13,2)),((0,2),(3,1),(6,3),(9,0),(12,2),(14,3)),((0,3),(4,2),(6,1),(8,2),(12,1),(15,0))
for b in range(nb):
    t0=b*bar+off;ro,ch=(CZ if b%8>=4 else CH)[b%4]
    if level(t0+.3)>=2 and level(t0+bar*.6)>=2:add(M,horn((ro+12,ch[0]-12+12,ch[2]-12),bar*1.3,760),t0-.12,.050)
    for k,q in PAT[b%4]:
        t=t0+k*2*ST;l=level(t)
        if l>=1:add(M,mallet(ch[q]+(12 if (b*3+k)%7==0 else 0),(.95 if k%8==0 else .66)),t+r.normal(0,.004),.15,-.4+.25*q)
        if l>=3:add(M,mallet(ch[(q+2)%4]+12,.40),t+2*ST,.12,.45-.2*q)
    for k in range(32):
        t=t0+k*ST;l=level(t)
        if l>=2 and k%2==0:add(M,tk(3400 if k%8 else 2500),t,(.050 if k%8==0 else .020 if k%4 else .032),-.35 if k%4 else .3)
        if l>=2 and k in(0,12,16,26):add(M,pluck(ro if k!=26 else ro+7,bt*(1.1 if k%16==0 else .6),1. if k%16==0 else .7),t,.20)
        if l>=3 and k in(0,16,22) and not(k==22 and b%2):add(M,thump(),t,.26 if k!=22 else .15)
        if l>=3 and k in(8,24):add(M,bp(noise(.16),1200,7000)*np.exp(-T(.16)*26),t,.07,.1)
M=verb(M,1.5,.20,220,2)
# ---------------- effects
S=np.zeros((N,2))
def metal(f=300,d=.8,br=.6):
    t=T(d);o=np.zeros(len(t))
    for k,(q,a,dc) in enumerate(((1,.8,8),(2.32,.5,11),(3.87,.4,15),(5.9,.25,22),(8.3,.15,30))):o+=a*np.sin(2*np.pi*f*q*t+k)*np.exp(-t*dc)
    return br*o+.5*bp(noise(d),500,4200)*np.exp(-t*80)
def scrape(d,lo=500,hi=4200,rz=(740,1310,2140)):
    """gold sliding on gold"""
    t=T(d);n=noise(d);o=.35*bp(n,lo,hi)+sum(bp(n,f*.985,f*1.015)*2.2 for f in rz);return o*np.sin(np.pi*np.minimum(1,t/d))**.7*(1+.4*np.sin(2*np.pi*31*t))
def boom(d=1.6,f=38,v=1.):t=T(d);return v*(np.sin(2*np.pi*(f*t+40*(1-np.exp(-t*14))/14))*np.exp(-t*3.2)+.3*bp(noise(d),40,240)*np.exp(-t*8))*np.minimum(1,(d-t)/.1)
def swish(d=.5,lo=300,hi=3200,rise=0):t=T(d);u=t/d;return bp(noise(d),lo,hi)*(np.sin(np.pi*u)**2 if not rise else u**2.2*np.minimum(1,(d-t)/.04))
def sweep(d,a,b,k=1.):t=T(d);u=(t/d)**k;f=a*(b/a)**u;p=2*np.pi*np.cumsum(f)/SR;return (np.sin(p)+.35*np.sin(2*p)+.18*np.sin(3*p))*env(d,.03,.05)
def click(f=1700,d=.05):t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*150)+.8*bp(noise(d),1500,7000)*np.exp(-t*230)
def beep(f,d=.10):t=T(d);return (np.sin(2*np.pi*f*t)+.22*np.sin(4*np.pi*f*t))*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.04)
def whirr(t0,t1,rate,g,lo=300,hi=3600,pan=0):
    """drums running: a soft rattle whose speed follows rate(u)"""
    d=t1-t0;t=T(d);p=np.cumsum([rate(x) for x in np.linspace(0,1,200)]);ph=np.interp(t,np.linspace(0,d,200),p*d/200);a=np.abs(np.sin(np.pi*ph))**6;add(S,bp(noise(d),lo,hi)*(.25+a)*env(d,.03,.03),t0,g,pan)
K_=Z.STOP
# 1 the iris and the racing drums
add(S,boom(1.8,36),0.,.42);add(S,scrape(1.35,420,4200,(620,1180,1930)),.02,.10,-.4);add(S,scrape(1.30,600,5200,(880,1560,2480)),.06,.085,.4);add(S,swish(1.3,200,2600),.25,.12);add(S,clack(150,.9),1.42,.17,0);add(S,boom(1.0,48),1.43,.20)
whirr(.15,K_,lambda u:22,.055);whirr(.15,K_,lambda u:9,.06,200,1500,-.3);add(S,swish(.9,250,3000),B['S1b']-.45,.08)
for k,f in enumerate((210,178,150)):add(S,clack(f,.9),K_+.045*k,.26-.04*k,(-.4,.4,0)[k])
add(S,boom(1.6,38),K_,.34)
# 3 twelve lamps
for k in range(12):x=s_('l3b')-.05+k*.085;add(S,bell((64,67,71,74,76,79,83,86,88,91,95,98)[k],1.3),x,.040,-.7+.125*k);add(S,clack(520+20*k,.12),x,.028,-.7+.125*k)
add(S,bell(64,2.2),s_('l3b')+1.1,.08)
# 4 the cart
d=E['S4']-B['S4'];t=T(d);add(S,bp(noise(d),50,360)*(.7+.3*np.sin(2*np.pi*3.1*t))*env(d,.15,.15),B['S4'],.13);add(S,bp(noise(d),900,3000)*(.5+.5*np.sin(2*np.pi*1.9*t))**4*env(d,.2,.2),B['S4'],.030,.3)
q=B['S4']+.25
while q<E['S4']-.1:add(S,clack(130,.35),q,.10,-.2);add(S,clack(118,.35),q+.17,.08,.2);q+=.92
for q in(w_('l4a','gold'),w_('l4a','cash')):add(S,metal(480,.5,.5),q-.03,.03)
# 5 the key
d=E['S5']-B['S5'];add(S,bp(noise(d),60,300)*env(d,.1,.1),B['S5'],.03)
for a,b in Z.MORSE:
    L_=b-a;add(S,clack(900,.07),a,.16,-.2);add(S,clack(640,.09),b,.11,-.2);q=T(L_+.02);add(S,(np.sin(2*np.pi*622*q)+.25*np.sin(2*np.pi*1244*q))*np.minimum(1,q/.006)*np.minimum(1,(L_+.02-q)/.012),a,.050,.15);add(S,bp(noise(.05),3000,9000)*np.exp(-T(.05)*80),a,.05,.3)
# 6 send
add(S,click(1100,.06),Z.SEND,.13);add(S,bell(79,1.5),Z.SEND+.02,.07);add(S,swish(1.2,300,3600),Z.SEND+.05,.12,.2);add(S,sweep(1.1,220,660,1.4),Z.SEND+.05,.035,.2)
# 7 through the floors
add(S,swish(E['S7']-B['S7']+.2,220,2000),B['S7']-.1,.10);add(S,sweep(E['S7']-B['S7'],700,180,1.3),B['S7'],.030)
for k in range(5):add(S,bell((88,83,79,76,71)[k],.9),B['S7']+.22+.30*k,.035,-.2+.1*k);add(S,tk(2200),B['S7']+.22+.30*k,.05)
add(S,clack(200,.5),B['S8']+.05,.13);add(S,bell(64,1.8),B['S8']+.06,.05)
# 9 the ride
d=E['S9']-B['S9'];t=T(d);add(S,bp(noise(d),90,900)*env(d,.35,.25)*(.8+.2*np.sin(2*np.pi*.7*t)),B['S9'],.11);q=B['S9']
while q<E['S9']-.1:add(S,swish(.30,500,4200),q,.045,-.5 if int((q-B['S9'])*3)%2 else .5);q+=2.5/7.5
add(S,swish(.6,200,3000,1),E['S9']-.62,.10)
# 10 - 12 six notches
for i in range(6):
    w=(Z.R1T-Z.R0T)/6;x=Z.R0T+w*i;add(S,scrape(w*.6,300,2600,(410,770,1290)),x+w*.12,.035,(-.2,.2)[i%2]);c=x+w*.72;last=i==5;add(S,clack(190-6*i,.8 if last else .5),c,.30 if last else .17,-.1);add(S,clack(260-6*i,.6),c+.012,.20 if last else .10,.2)
    if last:add(S,boom(1.8,38),c,.40);add(S,bell(64,3.0),c+.02,.10);add(S,bell(71,2.8),c+.03,.06);add(S,bell(76,2.6),c+.04,.045)
# 13 eleven a second
k=0;x=t13
while x<E['S13']-.02:add(S,tk(2600 if k%11 else 1700),x,.20 if k%11 else .30);add(S,mallet((76,79,83,86,88,91,88,86,83,79,76)[k%11],.7,.6),x,.110,.6*np.sin(2*np.pi*(k%11)/11));k+=1;x+=ST
# 14, 15 the coin and the tower
add(S,metal(1250,1.2,.5),B['S14']+.10,.05);add(S,metal(1890,1.0,.4),B['S14']+.12,.04);d=w_('l12','billion.')+.5-w_('l12','one',1)+.2;add(S,swish(d,120,1500,1),w_('l12','one',1)-.2,.14);add(S,sweep(d,80,330,1.5),w_('l12','one',1)-.2,.05);add(S,boom(2.2,34),w_('l12','billion.')+.28,.30);add(S,horn((40,47,52,59),2.2,1400),w_('l12','billion.')+.1,.06)
# 16 seven rings
for k,x in enumerate(Z.DROP):add(S,metal(300*2**((0,3,5,7,10,12,15)[k]/12),.9,.6),x,.13,-.35);add(S,clack(140,.3),x,.12,-.35);add(S,mallet((64,67,69,71,74,76,79)[k],1.),x,.13,-.2)
add(S,bell(88,2.),Z.DROP[6]+.03,.07);add(S,boom(1.1,44),Z.DROP[6],.22)
# 17 coins
for k in range(6):add(S,metal(1100+90*k,.35,.4),w_('l14a','$25')-.10+.045*k,.045,-.4)
add(S,metal(1700,.9,.45),w_('l14b','$1')-.06,.08,.4)
# 18, 19
for k in range(3):add(S,clack(230-20*k,.5),Z.LY+.30+.05*k,.12,.1)
add(S,bell(69,1.6),Z.LY+.35,.06)
for c in(Z.CLK-.95,Z.CLK-.42):add(S,scrape(.16,500,4000),c,.05);add(S,clack(330,.5),c+.15,.22,.1);add(S,clack(470,.4),c+.158,.10,-.1)
add(S,clack(105,1.1),Z.CLK+.05,.36);add(S,boom(1.4,40),Z.CLK+.05,.32);d=.9;t=T(d);add(S,np.sign(np.sin(2*np.pi*82*t))*(.5+.5*np.sign(np.sin(2*np.pi*4.4*t)))*env(d,.02,.2),Z.CLK+.10,.020)
# 20 - 22
a=w_('l17a','number')-.1;t=T(.62);add(S,bp(noise(.62),1500,6500)*env(.62,.05,.1)*(.7+.3*np.sin(2*np.pi*7*t)),a,.07,-.2);add(S,bell(76,1.5),a+.60,.055);add(S,bell(79,1.5),a+.66,.05)
a=w_('l17b','never')+.05;add(S,bp(noise(.38),1200,6000)*env(.38,.03,.08),a,.10,.2);add(S,clack(160,.5),a+.36,.14)
for x in(B['S22']+.15,B['S22']+1.75):
    if x<E['S22']-.7:t=T(.9);add(S,(np.sin(2*np.pi*440*t)+np.sin(2*np.pi*480*t))*.5*env(.9,.02,.05),x,.030,.2)
add(S,bell(83,1.4),e_('l18')-.02,.05)
# 23 back out, the count
a=B['S23'];whirr(a,E['S23'],lambda u:4+20*u,.05);add(S,swish(2.,160,1900),a,.07);add(S,scrape(1.2,420,4000,(620,1180,1930)),E['S23']-1.1,.05);add(S,sweep(E['S23']-a,110,440,1.3),a,.022)
# 24 the strike
h=Z.HIT;add(S,swish(.5,200,2600,1),h-.5,.14);add(S,clack(98,1.6),h,.46);add(S,clack(146,1.4),h+.01,.30,.2);add(S,boom(1.8,36),h,.48);add(S,metal(1480,1.8,.6),h+.02,.11,.1);add(S,metal(2210,1.6,.5),h+.03,.07,-.1)
x=h+.62
for k in range(int((D-x-.25)*12)):add(S,clack(210+(k%2)*24,.12),x+k/12,.085*min(1,(k+1)/6));add(S,metal(1480+110*(k%3),.25,.4),x+k/12,.022,.3*(-1)**k)
rm_=bp(noise(D)[:N],50,320)*.0042;S+=np.stack([rm_,np.roll(rm_,900)],1);S=verb(S,1.4,.20,200,3)
# ---------------- voice, balance, loudness
v,_=sf.read('audio/voice.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N];v=bp(v,65,None);v=v+.12*bp(v,2800,7500)+.10*bp(v,110,240)
en=np.sqrt(uniform_filter1d(v**2,int(.03*SR))+1e-9);ref=np.percentile(en[en>.01],80);g=np.where(en>.004,np.minimum(1.6,(ref/np.maximum(en,1e-6))**.28),1);v=v*uniform_filter1d(g,int(.02*SR));v/=np.abs(v).max()
V=verb(np.stack([v,v],1)*.80,.35,.030,500,5);act=uniform_filter1d(maximum_filter1d((en>.012).astype(float),int(.30*SR)),int(.22*SR));on_=en>.02;rms=lambda x:20*np.log10(np.sqrt((x[on_]**2).mean())+1e-9)
M*=10**((rms(V)-rms(M)-4.0)/20);M*=(1-act*(1-10**(-8.0/20)))[:,None];S*=.92*(1-act*.50)[:,None];fo=np.minimum(1,(D-TT)/.05)[:,None];M*=fo;S*=fo
Q=M+S;print('voice minus music dB',round(rms(V)-rms(M),1),'| effects',round(rms(V)-rms(S),1),'| voice minus everything else',round(rms(V)-rms(Q),1));mix=V+Q
def limit(x,c=.70):n=int(.004*SR);p=maximum_filter1d(np.abs(x).max(1),2*n+1);g=np.minimum(1,c/np.maximum(p,1e-9));return x*uniform_filter1d(g,n)[:,None]
def lufs(f):o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
g=1.
for _ in range(6):
    y=limit(mix*g);sf.write('audio/mix.wav',y,SR,subtype='PCM_24');I_,P_=lufs('audio/mix.wav');print('LUFS',I_,'true peak',P_);g*=10**((-14-I_)/20)
    if abs(I_+14)<.15:break
for n,x in(('music',M),('sfx',S),('voice_fx',V)):sf.write(f'audio/{n}.wav',np.clip(x,-1,1),SR)
lv=lambda X:[round(20*np.log10(np.sqrt((X[int(k*3*SR):int((k*3+3)*SR)]**2).mean())+1e-9),1) for k in range(int(D/3))];print('voice per 3s',lv(V));print('music per 3s',lv(M));print('sfx per 3s',lv(S))
