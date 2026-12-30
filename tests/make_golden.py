"""Writes golden.json.gz: small inputs and what the original library makes of them, for
test_golden.py. Needs the original, as test_all.py does. Usage: python make_golden.py"""
import gzip, json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); py = sys.argv[1]
N = [([], {}), (['--remove-nuktas', '--chandras', '--vowel-ending', '--nasals', 'consonants'], {'remove_nuktas': True, 'do_normalize_chandras': True, 'do_normalize_vowel_ending': True, 'nasals_mode': 'to_nasal_consonants'}),
     (['--nasals', 'anusvara-strict'], {'nasals_mode': 'to_anusvaara_strict'}), (['--nasals', 'anusvara-relaxed'], {'nasals_mode': 'to_anusvaara_relaxed'})]
out = []; t = tempfile.mkdtemp()
for l in 'hi mr sa kK ne sd bn as pa gu or ta te kn ml si ur'.split():
    f, g = t + '/a', t + '/b'
    def one(op, args, kw, kind='script'):
        d = subprocess.run(['python3', here + '/fuzz.py', l, '1', '40', kind], capture_output=True, check=True).stdout; open(f, 'wb').write(d)
        subprocess.run([py, '-W', 'ignore', here + '/original.py', op, f, g, l, json.dumps(kw)], check=True, capture_output=True)
        out.append([[op, '-l', l, *args], d.decode(), open(g, encoding='utf-8', newline='').read()])
    for a, k in (N if l != 'ur' else [([], {}), (['--keep-marks'], {'remove_nuktas': False})]): one('normalize', a, k)
    one('tokenize', [], {}); one('detokenize', [], {}); one('wc', [], {})
    one('sentence_split', [], {'newer': 1}, 'sent'); one('sentence_split', ['--like-0.92'], {}, 'sent')
    if l == 'ur': continue
    one('syllabify', [], {}); one('indic2roman', [], {}); one('roman2indic', [], {}, 'roman')
    for x in ('ta', 'si', 'hi'): one('script_convert', ['-t', x], {'to': x})
    for m in ('naive', 'basic') + (('aggressive',) if l != 'si' else ()): one('script_unify', ['-m', m], {'mode': m})
    if l in ('hi', 'pa', 'sa', 'bn', 'mr', 'ml'): one('morph', [], {})
with gzip.GzipFile(here + '/golden.json.gz', 'wb', mtime=0) as z: z.write(json.dumps(out, ensure_ascii=False).encode())
print(len(out))
