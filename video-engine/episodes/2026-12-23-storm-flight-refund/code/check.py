"""Checks on the finished mp4: python check.py safe | video <mp4>"""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
import numpy as np,json,subprocess,os,re
if sys.argv[1]=='safe':
    import overlay as O;ME=json.load(open(O.H+'/../frames/meta.json'));SH=[(k,min(map(int,v)),max(map(int,v))) for k,v in ME.items()];lo,hi,le,ri=9999,0,9999,0;bad=[]
    for fr in range(0,O.FR,4):
        for sh,a,b in SH:
            if a<=fr<=b:
                al=O.draw(fr,sh,ME[sh][str(fr)]['p'])[...,3];ys=np.where((al>25).any(1))[0];xs=np.where((al>25).any(0))[0];lo=min(lo,ys[0]);hi=max(hi,ys[-1]);le=min(le,xs[0]);ri=max(ri,xs[-1])
                if ys[0]<154 or ys[-1]>1574 or xs[0]<20 or xs[-1]>1060:bad.append((sh,fr,ys[0],ys[-1],xs[0],xs[-1]))
    print('text area: y',lo,'to',hi,'(allowed 154-1574), x',le,'to',ri,'| outside:',len(bad),bad[:12])
else:
    f=sys.argv[2];print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,pix_fmt,nb_frames,sample_rate,bit_rate:format=duration,size,bit_rate','-of','compact',f],capture_output=True,text=True).stdout)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf','scale=270:480:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE);Y=np.frombuffer(p.stdout.read(),np.uint8).reshape(-1,480,270).astype(np.float32)
    d=np.abs(np.diff(Y,axis=0)).mean((1,2));m=Y.mean((1,2));print('frames',len(Y),'| frame change mean',d.mean().round(2),'max',d.max().round(1),'at',int(d.argmax()+1))
    dup=[i+1 for i in range(len(d)) if d[i]<.12];print('duplicate-looking frames',len(dup),dup[:20])
    # flicker: brightness goes up and straight back down (or the reverse) by more than 1.5 levels
    s1,s2=np.diff(m)[:-1],np.diff(m)[1:];fl=[int(i+1) for i in np.where((s1*s2<0)&(np.minimum(abs(s1),abs(s2))>1.5))[0]];print('brightness flicker frames',fl)
    md=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]);print('jump frames (change > 3x neighbours and > 8)',[(int(i+1),round(float(d[i]),1)) for i in np.where((d>3*md)&(d>8))[0]])
    print('loop: last vs first frame change',np.abs(Y[-1]-Y[0]).mean().round(2))
    o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print('LUFS',re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1],'true peak',re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
