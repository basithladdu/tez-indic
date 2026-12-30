"""Compares the Python package with the original library, function by function.
Usage: python test_api.py ORIGINAL_PYTHON RESOURCES CORPUS_DIR [SEED [ONLY]]
ORIGINAL_PYTHON has indic-nlp-library, pandas, morfessor and regex; URDUHACK (a folder) and
INDICNLP (the library's GitHub code) can be named in the environment."""
import json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__))
py, res, corpus = sys.argv[1:4]
r = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
L = 'hi mr sa kK ne sd bn as pa gu or ta te kn ml si ur'.split()
BASE = dict(hi=0x900, mr=0x900, sa=0x900, kK=0x900, ne=0x900, sd=0x900, bn=0x980, **{'as': 0x980}, pa=0xA00, gu=0xA80, ta=0xB80, te=0xC00, kn=0xC80, ml=0xD00, si=0xD80, ur=0x600, **{'or': 0xB00})
ODD = list(' \n\t\r.,:;!?\'"`|-/()[]{}@#$%0123456789abcXYZ') + ['\r\n', '\u200c', '\u200d', '\u200b', '\u00a0', '\ufeff', '\u2014', '\u2026', '\u201c', '\u2019', '\u0964', '\u0965', '\x01', '\x1c', '\x0b', '\u2028', '😀', 'é', '  ', '. ', '\ud800' if False else 'x']
D = {}
for l in L:
    src = 'hi' if l == 'sd' else l
    with open(f'{corpus}/{src}.txt', 'rb') as f:
        f.seek(r.randrange(2_000_000)); lines = f.read(400_000).decode('utf-8', 'ignore').split('\n')[1:-1]
    letters = [chr(BASE[l] + i) for i in range(0x80 if l != 'ur' else 0x100)]
    joined = lambda n: ''.join(r.choice(letters if r.random() < .75 else ODD) for _ in range(n))
    texts = r.sample(lines, min(150, len(lines))) + ['\n'.join(r.sample(lines, 3))[:2000] for _ in range(20)] + [joined(r.randrange(60)) for _ in range(250)] + [r.choice(['।', '. ', '?', ' .', '!a']) + r.choice(['', 'a']) + joined(r.randrange(12)) + r.choice(['7', 'a', '_ ', ' ']) for _ in range(150)] + ['', ' ', '\n', '\n\n', ' \n ', '\ud800' + letters[0x15]]
    words = [w for t in texts[:150] for w in t.split()]
    words = r.sample(words, 200) + [''.join(r.choice(letters) for _ in range(r.randrange(1, 9))) for _ in range(150)] + [joined(r.randrange(8)) for _ in range(100)] + ['', ' ', letters[0x15] + ' ' + letters[0x16], letters[0x15] + '\n', '\n' + letters[0x15]]
    D[l] = {'texts': texts, 'words': words}
R = 'a aa i ii I u uu e ai o au k kh g gh ch Ch j jh T Th D Dh N t th d dh n p ph b bh m y r l v sh Sh s h L w x gj dny .n M OM RRi R^i LLi L^i .D .Dh q K G z f H'.split()
D['roman'] = [''.join(r.choice(R + [' ', '1', '^', '.', '\n']) for _ in range(r.randrange(14))) for _ in range(300)] + ['namaste', '', 'nlp', 'BJP']
D['no_morph'] = bool(os.environ.get('NO_MORPH'))
tmp = tempfile.mkdtemp(); inp = tmp + '/in.json'; json.dump(D, open(inp, 'w'))
package = os.path.join(os.path.dirname(here), 'python'); extra = os.environ.get('URDUHACK', ''); newest = os.environ.get('INDICNLP', '')
runs = [('0.92', 'sped-up', extra, f'{package}:{extra}')] + ([('GitHub', 'tez', f'{newest}:{extra}', package)] if newest else [])
GROUPS = ('hi ta', 'mr te ur', 'sa kn', 'kK ml', 'ne sd', 'bn as', 'pa gu', 'or si')
def go(name, which, path, langs):
    out = f'{tmp}/{name} {langs}.json'
    subprocess.run([py, '-W', 'ignore', here + '/api_run.py', which, inp, out, res, langs] + sys.argv[5:], check=True, env={**os.environ, 'PYTHONPATH': path}, stdout=subprocess.DEVNULL)
    return json.load(open(out))
with ThreadPoolExecutor(4) as pool:
    jobs = [(o, w, [pool.submit(go, 'old' + o, 'original', a, g) for g in GROUPS], [pool.submit(go, w, w, b, g) for g in GROUPS]) for o, w, a, b in runs]
bad = 0
for original, which, a, b in jobs:
    A, B = ({k: {x: y for p in ps for x, y in p.result()[k].items()} for k in ('results', 'seconds')} for ps in (a, b))
    checks = wrong = 0
    for k, v in A['results'].items():
        for i, (x, y) in enumerate(zip(v, B['results'][k])):
            checks += 1
            if repr(x) != repr(y):  # so that nan is nan
                wrong += 1
                if wrong < 12: print('DIFF', k, i, repr(x)[:160], '|', repr(y)[:160])
    print(f'{which} against the {original} library: {checks - wrong} of {checks} the same;', f"{sum(A['seconds'].values()):.1f} s and {sum(B['seconds'].values()):.1f} s")
    print('  slowest now:', [(k, round(v, 2)) for k, v in sorted(B['seconds'].items(), key=lambda x: -x[1])[:4]])
    bad += wrong
sys.exit(bad > 0)
