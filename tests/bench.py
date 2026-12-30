"""The full speed test: the original library against tez, same text, same machine, output compared.
Usage: python bench.py OUT.json CORE LANG...     (the environment is the one test_all.py asks for)
The original runs in one warm process: import, table loading and one warm-up run are not counted.
tez is timed as a whole program, start-up included. The two take turns, every run is kept, and every run
gets new text, because the original remembers words it has split before."""
import sys,os,json,time,subprocess,statistics as st,tempfile
out,core,langs=sys.argv[1],int(sys.argv[2]),sys.argv[3:]
os.sched_setaffinity(0,{core})
if os.environ.get('URDUHACK'): sys.path.insert(0,os.environ['URDUHACK'])
from indicnlp import common,loader; common.set_resources_path(os.environ['INDIC_RESOURCES_PATH']); loader.load()
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory as F
from indicnlp.tokenize import indic_tokenize as T,indic_detokenize as D,sentence_tokenize as S
from indicnlp.syllable.syllabifier import orthographic_syllabify as Y
from indicnlp.transliterate import unicode_transliterate as U,script_unifier as X
from indicnlp.morph import unsupervised_morph as M
HERE=os.path.dirname(os.path.abspath(__file__)); TEZ=os.environ.get('TEZ',HERE+'/../bin/tez'); MODELS=HERE+'/../python/tez_indic/data/morph'
tmp=tempfile.mkdtemp(dir='/dev/shm' if os.path.isdir('/dev/shm') else None)   # memory, not disk, so the disk's pauses aren't measured
env={**os.environ,'BLOOD_THREADS':'1'}; RUNS=int(os.environ.get('RUNS','5'))
def jobs(l):
    lines=lambda g:(lambda i,o:[o.write(g(x)) for x in i])
    n=F().get_normalizer(l).normalize
    if l=='ur': m=n; n=lambda x:m(x[:-1])+'\n'      # the original eats line ends in Urdu and joins the file into one line; not copied
    yield 'normalize',lines(n),[],1_000_000
    yield 'tokenize',lines(lambda x:' '.join(T.trivial_tokenize(x,l))),[],1_000_000
    yield 'detokenize',lines(lambda x:D.trivial_detokenize(x,l)),[],1_000_000
    yield 'sentence_split',lambda i,o:[o.write(x+'\n') for x in S.sentence_split(' '.join([x.replace('\n','').replace('\r','') for x in i]),l)],['--like-0.92'],1_000_000
    if l=='ur': return                               # the original does only these four for Urdu
    yield 'syllabify',lines(lambda x:' '.join(' '.join(Y(w,l)) for w in x.strip().split(' '))+'\n'),[],200_000
    yield 'indic2roman',lines(lambda x:U.ItransTransliterator.to_itrans(x,l)),[],300_000
    yield 'roman2indic',lines(lambda x:U.ItransTransliterator.from_itrans(x,l)),[],100_000
    t='ta' if l!='ta' else 'hi'
    yield 'script_convert',lines(lambda x:U.UnicodeIndicTransliterator.transliterate(x,l,t)),['-t',t],1_000_000
    u=X.BasicScriptUnifier(nasals_mode='do_nothing',common_lang='hi'); yield 'script_unify',lines(lambda x:u.transform(x,l)),['-m','basic','-c','hi'],500_000
    if l in 'hi bn gu kK kn ml mr pa sa ta te'.split():
        a=M.UnsupervisedMorphAnalyzer(l,False); yield 'morph',lines(lambda x:' '.join(a.morph_analyze_document(x.strip().split(' ')))+'\n'),['--models',MODELS],200_000
R=[]
for l in langs:
    raw=open(os.environ['CORPUS']+f'/{"hi" if l=="sd" else l}.txt','rb').read(20_000_000)
    for op,g,args,size in jobs(l):
        f=f'{tmp}/in'; a,b=tmp+'/py',tmp+'/tez'; p=[]; q=[]; same=True; n=[]; at=0
        for k in range(RUNS+1):                      # run 0 warms both up
            d=raw[at:raw.rindex(b'\n',at,at+size)+1]; at+=len(d); open(f,'wb').write(d); i_=f
            if op in('detokenize','roman2indic'): subprocess.run([TEZ,'tokenize' if op=='detokenize' else 'indic2roman',f,f+'2','-l',l],check=True,env=env); i_=f+'2'
            s=time.perf_counter()
            with open(i_,encoding='utf-8') as i,open(a,'w',encoding='utf-8') as o: g(i,o)
            e=time.perf_counter(); subprocess.run([TEZ,op,i_,b,'-l',l,*args],check=True,env=env); z=time.perf_counter()
            same&=open(a,'rb').read()==open(b,'rb').read()
            if k: p.append(e-s); q.append(z-e); n.append(os.path.getsize(i_))
        r=dict(lang=l,op=op,bytes=n,original=p,tez=q,same=same); R.append(r)
        print(l,op,n[0],f"{st.median(p)*1e3:.1f} ms -> {st.median(q)*1e3:.2f} ms  {st.median(p)/st.median(q):.0f}x",'same' if same else 'DIFFERENT',flush=True)
    json.dump(R,open(out,'w'))
