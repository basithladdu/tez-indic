"""Races indic-nlp-library against Tez on your own text, on one core.
Usage: python race.py FILE LANG.
Needs both: pip install indic-nlp-library, and the tez-indic package.
The library is timed without its loading; Tez with everything, from start to file written."""
import os, shutil, subprocess, sys, tempfile, time

if len(sys.argv) != 3:
    sys.exit(__doc__)
path, lang = sys.argv[1:]
tez = shutil.which('tez') or sys.exit('tez is not installed here')
try:
    from indicnlp.normalize.indic_normalize import IndicNormalizerFactory
    from indicnlp.tokenize import indic_tokenize
    from indicnlp.transliterate.unicode_transliterate import UnicodeIndicTransliterator
except ImportError as e:
    sys.exit(f'{e}: pip install indic-nlp-library')
to = 'te' if lang != 'te' else 'hi'
clean = IndicNormalizerFactory().get_normalizer(lang).normalize
jobs = {
    'normalize': (lambda l: clean(l), []),
    'tokenize': (lambda l: ' '.join(indic_tokenize.trivial_tokenize(l, lang)), []),
    'script_convert': (lambda l: UnicodeIndicTransliterator.transliterate(l, lang, to), ['-t', to]),
}
lines = list(open(path, encoding='utf-8'))
out = os.path.join(tempfile.mkdtemp(), 'out.txt')
different = 0
print(f'{path}: {os.path.getsize(path) / 1e6:.2f} MB, {lang}\n{"":16}{"indic-nlp-library":>18}{"Tez":>12}')
for job, (one, more) in jobs.items():
    start = time.perf_counter()
    wanted = ''.join([one(l) for l in lines])
    theirs = time.perf_counter() - start
    ours = []
    for _ in range(3):
        start = time.perf_counter()
        subprocess.run([tez, job, path, out, '-l', lang, *more], check=True, env={**os.environ, 'BLOOD_THREADS': '1'})
        ours.append(time.perf_counter() - start)
    same = open(out, 'rb').read() == wanted.encode()
    different += not same
    print(f'{job:16}{theirs * 1000:15.0f} ms{sorted(ours)[1] * 1000:9.0f} ms  {"same bytes" if same else "DIFFERENT"}')
sys.exit(different > 0)
