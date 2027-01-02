"""Moving 3D shots: everything from blender.py, plus things that move, and a renderer that is fast because it only makes a few rays per pixel
and a key every few frames (keys.py builds the frames in between). Units are free; keep the scene between 1 and 100 units in size.

code/scenes.py of an episode:   from engine.motion import *
                                @shot(step=3)
                                def S1(a, b):                       # a, b = the seconds of the film in which the shot is seen
                                    world("studio"); light(...)
                                    move(cyl(1, .2, metal()), lambda t: dict(rot=(0, 0, t * 2)))
                                    camera(lambda t: (track(t, (a, (0, -6, 2)), (b, (1, -5, 2))), (0, 0, 0)))
T.word("l3", "gap"), T.start("l3") and T.stop("l3") say when something is spoken, so that the picture can wait for the word."""
import json
import os
import time
from types import SimpleNamespace

from .blender import *                               # noqa: F401,F403
from .blender import POINTS, SHOTS, Mat, area, hdr_path, rad
from .draw import rise, track                        # noqa: F401
from .episode import FPS, Timeline, path

import bpy
from mathutils import Euler, Matrix, Vector

T = Timeline()
_MOVES, _EACH = [], []


def shot(step=3, samples=6, scale=.85, dense=(), loop=None):
    """step: a key every so many frames (1 to 4; 2 if something moves fast). dense = [(from, to), ...]: here things move by themselves, every
    frame is rendered. loop = seconds after which everything repeats: only one turn is rendered (give the shot a CAM in film.py)"""
    def keep(fn):
        SHOTS[fn.__name__] = fn, SimpleNamespace(moving=True, step=step, samples=samples, scale=scale, dense=dense, loop=loop)
        return fn
    return keep


def times(name, a, b):
    """frames a..b of the film -> seconds of the keys"""
    o = SHOTS[name][1]
    if o.loop:
        n = max(3, int(round(o.loop * FPS / o.step)))
        return [a / FPS + o.loop * i / n for i in range(n)]
    F = set(range(a, b, o.step)) | {b - 1}
    for t0, t1 in o.dense:
        F |= set(range(max(a, int(round(t0 * FPS))), min(b, int(round(t1 * FPS)) + 1)))
    return [f / FPS for f in sorted(F)]


def reset(scale=.85, samples=6):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from . import blender
    blender._KEPT.clear()
    for q in (POINTS, _MOVES, _EACH):
        q.clear()
    s = bpy.context.scene
    r, c, v = s.render, s.cycles, s.view_layers[0]
    r.engine, c.device, c.samples, c.use_adaptive_sampling = "CYCLES", "CPU", samples, False
    c.use_denoising, c.denoiser, c.denoising_input_passes, c.denoising_prefilter = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL", "FAST"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 4, 2, 2, 2, 6
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct, c.blur_glossy = 3, 20, 1.
    c.pixel_filter_type, c.filter_width = "BLACKMAN_HARRIS", 1.5
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, int(round(scale * 100))
    r.use_motion_blur, r.use_persistent_data = False, True
    v.use_pass_vector = v.use_pass_z = True
    s.view_settings.view_transform = "Raw"
    i = r.image_settings
    i.media_type = "MULTI_LAYER_IMAGE"
    i.file_format, i.color_depth, i.exr_codec = "OPEN_EXR_MULTILAYER", "16", "ZIP"
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    return s


# ------------------------------------------------------------------ light and air
def world(name="studio", strength=.5, ground=(.004, .006, .010), sky=None, tint=(1, 1, 1), turn=0):
    """light and reflections from a panorama; the camera itself sees a plain gradient from ground to sky"""
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    new = lambda kind: n.new("ShaderNode" + kind)
    tc, mp, e, m = new("TexCoord"), new("Mapping"), new("TexEnvironment"), new("VectorMath")
    mp.inputs["Rotation"].default_value = 0, 0, rad(turn)
    e.image = bpy.data.images.load(hdr_path(name))
    m.operation, m.inputs[1].default_value = "MULTIPLY", tuple(strength * x for x in tint)
    l.new(tc.outputs["Generated"], mp.inputs[0])
    l.new(mp.outputs[0], e.inputs[0])
    l.new(e.outputs[0], m.inputs[0])
    b, b2, sx, rp, ma, lp, mx, o = (new(k) for k in ("Background", "Background", "SeparateXYZ", "ValToRGB", "Math", "LightPath", "MixShader", "OutputWorld"))
    l.new(m.outputs[0], b.inputs[0])
    for el, p, c in zip(rp.color_ramp.elements, (.35, .75), (ground, sky or ground)):
        el.position, el.color = p, (*c, 1)
    ma.operation, ma.inputs[1].default_value, ma.inputs[2].default_value = "MULTIPLY_ADD", .5, .5
    l.new(tc.outputs["Generated"], sx.inputs[0])
    l.new(sx.outputs[2], ma.inputs[0])
    l.new(ma.outputs[0], rp.inputs[0])
    l.new(rp.outputs[0], b2.inputs[0])
    for i, q in enumerate((lp.outputs["Is Camera Ray"], b.outputs[0], b2.outputs[0])):
        l.new(q, mx.inputs[i])
    l.new(mx.outputs[0], o.inputs[0])


def light(loc, target, size, power, col=(1, 1, 1), seen=False, spread=180):
    """gold and mirrors need a big soft one behind the camera"""
    o = area(loc, target, size, power, col, spread=spread)
    o.visible_camera = seen
    return o


# ------------------------------------------------------------------ materials that are quick to render
def metal(col=(.52, .55, .58), rough=(.20, .36), brush=None, scale=8, bump=.05):
    """brush = (1, 60, 1) stretches the scratches"""
    m = Mat("metal")
    n2 = m.noise(scale * 4, 4, .7, 0, m.co(brush) if brush else None)
    return m.set(Base_Color=m.ramp(m.noise(scale, 5, .6, .2), [(.3, tuple(x * .72 for x in col)), (.65, tuple(col))]), Metallic=1., Roughness=m.ramp(n2, [(.3, rough[0]), (.7, rough[1])]), Normal=m.bump(n2, bump, .004))


def paint(col, rough=.42, scale=5, var=.75):
    m = Mat("paint")
    n = m.noise(scale, 6, .65, .2)
    return m.set(Base_Color=m.ramp(n, [(.3, tuple(x * var for x in col)), (.65, tuple(col))]), Roughness=m.ramp(n, [(.3, rough), (.7, rough + .15)]), Normal=m.bump(m.noise(scale * 14, 2), .04, .003))


def shine(col, power=5.):
    """glows; power may be a function of the time: lights that go on, a scan line, a pulse"""
    m = Mat("shine")
    if callable(power):
        v = m.n.new("ShaderNodeValue")
        m.m.cycles.emission_sampling = "NONE"
        _MOVES.append((v.outputs[0], lambda t, fn=power: dict(value=fn(t))))
        power = v.outputs[0]
    return m.set(Base_Color=(0, 0, 0), Emission_Color=col, Emission_Strength=power)


# ------------------------------------------------------------------ movement
def move(o, fn):
    """fn(t) -> dict(loc=, rot=, scale=) for every second t of the film; bend= moves the first shape key.
    A wheel that lies flat turns with rot=(0, 0, angle); one that stands up, facing the camera, with rot=(rad(90), angle, 0)"""
    _MOVES.append((o, fn))
    return o


def each(fn):
    """fn(t) is called before every picture, for things that change their shape"""
    _EACH.append(fn)


def camera(fn, lens=40, up=(0, 0, 1)):
    """fn(t) -> (where it stands, where it looks) or with a third value: roll in degrees. up = (0, 1, 0) if it looks straight down.
    Everything is sharp; haze and focus come in film.py"""
    cd = bpy.data.cameras.new("c")
    c = bpy.context.scene.camera = bpy.data.objects.new("c", cd)
    bpy.context.collection.objects.link(c)
    cd.lens, cd.sensor_width, cd.clip_start, cd.clip_end = lens, 36, .01, 400

    def at(t):
        loc, target, roll = (*fn(t), 0)[:3]
        z = (Vector(loc) - Vector(target)).normalized()
        x = Vector(up).cross(z).normalized()
        m = Matrix((x, z.cross(x), z)).transposed()
        return dict(loc=tuple(loc), rot=(m @ Matrix.Rotation(rad(roll), 3, "Z")).to_euler())
    c["at"] = 1
    _MOVES.append((c, at))
    return c


def _bake(TT):
    """scene frame k + 1 = key k; one more key at both ends, so that the motion is right there too"""
    d = TT[1] - TT[0]
    for i, t in enumerate([TT[0] - d] + list(TT) + [TT[-1] + TT[-1] - TT[-2]]):
        for o, fn in _MOVES:
            q = fn(t)
            for a, p in (("loc", "location"), ("rot", "rotation_euler"), ("scale", "scale")):
                if a in q:
                    setattr(o, p, q[a])
                    o.keyframe_insert(p, frame=i)
            if "value" in q:
                o.default_value = q["value"]
                o.keyframe_insert("default_value", frame=i)
            if "bend" in q:
                kb = o.data.shape_keys.key_blocks[1]
                kb.value = q["bend"]
                kb.keyframe_insert("value", frame=i)
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, len(TT)


def setup(name, a, b, span, scale, samples):
    """builds the shot -> scene, key times, and what film.py has to know about it: points and camera"""
    from bpy_extras.object_utils import world_to_camera_view
    fn, o = SHOTS[name]
    s, TT = reset(scale, samples), times(name, a, b)
    fn(*span)
    if s.camera is None:
        raise SystemExit(f"shot {name} has no camera")
    _bake(TT)
    pts = {k: [] for k in _SAVED}
    for i in range(len(TT)):
        s.frame_set(i + 1)
        for k, (q, p) in _SAVED.items():
            v = world_to_camera_view(s, s.camera, q.matrix_world @ Vector(p) if q else Vector(p))
            pts[k].append([round(v.x, 5), round(1 - v.y, 5), round(v.z, 4)])
    at = next(f for o_, f in _MOVES if o_ == s.camera)
    f0, f1, cam = int(round(TT[0] * FPS)) - 1, int(round(TT[-1] * FPS)) + 1, []
    for k in range(f0, f1 + 1):
        q = at(k / FPS)
        m = Euler(q["rot"]).to_matrix()
        cam.append([round(float(x), 6) for x in q["loc"]] + [round(float(m[i][j]), 7) for i in range(3) for j in range(3)])
    return s, TT, dict(times=[round(t, 4) for t in TT], loop=o.loop, points=pts, cam0=f0, cam=cam, lens=s.camera.data.lens)


_SAVED = POINTS                                      # here: name -> (object or None, place)


def point(name, place, o=None):
    """remembers a place for tags, light and focus in film.py; o = the object it is fixed to, also while that moves"""
    _SAVED[name] = o, tuple(place)


def write(name, folder, a, b, span, stamp, at=None, scale=1., samples=None, threads=2, backwards=False):
    """renders the keys of one shot that are missing, or only those nearest to the seconds in at"""
    o = SHOTS[name][1]
    s, TT, J = setup(name, a, b, span, o.scale * scale, samples or o.samples)
    J["stamp"] = stamp
    s.render.threads_mode, s.render.threads = "FIXED", threads
    J_ = path("frames", folder, name + ".json")
    json.dump(J, open(f"{J_}.{os.getpid()}", "w"))
    os.replace(f"{J_}.{os.getpid()}", J_)
    out = lambda i: path("frames", folder, f"{name}_{int(round(TT[i] * FPS)):04d}.exr")
    todo = sorted({min(range(len(TT)), key=lambda i: abs(TT[i] - t)) for t in at}) if at else [i for i in range(len(TT)) if not os.path.exists(out(i))]
    t0, n = time.time(), 0
    for i in todo[::-1] if backwards else todo:
        if not at and os.path.exists(out(i)):        # the other worker was faster
            continue
        for h in _EACH:
            h(TT[i])
        s.frame_set(i + 1)
        tmp = path("frames", folder, f"tmp{os.getpid()}_{name}.exr")
        s.render.filepath, s.cycles.seed = tmp, i
        bpy.ops.render.render(write_still=True)
        disk = os.statvfs(os.path.dirname(tmp))
        if disk.f_bavail * disk.f_frsize < 3e8:
            os.remove(tmp)
            raise SystemExit("DISK FULL, stopped before " + out(i))
        os.replace(tmp, out(i))
        n += 1
    if n:
        print(f"{time.strftime('%H:%M:%S')} {name}: {n} keys, {(time.time() - t0) / n:.1f} s each", flush=True)
