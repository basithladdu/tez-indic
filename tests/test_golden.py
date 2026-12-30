"""The program against saved answers of the original library; needs nothing but Python.
Usage: python test_golden.py [PROGRAM]"""
import gzip, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
tez = sys.argv[1:] or [root + '/bin/tez']
bad = 0
cases = json.loads(gzip.open(here + '/golden.json.gz').read())
for args, given, wanted in cases:
    more = ['--models', root + '/python/tez_indic/data/morph'] if args[0] == 'morph' else []
    got = subprocess.run([*tez, *args, *more], input=given.encode(), capture_output=True)
    if got.returncode or got.stdout != wanted.encode():
        bad += 1; print('DIFF', args, got.stderr.decode()[:200])
print(len(cases) - bad, 'of', len(cases), 'the same')
sys.exit(bad > 0)
