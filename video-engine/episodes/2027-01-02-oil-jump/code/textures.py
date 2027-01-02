"""Print maps drawn in code: the head of the price sign and its four number tiles."""
import cairocffi as C,sys,os,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from fonts import font
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','frames','tex');os.makedirs(O,exist_ok=True)
def ctx(w,h,bg):s=C.ImageSurface(C.FORMAT_RGB24,w,h);c=C.Context(s);c.set_source_rgb(*bg);c.paint();return s,c
def save(s,w,h,n):s.flush();cv2.imwrite(f'{O}/{n}.png',np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4)[...,:3].copy())
def txt(c,t,x,y,f,z,col):c.set_font_face(font(f));c.set_font_size(z);e=c.text_extents(t);c.move_to(x-e[2]/2-e[0],y+z*.363);c.set_source_rgb(*col);c.show_text(t)
s,c=ctx(1800,285,(.045,.175,.235));txt(c,'GAS  ¢ / LITRE',900,142,'xb',190,(.95,.95,.92));save(s,1800,285,'head')
for i,t in enumerate('151')   :s,c=ctx(570,1000,(.93,.93,.90));txt(c,t,285,500,'xb',860,(.045,.045,.05));save(s,570,1000,f't{i}')
s,c=ctx(660,1000,(.93,.93,.90));txt(c,'.9',330,500,'xb',620,(.045,.045,.05));save(s,660,1000,'t3')
