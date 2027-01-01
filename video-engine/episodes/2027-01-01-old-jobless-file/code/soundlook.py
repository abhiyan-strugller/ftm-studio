"""Level of music, effects and voice per second, to spot holes and bumps: python code/soundlook.py"""
import soundfile as sf,numpy as np
for n in('voice_fx','music','sfx'):
    a,sr=sf.read(f'audio/{n}.wav');a=a.mean(1);print(n.ljust(9),' '.join('%4d'%(20*np.log10(np.sqrt((a[i*sr:(i+1)*sr]**2).mean())+1e-6)) for i in range(len(a)//sr)))
