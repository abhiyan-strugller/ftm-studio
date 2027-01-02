"""Music and sound of this film. Everything is the machine: the press stroke is the kick, coins are the hi-hats; a rubbery bass and an electric piano in D minor, 100 beats a minute. Half speed when time slows, silence just before the strike. All synthesised here."""
import sys,os,re,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import film as Z
from film import B,E,w_,s_,e_,sm
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000;D=Z.FR/30;N=int(D*SR);r=np.random.default_rng(2501);TT=np.arange(N)/SR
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
def clink(f=2100,d=.5,v=1.):
    """a coin set ringing: partials of a small free disc"""
    t=T(d);return v*sum(a*np.sin(2*np.pi*f*q*t+k*1.3)*np.exp(-t*dc) for k,(q,a,dc) in enumerate(((1,.9,9),(1.47,.35,13),(2.33,.6,15),(3.91,.4,22),(5.2,.2,34))))*np.minimum(1,t/.0008)*np.minimum(1,(d-t)/.03)
def stroke(d=.5,f=52,br=.5):
    """the press as a kick: falling weight, then steel"""
    t=T(d);o=np.sin(2*np.pi*(f*t+70*(1-np.exp(-t*34))/34))*np.exp(-t*8.5);return o+br*(.5*bp(noise(d),900,6000)*np.exp(-t*130)+.28*sum(np.sin(2*np.pi*q*t)*np.exp(-t*dc) for q,dc in((311,30),(742,42),(1190,55))))
def rubber(m,d,v=1.):t=T(d);f=f0(m);ph=2*np.pi*(f*t+f*.35*(1-np.exp(-t*26))/26);o=np.sin(ph)+.45*np.sin(2*ph)*np.exp(-t*7)+.2*np.sin(3*ph)*np.exp(-t*12);return v*np.tanh(1.3*o)*np.exp(-t*1.7)*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.06)
def epiano(m,d,v=1.):t=T(d);f=f0(m);return v*(np.sin(2*np.pi*f*t+1.15*v*np.exp(-t*3.2)*np.sin(2*np.pi*f*t))+.22*np.exp(-t*16)*np.sin(2*np.pi*f*t+1.5*np.sin(2*np.pi*14*f*t)))*np.exp(-t*1.25)*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.15)*(1+.10*np.sin(2*np.pi*4.6*t))
def air(ms,d,cut=1100):
    t=T(d);o=np.zeros(len(t))
    for m in ms:
        for dt in(-.08,.0,.09):
            p=(f0(m+dt)*t+r.uniform())%1;o+=2*p-1
    return bp(o,110,cut)/(3*len(ms))*env(d,d*.35,d*.35)
def sub(d=1.8,f=34,v=1.):t=T(d);return v*(np.sin(2*np.pi*(f*t+46*(1-np.exp(-t*11))/11))*np.exp(-t*2.6)+.3*bp(noise(d),40,260)*np.exp(-t*8))*np.minimum(1,(d-t)/.1)
def rise(d,lo=180,hi=5200):t=T(d);u=t/d;return bp(noise(d),lo,hi)*u**2.6*np.minimum(1,(d-t)/.02)+.25*np.sin(2*np.pi*np.cumsum(70*(5**u))/SR)*u**2*np.minimum(1,(d-t)/.02)
def whoosh(d=.5,lo=250,hi=3000):t=T(d);return bp(noise(d),lo,hi)*np.sin(np.pi*t/d)**2
def steelhit(d=1.6,f=118):t=T(d);return sum(a*np.sin(2*np.pi*f*q*t+k)*np.exp(-t*dc) for k,(q,a,dc) in enumerate(((1,.9,5),(1.59,.7,7),(2.41,.6,9),(3.63,.45,13),(5.17,.3,19),(7.9,.2,28))))+.8*bp(noise(d),600,7000)*np.exp(-t*95)
def hum(d,f=58):t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*2*f*t+1)+.25*bp(noise(d),60,420))*env(d,.15,.15)
# ---------------- the piece
bt=.6;bar=4*bt;M=np.zeros((N,2));off=(B['S3']-bar*40)%bar
CH=[(38,(53,57,60,64)),(34,(50,53,57,62)),(43,(53,58,62,65)),(33,(52,55,59,62))]
def level(t):
    if t<Z.HIT0+.1:return 0
    if t<B['S2']-.05:return 3
    if t<B['S3']-.05:return 1
    if t<B['S7']-.10:return 2
    if t<B['S8']+.1:return -1
    if t<B['S9']-.05:return 0
    if t<B['S11']-.1:return 2
    if t<w_('l14b','lost')-.1:return 3
    if t<B['S15']-.05:return 0
    if t<w_('l16b','ask')-.15:return 2
    if t<B['S18']-.1:return 0
    if t<D-.9:return 3
    return 0
for b in range(-1,int(D/bar)+1):
    t0=b*bar+off;ro,ch=CH[b%4];l=level(t0+.1)
    if l>=0:
        add(M,air((ch[0],ch[2],ch[3]-12),bar*1.3),t0-.15,.055 if l else .075)
        for k,(at,g) in enumerate(((0,1.),(1.5,.6),(2.5,.75)) if l else ((0,.8),)):
            if level(t0+at*bt)>=0:
                for j,m in enumerate(ch):add(M,epiano(m+(12 if (k==1 and j==1) else 0),(1.5 if k else 2.2),.9*g),t0+at*bt+.012*j,.070,-.35+.23*j)
    for k in range(16):
        t=t0+k*bt/4;l=level(t)
        if l>=1 and k in(0,7,10):add(M,rubber(ro if k!=10 else ro+(7 if b%2 else 12),.42 if k else .62),t,.17 if k==0 else .12)
        if l>=2 and k in(0,8):add(M,stroke(.45),t,.25)
        if l>=3 and k in(6,):add(M,stroke(.3,60,.3),t,.13)
        if l>=2 and k%2==0:add(M,clink((3100,2750,3350,2900)[k//4],.11),t+(.02 if k%4 else 0),(.030 if k%4 else .018),.45 if k%4 else -.4)
        if l>=3 and k%2:add(M,clink(4100,.05),t+.012,.012,.2)
        if l>=2 and k in(4,12):add(M,bp(noise(.13),1500,8000)*np.exp(-T(.13)*34),t,.055,-.1)
M=verb(M,1.3,.17,240,2)
# ---------------- effects, each with its picture
S=np.zeros((N,2));H0,H1=Z.HIT0,Z.HIT1
add(S,whoosh(1.1,120,1500),.05,.16);add(S,steelhit(.8,92),.02,.12,-.2);add(S,rise(.85),H0-.88,.15)
for h,g in((H0,1.),(H1,1.1)):add(S,sub(2.1,34),h,.50*g);add(S,steelhit(1.9,104),h,.24*g);add(S,stroke(.5,48,1.),h,.34*g);add(S,clink(1480,1.7),h+.03,.055*g,.2)
# real speed: twelve and a half strokes a second, then it slows down with the wheel
x=B['S1b']
while x<B['S2']-.1:add(S,stroke(.10,90,1.),x,.13);add(S,clink(2300+300*r.uniform(),.16),x+.03,.030,r.uniform(-.6,.6));x+=.08
x=B['S2']-.1;n_=0
while x<E['S2']-.15:
    add(S,stroke(.22,74,.9),x,.11);p=Z.phi2(x)
    y=x
    while Z.phi2(y)-p<2*np.pi and y<E['S2']:y+=.01
    x=y
d=E['S2']-B['S1b'];add(S,hum(d,49),B['S1b'],.045)
# punch, fall, oven, wheel
add(S,whoosh(.5,300,2400),B['S3']-.1,.08);add(S,stroke(.45,58,1.),Z.PUN-.02,.33);add(S,steelhit(.7,170),Z.PUN,.12);add(S,clink(1750,1.4),Z.PUN+.05,.06,.2);add(S,whoosh(1.5,200,1400),Z.PUN+.25,.05)
d=E['S4']-B['S4'];t=T(d);add(S,bp(noise(d),70,700)*env(d,.1,.1)*(.8+.2*np.sin(2*np.pi*9*t)),B['S4'],.17)
d=E['S5']-B['S5'];t=T(d);add(S,(bp(noise(d),240,1500)*.6+bp(noise(d),880,900)*3)*(.6+.4*np.sin(2*np.pi*3.3*t))*env(d,.15,.15),B['S5'],.055);add(S,bp(noise(.7),1400,4200)*env(.7,.2,.3),w_('l5b','squeezes'),.05,.2);add(S,clink(1900,.9),w_('l5b','rim'),.05)
# the drop into the ring, two dies, the slow descent
q=w_('l6a','ring')-.25;add(S,bp(noise(.9),500,3200)*env(.9,.3,.05),q-.9,.035,-.5);add(S,clink(1620,.9),q+.15,.085);add(S,steelhit(.4,240),q+.15,.07)
for k in('below','above'):add(S,steelhit(.9,150 if k=='below' else 190),w_('l6b',k)-.05,.06)
add(S,hum(H1-B['S7']-.35,41),B['S7'],.10);add(S,rise(H1-B['S7']-.45,120,3000),B['S7']+.05,.14)
for k in range(3):add(S,sub(.5,60-8*k,.6),H1+.25+.2*k,.10)
# flow: metal groans and climbs
d=Z.F1-Z.F0+.3;t=T(d);add(S,(bp(noise(d),90,520)+.5*np.sin(2*np.pi*np.cumsum(62+46*(t/d)**1.5)/SR)+.25*np.sin(2*np.pi*np.cumsum(93+80*(t/d)**1.5)/SR))*env(d,.3,.3),Z.F0,.11)
# edge: one tick per ridge that passes; out it goes
x=Z.LF0;k=0
while x<Z.LF1:add(S,clink(3300+18*k,.05),x,.022,-.5+k*.012);x+=.030;k+=1
add(S,whoosh(.7,300,3600),B['S10']-.1,.11);add(S,clink(1330,2.2),B['S10']+.05,.075);add(S,clink(1995,1.8),B['S10']+.08,.04)
# one clink per cent
t0,t1=w_('l11b','quarter')-.1,w_('l11b','14.5¢')+.75
for i in range(15):add(S,clink(880*2**((0,2,3,5,7)[i%5]/12+i//5),.45),t0+(t1-t0)*i/14.+.50,.040,-.4+.2*(i%5))
add(S,whoosh(.9,200,1800),t0-.4,.08)
for i in range(11):add(S,clink(1760*2**((0,3,5,7,10)[i%5]/12),.6),Z.PAY+.05*i+.45,.040,-.4+.2*(i%5))
add(S,sub(1.,48,.5),Z.PAY+.9,.22)
for i in range(11):add(S,whoosh(.4,900,5200),Z.GO+.085*i,.030,-.3+.06*i);add(S,clink(2093*2**((0,3,5,7,10,12,15,17,19,22,24)[i]/12/2),.5),Z.GO+.085*i+.85,.026,.3)
t0=s_('l14a')+.15;t1=w_('l14a','13¢')+.3
for i in range(14):add(S,clink(780*2**((0,2,3,5,7)[i%5]/12+i//5),.35),t0+(t1-t0)*i/13.+.45,.036,-.4+.2*(i%5))
for i in range(9):add(S,clink(1100*2**(-i*2/12),.5),Z.LOST+.05*i+.1,.045,-.4+.1*i)
add(S,sub(1.6,40,.8),Z.LOST+.05,.28);d=1.1;t=T(d);add(S,np.sin(2*np.pi*np.cumsum(300*(.25**(t/d)))/SR)*env(d,.03,.3),Z.LOST+.1,.05)
# steel, magnet, slice, towers
add(S,steelhit(1.4,210),w_('l15a','steel')-.05,.07);d=Z.GRAB-B['S16'];add(S,hum(d+.1,98),B['S16'],.035);add(S,steelhit(.5,330),Z.GRAB+.12,.20,-.4);add(S,clink(1500,.5),Z.GRAB+.12,.08,-.4);add(S,steelhit(.25,620),Z.GRAB-.10,.03,.4)
add(S,bp(noise(.9),700,4200)*env(.9,.1,.1),Z.BITE,.05,.2);add(S,steelhit(.5,180),Z.BITE+.9,.10,.2);add(S,whoosh(.7,500,4000),Z.BACK_,.05);add(S,clink(1870,1.3),Z.BACK_+.66,.08)
for s in range(0,7):
    for k in range(5):
        x=B['S18']+.35+s*1.05+k*.30
        if x<D-.3:tt=T(.35);f=(1175,1397,1760,2093,2349)[k];add(S,np.sin(2*np.pi*f*tt)*np.exp(-tt*16)*np.minimum(1,tt/.004),x,.030*(1-.13*k),-.1+.15*k*(-1)**k)
for k in Z.XF:add(S,whoosh(.55,200,3800),B[k]-.28,.15)
rm_=bp(noise(D+.01)[:N],45,300)*.0045;S+=np.stack([rm_,np.roll(rm_,1100)],1);S=verb(S,1.3,.16,200,3)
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
