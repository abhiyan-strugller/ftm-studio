"""Six photographs: near-empty till, checklist, cash machine slot, banded notes, flashlight kit, wallet.
python scenes.py <shot> <scale> <samples> <out.png> [d]   d = also write a depth map and the screen spot of every named part (points_<shot>.json)"""
import sys,os,math,random,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,bpy
from lib import *
from bpy_extras.object_utils import world_to_camera_view as w2c
TEX=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex'));PTS={}
NW,NH=.150,.070
# ---------------- materials
def abs_plastic(col=(.022,.022,.024),r=.38):
    m=Mat('abs');sc=m.ramp(m.noise(1,3,.6,0,m.co((40,1500,40),(0,0,.5))),[(.66,0.),(.73,1.)]);s2=m.ramp(m.noise(1,3,.6,0,m.co((1700,60,60),(0,0,.25))),[(.69,0.),(.75,1.)]);S=m.math('ADD',sc,s2,True);du=m.ramp(m.noise(55,8,.72,.6),[(.48,0.),(.80,1.)]);up=m.n.new('ShaderNodeSeparateXYZ');m.l.new(m.geo('Normal'),up.inputs[0]);du=m.math('MULTIPLY',du,m.ramp(up.outputs[2],[(.3,.12),(.9,1.)]))
    c=m.mix(m.math('MULTIPLY',S,.16),col,(.30,.30,.31));c=m.mix(m.math('MULTIPLY',du,.30),c,(.27,.25,.22));m.set(Base_Color=c,Roughness=m.math('ADD',m.ramp(m.noise(34,6,.6,.8),[(.35,r-.10),(.7,r+.10)]),m.math('MULTIPLY',du,.2)),Normal=m.bump(m.noise(1500,2),.14,.0002,m.bump(m.noise(40,3),.04,.002)));return m
def steel(axis=0,col=(.56,.555,.54),r=.27):
    """brushed stainless: long brush lines, hairline scratches, greasy smudges"""
    m=Mat('steel');sc=[(3,900,900),(900,900,3)][axis];br=m.noise(1,5,.65,0,m.co(sc));sm=m.math('MULTIPLY',m.ramp(m.noise(19,5,.55,.25),[(.45,0.),(.78,1.)]),.45);h1=m.ramp(m.noise(1,2,.5,0,m.co((12,1700,1700),(0,.3,.35))),[(.71,0.),(.76,1.)]);h2=m.ramp(m.noise(1,2,.5,0,m.co((1500,1500,16),(.2,.5,.0))),[(.72,0.),(.77,1.)]);S=m.math('ADD',h1,h2,True)
    m.set(Base_Color=m.mix(m.math('MULTIPLY',sm,.35),m.mix(1,col,m.ramp(br,[(.3,.80),(.7,1.10)]),'MULTIPLY'),(.34,.32,.29)),Metallic=1.,Roughness=m.math('ADD',m.math('ADD',m.ramp(br,[(.3,r-.05),(.7,r+.07)]),m.math('MULTIPLY',sm,.16)),m.math('MULTIPLY',S,-.08)),Normal=m.bump(m.math('ADD',br,m.math('MULTIPLY',S,-.8)),.16,.00025));return m
def chrome(r=.13):
    m=Mat('chrome');t=m.noise(400,5,.65);m.set(Base_Color=m.mix(1,(.70,.69,.67),m.ramp(m.noise(120,5),[(.3,.55),(.65,1.05)]),'MULTIPLY'),Metallic=1.,Roughness=m.ramp(t,[(.3,r),(.7,r+.16)]));return m
def wood(tone=0):
    m=Mat('wood');v0=m.co((1,1,1));w=m.noise(3.2,3,.5,0,m.co((.7,5,5)));q=m.n.new('ShaderNodeSeparateXYZ');m.l.new(v0,q.inputs[0])
    y=m.math('ADD',q.outputs[1],m.math('MULTIPLY',m.math('SUBTRACT',w,.5),.09));cb=m.n.new('ShaderNodeCombineXYZ');m.l.new(m.math('MULTIPLY',q.outputs[0],.06),cb.inputs[0]);m.l.new(y,cb.inputs[1]);m.l.new(q.outputs[2],cb.inputs[2])
    ring=m.noise(70,5,.62,.0,cb.outputs[0]);fine=m.noise(1,4,.7,.0,m.co((22,1500,1500)));pore=m.ramp(m.noise(1,3,.6,.0,m.co((95,2600,2600),(0,0,.01))),[(.60,1.),(.70,.0)])
    dk,md,lt=[((.050,.024,.011),(.115,.058,.027),(.19,.105,.052)),((.22,.135,.075),(.36,.235,.135),(.47,.33,.205)),((.060,.045,.034),(.105,.080,.060),(.16,.125,.095))][tone]
    c=m.ramp(ring,[(.28,dk),(.47,md),(.56,lt),(.72,md)]);c=m.mix(1,c,m.ramp(fine,[(.25,.70),(.55,1.),(.8,1.18)]),'MULTIPLY');c=m.mix(m.math('MULTIPLY',m.math('SUBTRACT',1.,pore),.65),c,tuple(x*.35 for x in dk));c=m.mix(1,c,m.ramp(m.noise(2.4,3),[(.3,.82),(.7,1.12)]),'MULTIPLY')
    sm=m.ramp(m.noise(18,7,.6,1.5),[(.35,.34),(.7,.50)]);scr=m.ramp(m.noise(1,2,.5,0,m.co((9,1400,9),(0,0,.9))),[(.70,0.),(.76,1.)]);ro=m.math('ADD',sm,m.math('MULTIPLY',scr,.08))
    h=m.math('ADD',m.math('MULTIPLY',pore,.7),m.math('MULTIPLY',fine,.45));m.set(Base_Color=c,Roughness=ro,Normal=m.bump(h,.35,.00035,m.bump(m.noise(9,2),.05,.006)));m.p.inputs['Specular IOR Level'].default_value=.42;return m
def notepaper(k='noteA',tr=.10):
    m=Mat('note');f=m.noise(1100,5,.7,1);c=m.img(f'{TEX}/{k}.png',None,'EXTEND','sRGB');c=m.mix(1,c,m.ramp(m.noise(60,6,.65),[(.3,.86),(.7,1.03)]),'MULTIPLY');nb=m.bump(f,.16,.0002,m.bump(m.noise(45,4,.6,1),.16,.002));m.set(Base_Color=c,Roughness=.62,Normal=nb);m.p.inputs['Specular IOR Level'].default_value=.3
    t=m.n.new('ShaderNodeBsdfTranslucent');m.plug(c,t.inputs[0]);x=m.n.new('ShaderNodeMixShader');x.inputs[0].default_value=tr;m.l.new(m.p.outputs[0],x.inputs[1]);m.l.new(t.outputs[0],x.inputs[2]);m.l.new(x.outputs[0],m.o.inputs[0]);return m
def paper(col=(.80,.79,.765),r=.55,tr=.15,img=None,strength=.12):
    m=Mat('paper');f=m.noise(900,5,.7,1);c=m.mix(1,col,m.ramp(m.noise(40,5),[(.3,.93),(.7,1.02)]),'MULTIPLY')
    if img:c=m.mix(1,c,m.img(img,None,'EXTEND','sRGB'),'MULTIPLY')
    nb=m.bump(f,strength,.0002,m.bump(m.noise(30,4,.6,1),.10,.003));m.set(Base_Color=c,Roughness=r,Normal=nb);t=m.n.new('ShaderNodeBsdfTranslucent');m.plug(c,t.inputs[0]);x=m.n.new('ShaderNodeMixShader');x.inputs[0].default_value=tr;m.l.new(m.p.outputs[0],x.inputs[1]);m.l.new(t.outputs[0],x.inputs[2]);m.l.new(x.outputs[0],m.o.inputs[0]);return m
def leather(col=(.17,.075,.034)):
    m=Mat('leather');v=m.vor(620,'Distance');v2=m.vor(1300,'Distance');cr=m.noise(90,8,.72,1.4);w=m.ramp(m.noise(22,7,.65,.8),[(.40,0.),(.72,1.)]);pt=m.ramp(m.geo('Pointiness'),[(.50,0.),(.56,1.)]);c=m.mix(m.math('MULTIPLY',w,.55),col,tuple(min(1,x*2.3) for x in col));c=m.mix(m.math('MULTIPLY',pt,.55),c,(.42,.24,.13));c=m.mix(1,c,m.ramp(v,[(0.,.72),(.35,1.06)]),'MULTIPLY')
    h=m.math('ADD',m.math('MULTIPLY',v,.8),m.math('ADD',m.math('MULTIPLY',v2,.3),m.math('MULTIPLY',cr,.7)));m.set(Base_Color=c,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',w,-.4),cr),[(.1,.34),(.6,.58)]),Normal=m.bump(h,.42,.0006,m.bump(m.noise(26,4),.20,.003)));m.p.inputs['Specular IOR Level'].default_value=.45;return m
def dust():m=Mat('dust');m.set(Base_Color=(.42,.38,.33),Roughness=.9);return m
def glow(col,p):e=Mat('e');e.n.remove(e.p);em=e.n.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=p;e.l.new(em.outputs[0],e.o.inputs[0]);return e
def coin_mat(k,tone,R):
    m=Mat(f'coin{k}');q=m.co((1/(2*R),1/(2*R),1),(0,0,0),'Object',(.5,.5,0));h=m.img(f'{TEX}/coin{k}.png',q,'EXTEND');lo,hi={'n':((.20,.185,.165),(.66,.635,.59)),'c':((.16,.065,.035),(.62,.34,.21)),'b':((.20,.13,.05),(.70,.55,.29))}[tone]
    gr=m.noise(420,6,.65);d=m.math('ADD',m.math('MULTIPLY',h,1.25),m.math('MULTIPLY',m.math('SUBTRACT',gr,.5),.55));c=m.mix(m.ramp(d,[(.02,0.),(.42,1.)]),lo,hi);c=m.mix(1,c,m.ramp(m.noise(130,4,.6,.6),[(.3,.72),(.7,1.06)]),'MULTIPLY');m.set(Base_Color=c,Metallic=1.,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',h,-.35),m.noise(260,5,.6)),[(.1,.24),(.62,.5)]),Normal=m.bump(h,1.,.00055));return m
def coin(k,tone,loc,rot,R=.0121):
    T=.0009;p=[(0,-T),(R*.90,-T),(R*.965,-T*1.12),(R,-T*.7),(R,T*.7),(R*.965,T*1.12),(R*.915,T*1.12),(R*.90,T),(R*.5,T),(0,T)];o=revolve(f'coin{k}',p,coin_mat(k,tone,R),200);o.location=loc;o.rotation_euler=rot;return o
# ---------------- objects
def sheet(mat,fn,nu=80,nv=40,thick=.00012):
    o=grid('sheet',fn,nu,nv,mat);s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick;return o
def bundle(mat,band,loc,rot,seed,n=58,th=.00021):
    """a banded pack: every note is its own thin sheet, none perfectly square to the next"""
    q=np.random.default_rng(seed);K=14;v=[];f=[];uv=[];drift=np.cumsum(q.normal(0,.00005,(n,2)),0)
    for i in range(n):
        dx,dy=drift[i]+q.normal(0,.00022,2);a=q.normal(0,.0016);z=i*th;x=np.linspace(-NW/2,NW/2,K);u=i/n;b=len(v)
        lift=u*(.0024*(np.abs(x)/(NW/2))**1.6)            # the band holds the middle down, the ends spring up
        for t in(0,1):
            for s in(-1,1):
                for k in range(K):
                    X=x[k]+dx;Y=s*NH/2+dy;v.append((X*math.cos(a)-Y*math.sin(a),X*math.sin(a)+Y*math.cos(a),z+t*th*.80+lift[k]));uv.append((k/(K-1),(s+1)/2) if (t==1 and i==n-1) else (.012,.02+.9*((i*7)%13)/13))
        ix=lambda t,s,k:b+t*2*K+s*K+k
        for k in range(K-1):f+=[(ix(1,0,k),ix(1,0,k+1),ix(1,1,k+1),ix(1,1,k)),(ix(0,0,k),ix(0,0,k+1),ix(1,0,k+1),ix(1,0,k)),(ix(0,1,k),ix(1,1,k),ix(1,1,k+1),ix(0,1,k+1))]
        for k in(0,K-1):f.append((ix(0,0,k),ix(1,0,k),ix(1,1,k),ix(0,1,k)))
    o=obj('pack',v,f,mat,False,np.array(uv));H=n*th;e=.0006;per=[(-NH/2-e,-e*.3),(NH/2+e,-e*.3),(NH/2+e,H+.0004),(-NH/2-e,H+.0004)];P=[]
    for i in range(4):
        a,b=np.array(per[i]),np.array(per[(i+1)%4])
        for t in np.linspace(0,1,12,False):P.append(a+(b-a)*t)
    v=[];f=[];m=len(P)
    for x in(-.0415,-.0125):
        for y,z in P:v.append((x+.0004*math.sin(z*900+y*60),y,z))
    for i in range(m):f.append((i,(i+1)%m,m+(i+1)%m,m+i))
    w=obj('band',v,f,band,False)
    for x in(o,w):x.location=loc;x.rotation_euler=rot
def slab(mat,x=1.6,y0=-1.2,y1=.42,th=.03,z=0):return rbox('slab',(x*2,y1-y0,th),.004,mat,5,(0,(y0+y1)/2,z-th/2))
# ---------------- shots
def shot_A():
    """bank drawer pulled open: five note slots, one note left"""
    world('interior',.63,.75);p=abs_plastic();ch=chrome();dk=steel(0,(.20,.20,.205),.36);W=.082;Hh=.046
    rbox('dr',(.60,.62,.004),.001,dk,3,(0,.02,-.003))
    for x in(-.235,.235):rbox('ds',(.006,.62,.085),.0015,dk,3,(x,.02,.035))
    rbox('df',(.476,.010,.085),.002,dk,4,(0,-.215,.035));rbox('cab',(1.5,.02,.30),.004,abs_plastic((.045,.046,.05),.45),4,(0,.30,.235));slab(wood(1),y0=.29,y1=.9,z=.40)
    rbox('floor',(5*W+.012,.34,.004),.001,p,3,(0,-.03,.004))
    for i in range(6):rbox('w',(.0042,.335,Hh),.0014,p,4,((i-2.5)*W,-.03,.006+Hh/2))
    for y,h in((.137,Hh+.004),(-.050,Hh*.78),(-.198,Hh)):rbox('w',(5*W+.012,.0045,h),.0015,p,4,(0,y,.006+h/2))
    for i in range(5):      # coin cups and a sprung wire over each note slot
        cx=(i-2)*W
        def cup(u,v,cx=cx):x=(u-.5)*(W-.004);y=-.195+v*.143;z=.008+.036*np.abs(2*v-1)**2.6+.012*np.abs(2*u-1)**4;return np.stack([cx+x,y,z],1)
        grid('cup',cup,30,40,p);up=.0145 if i==2 else .0078;x0=cx+.002
        pts=[(x0-.017,.134,.040),(x0-.017,.120,.038),(x0-.016,.070,.024+up*.3),(x0-.015,.028,up+.002),(x0-.012,.012,up-.0012),(x0-.004,.006,up-.001),(x0+.004,.006,up-.001),(x0+.012,.012,up-.0012),(x0+.015,.028,up+.002),(x0+.016,.070,.024+up*.3),(x0+.017,.120,.038),(x0+.017,.134,.040)];tube('clip',pts,.00135,ch,12)
    def fn(u,v):x=(u-.5)*NH;y=(v-.5)*NW;return np.stack([x+.002*np.sin(v*3),y+.040,.0085+.0045*np.sin(v*math.pi)*(.4+.6*u)*(1-.75*np.exp(-((v-.40)/.10)**2))+.0135*np.maximum(0,v-.72)**1.2+.016*np.maximum(0,.16-v)+.0008*np.sin(u*6+v*5)],1)
    o=sheet(notepaper('noteA'),fn,60,110);me=o.data.uv_layers[0].data;a=np.empty(len(me)*2,np.float32);me.foreach_get('uv',a);a=a.reshape(-1,2);me.foreach_set('uv',np.stack([a[:,1],1-a[:,0]],1).ravel());o.rotation_euler=(0,0,-.05);o.location=(.001,.0,.0)
    R=random.Random(3)
    for cx,n in((-1,3),(0,5),(1,2)):
        for j in range(n):t=R.choice('nncb');coin(R.randint(0,1),t,(cx*W+R.uniform(-.015,.015),-.128+R.uniform(-.022,.022),.0105+.0021*j),(R.uniform(-.16,.16),R.uniform(-.16,.16),R.uniform(0,6)),R.choice((.0095,.0118,.0131)))
    crumbs(330,((-.2,.2),(-.03,.135)),dust(),.006,(.00014,.0006),3)
    area((-.65,-.05,.85),(0,.02,.0),(.55,.7),20,(1,.95,.88));area((.75,-.5,.55),(0,0,.02),(.5,.5),4.0,(.76,.87,1))
    camera((.075,-.60,.56),(.004,-.006,.012),70,3.2,(.0,.012,.014),2);PTS.update(last=(.005,.055,.014),empty=(-W,.05,.010),emptyR=(W,.05,.010))
def shot_B():
    """a printed checklist on a kitchen table, pen beside it"""
    world('interior',.60,.70);slab(wood(1),y1=.55);PW,PH=.170,.220
    def fn(u,v):x=(u-.5)*PW;y=(v-.5)*PH;return np.stack([x,y,.0006+.0011*np.sin(u*3.1)*(1+np.sin(v*4+1))+.09*np.maximum(0,u-.78)**2*np.maximum(0,v-.6)+.0009*np.exp(-((v-.5)/.012)**2)],1)
    o=sheet(paper((.86,.85,.82),.5,.06,f'{TEX}/check.png'),fn,120,150);rz=.17;o.rotation_euler=(0,0,rz);o.location=(.036,-.004,.0);pp=lambda px,py:(lambda x,y:(x*math.cos(rz)-y*math.sin(rz)+.036,x*math.sin(rz)+y*math.cos(rz)-.004,.0022))((px/1700-.5)*PW,(.5-py/2200)*PH)
    pb=abs_plastic((.012,.02,.05),.22);st=chrome();pen=bpy.data.objects.new('pn',None);bpy.context.collection.objects.link(pen)
    for pr,mt in(([(0,0),(.0004,.0001),(.0006,.0025),(.0016,.007),(.0036,.018),(.0043,.028),(.0044,.030)],st),([(.0044,.030),(.0048,.0305),(.0050,.05),(.0050,.080),(.0048,.082)],pb),([(.0048,.082),(.0051,.0823),(.0051,.0845),(.0049,.085)],st),([(.0049,.085),(.0050,.09),(.0047,.132),(.0040,.134),(.0025,.1342),(.0024,.139),(.0018,.1398),(0,.14)],pb)):revolve('pp',pr,mt,80).parent=pen
    rbox('clip',(.0022,.0009,.040),.0004,st,3,(0,.0066,.110)).parent=pen;pen.rotation_euler=(0,math.radians(90),.62);pen.location=(-.004,-.082,.0068)
    MUG=[(0,.0045),(.0265,.0022),(.0310,.0012),(.0345,.006),(.0390,.016),(.0412,.032),(.0415,.055),(.0412,.076),(.0408,.0876),(.0396,.0880),(.0384,.0868),(.0380,.083),(.0380,.055),(.0350,.017),(.014,.0072),(0,.0070)];g=Mat('mug');g.set(Base_Color=(.42,.13,.07),Roughness=.25);u=revolve('mug',smooth_prof(MUG,4),g,120);u.location=(-.075,.27,0);h=tube('h',[(.038,0,.073),(.064,0,.071),(.0665,0,.052),(.047,0,.025),(.037,0,.022)],.0056,g);h.parent=u
    for x,y in((.10,.33),(.16,.42)):q=revolve('cd',[(0,0),(.024,0),(.026,.004),(.025,.06),(.022,.062),(0,.058)],paper((.75,.68,.55)),60);q.location=(x,y,0)
    crumbs(190,((-.2,.2),(-.15,.3)),dust(),0,(.00012,.0005),9);area((-.7,.42,.55),(0,0,0),(.5,.7),15,(1,.93,.82));area((.8,-.5,.6),(0,0,0),(.5,.5),2.0,(.82,.9,1))
    camera((-.02,-.36,.265),(-.004,.006,.0),88,3.5,pp(420,1010),-3);PTS.update(box=pp(236,1034),q0=pp(165,950),q1=pp(1560,950),q2=pp(1560,1122),q3=pp(165,1122),t0=pp(204,1036),t1=pp(238,1078),t2=pp(335,955))
def shot_C():
    """cash machine fascia, slot lit and empty"""
    world('interior',.36,.55);s=steel(0);bk=abs_plastic((.018,.018,.02),.30);HX,HZ=.078,.0085
    for(x0,x1,z0,z1) in((-.6,.6,HZ+.010,.088),(-.6,.6,-.062,-HZ-.010),(-.6,-HX-.012,-HZ-.010,HZ+.010),(HX+.012,.6,-HZ-.010,HZ+.010)):rbox('pan',(x1-x0,.006,z1-z0),.0007,s,3,((x0+x1)/2,.003,(z0+z1)/2))
    def fr(name,ox,oz,ix,iz,y,d,m,r=.004):o=curve2d(name,[rrect(ox*2,oz*2,r),rrect(ix*2,iz*2,r*.5)[::-1]],d,.0007,m);o.rotation_euler=(math.radians(90),0,0);o.location=(0,y,0);return o
    fr('bez',HX+.013,HZ+.011,HX+.004,HZ+.0030,-.0030,.0045,bk,.006);fr('led',HX+.0045,HZ+.0036,HX+.0022,HZ+.0014,.0008,.0030,glow((.14,1.,.40),1.35),.003)
    for z,ti in((.0048,.35),(-.0048,-.35)):rbox('lip',(HX*2+.006,.012,.0075),.002,bk,4,(0,.016,z),(ti,0,0))
    rbox('in',(HX*2+.02,.004,.05),.001,abs_plastic((.006,.006,.006),.6),2,(0,.030,0))
    for x in(-.045,0,.045):q=revolve('rl',[(0,-.010),(.0042,-.010),(.0045,-.009),(.0045,.009),(.0042,.010),(0,.010)],abs_plastic((.03,.03,.03),.6),40);q.rotation_euler=(0,math.radians(90),0);q.location=(x,.020,-.0015)
    for x in(-.128,.128):q=revolve('sc',[(0,-.0012),(.0032,-.0014),(.0040,-.0006),(.0042,.0006)],chrome(.22),50);q.rotation_euler=(math.radians(90),0,0);q.location=(x,-.0002,.032)
    rbox('scrn',(.30,.012,.20),.004,bk,4,(-.02,.02,.195));rbox('gl',(.262,.002,.165),.001,glow((.05,.14,.34),.85),2,(-.02,.0125,.197))
    for x,z,w,h in((-.07,.235,.10,.018),(-.07,.205,.07,.010),(.05,.165,.08,.024),(-.07,.165,.08,.024)):rbox('ui',(w,.001,h),.0004,glow((.30,.48,.75),.75),2,(x,.0108,z))
    rbox('shelf',(1.2,.26,.012),.003,s,4,(0,-.118,-.093),(math.radians(16),0,0));key=steel(0,(.62,.61,.59),.24)      # sloping shelf with a blank keypad
    for i in range(4):
        for j in range(4):rbox('key',(.0165,.0145,.0065),.0022,key,4,(-.040+i*.0215,-.108-j*.0195,-.0815-j*.0056),(math.radians(16),0,0))
    rbox('kp',(.098,.088,.004),.003,bk,4,(-.008,-.138,-.0935),(math.radians(16),0,0))
    area((-.55,-.55,.55),(0,0,0),(.45,.6),9,(1,.93,.84));area((.7,-.35,.25),(0,0,0),(.25,.7),4.5,(.72,.85,1));area((0,-.8,.9),(0,-.1,-.08),(.9,.2),6,(1,.97,.92))
    camera((.215,-.66,.165),(.004,0,-.006),62,2.4,(-.01,-.004,0),1.2);PTS.update(slot=(.0,.0,0),slotL=(-.078,-.003,0),slotR=(.078,-.003,0),st=(0,-.003,.0085),sb=(0,-.003,-.0085))
def shot_D():
    """banded packs of invented notes on a steel shelf"""
    world('interior',.66,.62);slab(steel(0,(.42,.42,.42),.34),y1=.9);A,B=notepaper('noteA',.02),notepaper('noteB',.02);kr=paper((.66,.50,.33),.7,.02,strength=.35);wh=paper((.80,.79,.75),.6,.03,strength=.2);R=random.Random(6);H=.0136
    for col,(x,y,n) in enumerate(((0,0,4),(-.166,.012,6),(.166,.02,3),(-.05,.105,7),(.115,.118,6),(-.215,.125,8),(.02,.23,8),(-.14,.25,7),(.18,.25,9),(.0,.36,9),(-.2,.38,10),(.2,.37,8))):
        for k in range(n):bundle(A if (col*3+k)%5 else B,wh if (col+k)%3 else kr,(x+R.uniform(-.004,.004),y+R.uniform(-.003,.003),.0005+k*H),(0,0,R.gauss(0,.035)),col*20+k)
    crumbs(120,((-.25,.25),(-.2,.0)),dust(),0,(.00012,.0005),5)
    area((-.7,-.15,.62),(0,.05,.03),(.5,.6),15,(1,.94,.86));area((.8,-.4,.5),(0,0,.03),(.5,.5),3.,(.78,.88,1))
    camera((-.16,-.50,.235),(.0,.025,.036),82,3.5,(-.018,-.034,.045),-2);PTS.update(band=(-.027,-.036,.030),top=(.05,.0,.055))
def shot_E():
    """a worn wallet with one note showing, on a table at home"""
    world('interior',.64,.62);slab(wood(0),y1=.6);le=leather();W,D=.112,.090
    def fn(u,v):      # one piece of leather folded over itself: bottom panel, spine, top panel
        s=v*(2*D+.030);x=(u-.5)*W;y=np.where(s<D,-D/2+s,np.where(s<D+.03,D/2+.0095*np.sin((s-D)/.03*math.pi),D/2-(s-D-.03)));z=np.where(s<D,.0022,np.where(s<D+.03,.0022+.0075*(1-np.cos((s-D)/.03*math.pi)),.0172+(s-D-.03)*.075));z=z+.0011*np.sin(u*7+v*9)+.0016*np.sin(u*math.pi)*(s>D+.03)-.0022*(np.abs(2*u-1)**5)*(s>D+.03);return np.stack([x*(1+.006*np.sin(v*11)),y,z],1)
    par=bpy.data.objects.new('w',None);bpy.context.collection.objects.link(par);o=grid('leather',fn,200,300,le);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.0017;s.offset=0;b=o.modifiers.new('b','BEVEL');b.width=.0005;b.segments=3;b.limit_method='ANGLE';o.parent=par
    th=Mat('thread');th.set(Base_Color=(.62,.50,.34),Roughness=.8)
    def st(u,v):p=fn(np.array([u]),np.array([v]))[0];return p+np.array([0,0,.0011])
    tot=2*D+.030;v0,v1=(D+.034)/tot,(tot-.0042)/tot
    P=[(u,v1) for u in np.linspace(.04,.96,34)]+[(.04,v) for v in np.linspace(v0,v1,27)]+[(.96,v) for v in np.linspace(v0,v1,27)]
    for i,(u,v) in enumerate(P):
        d=(.0085,0) if i<34 else (0,.0062);a,b_=st(u-d[0],v-d[1]),st(u+d[0],min(v+d[1],v1));c=(a+b_)/2+np.array([0,0,.0004]);tube('st',[tuple(a),tuple(c),tuple(c),tuple(b_)],.00038,th,8).parent=par
    A=notepaper('noteA',.08);lin=leather((.07,.035,.02))
    def nf(u,v):return np.stack([(u-.5)*NW*.94,(v-.5)*NH,.0075+.0024*np.sin(u*4+1)*(1-v)+.0065*np.maximum(0,.45-v)**1.4+.0006*np.sin(u*17)*(1-v)],1)
    q=sheet(A,nf,110,50);q.location=(0,-.038,0);q.rotation_euler=(0,0,.055);q.parent=par
    for k in range(2):q=rbox('pk',(W-.006,.060,.0011),.0005,lin,3,(0,.008-.006*k,.0046+.0013*k));q.parent=par
    par.rotation_euler=(0,0,-.30);par.location=(.0,.018,.0)
    coin(1,'b',(.060,-.082,.0011),(0,0,.7));coin(0,'n',(.040,-.098,.0011),(0,0,2.),.0106);coin(1,'n',(.0565,-.096,.0024),(.10,.05,2.6),.0095)
    ky=chrome(.22);head=[(.012*math.cos(t),.011*math.sin(t)) for t in np.linspace(.35,2*math.pi-.35,40)];blade=[(.0105,-.0040),(.046,-.0040),(.050,-.0010),(.046,.0040)]+[(.046-.0034*i-(.0017 if j else 0),.0040-(.0021 if j and i%3 else .0009 if j else 0)) for i in range(8) for j in(0,1)]+[(.0105,.0040)]
    hole=[(-.0065+.0028*math.cos(t),.0028*math.sin(t)) for t in np.linspace(0,-2*math.pi,24,False)];q=curve2d('key',[head+blade,hole],.0009,.00025,ky);q.location=(-.085,.115,.0014);q.rotation_euler=(0,0,.5)
    tube('ring',[(-.094+.0135*math.cos(t),.107+.0135*math.sin(t),.0030+.001*math.sin(t)) for t in np.linspace(0,2*math.pi,24,False)],.0011,ky,12,True)
    crumbs(170,((-.25,.25),(-.2,.35)),dust(),0,(.00012,.0005),8);area((-.7,.35,.50),(0,0,0),(.45,.6),13.5,(1,.90,.76));area((.75,-.5,.6),(0,0,0),(.5,.5),2.4,(.78,.88,1))
    camera((.060,-.47,.345),(.002,-.012,.008),82,3.8,(.01,-.040,.018),2.5);PTS.update(note=(.0,-.055,.012),wallet=(0,.02,.026))
def shot_F():
    """flashlight, folded notes and batteries on a table in a dim room"""
    world('interior',.70,.10,0,(.45,.62,1.),.6);slab(wood(2),y1=.7);bl=abs_plastic((.016,.016,.018),.30);al=Mat('al');fl=bpy.data.objects.new('f',None);bpy.context.collection.objects.link(fl)
    al.set(Base_Color=(.030,.031,.034),Metallic=.75,Roughness=al.ramp(al.noise(160,5),[(.3,.30),(.7,.46)]),Normal=al.bump(al.noise(900,3),.15,.0002));ch=chrome(.1)
    body=[(0,-.118),(.0115,-.118),(.0128,-.1165),(.0130,-.112),(.0130,-.100),(.0122,-.098),(.0122,-.095),(.0132,-.093)]
    for i in range(22):z=-.092+i*.0030;body+=[(.0132,z),(.0132,z+.0014),(.0125,z+.0018),(.0125,z+.0027)]
    body+=[(.0132,-.024),(.0134,-.014),(.0175,-.004),(.0195,.004),(.0198,.020),(.0190,.0215),(.0178,.0215),(.0172,.019)]
    revolve('body',body,al,160).parent=fl;revolve('refl',[(.0172,.019),(.0150,.012),(.0100,.004),(.0045,-.001),(.0030,-.002),(0,-.002)],ch,100).parent=fl;revolve('lens',[(0,.0185),(.0172,.0185)],glass(smudge=True),80).parent=fl
    revolve('led',[(0,.0014),(.0022,.0010),(.0026,-.001)],glow((1.,.86,.62),900),30).parent=fl;rbox('sw',(.010,.006,.016),.002,bl,4,(0,.0125,-.030)).parent=fl
    d=Vector((math.sin(math.radians(62)),-math.cos(math.radians(62)),0));fl.location=(-.052,.050,.0199);fl.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    sp=bpy.data.lights.new('s','SPOT');sp.energy=9.5;sp.color=(1,.87,.66);sp.spot_size=math.radians(58);sp.spot_blend=.75;sp.shadow_soft_size=.012;so=bpy.data.objects.new('s',sp);bpy.context.collection.objects.link(so);so.location=Vector(fl.location)+d*.026+Vector((0,0,.004));so.rotation_euler=(d+Vector((0,0,-.10))).to_track_quat('-Z','Y').to_euler()
    A,B=notepaper('noteA',.12),notepaper('noteB',.12)
    for k,(m,x,y,rz,z) in enumerate(((B,.030,-.030,.42,.0),(A,.022,-.040,.20,.0016),(A,.016,-.047,.02,.0034))):
        def nf(u,v,k=k):return np.stack([(u-.5)*NW,(v-.5)*NH,.0008+.0075*np.abs(2*u-1)**2.2*(.5+.25*k)+.0012*np.sin(u*5+k)+.0008*np.sin(v*6+k*2)+.0012*np.exp(-((u-.5)/.015)**2)],1)
        q=sheet(m,nf,120,50);q.location=(x,y,z);q.rotation_euler=(0,0,rz)
    st=Mat('bat');st.set(Base_Color=st.mix(st.ramp(st.noise(60,6),[(.45,0.),(.75,.5)]),(.10,.12,.14),(.3,.3,.3)),Metallic=.3,Roughness=.32);cp=Mat('cop');cp.set(Base_Color=(.70,.36,.18),Metallic=1.,Roughness=.28)
    for x,y,rz in((.062,.074,.5),(.074,.092,.62)):
        g=bpy.data.objects.new('b',None);bpy.context.collection.objects.link(g)
        for pr,m in(([(0,-.0245),(.0060,-.0245),(.0068,-.0240),(.0071,-.0225),(.0071,.010)],st),([(.0071,.010),(.0071,.0215),(.0064,.0230),(.0030,.0232)],cp),([(.0030,.0232),(.0027,.0246),(0,.0248)],ch)):revolve('bt',pr,m,60).parent=g
        g.rotation_euler=(math.radians(90),0,rz);g.location=(x,y,.0072)
    crumbs(260,((-.2,.2),(-.2,.3)),dust(),0,(.00012,.0005),5)
    area((-.4,1.1,.8),(0,0,.05),(1.1,.8),9.5,(.50,.68,1.));area((.7,-.45,.55),(0,0,0),(.4,.4),1.3,(.55,.70,1));bg=glow((1,.62,.30),5)
    for x,y,z in((-.5,2.6,.30),(.35,3.2,.42),(.1,2.9,.12)):q=revolve('b',[(.045*math.sin(t),.045*math.cos(t)) for t in np.linspace(0,math.pi,15)],bg,28);q.location=(x,y,z)
    camera((.035,-.52,.325),(-.004,-.002,.010),70,3.2,(.004,-.045,.010),-2);PTS.update(notes=(.03,-.05,.010),light=(-.10,.075,.03),lens=tuple(Vector(fl.location)+d*.022),bend=tuple(Vector(fl.location)+d*.20))
def rrect(w,h,r,n=10):
    P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):a=math.radians(a0+90*i/n);P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return P
def curve2d(name,loops,ext,bev,mat,loc=(0,0,0),rot=(0,0,0)):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=3
    for L in loops:
        s=c.splines.new('POLY');s.points.add(len(L)-1);s.use_cyclic_u=True
        for i,p in enumerate(L):s.points[i].co=(*p,0,1)
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(mat.m);o.location=loc;o.rotation_euler=rot;return o
def pp_(px,py,rz=.17):x,y=(px/1700-.5)*.170,(.5-py/2200)*.220;return (x*math.cos(rz)-y*math.sin(rz)+.036,x*math.sin(rz)+y*math.cos(rz)-.004,.0022)
# second camera positions in the same sets: new angle, new lens, new focus
ALT=dict(G=('B',lambda:camera((-.075,-.245,.155),pp_(430,1050),84,4.0,pp_(400,1036),-4)),H=('C',lambda:camera((-.235,-.43,.085),(.006,0,.004),70,2.2,(-.030,-.004,0),-2.5)),I=('A',lambda:camera((-.150,-.40,.330),(-.052,.030,.012),78,2.8,(-.066,.022,.010),-3)))
if __name__=='__main__':
    s,sc,n,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),os.path.abspath(sys.argv[4]);fl=sys.argv[5] if len(sys.argv)>5 else ''
    base=ALT[s][0] if s in ALT else s;reset(sc,n,dict(A=.0,B=-.25,C=.0,D=.0,E=.0,F=.1)[base]);bpy.context.scene.cycles.time_limit=float(os.environ.get('TL','0'));globals()['shot_'+base]();s in ALT and ALT[s][1]();bpy.context.view_layer.update();S=bpy.context.scene
    json.dump({k:[round(float(q),4) for q in ((lambda v:(v.x,1-v.y))(w2c(S,S.camera,Vector(p))))] for k,p in PTS.items()},open(os.path.join(os.path.dirname(out),f'points_{s}.json'),'w'))
    if 'd' in fl:depth(out.replace('.png','_depth.png'))
    render(out)
