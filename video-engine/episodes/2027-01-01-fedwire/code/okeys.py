"""python okeys.py [S1 S2 ...]: loads every rendered picture and prints those that are damaged or missing (a full disk leaves broken files behind)"""
import sys,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
KD=os.path.dirname(os.path.abspath(__file__))+'/../'+os.environ.get('FRM','frames')+'/keys/'
def test(f):
    import keyio as K,numpy as np
    try:
        r,z,v=K.load(f);return None if np.isfinite(r).all() and r.max()>0 and z is not None and len(z)==len(r) and (np.abs(r).sum((1,2))>0).mean()>.97 else f
    except Exception:return f
if __name__=='__main__':
    F=sorted(f for k in sys.argv[1:] or ['S'] for f in glob.glob(KD+(k+'_*.exr' if sys.argv[1:] else 'S*.exr')))
    with Pool(4) as p:B=[os.path.basename(f) for f in p.imap_unordered(test,F,8) if f]
    print('checked',len(F),'damaged',len(B),sorted(B))
