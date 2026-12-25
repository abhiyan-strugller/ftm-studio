"""Fuel can: the heap of snow lies behind the focus plane; soften its creases with a normalised blur that stays inside the snow."""
import cv2,numpy as np,os
S=os.path.dirname(os.path.abspath(__file__))+'/../frames/s/';a=cv2.imread(S+'F_raw.png',-1).astype(np.float32)/65535;H,W=a.shape[:2];yy,xx=np.mgrid[0:H,0:W]
mx,mn=a.max(2),a.min(2);sat=(mx-mn)/np.maximum(mx,1e-3);top=np.interp(np.arange(W),[0,190,520,860,W],[735,690,712,765,800])      # upper edge of the can
Q=np.float32([(168,698),(207,618),(262,602),(330,597),(405,597),(470,618),(520,631),(580,634),(640,628),(738,638),(766,656),(798,692),(822,724),(700,716),(520,700),(300,686),(200,685)])      # the heap, as seen in the film at zoom 1.095
Q=(Q-[540,960])/1.095+[540,960];pm=np.zeros((H,W),np.uint8);cv2.fillPoly(pm,[(Q*16).astype(np.int32)],1,cv2.LINE_8,4);m=((sat<.36)&(mx>.25)&(pm>0)).astype(np.uint8);m=cv2.erode(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))&pm,np.ones((3,3),np.uint8)).astype(np.float32)
f=lambda s:cv2.GaussianBlur(a*m[...,None],(0,0),s)/np.maximum(cv2.GaussianBlur(m,(0,0),s),1e-3)[...,None]
rg=np.random.default_rng(5);g=cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),2.2);g/=g.std();b=f(17)*(1+.012*g[...,None]);w=(np.clip(cv2.GaussianBlur(m,(0,0),5.0)*1.8-.8,0,1))[...,None]*.88;o=a*(1-w)+b*w
cv2.imwrite(S+'F.png',np.clip(o*65535,0,65535).astype(np.uint16));print('snow pixels',int(m.sum()))
