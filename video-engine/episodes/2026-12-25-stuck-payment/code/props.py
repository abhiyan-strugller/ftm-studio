"""Worn everyday materials and small helpers (taken over from the small-bills episode)."""
import math,random,numpy as np,bpy
from mathutils import Vector,Matrix
from lib import *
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
def paper(col=(.80,.79,.765),r=.55,tr=.15,img=None,strength=.12):
    m=Mat('paper');f=m.noise(900,5,.7,1);c=m.mix(1,col,m.ramp(m.noise(40,5),[(.3,.93),(.7,1.02)]),'MULTIPLY')
    if img:c=m.mix(1,c,m.img(img,None,'EXTEND','sRGB'),'MULTIPLY')
    nb=m.bump(f,strength,.0002,m.bump(m.noise(30,4,.6,1),.10,.003));m.set(Base_Color=c,Roughness=r,Normal=nb);t=m.n.new('ShaderNodeBsdfTranslucent');m.plug(c,t.inputs[0]);x=m.n.new('ShaderNodeMixShader');x.inputs[0].default_value=tr;m.l.new(m.p.outputs[0],x.inputs[1]);m.l.new(t.outputs[0],x.inputs[2]);m.l.new(x.outputs[0],m.o.inputs[0]);return m
def leather(col=(.17,.075,.034)):
    m=Mat('leather');v=m.vor(620,'Distance');v2=m.vor(1300,'Distance');cr=m.noise(90,8,.72,1.4);w=m.ramp(m.noise(22,7,.65,.8),[(.40,0.),(.72,1.)]);pt=m.ramp(m.geo('Pointiness'),[(.50,0.),(.56,1.)]);c=m.mix(m.math('MULTIPLY',w,.55),col,tuple(min(1,x*2.3) for x in col));c=m.mix(m.math('MULTIPLY',pt,.55),c,(.42,.24,.13));c=m.mix(1,c,m.ramp(v,[(0.,.72),(.35,1.06)]),'MULTIPLY')
    h=m.math('ADD',m.math('MULTIPLY',v,.8),m.math('ADD',m.math('MULTIPLY',v2,.3),m.math('MULTIPLY',cr,.7)));m.set(Base_Color=c,Roughness=m.ramp(m.math('ADD',m.math('MULTIPLY',w,-.4),cr),[(.1,.34),(.6,.58)]),Normal=m.bump(h,.42,.0006,m.bump(m.noise(26,4),.20,.003)));m.p.inputs['Specular IOR Level'].default_value=.45;return m
def dust():m=Mat('dust');m.set(Base_Color=(.42,.38,.33),Roughness=.9);return m
def glow(col,p):e=Mat('e');e.n.remove(e.p);em=e.n.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=p;e.l.new(em.outputs[0],e.o.inputs[0]);return e
def sheet(mat,fn,nu=80,nv=40,thick=.00012):
    o=grid('sheet',fn,nu,nv,mat);s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick;return o
def slab(mat,x=1.6,y0=-1.2,y1=.42,th=.03,z=0):return rbox('slab',(x*2,y1-y0,th),.004,mat,5,(0,(y0+y1)/2,z-th/2))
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
