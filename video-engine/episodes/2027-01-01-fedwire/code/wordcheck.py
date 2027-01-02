"""Both recognisers on the finished film against the script, word by word. Exit 1 if a word differs in both."""
import sys,json,re,subprocess,difflib,os
H=os.path.dirname(os.path.abspath(__file__))+'/';S=' '.join(x['text'] for x in json.load(open(H+'lines.json')));bad=[]
N=[('you$','you $'),('fed wire','fedwire'),('links','lynx'),('fifty-eight million dollars','$58 million'),('nineteen eighteen','1918'),('sixty thousand dollars','$60,000'),('sixty thousand','60,000'),('eighteen thousand dollars','$18,000'),('twenty-five dollars','$25'),('five billion dollars','$5 billion'),('ten billion','10 billion'),('$10 billion','10 billion'),('$60,000','60,000'),('eleven','11'),('twelve','12'),('seven working','7 working'),('one dollar','$1')]
def n(s):
    s=re.sub(r'(?<=[A-Za-z])(?=[$\d])',' ',s.lower())
    for a,b in N:s=s.replace(a,b)
    return re.sub(r"[^a-z0-9%$' ]",'',s.replace('-',' ')).split()
for k in('parakeet','whisper'):
    t=subprocess.run([sys.executable,H+'asr.py',sys.argv[1],k],capture_output=True,text=True).stdout;t=max(t.split('\n'),key=len).replace('[Music]','').replace('(upbeat music)','');a,b=n(S),n(t);d=[(' '.join(a[i:j]),' '.join(b[p:q])) for o,i,j,p,q in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o!='equal'];bad.append(d);print(k,'script words',len(a),'heard',len(b),'different:',d)
sys.exit(1 if [x for x in bad[0] if x in bad[1]] else 0)
