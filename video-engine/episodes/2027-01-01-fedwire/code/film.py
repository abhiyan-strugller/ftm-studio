"""How the pictures are played: brightness, focus, haze."""
from shots import *
EXPO={}
def source(s,t):return s,t
def lt(s):return 1.
def view(s,t):return None
# coloured haze: colour (b,g,r), start distance, thickness
TEAL=(.13,.12,.05);HONEY=(.07,.15,.24)
HAZE=dict(S1a=(HONEY,20.,26.),S1b=(HONEY,8.,20.),S2=(TEAL,16.,22.),S8=(TEAL,9.,18.),S9=(TEAL,9.,26.),S10=(TEAL,6.,16.),S11=(TEAL,6.,16.),S12=(TEAL,16.,22.),S3=(TEAL,16.,22.),S4=(HONEY,11.,26.),S7=(TEAL,16.,26.),S14=(TEAL,8.,30.),S15=(TEAL,12.,46.),S16=(TEAL,18.,26.),S17=(TEAL,15.,14.),S18=(( .05,.06,.16),9.,18.),S23=(HONEY,20.,26.))
FOCUS=dict(S1b=('pa',5),S4=('gold',3),S5=('spark',5),S8=('pla',4),S10=('pa',6),S11=('pb',6),S14=('coin',6),S18=('dr',4),S19=('tip',4),S20=('num',3),S21=('x1',3),S22=('scr',4),S24=('coin',5),S3=('hub',3),S6=('btn',3))
def focus(s,t,pt):
    if s not in FOCUS:return None
    q,k=FOCUS[s];return (q if not isinstance(q,str) else pt(s,q,t)[2]),k
