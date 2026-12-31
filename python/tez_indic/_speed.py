"""Puts the Blood functions in place of the library's own, in this package or in `indicnlp`.

Every replacement hands a call it can't take (another language, a custom pattern, text with half a
surrogate pair) to the function it replaced."""
import functools
import os

from tez_indic import _native
from tez_indic._native import command

LANGS = frozenset('hi mr sa kK ne sd bn as pa gu or ta te kn ml si'.split())
NASALS = {'to_anusvaara_strict': 'anusvara-strict', 'to_anusvaara_relaxed': 'anusvara-relaxed',
          'to_nasal_consonants': 'consonants'}
FLAGS = {'remove_nuktas': '--remove-nuktas', 'do_normalize_chandras': '--chandras',
         'do_normalize_vowel_ending': '--vowel-ending'}
# class: languages it has rules for, and its own options
CLASSES = {
    'BaseNormalizer': ('si', {}),
    'DevanagariNormalizer': ('hi mr sa kK ne sd', {}),
    'GurmukhiNormalizer': ('pa', {'do_canonicalize_addak': '--addak', 'do_canonicalize_tippi': '--tippi',
                                  'do_replace_vowel_bases': '--vowel-bases'}),
    'GujaratiNormalizer': ('gu', {}),
    'OriyaNormalizer': ('or', {'do_remap_wa': '--remap-wa'}),
    'BengaliNormalizer': ('bn as', {'do_remap_assamese_chars': '--remap-assamese'}),
    'TamilNormalizer': ('ta', {}),
    'TeluguNormalizer': ('te', {}),
    'KannadaNormalizer': ('kn', {}),
    'MalayalamNormalizer': ('ml', {'do_canonicalize_chillus': '--chillus', 'do_correct_geminated_T': '--geminated-t'}),
}


def _normalize(cls, langs, own):
    old = cls.normalize
    langs = frozenset(langs.split())
    flags = {**FLAGS, **own}
    names = tuple(flags)

    def arguments(lang, nasals, *on):
        args = ['normalize', '-l', lang] + [flags[n] for n, x in zip(names, on) if x]
        # Assamese alone has the Assamese letters
        if lang == 'bn' and '--remap-assamese' in args:
            args.remove('--remap-assamese')
        if nasals in NASALS:
            args += ['--nasals', NASALS[nasals]]
        return args

    @functools.lru_cache(maxsize=None)
    def prepare(*key):
        return command(*arguments(*key))

    def tez_arguments(self):
        """This normaliser as a `tez` command, or nothing if there is none."""
        if type(self) is not cls or self.lang not in langs:
            return ()
        return arguments(self.lang, self.nasals_mode, *[getattr(self, n) for n in names])

    def normalize(self, text):
        # a subclass calls this for its own first steps, which the original has to do
        if type(self) is cls and type(text) is str:
            lang = self.lang
            if lang in langs:
                out = prepare(lang, self.nasals_mode, *[getattr(self, n) for n in names]).run(text)
                if out is not None:
                    return out
        return old(self, text)

    cls.normalize = functools.wraps(old)(normalize)
    cls.tez_arguments = tez_arguments


def _urdu(cls):
    old_init, old = cls.__init__, cls.normalize

    def __init__(self, lang, remove_nuktas=True):
        self.lang = lang
        self.remove_nuktas = remove_nuktas

    def tez_arguments(self):
        """This normaliser as a `tez` command."""
        return ('normalize', '-l', 'ur') if self.remove_nuktas else ('normalize', '-l', 'ur', '--keep-marks')

    def normalize(self, text):
        if type(text) is str:
            out = command(*self.tez_arguments()).run(text)
            if out is not None:
                return out
        if 'remove_diacritics' not in self.__dict__:
            old_init(self, self.lang, self.remove_nuktas)
        return old(self, text)

    cls.__init__ = functools.wraps(old_init)(__init__)
    cls.normalize = functools.wraps(old)(normalize)
    cls.tez_arguments = tez_arguments


def _replace(owner, name, static=False):
    """Decorator: `new(old, *args)` takes the place of `owner.name`."""
    def put(new):
        old = getattr(owner, name)

        @functools.wraps(old)
        def f(*args, **kw):
            return new(old, *args, **kw)
        setattr(owner, name, staticmethod(f) if static else f)
        return new
    return put


def _whole(name, *args):
    """A function from text to the command's answer, or None."""
    def f(text):
        return command(name, *args).run(text) if type(text) is str else None
    return f


def install(pick):
    """`pick('normalize.indic_normalize')` gives the module to speed up."""
    norm = pick('normalize.indic_normalize')
    tok = pick('tokenize.indic_tokenize')
    detok = pick('tokenize.indic_detokenize')
    sent = pick('tokenize.sentence_tokenize')
    syl = pick('syllable.syllabifier')
    uni = pick('transliterate.unicode_transliterate')

    for name, (langs, own) in CLASSES.items():
        _normalize(getattr(norm, name), langs, own)
    _urdu(norm.UrduNormalizer)

    @_replace(tok, 'trivial_tokenize_indic')
    def tokenize_indic(old, text):
        out = tokens(text)
        return old(text) if out is None else out.split(' ')

    @_replace(tok, 'trivial_tokenize_urdu')
    def tokenize_urdu(old, text):
        out = urdu_tokens(text)
        return old(text) if out is None else out.split(' ')

    @_replace(detok, 'trivial_detokenize_indic')
    def detokenize(old, text):
        out = joined(text)
        return old(text) if out is None else out

    tokens = _whole('tokenize', '-l', 'hi')
    urdu_tokens = _whole('tokenize', '-l', 'ur')
    joined = _whole('detokenize')

    # the 0.92 release and the GitHub code split differently: keep to whichever this one is
    newer = hasattr(sent, 'CONTAINS_VALID_DOMAIN_CHAR')

    @_replace(sent, 'sentence_split')
    def sentence_split(old, text, lang, delim_pat='auto'):
        # Urdu has its own rules, whatever the pattern
        if type(text) is str and (lang == 'ur' or type(delim_pat) is str and delim_pat == 'auto' and lang in LANGS):
            args = ('sentence_split', '-l', lang)
            out = command(*(args if newer else args + ('--like-0.92',))).pieces(text)
            if out is not None:
                return out
        return old(text, lang, delim_pat)

    def syllables(name, *more):
        @_replace(syl, name)
        def syllabify(old, word, lang, vocab=None):
            if type(word) is str and lang in LANGS:
                c = ' ' in word and _native._stand_in(word, _native._PLAIN)
                out = command('syllabify', '-l', lang, *more).run(word.replace(' ', c) if c else word)
                if out is not None:
                    if c:
                        out = out.replace(c, ' ')
                    return syl.char_backoff(out.strip().split(' '), vocab)
            return old(word, lang, vocab)

    syllables('orthographic_syllabify')
    syllables('orthographic_simple_syllabify', '--simple')

    @_replace(syl, 'orthographic_syllabify_improved')
    def improved(old, word, lang, vocab=None):
        if lang not in ('ml', 'pa'):
            return syl.orthographic_syllabify(word, lang, vocab)
        # the library's Malayalam and Punjabi detour, around the same rule
        plain, mask = (syl.normalize_malayalam if lang == 'ml' else syl.normalize_punjabi)(word)
        out = None if len(word.split()) != 1 or word != word.strip() else command('syllabify', '-l', lang).run(plain)
        if out is None or len(plain) != len(mask):
            return old(word, lang, vocab)
        out = out.rstrip('\n')
        left = iter(mask)
        mask = ''.join(['0' if c == ' ' else next(left) for c in out])
        if '01' in mask:
            print('Warning')
        out = (syl.denormalize_malayalam if lang == 'ml' else syl.denormalize_punjabi)(out, mask)
        return syl.char_backoff(out.strip().split(' '), vocab)

    @_replace(uni.UnicodeIndicTransliterator, 'transliterate', static=True)
    def transliterate(old, text, lang1_code, lang2_code):
        if type(text) is str and lang1_code in LANGS and lang2_code in LANGS:
            out = command('script_convert', '-s', lang1_code, '-t', lang2_code).run(text)
            if out is not None:
                return out
        return old(text, lang1_code, lang2_code)

    @_replace(uni.ItransTransliterator, 'to_itrans', static=True)
    def to_itrans(old, text, lang_code):
        out = command('indic2roman', '-l', lang_code).run(text) if type(text) is str and lang_code in LANGS else None
        return old(text, lang_code) if out is None else out

    @_replace(uni.ItransTransliterator, 'from_itrans', static=True)
    def from_itrans(old, text, lang):
        out = command('roman2indic', '-l', lang).run(text) if type(text) is str and lang in LANGS else None
        return old(text, lang) if out is None else out


def install_phonetics(scripts, similarity):
    """This package's quicker feature vectors and word comparison, for the installed library."""
    from tez_indic.script import indic_scripts as ours, phonetic_sim as our_sim
    for name in ('get_phonetic_feature_vector', 'get_phonetic_feature_vector_offset', 'lcsr', 'lcsr_any', 'lcsr_indic'):
        setattr(scripts, name, getattr(ours, name))
        setattr(similarity, name, getattr(ours, name))
    same = {getattr(similarity, n): getattr(our_sim, n)
            for n in ('equal', 'dice', 'jaccard', 'cosine', 'dotprod', 'sim1', 'softmax')}

    @_replace(similarity, 'create_similarity_matrix')
    def matrix(old, sim_func, slang, tlang, normalize=True):
        return our_sim.create_similarity_matrix(same.get(sim_func, sim_func), slang, tlang, normalize)


def install_morph(module):
    """The word splitter. Its model comes with this package, already packed."""
    cls = module.UnsupervisedMorphAnalyzer
    old_init, old_word, old_document = cls.__init__, cls.morph_analyze, cls.morph_analyze_document

    def __init__(self, lang, add_marker=False):
        self._tez = None
        path = os.path.join(module.common.get_resources_path() or '', 'morph', 'morfessor', lang + '.model')
        packed = os.path.join(_native.HERE, 'data', 'morph', lang + '.tezm')
        # a model of your own in the resources folder still wins
        if os.path.exists(packed) and (not os.path.exists(path) or os.path.getsize(path) == MODELS.get(lang)):
            self.lang = lang
            self.add_marker = add_marker
            first, last = module.langinfo.SCRIPT_RANGES[lang]
            self._script_check_re = module.re.compile('^[%s-%s]+$' % (chr(first), chr(last)))
            self._tez = command('morph', '-l', lang, *(['--marker'] if add_marker else []))
        else:
            old_init(self, lang, add_marker)

    def morph_analyze(self, word):
        if self._tez is None:
            return old_word(self, word)
        if word[-1:] == '\n' and self._script_check_re.match(word):
            # the library lets one line end through, as a letter its model never saw
            c = chr(module.langinfo.SCRIPT_RANGES[self.lang][0] + (0x7F if self.lang == 'bn' else 0x79))
            pieces = self.morph_analyze(word[:-1] + c)
            # only the last one: the word may have that letter too
            pieces[-1] = '\n'.join(pieces[-1].rsplit(c, 1))
            return pieces
        if ' ' in word or '\n' in word:
            return [word + '_E_' if self.add_marker else word]
        out = self._tez.run(word) if word else None
        return out[:-1].split(' ') if out else [word + '_E_' if self.add_marker else word]

    def morph_analyze_document(self, tokens):
        if self._tez is None:
            return old_document(self, tokens)
        tokens = list(tokens)
        line = ' '.join(tokens)
        if not tokens or '\n' in line or line.count(' ') != len(tokens) - 1:
            return [m for t in tokens for m in self.morph_analyze(t)]
        out = self._tez.run(line) if line else None
        return out[:-1].split(' ') if out else [m for t in tokens for m in self.morph_analyze(t)]

    cls.__init__ = functools.wraps(old_init)(__init__)
    cls.morph_analyze = functools.wraps(old_word)(morph_analyze)
    cls.morph_analyze_document = functools.wraps(old_document)(morph_analyze_document)


# sizes of the models in the library's resources, to tell them from your own
MODELS = {'bn': 5539122, 'gu': 8308773, 'hi': 12283341, 'kK': 2044932, 'kn': 41929803, 'ml': 9925713,
          'mr': 10937694, 'pa': 1046145, 'sa': 1619836, 'ta': 40158081, 'te': 15880211}
