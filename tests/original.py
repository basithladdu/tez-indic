# reference output for every command and option: the library's own functions, in its command line's loops
import sys,os,time,json
if os.environ.get('URDUHACK'): sys.path.insert(0,os.environ['URDUHACK'])
op,inp,out,lang=sys.argv[1:5]; kw=json.loads(sys.argv[5]) if len(sys.argv)>5 else {}
if kw.get('newer'): sys.path.insert(0,os.environ['INDICNLP'])
from indicnlp import common,loader; common.set_resources_path(os.environ['INDIC_RESOURCES_PATH']); loader.load()
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory as F
from indicnlp.tokenize import indic_tokenize as T,indic_detokenize as D,sentence_tokenize as S
from indicnlp.syllable.syllabifier import orthographic_syllabify as Y
from indicnlp.transliterate import unicode_transliterate as U,script_unifier as X
def norm():
    g=F().get_normalizer(lang,**kw).normalize
    return (lambda l:g(l[:-1])+'\n' if l[-1]=='\n' else g(l)) if lang=='ur' else g
def unify():
    m=kw.get('mode','basic'); c=kw.get('common_lang','hi')
    u=X.AggressiveScriptUnifier(nasals_mode='to_anusvaara_relaxed',common_lang=c) if m=='aggressive' else X.BasicScriptUnifier(nasals_mode='do_nothing',common_lang=c) if m=='basic' else X.NaiveScriptUnifier(common_lang=c)
    return lambda l:u.transform(l,lang)
def morph():
    from indicnlp.morph import unsupervised_morph as M; a=M.UnsupervisedMorphAnalyzer(lang,kw.get('marker',False))
    return lambda l:' '.join(a.morph_analyze_document(l.strip().split(' ')))+'\n'
f={'normalize':norm,'tokenize':lambda:lambda l:' '.join(T.trivial_tokenize(l,lang)),'detokenize':lambda:lambda l:D.trivial_detokenize(l,lang),
'syllabify':lambda:lambda l:' '.join(' '.join(Y(w,lang)) for w in l.strip().split(' '))+'\n',
'indic2roman':lambda:lambda l:U.ItransTransliterator.to_itrans(l,lang),'roman2indic':lambda:lambda l:U.ItransTransliterator.from_itrans(l,lang),
'script_convert':lambda:lambda l:U.UnicodeIndicTransliterator.transliterate(l,lang,kw['to']),'script_unify':unify,'morph':morph}
if op in f: g=f[op]()
s=time.perf_counter()
with open(inp,encoding='utf-8') as i, open(out,'w',encoding='utf-8') as o:
    if op=='sentence_split':
        for l in S.sentence_split(' '.join([l.replace('\n','').replace('\r','') for l in i]),lang): o.write(l+'\n')
    elif op=='wc':
        a=b=c=0
        for l in i: a+=1; b+=len(l.strip(' ').split(' ')); c+=len(l)
        o.write(f'{a} {b} {c}\n')
    else:
        for l in i: o.write(g(l))
print(op,lang,os.path.getsize(inp),round(time.perf_counter()-s,3),flush=True)
