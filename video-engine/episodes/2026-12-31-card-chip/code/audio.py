"""Music and sound for 'the only light is electricity'. F major, about 85 beats a minute: felt piano, round bass, brushed ticks, and one long electric hum that exists only while the chip has power. Everything is synthesised here."""
import sys,os,re,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import film as Z,draw as DR
from film import B,E,w_,s_,e_,sm
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D=Z.FR/30;N=int(D*SR);r=np.random.default_rng(1231);TT=np.arange(N)/SR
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
def felt(m,v=1.,d=2.6):
    """felt piano: soft hammer, a few slightly sharp partials, the high ones die first"""
    t=T(d);f=f0(m);o=np.zeros(len(t));b=.00035
    for k in range(1,9):
        fk=f*k*np.sqrt(1+b*k*k)
        if fk<9000:o+=np.sin(2*np.pi*fk*t+r.uniform(0,6))*np.exp(-t*(1.3+.75*k+f/900))*(1/k**1.75)*(1 if k<5 else .5)
    o*=np.minimum(1,t/.009);h=bp(noise(.09),90,900)*np.exp(-T(.09)*55)*.16;o[:len(h)]+=h;return o*v*np.minimum(1,(d-t)/.25)
def bass(m,d=.9,v=1.):t=T(d);p=2*np.pi*f0(m)*t;return np.tanh(1.3*(np.sin(p)+.22*np.sin(2*p)+.05*np.sin(3*p)))*np.minimum(1,t/.012)*np.minimum(1,(d-t)/.12)*np.exp(-t*1.5)*v
def tick(d=.06,lo=4200,hi=11000):t=T(d);return bp(noise(d),lo,hi)*np.minimum(1,t/.004)*np.exp(-t*95)
def brush(d=.22):t=T(d);return bp(noise(d),1500,7500)*np.minimum(1,t/.03)*np.exp(-t*17)
def kick(d=.34):t=T(d);return np.sin(2*np.pi*(44*t+42*(1-np.exp(-t*34))/34))*np.exp(-t*9.5)
def pad(ms,d,cut=1400):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.07,.06):
            ph=2*np.pi*f0(m+dt)*t+r.uniform(0,6)
            for k in range(1,7):o+=np.sin(k*ph)/k**1.5
    return bp(o,130,cut)/len(ms)*env(d,d*.32,d*.36)
def bell(m,d=1.8,v=1.):t=T(d);f=f0(m);return (np.sin(2*np.pi*f*t+.9*np.exp(-t*7)*np.sin(2*np.pi*2.0*f*t))*np.exp(-t*3.4)+.22*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*8))*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.1)*v
# ---------------- where the chip has power (1) and where it is dark (0)
def curve(*P):return np.interp(TT,[p for p,_ in P],[v for _,v in P])
off=w_('l2c','off');wk=B['S5b'];dk=B['S12b'];on14=B['S14'];x15=B['S15']
POW=curve((0,.95),(B['S2b'],.85),(off-.6,.35),(off,0),(Z.TAP,0),(Z.TAP+.9,.12),(wk-.3,.22),(wk+.7,1),(B['S6'],.62),(B['S10b'],.75),(B['S12a'],.7),(dk,.62),(dk+.95,0),(on14-.02,0),(on14+.10,1.),(x15,.75),(x15+.5,.0),(B['S18a']+.5,0),(Z.INS+.1,.45),(B['S18b'],.40),(B['S18b']+.35,0),(B['S19a'],0),(D-.9,0),(D,.85))
ph=2*np.pi*np.cumsum(43.65*(1-.35*curve((0,0),(B['S2b']+.15,0),(off,1),(off+.1,0),(dk,0),(dk+.95,1),(dk+1,0),(D,0))))/SR
hum=np.zeros((N,2))
for i,(q,a) in enumerate(((2,1.),(3,.62),(4,.50),(5,.34),(6,.30),(9,.16),(12,.09))):
    for c,dt in((0,1.0011),(1,.9990)):hum[:,c]+=a*np.sin(q*ph*dt+i)+a*.35*np.sin(2*q*ph*dt+i*2)*(.5+.5*np.sin(2*np.pi*(.21+.05*i)*TT+i+c))
hum=bp(hum,70,1700)*(1+.07*np.sin(2*np.pi*7.9*TT))[:,None]*(POW**1.4)[:,None]
# ---------------- the piece
nb=int(round(D/(4*60/85)));bar=D/nb;bt=bar/4;M=np.zeros((N,2));print('bars',nb,'bpm',round(60/bt,1))
CH=[(41,(57,60,64,67)),(38,(57,60,65,69)),(34,(58,62,65,69)),(36,(55,60,64,67)),(41,(57,60,65,67)),(45,(55,60,64,69)),(43,(58,62,65,70)),(36,(58,60,64,67))]
ARP=((0,2),(3,1),(6,3),(8,0),(11,2),(14,1)),((0,1),(4,3),(6,2),(10,0),(12,3)),((0,0),(3,2),(6,1),(8,3),(12,2),(14,3)),((0,3),(4,1),(8,2),(11,0))
def level(t):
    """how much of the band plays: 0 nothing, 1 piano, 2 + bass and ticks, 3 all, -1 dry clicks only"""
    if t<B['S2b']-.05:return 3
    if t<B['S3']:return 0
    if t<wk:return 1
    if t<dk+.05:return 3
    if t<B['S13']:return 0
    if t<on14-.02:return -1
    if t<B['S18b']-.1:return 3
    if t<s_('l18b')-.2:return 1
    if t<D-2.0:return 2
    return 0
for b in range(nb):
    t0=b*bar;ro,ch=CH[b%8]
    if b>=nb-3:ro,ch=((34,(58,62,65,69)),(36,(58,60,64,67)),(41,(57,60,64,72)))[b-nb+3]
    if level(t0+.3)>=2 and level(t0+bar*.7)>=2:add(M,pad((ch[0],ch[1],ch[3]),bar*1.4,1300),t0-.15,.040)
    for k,q in ARP[b%4]:
        t=t0+k*bt/4
        if level(t)>=1:add(M,felt(ch[q]+(12 if (b+k)%5==0 else 0),(.95 if k%8==0 else .68)*(1 if level(t)>1 else .9)),t+r.normal(0,.005),.115,-.35+.22*q)
    if level(t0+.05)>=1:add(M,felt(ro+12,.7,3.2),t0,.10,-.1)
    for k in range(16):
        t=t0+k*bt/4;l=level(t)
        if l>=2:
            if k in(0,7,10):add(M,bass(ro if k!=7 else ro+7 if ro<40 else ro-5,bt*(1.5 if k==0 else .8),1. if k==0 else .7),t,.20)
            add(M,tick(),t+r.normal(0,.003),(.030,.012,.022,.013)[k%4],-.3 if k%2 else .35)
        if l>=3:
            if k in(0,6,8) and not(k==6 and b%2):add(M,kick(),t,.26 if k!=6 else .16)
            if k in(4,12):add(M,brush(),t,.075,.08)
k=0;t=B['S13']+.05                                       # the stripe: a dry click loop and nothing else
while t<on14-.12:
    c=bp(noise(.03),900,3200)*np.exp(-T(.03)*180);add(M,c,t,(.16,.07,.11,.07)[k%4],0);k+=1;t+=bt/2
M=verb(M,1.9,.24,220,2);H=verb(hum,1.2,.12,200,4)*.052
M+=H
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
def wom(f=87,d=.55):t=T(d);return np.sin(2*np.pi*f*t+.8*np.sin(2*np.pi*f*.5*t))*np.sin(np.pi*t/d)**1.5
def shimmer(d=1.6,lo=84):t=T(d);return sum(np.sin(2*np.pi*f0(lo+q)*t+k)*np.exp(-t*(2.2+k*.5))*np.minimum(1,t/(.01+.05*k)) for k,q in enumerate((0,4,7,12,16)))/3
def wood(d=.25):t=T(d);return bp(noise(d),110,900)*np.exp(-t*40)+.6*np.sin(2*np.pi*165*t)*np.exp(-t*45)
# 1 the hatch
add(S,boom(1.8,36),0.,.42);add(S,scrape(1.15),.0,.10,-.4);add(S,scrape(1.05,600,5000,(880,1560,2480)),.05,.085,.4);add(S,shimmer(1.8,77),.02,.05);add(S,metal(196,1.0),1.02,.09,-.5);add(S,metal(220,1.0),1.06,.09,.5);add(S,swish(1.15,200,2400),1.05,.13);add(S,boom(1.2,44),2.02,.18)
# 2 up through the plate, then the lights go
add(S,swish(1.1,250,2600),B['S2a']-.15,.09);add(S,scrape(.7)[::-1],B['S2a']+.02,.07);add(S,metal(174,.9),B['S2a']+.70,.13);add(S,wood(),B['S2a']+.72,.10)
t0,t1=B['S2b']+.15,off
for k in range(11):x=t0+(t1-t0)*k/10;add(S,click(1250-70*k,.05),x,.06,-.5+.1*k);add(S,wom(110-5*k,.3),x-.02,.06)
add(S,sweep(1.5,300,42,.8),off-1.3,.045);add(S,boom(1.1,34),off+.02,.24)
# 3, 4 the coffee and the field
a=T(2.3);add(S,bp(noise(2.3),160,1500)*env(2.3,.3,.7)*(.7+.3*np.sin(2*np.pi*2.2*a)),B['S3'],.050,-.3);add(S,wood(),B['S3']+2.2,.10,.1);on=w_('l3b','buy')-.05;add(S,beep(f0(77),.10),on,.045,.2);add(S,beep(f0(81),.16),on+.10,.045,.2);add(S,wood(.2),B['S3']+.35,.06,-.5)
add(S,swish(.9,300,2200),B['S4']-.1,.06)
q=Z.TAP
while q<B['S5a']-.1:add(S,wom(87.3,.60),q,.13);add(S,wom(174.6,.45),q+.05,.045,.3);q+=.52
add(S,sweep(1.1,87,174,1.4)*(.5+.5*np.sin(2*np.pi*27*T(1.1))),Z.TAP+.35,.050)
# 5 the copper loop, the city wakes
a=B['S5a'];add(S,swish(.8,500,3800),a-.1,.07);add(S,sweep(1.25,130,1050,1.7),a+.40,.050,.2);add(S,bp(sweep(1.25,130,2100,1.7)*noise(1.25),500,7000),a+.40,.030,-.2);add(S,boom(1.3,42),wk+.02,.30)
for k,m in enumerate((53,57,60,65,69,72,77,81,84)):add(S,bell(m,1.6,.9),wk+.10+k*.105,.050,-.5+.12*k)
# 6 pins
add(S,scrape(.55,700,5200,(1170,1870,2900)),Z.touch(1)-.55,.05)
for i,k in enumerate((1,2,3,5,7,4,6,8)):add(S,metal(520+45*i,.35,.5),Z.touch(k),.085,Z.PAD[k][0]*.45);add(S,bell((65,67,69,72,74,65,67,69)[i],.9),Z.touch(k)+.01,.030,Z.PAD[k][0]*.4)
# 7 turn, silicon
add(S,swish(1.1,220,2600),B['S7']-.05,.10);add(S,metal(130,.7,.5),B['S7']+1.0,.08);add(S,shimmer(2.2,81),B['S7']+1.35,.034);add(S,shimmer(1.8,86),B['S7']+2.4,.022)
# 8 two parcels
d=E['S8']-B['S8'];t=T(d);add(S,bp(noise(d),70,420)*(.6+.4*np.sin(2*np.pi*5.3*t))*env(d,.25,.4),B['S8'],.050)
a,b=w_('l7','price')+.20,w_('l7','number')+.02;add(S,bell(72,1.7),a,.10,-.2);add(S,wood(),a,.07);add(S,bell(76,1.7),b,.10,.2);add(S,bell(81,1.4),b+.03,.05,.2);add(S,wood(),b,.07)
q=a+.15
while q<b-.05:add(S,click(float(r.uniform(1900,3100)),.03),q,.030,float(r.uniform(-.3,.5)));q+=.05
# 9 counter and key
add(S,click(900,.08),Z.CLICK-.07,.12);add(S,metal(410,.5,.6),Z.CLICK+.06,.13);add(S,bell(79,1.4),Z.CLICK+.07,.055);d=E['S9']-w_('l8','secret');t=T(d);add(S,(np.sin(2*np.pi*f0(65)*t)+.5*np.sin(2*np.pi*f0(72)*t))*(.7+.3*np.sin(2*np.pi*3.1*t))*env(d,.4,.3),w_('l8','secret'),.024);add(S,boom(.7,60),w_('l8','never')+.02,.13);add(S,wom(65,.4),w_('l8','leaves'),.08)
# 10 the code
c=w_('l9a','code')+.02
for k,m in enumerate((72,76,79,67)):add(S,swish(.7,500+200*k,4200),c-.75+.03*k,.030,(-.6,.6,.3,-.3)[k]);add(S,bell(m,1.),c-.05+.03*k,.032,(-.6,.6,.3,-.3)[k])
for k in range(16):add(S,click(2300+(k%4)*260,.035),c+k*.052,.055,-.3+.6*(k%8)/7)
a=B['S10b'];add(S,swish(1.3,180,2400,1),a-1.05,.09);add(S,boom(2.0,36),a+.02,.30);add(S,pad((65,72,79,84),2.6,3200),a,.050)
for k in range(46):add(S,bell(int(r.choice((84,86,88,91,93,96,98))),.7,.8),a+.25+2.2*(k/46)**.8,.0085,float(r.uniform(-.9,.9)))
# 11 two rooms
for j,x in enumerate((B['S11']+.30,w_('l10a','has')+.05,w_('l10a','same')+.10)):add(S,bell((72,76,79)[j],.9),x,.045,-.35);add(S,bell((72,76,79)[j],.9),x+.05,.045,.35)
run=w_('l10a','math')-.10;m=w_('l10b','match')+.30
for k in range(16):add(S,click(2000+(k%4)*240,.03),run+k*.035,.035,-.4+.05*k);add(S,click(1500+50*k,.05),m-.55+k*.055,.055,-.4+.05*k)
t=T(.62);g=np.maximum(0,1-t/.5);a_=np.sin(2*np.pi*np.cumsum(f0(72)*2**(-1.6*g/12))/SR)+np.sin(2*np.pi*np.cumsum(f0(72)*2**(1.6*g/12))/SR);add(S,a_*env(.62,.05,.12),m-.27,.050);add(S,bell(77,2.4),m+.32,.12);add(S,bell(84,2.2),m+.34,.055);add(S,boom(1.1,44),m+.32,.20)
# 12 away and dark
add(S,swish(1.2,240,2600),Z.PULL-.1,.07);add(S,sweep(.9,170,60,1.),Z.PULL+.1,.045);add(S,sweep(1.0,300,40,.8),dk+.05,.050)
for k in range(8):add(S,click(1150-80*k,.05),dk+.10+.10*k,.05,.5-.12*k)
add(S,boom(1.2,33),dk+1.0,.24)
# 13 the stripe: the same dull sound three times, and once more for the copy
_s=np.random.default_rng(5).standard_normal(int(.34*SR));dull=bp(sum(np.sin(2*np.pi*f*T(.34)) for f in(196,233,294))/3+.4*_s,150,1100)*env(.34,.01,.10)
for x in(B['S13']+.10,w_('l12a','says')+.08,w_('l12a','thing')+.24,w_('l12b','pass')-.02):add(S,dull,x,.085)
add(S,swish(.8,200,1400),s_('l12b')-.15,.07);add(S,wood(.2),s_('l12b')+.62,.12)
# 14 three answers
for i,x in enumerate((w_('l13','never')-.35,w_('l13','gives')+.02,w_('l13','answer')-.20)):
    add(S,bell((69,74,81)[i],1.6),x,.090,(-.3,.0,.3)[i]);add(S,bell((76,77,84)[i],1.4),x+.03,.040,(-.3,.0,.3)[i])
    for k in range(16):add(S,click(2300+(k%4)*260,.03),x+k*.022,.034,-.3+.04*k)
add(S,boom(1.2,42),on14,.26)
# 15 the stacks sink
def sink(t0,t1,g,pan):
    for k in range(56):u=k/56;add(S,bp(noise(.03),700,4200)*np.exp(-T(.03)*170),t0+(t1-t0)*(.5-np.cos(np.pi*u)*.5),g*.085,pan+float(r.uniform(-.1,.1)))
    add(S,sweep(t1-t0,190,64),t0,g*.040,pan);add(S,wood(.4),t1-.05,g*.22,pan);add(S,boom(.9,46),t1-.03,g*.22)
sink(*Z.FELL,1.,-.15);sink(*Z.FELL2,.8,.3);add(S,bell(77,1.6),Z.FELL[1],.06);add(S,bell(81,1.6),Z.FELL2[1],.05)
# 16 the bill
add(S,swish(1.1,220,1800),B['S16']+.8,.05);x=Z.PAY[0]-.2;a=T(1.0);add(S,bp(noise(1.0),900,6500)*env(1.0,.1,.35)*(.8+.2*np.sin(2*np.pi*11*a)),x,.060,.2);add(S,wood(.25),Z.PAY[1]+.05,.13,.1);add(S,bell(62,1.),Z.PAY[1]+.08,.05)
# 17 the stripe peels off
d=Z.PEEL[1]-Z.PEEL[0];t=T(d);cr=(r.random(len(t))<.006).astype(float);add(S,bp(noise(d)*.35+fftconvolve(cr,np.exp(-T(.01)*600))[:len(t)]*1.8,900,7500)*env(d,.12,.3)*(.6+.6*t/d),Z.PEEL[0],.075,.1);add(S,swish(.7,300,3000),Z.PEEL[1]-.15,.09,-.4);add(S,bell(77,1.5),Z.PEEL[1]+.25,.045)
# 18 tap, insert, online
add(S,beep(f0(77),.10),Z.TP+.05,.055,-.2);add(S,beep(f0(84),.16),Z.TP+.16,.055,-.2);add(S,click(700,.09),Z.INS,.14,.2);add(S,beep(f0(77),.10),Z.INS+.08,.055,.2);add(S,beep(f0(84),.16),Z.INS+.19,.055,.2);add(S,wom(87,.5),Z.INS,.10)
for i,q in enumerate(DR.TYPE):add(S,click(1300+40*(i%5),.04),q,.050,-.3);add(S,beep(f0((72,74,76,79)[i%4]+12),.05),q+.42,.016,.2)
st=s_('l18b')-.10
for i in range(4):add(S,click(1500,.04),st+.15+.17*i,.06);add(S,bell((65,69,72,63)[i],.8),st+.15+.17*i,.045)
# 19 the threads, then the first crack
a=B['S19a'];add(S,swish(2.0,160,1900),a-.1,.055);add(S,pad((53,60,65,72,79),4.6,1700),a,.060)
for k in range(40):add(S,bell(int(r.choice((77,79,81,84,86,89))),.6,.8),a+.35+3.3*k/40,.0075,float(r.uniform(-.9,.9)))
add(S,sweep(.6,260,60,.8),E['S19a']-.62,.035);add(S,scrape(.75,500,4600),D-.78,.075);add(S,swish(.8,200,3200,1),D-.80,.11)
rm_=bp(noise(D)[:N],50,320)*.0042;S+=np.stack([rm_,np.roll(rm_,900)],1);S=verb(S,1.25,.20,220,3)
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
