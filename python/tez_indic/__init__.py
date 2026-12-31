"""The Indic NLP Library's functions, rebuilt in Blood.

Use the modules as you would the library's own (`tez_indic.normalize.indic_normalize` and so on),
or call `speed_up()` once and keep your `indicnlp` imports. `tez_indic.many` takes a list of texts
and uses every core."""
import importlib

__version__ = '0.92.2'


def speed_up():
    """Makes an installed `indicnlp` fast, in place. Call it before importing names from it."""
    from tez_indic import _native, _speed
    if _native.held is None:
        raise RuntimeError('there is no built library for this machine')
    try:
        done = importlib.import_module('indicnlp')
    except ImportError:
        raise ImportError('speed_up() makes an installed indic-nlp-library fast, and it is not installed here. '
                          'Without it, import from tez_indic instead of indicnlp.') from None
    if getattr(done, '_tez', False):
        return
    done._tez = True
    pick = lambda name: importlib.import_module('indicnlp.' + name)
    _speed.install(pick)
    _speed.install_phonetics(pick('script.indic_scripts'), pick('script.phonetic_sim'))
    try:
        module = pick('morph.unsupervised_morph')
    except ImportError:
        return  # needs morfessor, which not everyone has
    _speed.install_morph(module)


def _start():
    from tez_indic import _native, _speed
    if _native.held is not None:
        _speed.install(lambda name: importlib.import_module('tez_indic.' + name))
        _speed.install_morph(importlib.import_module('tez_indic.morph.unsupervised_morph'))
    from tez_indic import loader
    loader.load()


_start()
