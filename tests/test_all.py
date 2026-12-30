"""Every command and option against the original library.
Usage: python test_all.py wiki|fuzz [FILTER]
In the environment: PYTHON (one with indic-nlp-library, pandas, morfessor, regex), CORPUS (a folder
of LANG.txt), INDIC_RESOURCES_PATH, URDUHACK and INDICNLP (folders with urduhack and the library's
GitHub code), and SIZE, LINES or SEED to change the input."""
import subprocess,sys,json,os,hashlib
from multiprocessing.pool import ThreadPool
mode=sys.argv[1]; flt=sys.argv[2] if len(sys.argv)>2 else ''
HERE=os.path.dirname(os.path.abspath(__file__)); BIN=os.environ.get('TEZ',HERE+'/../bin/tez'); TMP=__import__('tempfile').mkdtemp()
L='hi mr sa kK ne sd bn as pa gu or ta te kn ml si'.split(); W='ur'
size=int(os.environ.get('SIZE','700000')); lines=int(os.environ.get('LINES','12000')); seed=int(os.environ.get('SEED','1'))
def sh(c,**k): return subprocess.run(c,capture_output=True,**k)
def inp(kind,l):
    f=f'{TMP}/{mode}.{kind}.{l}.txt'
    if mode=='fuzz':
        k='roman' if kind=='roman' else 'sent' if kind=='sent' else 'script'
        open(f,'wb').write(sh(['python3',HERE+'/fuzz.py',l,str(seed),str(lines),k]).stdout)
    else:
        src='hi' if l in('sd',) else l; d=open(os.environ['CORPUS']+f'/{src}.txt','rb').read(6_000_000)[-size-3000:]; a=d.index(b'\n')+1; z=d.rindex(b'\n')+1; d=d[a:z]
        if kind=='tok': open(f+'0','wb').write(d); sh([os.environ.get('TEZ',HERE+'/../bin/tez'),'tokenize',f+'0',f,'-l','hi'])
        elif kind=='roman': open(f+'0','wb').write(d); sh([os.environ.get('TEZ',HERE+'/../bin/tez'),'indic2roman',f+'0',f,'-l',l])
        else: open(f,'wb').write(d)
    return f
N={'to_anusvaara_strict':'anusvara-strict','to_anusvaara_relaxed':'anusvara-relaxed','to_nasal_consonants':'consonants'}
C=[]; MODELS=['--models',HERE+'/../python/tez_indic/data/morph']
def add(op,l,kind='script',kw={},args=()): C.append((op,l,kind,kw,list(args)))
for l in L:
    for op in 'normalize tokenize syllabify indic2roman wc'.split(): 
        if not(op=='syllabify' and l=='si' and mode=='x'): add(op,l)
    add('detokenize',l,'tok'); add('sentence_split',l,'sent',args=['--like-0.92']); add('sentence_split',l,args=['--like-0.92']); add('sentence_split',l,'sent',{'newer':1}); add('sentence_split',l,'script',{'newer':1}); add('roman2indic',l,'roman')
    for t in ('ta','si','hi','ml'): add('script_convert',l,kw={'to':t},args=['-t',t])
    for m in ('naive','basic')+(('aggressive',) if l!='si' else ()):
        for c in ('hi','ta'): add('script_unify',l,kw={'mode':m,'common_lang':c},args=['-m',m,'-c',c])
    for k,v in N.items(): add('normalize',l,kw={'nasals_mode':k},args=['--nasals',v])
    for k,v in (('remove_nuktas','--remove-nuktas'),('do_normalize_chandras','--chandras'),('do_normalize_vowel_ending','--vowel-ending')): add('normalize',l,kw={k:True},args=[v])
    x={'pa':(('do_canonicalize_addak','--addak'),('do_canonicalize_tippi','--tippi'),('do_replace_vowel_bases','--vowel-bases')),'or':(('do_remap_wa','--remap-wa'),),'as':(('do_remap_assamese_chars','--remap-assamese'),),'ml':(('do_canonicalize_chillus','--chillus'),('do_correct_geminated_T','--geminated-t'))}.get(l,())
    for k,v in x: add('normalize',l,kw={k:True},args=[v])
    allk={'nasals_mode':'to_nasal_consonants','remove_nuktas':True,'do_normalize_chandras':True,'do_normalize_vowel_ending':True,**{k:True for k,_ in x}}
    add('normalize',l,kw=allk,args=['--nasals','consonants','--remove-nuktas','--chandras','--vowel-ending']+[v for _,v in x])
    if l in 'hi bn gu kK kn ml mr pa sa ta te'.split() :
        add('morph',l,args=MODELS); 
        if l in('hi','ml','pa'): add('morph',l,'script',{'marker':True},['--marker']+MODELS)
add('tokenize','ur'); add('detokenize','ur'); add('wc','ur'); add('normalize','ur'); add('normalize','ur',kw={'remove_nuktas':False},args=['--keep-marks'])
for k in('sent','script'): add('sentence_split','ur',k,args=['--like-0.92']); add('sentence_split','ur',k,{'newer':1})
C=[c for c in C if flt in f'{c[0]} {c[1]} {json.dumps(c[3])}']
kinds={(c[2],c[1]) for c in C}
with ThreadPool(4) as p: F=dict(zip(kinds,p.map(lambda k:inp(*k),kinds)))
def one(c):
    op,l,kind,kw,args=c; f=F[(kind,l)]; h=hashlib.md5(json.dumps(c).encode()).hexdigest()[:8]; a=f'{TMP}/{h}.{mode}.py'; b=f'{TMP}/{h}.{mode}.bl'; g=f
    if op=='morph' and mode=='wiki': 
        g=f+'.m'; d=open(f,'rb').read(250000); open(g+h,'wb').write(d[:d.rindex(b'\n')+1]); g+=h
    if op=='syllabify': g=f+'.s'+h; d=open(f,'rb').read(60000).decode('utf-8','ignore'); open(g,'w',newline='').write(d)
    r=sh([os.environ.get('PYTHON','python3'),'-W','ignore',HERE+'/original.py',op,g,a,l,json.dumps(kw)])
    if r.returncode: return ('REF-FAIL',op,l,kw,r.stderr.decode()[-200:])
    q=sh([os.environ.get('TEZ',HERE+'/../bin/tez'),op,g,b,'-l',l,*args])
    if q.returncode: return ('TEZ-FAIL',op,l,args,q.stderr.decode()[:200])
    A,B=open(a,'rb').read(),open(b,'rb').read()
    if A==B: 
        os.unlink(a);os.unlink(b); return ('same',)
    i=next((i for i,(x,y) in enumerate(zip(A,B)) if x!=y),min(len(A),len(B))); s=A.rfind(b'\n',0,i)+1
    return ('DIFF',op,l,args,g,A[s:i+40].decode('utf-8','replace'),B[s:i+40].decode('utf-8','replace'),h)
with ThreadPool(4) as p: R=p.map(one,C,chunksize=1)
bad=[r for r in R if r[0]!='same']; print(mode,len(R),'checks',len(R)-len(bad),'same'); 
from collections import Counter; print(Counter((r[0],r[1]) for r in bad)); seen=Counter()
for r in bad:
    seen[(r[0],r[1])]+=1
    if seen[(r[0],r[1])]<=3: print(*r)
