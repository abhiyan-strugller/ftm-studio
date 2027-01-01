import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots as Z
n={k:len(Z.keys(k)) for k in Z.IDS if k not in Z.NOPIC and k not in Z.BACK};print(n,sum(n.values()))
