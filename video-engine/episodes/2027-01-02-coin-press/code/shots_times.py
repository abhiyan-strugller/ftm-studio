"""cut times without loading Blender scenes"""
import shots as Z
FR=Z.FR;CUTF=[Z.SHOT[k][0] for k in Z.IDS[1:]];XFF={Z.SHOT[k][0]:v for k,v in Z.XF.items()}
