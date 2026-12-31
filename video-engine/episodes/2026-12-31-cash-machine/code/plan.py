"""python code/plan.py  -> writes the picture times and tag points of every shot (frames/keys/<shot>.json) without rendering, so all words and tags can be checked early"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots as Z;from parts import *
OUT=HERE+'/../frames/keys';os.makedirs(OUT,exist_ok=True)
for k in Z.IDS:
    if k in('S14','S9b') or os.path.exists(f'{OUT}/{k}.json'):continue
    T=Z.keys(k);reset(1,.1);getattr(Z,k)();bake(T);points(f'{OUT}/{k}.json',T);print(k,len(T),flush=True)
