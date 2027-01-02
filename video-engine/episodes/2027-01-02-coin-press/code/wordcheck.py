"""Both recognisers on the finished film against the script, word by word. Exit 1 if a word differs in both."""
import sys,json,re,subprocess,difflib,os
H=os.path.dirname(os.path.abspath(__file__))+'/';S=' '.join(x['text'] for x in json.load(open(H+'lines.json')));bad=[]
N=[('u.s.','us'),('dye','die'),('fibre','fiber'),('2025','twenty twenty-five'),('119','a hundred nineteen'),('one hundred','a hundred'),('100 metric','a hundred metric'),('14.5 cents','fourteen and a half cents'),('14.5¢','fourteen and a half cents'),('14 and a half','fourteen and a half'),('14½','fourteen and a half'),('$0.25','twenty-five cents'),('25 cents','twenty-five cents'),('25¢','twenty-five cents'),('10 cents','ten cents'),('10¢','ten cents'),('13 cents','thirteen cents'),('13¢','thirteen cents'),('about 8','about eight'),('3 cents','three cents'),('3¢','three cents'),('12 coins','twelve coins'),('1 die','one die'),('1 above','one above'),('1 disc','one disc'),('one disk','one disc'),('missed 1','missed one'),('1 little','one little')]
def n(s):
    s=re.sub(r'(?<=[a-z])(?=[$\d])',' ',s.lower())
    for a,b in N:s=s.replace(a,b)
    return re.sub(r"[^a-z0-9%$' ]",'',s.replace('-',' ')).split()
for k in('parakeet','whisper'):
    t=subprocess.run([sys.executable,H+'asr.py',sys.argv[1],k],capture_output=True,text=True).stdout;t=max(t.split('\n'),key=len).replace('[Music]','').replace('(upbeat music)','');a,b=n(S),n(t);d=[(' '.join(a[i:j]),' '.join(b[p:q])) for o,i,j,p,q in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o!='equal'];bad.append(d);print(k,'script words',len(a),'heard',len(b),'different:',d)
sys.exit(1 if [x for x in bad[0] if x in bad[1]] else 0)
