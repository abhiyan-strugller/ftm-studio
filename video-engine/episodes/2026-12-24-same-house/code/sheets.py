"""Contact sheets from the encoded file: python code/sheets.py <mp4>"""
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);K=[0,15,45,90,150,157, 163,180,215,240,251,270, 295,300,340,400,440,449, 480,535,560,590,620,680, 686,697,720,744,760,776, 782,805,850,900,933,960, 990,1040,1120,1168,1200,1250, 1290,1325,1350,1390,1412,1420, 1450,1500,1540,1570,1580,1610, 1640,1650,1654,1657,1660,1664]
F={};i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i in K:F[i]=cv2.resize(f,(432,768),interpolation=cv2.INTER_AREA);cv2.putText(F[i],str(i),(6,24),0,.7,(255,255,255),2)
    if i in(230,776):cv2.imwrite(f'out/full_{i}.png',f)
    i+=1
for s in range(0,len(K),18):
    im=[F[k] for k in K[s:s+18]];im+=[np.zeros_like(im[0])]*(18-len(im) if len(im)>12 else (-len(im))%6);cv2.imwrite(f'out/sheet_{s//18+1}.jpg',np.vstack([np.hstack(im[j:j+6]) for j in range(0,len(im),6)]),[1,90])
print('frames',i)
