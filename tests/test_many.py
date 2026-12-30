"""The list functions must give what the one-text functions give. Usage: python test_many.py"""
import random
from tez_indic import many
from tez_indic.normalize.indic_normalize import IndicNormalizerFactory
from tez_indic.syllable.syllabifier import orthographic_syllabify
from tez_indic.tokenize.indic_detokenize import trivial_detokenize
from tez_indic.tokenize.indic_tokenize import trivial_tokenize
from tez_indic.tokenize.sentence_tokenize import sentence_split
from tez_indic.transliterate.unicode_transliterate import ItransTransliterator, UnicodeIndicTransliterator
BASE = dict(hi=0x900, bn=0x980, pa=0xA00, gu=0xA80, ta=0xB80, te=0xC00, kn=0xC80, ml=0xD00, si=0xD80, ur=0x600)
r = random.Random(3)
checks = 0
for l, base in BASE.items():
    odd = list(' .,:;!?\'"`-/()12abc') + ['।', '॥', '\u200d', '\u00a0', '—', '’', '\r', '\t', '\ud800']
    for ends in ('', '\n'):
        texts = [''.join(r.choice(odd + [ends]) if r.random() < .3 else chr(base + r.randrange(128)) for _ in range(r.randrange(40))) for _ in range(3000)]
        if not ends: texts = [t.replace('\ud800', '') for t in texts]
        pairs = []
        for o in [{}, {'remove_nuktas': True}] + ([] if l == 'ur' else [{'do_normalize_vowel_ending': True, 'nasals_mode': 'to_nasal_consonants'}]) + ([{'do_canonicalize_addak': True}] if l == 'pa' else []):
            n = IndicNormalizerFactory().get_normalizer(l, **o)
            pairs.append((many.normalize(texts, l, **o), n.normalize))
        pairs += [(many.tokenize(texts, l), lambda t: trivial_tokenize(t, l)), (many.detokenize(texts, l), trivial_detokenize), (many.sentence_split(texts, l), lambda t: sentence_split(t, l))]
        if l != 'ur':
            pairs += [(many.script_convert(texts, l, 'ta'), lambda t: UnicodeIndicTransliterator.transliterate(t, l, 'ta')), (many.to_roman(texts, l), lambda t: ItransTransliterator.to_itrans(t, l)),
                      (many.from_roman(texts, l), lambda t: ItransTransliterator.from_itrans(t, l))]
            words = [t.replace(' ', '') for t in texts]
            assert many.syllabify(words, l) == [orthographic_syllabify(w, l) for w in words], l
            checks += len(words)
        for k, (a, f) in enumerate(pairs):
            for t, x in zip(texts, a):
                checks += 1
                assert x == f(t), (l, k, t, x, f(t))
assert many.normalize([], 'hi') == [] and many.tokenize([''], 'hi') == [[''] ]
print(checks, 'the same')
