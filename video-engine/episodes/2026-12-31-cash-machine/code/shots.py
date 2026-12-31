"""The storyboard as code. Every function builds one set (1 unit = 10 cm) and says how things move at time t (seconds of the film; loops: seconds inside the loop)."""
from parts import *
END=FR/30;mid=lambda a,b:(e_(a)+s_(b))/2
CUTS=[('S1',0),('S1b',mid('l1a','l1b')),('S2',mid('l1b','l2')),('S3',mid('l2','l3')),('S4',mid('l3','l4')),('S5',mid('l4','l5')),('S6a',mid('l5','l6a')),('S6b',mid('l6a','l6b')),('S7',mid('l6b','l7')),('S8',mid('l7','l8')),('S9',mid('l8','l9a')),('S10',mid('l9b','l10')),('S11',mid('l10','l11')),('S12',mid('l11','l12')),('S13a',mid('l12','l13')),('S13b',w_('l13','so')-.14),('S14',mid('l14a','l14b')),('S15',mid('l14b','l15')),('S16',mid('l15','l16')),('S9b',w_('l16','but')-.10),('S17',mid('l16','l17')),('S18',mid('l17','l18')-.15)]
IDS=[k for k,_ in CUTS];B={k:t for k,t in CUTS};_n=dict(zip(IDS,[t for _,t in CUTS[1:]]+[END]));E={k:_n[k] for k in IDS};SHOT={k:(int(round(B[k]*30)),int(round(E[k]*30))) for k in IDS}
STEP=dict(S1=7,S1b=5,S2=6,S3=8,S4=4,S6a=5,S7=8,S8=6,S10=5,S11=1,S12=6,S13a=6,S13b=3,S15=10,S17=9,S18=7)
LOOP=dict(S5=(48,48),S6b=(40,40),S9=(18,54),S16=(64,32))      # frames in one turn, pictures rendered for it
_d=lambda a,b,q:(int(a*30),int(b*30),q)              # the line of light in S1b is drawn in comp.py, so that shot needs few pictures
def _mid(a,b):return [_d(a,a+.18*(b-a),3),_d(a+.18*(b-a),a+.84*(b-a),1),_d(a+.84*(b-a),b,3)]      # something travels from a to b: every frame while it is fast
DENSE=dict(S7=(846,878,1),S1=(0,46,1),S2=_d(w_('l2',"let's")-.35,w_('l2','up')+.42,1),S3=_d(w_('l3','$100')-.05,w_('l3','$100')+.62,2),S8=_d(w_('l8','drop')-.15,w_('l8','box')+.22,1),S10=[_d(w_('l10','shutter')-.15,w_('l10','opens')+.02,2),_d(w_('l10','opens')+.02,w_('l10','$100')+.36,1)],S13b=_d(B['S13b']-.2,w_('l13','so')+3.2,1),S17=_d(B['S17']-.2,w_('l17','cash')+.285,1),S12=_mid(B['S12']+.15,w_('l12','filled')+.45),S13a=_mid(w_('l13','someone')-.25,w_('l13','where')+.30))   # stretches with closer keys
PAD=5
def lt(k):return LOOP[k][0]/30
def keys(k):
    """times of the rendered pictures; the spacing may change inside a shot"""
    if k in LOOP:n,m=LOOP[k];return [i*n/m/30 for i in range(m)]
    a,b=SHOT[k];a=max(0,a-PAD);b=min(FR-1,b+PAD);R=DENSE.get(k,[]);R=R if isinstance(R,list) else [R];T=[a]
    while T[-1]<b:x=T[-1];y=x+next((q for c,d,q in R if c<=x<d),STEP[k]);T.append(min([y]+[c for c,_,_ in R if x<c<y]))
    return [x/30 for x in T]
def fl(x):return math.floor(x)
# ---------------- S5 the peel: rubber rollers pull the front note up, the next one waits (loop, slow motion)
def S5():
    T=lt('S5');world('studio',.34,(.002,.005,.009),(.004,.012,.022),rot=60);st=dsteel();hs=steel('hs',(.62,.66,.70),(.10,.22));rb=rubber();R_=.27;L=R_*2*math.pi*8/6
    pf=lambda t:L*sm5((t/T)%1,.05,1.)+L*fl(t/T)                       # one note per turn
    b=block('blk',20,1.5,64,3);b.location=(0,.03,0)
    pm=paper(20,.12)
    for j in(-1,0,1):                                                 # travelling notes
        n=noteo('n%d'%j,pm,lambda x,y:.05*np.clip(y+.1,0,1)**2,nu=24,nv=20);move(n,lambda t,j=j:(lambda z:dict(loc=(0,.010-.004*(j+1)*0+(-.012 if z>0 else .004),NH/2+z),rot=(math.pi/2,0,0)))(min(3.6,max(0,pf(t)-L*j))))
    for x in(-.50,.50):
        o=roller('p%d'%(x>0),R_,.24,rb,hs);move(o,lambda t,x=x:dict(loc=(x,-R_-.02,NH*.80),rot=(-pf(t)/R_,0,0)))
        q=roller('u%d'%(x>0),.16,.20,rb,hs,12);move(q,lambda t,x=x:dict(loc=(x*.9,-.185,1.62),rot=(-pf(t)/.16,0,0)))
        q=roller('v%d'%(x>0),.16,.20,rb,hs,12);move(q,lambda t,x=x:dict(loc=(x*.9,.175,1.62),rot=(pf(t)/.16,0,0)))
    shaft(.06,-1.3,1.3,-R_-.02,NH*.80,hs);shaft(.045,-1.3,1.3,-.185,1.62,hs);shaft(.045,-1.3,1.3,.175,1.62,hs)
    box('fl',(2.1,2.2,.08),(0,.85,-.05),st,.015);[box('sd',(.09,2.2,1.5),(s*1.02,.85,.66),st,.02) for s in(-1,1)];box('lip',(2.1,.08,.20),(0,-.10,-.02),st,.02)
    box('gd',(2.1,.05,.80),(0,.12,1.16),clear('gd',(.5,.9,1.),.08),.01);box('bk',(3.4,.1,4),(0,2.3,1.2),dsteel('bk',(.10,.13,.17)),.01)
    [box('br',(.16,.5,.30),(s*1.16,-R_-.02+.02,NH*.80),st,.03) for s in(-1,1)];[screw((s*1.16,-R_-.29,NH*.80+d),hs) for s in(-1,1) for d in(-.08,.08)]
    glow((1.7,.03,.03),(0,-.13,.11),CY,4);glow((.03,.03,1.1),(-.93,-.02,1.05),CY,4);glow((.03,.03,1.1),(.93,-.02,1.05),CY,4)
    box('lbb',(.60,.03,.33),(-.50,-.268,.03),st,.012);quad('lb',.56,.288,(-.50,-.2845,.03),(math.pi/2,0,0),picture('lb',TEX+'b20.png',.3,.7))
    light((-2.2,-2.4,2.6),(0,0,.6),(1.2,1.2),150,(.80,.95,1));light((2.4,-1.6,.6),(0,0,.5),(.5,1.6),70,(.10,.75,1));light((0,-1.2,3.6),(0,0,1.0),(1.6,.5),90,(1,.93,.82))
    cassette(100,z=-1.18,y=.12,depth=1.6);cassette(10,z=-2.2,y=.12,depth=1.6)
    camera(lambda t:((1.15,-4.4,1.60),(.0,.05,.42),0),51);P('roll',(.62,-R_-.24,NH*.95));P('front',(-.20,0,.60));P('next',(-.62,.1,.58))
# ---------------- S6b the squeeze: seen along the shafts, one roller moves aside by a hair when paper comes (loop)
def gap6(t):
    """how far the measuring roller is pushed: 1 while a note is between the rollers"""
    T=lt('S6b');u=(t/T)%1;c=NH/(math.pi/3)/2;d=abs(u-.5);return 1-sm(d,c-.03,c+.03)
def S6b():
    T=lt('S6b');world('studio',.30,(.002,.005,.010),(.004,.014,.028),rot=20);st=dsteel();hs=steel('hs',(.62,.66,.70),(.09,.20));rb=rubber();R_=.5;L=math.pi/3
    z=lambda t,j:L*(t/T-.5+j);pm=paper(20,.10);em=paint('em',(.80,.95,.82),.6)
    for j in(-2,-1,0,1,2):
        n=noteo('n%d'%j,pm,None,nu=3,nv=3);n2=box('e%d'%j,(NW,.018,NH),(0,0,0),em,.003);n.parent=n2;n.rotation_euler=(math.pi/2,0,0);n.location=(0,-.0105,0);move(n2,lambda t,j=j:dict(loc=(NW/2-.10,0,z(t,j))))
    a=roller('A',R_,.34,rb,hs,18,.03);move(a,lambda t:dict(loc=(.10,-R_-.010,0),rot=(-L*t/T/R_,0,0)))
    G=lambda t:.055*gap6(t);b=roller('B',R_,.34,rb,hs,18,.03);move(b,lambda t:dict(loc=(.10,R_-.004+G(t),0),rot=(L*t/T/R_,0,0)))
    box('bk',(.1,6,7),(1.9,0,0),dsteel('bk',(.10,.14,.19),(60,60,2)),.01);shaft(.10,.25,1.9,-R_-.01,0,hs)
    arm=box('arm',(.12,.13,1.5),(0,0,0),dsteel('arm',(.55,.60,.66)),.05);move(arm,lambda t:dict(loc=(-.16,R_+G(t),.62)));pv=cyl('pv',.13,.10,(-.28,R_+.02,1.30),hs,.02,48,(0,math.pi/2,0))
    ax=cyl('ax',.10,.14,(0,0,0),hs,.02,40,(0,math.pi/2,0));move(ax,lambda t:dict(loc=(-.30,R_+G(t),0),rot=(0,math.pi/2,0)))
    ax2=cyl('ax2',.10,.14,(-.22,-R_-.01,0),hs,.02,40,(0,math.pi/2,0))
    # sensor head beside the arm: its light touches the moving arm
    sn=box('sn',(.22,.18,.28),(-.17,R_-.31,.59),dsteel('sn',(.05,.09,.13)),.04);glow((.015,.09,.17),(-.285,R_-.31,.59),CY,4);k=glow((.18,.015,.22),(-.17,R_-.205,.59),CY,6)
    for y in(-.13,.13):
        for zz,ln in((1.55,1.1),(-1.55,1.1)):box('gd',(1.7,.03,ln),(.75,y*1.0,zz),clear('gd%d'%random.randrange(10**6),(.45,.9,1.),.10),.01)
    glow((1.5,.02,.03),(.75,-.20,1.02),GR,3.5);glow((1.5,.02,.03),(.75,.22,-1.02),CY,3.5)
    light((-2.4,-1.6,1.8),(0,0,0),(.8,1.4),70,(.78,.93,1));light((-1.6,2.2,-.6),(0,.2,0),(.5,1.8),50,(.06,.70,1));light((.6,0,-2.6),(.3,0,0),(1,.6),46,(.15,1,.5));light((1.0,-2.6,.6),(.6,0,0),(.6,1.5),40,(1,.70,.35))
    light((-3.9,.5,2.0),(0,0,0),(1.8,1.2),230,(.80,.93,1));light((-3.4,-1.9,-1.4),(0,-.3,0),(1.0,1.2),110,(.10,.75,1));light((.9,-1.2,-1.6),(1.9,0,.2),(.5,1.6),120,(.03,.55,1));light((.9,1.4,1.8),(1.9,.2,.2),(.5,1.6),90,(.04,1,.45))
    camera(lambda t:((-4.6,-1.15,.62),(.10,.03,.10),0),66);P('note',(-.10,-.01,-.35));P('B',(-.12,R_*1.55,-.18));P('sens',(-.29,R_-.31,.59));P('A',(-.12,-R_*1.5,-.25))
# ---------------- S9 the electric eye: notes race through a cyan beam (loop, played so that a note crosses on every counted word)
def S9():
    T=lt('S9');world('studio',.26,(.002,.005,.010),(.003,.012,.026),rot=100);st=dsteel();hs=steel('hs',(.62,.66,.70),(.09,.20));rb=rubber();L=1.1;pm=paper(20,.10);r=L/2/math.pi
    for j in range(-3,6):n=noteo('n%d'%j,pm,lambda x,y:.03*np.cos(x*3.0)-.03+.012*np.sin(y*5),nu=14,nv=8);move(n,lambda t,j=j:dict(loc=(0,L*j-L*t/T,.02)))
    box('bed',(2.5,8,.10),(0,1.4,-.26),dsteel('bed',(.10,.14,.19)),.01)
    for x in(-.42,.42):box('blt',(.20,8,.035),(x,1.4,-.025),paint('blt',(.02,.05,.07),.35),.008)
    for y in(-1.45,1.15,2.6,4.0):
        shaft(.045,-1.25,1.25,y,r+.05,hs)
        for x in(-.42,.42):o=roller('r',r,.17,rb,hs,12);move(o,lambda t,x=x,y=y:dict(loc=(x,y,r+.05),rot=(2*math.pi*t/T,0,0)))
    [box('sd',(.12,8,.55),(s*1.20,1.4,.02),st,.02) for s in(-1,1)];[glow((.02,8,.025),(s*1.13,1.4,.20),CY,3) for s in(-1,1)]
    # the bridge with its eye
    box('br',(2.62,.40,.30),(0,0,.86),dsteel('br',(.16,.20,.25)),.05);[box('lg',(.16,.40,.95),(s*1.24,0,.40),st,.04) for s in(-1,1)];box('lens',(1.8,.16,.06),(0,0,.69),paint('ln',(.0,.02,.03),.12),.02);glow((1.7,.05,.02),(0,0,.655),CY,5)
    for x in(-.62,0,.62):cyl('beam',.013,.92,(x,0,-.24),emit('bm%d'%int(x*100),CY,7),0,12);cyl('eye',.07,.05,(x,0,-.215),hs,.01,32);cyl('ey2',.045,.06,(x,0,-.215),emit('ey%d'%int(x*100),CY,4),.0,24)
    [screw((s*1.0,-.20,.86),hs,.05) for s in(-1,1)];box('win',(.66,.02,.185),(0,-.203,.865),dsteel('win',(.10,.13,.17)),.006);quad('wi2',.62,.16,(0,-.2145,.865),(math.pi/2,0,0),picture('wi2',TEX+'eye.png',.3,1.5))
    light((-2.0,-2.6,2.6),(0,.2,0),(1.4,1.0),130,(.80,.95,1));light((0,2.6,2.4),(0,1.6,0),(2,.6),90,(.12,.75,1));light((2.6,-.4,1.3),(0,-.4,0),(.4,1.8),50,(.30,1,.55))
    box('wal',(6,.1,5),(0,6.2,1.5),dsteel('wal',(.10,.16,.22)),.01);light((0,4.6,2.8),(0,6.2,1.0),(3,.6),120,(.05,.45,1));[glow((.04,.03,2.6),(s*1.9,6.1,1.6),CY,3) for s in(-1,1)]
    camera(lambda t:((.62,-3.35,2.25),(.02,.10,.16),0),46);P('eye',(.62,-.05,.45));P('bridge',(-.75,-.2,.95));P('note',(-.2,-1.0,.05))
# ---------------- S8 too thick: the flap drops, the double dives into the red box
FT=(w_('l8',"that's")+.05,w_('l8','probably')+.30);DP=(B['S8']-.25,w_('l8','box')+.15)
def S8():
    world('studio',.26,(.004,.003,.006),(.016,.006,.012),rot=130);st=dsteel();hs=steel('hs',(.62,.66,.70),(.09,.20));rb=rubber();pm=paper(20,.12,True)
    Lm=[(-4,0,.9),(-2.5,0,.9),(-1.2,0,.9),(0,0,.9),(1.2,0,.9),(2.6,0,.9),(4,0,.9)];Ld=[(-4,0,.9),(-2.6,0,.9),(-1.2,0,.9),(-.55,0,.89),(-.08,0,.72),(.16,0,.32),(.20,0,-.12),(.16,0,-.55),(.02,0,-.86),(-.30,0,-1.06),(-.62,0,-1.10)]
    ca=path('ca',sample(Lm));cb=path('cb',sample(Ld));c0=-4
    a,b_=DP;S=[(a,-1.95),(FT[0],-.92),(FT[1],-.74),(w_('l8','drop')-.10,-.62),(w_('l8','drop')+.50,.70),(w_('l8','box'),1.80),(w_('l8','box')+.35,2.14),(END,2.16)]
    def pos(t):
        q=[p for p in S if p[0]<=t] or [S[0]];i=S.index(q[-1])
        if i>=len(S)-1:return S[-1][1]
        # smooth monotone path through the marks
        x=[p[0] for p in S];y=[p[1] for p in S];h=[x[k+1]-x[k] for k in range(len(x)-1)];d=[(y[k+1]-y[k])/h[k] for k in range(len(h))];m=[d[0]]+[0 if d[k-1]*d[k]<=0 else 2*d[k-1]*d[k]/(d[k-1]+d[k]) for k in range(1,len(d))]+[0];u=(max(t,x[0])-x[i])/h[i];return (2*u**3-3*u*u+1)*y[i]+(u**3-2*u*u+u)*h[i]*m[i]+(-2*u**3+3*u*u)*y[i+1]+(u**3-u*u)*h[i]*m[i+1]
    for k,(dx,dz) in enumerate(((0,.0),(-.085,.045))):n=ride(noteo('d%d'%k,pm,None,'short',28,4),cb);move(n,lambda t,dx=dx,dz=dz:dict(loc=(pos(t)+4+c0*0+dx,0,dz)))
    g0=w_('l8','never')-.25;n=ride(noteo('g',pm,None,'short',28,4),ca);move(n,lambda t:dict(loc=(4-2.6+4.6*sm(t,g0,g0+2.0)+.0,0,0)))
    V=lambda t:pos(t);r=.24
    for x in(-1.02,1.25):
        
        for zz,sg in((.9+r+.02,1),(.9-r-.012,-1)):
            cyl('sh',.05,2.4,(x,-1.2,zz),hs,.004,32,(-math.pi/2,0,0))
            for y in(-.45,.45):
                e=bpy.data.objects.new('e',None);bpy.context.collection.objects.link(e);o=roller('r',r,.22,rb,hs,12);o.parent=e;e.rotation_euler=(0,0,math.pi/2);e.location=(x,y,zz)
                f=(lambda t,sg=sg:dict(rot=(sg*1.7*(t-B['S8']),0,0)));move(o,f)
    # the flap: a comb of steel fingers on one shaft
    e=bpy.data.objects.new('flap',None);bpy.context.collection.objects.link(e);fm=dsteel('fm',(.75,.30,.24),(60,2,2))
    for y in(-.66,-.33,0,.33,.66):k=box('fg',(.78,.10,.045),(-.40,y,0),fm,.015);k.parent=e
    cyl('fs',.06,2.2,(.52,-1.1,.80),hs,.004,32,(-math.pi/2,0,0));move(e,lambda t:dict(loc=(.52,0,.80),rot=(0,-.02+(.62)*(sm5(t,*FT)-sm5(t,w_('l8','box'),w_('l8','box')+.5)),0)))
    # red box, clear walls, older rejects inside
    cl=clear('rb',(1.,.22,.18),.12);X0,X1,Z0,Z1=-1.02,.92,-1.34,-.16;xc=(X0+X1)/2;w=X1-X0
    box('f',(w,.03,Z1-Z0),(xc,-.92,(Z0+Z1)/2),cl,.0);box('b',(w,.05,Z1-Z0),(xc,.92,(Z0+Z1)/2),dsteel('rbk',(.42,.05,.05)),.01);[box('s',(.05,1.86,Z1-Z0),(x,0,(Z0+Z1)/2),dsteel('rs%d'%i,(.42,.05,.05)),.01) for i,x in enumerate((X0,X1))];box('u',(w+.1,1.95,.08),(xc,0,Z0-.03),st,.02)
    for z in(Z0,Z1):box('rm',(w+.10,.07,.07),(xc,-.94,z),dsteel('rm%d'%int(z*10),(.5,.09,.08)),.015)
    glow((w-.1,.025,.03),(xc,-.965,Z1-.075),RD,5);quad('lb',1.30,.312,(xc,-.985,Z1-.36),(math.pi/2,0,0),picture('lb',TEX+'reject.png',.35,.9))
    R=random.Random(5)
    for k in range(7):n=noteo('o%d'%k,pm,lambda x,y,k=k:.035*np.sin(x*4+k)+.03*np.cos(y*5+k),nu=14,nv=8);n.location=(xc-.10+R.uniform(-.14,.14),R.uniform(-.05,.05),Z0+.05+k*.022);n.rotation_euler=(R.uniform(-.05,.05),R.uniform(-.05,.05),math.pi/2+R.uniform(-.22,.22))
    box('bk',(7,.1,7),(0,1.35,0),dsteel('bk',(.10,.10,.14)),.01);box('fl',(8,8,.1),(0,-1.5,-1.50),dsteel('fl8',(.16,.10,.12),(2,2,2),(.12,.28)),0);light((0,-2.4,-1.2),(0,-1.6,-1.5),(2.4,.3),26,(1,.10,.06));[box('gl',(1.0,2.0,.03),(x,0,.865-.03),st,.008) for x in(-2.3,2.1)];glow((4,.02,.03),(0,1.27,1.35),CY,3);glow((4,.02,.03),(0,1.27,.25),RD,3)
    light((-1.8,-3.0,2.8),(0,0,.6),(1.4,1.2),170,(.70,.90,1));L1=light((.2,-1.6,-.1),(0,0,-1.0),(1.4,.4),60,(1,.06,.03));light((2.6,-1.8,1.0),(0,0,.4),(.5,1.6),60,(1,.25,.12));light((-2.8,-.6,-.2),(0,0,-.6),(.5,1.6),40,(1,.10,.06))
    light((-1.6,-1.8,2.0),(-.7,0,.8),(.8,.5),40,(.10,.75,1));c1,c2=w_('l8',"that's")-.10,w_('l8','drop')+.25
    camera(lambda t:(lerp(lerp((-1.75,-4.15,2.75),(-1.55,-4.05,2.60),sm(t,B['S8']-.2,c1+.3)),lerp((-1.0,-5.85,2.05),(-.75,-5.6,1.7),sm(t,c2-.6,E['S8'])),sm(t,c1,c2)),lerp((-.62,0,.62),(-.05,0,-.16),sm(t,c1,c2+.15))),46);de=bpy.data.objects.new('de',None);bpy.context.collection.objects.link(de);move(de,lambda t:dict(loc=(min(-.55,pos(t)),0,.93)));P('dbl',(.12,-.62,.02),de);P('flap',(-.55,-.6,0),e);P('box',(xc+.5,-.95,-.75))

# ---------------- S1 restricted: two heavy doors, behind them a staircase of money boxes
def openbox(den,notes=None,y=0,z=0,k=0,depth=1.5,parent=None,label=True,g=3.5):
    """drawer without a lid: the notes can be seen from above"""
    e=bpy.data.objects.new('box',None);bpy.context.collection.objects.link(e);st=dsteel('ob%d'%random.randrange(10**6),(.30,.34,.40));W=1.90;H=.80
    L=[box('bo',(W,depth+.16,.05),(0,depth/2,.025),st,.012)]+[box('sd',(.07,depth+.16,H),(s*(W/2-.035),depth/2,H/2),st,.014) for s in(-1,1)]+[box('bk',(W,.07,H),(0,depth+.05,H/2),st,.012),box('fr',(W,.05,.36),(0,-.07,.18),st,.012),box('fc',(W-.14,.02,H-.36),(0,-.06,.36+(H-.36)/2),clear('ocl%d'%random.randrange(10**6),tuple(.4+.6*q for q in TINT[den]),.06),0)]
    b=block('obk',notes or den,depth*.93,int(46*depth),seed=11+k);b.location=(0,.0,.07);L.append(b)
    if label:q=quad('lb',.56,.288,(0,-.10,.18),(math.pi/2,0,0),picture('ol%d'%random.randrange(10**6),TEX+'b%d.png'%den,.35,.55));L.append(q)
    L.append(glow((W-.2,.02,.022),(0,-.10,.375),TINT[den],g));[setattr(o,'parent',e) for o in L];return e
DO=(.12,1.25)
def S1():
    world('studio',.22,(.004,.002,.004),(.012,.004,.006),rot=40);st=dsteel('ds',(.26,.28,.32));hs=steel('hs',(.62,.66,.70),(.10,.22))
    for k in range(4):e=openbox(20,k=k);move(e,lambda t,k=k:dict(loc=(0,-.62*k*sm5(t,.35+.10*k,1.75+.10*k),(3-k)*.92)))
    [box('rl',(.10,2.6,4.2),(s*1.10,.4,1.9),st,.02) for s in(-1,1)];[glow((.02,.03,3.8),(s*1.03,-.93,1.9),CY,4) for s in(-1,1)];box('bk',(5,.1,8),(0,2.2,2),dsteel('bk',(.10,.14,.20)),.01);box('fl',(8,9,.1),(0,-1,-.10),dsteel('fl',(.10,.11,.14),(3,3,3),(.10,.25)),.0)
    hz=picture('hz',TEX+'hazard.png',.4,.25)
    for s in(-1,1):
        d=box('door',(1.9,.16,5.4),(0,0,0),st,.03);K=[quad('hz',.20,5.2,(-s*.82,-.09,0),(math.pi/2,0,0),hz),box('p1',(1.25,.05,1.9),(s*.14,-.10,1.25),dsteel('dp%d'%s,(.18,.20,.24)),.05),box('p2',(1.25,.05,1.9),(s*.14,-.10,-1.0),dsteel('dq%d'%s,(.18,.20,.24)),.05),glow((.035,.03,5.1),(-s*.675,-.10,0),RD,6)]
        for x in(-.40,.40):
            for z in(-1.85,-.15,.40,2.1):K.append(screw((x+s*.14,-.13,z),hs,.055))
        [setattr(q,'parent',d) for q in K];move(d,lambda t,s=s:dict(loc=(s*(.955+1.50*sm5(t,*DO)+.02*math.sin(t*60)*(t<DO[0]+.1)),-2.75,2.1)))
    q=quad('sg',1.8,.264,(0,-3.02,3.86),(math.pi/2-.10,0,0),picture('sg',TEX+'restricted.png',.4,1.5));bb=box('sb',(1.94,.10,.38),(0,-2.95,3.86),st,.03,rot=(-.10,0,0))
    light((-1.6,-5.6,4.6),(0,-1,1.6),(1.4,1.4),240,(.85,.93,1));light((0,-1.2,5.0),(0,-1.0,1.6),(2.2,1.4),200,(.55,1,.72));[light((s*2.4,-4.6,2.4),(0,-2.7,2.0),(.3,2.4),70,(1,.05,.02)) for s in(-1,1)];light((0,-3.6,.4),(0,-1.2,.9),(2,.4),40,(.05,.7,1))
    camera(lambda t:(lerp((0,-9.9,4.5),(.10,-8.7,4.6),sm(t,-.5,4.9)),lerp((0,-1.2,1.95),(0,-1.0,1.72),sm(t,0,4.9))),52);P('box',(-.55,-.12,.55),bpy.data.objects['box'])
# ---------------- S1b the blind spot: 20 and 100, one line of light, same answer
SC=(w_('l1b','kind')-.15,w_('l1b','hundred')+.25)
def S1b():
    world('studio',.42,(.003,.004,.008),(.006,.016,.030),rot=70);a,b=B['S1b'],E['S1b']
    for k,(d,z) in enumerate(((20,.60),(100,-.40))):n=noteo('n%d'%d,paper(d,.16),lambda x,y,k=k:.05*np.cos(x*3.2+k)+.02*np.sin(y*4),nu=30,nv=12);move(n,lambda t,k=k,z=z:dict(loc=(0,.05*k,z+.012*math.sin(t*2+k*2)),rot=(math.pi/2-.10+.05*math.sin(t*1.3+k),.02*math.sin(t*1.1+k*2),(-.16+.24*(t-a)/(b-a))*(1 if k==0 else -1))))
    g=bpy.data.objects.new('line',None);bpy.context.collection.objects.link(g);move(g,lambda t:dict(loc=(0,-.24,1.15-2.25*sm(t,*SC))));P('barl',(-1.3,0,0),g);P('barr',(1.3,0,0),g)
    st=dsteel('w',(.09,.13,.19));box('w',(8,.1,8),(0,2.2,0),st,.01);[box('rb',(.16,.2,8),(x,2.05,0),dsteel('rb%d'%i,(.14,.20,.28)),.04) for i,x in enumerate((-1.5,-.75,0,.75,1.5))];light((0,1.0,-2.6),(0,2.2,.4),(3,.4),130,(.04,.45,1));light((.2,1.0,2.8),(0,2.2,.3),(3,.4),90,(.9,.25,.02))
    light((-2.0,-3.4,2.2),(0,0,0),(1.4,1.4),150,(1,.97,.92));light((2.6,-1.6,-.6),(0,0,0),(.5,1.8),60,(.25,.75,1));camera(lambda t:(lerp((.35,-5.55,.30),(-.25,-5.05,.10),sm(t,a-.3,b+.3)),(0,0,.0)),52);P('n20',(.45,.20,0),bpy.data.objects['n20']);P('n100',(.45,.20,0),bpy.data.objects['n100'])
# ---------------- S2 the whole machine opens
def S2():
    a,b=B['S2'],E['S2'];o1=(w_('l2',"let's")-.35,w_('l2','up')+.35);world('studio',.30,(.002,.004,.010),(.006,.018,.040),rot=30);st=dsteel('ds',(.26,.30,.36));sh=paint('sh',(.02,.07,.17),.28,3);hs=steel('hs',(.62,.66,.70),(.10,.22));rb=rubber();W=2.5
    box('back',(W,.10,5.6),(0,2.3,2.8),st,.02);[box('sd',(.12,2.5,5.6),(s*W/2,1.1,2.8),sh,.05) for s in(-1,1)];box('tp',(W+.12,2.6,.14),(0,1.1,5.66),sh,.05);box('bt',(W+.3,2.9,.18),(0,1.05,-.06),st,.04)
    for i,d in enumerate((20,10,50,100)):cassette(d,z=.12+i*.95,y=.10,depth=1.5)
    for y,z in((.15,4.35),(.75,4.35),(.15,4.85)):
        shaft(.045,-1.1,1.1,y,z,hs)
        for x in(-.5,.5):o=roller('r',.17,.18,rb,hs,12);move(o,lambda t,x=x,y=y,z=z:dict(loc=(x,y,z),rot=(-t*2.0,0,0)))
    box('dk',(2.2,1.6,.05),(0,.9,4.10),st,.01);[glow((.03,.03,5.2),(s*1.15,-.10,2.8),CY,4) for s in(-1,1)];glow((2.2,.03,.03),(0,-.05,5.5),CY,4);glow((2.2,.03,.03),(0,-.05,4.05),GR,3)
    n=noteo('n',paper(20,.3),lambda x,y:.03*np.cos(x*3));n.location=(0,.35,4.56)
    # upper door with screen, keys and slot; lower safe door
    U=bpy.data.objects.new('U',None);bpy.context.collection.objects.link(U);D=bpy.data.objects.new('D',None);bpy.context.collection.objects.link(D);h=W/2
    L=[box('uf',(W,.14,2.2),(h,-.07,0),sh,.06),box('sc0',(1.6,.05,1.0),(h,-.15,.45),paint('bz',(.01,.012,.016),.2),.04),quad('scr',1.44,.86,(h,-.182,.45),(math.pi/2,0,0),picture('scr',TEX+'screen0.png',.2,1.6)),box('sl',(1.5,.06,.20),(h,-.15,-.72),paint('sl',(.01,.012,.016),.2),.03),glow((1.4,.02,.025),(h,-.19,-.60),GR,5)]+[box('ky',(.15,.05,.10),(h-.24+.24*(i%3),-.16,-.18-.14*(i//3)),hs,.012) for i in range(9)]
    for q in L:q.parent=U
    L=[box('lf',(W,.16,3.3),(h,-.08,0),st,.06),box('lp',(W-.5,.05,2.7),(h,-.17,0),sh,.06),glow((W-.6,.02,.03),(h,-.20,1.25),CY,4)]
    for q in L:q.parent=D
    move(U,lambda t:dict(loc=(-h,-.12,4.50),rot=(0,0,-1.95*sm5(t,*o1))));move(D,lambda t:dict(loc=(-h,-.12,1.72),rot=(0,0,-2.05*sm5(t,o1[0]+.15,o1[1]+.15))))
    box('fl',(30,30,.1),(0,0,-.22),dsteel('fl',(.10,.12,.16),(2,2,2),(.08,.22)),0);box('wl',(20,.1,12),(0,6,5),dsteel('wl',(.05,.09,.16)),0);light((0,4.4,1.0),(0,6,3),(6,.6),420,(.03,.35,1));[box('co',(.3,.3,12),(x,5.6,5),dsteel('co%d'%i,(.08,.14,.24)),.05) for i,x in enumerate((-3.6,-1.9,1.9,3.6))]
    light((-4,-6,7),(0,0,3),(2,2),520,(.90,.95,1));light((4.6,-3,3),(0,0,3),(.6,4),240,(.10,.65,1));light((.8,-2.6,5.0),(0,.2,3.0),(1.4,1.2),190,(.92,1,.95));light((.6,-2.2,.6),(0,.2,1.6),(1.4,.8),110,(.45,1,.75))
    camera(lambda t:(lerp((3.6,-12.6,4.6),(1.9,-9.4,4.3),sm(t,a-.2,b+.3)),lerp((.1,0,2.65),(-.05,0,2.75),sm(t,a,b))),46);P('scr',(h,-.2,.45),U)
# ---------------- S3 the order
KEY=w_('l3','$100')+.10
def S3():
    a,b=B['S3'],E['S3'];world('studio',.40,(.002,.004,.009),(.005,.014,.028),rot=50);st=dsteel('ds',(.20,.23,.28),(60,1.5,60));sh=paint('sh',(.02,.06,.14),.26,4);hs=steel('hs',(.50,.54,.60),(.12,.25))
    box('pad',(3.4,2.6,.16),(0,0,-.10),sh,.06);box('pl',(1.75,1.75,.05),(-.02,.0,.0),st,.05);N='1234567890XK'
    order=['1','2','3','4','5','6','7','8','9','X','0','OK']
    for i,k in enumerate(order):
        x=-.52+.52*(i%3);y=.60-.40*(i//3);e=bpy.data.objects.new('k'+k,None);bpy.context.collection.objects.link(e);c=box('kc',(.44,.32,.14),(0,0,0),paint('kp'+k,{'OK':(.0,.42,.16),'X':(.55,.02,.03)}.get(k,(.05,.06,.075)),.30),.035,3);q=quad('kt',.40,.30,(0,0,.0712),(0,0,0),picture('kt'+k,TEX+f'k_{k}.png',.35,.55));c.parent=e;q.parent=e
        f=(lambda t,x=x,y=y,p=(k=='OK'):dict(loc=(x,y,.10-(.075*(sm5(t,KEY-.12,KEY)-sm5(t,KEY+.22,KEY+.45)) if p else 0))));move(e,f)
    kg=glow((1.9,.03,.03),(-.02,.93,.03),CY,4);[glow((.03,1.8,.03),(x,0,.03),CY,4) for x in(-.93,.89)]
    # screen stands behind the keys
    box('sf',(3.6,.2,2.6),(0,1.55,1.30),sh,.08,rot=(-.20,0,0));box('sb',(2.05,.08,1.45),(0,1.42,1.18),paint('bz',(.01,.012,.016),.18),.05,rot=(-.20,0,0))
    for i in(0,1):
        q=quad('scr%d'%i,1.90,1.30,(0,0,0),(0,0,0),picture('scr%d'%i,TEX+f'screen{i+1}.png',.15,1.5));move(q,lambda t,i=i:dict(loc=(0,(1.372 if (t>=KEY+.06)==(i==1) else 1.45),1.185),rot=(math.pi/2-.20,0,0)))
    light((-1.8,-2.4,2.8),(0,0,0),(1.2,1.2),120,(1,.97,.93));light((2.2,-.4,1.2),(0,0,.1),(.5,1.6),50,(.15,.72,1));light((0,.9,1.1),(0,-.2,0),(1.8,.5),26,(.10,.70,1))
    camera(lambda t:(lerp((-.75,-3.5,2.75),(.10,-2.95,2.25),sm(t,a-.2,b+.2)),lerp((-.02,.45,.42),(.0,.50,.46),sm(t,a,b))),40);P('ok',(0,0,.08),bpy.data.objects['kOK']);P('scr',(0,1.35,1.2))
# ---------------- S4 each box one kind of bill
def S4():
    a,b=B['S4'],E['S4'];world('studio',.28,(.002,.005,.010),(.004,.012,.024),rot=80);st=dsteel();hs=steel('hs',(.62,.66,.70),(.09,.20))
    for i,d in enumerate((20,10,50,100)):cassette(d,z=i*1.06,depth=1.6);[screw((s*.88,-.09,i*1.06+.46),hs,.04) for s in(-1,1)]
    [box('rl',(.12,2.0,6),(s*1.03,.8,2),st,.02) for s in(-1,1)];[glow((.022,.03,6),(s*.985,-.24,2),CY,3.5) for s in(-1,1)]
    g=glow((1.92,.02,.05),(0,-.10,.985),(.05,1,.30),7);h=glow((1.92,.02,.05),(0,-.10,-.02),(.05,1,.30),7);t0=w_('l4','just')
    for q,z in((g,.985),(h,-.02)):move(q,lambda t,z=z:dict(loc=(0,-.13+(.6 if t<t0 else 0),z)))
    l=light((0,-1.7,.5),(0,0,.46),(1.8,.8),0.1,(.35,1,.55));move(l,lambda t:dict(loc=(0,-1.7-(60 if t<t0 else 0),.5),rot=(math.pi/2,0,0)));l.data.energy=60
    box('bw',(4,.1,9),(0,1.95,1.5),dsteel('bw',(.08,.12,.17)),0)
    box('ub',(2.18,2,1.5),(0,.86,-.86),st,.05);[glow((1.5,.02,.05),(0,-.15,-.42-.16*k),CY,2.2-.35*k) for k in range(5)];[screw((s*.92,-.14,z),hs,.05) for s in(-1,1) for z in(-.3,-1.2)];light((-2.4,-3.2,4.6),(0,0,2.2),(1.2,1.2),190,(.90,.96,1));light((2.6,-2.0,1.2),(0,0,1.4),(.5,2.4),90,(.12,.70,1));light((-1.6,-2.6,-.4),(0,0,.4),(1,1),70,(1,.92,.85))
    camera(lambda t:(lerp((1.8,-5.1,4.1),(1.05,-4.5,1.45),sm(t,a-.45,b-.35)),lerp((0,.1,2.45),(0,.1,.66),sm(t,a-.45,b-.35))),46);P('b20',(.35,-.08,.50));P('b10',(.35,-.08,1.55));P('b50',(.35,-.08,2.62))

# ---------------- S6a two notes as one, seen from the edge
def sheet_(name,den,curl,nu=60,nv=26,th=.012):
    o=noteo(name,paper(den,.10),curl,nu=nu,nv=nv);m=o.modifiers.new('s','SOLIDIFY');m.thickness=th;m.offset=0;m.use_rim=True;o.data.materials.append(paint('rim'+name,(.93,.97,.88),.7).m);m.material_offset_rim=1;return o
def S6a():
    a,b=B['S6a'],E['S6a'];world('studio',.36,(.004,.004,.008),(.016,.012,.010),rot=50)
    lo=sheet_('lo',20,lambda x,y:.030*np.sin(x*4+.4)+.05*x*x);hi=sheet_('hi',20,lambda x,y:.030*np.sin(x*4+.4)+.05*x*x+.020+.42*np.clip(x+.06,0,1)**2*(1.15-1.0*(y+.5))+.05*np.clip(-.30-x,0,1))
    move(hi,lambda t:dict(loc=(0,.006,0),rot=(0,-.03+.030*math.sin((t-a)*3.4),.012)))
    box('bed',(8,8,.1),(-1,1,-.30),paint('bed',(.05,.15,.22),.34,3),0);box('wl',(.1,10,5),(-3.6,1,1),dsteel('wl',(.10,.14,.20)),0);hs=steel('hs',(.62,.66,.70),(.09,.20));rb=rubber()
    for y,z in((.72,.36),(.72,-.02)):
        shaft(.05,-3,1.4,y,z,hs)
        for x in(-1.9,-.95,.0):o=roller('r',.17,.20,rb,hs,12);o.location=(x,y,z)
    glow((5,.03,.03),(-1.2,1.02,.62),AM,5);glow((5,.03,.03),(-1.2,-1.0,-.23),CY,4)
    light((1.9,-1.9,1.3),(.4,-.1,.05),(.7,.7),62,(1,.96,.90));light((1.9,.9,.5),(.5,0,.1),(.3,.8),40,(1,.42,.08));light((.2,-1.7,.2),(0,-.2,0),(1.2,.3),30,(.08,.70,1));light((-2.6,.2,1.9),(-3.6,.8,.6),(.4,3),110,(1,.28,.04));light((-1.2,-1.6,1.4),(-.4,-.6,-.3),(1,1),110,(.15,.65,1));glow((.03,3,.03),(1.15,-1.2,-.235),CY,3)
    camera(lambda t:(lerp((2.05,-1.35,.62),(1.80,-1.42,.44),sm(t,a-.3,b+.3)),lerp((.36,-.10,.12),(.42,-.12,.14),sm(t,a,b))),50);P('hi',(.60,-NH/2,.24),hi);P('lo',(.66,-NH/2,.06),lo);P('stuck',(-.10,-NH/2,.03))
# ---------------- S7 a tenth of a millimetre: polished anvils close on the edge of one note (hugely enlarged)
CL=(w_('l7','about')-.15,w_('l7','tenth')+.10)
def S7():
    a,b=B['S7'],E['S7'];world('studio',.42,(.002,.005,.010),(.004,.016,.030),rot=20);hs=steel('hs',(.60,.64,.69),(.07,.16),None,5,.02);T_=.34
    m=Mat('fib');v=m.co((3.0,1.2,9));n=m.noise(7,8,.72,.8,v);n2=m.noise(26,5,.7,.4);m.set(Base_Color=m.ramp(n,[(.28,(.50,.62,.42)),(.5,(.84,.92,.68)),(.75,(.99,1.,.86))]),Roughness=.85,Normal=m.bump(m.math('ADD',n,m.math('MULTIPLY',n2,.4)),.9,.05))
    e=bpy.data.objects.new('nt',None);bpy.context.collection.objects.link(e);s=box('nb',(T_,2.6,4.6),(0,1.3,-1.55),m,.035,3);s.parent=e
    for i,sx in enumerate((-1,1)):
        q=obj('fc%d'%i,[(sx*(T_/2+.004),y,z) for y,z in((-.0,-3.85),(2.6,-3.85),(2.6,.75),(-.0,.75))],[(0,1,2,3)],paper(20,.10),False,uv=[(.35,.0),(.62,.0),(.62,1.),(.35,1.)]);q.parent=e
    R=random.Random(3);fb=paint('fb',(.92,.96,.84),.8)
    from lib import tube
    for k in range(70):                                               # loose paper fibres on the cut edge
        y=R.uniform(-.03,.05);x=R.uniform(-T_/2,T_/2);z=R.uniform(-2.2,.78);a1=R.uniform(0,6.28);l=R.uniform(.03,.10);t_=tube('f%d'%k,[(x,y,z),(x+l*.4*math.cos(a1),y-l*.35,z+l*.4*math.sin(a1)),(x+l*math.cos(a1),y-l*R.uniform(.1,.5),z+l*math.sin(a1))],R.uniform(.002,.0042),fb,8);t_.parent=e
    move(e,lambda t:dict(loc=(0,0,.05*math.sin((t-a)*.9))))
    for sx in(-1,1):
        an=cyl('an%d'%(sx>0),.62,3.4,(0,0,0),hs,.05,128,(0,sx*math.pi/2,0),None,4);sl=cyl('sl%d'%(sx>0),.86,2.2,(0,0,0),dsteel('sl%d'%sx,(.10,.13,.17),(60,60,2)),.06,128,(0,0,0));sl.parent=an;sl.location=(0,0,1.05)
        for k in range(4):r=torus('ri%d'%k,.862,.012,(0,0,0),emit('ri%d%d'%(k,sx>0),CY,2.6) if k==0 else hs,(0,0,0),96,8);r.parent=an;r.location=(0,0,1.16+.16*k)
        move(an,lambda t,sx=sx:dict(loc=(sx*(T_/2+.012+(.62 if sx>0 else .22)*(1-sm5(t,*CL))),.52,-.10),rot=(0,sx*math.pi/2,0)))
    box('bk',(14,.1,14),(0,5,0),dsteel('bk',(.08,.13,.19)),0);light((-2,3.6,-2.4),(0,5,.4),(3,.6),260,(.04,.50,1));light((2.4,3.4,2.6),(0,5,.6),(3,.6),160,(.06,1,.45))
    light((-1.8,-3.4,2.9),(-.6,.1,0),(2.6,1.0),260,(1,.97,.92));light((2.0,-3.4,2.2),(.8,0,0),(2.4,.8),190,(.85,.95,1));light((2.8,-1.8,-1.2),(0,.3,-.1),(1.6,.8),110,(.10,.72,1));light((-2.4,-.6,-1.8),(0,.4,-.2),(.6,1.4),50,(.2,1,.55))
    camera(lambda t:(lerp((2.1,-4.5,1.35),(1.15,-4.0,.85),sm(t,a-.3,b+.3)),lerp((0,.2,.04),(0,.2,.0),sm(t,a,b))),56);P('l',(-T_/2,-.01,-.10));P('r',(T_/2,-.01,-.10));P('edge',(0,-.02,.30))
# ---------------- the pay-out slot, used for S10, S13b/S14 and S17
def slot(gc=GR,shut=None,tray=True):
    st=dsteel('ps',(.20,.25,.32),(1.5,60,60),(.20,.38));sh=paint('sh',(.02,.065,.15),.28,4);hs=steel('hs',(.62,.66,.70),(.09,.20));W,H=1.95,.46
    box('pt',(9,.22,4.0),(0,.11,H+2.0),sh,.03);box('pb',(12,.22,24.0),(0,.11,-12),sh,.03);box('pk',(2.9,.10,1.9),(0,-.03,-1.55),st,.05);[glow((1.9,.02,.035),(0,-.095,-.95-.18*k),gc,2.6-.4*k) for k in range(5)];[box('ps',(3.6,.22,H+.1),(s*(W/2+1.8),.11,H/2),sh,.0) for s in(-1,1)]
    [box('fz',(W+.42,.10,.10),(0,-.04,z),st,.03) for z in(-.10,H+.10)];[box('fs',(.10,.10,H+.30),(s*(W/2+.16),-.04,H/2),st,.03) for s in(-1,1)]
    glow((W+.10,.03,.032),(0,-.085,H+.045),gc,5);glow((W+.10,.03,.032),(0,-.085,-.045),gc,5);[glow((.032,.03,H+.10),(s*(W/2+.055),-.085,H/2),gc,5) for s in(-1,1)]
    box('in',(W+.3,1.8,.04),(0,1.1,-.02),dsteel('in',(.12,.14,.18)),0);box('in2',(W+.3,.05,.9),(0,2.0,.2),dsteel('in2',(.12,.14,.18)),0)
    [box('gl',(.05,1.5,.30),(s*(W/2-.02),.95,.15),emit('gl%d'%(s>0),CY,1.4),0) for s in(-1,1)]
    if shut:s=box('shut',(W+.12,.05,H+.10),(0,0,0),steel('shm',(.50,.55,.62),(.14,.28),(1.5,50,50)),.012);k=box('shb',(W+.12,.02,.05),(0,-.03,-H/2+.02),paint('shp',(1.,.62,.02),.4),.0);k.parent=s;move(s,lambda t:dict(loc=(0,.075,H/2+(H+.02)*shut(t))))
    if tray:D_=tray if tray>1 else 1.0;box('tr',(2.5,D_,.10),(0,-.02-D_/2,-.26),st,.04);box('tl',(2.5,.07,.12),(0,-D_,-.262),st,.03);glow((2.3,.025,.03),(0,-D_-.045,-.262),gc,3)
    [screw((s*1.55,-.02,z),hs,.06) for s in(-1,1) for z in(-.62,1.15)];return st,sh,hs
def S10():
    a,b=B['S10'],E['S10'];world('studio',.32,(.002,.006,.008),(.004,.016,.020),rot=60);t0=w_('l10','shutter')-.12;t1=w_('l10','opens')+.12
    st,sh,hs=slot(GR,lambda t:sm5(t,t0,t1));pm=paper(20,.12);t2,t3=t1-.05,w_('l10','$100')+.10
    for k in range(5):n=noteo('n%d'%k,pm,lambda x,y,k=k:.02*np.cos(x*3)+.03*np.clip(-y,0,1)**2*-1,nu=22,nv=10);move(n,lambda t,k=k:dict(loc=(.018*(k-2),1.0-1.42*sm5(t,t2+.03*(4-k),t3+.03*(4-k))-.045*(4-k)*sm(t,t2,t3),.10+.020*k),rot=(.05*sm(t,t2,t3),0,.018*(k-2))))
    light((-2.0,-3.0,2.4),(0,0,.1),(1.2,1.2),130,(1,.97,.93));light((2.6,-1.6,.6),(0,0,.2),(.5,1.6),70,(.12,1,.45));light((0,-1.2,2.0),(0,-.4,0),(1.8,.4),40,(.6,1,.75));light((-2.4,-1.4,-1.6),(0,0,-.6),(1.2,.5),50,(.08,.6,1))
    camera(lambda t:(lerp((1.75,-4.6,1.75),(.75,-3.9,1.55),sm(t,a-.3,b+.3)),lerp((.02,-.1,.24),(-.02,-.25,.16),sm(t,a,b))),37);P('note',(.2,-.30,.02),bpy.data.objects['n4']);P('shut',(-.70,-.10,.40))
# ---------------- S11 the number nobody read
def S11():
    a,b=B['S11'],E['S11'];world('studio',.30,(.002,.005,.010),(.004,.012,.024),rot=80);n=noteo('n',paper(20,.10),lambda x,y:.045*np.cos(x*3.4+.5)+.012*np.sin(y*6),nu=60,nv=24);n.rotation_euler=(0,0,.0)
    box('bed',(6,6,.1),(0,1,-.22),dsteel('bed',(.09,.13,.18),(60,2,60),(.12,.28)),0);[box('blt',(.24,6,.05),(x,1,-.10),paint('blt%d'%i,(.012,.03,.045),.32),.01) for i,x in enumerate((-.95,-.30,.35,1.0))]
    # the eye only ever touches the edge
    box('hd',(3.6,.26,.24),(0,.66,.44),dsteel('hd',(.16,.20,.26)),.05);glow((3.0,.04,.02),(0,.58,.315),CY,4);cyl('bm',.012,.62,(.60,.37,-.20),emit('bm',CY,8),0,12);cyl('ey',.05,.05,(.60,.37,-.17),emit('ey',CY,5),0,24);cyl('bm2',.012,.62,(-.60,.37,-.20),emit('bm2',CY,8),0,12)
    light((-1.6,-1.8,2.0),(.3,0,0),(1.0,1.0),70,(1,.97,.92));light((2.4,-.4,.7),(.4,0,0),(.4,1.4),44,(.25,1,.55));light((.2,1.2,.5),(.4,.2,0),(1.6,.3),20,(.05,.72,1))
    camera(lambda t:(lerp((-.60,-1.75,1.05),(.74,-1.50,1.25),sm(t,a-.4,b+.2)),lerp((-.05,.02,0),(.50,.03,0),sm(t,a-.3,b))),38);P('num',(.46,-.02,.03));P('eye',(.60,.37,.17))
# ---------------- S12 / S13a a person fills a box: right notes, then wrong notes
def fill(lab,den,t0,t1,cam,bad=False):
    world('studio',.32,(.003,.004,.008),(.010,.012,.020),rot=50 if not bad else 200);st=dsteel();e=openbox(lab,den,label=True,g=3.5)
    for c in list(e.children):                                        # the pack inside comes in from above
        if c.name.startswith('obk'):g=c
    g.parent=None;move(g,lambda t:dict(loc=(.012*math.sin(t*2.2)*(1-sm(t,t0,t1)),.0,.07+1.24*(1-sm5(t,t0,t1))),rot=(0,0,.03*(1-sm(t,t0,t1)))))
    bd=box('band',(NW+.03,.26,NH+.02),(0,.70,NH/2),paint('band',(.95,.95,.92),.6),.004);bd.parent=g
    q=quad('LB',1.30,.67,(0,-.13,.40),(math.pi/2,0,0),picture('LB',TEX+'b%d.png'%lab,.35,.6));box('lbb',(1.38,.05,.75),(0,-.10,.40),st,.03)
    k=AM if bad else GR;[glow((.03,1.5,.03),(s*.99,.70,.80),k,4) for s in(-1,1)];box('bnch',(9,9,.1),(0,1,-.06),dsteel('bn',(.12,.14,.18),(3,60,60),(.12,.28)),0);box('wl',(12,.1,8),(0,3.6,2),dsteel('wl',(.08,.12,.18)),0)
    for i,(x,d) in enumerate(((-2.15,100),(2.15,20))):o=openbox(d,k=3+i);o.location=(x,.55,0)
    light((0,2.6,.6),(0,3.6,2.2),(5,.5),200,(1,.30,.04) if bad else (.05,.60,1));light((-2.2,-2.8,3.2),(0,.4,.6),(1.4,1.4),190,(1,.96,.90));light((2.8,-1.0,1.6),(0,.4,.7),(.5,1.8),80,(1,.45,.10) if bad else (.15,1,.50));light((0,.6,3.6),(0,.6,.6),(1.2,1.2),70,(.85,.95,1))
    camera(cam,46);P('lab',(-.30,-.14,.62));P('pack',(.40,.35,NH),g);P('pf',(-.15,-.01,NH*.75),g)
def S12():a,b=B['S12'],E['S12'];fill(20,20,a+.15,w_('l12','filled')+.45,lambda t:(lerp((1.50,-4.5,2.8),(.70,-4.0,2.35),sm(t,a-.3,b+.3)),(0,.25,lerp((1.02,),(.72,),sm(t,a,b-.6))[0])))
def S13a():a,b=B['S13a'],E['S13a'];fill(10,100,w_('l13','someone')-.25,w_('l13','where')+.30,lambda t:(lerp((-1.70,-4.4,3.1),(-.55,-3.9,2.4),sm(t,a-.3,b+.3)),(0,.25,lerp((1.05,),(.68,),sm(t,a+1,b-.6))[0])),True)
# ---------------- S13b hundreds pour out (S14 plays it backwards)
SP=[(w_('l13','so')+.05+.27*k) for k in range(9)]
def S13b():
    a,b=B['S13b'],E['S13b'];world('studio',.30,(.006,.004,.004),(.020,.010,.006),rot=60);slot(AM,None);pm=paper(100,.14);R=random.Random(8);T=[(R.uniform(-.24,.24),R.uniform(-.80,-.42)-.022*k,R.uniform(-.42,.42)) for k in range(9)]
    for k in range(9):
        n=flexible(noteo('n%d'%k,pm,lambda x,y:.008*np.cos(x*3),nu=24,nv=10),lambda x,y,k=k:.085*np.cos(x*3.4+k)+.035*np.sin(y*4+k));tx,ty,rz=T[k]
        def f(t,k=k,tx=tx,ty=ty,rz=rz):
            u=min(1,max(0,(t-SP[k])/.95));q=u*u*(3-2*u);z1=-.19+.026*k;fall=sm(u,.42,1.);return dict(loc=(tx*q,1.05+(ty-1.05)*q,.16*(1-fall)+z1*fall+.10*math.sin(math.pi*min(1,u*1.15))*(u<.87)),rot=(.42*math.sin(math.pi*u)*(1 if k%2 else -.7),.16*math.sin(math.pi*u)*(k%3-1),rz*q),flex=math.sin(math.pi*u)**1.5)
        move(n,f)
    light((2.0,-3.0,2.4),(0,-.3,.1),(1.2,1.2),130,(1,.95,.88));light((-2.6,-1.6,.6),(0,-.2,.2),(.5,1.6),80,(1,.32,.03));light((0,-1.4,2.0),(0,-.5,0),(1.8,.4),46,(1,.70,.35));light((2.4,-1.4,-1.6),(0,0,-.6),(1.2,.5),46,(.6,.10,1))
    camera(lambda t:(lerp((-1.65,-4.5,2.35),(-.85,-4.3,2.05),sm(t,a-.3,b+.3)),(0,-.38,.0)),40);P('slot',(-.75,-.12,.44))
# ---------------- S15 six is six: three of them turn over
FL=[w_('l15','only')-.30+.16*k for k in range(3)];DENSE['S15']=(int((FL[0]-.05)*30),int((FL[2]+.85)*30),1)
S15P=[(-.84,.78),(.84,.78),(-.84,0),(.84,0),(-.84,-.78),(.84,-.78)]
def S15():
    a,b=B['S15'],E['S15'];world('studio',.36,(.003,.004,.008),(.006,.012,.020),rot=60);gl=Mat('blk');gl.set(Base_Color=(.004,.006,.010),Roughness=.10,Coat_Weight=1.,Coat_Roughness=.04)
    box('tb',(16,16,.1),(0,0,-.09),paint('tb',(.018,.050,.105),.38,2),0);pa,pb=paper(100,.12),paper(20,.12)
    for k,(x,y) in enumerate(S15P):
        e=bpy.data.objects.new('c%d'%k,None);bpy.context.collection.objects.link(e);c=lambda u,v,k=k:.022*np.cos(u*3+k)
        f=noteo('f%d'%k,pa if k<3 else pb,c,nu=20,nv=6);f.parent=e;f.location=(0,0,.004)
        if k<3:
            q=noteo('b%d'%k,pb,lambda u,v,k=k:-.022*np.cos(u*3+k),nu=20,nv=6);q.parent=e;q.rotation_euler=(math.pi,0,0);q.location=(0,0,-.004);move(e,lambda t,k=k,x=x,y=y:(lambda u:dict(loc=(x,y,.05+.62*math.sin(math.pi*u)),rot=(math.pi*u,0,.02*(k-1))))(sm5(t,FL[k],FL[k]+.80)))
        else:e.location=(x,y,.05);e.rotation_euler=(0,0,.03*(4-k))
    [glow((3.7,.025,.03),(0,s*1.28,-.02),CY,4) for s in(-1,1)];[glow((.025,2.56,.03),(s*1.85,0,-.02),CY,4) for s in(-1,1)]
    light((-3.6,2.6,4.4),(0,0,0),(1.6,1.6),260,(1,.97,.93));light((3.2,1.6,1.8),(0,0,0),(.5,2.4),110,(.20,.70,1));light((0,4.4,1.6),(0,2.0,0),(3,.4),130,(.35,.15,1));light((0,-4.2,1.4),(0,-1.9,0),(3,.4),120,(.05,.65,1))
    camera(lambda t:(lerp((.55,-3.0,8.0),(-.40,-2.5,7.5),sm(t,a-.3,b+.3)),(0,-.02,-.05)),42);P('c1',(.5,.1,.05),bpy.data.objects['c1'])
# ---------------- S16 a deposit machine reads the whole face (loop: a 20, then a 100)
def S16():
    T=lt('S16');world('studio',.24,(.005,.002,.010),(.012,.004,.026),rot=100);hs=steel('hs',(.62,.66,.70),(.09,.20));rb=rubber();L=.98
    for j in range(-6,8):n=noteo('n%d'%j,paper(20 if j%2 else 100,.10),lambda x,y:.02*np.cos(x*3),nu=12,nv=6);move(n,lambda t,j=j:dict(loc=(0,L*(j+.5)-2*L*t/T,.02)))
    box('bed',(2.6,9,.1),(0,1.4,-.14),paint('bed',(.10,.06,.26),.35,3),0);[box('sd',(.14,9,.42),(s*1.10,1.4,.02),dsteel('sd%d'%s,(.20,.20,.30)),.03) for s in(-1,1)];[glow((.02,9,.03),(s*1.02,1.4,.16),VI,3) for s in(-1,1)]
    box('hd',(2.7,.62,.34),(0,.42,.50),paint('hd',(.16,.11,.34),.30,3),.08);C_=[(1,.03,.16),(.05,1,.35),(.10,.30,1),(.62,.10,1)]
    for i,c in enumerate(C_):glow((1.75,.030,.02),(0,.10-.052*i,.325),c,6);l=light((0,.02-.16*i,.31),(0,-.02-.16*i,0),(1.7,.035),6,c);l.data.spread=math.radians(60)
    box('lens',(1.9,.30,.05),(0,.02,.36),paint('ln',(.0,.01,.03),.1),.01);r=2*L/(2*math.pi)
    for y in(-1.75,1.35):
        shaft(.045,-1.1,1.1,y,r*.5+.05,hs)
        for x in(-.62,.62):o=roller('r',r*.5,.15,rb,hs,12);move(o,lambda t,x=x,y=y:dict(loc=(x,y,r*.5+.05),rot=(4*math.pi*t/T,0,0)))
    light((-1.6,-2.4,2.6),(0,-.3,0),(1.0,1.0),110,(.92,.90,1));light((1.4,-1.6,1.6),(0,.4,.6),(1.4,.3),46,(.45,.25,1));light((2.2,-.8,1.0),(0,-.6,0),(.4,1.8),40,(.55,.15,1));box('wl',(8,.1,5),(0,5.6,1.4),dsteel('wl',(.12,.08,.22)),0);light((0,4.2,2.6),(0,5.6,1),(3,.5),110,(.40,.06,1))
    camera(lambda t:((-.45,-3.1,3.0),(-.02,-.18,.05),0),46);P('num',(.42,-.42,.06));P('head',(-.7,.12,.6))
# ---------------- S17 you: five notes fanned out in the tray
def S17():
    a,b=B['S17'],E['S17'];world('interior',.45,(.010,.006,.003),(.030,.018,.008),rot=40);slot((1.,.50,.10),None,1.75);pm=paper(20,.12)
    for k in range(5):
        n=noteo('n%d'%k,pm,lambda x,y,k=k:.03*np.cos(x*2.6+.4*k),nu=22,nv=8);e=bpy.data.objects.new('p%d'%k,None);bpy.context.collection.objects.link(e);n.parent=e;n.location=(.0,.62,0)
        move(e,lambda t,k=k:(lambda u:dict(loc=(.0,-1.42,-.158+.027*k),rot=(.05,0,(.02+(2-k)*.235)*u)))(sm5(t,a-.1+.05*(4-k),w_('l17','cash')+.05*(4-k))))
    light((-2.0,-3.0,2.8),(0,-.4,0),(1.4,1.4),150,(1,.88,.70));light((2.6,-1.8,1.0),(0,-.4,.1),(.5,1.6),70,(1,.55,.20));light((0,-1.6,2.4),(0,-.7,0),(2,.5),50,(1,.92,.80));light((-2.2,-1.2,-1.4),(0,0,-.5),(1,.5),36,(.15,.55,1))
    camera(lambda t:(lerp((.95,-3.6,3.6),(-.45,-3.35,3.35),sm(t,a-.3,b+.3)),(0,-.52,-.03)),36);P('n0',(.2,.75,.02),bpy.data.objects['p4'])
# ---------------- S18 next time: the chip in your card
def S18():
    a,b=B['S18'],E['S18'];world('studio',.38,(.003,.003,.010),(.012,.006,.030),rot=60);s=2.0;W,H=1.07*s,.675*s;e=bpy.data.objects.new('card',None);bpy.context.collection.objects.link(e)
    bd=box('cd',(W,H,.045),(0,0,-.024),paint('cd',(.03,.04,.16),.3),.02,3);f=quad('cf',W-.02,H-.02,(0,0,.0012),(0,0,0),picture('cf',TEX+'card.png',.22,.35))
    gm=Mat('au');n=gm.noise(40,3,.6);gm.set(Base_Color=(1.,.62,.18),Metallic=1.,Roughness=gm.ramp(n,[(.3,.12),(.7,.24)]),Normal=gm.bump(gm.noise(90,2),.06,.002));cx,cy=-.53,.055;K=[bd,f];w,h=.42,.34
    K.append(box('ch',(w+.012,h+.012,.008),(cx,cy,.002),paint('chb',(.02,.015,.03),.3),.003))
    pads=[(-.15,.115,.10,.085),(-.15,.0,.10,.12),(-.15,-.115,.10,.085),(.15,.115,.10,.085),(.15,.0,.10,.12),(.15,-.115,.10,.085),(0,.105,.165,.105),(0,-.057,.165,.192)]
    for i,(x,y,pw,ph) in enumerate(pads):K.append(box('pd%d'%i,(pw-.010,ph-.010,.009),(cx+x*.98,cy+y,.0065),gm,.004,3))
    em=emit('tr',CY,3.5);R=random.Random(2)
    for i in range(16):
        s_x=1 if i%2 else -1;y=cy-.15+.30*(i//2)/7;x=cx+s_x*(w/2+.02);l=R.uniform(.10,.42);K.append(box('t%d'%i,(l,.005,.004),(x+s_x*l/2,y,.003),em,0));d=R.choice((-1,1))*R.uniform(.05,.16);K.append(box('u%d'%i,(.005,abs(d),.004),(x+s_x*l,y+d/2,.003),em,0));K.append(cyl('v%d'%i,.011,.005,(x+s_x*l,y+d,.001),em,0,20))
    [setattr(q,'parent',e) for q in K];move(e,lambda t:dict(loc=(0,0,.015*math.sin((t-a)*1.2)),rot=(.02*math.sin((t-a)*.9),0,0)))
    box('tb',(14,14,.1),(0,2,-.40),paint('tb',(.05,.04,.20),.34,2),0);light((0,-3.0,.8),(0,-1.6,-.4),(3,.6),60,(.05,.5,1));sw=light((0,-.6,1.0),(0,0,0),(.05,1.6),26,(1,1,1));move(sw,lambda t:dict(loc=(-1.6+2.4*sm(t,a+.3,b-.4),-.2,.9),rot=(0,-.25,0)))
    light((-.6,1.5,1.5),(cx,cy,0),(2.2,.9),60,(1,.93,.80));light((0,3.4,.6),(0,2.6,-.4),(3,.5),90,(.10,.25,1));light((-1.8,2.4,.4),(-1.2,1.8,-.4),(1.6,.4),50,(.75,.08,.75));light((-1.4,-1.8,1.8),(-.3,0,0),(.8,.8),46,(1,.92,.82));light((1.6,.6,.8),(-.2,0,0),(.3,1.4),30,(.55,.15,1));light((-1.8,.8,.7),(-.5,0,0),(.3,1.2),26,(.05,.65,1))
    camera(lambda t:(lerp((.45,-1.95,1.55),(-.62,-1.18,1.02),sm(t,a-.3,b+.4)),lerp((-.18,-.06,0),(-.48,.0,.0),sm(t,a-.2,b))),40);P('chip',(cx+.10,cy+.10,.02),e)
