"""Both speech recognisers against the script: python code/speech.py <mp4>"""
import sys,json,re,difflib,subprocess
N=dict(zip('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(),range(20)));N.update(twenty=20,thirty=30,forty=40,fifty=50)
def norm(t):
    t=t.lower().replace('$1 ',' one dollar ').replace('%',' percent ').replace('saint','st').replace('liter','litre').replace("-"," ");t=re.sub(r'\$(\d+)',r' \1 dollars ',t);w=re.findall(r"[a-z0-9']+",t);o=[];i=0
    while i<len(w):
        a=w[i]
        if a in N:
            v=N[a]
            if v>=20 and i+1<len(w) and w[i+1] in N and 0<N[w[i+1]]<10:v+=N[w[i+1]];i+=1
            a=str(v)
        o.append({'dollar':'dollars'}.get(a,a));i+=1
    return o
S=norm(' '.join(x['text'] for x in json.load(open('code/lines.json'))))
for k in('parakeet','whisper'):
    t=subprocess.run([sys.executable,'code/asr.py',sys.argv[1],k],capture_output=True,text=True).stdout;t=re.sub(r'\nwords \d+ ->.*','',t).strip();A=norm(t);m=difflib.SequenceMatcher(None,S,A,autojunk=False);hit=sum(b.size for b in m.get_matching_blocks());print(k,f'{hit} of {len(S)} script words heard, {len(A)} words recognised; differences:',[(' '.join(S[a:b]),' '.join(A[c:d])) for g,a,b,c,d in m.get_opcodes() if g!='equal']);print('   ',t)
