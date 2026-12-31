"""The installed package's Python functions against the installed indic-nlp-library, on the sentences in golden.json.gz.
Usage: python test_installed.py"""
import gzip, json, os
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory as Old
from indicnlp.tokenize.indic_tokenize import trivial_tokenize
from indicnlp.transliterate.unicode_transliterate import UnicodeIndicTransliterator as OldScript
import tez_indic
from tez_indic import _native, many
from tez_indic.normalize.indic_normalize import IndicNormalizerFactory as New
from tez_indic.tokenize import indic_tokenize as new_tokens
from tez_indic.transliterate.unicode_transliterate import UnicodeIndicTransliterator as NewScript

assert _native.held and _native._call, 'the Blood library did not load'
here = os.path.dirname(os.path.abspath(__file__))
texts = sorted({line for _, given, _ in json.loads(gzip.open(here + '/golden.json.gz').read()) for line in given.split('\n')})
same = tried = 0
for l in 'hi mr bn gu or ta te kn ml pa'.split():
    old, new = Old().get_normalizer(l).normalize, New().get_normalizer(l).normalize
    to = 'te' if l != 'te' else 'hi'
    whole = many.normalize(texts, l)
    for t, w in zip(texts, whole):
        answers = [(old(t), new(t)), (old(t), w), (trivial_tokenize(t, l), new_tokens.trivial_tokenize(t, l)),
                   (OldScript.transliterate(t, l, to), NewScript.transliterate(t, l, to))]
        tried += len(answers); same += sum(a == b for a, b in answers)
print(tez_indic.__version__, same, 'of', tried, 'the same')
raise SystemExit(same != tried)
