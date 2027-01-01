"""How the pictures are played: brightness, focus, haze, light effects."""
from shots import *
EXPO=dict(S1a=1.15,S1b=1.35,S2a=1.45,S2b=1.4,S2c=1.15,S5a=1.2,S5b=1.4,S8=1.3,S10a=1.35,S14=1.35,S19b=1.15)
KM={}
def source(s,t):
    if s in BACK:
        q=BACK[s];a,b=B[s],E[s];p=1-(1-min(1,max(0,(t-a)/(b-a))))**1.9;return q,E[q]-.38-p*(E[q]-B[q]-.28)          # the lights start to go at once and are out on the word 'dark'
    return s,t
def lt(s):return 1.
def view(s,t):return None
# coloured haze: colour (b,g,r), start distance, thickness; the sky glows along the horizon in the same colour
HAZE=dict(S1b=((.42,.13,.24),5.5,8.5),S2b=((.42,.13,.24),6.,9.),S5b=((.42,.13,.24),5.5,9.),S8=((.42,.13,.24),9.,13.),S14=((.40,.12,.26),7.,10.),S9=((.42,.13,.24),6.,9.),S11=((.3,.1,.2),14.,20.))
FOCUS=dict(S1a=('plate',4),S2a=('plate',3),S3=('foc',9),S4=('foc',9),S12a=('foc',8),S15=('foc',8),S16=(34.,8),S18a=(42.,7))
def focus(s,t,pt):
    if s not in FOCUS:return None
    q,k=FOCUS[s];return (q if not isinstance(q,str) else pt(s,q,t)[2]),k
