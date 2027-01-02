"""Photographs made with Blender/Cycles: real sizes in metres, worn materials, lens, light, depth picture, saved points.

code/scenes.py of an episode:   from engine.blender import *
                                @shot(exposure=.05)
                                def A():
                                    ...build, light...; camera(...); point("slot", (x, y, z))
The camera looks along +Y, Z is up. In the finished picture the subject belongs between 28 % and 68 % of the height."""
import glob
import json
import math
import os
import random
import sysconfig
import time
from types import SimpleNamespace

import bpy                                           # first: it brings bmesh and mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector             # noqa: F401

from .draw import center, clamp, ease, fit, lerp, pill, put, rgba, rr, smooth, smoother, surface, tw      # noqa: F401  (lettering for printed things)
from .episode import HOME, path

rad = math.radians


# ------------------------------------------------------------------ shots
SHOTS, POINTS, _KEPT = {}, {}, {}


def shot(exposure=0., time=130, samples=150, scale=1., look="AgX - Medium High Contrast"):
    """marks a function of scenes.py as a picture. time: seconds of rendering at most; scale: larger than the film (1.3) if the camera goes in close"""
    def keep(fn):
        SHOTS[fn.__name__] = fn, SimpleNamespace(exposure=exposure, time=time, samples=samples, scale=scale, look=look)
        return fn
    return keep


def point(name, place, o=None):
    """remembers where something is, for a tag or a light in film.py. place in metres; o = measured from this object"""
    bpy.context.view_layer.update()
    POINTS[name] = tuple(o.matrix_world @ Vector(place)) if o else tuple(place)


def once(key, make):
    """builds a material or mesh only the first time: once("dark", lambda: plain((.1, .1, .1)))"""
    if key not in _KEPT:
        _KEPT[key] = make()
    return _KEPT[key]


def reset(scale=1., samples=150, exposure=0., look="AgX - Medium High Contrast"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    POINTS.clear()
    _KEPT.clear()
    s = bpy.context.scene
    r, c = s.render, s.cycles
    r.engine, c.device, c.samples = "CYCLES", "CPU", samples
    c.use_adaptive_sampling, c.adaptive_threshold = True, .012
    c.use_denoising, c.denoiser, c.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    c.max_bounces, c.transmission_bounces, c.transparent_max_bounces = 14, 12, 16
    c.caustics_refractive = c.caustics_reflective = False
    c.sample_clamp_indirect, c.blur_glossy = 6, .6
    c.pixel_filter_type, c.filter_width = "BLACKMAN_HARRIS", 1.7
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, int(round(scale * 100))
    i = r.image_settings
    i.file_format, i.color_mode, i.color_depth = "PNG", "RGB", "16"
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = "AgX", look, exposure
    return s


# ------------------------------------------------------------------ light and camera
def hdr_path(name):
    hit = glob.glob(os.path.join(sysconfig.get_paths()["purelib"], "bpy", "*", "datafiles", "studiolights", "world", name + ".exr"))
    if not hit:
        raise SystemExit(f"no light panorama {name!r}; there are city courtyard forest interior night studio sunrise sunset")
    return hit[0]


def world(name, behind=.5, strength=1., pitch=0, tint=None, sat=1.):
    """light from a panorama: city courtyard forest interior night studio sunrise sunset. behind = which part of it (0..1) stands behind the subject"""
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    tc, mp, e = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexEnvironment")
    mp.inputs["Rotation"].default_value = rad(pitch), 0, rad(-(behind - .5) * 360 - 90)
    e.image, e.interpolation = bpy.data.images.load(hdr_path(name)), "Cubic"
    hs, b, o = n.new("ShaderNodeHueSaturation"), n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld")
    hs.inputs["Saturation"].default_value, b.inputs["Strength"].default_value = sat, strength
    l.new(tc.outputs["Generated"], mp.inputs[0])
    l.new(mp.outputs[0], e.inputs[0])
    l.new(e.outputs[0], hs.inputs["Color"])
    src = hs.outputs[0]
    if tint:
        m = n.new("ShaderNodeVectorMath")
        m.operation, m.inputs[1].default_value = "MULTIPLY", tint
        l.new(src, m.inputs[0])
        src = m.outputs[0]
    l.new(src, b.inputs[0])
    l.new(b.outputs[0], o.inputs[0])
    return b


def _look_at(loc, target):
    return (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=85, f=2.8, focus=None, roll=0, shift=(0, 0)):
    """a second call replaces the first"""
    s = bpy.context.scene
    if s.camera:
        bpy.data.objects.remove(s.camera)
    cd = bpy.data.cameras.new("c")
    c = s.camera = bpy.data.objects.new("c", cd)
    s.collection.objects.link(c)
    c.location, c.rotation_euler = loc, _look_at(loc, target)
    c.rotation_euler.rotate_axis("Z", rad(roll))
    cd.lens, cd.sensor_width, cd.clip_start, cd.clip_end = lens, 36, .005, 500
    cd.shift_x, cd.shift_y = shift
    cd.dof.use_dof, cd.dof.aperture_fstop, cd.dof.aperture_blades, cd.dof.aperture_rotation = True, f, 9, .3
    cd.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).dot(c.rotation_euler.to_matrix() @ Vector((0, 0, -1)))
    bpy.context.view_layer.update()
    return c


def from_camera(distance, right, up):
    """a place in front of the camera (call camera first)"""
    bpy.context.view_layer.update()
    return bpy.context.scene.camera.matrix_world @ Vector((right, up, -distance))


def area(loc, target, size, power, col=(1, 1, 1), shape="RECTANGLE", spread=180):
    """a soft light; size in metres (one number or width, height), power in watts"""
    d = bpy.data.lights.new("a", "AREA")
    w, h = size if isinstance(size, (tuple, list)) else (size, size)
    d.shape, d.size, d.size_y, d.energy, d.color, d.spread = shape, w, h, power, col, rad(spread)
    o = bpy.data.objects.new("a", d)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, _look_at(loc, target)
    return o


def bokeh(n, distance, right, up, seed, cols, power=(6, 22), size=(.010, .016)):
    """out-of-focus lamps far behind the subject; distance, right, up = from, to (right and up as a share of the distance); call camera first"""
    q = random.Random(seed)
    for _ in range(n):
        d = q.uniform(*distance)
        o = revolve([(math.sin(t), math.cos(t)) for t in np.linspace(0, math.pi, 11)], glow(q.choice(cols), q.uniform(*power)), 18)
        o.scale = [q.uniform(*size)] * 3
        o.location = from_camera(d, q.uniform(*right) * d, q.uniform(*up) * d)


# ------------------------------------------------------------------ building materials out of nodes
class Mat:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.n, self.l = self.m.node_tree.nodes, self.m.node_tree.links
        self.n.clear()
        self.p, self.o, self.tc = self.n.new("ShaderNodeBsdfPrincipled"), self.n.new("ShaderNodeOutputMaterial"), self.n.new("ShaderNodeTexCoord")
        self.l.new(self.p.outputs[0], self.o.inputs[0])

    def set(self, **k):
        """Base_Color= Roughness= Metallic= Normal= Transmission_Weight= ... : a number, a colour or the output of a node"""
        for a, v in k.items():
            self.plug(v, self.p.inputs[a.replace("_", " ")])
        return self

    def plug(self, v, i):
        if hasattr(v, "is_output"):
            self.l.new(v, i)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and i.type == "RGBA":
            i.default_value = (*v, 1)
        else:
            i.default_value = v

    def _node(self, kind, *ins, **names):
        q = self.n.new("ShaderNode" + kind)
        for i, v in enumerate(ins):
            self.plug(v, q.inputs[i])
        for k, v in names.items():
            self.plug(v, q.inputs[k.replace("_", " ")])
        return q

    def co(self, scale=(1, 1, 1), rot=(0, 0, 0), kind="Object", loc=(0, 0, 0)):
        return self._node("Mapping", self.tc.outputs[kind], Scale=scale, Rotation=rot, Location=loc).outputs[0]

    def noise(self, scale, detail=4, rough=.55, dist=0, v=None):
        return self._node("TexNoise", v or self.tc.outputs["Object"], Scale=scale, Detail=detail, Roughness=rough, Distortion=dist).outputs[0]

    def vor(self, scale, out="Distance", feature="F1", v=None, rand=1):
        q = self.n.new("ShaderNodeTexVoronoi")
        q.feature = feature
        q.inputs["Scale"].default_value, q.inputs["Randomness"].default_value = scale, rand
        self.l.new(v or self.tc.outputs["Object"], q.inputs["Vector"])
        return q.outputs[out]

    def ramp(self, f, stops, interp="LINEAR"):
        q = self.n.new("ShaderNodeValToRGB")
        e = q.color_ramp
        e.interpolation = interp
        while len(e.elements) < len(stops):
            e.elements.new(.5)
        for el, (p, c) in zip(e.elements, stops):
            el.position, el.color = p, (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        self.l.new(f, q.inputs[0])
        return q.outputs[0]

    def math(self, op, a, b=0., clamp=False):
        q = self._node("Math", a, b)
        q.operation, q.use_clamp = op, clamp
        return q.outputs[0]

    def mix(self, f, a, b, mode="MIX"):
        q = self.n.new("ShaderNodeMix")
        q.data_type, q.blend_type = "RGBA", mode
        for i, v in ((0, f), (6, a), (7, b)):
            self.plug(v, q.inputs[i])
        return q.outputs[2]

    def bump(self, h, strength=.3, dist=.001, normal=None):
        q = self._node("Bump", Strength=strength, Distance=dist, Height=h)
        if normal:
            self.l.new(normal, q.inputs["Normal"])
        return q.outputs[0]

    def img(self, file, v=None, ext="CLIP", cs="Non-Color"):
        q = self.n.new("ShaderNodeTexImage")
        q.image = bpy.data.images.load(file, check_existing=True)
        q.image.colorspace_settings.name, q.extension, q.interpolation = cs, ext, "Cubic"
        self.l.new(v or self.tc.outputs["UV"], q.inputs[0])
        return q.outputs[0]

    def rnd(self):
        """a number that is different for every object"""
        return self.n.new("ShaderNodeObjectInfo").outputs["Random"]

    def attr(self, k):
        q = self.n.new("ShaderNodeAttribute")
        q.attribute_name = k
        return q.outputs["Fac"]

    def geo(self, k):
        return self.n.new("ShaderNodeNewGeometry").outputs[k]

    def shadows(self, col):
        """see-through for shadow rays: light falls through in this colour"""
        mx = self._node("MixShader", self.n.new("ShaderNodeLightPath").outputs["Is Shadow Ray"], self.p.outputs[0], self._node("BsdfTransparent", (*col, 1)).outputs[0])
        self.l.new(mx.outputs[0], self.o.inputs[0])
        return self

    def subsurface(self, weight, radius, scale=1.):
        """light goes a little into the material (radius in metres for r g b)"""
        self.set(Subsurface_Weight=weight, Subsurface_Radius=radius, Subsurface_Scale=scale)
        return self


def _mat(m):
    return m.m if isinstance(m, Mat) else m


# ------------------------------------------------------------------ worn materials
def plain(col, r=.5, sc=60, **k):
    """any matt or satin surface, a little uneven"""
    m = Mat("plain")
    return m.set(Base_Color=m.mix(1, col, m.ramp(m.noise(sc, 5, .65), [(.3, .84), (.7, 1.08)]), "MULTIPLY"), Roughness=m.ramp(m.noise(45, 5), [(.3, max(.02, r - .07)), (.7, r + .08)]), Normal=m.bump(m.noise(1300, 3), .08, .0002), **k)


def steel(axis=0, col=(.56, .555, .54), r=.27):
    """brushed stainless: long brush lines, hairline scratches, greasy smudges"""
    m = Mat("steel")
    br = m.noise(1, 5, .65, 0, m.co([(3, 900, 900), (900, 900, 3)][axis]))
    sm = m.math("MULTIPLY", m.ramp(m.noise(19, 5, .55, .25), [(.45, 0.), (.78, 1.)]), .45)
    h1 = m.ramp(m.noise(1, 2, .5, 0, m.co((12, 1700, 1700), (0, .3, .35))), [(.71, 0.), (.76, 1.)])
    h2 = m.ramp(m.noise(1, 2, .5, 0, m.co((1500, 1500, 16), (.2, .5, .0))), [(.72, 0.), (.77, 1.)])
    S = m.math("ADD", h1, h2, True)
    return m.set(
        Base_Color=m.mix(m.math("MULTIPLY", sm, .35), m.mix(1, col, m.ramp(br, [(.3, .80), (.7, 1.10)]), "MULTIPLY"), (.34, .32, .29)), Metallic=1.,
        Roughness=m.math("ADD", m.math("ADD", m.ramp(br, [(.3, r - .05), (.7, r + .07)]), m.math("MULTIPLY", sm, .16)), m.math("MULTIPLY", S, -.08)),
        Normal=m.bump(m.math("ADD", br, m.math("MULTIPLY", S, -.8)), .16, .00025))


def chrome(r=.13):
    m = Mat("chrome")
    return m.set(Base_Color=m.mix(1, (.70, .69, .67), m.ramp(m.noise(120, 5), [(.3, .55), (.65, 1.05)]), "MULTIPLY"), Metallic=1., Roughness=m.ramp(m.noise(400, 5, .65), [(.3, r), (.7, r + .16)]))


def brass(r=.24):
    m = Mat("brass")
    d = m.ramp(m.noise(70, 6, .68, .5), [(.36, 0.), (.66, 1.)])
    return m.set(Base_Color=m.mix(d, (.16, .085, .028), (.72, .50, .20)), Metallic=1., Roughness=m.ramp(d, [(0., r + .26), (1., r)]), Normal=m.bump(m.noise(300, 4), .08, .0003))


def copper(age=.5, sc=24, r=.17, green=0.):
    """bright where rubbed, brown where touched, dark spots; green = it stood outside"""
    m = Mat("copper")
    t = m.ramp(m.noise(sc, 7, .66, .9), [(.62 - .40 * age, 0.), (.92 - .30 * age, 1.)])
    sp = m.ramp(m.noise(sc * 7, 6, .72, .4), [(.64, 0.), (.76, 1.)])
    s1 = m.ramp(m.noise(1, 3, .6, 0, m.co((50, 1900, 1900), (.1, .2, .3))), [(.68, 0.), (.75, 1.)])
    c = m.mix(m.math("MULTIPLY", sp, .55), m.mix(t, (.93, .53, .36), (.50, .215, .12)), (.20, .085, .050))
    c = m.mix(m.math("MULTIPLY", s1, .30), c, (1., .70, .52))
    ro, me = m.math("ADD", m.math("ADD", r, m.math("MULTIPLY", t, .16)), m.math("MULTIPLY", sp, .22)), 1.
    if green:
        g = m.ramp(m.noise(sc * 1.6, 8, .72, .7), [(.70 - .22 * green, 0.), (.80 - .18 * green, 1.)])
        c, ro, me = m.mix(g, c, (.085, .30, .25)), m.math("ADD", ro, m.math("MULTIPLY", g, .4)), m.math("SUBTRACT", 1., m.math("MULTIPLY", g, .9))
    return m.set(Base_Color=c, Metallic=me, Roughness=ro, Normal=m.bump(m.noise(700, 4, .6), .25, .0003, m.bump(m.noise(sc * 1.3, 3), .10, .002)))


def painted(col=(.105, .135, .165), r=.42):
    """steel with baked paint: fingerprints, rubbed corners that show metal, small chips"""
    m = Mat("painted")
    pt = m.ramp(m.math("ADD", m.geo("Pointiness"), m.math("MULTIPLY", m.noise(60, 6, .7), .05)), [(.545, 0.), (.585, 1.)])
    sm = m.ramp(m.noise(18, 6, .6, .8), [(.42, 0.), (.76, 1.)])
    sc = m.ramp(m.noise(1, 3, .6, 0, m.co((20, 900, 900), (.1, .4, .5))), [(.69, 0.), (.74, 1.)])
    S = m.math("ADD", pt, m.math("MULTIPLY", sc, .35), True)
    c = m.mix(S, m.mix(m.math("MULTIPLY", sm, .20), col, tuple(min(1, x * 1.9) for x in col)), (.46, .44, .41))
    return m.set(Base_Color=c, Metallic=m.math("MULTIPLY", S, .9), Roughness=m.math("ADD", r, m.math("MULTIPLY", sm, .12)), Normal=m.bump(m.noise(420, 3), .07, .0006, m.bump(S, .25, .0004)))


def plastic(col, r=.32, sss=.15):
    """moulded plastic: soft sheen, hairline scratches, finger smudges"""
    m = Mat("plastic")
    sm = m.ramp(m.noise(36, 6, .62, 1.1), [(.42, 0.), (.76, 1.)])
    s1 = m.ramp(m.noise(1, 3, .6, 0, m.co((60, 1900, 1900), (.2, .3, .3))), [(.68, 0.), (.74, 1.)])
    c = m.mix(m.math("MULTIPLY", s1, .22), m.mix(m.math("MULTIPLY", sm, .14), col, (.34, .31, .27)), (.75, .74, .70))
    m.set(Base_Color=c, Roughness=m.math("ADD", m.math("ADD", r, m.math("MULTIPLY", sm, .14)), m.math("MULTIPLY", s1, .12)), Normal=m.bump(m.noise(1100, 3), .10, .0002, m.bump(m.noise(30, 3), .05, .002)))
    return m.subsurface(sss, (.004, .003, .002))


def abs_plastic(col=(.022, .022, .024), r=.38):
    """dark housing of a machine: scratches both ways, dust on top"""
    m = Mat("abs")
    sc = m.ramp(m.noise(1, 3, .6, 0, m.co((40, 1500, 40), (0, 0, .5))), [(.66, 0.), (.73, 1.)])
    s2 = m.ramp(m.noise(1, 3, .6, 0, m.co((1700, 60, 60), (0, 0, .25))), [(.69, 0.), (.75, 1.)])
    S = m.math("ADD", sc, s2, True)
    up = m._node("SeparateXYZ", m.geo("Normal")).outputs[2]
    du = m.math("MULTIPLY", m.ramp(m.noise(55, 8, .72, .6), [(.48, 0.), (.80, 1.)]), m.ramp(up, [(.3, .12), (.9, 1.)]))
    c = m.mix(m.math("MULTIPLY", du, .30), m.mix(m.math("MULTIPLY", S, .16), col, (.30, .30, .31)), (.27, .25, .22))
    return m.set(Base_Color=c, Roughness=m.math("ADD", m.ramp(m.noise(34, 6, .6, .8), [(.35, r - .10), (.7, r + .10)]), m.math("MULTIPLY", du, .2)), Normal=m.bump(m.noise(1500, 2), .14, .0002, m.bump(m.noise(40, 3), .04, .002)))


def rubber(col=(.018, .018, .019), r=.52):
    m = Mat("rubber")
    d = m.ramp(m.noise(30, 8, .7, .6), [(.42, 0.), (.78, 1.)])
    return m.set(Base_Color=m.mix(m.math("MULTIPLY", d, .40), col, (.12, .11, .095)), Roughness=m.math("ADD", m.ramp(m.noise(90, 5), [(.3, r - .08), (.7, r + .08)]), m.math("MULTIPLY", d, .18)), Normal=m.bump(m.noise(900, 4, .6), .20, .0003))


def ceramic(col=(.62, .60, .55), r=.16):
    """glazed stoneware with small dark speckles"""
    m = Mat("ceramic")
    sp = m.ramp(m.noise(700, 3, .6), [(.66, 0.), (.70, 1.)])
    c = m.mix(m.math("MULTIPLY", sp, .6), m.mix(1, col, m.ramp(m.noise(28, 5), [(.3, .90), (.7, 1.04)]), "MULTIPLY"), (.12, .085, .06))
    return m.set(Base_Color=c, Roughness=m.ramp(m.noise(60, 5), [(.3, r - .05), (.7, r + .10)]), Normal=m.bump(m.noise(60, 3), .08, .002), Coat_Weight=.5)


def chalk(col=(.80, .79, .75)):
    """pressed powder: tablets, plaster"""
    m = Mat("chalk")
    h = m.math("ADD", m.noise(1700, 4, .7), m.math("MULTIPLY", m.vor(900), .5))
    m.set(Base_Color=m.mix(1, col, m.ramp(m.noise(420, 5, .7), [(.3, .90), (.7, 1.04)]), "MULTIPLY"), Roughness=.72, Normal=m.bump(h, .34, .00018))
    return m.subsurface(.25, (.0016, .0013, .0010))


def snow(col=(.86, .90, .95)):
    m = Mat("snow")
    m.set(Base_Color=col, Roughness=.55, Normal=m.bump(m.noise(420, 6, .75), .55, .0016, m.bump(m.noise(60, 5), .45, .006)))
    return m.subsurface(.5, (.010, .014, .020))


def wood(tone=0):
    """0 warm brown, 1 light pine, 2 old grey-brown; the grain runs along x"""
    m = Mat("wood")
    q = m._node("SeparateXYZ", m.co())
    y = m.math("ADD", q.outputs[1], m.math("MULTIPLY", m.math("SUBTRACT", m.noise(3.2, 3, .5, 0, m.co((.7, 5, 5))), .5), .09))
    cb = m._node("CombineXYZ", m.math("MULTIPLY", q.outputs[0], .06), y, q.outputs[2]).outputs[0]
    fine = m.noise(1, 4, .7, 0, m.co((22, 1500, 1500)))
    pore = m.ramp(m.noise(1, 3, .6, 0, m.co((95, 2600, 2600), (0, 0, .01))), [(.60, 1.), (.70, .0)])
    dk, md, lt = [((.050, .024, .011), (.115, .058, .027), (.19, .105, .052)), ((.22, .135, .075), (.36, .235, .135), (.47, .33, .205)), ((.060, .045, .034), (.105, .080, .060), (.16, .125, .095))][tone]
    c = m.ramp(m.noise(70, 5, .62, 0, cb), [(.28, dk), (.47, md), (.56, lt), (.72, md)])
    c = m.mix(1, c, m.ramp(fine, [(.25, .70), (.55, 1.), (.8, 1.18)]), "MULTIPLY")
    c = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", 1., pore), .65), c, tuple(x * .35 for x in dk))
    c = m.mix(1, c, m.ramp(m.noise(2.4, 3), [(.3, .82), (.7, 1.12)]), "MULTIPLY")
    scr = m.ramp(m.noise(1, 2, .5, 0, m.co((9, 1400, 9), (0, 0, .9))), [(.70, 0.), (.76, 1.)])
    h = m.math("ADD", m.math("MULTIPLY", pore, .7), m.math("MULTIPLY", fine, .45))
    return m.set(Base_Color=c, Roughness=m.math("ADD", m.ramp(m.noise(18, 7, .6, 1.5), [(.35, .34), (.7, .50)]), m.math("MULTIPLY", scr, .08)), Normal=m.bump(h, .35, .00035, m.bump(m.noise(9, 2), .05, .006)), Specular_IOR_Level=.42)


def paper(col=(.80, .79, .765), r=.55, tr=.15, img=None, strength=.12):
    """img = a print from printed(); tr = how much light shines through"""
    m = Mat("paper")
    c = m.mix(1, col, m.ramp(m.noise(40, 5), [(.3, .93), (.7, 1.02)]), "MULTIPLY")
    if img:
        c = m.mix(1, c, m.img(img, None, "EXTEND", "sRGB"), "MULTIPLY")
    nb = m.bump(m.noise(900, 5, .7, 1), strength, .0002, m.bump(m.noise(30, 4, .6, 1), .10, .003))
    m.set(Base_Color=c, Roughness=r, Normal=nb)
    x = m._node("MixShader", tr, m.p.outputs[0], m._node("BsdfTranslucent", c).outputs[0])
    m.l.new(x.outputs[0], m.o.inputs[0])
    return m


def card(col=(.62, .43, .21), r=.62):
    """manila folders, cardboard: fibres, grease, every sheet a little different"""
    m = Mat("card")
    v, f = m.rnd(), m.noise(700, 5, .7, 1)
    c = m.mix(v, tuple(x * .80 for x in col), tuple(min(1, x * 1.18) for x in col))
    c = m.mix(1, c, m.ramp(f, [(.3, .88), (.7, 1.06)]), "MULTIPLY")
    c = m.mix(m.math("MULTIPLY", m.ramp(m.noise(1500, 3, .7), [(.60, 0.), (.72, 1.)]), .22), c, tuple(x * .44 for x in col))
    c = m.mix(m.math("MULTIPLY", m.ramp(m.noise(16, 6, .6, 1.2), [(.42, 0.), (.80, 1.)]), .26), c, tuple(x * .47 for x in col))
    return m.set(Base_Color=c, Roughness=r, Normal=m.bump(f, .16, .0003, m.bump(m.noise(14, 4), .16, .006)), Specular_IOR_Level=.35)


def leather(col=(.17, .075, .034)):
    m = Mat("leather")
    v, v2, cr = m.vor(620), m.vor(1300), m.noise(90, 8, .72, 1.4)
    w = m.ramp(m.noise(22, 7, .65, .8), [(.40, 0.), (.72, 1.)])
    pt = m.ramp(m.geo("Pointiness"), [(.50, 0.), (.56, 1.)])
    c = m.mix(m.math("MULTIPLY", w, .55), col, tuple(min(1, x * 2.3) for x in col))
    c = m.mix(1, m.mix(m.math("MULTIPLY", pt, .55), c, (.42, .24, .13)), m.ramp(v, [(0., .72), (.35, 1.06)]), "MULTIPLY")
    h = m.math("ADD", m.math("MULTIPLY", v, .8), m.math("ADD", m.math("MULTIPLY", v2, .3), m.math("MULTIPLY", cr, .7)))
    return m.set(Base_Color=c, Roughness=m.ramp(m.math("ADD", m.math("MULTIPLY", w, -.4), cr), [(.1, .34), (.6, .58)]), Normal=m.bump(h, .42, .0006, m.bump(m.noise(26, 4), .20, .003)), Specular_IOR_Level=.45)


def dust():
    return Mat("dust").set(Base_Color=(.42, .38, .33), Roughness=.9)


def glow(col, power):
    """a lamp, a lit sign; put an area light beside it, that one does the lighting"""
    m = Mat("glow")
    m.l.new(m._node("Emission", (*col, 1), power).outputs[0], m.o.inputs[0])
    return m


def glass(tint=(.985, 1, .992), rough=.0, smudge=True):
    m = Mat("glass")
    sm = m.ramp(m.noise(38, 6, .6, .4), [(.45, rough), (.78, rough + (.10 if smudge else 0))])
    return m.set(Base_Color=tint, Roughness=sm, IOR=1.5, Transmission_Weight=1., Normal=m.bump(m.noise(55, 2), .035, .002)).shadows((.93, .95, .94))


def clear(col, rough=.05, shadow=None):
    """see-through coloured plastic that throws coloured light"""
    m = Mat("clear")
    sm = m.ramp(m.noise(40, 6, .6, .6), [(.45, rough), (.78, rough + .12)])
    s1 = m.ramp(m.noise(1, 3, .6, 0, m.co((1700, 1700, 50), (.1, .2, 0))), [(.68, 0.), (.74, 1.)])
    m.set(Base_Color=col, Roughness=m.math("ADD", sm, m.math("MULTIPLY", s1, .2)), IOR=1.47, Transmission_Weight=1., Normal=m.bump(m.noise(60, 3), .06, .001))
    return m.shadows(shadow or tuple(x ** .5 for x in col))


def water():
    """drops and puddles that do not turn black"""
    m = Mat("water")
    m.set(Base_Color=(.98, .99, 1), Roughness=0., IOR=1.33, Transmission_Weight=1., Specular_IOR_Level=.8)
    lp = m.n.new("ShaderNodeLightPath")
    thin = m._node("MixShader", .62, m.p.outputs[0], m._node("BsdfTransparent", (.90, .92, .94, 1)).outputs[0])
    mx = m._node("MixShader", m.math("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"]), thin.outputs[0], m._node("BsdfTransparent", (1, 1, 1, 1)).outputs[0])
    m.l.new(mx.outputs[0], m.o.inputs[0])
    return m


# ------------------------------------------------------------------ prints
def printed(name, w, h, fn, ground=(1, 1, 1), soft=1.3):
    """draws something flat: fn(c) gets a sheet of w x h pixels; put, center, pill, rr, rgba are ready to use -> file for paper(img=), picture(), coin()
    Keep the shape of the thing: a page of .216 x .279 m is 1700 x 2200"""
    import cv2
    s, c = surface(w, h)
    rgba(c, ground)
    c.paint()
    fn(c)
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w, :3]
    out = path("frames/tex", name + ".png")
    cv2.imwrite(out + f".{os.getpid()}.png", cv2.GaussianBlur(a, (0, 0), soft) if soft else a)
    os.replace(out + f".{os.getpid()}.png", out)
    return out


def bars(c, x, y, w, h, n=6, col=(.25, .25, .28), seed=1):
    """grey bars instead of small print, so that nothing in the picture can be read as a real document"""
    q, step = random.Random(seed), h / n
    for i in range(n):
        e, a = x + w * (q.uniform(.45, .8) if i == n - 1 else q.uniform(.9, 1.)), x
        while a < e - step * .3:
            b = min(q.uniform(1.6, 7.) * step * .6, e - a)
            rgba(c, col)
            c.rectangle(a, y + i * step, b, step * .46)
            c.fill()
            a += b + step * .32


def picture(file, r=.4, emit=0, coat=0):
    """a print or a lit screen on a flat face"""
    m = Mat("picture")
    t = m.img(file, None, "EXTEND", "sRGB")
    m.set(Base_Color=t, Roughness=r)
    if emit:
        m.set(Emission_Color=t, Emission_Strength=emit)
    if coat:
        m.set(Coat_Weight=coat, Coat_Roughness=.04)
    return m


# ------------------------------------------------------------------ shapes (metres; rot in radians: rad(30))
def put_at(o, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o.location, o.rotation_euler = loc, rot
    if parent:
        o.parent = parent
    return o


def _new(data, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(data.name if data else "e", data)
    bpy.context.collection.objects.link(o)
    return put_at(o, loc, rot)


def empty(loc=(0, 0, 0), rot=(0, 0, 0)):
    """an invisible handle: give objects .parent = it, then move them together"""
    return _new(None, loc, rot)


def copy(o, loc=(0, 0, 0), rot=(0, 0, 0)):
    """many of the same: build it once, then copy it (building gets slower with every object)"""
    q = o.copy()
    bpy.context.collection.objects.link(q)
    return put_at(q, loc, rot)


def obj(v, f, mat=None, smooth=True, uv=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """any mesh: corners, faces"""
    me = bpy.data.meshes.new("mesh")
    me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv is not None:
        idx = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", idx)
        me.uv_layers.new().data.foreach_set("uv", np.asarray(uv, np.float32)[idx].ravel())
    if mat:
        me.materials.append(_mat(mat))
    return _new(me, loc, rot)


def _tidy(o):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def _shade(o, angle=40):
    """flat faces stay flat, rounded edges stay round, corners sharper than the angle stay sharp"""
    b = bmesh.new()
    b.from_mesh(o.data)
    for f in b.faces:
        f.smooth = True
    for e in b.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < rad(angle)
    b.to_mesh(o.data)
    b.free()
    if "shade" not in o.modifiers:
        o.modifiers.new("shade", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def _solid(bm, mat, loc, rot, angle=40):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("solid")
    bm.to_mesh(me)
    bm.free()
    if mat:
        me.materials.append(_mat(mat))
    return _shade(_new(me, loc, rot), angle)


def box(size, mat, loc=(0, 0, 0), rot=(0, 0, 0), r=None, seg=4, top=1.):
    """r = radius of the edges (a 25th of the smallest side if you say nothing); top = how large the upper face is"""
    size = size if isinstance(size, (tuple, list)) else (size,) * 3
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    r = min(size) / 25 if r is None else r
    for v in bm.verts:
        k = top if v.co.z > 0 else 1
        v.co = Vector((v.co.x * size[0] * k, v.co.y * size[1] * k, v.co.z * size[2]))
    if r:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(r, min(size) * .499), segments=seg, profile=.5, affect="EDGES")
    return _solid(bm, mat, loc, rot)


def slab(mat, x=1.6, y0=-1.2, y1=.42, th=.03, z=0):
    """table top or floor: its surface is at z"""
    return box((x * 2, y1 - y0, th), mat, (0, (y0 + y1) / 2, z - th / 2), r=.004)


def cyl(r, h, mat, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, edge=None, seg=96):
    """stands on its own z = 0; r below, r2 above; edge = radius of the rims"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h / 2))
    edge = min(r, h) / 25 if edge is None else edge
    if edge:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .8], offset=edge, segments=3, profile=.5, affect="EDGES")
    return _solid(bm, mat, loc, rot, 30)


def torus(R, r, mat, loc=(0, 0, 0), rot=(0, 0, 0), arc=360, seg=96):
    full, n2, P = arc >= 360, 16, []
    n = seg if full else seg + 1
    for i in range(n):
        a = rad(arc) * i / seg
        for j in range(n2):
            b = 2 * math.pi * j / n2
            P.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    F = [(i * n2 + j, ((i + 1) % n) * n2 + j, ((i + 1) % n) * n2 + (j + 1) % n2, i * n2 + (j + 1) % n2) for i in range(seg) for j in range(n2)]
    return obj(P, F, mat, loc=loc, rot=rot)


def gear(r, teeth, th, mat, loc=(0, 0, 0), rot=(0, 0, 0), hole=.3):
    """cog wheel, th thick, standing on its own z = 0"""
    P = [(r * q * math.cos(2 * math.pi * (i + a) / teeth), r * q * math.sin(2 * math.pi * (i + a) / teeth)) for i in range(teeth) for a, q in ((.0, .90), (.18, .90), (.30, 1.), (.62, 1.), (.74, .90))]
    Q, m = [(r * hole * math.cos(math.atan2(y, x)), r * hole * math.sin(math.atan2(y, x))) for x, y in P], len(P)
    V, F = [(x, y, z) for ring in (P, Q) for z in (0, th) for x, y in ring], []
    for i in range(m):
        j = (i + 1) % m
        F += [(i, j, m + j, m + i), (2 * m + i, 3 * m + i, 3 * m + j, 2 * m + j), (m + i, m + j, 3 * m + j, 3 * m + i), (j, i, 2 * m + i, 2 * m + j)]
    return obj(V, F, mat, False, loc=loc, rot=rot)


def revolve(prof, mat, seg=160, wob=None, close=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    """turned on a lathe: prof = [(radius, height), ...]; wob(angle, z, r) -> r makes it uneven like something made by hand"""
    n, v, f = len(prof), [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof:
            q = wob(a, z, r) if wob else r
            v.append((q * math.cos(a), q * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n if close else n - 1):
            m = (k + 1) % n
            f.append((i * n + k, j * n + k, j * n + m, i * n + m))
    return _tidy(obj(v, f, mat, loc=loc, rot=rot))


def smooth_prof(p, n=4):
    """a smooth curve through a few profile points, for revolve"""
    p = np.array(p, float)
    q, o = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]), []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            a, b, c, d = q[i - 1:i + 3]
            o.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    o = np.array(o + [p[-1]])
    o[:, 0] = np.maximum(o[:, 0], 0)
    return [tuple(x) for x in o]


def grid(fn, mat, nu=80, nv=40, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0)):
    """a bent surface: fn(u, v) -> places (n, 3) for u, v from 0 to 1"""
    u, v = (q.ravel() for q in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)))
    i = np.arange(nu * nv).reshape(nv, nu)
    f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    return obj(fn(u, v), f, mat, smooth, np.stack([u, v], 1), loc, rot)


def sheet(fn, mat, nu=80, nv=40, thick=.00012, loc=(0, 0, 0), rot=(0, 0, 0)):
    """a bent sheet of paper or card, fn as for grid; leave 2 mm of air between two sheets"""
    o = grid(fn, mat, nu, nv, True, loc, rot)
    o.modifiers.new("s", "SOLIDIFY").thickness = thick
    return o


def _curve(c, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    c.materials.append(_mat(mat))
    return _new(c, loc, rot)


def tube(pts, r, mat, seg=20, cyc=False):
    """a round rod, wire or pipe through the points; r may be a list"""
    c = bpy.data.curves.new("tube", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps, c.resolution_u = "3D", 1, seg // 4, True, 12
    s = c.splines.new("NURBS")
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co, s.points[i].radius = (*p, 1), r[i] if isinstance(r, (list, tuple)) else r
    s.use_endpoint_u, s.order_u, s.use_cyclic_u = True, 4, cyc
    return _curve(c, mat)


def rrect(w, h, r, n=10):
    """outline of a rectangle with round corners, for plate"""
    P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = rad(a0 + 90 * i / n)
            P.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return P


def plate(loops, th, mat, loc=(0, 0, 0), rot=(0, 0, 0), edge=0.):
    """cut out of a sheet, th thick, around its own z = 0: the first loop is the outline, further loops are holes; edge = rounding"""
    c = bpy.data.curves.new("plate", "CURVE")
    c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution = "2D", "BOTH", th / 2 - edge, edge, 3
    for loop in loops:
        s = c.splines.new("POLY")
        s.points.add(len(loop) - 1)
        s.use_cyclic_u = True
        for i, p in enumerate(loop):
            s.points[i].co = (*p, 0, 1)
    return _curve(c, mat, loc, rot)


def loft(pts, secs, mat, n=40, cap=True):
    """a moulded body along a line in the yz plane (handle, spout, car): secs = (half width, half height, squareness 0..1) at every point"""
    pts, v, f, N = [Vector(p) for p in pts], [], [], len(pts)
    for i, (p, (a, b, sq)) in enumerate(zip(pts, secs)):
        d = (pts[min(N - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        x = Vector((1, 0, 0))
        u = d.cross(x).normalized()
        for k in range(n):
            t = 2 * math.pi * k / n
            c, s, e = math.cos(t), math.sin(t), 2 / (2 + sq * 3)
            v.append(p + x * (a * math.copysign(abs(c) ** e, c)) + u * (b * math.copysign(abs(s) ** e, s)))
    for i in range(N - 1):
        f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    if cap:
        for i in (0, N - 1):
            v.append(pts[i])
            f += [(i * n + k, i * n + (k + 1) % n, len(v) - 1) for k in range(n)]
    return _tidy(obj(v, f, mat))


def quad(w, h, mat, loc=(0, 0, 0), rot=(0, 0, 0)):
    """flat rectangle that carries picture() or paper(img=)"""
    return obj([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], mat, False, [(0, 0), (1, 0), (1, 1), (0, 1)], loc, rot)


def text3(s, size, mat, loc=(0, 0, 0), rot=(0, 0, 0), font="Inter-ExtraBold", th=.0003):
    """raised letters; loc = the middle of the text, th = how far they stand out"""
    c = bpy.data.curves.new("text", "FONT")
    c.body, c.size, c.extrude, c.align_x, c.align_y = s, size, th / 2, "CENTER", "CENTER"
    c.font = bpy.data.fonts.load(os.path.join(os.path.dirname(HOME), "public/fonts", font + ".ttf"), check_existing=True)
    return _curve(c, mat, loc, rot)


def _baked(o):
    bpy.context.view_layer.update()
    return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))


def cut(o, cutter, op="DIFFERENCE", keep=False):
    """takes the shape of cutter out of o (or op="INTERSECT", "UNION"); the cut face gets the cutter's material"""
    o.data = _baked(o)
    o.modifiers.clear()
    m = o.modifiers.new("cut", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, "EXACT"
    try:
        m.material_mode = "TRANSFER"
    except (AttributeError, TypeError):
        pass
    o.data = _baked(o)
    o.modifiers.clear()
    if not keep:
        bpy.data.objects.remove(cutter)
    return _shade(o, 35)


def merge(src, places, mat=None, seed=1):
    """one shape many hundred times as a single object: places = 4x4 matrices (Matrix.Translation(...) @ Matrix.Rotation(...)).
    In the material, attr("rnd") is a number that is different for every copy. The shape itself is taken out of the scene"""
    me = _baked(src)
    n, k = len(me.vertices), len(places)
    V = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", V)
    F = [tuple(p.vertices) for p in me.polygons]
    size, flat = np.array([len(f) for f in F]), np.concatenate([np.array(f) for f in F])
    T = np.array([np.array(x) for x in places], np.float32)
    A = (np.einsum("kij,nj->kni", T[:, :3, :3], V.reshape(-1, 3)) + T[:, None, :3, 3]).reshape(-1, 3)
    out, S = bpy.data.meshes.new("many"), np.tile(size, k)
    out.vertices.add(n * k)
    out.vertices.foreach_set("co", A.ravel())
    L = (flat[None] + np.arange(k)[:, None] * n).ravel()
    out.loops.add(len(L))
    out.loops.foreach_set("vertex_index", L)
    out.polygons.add(len(S))
    out.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(S)[:-1]]))
    out.update(calc_edges=True)
    sm = np.empty(len(F), bool)
    me.polygons.foreach_get("use_smooth", sm)
    out.polygons.foreach_set("use_smooth", np.tile(sm, k))
    out.attributes.new("rnd", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.random.default_rng(seed).random(k), n).astype(np.float32))
    for m in [_mat(mat)] if mat else me.materials:
        out.materials.append(m)
    bpy.data.objects.remove(src)
    o = _new(out)
    o.modifiers.new("shade", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def coin(img, tone="n", loc=(0, 0, 0), rot=(0, 0, 0), R=.0121):
    """img = height of the relief (white is high) from printed(); tone n nickel, c copper, b brass. Never a real coin's design"""
    def mat():
        m = Mat("coin")
        h = m.img(img, m.co((1 / (2 * R), 1 / (2 * R), 1), loc=(.5, .5, 0)), "EXTEND")
        lo, hi = dict(n=((.20, .185, .165), (.66, .635, .59)), c=((.16, .065, .035), (.62, .34, .21)), b=((.20, .13, .05), (.70, .55, .29)))[tone]
        d = m.math("ADD", m.math("MULTIPLY", h, 1.25), m.math("MULTIPLY", m.math("SUBTRACT", m.noise(420, 6, .65), .5), .55))
        c = m.mix(1, m.mix(m.ramp(d, [(.02, 0.), (.42, 1.)]), lo, hi), m.ramp(m.noise(130, 4, .6, .6), [(.3, .72), (.7, 1.06)]), "MULTIPLY")
        return m.set(Base_Color=c, Metallic=1., Roughness=m.ramp(m.math("ADD", m.math("MULTIPLY", h, -.35), m.noise(260, 5, .6)), [(.1, .24), (.62, .5)]), Normal=m.bump(h, 1., .00055))
    T, key = .0009, ("coin", img, tone, R)
    if key in _KEPT:
        return copy(_KEPT[key], loc, rot)
    prof = [(0, -T), (R * .90, -T), (R * .965, -T * 1.12), (R, -T * .7), (R, T * .7), (R * .965, T * 1.12), (R * .915, T * 1.12), (R * .90, T), (R * .5, T), (0, T)]
    return put_at(once(key, lambda: revolve(prof, mat(), 110)), loc, rot)


def crumbs(n, where, mat, z=0, r=(.0002, .0007), seed=1, avoid=None):
    """dust and crumbs on a surface: where = ((x0, x1), (y0, y1))"""
    q, v, f = random.Random(seed), [], []
    for _ in range(n):
        x, y = q.uniform(*where[0]), q.uniform(*where[1])
        if avoid and avoid(x, y):
            continue
        s, b = r[0] * (r[1] / r[0]) ** (q.random() ** 2), len(v)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            v.append((x + d[0] * s * q.uniform(.5, 1.4), y + d[1] * s * q.uniform(.5, 1.4), z + s * .5 + d[2] * s * q.uniform(.3, .9)))
        f += [[b + i for i in a] for a in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    return obj(v, f, mat, False)


def drops(n, place, seed=1, r=(.0004, .0026)):
    """rain beads: place(random) -> (place on the surface, its normal), or None"""
    q, v, f, A, B = random.Random(seed), [], [], 12, 5
    for _ in range(n):
        hit = place(q)
        if hit is None:
            continue
        p, nn = Vector(hit[0]), Vector(hit[1]).normalized()
        s = r[0] * (r[1] / r[0]) ** (q.random() ** 1.7)
        a = nn.orthogonal().normalized()
        b, k, e, ph = nn.cross(a), len(v), [q.uniform(.85, 1.2) for _ in range(2)], q.uniform(0, 6)
        for j in range(B):
            t = math.pi / 2 * j / (B - 1)
            for i in range(A):
                th = 2 * math.pi * i / A
                w = 1 + .10 * math.sin(2 * th + ph) + .06 * math.sin(3 * th + ph)
                v.append(p + a * (s * math.cos(t) * math.cos(th) * w * e[0]) + b * (s * math.cos(t) * math.sin(th) * w * e[1]) + nn * (s * .62 * math.sin(t) - s * .02))
        for j in range(B - 1):
            f += [(k + j * A + i, k + j * A + (i + 1) % A, k + (j + 1) * A + (i + 1) % A, k + (j + 1) * A + i) for i in range(A)]
    return obj(v, f, water())


# ------------------------------------------------------------------ writing a picture
def depth(out):
    """how near every spot is, white = near: a small second render without blur"""
    import cv2
    from .keys import layers
    s = bpy.context.scene
    r, c, d, lay = s.render, s.cycles, s.camera.data.dof, s.view_layers[0]
    i = r.image_settings
    old = r.resolution_percentage, c.samples, c.use_denoising, d.use_dof
    lay.use_pass_z = True
    r.resolution_percentage, c.samples, c.use_denoising, d.use_dof = 25, 1, False, False
    i.media_type = "MULTI_LAYER_IMAGE"
    i.file_format, i.color_depth = "OPEN_EXR_MULTILAYER", "32"
    r.filepath = out + ".exr"
    bpy.ops.render.render(write_still=True)
    D = layers(out + ".exr", ("Depth",))["Depth"]
    os.remove(out + ".exr")
    i.media_type = "IMAGE"
    i.file_format, i.color_mode, i.color_depth = "PNG", "RGB", "16"
    r.resolution_percentage, c.samples, c.use_denoising, d.use_dof = old
    lay.use_pass_z = False
    ok = D < 900
    n, f = (np.percentile(D[ok], q) for q in (1, 97)) if ok.any() else (1, 2)
    cv2.imwrite(out, (np.clip((1 / np.maximum(D, 1e-4) - 1 / f) / (1 / n - 1 / f + 1e-9), 0, 1) * 255).astype(np.uint8))


def write(name, folder, stamp, scale=1., samples=None, seconds=None, threads=4):
    """renders one shot of scenes.py: picture, depth picture and saved points"""
    from bpy_extras.object_utils import world_to_camera_view
    fn, o = SHOTS[name]
    t0 = time.time()
    s = reset(o.scale * scale, samples or o.samples, o.exposure, o.look)
    s.cycles.time_limit = (seconds or o.time) * (os.cpu_count() or 4) / threads
    s.render.threads_mode, s.render.threads = "FIXED", threads
    fn()
    if s.camera is None:
        raise SystemExit(f"shot {name} has no camera")
    bpy.context.view_layer.update()
    built, out = time.time() - t0, path("frames", folder, name + ".png")
    spots = {k: world_to_camera_view(s, s.camera, Vector(p)) for k, p in POINTS.items()}
    depth(out.replace(".png", "_depth.png"))
    s.render.filepath = tmp = out.replace(".png", ".tmp.png")
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, out)
    json.dump(dict(stamp=stamp, points={k: [round(v.x, 4), round(1 - v.y, 4)] for k, v in spots.items()}), open(path("frames", folder, name + ".json"), "w"))
    print(f"{time.strftime('%H:%M:%S')} {name}: built in {built:.0f} s, all in {time.time() - t0:.0f} s, {len(s.objects)} objects", flush=True)
