import sys,time;sys.path.insert(0,'code');import comp as M
M.picture('D',250)
for n,f in (('picture D',lambda:M.picture('D',251)),('finish',lambda:M.finish(I,251)),('draw',lambda:M.O.draw(251,'D',[(0,0)]*9)),('frame',lambda:M.frame(252)),('view',lambda:M.view('D',252)),('iris',lambda:M.iris('D','C',330,.5,2))):
    if n=='finish':I=M.picture('D',251)
    t=time.time();f();print(n,round(time.time()-t,3))
