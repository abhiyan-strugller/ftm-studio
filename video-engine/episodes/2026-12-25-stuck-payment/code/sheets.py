"""Contact sheets from the encoded file, with frames from every scene: python code/sheets.py <mp4>"""
import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);K=[0,30,90,111,118,150,200,240, 262,290,330,344,350,385,395,430, 480,520,560,568,600,640,700,780, 803,830,880,910,960,1020,1060,1090, 1130,1200,1250,1300,1350,1376,1390,1405, 1450,1510,1545,1580,1640,1664,1669,1674]
F={};i=0
while 1:
    ok,f=c.read()
    if not ok:break
    if i in K:F[i]=cv2.resize(f,(405,720),interpolation=cv2.INTER_AREA);cv2.putText(F[i],str(i),(6,24),0,.7,(40,40,255),2)
    if i in(20,430,700,1020,1450,1620):cv2.imwrite(f'out/full_{i}.png',f)
    i+=1
im=[F[k] for k in K if k in F]
for s in range(0,len(im),16):cv2.imwrite(f'out/sheet_{s//16+1}.jpg',np.vstack([np.hstack(im[j:j+8]) for j in range(s,s+16,8)]),[1,90])
cv2.imwrite('out/contact_sheet.jpg',np.vstack([np.hstack([cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA) for x in im[j:j+8]]) for j in range(0,48,8)]),[1,90]);print('frames',i)
