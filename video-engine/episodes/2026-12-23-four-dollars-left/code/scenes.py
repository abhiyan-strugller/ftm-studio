"""python scenes.py <shot> <scale> <samples> <out.png> [b|d]   b = second focus distance, d = also write depth map"""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy
from lib import *
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex'))
R=.0121
# ---------------- materials
def counter(dark=True):
    """honed stone: clouds, grains of several sizes, smudged polish"""
    m=Mat('stone');cl=m.noise(9,6,.62,.8);g1=m.vor(520,'Color');g2=m.vor(1300,'Color');sp=m.vor(240,'Distance');sep=lambda c:m.math('MULTIPLY',m.n.new('ShaderNodeRGBToBW').outputs[0] if 0 else bw(m,c),1.)
    base=m.ramp(cl,[(.30,(.030,.030,.032) if dark else (.52,.50,.47)),(.55,(.052,.051,.050) if dark else (.62,.60,.565)),(.75,(.085,.082,.078) if dark else (.70,.68,.65))])
    a=m.ramp(sep(g1),[(0,(.012,.012,.013) if dark else (.36,.34,.31)),(.42,(.06,.058,.056) if dark else (.60,.58,.55)),(.80,(.10,.097,.092) if dark else (.66,.64,.61)),(.93,(.34,.32,.29) if dark else (.80,.79,.77))]);b=m.mix(.55,base,a);d=m.ramp(sep(g2),[(0,.72),(.5,1.),(1,1.25)]);b=m.mix(1,b,d,'MULTIPLY')
    sm=m.noise(26,7,.6,1.2);st=m.noise(1,5,.6,0,m.co((60,900,60),(0,0,.5)));ro=m.math('ADD',m.ramp(sm,[(.35,.17),(.62,.27),(.8,.40)]),m.math('MULTIPLY',m.math('SUBTRACT',st,.5),.10));m.set(Base_Color=b,Roughness=ro,Normal=m.bump(m.noise(420,3),.05,.0004,m.bump(m.noise(14,2),.05,.004)));m.p.inputs['Specular IOR Level'].default_value=.5;return m
def bw(m,c):q=m.n.new('ShaderNodeRGBToBW');m.l.new(c,q.inputs[0]);return q.outputs[0]
def wood(tone=0):
    """oiled oak: long wavy grain, open pores, a few scuffs. Boards run along X"""
    m=Mat('wood');v0=m.co((1,1,1));w=m.noise(3.2,3,.5,0,m.co((.7,5,5)));q=m.n.new('ShaderNodeSeparateXYZ');m.l.new(v0,q.inputs[0])
    y=m.math('ADD',q.outputs[1],m.math('MULTIPLY',m.math('SUBTRACT',w,.5),.09));cb=m.n.new('ShaderNodeCombineXYZ');m.l.new(m.math('MULTIPLY',q.outputs[0],.06),cb.inputs[0]);m.l.new(y,cb.inputs[1]);m.l.new(q.outputs[2],cb.inputs[2])
    ring=m.noise(70,5,.62,.0,cb.outputs[0]);fine=m.noise(1,4,.7,.0,m.co((22,1500,1500)));pore=m.ramp(m.noise(1,3,.6,.0,m.co((95,2600,2600),(0,0,.01))),[(.60,1.),(.70,.0)])
    dk,md,lt=[((.050,.024,.011),(.115,.058,.027),(.19,.105,.052)),((.16,.085,.040),(.29,.17,.086),(.40,.26,.145))][tone]
    c=m.ramp(ring,[(.28,dk),(.47,md),(.56,lt),(.72,md)]);c=m.mix(1,c,m.ramp(fine,[(.25,.70),(.55,1.),(.8,1.18)]),'MULTIPLY');c=m.mix(m.math('MULTIPLY',m.math('SUBTRACT',1.,pore),.65),c,tuple(x*.35 for x in dk));big=m.ramp(m.noise(2.4,3),[(.3,.82),(.7,1.12)]);c=m.mix(1,c,big,'MULTIPLY')
    sm=m.ramp(m.noise(18,7,.6,1.5),[(.35,.34),(.7,.50)]);scr=m.ramp(m.noise(1,2,.5,0,m.co((9,1400,9),(0,0,.9))),[(.70,0.),(.76,1.)]);ro=m.math('ADD',sm,m.math('MULTIPLY',scr,.08))
    h=m.math('ADD',m.math('MULTIPLY',pore,.7),m.math('MULTIPLY',fine,.45));m.set(Base_Color=c,Roughness=ro,Normal=m.bump(h,.35,.00035,m.bump(m.noise(9,2),.05,.006)));m.p.inputs['Specular IOR Level'].default_value=.42;return m
def paint(col=(.70,.69,.66),r=.36):
    m=Mat('paint');dirt=m.ramp(m.noise(30,8,.7),[(.40,1.),(.72,.86)]);br=m.noise(1,4,.6,0,m.co((14,700,700)));m.set(Base_Color=m.mix(1,col,dirt,'MULTIPLY'),Roughness=m.ramp(m.noise(22,5),[(.3,r-.05),(.7,r+.14)]),Normal=m.bump(br,.10,.0005,m.bump(m.noise(35,3),.06,.002)));return m
def coin_mat(k,tone):
    m=Mat(f'coin{k}');q=m.co((1/(2*R),1/(2*R),1),(0,0,0),'Object',(.5,.5,0));h=m.img(f'{TEX}/coin{k}.png',q,'EXTEND');lo,hi={'n':((.20,.185,.165),(.66,.635,.59)),'c':((.16,.065,.035),(.72,.40,.25)),'b':((.20,.13,.05),(.74,.58,.30))}[tone]
    gr=m.noise(420,6,.65);t=m.noise(130,4,.6,.6);d=m.math('ADD',m.math('MULTIPLY',h,1.25),m.math('MULTIPLY',m.math('SUBTRACT',gr,.5),.55));c=m.mix(m.ramp(d,[(.02,0.),(.42,1.)]),lo,hi);c=m.mix(1,c,m.ramp(t,[(.3,.78),(.7,1.06)]),'MULTIPLY')
    m.set(Base_Color=c,Metallic=1.,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',h,-.35),m.noise(260,5,.6)),[(.1,.22),(.62,.48)]),Normal=m.bump(h,1.0,.00055,m.bump(m.noise(900,3),.06,.0002)));return m
def ceramic(col=(.60,.57,.51),spk=True,r=.22):
    m=Mat('glaze');s=m.ramp(m.noise(560,2,.5),[(.67,0.),(.72,1.)]);s2=m.ramp(m.noise(210,2,.5),[(.70,0.),(.74,1.)]);cl=m.ramp(m.noise(20,5),[(.3,.86),(.7,1.06)]);c=m.mix(1,col,cl,'MULTIPLY')
    if spk:c=m.mix(m.math('MULTIPLY',s,.75),c,(.10,.065,.04));c=m.mix(m.math('MULTIPLY',s2,.6),c,(.16,.10,.06))
    m.set(Base_Color=c,Roughness=m.ramp(m.noise(34,6),[(.35,r),(.75,r+.16)]),Normal=m.bump(m.noise(70,3),.09,.0014));m.p.inputs['Subsurface Weight'].default_value=.06;m.p.inputs['Subsurface Radius'].default_value=(.004,.003,.002);return m
def metal(col=(.62,.60,.56),r=.25):
    m=Mat('metal');t=m.noise(160,6,.65,.5);scr=m.noise(1,3,.6,0,m.co((60,1600,300),(0,0,.4)));m.set(Base_Color=m.mix(1,col,m.ramp(t,[(.3,.62),(.65,1.05)]),'MULTIPLY'),Metallic=1.,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',t,.6),m.math('MULTIPLY',scr,.4)),[(.3,r-.06),(.7,r+.2)]),Normal=m.bump(scr,.10,.0002));return m
def dust():m=Mat('dust');m.set(Base_Color=(.42,.38,.33),Roughness=.9);return m
# ---------------- objects
def coin(k,tone,loc,rot):
    T=.0009;p=[(0,-T),(R*.90,-T),(R*.915,-T*1.12),(R*.965,-T*1.12),(R*.99,-T*.95),(R,-T*.7),(R,T*.7),(R*.99,T*.95),(R*.965,T*1.12),(R*.915,T*1.12),(R*.90,T),(R*.6,T),(R*.3,T),(0,T)]
    w=lambda a,z,r:r*(1-(.010 if (a*115/(2*math.pi))%1<.42 and abs(z)<T*.8 and r>R*.98 else 0));o=revolve(f'coin{k}',p,coin_mat(k,tone),690,w);o.location=loc;o.rotation_euler=rot
    for e in o.data.polygons:pass
    return o
JAR=[(0,.0022),(.020,.0020),(.031,.0014),(.0365,.0004),(.0405,.0032),(.0424,.010),(.0427,.03),(.0427,.06),(.0425,.083),(.0408,.094),(.0368,.1015),(.0347,.105),(.0344,.112),(.0344,.121),(.0349,.1242),(.0341,.1262),(.0326,.1266),(.0317,.1250),(.0314,.120),(.0314,.110),(.0318,.104),(.0342,.0985),(.0382,.091),(.0397,.082),(.0399,.06),(.0399,.03),(.0394,.013),(.0372,.0078),(.031,.0061),(.018,.0057),(0,.0058)]
def jar(loc=(0,0,0)):
    g=glass();w=lambda a,z,r:r*(1+.0022*math.sin(2*a+z*40)+.0013*math.sin(3*a+1+z*90));o=revolve('jar',smooth_prof(JAR,5),g,200,w);o.location=loc
    pts=[((.0349)*math.cos(t),(.0349)*math.sin(t),.1085+.0085*t/(4*math.pi)) for t in np.linspace(0,4*math.pi,90)];h=tube('thread',pts,.00115,g);h.location=loc;return o
MUG=[(0,.0045),(.022,.0043),(.0265,.0022),(.0285,.0004),(.0310,.0012),(.0345,.006),(.0390,.016),(.0412,.032),(.0415,.055),(.0412,.076),(.0414,.0855),(.0408,.0876),(.0396,.0880),(.0384,.0868),(.0380,.083),(.0380,.055),(.0376,.032),(.0350,.017),(.028,.009),(.014,.0072),(0,.0070)]
def mug(loc,rot=0,col=(.60,.57,.51),fill=.072,ang=0):
    m=ceramic(col);w=lambda a,z,r:r*(1+.0028*math.sin(2*a+z*60)+.0012*math.sin(5*a+z*300));o=revolve('mug',smooth_prof(MUG,5),m,220,w);h=tube('handle',[(.0385,0,.073),(.050,0,.077),(.064,0,.071),(.0665,0,.052),(.060,0,.034),(.047,0,.025),(.0375,0,.0225)],[.0072,.0058,.0054,.0054,.0054,.0060,.0080],m);h.scale=(1,1.35,1);h.parent=o
    c=Mat('coffee');c.set(Base_Color=(.018,.0075,.003),Roughness=.04,Normal=c.bump(c.noise(60,2),.03,.001));c.p.inputs['Specular IOR Level'].default_value=.55
    cr=Mat('crema');cr.set(Base_Color=cr.ramp(cr.noise(300,5),[(.3,(.10,.045,.018)),(.7,(.26,.14,.065))]),Roughness=.25)
    revolve('coffee',[(0,fill),(.030,fill),(.0368,fill+.0003),(.0379,fill+.0012)],c,120).parent=o;q=random.Random(4)
    for i in range(46):
        a=q.gauss(1.2,1.1);r=.0372-abs(q.gauss(0,.0016));s=q.uniform(.0004,.0013);b=revolve('bub',[(s*math.sin(t),fill+.0004+s*.8*math.cos(t)) for t in np.linspace(0,math.pi/2,8)],cr,20);b.location=(r*math.cos(a),r*math.sin(a),0);b.parent=o
    o.location=loc;o.rotation_euler=(0,0,ang);return o
def curve2d(name,loops,ext,bev,mat,loc=(0,0,0),rot=(0,0,0)):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=3
    for L in loops:
        s=c.splines.new('POLY');s.points.add(len(L)-1);s.use_cyclic_u=True
        for i,p in enumerate(L):s.points[i].co=(*p,0,1)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(mat.m);o.location=loc;o.rotation_euler=rot;return o
def rrect(w,h,r,n=10):
    P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):a=math.radians(a0+90*i/n);P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return P
def egg(loc,rot,k,mat):
    q=random.Random(k);s=q.uniform(.925,1.045);a,b=.0222*s*q.uniform(.985,1.012),.0287*s*q.uniform(.94,1.05);p=[(a*math.sin(t)*(1-.085*math.cos(t)) if 0 else a*math.sin(t)*(1+.10*math.cos(t)*-1*(-1)),b*math.cos(t)) for t in np.linspace(0,math.pi,60)];o=revolve('egg',p,mat,110);o.location=loc;o.rotation_euler=rot;return o
def egg_mat():
    m=Mat('egg');r=m.rnd();base=m.ramp(r,[(0,(.33,.150,.075)),(.25,(.46,.240,.130)),(.5,(.62,.41,.275)),(.75,(.52,.29,.165)),(1,(.39,.185,.092))]);cl=m.ramp(m.noise(55,5,.6),[(.3,.86),(.7,1.10)]);c=m.mix(1,base,cl,'MULTIPLY');ov=m.n.new('ShaderNodeObjectInfo');vv=m.n.new('ShaderNodeVectorMath');vv.operation='ADD';m.l.new(m.tc.outputs['Object'],vv.inputs[0]);m.l.new(ov.outputs['Location'],vv.inputs[1]);sp=m.ramp(m.noise(330,3,.65,.3,vv.outputs[0]),[(.63,0.),(.68,1.)]);c=m.mix(m.math('MULTIPLY',sp,m.ramp(m.noise(9,2,.5,0,vv.outputs[0]),[(.35,.12),(.65,.85)])),c,(.22,.09,.04));lt=m.ramp(m.noise(700,2),[(.68,0.),(.73,1.)]);c=m.mix(m.math('MULTIPLY',lt,.30),c,(.75,.58,.44))
    m.set(Base_Color=c,Roughness=m.ramp(m.noise(120,5),[(.3,.40),(.7,.56)]),Normal=m.bump(m.vor(1500),.10,.0003,m.bump(m.noise(160,3),.05,.0008)));m.p.inputs['Subsurface Weight'].default_value=.22;m.p.inputs['Subsurface Radius'].default_value=(.005,.0022,.001);m.p.inputs['Specular IOR Level'].default_value=.38;return m
def pulp():
    m=Mat('pulp');f=m.noise(260,8,.75,1.2);g=m.noise(1100,4,.7);c=m.ramp(m.noise(90,8,.75),[(.25,(.215,.215,.205)),(.5,(.31,.31,.295)),(.75,(.385,.382,.36))]);fl=m.ramp(m.noise(520,3,.6,2),[(.68,0.),(.72,1.)]);c=m.mix(m.math('MULTIPLY',fl,.55),c,(.13,.13,.14));f2=m.ramp(m.noise(640,3,.6,2.4),[(.70,0.),(.74,1.)]);c=m.mix(m.math('MULTIPLY',f2,.45),c,(.58,.57,.54))
    m.set(Base_Color=c,Roughness=.93,Normal=m.bump(m.math('ADD',f,m.math('MULTIPLY',g,.35)),.62,.0011));m.p.inputs['Specular IOR Level'].default_value=.2;return m
def paper(col=(.80,.79,.765),r=.55,tr=.22,img=None,uv=None,strength=.12):
    m=Mat('paper');f=m.noise(900,5,.7,1);c=m.mix(1,col,m.ramp(m.noise(40,5),[(.3,.94),(.7,1.02)]),'MULTIPLY')
    if img:
        fr=m.img(img,uv,'EXTEND');bk=m.geo('Backfacing');c=m.mix(1,c,m.mix(bk,fr,(1,1,1)),'MULTIPLY')
    nb=m.bump(f,strength,.0002,m.bump(m.noise(30,4,.6,1),.10,.003));m.set(Base_Color=c,Roughness=r,Normal=nb);t=m.n.new('ShaderNodeBsdfTranslucent');m.plug(c,t.inputs[0]);m.l.new(nb,t.inputs['Normal']);x=m.n.new('ShaderNodeMixShader');x.inputs[0].default_value=tr;m.l.new(m.p.outputs[0],x.inputs[1]);m.l.new(t.outputs[0],x.inputs[2]);m.l.new(x.outputs[0],m.o.inputs[0]);return m
def slab(mat,x=1.6,y0=-1.2,y1=.42,th=.03):
    o=rbox('slab',(x*2,y1-y0,th),.004,mat,5,(0,(y0+y1)/2,-th/2));return o
# ---------------- shots
def shot_A(B=False,close=False):
    """a jar that should be full: four coins left"""
    world('interior',.645,.62);slab(counter(True),y1=.30);jar()
    z=.0058+.00105
    coin(0,'n',(-.0135,-.0125,z),(.02,0,.4));coin(1,'c',(.0135,-.0100,z+.0002),(0,.03,2.0));coin(2,'n',(.001,.0085,z+.0032),(.30,.06,.25));coin(3,'b',(-.004,.0245,z+.0098),(1.12,.0,.2))
    crumbs(260,((-.25,.25),(-.2,.25)),dust(),0,(.00012,.0005),3,lambda x,y:x*x+y*y<.045**2)
    area((-.75,-.10,.62),(0,0,.04),(.55,.75),13,(1,.95,.88));area((.8,-.5,.5),(0,0,.05),(.5,.5),2.2,(.80,.88,1))
    if close:camera((.075,-.335,.205),(.0,-.001,.022),100,4.0,(-.004,.012,.018) if not B else (0,-.04,.03),2);return
    camera((.03,-.66,.215),(.0,0,.060),85,2.8,(0,.012,.014) if not B else (0,-.0427,.085),0)
def shot_B(B=False):
    """a till receipt curling on the counter, two coins, a mug behind"""
    world('interior',.62,.70);slab(wood(0),y1=.55)
    s=np.linspace(0,.40,900);th=.05*np.sin(s*52)+.035*np.sin(s*23+1);k=np.clip((.115-s)/.115,0,1);th=th-(k**1.35)*2.45;      # near end lifts and rolls back over itself
    y=np.cumsum(np.cos(th))*(s[1]-s[0]);zz=np.cumsum(np.sin(th))*(s[1]-s[0]);i0=np.argmin(abs(s-.14));zz=zz-zz[i0:].min()+.0008;y=y-y[i0]
    def fn(u,v):
        tri=np.abs((u*30)%1-.5)*2;L=v*.40+np.exp(-v*400)*tri*.0011;x=(u-.5)*.0795;yy=np.interp(L,s,y);z=np.interp(L,s,zz);z=z+.0016*np.sin(L*40+u*5)*np.clip(v*4,0,1)*(.5+u)+.0011*(2*u-1)**2*np.clip((.3-v)*6,0,1);return np.stack([x+.0016*np.sin(L*17),yy,np.maximum(z,.0004)],1)
    p=paper((.83,.825,.80),.48,.20,f'{TEX}/receipt.png');o=grid('receipt',fn,241,500,p);o.rotation_euler=(0,0,-.32);o.location=(.0,-.02,.0002)
    coin(0,'n',(.022,-.112,.0011),(0,0,.7));coin(3,'b',(.0385,-.093,.0021),(.09,-.06,2.2))
    mug((-.105,.26,0),0,(.13,.16,.17),.072,2.6);crumbs(200,((-.3,.3),(-.25,.4)),dust(),0,(.00012,.0005),4)
    area((-.8,.35,.60),(0,0,.0),(.6,.8),15,(1,.94,.86));area((.7,-.6,.5),(0,0,.03),(.6,.5),2.0,(.82,.9,1))
    camera((.055,-.47,.300),(.010,-.010,.012),85,4.5,(.0,-.045,.012) if not B else (.0,.14,.002),1.5)
def shot_C(B=False):
    """a tray of brown eggs with one gone"""
    world('interior',.60,.72);slab(counter(False),y1=.8);P=.0475;NX,NY=7,8
    q=np.random.default_rng(2)
    def fn(u,v):
        x=(u-.5)*NX*P;y=(v-.5)*NY*P;cx,cy=np.cos(2*np.pi*(x/P)),np.cos(2*np.pi*(y/P+.5));h=-.0092*(cx+cy);pk=np.clip((-cx-cy)/2,0,1);h=h+.010*pk**2.2;h=np.where(h<-.0155,-.0155-(.0155+h)*-.25,h);h=h+.00055*np.sin(x*310+y*120)*np.sin(y*260-x*90);return np.stack([x+.0006*np.sin(y*200),y+.0006*np.sin(x*170),h+.021],1)
    grid('tray',fn,520,600,pulp());m=egg_mat();R_=random.Random(8);gone=(0,3)
    for i in range(NX):
        for j in range(NY):
            if (i-3,j)==gone:continue
            egg(((i-3)*P+R_.uniform(-.0011,.0011),(j-3.5)*P+R_.uniform(-.0011,.0011),.021+.0150),(R_.gauss(0,.17),R_.gauss(0,.17),R_.uniform(0,6)),i*31+j,m)
    area((-.75,.45,.55),(0,0,.03),(.5,.7),15,(1,.95,.88));area((.8,-.5,.6),(0,0,.03),(.5,.5),1.6,(.82,.9,1))
    camera((.035,-.50,.345),(.001,.004,.030),90,4.5,(0,-.045,.050) if not B else (0,.10,.05),-2)
def shot_D(B=False):
    """steaming mug on a sill, frost on the pane, dusk and far lights outside"""
    world('sunset',.86,.20,0,(.42,.60,1.0),.55);p=paint();rbox('sill',(1.6,.52,.03),.005,p,5,(0,-.10,-.015))
    for x in(-.235,.265):rbox('v',(.034,.035,1.2),.004,p,5,(x,.150,.6))
    rbox('h',(1.5,.035,.045),.005,p,5,(0,.150,.022));rbox('h2',(.5,.026,.024),.004,p,5,(.015,.152,.375))
    f=Mat('frost');tc=f.tc.outputs['UV'];fern=f.noise(7,9,.72,2.6,tc);fine=f.noise(60,6,.7,1.5,tc);g=f.n.new('ShaderNodeSeparateXYZ');f.l.new(tc,g.inputs[0]);ex=f.math('ABSOLUTE',f.math('MULTIPLY',f.math('SUBTRACT',g.outputs[0],.5),2.));edge=f.math('ADD',f.math('POWER',ex,3.),f.math('POWER',f.math('SUBTRACT',1.,g.outputs[1],True),5.));mask=f.ramp(f.math('ADD',f.math('MULTIPLY',edge,.62),f.math('MULTIPLY',f.math('SUBTRACT',fern,.5),1.5)),[(.18,.03),(.62,.90)]);mask=f.math('MULTIPLY',mask,f.ramp(fine,[(.25,.55),(.6,1.)]))
    f.set(Base_Color=(.80,.88,.96),Roughness=.6);tr=f.n.new('ShaderNodeBsdfTransparent');tl=f.n.new('ShaderNodeBsdfTranslucent');tl.inputs[0].default_value=(.8,.9,1,1);a1=f.n.new('ShaderNodeMixShader');a1.inputs[0].default_value=.6;f.l.new(f.p.outputs[0],a1.inputs[1]);f.l.new(tl.outputs[0],a1.inputs[2]);mx=f.n.new('ShaderNodeMixShader');f.l.new(mask,mx.inputs[0]);f.l.new(tr.outputs[0],mx.inputs[1]);f.l.new(a1.outputs[0],mx.inputs[2]);f.l.new(mx.outputs[0],f.o.inputs[0])
    obj('pane',[(-.22,.156,.04),(.25,.156,.04),(.25,.156,.37),(-.22,.156,.37)],[(0,1,2,3)],f,False,np.array([(0,0),(1,0),(1,1),(0,1)]));q=random.Random(12)
    for i in range(30):
        d=q.uniform(9,40);x=q.uniform(-.24,.24)*d;z=q.gauss(-.02,.045)*d;c=q.choice([(1,.62,.28),(1,.70,.38),(1,.52,.20),(.75,.86,1),(1,.30,.18)]);e=Mat('l');e.n.remove(e.p);em=e.n.new('ShaderNodeEmission');em.inputs[0].default_value=(*c,1);em.inputs[1].default_value=q.uniform(8,38);e.l.new(em.outputs[0],e.o.inputs[0]);r=q.uniform(.03,.06)*d/20
        o=revolve('b',[(r*math.sin(t),r*math.cos(t)) for t in np.linspace(0,math.pi,15)],e,28);o.location=(x,d,z)
    mug((-.006,.005,0),0,(.62,.59,.53),.0745,.42);crumbs(90,((-.3,.3),(-.1,.12)),dust(),0,(.00012,.0004),6,lambda x,y:x*x+y*y<.034**2)
    area((-.65,-.55,.62),(0,0,.05),(.35,.35),7.5,(1,.74,.48));area((0,.9,.7),(0,0,.05),(1.2,.9),7,(.55,.72,1))
    camera((.02,-.63,.165),(.005,0,.052),85,2.8,(0,-.036,.075) if not B else (0,.156,.2),0)
def shot_E(B=False):
    """unopened envelopes, a blank card and a pen on a kitchen table"""
    world('interior',.66,.55);slab(wood(0),y1=.7)
    W,H=.224,.112;ep=[paper((.76,.745,.70),.62,.04,strength=.22),paper((.44,.315,.195),.70,.03,strength=.35),paper((.80,.795,.775),.6,.04,strength=.2)]
    def env(k,z,loc,rot,bend=1):
        def fn(u,v):x=(u-.5)*W;y=(v-.5)*H;e=np.maximum(abs(u-.5),abs(v-.5))*2;return np.stack([x,y,z+.0013*bend*(np.sin(u*3.1)+.35*np.sin(v*5+u*3))+.0012*(1-e**6)],1)
        def back(u,v):r=fn(u,v);r[:,2]-=.0010;return r
        def flap(u,v):
            w=1-v*.93;w=w*(1-.03*np.sin(v*3.14));x=(u-.5)*W*.985*w;y=H/2-.0007-v*.066*(1-.06*np.abs(2*u-1)**6);uu,vv=x/W+.5,y/H+.5;r=fn(uu,vv);r[:,2]+=.00045+.0011*v**2;return r
        for o in(grid('e',fn,90,50,ep[k]),grid('eb',back,60,40,ep[k]),grid('ef',flap,90,60,ep[k])):o.location=loc;o.rotation_euler=(0,0,rot)
    env(2,.0010,(-.012,.052,0),.10);env(1,.0042,(.020,.030,0),-.16);env(0,.0074,(-.004,.010,0),.045)
    c=Mat('card');gr=c.ramp(c.noise(9,3,.5,1.2),[(.3,(.010,.040,.055)),(.7,(.016,.075,.090))]);sc=c.ramp(c.noise(1,3,.6,0,c.co((30,2200,30),(0,0,.7))),[(.66,0.),(.72,1.)]);sc2=c.ramp(c.noise(1,3,.6,0,c.co((2000,40,30),(0,0,.3))),[(.68,0.),(.74,1.)]);S=c.math('ADD',sc,sc2,True);c.set(Base_Color=c.mix(c.math('MULTIPLY',S,.10),gr,(.4,.45,.47)),Roughness=c.math('ADD',c.ramp(c.noise(45,6,.6,1),[(.35,.24),(.7,.42)]),c.math('MULTIPLY',S,.12)),Normal=c.bump(S,.10,.0001))
    par=bpy.data.objects.new('cp',None);bpy.context.collection.objects.link(par);o=curve2d('card',[rrect(.0856,.054,.0032)],.00026,.00012,c);o.parent=par;au=metal((.92,.90,.80),.20);dk=Mat('gap');dk.set(Base_Color=(.05,.035,.015),Metallic=.8,Roughness=.4);q=curve2d('chipb',[rrect(.0128,.0108,.0017)],.00001,.00002,dk,(-.0265,.0035,.00040));q.parent=par
    for sx in(-1,1):
        for j in range(3):p=curve2d('pad',[rrect(.0040,.0031,.0006)],.00001,.00003,au,(-.0265+sx*.0041,.0035+(j-1)*.0034,.00043));p.parent=par
    p=curve2d('pad',[rrect(.0036,.0098,.0009)],.00001,.00003,au,(-.0265,.0035,.00043));p.parent=par
    par.location=(.010,-.012,.0119);par.rotation_euler=(.012,-.010,.30)
    pb=Mat('pen');pb.set(Base_Color=(.012,.012,.014),Roughness=pb.ramp(pb.noise(60,5),[(.3,.20),(.7,.34)]));st=metal((.66,.65,.62),.16);pen=bpy.data.objects.new('pn',None);bpy.context.collection.objects.link(pen)
    for pr,mt in(([(0,0),(.0004,.0001),(.0006,.0025),(.0016,.007),(.0036,.018),(.0043,.028),(.0044,.030)],st),([(.0044,.030),(.0048,.0305),(.0050,.05),(.0050,.080),(.0048,.082)],pb),([(.0048,.082),(.0051,.0823),(.0051,.0845),(.0049,.085)],st),([(.0049,.085),(.0050,.09),(.0047,.132),(.0040,.134),(.0025,.1342),(.0024,.139),(.0018,.1398),(0,.14)],pb)):
        o=revolve('pp',pr,mt,80);o.parent=pen
    cl=rbox('clip',(.0022,.0009,.040),.0004,st,3,(0,.0066,.110));cl.parent=pen;pen.rotation_euler=(0,math.radians(90),.20);pen.location=(-.082,-.103,.0052)
    crumbs(160,((-.3,.3),(-.25,.4)),dust(),0,(.00012,.0005),9)
    area((-.7,.50,.55),(0,0,0),(.5,.7),13,(1,.90,.76));area((.8,-.5,.6),(0,0,0),(.5,.5),1.8,(.82,.9,1))
    camera((.045,-.46,.40),(.0,-.018,.005),85,4.0,(-.012,-.018,.012) if not B else (0,.09,.006),-3)
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    reset(sc,n,{'A':.0,'B':.0,'C':-.1,'D':.2,'E':-.1,'F':.0}[s]);b='b' in fl;bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'))
    if s=='F':shot_A(b,True)
    else:globals()['shot_'+s](b)
    bpy.context.view_layer.update()
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
