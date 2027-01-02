"""python check.py safe | video <mp4>"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,re,cv2
if sys.argv[1]=='safe':
    import overlay as O,interp as I;lo,hi,le,ri=9999,0,9999,0;bad=[]
    for fr in range(0,O.FR,6):
        sc=[k for k in O.Z.IDS if O.Z.SHOT[k][0]<=fr][-1];a=O.draw(fr/30,sc,I.point)[...,:3].max(2)>.45;ys=np.where(a.any(1))[0];xs=np.where(a.any(0))[0]
        if len(ys):
            lo,hi,le,ri=min(lo,ys[0]),max(hi,ys[-1]),min(le,xs[0]),max(ri,xs[-1])
            if ys[0]<154 or ys[-1]>1574 or xs[0]<40 or xs[-1]>1040:bad.append((fr,int(ys[0]),int(ys[-1]),int(xs[0]),int(xs[-1])))
    print('text area y',lo,hi,'x',le,ri,'| outside:',bad[:8],len(bad))
    # tags: is the anchor inside the picture the whole time?
    for (s,p,a,b,txt,*_) in O.TAGS:
        try:P=[I.point(s,p,a+(b-a)*u)[:2] for u in np.linspace(0,1,9)]
        except KeyError:print('no such point in the picture data:',s,p);continue
        m=[(int(x),int(y)) for x,y in P if not(20<x<1060 and 150<y<1570)]
        if m:print('ANCHOR OUTSIDE',s,p,m[:3],len(m),'of 9')
else:
    f=sys.argv[2];W,H=216,384;p=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout;V=np.frombuffer(p,np.uint8).reshape(-1,H,W).astype(np.float32)
    import overlay as O;cuts=[O.Z.SHOT[k][0] for k in O.Z.IDS[1:]];d=np.abs(np.diff(V,axis=0)).mean((1,2));near=np.array([min(abs(i+1-c) for c in cuts)<=5 for i in range(len(d))]);m=V.mean((1,2));print('frames',len(V),'identical neighbours',int((d<.02).sum()),[int(i) for i in np.where(d<.02)[0][:10]]);med=np.array([np.median(d[max(0,i-7):i+8]) for i in range(len(d))]);q=[(i+1,round(float(d[i]),2),round(float(med[i]),2)) for i in range(len(d)) if not near[i] and d[i]>2.6*med[i]+1.0];print('jumps',q[:20],len(q))
    dm=np.diff(m);fl=[(i+1,round(float(dm[i]),2),round(float(dm[i+1]),2)) for i in range(len(dm)-1) if not near[i] and dm[i]*dm[i+1]<0 and min(abs(dm[i]),abs(dm[i+1]))>.6];print('flicker (brightness up-down)',fl[:20],len(fl));print('mean change per frame',round(float(d.mean()),2),'max outside cuts',round(float(d[~near].max()),2))
    o=subprocess.run(['ffmpeg','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;print('LUFS',re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1],'true peak',re.findall(r'Peak:\s+(-?[\d.]+) dBFS',o)[-1]);print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,bit_rate,duration','-show_entries','format=size,duration','-of','csv',f],capture_output=True,text=True).stdout)
