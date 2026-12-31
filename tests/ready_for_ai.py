"""Gets Indian text ready for an AI model with both: clean it, split it into words, put it in one script (Devanagari).
AI4Bharat's IndicTrans2 does these three steps with indic-nlp-library before it translates a sentence.
Usage: python ready_for_ai.py FOLDER, with hi.txt, bn.txt, mr.txt ... in it. One core. The library is timed without its
loading, reading and writing; Tez as three whole programs, from file to file. Middle of 3 and of 7 runs."""
import os, shutil, subprocess, sys, tempfile, time
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory
from indicnlp.tokenize.indic_tokenize import trivial_tokenize
from indicnlp.transliterate.unicode_transliterate import UnicodeIndicTransliterator

tez = shutil.which('tez') or sys.exit('tez is not installed here')
one, tmp = {**os.environ, 'BLOOD_THREADS': '1'}, tempfile.mkdtemp()
a, b, c = (os.path.join(tmp, n) for n in 'abc')

def middle(runs, job):
    times = []
    for _ in range(runs):
        start = time.perf_counter(); out = job(); times.append(time.perf_counter() - start)
    return sorted(times)[runs // 2], out

size = theirs = ours = different = 0
for l in 'hi bn mr te ta gu kn ml or pa'.split():
    path = os.path.join(sys.argv[1], l + '.txt')
    if not os.path.exists(path): continue
    lines = list(open(path, encoding='utf-8', newline='\n'))
    clean = IndicNormalizerFactory().get_normalizer(l).normalize
    def library():
        words = [' '.join(trivial_tokenize(clean(x), l)) for x in lines]
        return ''.join([UnicodeIndicTransliterator.transliterate(x, l, 'hi') for x in words])
    def program():
        for step in (['normalize', path, a], ['tokenize', a, b], ['script_convert', b, c, '-t', 'hi']):
            subprocess.run([tez, *step, '-l', l], check=True, env=one)
        return open(c, 'rb').read()
    x, wanted = middle(3, library); y, got = middle(7, program)
    same = got == wanted.encode(); different += not same
    size += os.path.getsize(path); theirs += x; ours += y
    print(f'{l}  {x:6.2f} s  {y:6.3f} s  {"same bytes" if same else "DIFFERENT"}', flush=True)
print(f'{size / 1e6:.0f} MB: indic-nlp-library {theirs:.2f} s, Tez {ours:.2f} s, {theirs / ours:.0f} times faster')
sys.exit(different > 0)
