"""The same functions for a list of texts, on every core."""
from tez_indic import _native


def _many(texts, one, *args):
    """`tez` with `args` over all the texts at once, or `one` text at a time if that can't be."""
    if isinstance(texts, str):
        raise TypeError('give a list of texts')
    texts = list(texts)
    if not texts:
        return []
    out = _native.command(*args).lines(texts) if args and _native.held is not None else None
    return [one(t) for t in texts] if out is None else out


def normalize(texts, lang, **options):
    """Each text normalised. `options` are those of `IndicNormalizerFactory.get_normalizer`."""
    from tez_indic.normalize.indic_normalize import IndicNormalizerFactory
    n = IndicNormalizerFactory().get_normalizer(lang, **options)
    return _many(texts, n.normalize, *n.tez_arguments() if hasattr(n, 'tez_arguments') else ())


def tokenize(texts, lang='hi'):
    """A list of tokens for each text."""
    from tez_indic.tokenize.indic_tokenize import trivial_tokenize
    return [t.split(' ') if type(t) is str else t
            for t in _many(texts, lambda t: trivial_tokenize(t, lang), 'tokenize', '-l', 'ur' if lang == 'ur' else 'hi')]


def detokenize(texts, lang='hi'):
    """Each tokenised text with its punctuation back in place."""
    from tez_indic.tokenize.indic_detokenize import trivial_detokenize
    return _many(texts, lambda t: trivial_detokenize(t, lang), 'detokenize')


def sentence_split(texts, lang):
    """A list of sentences for each text."""
    from tez_indic.tokenize.sentence_tokenize import sentence_split as one
    return _many(texts, lambda t: one(t, lang), 'sentence_split', '-l', lang)


def syllabify(words, lang):
    """A list of syllables for each word."""
    from tez_indic.syllable.syllabifier import orthographic_syllabify
    words = list(words)
    if any(' ' in w for w in words):
        return [orthographic_syllabify(w, lang) for w in words]
    return [t.strip().split(' ') if type(t) is str else t
            for t in _many(words, lambda w: orthographic_syllabify(w, lang), 'syllabify', '-l', lang)]


def script_convert(texts, source, target):
    """Each text in the script of `target`."""
    from tez_indic.transliterate.unicode_transliterate import UnicodeIndicTransliterator as u
    return _many(texts, lambda t: u.transliterate(t, source, target), 'script_convert', '-s', source, '-t', target)


def to_roman(texts, lang):
    """Each text in ITRANS spelling."""
    from tez_indic.transliterate.unicode_transliterate import ItransTransliterator as u
    return _many(texts, lambda t: u.to_itrans(t, lang), 'indic2roman', '-l', lang)


def from_roman(texts, lang):
    """Each ITRANS text in the script of `lang`."""
    from tez_indic.transliterate.unicode_transliterate import ItransTransliterator as u
    return _many(texts, lambda t: u.from_itrans(t, lang), 'roman2indic', '-l', lang)
