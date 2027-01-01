"""How long is every label line fully printed before its panel fades out? python code/readtime.py"""
import sys;sys.path.insert(0,'code');import overlay as O,cairocffi as C
c=C.Context(C.ImageSurface(C.FORMAT_A8,8,8))
for t0,t1,b,L in O.REC[:-1]:
    for l in L:
        k=l[0]
        if k=='t':q=min(850,O.tw(c,l[1],l[3],l[2]));a=(l[5]+max(.22,q/2600)) if l[5]>=0 else t0;n=l[1]
        elif k=='n':a=l[4]+.30;n=l[1]
        elif k=='r':a=l[6]+(.85 if t0==0 else .75);n=l[2]
        else:a=l[7]+.34;n=l[2]
        r=(t1-.30)-a;print(('LOW ' if r<1 else '    '),round(r,2),round(a,2),'cut',round(t1,2),n)
