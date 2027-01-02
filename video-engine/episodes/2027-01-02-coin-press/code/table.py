"""render plan table for notes.md: pictures per shot x measured seconds (two workers, two threads each, 80 % size)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import shots as Z
S=dict(S1a=16.4,S1b=12.2,S2=14.8,S3=11.5,S4=15.5,S5=10.4,S6=13.1,S7=13.5,S8=11.3,S9=14.8,S10=14.2,S11=14.0,S12=11.6,S13=12.1,S14=11.8,S15=12.3,S16=12.4,S17=15.2,S18=6.4)
n={k:len(Z.keys(k)) for k in Z.IDS};print('| Shot | film seconds | pictures | s each |\n|---|---|---|---|');[print(f'| {k} | {Z.E[k]-Z.B[k]:.1f} | {n[k]} | {S[k]} |') for k in Z.IDS];t=sum(n[k]*S[k] for k in n);print(f'| sum | {Z.FR/30:.1f} | {sum(n.values())} | {t:.0f} s, two workers {t/120:.0f} min |')
