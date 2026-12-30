"""Runs every public function over the same inputs with one of the libraries, for test_api.py.
Usage: python api_run.py original|tez|sped-up INPUTS.json OUT.json RESOURCES LANGUAGES"""
import importlib, json, sys, time
which, inp, out = sys.argv[1:4]
name = 'tez_indic' if which == 'tez' else 'indicnlp'
if which == 'sped-up':
    import tez_indic
    tez_indic.speed_up()
m = lambda x: importlib.import_module(name + '.' + x)
if which != 'tez':
    m('common').set_resources_path(sys.argv[4]); m('loader').load()
norm, tok, detok, sent, syl = m('normalize.indic_normalize'), m('tokenize.indic_tokenize'), m('tokenize.indic_detokenize'), m('tokenize.sentence_tokenize'), m('syllable.syllabifier')
uni, unify, acr, isc, eng, sim, li = m('transliterate.unicode_transliterate'), m('transliterate.script_unifier'), m('transliterate.acronym_transliterator'), m('script.indic_scripts'), m('script.english_script'), m('script.phonetic_sim'), m('langinfo')
sin = m('transliterate.sinhala_transliterator').SinhalaDevanagariTransliterator
morph = m('morph.unsupervised_morph')
import re
D = json.load(open(inp)); R = {}; T = {}

def run(key, f, items):
    r = []; s = time.perf_counter()
    for x in items:
        try: v = f(x)
        except Exception as e: v = 'ERR ' + type(e).__name__
        r.append(v if not isinstance(v, tuple) else list(v))
    T[key] = time.perf_counter() - s; R[key] = r

L = 'hi mr sa kK ne sd bn as pa gu or ta te kn ml si'.split(); F = norm.IndicNormalizerFactory()
mine = sys.argv[5].split()
if len(sys.argv) > 6:  # only what this word is in
    everything = run
    def run(key, f, items):
        if sys.argv[6] in key: everything(key, f, items)
for l in mine:
    d = D[l]; texts = d['texts']; words = d['words']
    own = {'pa': [{'do_canonicalize_addak': 1}, {'do_canonicalize_tippi': True}, {'do_replace_vowel_bases': True}], 'or': [{'do_remap_wa': True}],
           'as': [{'do_remap_assamese_chars': True}], 'bn': [{'do_remap_assamese_chars': True}], 'ml': [{'do_canonicalize_chillus': True}, {'do_correct_geminated_T': True}]}.get(l, [])
    opts = [{}, {'remove_nuktas': False}] if l == 'ur' else [{}, {'remove_nuktas': True}, {'nasals_mode': 'to_anusvaara_strict'}, {'nasals_mode': 'to_anusvaara_relaxed'}, {'nasals_mode': 'to_nasal_consonants'},
            {'nasals_mode': 'no such'}, {'do_normalize_chandras': True}, {'do_normalize_vowel_ending': True}, {'do_normalize_vowel_ending': True, 'nasals_mode': 'to_nasal_consonants', 'do_normalize_chandras': True, 'remove_nuktas': True}] + own
    if l == 'si': opts = [o for o in opts if 'remove_nuktas' not in o or 1]
    for o in opts: run(f'normalize {l} {o}', F.get_normalizer(l, **o).normalize, texts)
    run(f'tokenize {l}', lambda t: tok.trivial_tokenize(t, l), texts)
    run(f'detokenize {l}', lambda t: detok.trivial_detokenize(t, lang=l), texts)
    run(f'sentence_split {l}', lambda t: sent.sentence_split(t, l), texts)
    run(f'sentence_split own pattern {l}', lambda t: sent.sentence_split(t, l, delim_pat=re.compile('[,.|]')), texts)
    if l == 'ur': continue
    V = set(words[::3]) | {'क', 'का'}
    run(f'syllabify {l}', lambda t: syl.orthographic_syllabify(t, l), words)
    run(f'syllabify vocab {l}', lambda t: syl.orthographic_syllabify(t, l, V), words)
    run(f'syllabify simple {l}', lambda t: syl.orthographic_simple_syllabify(t, l), words)
    run(f'syllabify improved {l}', lambda t: syl.orthographic_syllabify_improved(t, l), words)
    for t2 in L: run(f'convert {l} {t2}', lambda t: uni.UnicodeIndicTransliterator.transliterate(t, l, lang2_code=t2), texts[:len(texts)//4])
    run(f'to_itrans {l}', lambda t: uni.ItransTransliterator.to_itrans(t, lang_code=l), texts)
    run(f'from_itrans {l}', lambda t: uni.ItransTransliterator.from_itrans(t, l), D['roman'] + texts)
    run(f'acronym {l}', lambda t: acr.LatinToIndicAcronymTransliterator.transliterate(t, l), D['roman'])
    run(f'info {l}', lambda t: [[bool(getattr(li, f)(c, l)) for f in dir(li) if f.startswith('is_') and 'offset' not in f and 'delim' not in f] for c in t], words[:30])
    run(f'vector {l}', lambda t: [isc.get_phonetic_feature_vector(c, l).tolist() for c in t], words[:60])
    for t2 in ('hi', 'ta', 'ml'):
        run(f'lcsr {l} {t2}', lambda k: isc.lcsr_indic(words[k], D[t2]['words'][k], l, t2), range(80))
        run(f'similar {l} {t2}', lambda f: sim.create_similarity_matrix(getattr(sim, f), l, t2).tolist(), ('equal dice jaccard cosine dotprod sim1 softmax'.split() if l in ('hi', 'ta') else ['cosine', 'softmax']) if len(texts) < 5000 else [])
    run(f'lcsr any {l}', lambda k: isc.lcsr_any(words[k], words[k + 1]), range(80))
    if l in 'hi bn gu kK kn ml mr pa sa ta te'.split() and not D.get('no_morph'):
        for mark in (False, True):
            if mark and l not in ('hi', 'bn', 'pa', 'sa', 'kK'): continue
            a = morph.UnsupervisedMorphAnalyzer(l, mark)
            run(f'morph {l} {mark}', a.morph_analyze, words)
            run(f'morph document {l} {mark}', lambda t: a.morph_analyze_document(t.split(' ')), texts)
for nm, u in (('naive', unify.NaiveScriptUnifier), ('basic', unify.BasicScriptUnifier), ('aggressive', unify.AggressiveScriptUnifier)):
    for c in ('hi', 'te'):
        for md in ([None] if nm == 'naive' else [None, 'to_anusvaara_relaxed']):
            x = u(common_lang=c) if md is None else u(common_lang=c, nasals_mode=md)
            for l in mine:
                if l != 'ur': run(f'unify {nm} {c} {md} {l}', lambda t: x.transform(t, l), D[l]['texts'][:60])
if 'hi' not in mine: sys.exit(json.dump({'results': R, 'seconds': T}, open(out, 'w')))
run('sinhala out', sin.sinhala_to_devanagari, D['si']['texts']); run('sinhala in', sin.devanagari_to_sinhala, D['hi']['texts'])
run('english', lambda k: [eng.phoneme_to_offset(eng.offset_to_phoneme(k)), eng.phoneme_to_enc(eng.offset_to_phoneme(k)), eng.get_phonetic_feature_vector(chr(0xD00 + k), 'en').tolist()], range(40))
run('itrans map', lambda k: [uni.OFFSET_TO_ITRANS.get(k), k], range(130)); run('itrans back', lambda k: sorted(map(str, uni.ITRANS_TO_OFFSET.items())), [0])
json.dump({'results': R, 'seconds': T}, open(out, 'w'))
