"""How the pictures are played: brightness, focus, haze."""
from shots import *
EXPO={}
def source(s,t):return s,t
def lt(s):return 1.
def view(s,t):return None
# coloured haze: colour (b,g,r), start distance, thickness
IND=(.120,.036,.046);DUSK=(.15,.085,.25)
HAZE={k:(IND,11.5,13.) for k in IDS};HAZE.update(S1b=(IND,27.,40.),S2=(IND,24.,40.),S18=(DUSK,16.,75.));del HAZE['S8']
FOCUS=dict(S1a=('mid',7),S3=('d',6),S4=('c',5),S5=('rim',7),S6=('c',6),S7=('mid',7),S8=('cu',5),S9=('edge',6),S10=('c',7),S11=('t',6),S12=('ex',6),S13=('ex',5),S14=('five',6),S15=('core',7),S16=('ca',7),S17=('fee',6))
def focus(s,t,pt):
    if s not in FOCUS:return None
    q,k=FOCUS[s];return pt(s,q,t)[2],k
