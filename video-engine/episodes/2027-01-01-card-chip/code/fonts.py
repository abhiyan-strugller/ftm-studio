"""Load the licensed fonts in public/fonts straight into cairo through FreeType (no system install)."""
import os,ctypes as ct,ctypes.util,cairocffi as C,functools
F='/home/user/ftm-studio/public/fonts/';FILES=dict(xb='Inter-ExtraBold.ttf',sb='Inter-SemiBold.ttf',rg='Inter-Regular.ttf',mono='JetBrainsMono-SemiBold.ttf',rd='/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf',rr='/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Regular.ttf',serif='InstrumentSerif-Regular.ttf')
ft=ct.CDLL(ctypes.util.find_library('freetype') or 'libfreetype.so.6');ca=ct.CDLL(ctypes.util.find_library('cairo') or 'libcairo.so.2')
ca.cairo_ft_font_face_create_for_ft_face.restype=ct.c_void_p;ca.cairo_ft_font_face_create_for_ft_face.argtypes=[ct.c_void_p,ct.c_int]
_l=ct.c_void_p();ft.FT_Init_FreeType(ct.byref(_l))
@functools.lru_cache(None)
def font(k):
    f=ct.c_void_p();assert ft.FT_New_Face(_l,(os.path.join(F,FILES[k])).encode(),0,ct.byref(f))==0
    return C.FontFace._from_pointer(C.ffi.cast('cairo_font_face_t *',ca.cairo_ft_font_face_create_for_ft_face(f,0)),incref=False)
