"""The counted line on an even beat: one lively read is cut at its four quietest spots and set on a steady grid, so notes on screen can pass exactly on the word."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf
from voice import say
BEAT=.60
a,sr=say('One. Two. Three. Four. Five!','am_fenrir+am_michael',.84);h=int(.005*sr);e=np.array([np.sqrt((a[i:i+6*h]**2).mean()) for i in range(0,len(a)-6*h,h)]);n=len(e);C=[]
for k in range(1,5):                       # quietest spot near each expected border
    c=int(n*k/5);w=int(n*.085);C.append(c-w+int(np.argmin(e[c-w:c+w]+.002*np.abs(np.arange(-w,w))/w)))
B=[0]+[c*h+3*h for c in C]+[len(a)];print([round(x/sr,2) for x in B],[round(float(e[c]),4) for c in C]);out=np.zeros(int(BEAT*4*sr)+B[5]-B[4]+10)
for k in range(5):
    x=a[B[k]:B[k+1]].copy();on=np.where(np.abs(x)>.02)[0][0];x=x[max(0,on-int(.03*sr)):];f=int(.008*sr);x[:f]*=np.linspace(0,1,f);x[-3*f:]*=np.linspace(1,0,3*f);i=int(k*BEAT*sr);m=min(len(x),len(out)-i);out[i:i+m]+=x[:m]
sf.write('audio/lines/l9b.wav',out,sr);print('dur',len(out)/sr)
