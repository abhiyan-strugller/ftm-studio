"""Checks: python check.py safe | video <mp4>"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,re
if sys.argv[1]=='safe':
    import comp as M;O=M.O;lo,hi,le,ri=9999,0,9999,0;bad=[];ai=[]
    for fr in range(0,O.FR,int(sys.argv[2]) if len(sys.argv)>2 else 6):
        sc=max((c for c in M.CUT if c[1]<=fr),key=lambda c:c[1])[0];P=[M.track(sc,fr,q[1],q[2]) if q[0]==sc else (0,0) for q in O.TAGS];al=O.draw(fr,sc,P)[...,3];ys=np.where((al>20).any(1))[0];xs=np.where((al>20).any(0))[0];lo,hi,le,ri=min(lo,ys[0]),max(hi,ys[-1]),min(le,xs[0]),max(ri,xs[-1])
        if ys[0]<154 or ys[-1]>1574 or xs[0]<40 or xs[-1]>1040:bad.append((fr,int(ys[0]),int(ys[-1]),int(xs[0]),int(xs[-1])))
        ai.append((al[160:206,860:1030]>20).mean())
    print('text area y',lo,'to',hi,'| x',le,'to',ri,'| frames outside:',len(bad),bad[:8]);print('AI tag drawn: smallest cover over all frames',round(min(ai),3))
else:
    f=sys.argv[2];print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,pix_fmt,nb_frames,sample_rate,bit_rate:format=duration,size,bit_rate','-of','compact',f],capture_output=True,text=True).stdout)
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf','scale=270:480:flags=area','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE);Y=np.frombuffer(p.stdout.read(),np.uint8).reshape(-1,480,270).astype(np.float32);d=np.abs(np.diff(Y,axis=0)).mean((1,2));m=Y.mean((1,2));print('frames',len(Y),'| change per frame: mean',d.mean().round(2),'max',d.max().round(1),'at',int(d.argmax()+1),'| brightness',m.min().round(0),'to',m.max().round(0))
    print('frozen frames',int((d<.05).sum()));s1,s2=np.diff(m)[:-1],np.diff(m)[1:];print('brightness flicker frames',[int(i+1) for i in np.where((s1*s2<0)&(np.minimum(abs(s1),abs(s2))>1.2))[0]])
    md=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]);print('jumps (over 3x neighbours and over 5)',[(int(i+1),round(float(d[i]),1)) for i in np.where((d>3*md)&(d>5))[0]]);print('loop: last vs first frame',np.abs(Y[-1]-Y[0]).mean().round(2))
    import overlay as O;ov=O.draw(60)[158:208,850:1046];ref=(ov[...,:3].min(2)>235)&(ov[...,3]>250);bg=(ov[...,3]>120)&(ov[...,:3].max(2)<60)
    q=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf','crop=196:50:850:158','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout;A=np.frombuffer(q,np.uint8).reshape(-1,50,196).astype(np.float32);let=np.array([a[ref].mean() for a in A]);dk=np.array([a[bg].mean() for a in A]);print('AI tag, every frame: letters at least',round(float(let.min())),'pill at most',round(float(dk.max())),'smallest contrast',round(float((let-dk).min())),'frames',len(A))
    o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print('LUFS',re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1],'true peak',re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1])
