"""python code/strobe.py film.mp4: no strobing. A flash = brightness goes up and down again by more than a tenth of full white (relative luminance, darker side under 0.8).
Counts flashes per second in every small block of the picture, and for the whole picture. Exit 1 if more than 3 a second happen in more than 3 % of the picture, or in the picture as a whole."""
import sys,subprocess,numpy as np
W,H=36,64;p=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
V=(np.frombuffer(p,np.uint8).reshape(-1,H*W).astype(np.float32)/255);V=np.where(V<=.04045,V/12.92,((V+.055)/1.055)**2.4);V=np.concatenate([V,V.mean(1,keepdims=True)],1);n,m=V.shape
ext=V[0].copy();dr=np.zeros(m);T=np.zeros((n,m),bool)                 # opposing swings of at least 0.1, one block at a time
for i in range(1,n):
    v=V[i];d=v-ext;up=(d>=.1)&(np.minimum(v,ext)<.8)&(dr<=0);dn=(-d>=.1)&(np.minimum(v,ext)<.8)&(dr>=0);T[i]=(up|dn)&(dr!=0);new=up|dn;dr=np.where(up,1,np.where(dn,-1,dr));ext=np.where(new|((dr>0)&(v>ext))|((dr<0)&(v<ext)),v,ext)
C=np.cumsum(np.vstack([np.zeros((1,m)),T]),0);k=min(30,n);F=(C[k:]-C[:-k])/2           # flashes in every window of one second
area=(F[:,:-1]>3).mean(1)*100;j=int(area.argmax());print('most flashes a second, whole picture: %.1f | largest part of the picture flashing more than 3 times a second: %.1f %% (from picture %d)'%(F[:,-1].max(),area.max(),j));bad=F[:,-1].max()>3 or area.max()>3;print('STROBE','NOT OK' if bad else 'OK');sys.exit(int(bad))
