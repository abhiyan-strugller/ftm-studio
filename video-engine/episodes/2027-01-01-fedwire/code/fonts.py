"""Load free licensed fonts (OFL) straight into cairo through FreeType (no system install)."""
import os,ctypes as ct,ctypes.util,cairocffi as C,functools
F='/mnt/skills/examples/canvas-design/canvas-fonts/';G='/home/user/ftm-studio/public/fonts/'
FILES=dict(rd=F+'NationalPark-Bold.ttf',rr=F+'NationalPark-Regular.ttf',dg=F+'BigShoulders-Bold.ttf',mono=G+'JetBrainsMono-SemiBold.ttf',hand=F+'NothingYouCouldDo-Regular.ttf',serif=F+'YoungSerif-Regular.ttf')
ft=ct.CDLL(ctypes.util.find_library('freetype') or 'libfreetype.so.6');ca=ct.CDLL(ctypes.util.find_library('cairo') or 'libcairo.so.2')
ca.cairo_ft_font_face_create_for_ft_face.restype=ct.c_void_p;ca.cairo_ft_font_face_create_for_ft_face.argtypes=[ct.c_void_p,ct.c_int]
_l=ct.c_void_p();ft.FT_Init_FreeType(ct.byref(_l))
@functools.lru_cache(None)
def font(k):
    f=ct.c_void_p();assert ft.FT_New_Face(_l,FILES[k].encode(),0,ct.byref(f))==0
    return C.FontFace._from_pointer(C.ffi.cast('cairo_font_face_t *',ca.cairo_ft_font_face_create_for_ft_face(f,0)),incref=False)
