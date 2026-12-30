"""The letter-sound functions against the original: python test_sound.py ORIGINAL_PYTHON RESOURCES
Runs itself with both libraries and compares every answer; prints the time of each."""
import hashlib, os, pickle, subprocess, sys, time
here = os.path.dirname(os.path.abspath(__file__))
LANGS = 'hi mr sa kK ne sd bn as pa gu or ta te kn ml si'.split()

def answers(name, resources):
    import importlib, warnings, numpy as np; warnings.simplefilter('ignore')
    m = lambda x: importlib.import_module(name + '.' + x)
    if name == 'indicnlp':
        m('common').set_resources_path(resources); m('loader').load()
    s, p, e = m('script.indic_scripts'), m('script.phonetic_sim'), m('script.english_script')
    t0 = {}; out = {}
    def do(what, f):
        t = time.perf_counter(); r = f(); t0[what] = time.perf_counter() - t; out[what] = r
    letters = [(c, l) for l in LANGS for c in [s.offset_to_char(o, l) for o in range(0x80)] + ['a', ' ', '।']]
    def of(f):
        def g(*a):
            try: r = f(*a); return r.tolist() if hasattr(r, 'tolist') else r
            except Exception as x: return type(x).__name__
        return g
    do('reading the tables', lambda: s.get_phonetic_feature_vector('क', 'hi').tolist())
    do('sound of a letter', lambda: [of(s.get_phonetic_feature_vector)(c, l) for c, l in letters])
    V = [s.get_phonetic_feature_vector(c, l) for c, l in letters[:262]]
    for n in 'is_valid is_vowel is_consonant is_halant is_nukta is_anusvaar is_misc is_dependent_vowel is_plosive'.split():
        do(n, lambda: [bool(getattr(s, n)(v)) for v in V])
    for n in 'equal dice jaccard cosine dotprod sim1 softmax'.split():
        do('two letters, ' + n, lambda: [float(getattr(p, n)(a, b)) for a in V[:40] for b in V[:131]])
    for n in ('cosine', 'sim1', 'equal'):
        do('table of all letters, ' + n, lambda: [p.create_similarity_matrix(getattr(p, n), a, b).round(12).tolist() for a, b in (('hi', 'ta'), ('bn', 'ml'))])
    words = ['नमस्ते', 'भारत', 'विद्यालय', 'राष्ट्रीय', 'क', 'पुस्तकालय']; tam = ['நமஸ்தே', 'பாரத', 'வித்யாலய', 'புத்தகம்']
    do('how alike two words are', lambda: [[of(s.lcsr_indic)(a, b, 'hi', 'ta') for a in words for b in tam], [of(s.lcsr_any)(a, b) for a in words for b in words]])
    do('English sounds', lambda: [of(e.get_phonetic_feature_vector)(x, 'en') for x in ('AA', 'B', 'ZH', 'T')])
    return out, t0

if sys.argv[1] == '--run':
    if sys.argv[2] == 'tez_indic': sys.path.insert(0, here + '/../python')
    sys.stdout.buffer.write(pickle.dumps(answers(*sys.argv[2:4])))
else:
    run = lambda n: pickle.loads(subprocess.run([sys.argv[1], __file__, '--run', n, sys.argv[2]], stdout=subprocess.PIPE, check=True).stdout)
    (a, x), (b, y) = run('indicnlp'), run('tez_indic'); bad = 0
    for k in a:
        same = a[k] == b[k] or repr(a[k]) == repr(b[k])  # as text too: nan is never equal to nan; bad += not same
        print(f'{"same" if same else "DIFF":5}{k:36}{x[k]*1000:9.1f} ms ->{y[k]*1000:8.1f} ms  {x[k]/y[k]:7.1f}x')
    sys.exit(bad > 0)
