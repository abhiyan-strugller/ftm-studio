"""Contact sheets from the encoded file, with frames from every scene: python code/sheets.py <mp4>"""
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);K=[0,30,50,75,112,128,180,190, 198,240,300,325,338,380,430,460, 475,530,580,640,665,690,730,765, 780,820,860,881,900,950,1010,1060, 1076,1100,1180,1280,1298,1340,1420,1480, 1500,1540,1600,1650,1670,1720,1765,1784]
F={};i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i in K:F[i]=cv2.resize(f,(405,720),interpolation=cv2.INTER_AREA);cv2.putText(F[i],str(i),(6,24),0,.7,(40,40,255),2)
    if i in(0,60,150,300,440,640,730,850,1030,1240,1440,1550,1640,1740):cv2.imwrite(f'out/full_{i}.png',f)
    i+=1
im=[F[k] for k in K if k in F]
for s in range(0,len(im),16):cv2.imwrite(f'out/sheet_{s//16+1}.jpg',np.vstack([np.hstack(im[j:j+8]) for j in range(s,s+16,8)]),[1,90])
cv2.imwrite('out/contact_sheet.jpg',np.vstack([np.hstack([cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA) for x in im[j:j+8]]) for j in range(0,48,8)]),[1,90]);print('frames',i)
