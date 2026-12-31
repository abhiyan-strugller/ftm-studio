"""Extra takes for a line: python code/reroll.py <line> <speed> <speed> ... prints what speech recognition hears and how much the melody moves; add =<speed> to keep one."""
import sys,json,subprocess,soundfile as sf;sys.path.insert(0,'code');from voice import say,melody
x=[q for q in json.load(open('code/lines.json')) if q['id']==sys.argv[1]][0]
for a in sys.argv[2:]:
    b,sr=say(x['text'],x['voice'],float(a.strip('=')));f='audio/lines/%s.wav'%x['id'] if a[0]=='=' else 'audio/try.wav';sf.write(f,b,sr);print(x['id'],a,'dur',round(len(b)/sr,2),'melody',round(melody(b,sr)[0],2),subprocess.run([sys.executable,'code/asr.py',f,'parakeet'],capture_output=True,text=True).stdout.split('\n')[0],flush=True)
