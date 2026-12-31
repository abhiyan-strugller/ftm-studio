"""How the pictures are played: which loop phase belongs to which moment, extra camera moves, focus, brightness, light effects."""
import math
from shots import *
EXPO=dict(S1=1.25,S1b=1.10,S2=1.35,S3=1.25,S4=1.12,S5=1.25,S6a=1.25,S6b=1.2,S7=1.12,S8=1.12,S9=1.3,S10=1.25,S11=1.3,S12=1.15,S13a=1.15,S13b=1.2,S15=1.15,S16=1.15,S17=1.1,S18=1.0)
AL=lambda t:round(t*30)/30                        # loops start on a whole film frame, so every rendered picture is shown as it is
C0=AL(s_('l9b')+.05)                                   # the moment the first counted note breaks the beam; then one every .6 s
def phi(t):
    """S9: slow before the count, then one note per beat"""
    if t>=C0:return (t-C0)/.6
    u=C0-t;V,v,q=1/.6,.20,.27;return -(v*u+(V-v)*q*(1-math.exp(-u/q)))
def source(s,t):
    if s=='S14':return 'S13b',max(AL(B['S13b']),AL(62.2)-(t-AL(B['S14'])))      # backwards, one rendered picture per film frame
    if s=='S9b':return 'S9',(t-AL(B['S9b']))*2/3+.30
    if s=='S9':return 'S9',phi(t)*lt('S9')
    if s=='S5':return 'S5',t-AL(w_('l5','grab')-.30)
    if s=='S6b':return 'S6b',t-AL(w_('l6b','squeezed')+.15-lt('S6b')*.5)
    if s=='S16':return 'S16',t-AL(B['S16'])
    return s,t
MOVE=dict(S5=(1.09,1.03,540,820,0,0,34,-30,0,0,4.6),S6b=(1.03,1.10,560,900,0,0,-26,26,10,-10,4.9),S9=(1.04,1.10,560,820,0,0,30,-30,0,-16,4.0),S9b=(1.30,1.38,640,800,-20,10,-16,16,0,0,4.0),S16=(1.10,1.04,560,980,0,0,-24,24,8,-8,3.4),S14=(1.02,1.10,520,760,0,0,0,0,0,0,4.4))
def view(s,t):
    if s not in MOVE:return None
    k0,k1,cx,cy,dx0,dx1,p0,p1,q0,q1,zr=MOVE[s];u=min(1.05,max(-.05,(t-B[s])/(E[s]-B[s])));m=lambda a,b:a+(b-a)*u;return m(k0,k1),cx,cy,m(dx0,dx1),0,m(p0,p1),m(q0,q1),zr
FOCUS=dict(S1=('box',3.5),S1b=('n20',26),S2=(11.,12),S4=('b20',12),S5=('front',24),S6a=('lo',15),S6b=('A',20),S7=('edge',16),S8=(6.0,18),S9=('bridge',15),S10=('note',14),S11=('num',13),S12=('lab',13),S13a=('lab',13),S13b=(4.4,12),S14=(4.4,12),S15=('c1',5),S16=('num',14),S9b=('bridge',17),S17=('n0',10),S18=('chip',13))
def focus(s,t,pt):
    if s=='S3':
        a,b=pt(s,'ok',t)[2],pt(s,'scr',t)[2];u=sm(t,KEY+.05,KEY+.65);return a+(b-a)*u,11
    if s=='S8':a=pt(s,'dbl',t)[2];u=sm(t,w_('l8','drop')-.35,w_('l8','drop')+.30);return a+(6.0-a)*u,10+6*u
    q,k=FOCUS[s];return (q if not isinstance(q,str) else pt(s,q,t)[2]),k
